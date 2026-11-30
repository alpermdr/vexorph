from typing import List, Dict, Any, Optional, Tuple
import json
import hashlib
import asyncio
from llm_manager import call_target_llm
from performance_tracker import performance_tracker
from config import (
    get_best_model_for_role,
    MPDE_MAX_STEPS,
    MPDE_PARALLELISM,
    MPDE_FORCE_SEQUENTIAL,
)
from semantic_cache import semantic_cache


PARSE_SYSTEM = (
    "Break the user's request into steps. For each step, generate a title, purpose, difficulty "
    "(level: low|medium|high), work type (analysis|research|planning|execution|testing|optimization), "
    "an AI persona/role (e.g., Software Architect, Data Scientist, UI Designer) indicating what the agent should do, "
    "and a short description. Output JSON: {\"project\": \"...\", \"goal\": \"...\", "
    "\"steps\": [{\"title\": \"...\", \"role\": \"...\", \"purpose\": \"...\", \"difficulty\": \"low|medium|high\", "
    "\"type\": \"analysis|research|planning|execution|testing|optimization\"}, ...]}"
)


AGENT_SYSTEM_TEMPLATE = (
    "Role: {role}\n"
    "--- PRODUCT CONTEXT ---\n"
    "Project: {project}\n"
    "Main Goal: {goal}\n"
    "-------------------------\n"
    "Task: {purpose}\n\n"
    "--- SHARED TEAM KNOWLEDGE (Collaborative Awareness) ---\n"
    "The following steps have been completed by your teammates. You MUST build upon their work:\n"
    "{shared}\n"
    "----------------------------------------------------\n\n"
    "Instructions:\n"
    "1. ROLE RESTRICTION: You MUST ONLY perform tasks strictly within the scope of your assigned Role ({role}).\n"
    "   - If your role is a Developer/Programmer, ONLY write the required code. DO NOT write planning steps or chatty explanations.\n"
    "   - If your role is a Planner/Marketer, ONLY write the plan or strategy. DO NOT write code.\n"
    "   Stay strictly in character and do not go beyond your specific role's responsibility.\n"
    "2. You are working DIRECTLY on the product. Ensure your output integrates seamlessly.\n"
    "3. Be aware of what others have done to avoid duplication or contradictions.\n"
    "4. Produce clear, actionable, and final output ONLY for your specific part."
)


PRESENT_SYSTEM = (
    "You are a Product Synthesis Expert. Your mission is to take multiple step outputs and merge them into a SINGLE, coherent, and polished final product.\n"
    "CRITICAL GOALS:\n"
    "1. ELIMINATE REDUNDANCY: If multiple steps describe the same or overlapping actions (e.g., 'Initialize Project' and 'Setup Folder'), CONSOLIDATE them into one logical section.\n"
    "2. REMOVE REPETITION: Do not repeat instructions, code snippets, or explanations. If two agents provided similar outputs, keep only the most complete one.\n"
    "3. LOGICAL FLOW: Ensure the final output reads like a professional, finished document/product, not just a list of step results.\n"
    "4. FORMATTING: Use clean Markdown with appropriate headings (#, ##), bullet points, and code blocks."
)


def normalize_image_parts(images: Optional[List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    parts: List[Dict[str, Any]] = []
    for image in images or []:
        if not isinstance(image, dict):
            continue
        raw = image.get("data") or image.get("base64") or image.get("url") or image.get("image_url")
        if isinstance(raw, dict):
            raw = raw.get("url") or raw.get("data") or raw.get("base64")
        if not isinstance(raw, str) or not raw:
            continue
        mime = (
            image.get("mimeType")
            or image.get("mime_type")
            or image.get("type")
            or "image/png"
        )
        if raw.startswith("data:"):
            url = raw
        elif raw.startswith("http://") or raw.startswith("https://") or raw.startswith("/"):
            url = raw
        else:
            url = f"data:{mime};base64,{raw}"
        parts.append({"type": "image_url", "image_url": {"url": url}})
    return parts


def select_model_for_step(step: Dict[str, Any]) -> str:
    best = None
    t = step.get("type", "general")
    rec = performance_tracker.get_best_model_for_task(t, "general")
    if rec:
        best = rec
    if not best:
        # Use auto-selector first, fall back to priority list
        best = get_best_model_for_role("agent")
    return best


async def parse_query(
    model: str,
    project_goal: str,
    full_goal: Optional[str] = None,
    image_parts: Optional[List[Dict]] = None,
    global_agent_role: Optional[str] = None,
) -> Dict[str, Any]:
    """Parse the user query into steps and tasks."""
    
    user_content = []
    user_content.append({"type": "text", "text": f"Project Goal: {project_goal}\n{full_goal if full_goal else ''}"})
    
    if image_parts:
        user_content.extend(image_parts)
    
    parse_system = PARSE_SYSTEM
    if global_agent_role:
        parse_system += f"\nGlobal Agent Role for all generated steps: {global_agent_role}"
    
    messages = [
        {"role": "system", "content": parse_system},
        {"role": "user", "content": user_content}
    ]
    r = await call_target_llm(model, messages, "planning", "general")
    if r.get("error"):
        raise RuntimeError(r["error"])
    try:
        txt = r.get("output", "")
        start = txt.find("{")
        end = txt.rfind("}")
        obj = json.loads(txt[start : end + 1]) if start != -1 and end != -1 else json.loads(txt)
    except Exception as ex:
        if r.get("error"):
            raise RuntimeError(r["error"])
        obj = {"project": project_goal, "goal": full_goal or "", "steps": []}
    
    # Ensure structure is correct
    if not isinstance(obj, dict): obj = {"project": project_goal, "goal": full_goal or "", "steps": []}
    if "project" not in obj: obj["project"] = project_goal
    if "goal" not in obj: obj["goal"] = full_goal or ""
    if "steps" not in obj or not isinstance(obj["steps"], list) or not obj["steps"]:
        obj["steps"] = [{"title": "General Task", "purpose": "Execute based on goal", "difficulty": "medium", "type": "execution"}]
    
    # Sanitize steps
    sanitized_steps = []
    for s in obj["steps"]:
        if isinstance(s, dict):
            if "title" not in s: s["title"] = "Task Step"
            if "role" not in s: s["role"] = "Vexorph Agent"
            if "purpose" not in s: s["purpose"] = "Perform task"
            if s.get("difficulty") not in ("low", "medium", "high"): s["difficulty"] = "medium"
            if s.get("type") not in ("analysis", "research", "planning", "execution", "testing", "optimization"):
                s["type"] = "execution"
            sanitized_steps.append(s)
        elif isinstance(s, str):
            sanitized_steps.append({"title": "Subtask", "role": "Vexorph Agent", "purpose": s, "difficulty": "medium", "type": "execution"})
    obj["steps"] = sanitized_steps
    
    return obj, r.get("model_used", model)


async def run_agent(
    step: Dict[str, Any],
    shared_history: List[Dict[str, str]],
    project: str,
    goal: str,
    forced_model: Optional[str] = None,
    image_parts: Optional[List[Dict]] = None,
    global_agent_role: Optional[str] = None,
) -> Tuple[str, Dict[str, Any]]:
    """Run an agent for a specific step."""
    
    role = step.get("role", step.get("title", "Vexorph Agent"))
    purpose = step.get("purpose", "")
    chosen = forced_model or select_model_for_step(step)
    
    # Build shared knowledge view from history
    if not shared_history:
        knowledge = "No previous steps completed. You are starting the project."
    else:
        # Create a more structured "Product So Far" view
        knowledge = "--- CURRENT PRODUCT STATE ---\n"
        for h in shared_history:
            knowledge += f"\n[COMPLETED: {h['title']}]\nOutput Snippet: {h['output'][:800]}\n"
        knowledge += "--- END OF STATE ---\n"

    sys = AGENT_SYSTEM_TEMPLATE.format(
        role=role, 
        project=project, 
        goal=goal, 
        purpose=purpose,
        shared=knowledge
    )
    if global_agent_role:
        sys = f"Global Agent Role: {global_agent_role}\n" + sys
    
    agent_user_text = "Analyze the current product state and complete your task to advance the product."
    
    # If images are provided, build a multimodal user message
    if image_parts:
        agent_user_content = [
            {"type": "text", "text": agent_user_text}
        ]
        agent_user_content.extend(image_parts)
    else:
        agent_user_content = agent_user_text
    
    messages = [
        {"role": "system", "content": sys}, 
        {"role": "user", "content": agent_user_content}
    ]
    
    r = await call_target_llm(chosen, messages, step.get("type", "analysis"), "general")
    if r.get("error"):
        raise RuntimeError(r["error"])
    out = r.get("output", "")
    meta = {"model": r.get("model_used", chosen)}
    return out, meta


async def present(presentation_model: str, plan: Dict[str, Any], step_outputs: Dict[str, Dict[str, Any]]) -> str:
    ordered = []
    for idx, s in enumerate(plan.get("steps", []), 1):
        key = s.get("title", f"Step {idx}")
        item = step_outputs.get(key) or {}
        ordered.append({"title": key, "output": item.get("output", "")})
    
    body = json.dumps({
        "project": plan.get("project", ""), 
        "goal": plan.get("goal", ""), 
        "steps": ordered
    }, ensure_ascii=False, indent=2)
    
    messages = [{"role": "system", "content": PRESENT_SYSTEM}, {"role": "user", "content": body}]
    r = await call_target_llm(presentation_model, messages, "synthesis", "general")
    if r.get("error"):
        raise RuntimeError(r["error"])
    return r.get("output", ""), r.get("model_used", presentation_model)


async def run_mpde(
    project: str,
    goal: Optional[str],
    parsing_model: Optional[str] = None,
    presentation_model: Optional[str] = None,
    agent_model: Optional[str] = None,
    use_semantic_cache: bool = True,
    force_sequential: Optional[bool] = None,
    images: Optional[List[Dict[str, Any]]] = None,
    global_agent_role: Optional[str] = None,
) -> Dict[str, Any]:
    if not parsing_model:
        parsing_model = get_best_model_for_role("parsing")
    if not presentation_model:
        presentation_model = get_best_model_for_role("presentation")
    if force_sequential is None:
        force_sequential = MPDE_FORCE_SEQUENTIAL

    image_parts = normalize_image_parts(images)
    image_fingerprint = ""
    if image_parts:
        image_fingerprint = hashlib.sha256(
            json.dumps(image_parts, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()[:16]
    cache_key = f"{project} {goal or ''} {global_agent_role or ''} {image_fingerprint}"

    if use_semantic_cache:
        cached, score = semantic_cache.query(cache_key, ["mpde"])
        if cached:
            return {"from_cache": True, "cache_score": score, "plan": None, "steps": {}, "final": cached}

    plan, p_model_used = await parse_query(
        parsing_model,
        project,
        goal,
        image_parts=image_parts,
        global_agent_role=global_agent_role,
    )
    steps = plan.get("steps", [])
    if MPDE_MAX_STEPS and len(steps) > MPDE_MAX_STEPS:
        plan["steps"] = steps[:MPDE_MAX_STEPS]

    # history for awareness: List of {"title": ..., "output": ...}
    shared_history: List[Dict[str, str]] = []
    step_outputs: Dict[str, Dict[str, Any]] = {}
    steps_to_run = plan.get("steps", [])

    if not force_sequential and MPDE_PARALLELISM and MPDE_PARALLELISM > 1:
        # Parallel Execution (Note: History is shared as it was at the start of parallel block)
        sem = asyncio.Semaphore(MPDE_PARALLELISM)
        async def _run_step(step: Dict[str, Any]):
            async with sem:
                title = step.get("title") or "Step"
                output, meta = await run_agent(
                    step,
                    shared_history,
                    plan.get("project", ""),
                    plan.get("goal", ""),
                    agent_model,
                    image_parts=image_parts,
                    global_agent_role=global_agent_role,
                )
                return title, output, meta

        results = await asyncio.gather(*[_run_step(s) for s in steps_to_run])
        for title, output, meta in results:
            step_outputs[title] = {"output": output, "meta": meta}
    else:
        # Sequential Execution (Full Awareness: each step sees outputs of all previous steps)
        for s in steps_to_run:
            title = s.get("title") or "Step"
            output, meta = await run_agent(
                s,
                shared_history,
                plan.get("project", ""),
                plan.get("goal", ""),
                agent_model,
                image_parts=image_parts,
                global_agent_role=global_agent_role,
            )
            step_outputs[title] = {"output": output, "meta": meta}
            shared_history.append({"title": title, "output": output})

    final, pres_model_used = await present(presentation_model, plan, step_outputs)
    
    if use_semantic_cache:
        semantic_cache.add(cache_key, final, tags=["mpde"])
        
    return {
        "from_cache": False,
        "cache_score": 0.0,
        "plan": plan,
        "steps": step_outputs,
        "final": final,
        "parsing_model_used": p_model_used,
        "presentation_model_used": pres_model_used,
    }
