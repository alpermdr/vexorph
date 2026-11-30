import asyncio
import json
import re
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from llm_manager import call_target_llm
from cluster_orchestrator import select_model_for_step

# Shared injection guard pattern
_INJECTION_RE = re.compile(
    r"(ignore (all |previous |above |prior )(instructions?|prompts?|context)|you are now|new role|system:|<\|.*?\|>|\[INST\]|###\s*SYSTEM|forget (everything|all)|act as (if you are|a)?\s*\w+|jailbreak)",
    re.IGNORECASE
)

def _clean(text: str) -> str:
    return _INJECTION_RE.sub("[FILTERED]", str(text)).strip()


SYNTHESIS_SYSTEM = (
    "You are a Team Synthesis Expert. Merge task outputs from multiple agents into one coherent, "
    "non-redundant final answer. Preserve actionable details, remove repetition, and use clean Markdown."
)

class Agent(BaseModel):
    role: str
    goal: str
    backstory: str = ""
    model: Optional[str] = None

class Task(BaseModel):
    description: str
    expected_output: str
    agent: Agent
    output: Optional[str] = None

class Team:
    def __init__(self, agents: List[Agent], tasks: List[Task], process: str = "sequential"):
        self.agents = agents
        self.tasks = tasks
        self.process = process
        
    def _build_messages(self, task: Task, shared_history: str) -> List[Dict[str, str]]:
        agent = task.agent
        system_prompt = (
            f"Role: {_clean(agent.role)}\n"
            f"Goal: {_clean(agent.goal)}\n"
            f"Backstory: {_clean(agent.backstory)}\n"
            f"--- SHARED CONTEXT FROM PREVIOUS TASKS ---\n"
            f"The following tasks have been completed so far:\n"
        )
        system_prompt += shared_history or "No previous tasks completed yet.\n"
        system_prompt += (
            f"-----------------------------------------\n\n"
            f"Your Task: {task.description}\n"
            f"Expected Output: {task.expected_output}\n\n"
            f"Instructions:\n"
            f"1. You MUST ONLY perform tasks strictly within the scope of your assigned Role ({_clean(agent.role)}).\n"
            f"2. Ensure your output is direct, actionable, and strictly fulfills your expected output.\n"
            f"3. Do not break character.\n"
        )
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "Complete your task and provide the expected output."}
        ]

    async def _execute_task(self, task: Task, shared_history: str) -> Dict[str, Any]:
        agent = task.agent
        model_to_use = agent.model or select_model_for_step({"type": "execution", "role": agent.role})
        result = await call_target_llm(
            model_to_use,
            self._build_messages(task, shared_history),
            "execution",
            "general",
        )
        if result.get("error"):
            raise RuntimeError(result["error"])
        task_output = result.get("output", "")
        task.output = task_output
        return {
            "task": task.description,
            "agent_role": agent.role,
            "model_used": result.get("model_used", model_to_use),
            "output": task_output,
        }

    async def _synthesize(self, step_outputs: List[Dict[str, Any]]) -> str:
        body = json.dumps(step_outputs, ensure_ascii=False, indent=2)
        fallback = "\n\n".join(
            f"## {item['agent_role']}\n{item['output']}" for item in step_outputs
        )
        try:
            model = select_model_for_step({"type": "synthesis", "role": "Team Synthesis Expert"})
            result = await call_target_llm(
                model,
                [
                    {"role": "system", "content": SYNTHESIS_SYSTEM},
                    {"role": "user", "content": body},
                ],
                "synthesis",
                "general",
            )
            if result.get("error"):
                return fallback
            return result.get("output") or fallback
        except Exception:
            return fallback

    async def run(self) -> Dict[str, Any]:
        shared_history = ""
        step_outputs: List[Dict[str, Any]] = []
        final_output = ""

        if self.process == "parallel":
            step_outputs = list(await asyncio.gather(
                *[self._execute_task(task, shared_history) for task in self.tasks]
            ))
            final_output = await self._synthesize(step_outputs)
        else:
            for idx, task in enumerate(self.tasks):
                output = await self._execute_task(task, shared_history)
                step_outputs.append(output)
                task_output = output["output"]
                snippet = task_output if len(task_output) < 1500 else task_output[:1500] + "\n...[truncated]"
                shared_history += (
                    f"\n[Task {idx+1} Output by {output['agent_role']}]\n{snippet}\n"
                )
                final_output = task_output

        return {
            "status": "success",
            "process": self.process,
            "final_output": final_output,
            "tasks": step_outputs,
        }


async def run_team(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Adapt the API payload into Team/Task objects and execute them.
    """
    raw_agents = payload.get("agents", []) or []
    raw_tasks = payload.get("tasks", []) or []
    process = payload.get("process", "sequential")
    if process not in ("sequential", "parallel"):
        process = "sequential"

    agents = [Agent(**agent_data) for agent_data in raw_agents]
    tasks: List[Task] = []

    for task_data in raw_tasks:
        agent_index = task_data.get("agent_index", 0)
        if agent_index < 0 or agent_index >= len(agents):
            continue

        tasks.append(
            Task(
                description=_clean(task_data.get("description", "")),
                expected_output=_clean(task_data.get("expected_output", "")),
                agent=agents[agent_index]
            )
        )

    if not agents or not tasks:
        return {
            "status": "error",
            "final_output": "",
            "tasks": [],
            "detail": "Valid agents and tasks are required."
        }

    team = Team(agents=agents, tasks=tasks, process=process)
    return await team.run()
