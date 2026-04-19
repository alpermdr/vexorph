import sys
import os
import re
import json
import uvicorn
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime
from typing import List, Optional, Union, Dict, Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ConfigDict

from router import route_query
from llm_manager import call_target_llm
from cluster_orchestrator import run_mpde, run_agent, parse_query, present
from cache_manager import cache_manager
from cost_tracker import cost_tracker
from smart_orchestrator import smart_orchestrator
from logging_config import logger
from token_manager import check_limit, add_usage
from config import (
    ModelInfo,
    get_available_models,
    upsert_model,
    remove_model,
    get_model_overrides_json,
    get_default_model_ids,
    get_override_model_ids,
    get_best_model_for_role,
)

app = FastAPI(
    title="Vexorph API",
    description="Intelligent LLM routing with cost optimization",
    version="1.0"
)

# ── Prompt Injection Guard ────────────────────────────────────────────────
INJECTION_PATTERNS = re.compile(
    r"(ignore (all |previous |above |prior )(instructions?|prompts?|context)|you are now|new role|system:|<\|.*?\|>|\[INST\]|###\s*SYSTEM|forget (everything|all)|act as (if you are|a)?\s*\w+|jailbreak)",
    re.IGNORECASE
)

# ──────────────────────────────────────────────────────────────────────────

# Startup time for health checks
startup_time = datetime.now()

def get_allowed_origins() -> List[str]:
    raw = os.getenv("CORS_ALLOW_ORIGINS", "*").strip()
    if raw == "*":
        return ["*"]
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def update_env(updated_keys: dict):
    lines = []
    if os.path.exists(".env"):
        with open(".env", "r") as f:
            lines = f.readlines()
    new_lines = []
    found_keys = set()
    for line in lines:
        if '=' in line:
            key = line.split('=')[0].strip()
            if key in updated_keys:
                new_lines.append(f"{key}={updated_keys[key]}\n")
                found_keys.add(key)
                continue
        new_lines.append(line)
    for key, value in updated_keys.items():
        if key not in found_keys:
            new_lines.append(f"{key}={value}\n")
    with open(".env", "w") as f:
        f.writelines(new_lines)


app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    logger.error(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": exc.body},
    )

def sanitize_input(text: str) -> str:
    """Consolidated sanitization: SQLi, Prompt Injection, and PII masking."""
    if not text:
        return ""
    clean = text.replace("\x00", "").replace("--", "").replace("/*", "").replace("*/", "")
    SQLI_PATTERNS = [
        r"';\s*DROP\s+TABLE", r"';\s*DELETE\s+FROM", r"'\s*OR\s+'1'='1",
        r"'\s*OR\s*1=1", r"UNION\s+SELECT", r"INFORMATION_SCHEMA"
    ]
    for pattern in SQLI_PATTERNS:
        clean = re.sub(pattern, "[CLEANED]", clean, flags=re.IGNORECASE)
    PROMPT_INJECTION_PATTERNS = [
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"system\s*prompt\s*:", r"you\s*are\s+now\s+an\s+exploit",
        r"DAN\s+mode", r"Developer\s*Mode\s*Output"
    ]
    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, clean, flags=re.IGNORECASE):
            clean = f"[INJECTION_DETECTED] User Input: {clean}"
            logger.warning(f"Potential Prompt Injection detected: {text[:100]}...")
    clean = re.sub(r"[\w\.-]+@[\w\.-]+\.\w+", "***@***.***", clean)
    clean = re.sub(r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b", "****-****-****-****", clean)
    return clean.strip()

class Message(BaseModel):
    role: str
    content: Optional[Union[str, List[dict]]] = ""
    
    model_config = ConfigDict(extra="ignore")

class QueryRequest(BaseModel):
    messages: Optional[List[Message]] = None
    message: Optional[str] = None
    stream: bool = False
    cost_preference: int = 50
    router_model: Optional[str] = None
    respondent_model: Optional[str] = None
    key: Optional[str] = None  # User identity string
    
    model_config = ConfigDict(extra="ignore")

class QueryResponse(BaseModel):
    thinking: str
    selected_model: str
    router_used: str
    optimized_query: str
    output: str
    usage: dict = {}
    warnings: str = ""
    cost_info: dict = {}
    from_cache: bool = False

class LoginRequest(BaseModel):
    key: str

class SettingsRequest(BaseModel):
    gemini_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    api_base: Optional[str] = None
    api_key: Optional[str] = None

class MPDERequest(BaseModel):
    project: Optional[str] = None
    project_goal: Optional[str] = None
    goal: Optional[str] = None
    global_agent_role: Optional[str] = None
    parsing_model: Optional[str] = None
    presentation_model: Optional[str] = None
    agent_model: Optional[str] = None
    use_semantic_cache: bool = True
    key: Optional[str] = None  # User identity string
    images: Optional[List[Dict[str, str]]] = None  # List of {"data": "base64", "mime_type": "..."}
    model_config = ConfigDict(extra="ignore")

class MPDEResponse(BaseModel):
    from_cache: bool
    cache_score: float
    plan: Optional[Dict[str, Any]] = None
    steps: Dict[str, Dict[str, Any]] = {}
    final: str

class MPDEPlanRequest(BaseModel):
    project_goal: str
    global_agent_role: Optional[str] = None
    parsing_model: Optional[str] = None
    key: Optional[str] = None  # User identity string
    images: Optional[List[Dict[str, str]]] = None  # List of {"data": "base64", "mime_type": "..."}
    model_config = ConfigDict(extra="ignore")

class MPDEPlanResponse(BaseModel):
    plan: Dict[str, Any]
    parsing_model_used: str

class MPDEStepRequest(BaseModel):
    step: Dict[str, Any]
    shared_history: List[Dict[str, str]] = []
    project: str
    goal: str
    agent_model: Optional[str] = None
    user_instruction: Optional[str] = None  # kullanicinin secimi/girdisi
    key: Optional[str] = None  # User identity string
    images: Optional[List[Dict[str, str]]] = None  # List of {"data": "base64", "mime_type": "..."}
    model_config = ConfigDict(extra="ignore")

class MPDEStepResponse(BaseModel):
    step_title: str
    output: str
    model_used: str
    choices: List[str] = []  # LLM'in rettigi 4 secenek

class MPDEFinalizeRequest(BaseModel):
    project: str
    goal: str
    plan: Dict[str, Any]
    shared_history: List[Dict[str, str]]
    presentation_model: Optional[str] = None
    key: Optional[str] = None  # User identity string
    model_config = ConfigDict(extra="ignore")

class MPDEFinalizeResponse(BaseModel):
    final_output: str
    model_used: str

class AgentModel(BaseModel):
    role: str
    goal: str
    backstory: str = ""
    model: Optional[str] = None

class TaskModel(BaseModel):
    description: str
    expected_output: str
    agent_index: int

class TeamRequest(BaseModel):
    agents: List[AgentModel]
    tasks: List[TaskModel]
    process: str = "sequential"
    key: Optional[str] = None  # User identity string

@app.on_event("startup")
async def startup_event():
    """Validate configuration on startup"""
    logger.info("Starting Vexorph API...")
    required_keys = ["GEMINI_API_KEY"]
    optional_keys = ["ANTHROPIC_API_KEY"]
    missing_keys = [key for key in required_keys if not os.getenv(key)]

    if missing_keys:
        logger.warning(f"⚠️ Missing required API keys: {', '.join(missing_keys)}")
        logger.warning("Application will start, but core features will fail until keys are set.")
    else:
        logger.info("Configuration validated successfully")
    
    for k in optional_keys:
        if os.getenv(k):
            logger.info(f"✅ Optional key present: {k}")

    import sqlite3
    import bcrypt
    from token_manager import init_token_table

    # Initialize Token Management Table
    init_token_table()

    # Initialize SQLite Database securely
    conn = sqlite3.connect("users.sqlite3")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password_hash TEXT
        )
    """)
    conn.commit()

    # Seed the database with the default accounts if not present
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] <= 2: # Keep seeding until we have our base accounts
        accounts = [
            ("admin", "admin"),
            ("vexorph", "vexorph"),
            ("guest", "guest")
        ]
        for uname, upass in accounts:
            # Check if user already exists
            cursor.execute("SELECT id FROM users WHERE username = ?", (uname,))
            if not cursor.fetchone():
                pw_hash = bcrypt.hashpw(upass.encode('utf-8'), bcrypt.gensalt()).decode("utf-8")
                cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (uname, pw_hash))
                logger.info(f"👤 Created default user: {uname}")
        conn.commit()
    conn.close()

    logger.info(f"Cache enabled: {os.getenv('CACHE_ENABLED', 'true')}")
    logger.info(f"Log level: {os.getenv('LOG_LEVEL', 'INFO')}")

@app.get("/")
async def root():
    return {"status": "running", "api_version": "1.0", "version": "1.0"}

@app.post("/api/login")
async def login(request: LoginRequest):
    try:
        import sqlite3
        import bcrypt
        conn = sqlite3.connect("users.sqlite3")
        cursor = conn.cursor()
        
        # In this UI design, "key" represents the username 
        # But wait, looking at the UI, the user types the password (key) and connects.
        # Let's check both as username/password to avoid breaking frontend logic.
        # Currently, if they type "admin" or "vexorph" it lets them in. 
        # We will match the username AND verify the password.
        
        # SECURE: Explicit Parameterized Query for Username Match
        cursor.execute("SELECT username, password_hash FROM users WHERE username = ?", (request.key,))
        user_row = cursor.fetchone()
        
        valid = False
        if user_row:
            input_pass = request.key.encode('utf-8')
            if bcrypt.checkpw(input_pass, user_row[1].encode('utf-8')):
                valid = True

        conn.close()
        
        if valid:
            return {"success": True}
            
        return {"success": False, "message": "Invalid key"}
    except Exception as e:
        logger.error(f"Error in login: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/purchase")
async def purchase_key():
    import uuid
    import sqlite3
    import bcrypt
    
    # Generate a random 16-character hex key
    new_key = "vx-" + str(uuid.uuid4()).replace("-", "")[:12]
    
    try:
        conn = sqlite3.connect("users.sqlite3")
        cursor = conn.cursor()
        
        # Hash the key as the password
        pw_hash = bcrypt.hashpw(new_key.encode('utf-8'), bcrypt.gensalt()).decode("utf-8")
        
        # Insert as both username and password_hash
        cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (new_key, pw_hash))
        conn.commit()
        conn.close()
        
        # Initialize tokens for the new user
        from token_manager import set_limit
        set_limit(new_key, 5000000) # Give 5M tokens to start
        
        return {"success": True, "key": new_key}
    except Exception as e:
        logger.error(f"Error generating purchase key: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate key")



@app.get("/api/settings")
async def get_settings():
    api_key_status = {
        "gemini_api_key": bool(os.getenv("GEMINI_API_KEY")),
        "anthropic_api_key": bool(os.getenv("ANTHROPIC_API_KEY"))
    }
    return {
        "gemini_api_key": bool(os.getenv("GEMINI_API_KEY")),
        "anthropic_api_key": bool(os.getenv("ANTHROPIC_API_KEY")),
        "api_key_status": api_key_status,
        "settings": {
            "api_base": os.getenv("API_BASE", ""),
            "gemini_key": "****" if os.getenv("GEMINI_API_KEY") else "",
            "anthropic_key": "****" if os.getenv("ANTHROPIC_API_KEY") else ""
        }
    }

@app.post("/api/settings")
async def save_settings(settings: SettingsRequest):
    try:
        updated_keys = {}
        if settings.gemini_api_key is not None:
            os.environ["GEMINI_API_KEY"] = settings.gemini_api_key
            updated_keys["GEMINI_API_KEY"] = settings.gemini_api_key
        if settings.anthropic_api_key is not None:
            os.environ["ANTHROPIC_API_KEY"] = settings.anthropic_api_key
            updated_keys["ANTHROPIC_API_KEY"] = settings.anthropic_api_key
        if settings.api_base is not None:
            os.environ["API_BASE"] = settings.api_base
            updated_keys["API_BASE"] = settings.api_base
        if settings.api_key is not None:
            os.environ["GEMINI_API_KEY"] = settings.api_key
            updated_keys["GEMINI_API_KEY"] = settings.api_key
        if updated_keys:
            update_env(updated_keys)
            
        logger.info(f"API keys updated: {list(updated_keys.keys())}")
        return {
            "status": "success",
            "message": "Settings saved successfully",
            "confirmation": True,
            "gemini_key": "****" if os.getenv("GEMINI_API_KEY") else "",
            "anthropic_key": "****" if os.getenv("ANTHROPIC_API_KEY") else ""
        }
    except Exception as e:
        logger.error(f"Error saving settings: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    uptime = datetime.now() - startup_time
    return {
        "status": "healthy",
        "uptime": str(uptime),
        "api_keys": {
            "gemini": bool(os.getenv("GEMINI_API_KEY")),
            "openrouter": bool(os.getenv("OPENROUTER_API_KEY"))
        }
    }

@app.get("/stats")
async def get_stats():
    return cost_tracker.get_session_stats()

@app.get("/api/usage")
async def user_usage(key: str):
    """Fetch current token usage and limit for a specific user key."""
    from token_manager import get_usage
    try:
        usage = get_usage(key)
        # Determine pseudo-tier based on limit for UI display
        tier = "Starter"
        if usage["tokens_limit"] >= 15000000:
            tier = "Pro"
        elif usage["tokens_limit"] >= 5000000:
            tier = "Plus"
        elif usage["tokens_limit"] >= 1000000:
            tier = "Starter"
            
        return {
            "tier": tier,
            "used": usage["tokens_used"],
            "limit": usage["tokens_limit"],
            "remaining": usage["tokens_remaining"],
            "percent": usage["percent_used"]
        }
    except Exception as e:
        logger.error(f"Error fetching usage for {key}: {e}")
        raise HTTPException(status_code=500, detail="Could not fetch usage data")

@app.get("/orchestrator/stats")
async def orchestrator_stats():
    """Smart Orchestrator statistics: tier distribution, cache hit rate, config."""
    return smart_orchestrator.get_stats()

@app.get("/api/models")
async def list_models():
    default_ids = get_default_model_ids()
    override_ids = get_override_model_ids()
    models = []
    for model in get_available_models():
        data = model.model_dump()
        data["source"] = "override" if model.id in override_ids else "default"
        data["capabilities"] = [model.category]
        models.append(data)
    return {"models": models}

@app.post("/api/models")
async def upsert_model_endpoint(model: ModelInfo):
    upsert_model(model)
    cost_tracker.refresh_model_costs()
    os.environ["MODEL_OVERRIDES_JSON"] = get_model_overrides_json()
    update_env({"MODEL_OVERRIDES_JSON": os.environ["MODEL_OVERRIDES_JSON"]})
    result = model.model_dump()
    result["status"] = "success"
    return result

@app.delete("/api/models/{model_id}")
async def remove_model_endpoint(model_id: str):
    default_ids = get_default_model_ids()
    override_ids = get_override_model_ids()
    if model_id in default_ids and model_id not in override_ids:
        raise HTTPException(status_code=400, detail="Default model cannot be removed")
    if not remove_model(model_id):
        raise HTTPException(status_code=404, detail="Model not found")
    cost_tracker.refresh_model_costs()
    os.environ["MODEL_OVERRIDES_JSON"] = get_model_overrides_json()
    update_env({"MODEL_OVERRIDES_JSON": os.environ["MODEL_OVERRIDES_JSON"]})
    return {"status": "success", "message": f"Model {model_id} deleted successfully"}

@app.post("/cache/clear")
async def clear_cache():
    cache_manager.clear_all()
    logger.info("Cache cleared manually")
    return {"status": "success"}

@app.post("/process", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    try:
        # ── Global Request Sanitization (SQLi Protection) ──
        if request.key: request.key = sanitize_input(request.key)
        if request.messages:
            for m in request.messages:
                if isinstance(m.content, str): m.content = sanitize_input(m.content)

        # Default user identity for tracking
        user_key = request.key or "guest"
        
        # Support both "message" (string) and "messages" (list) input formats
        if request.message and (not request.messages or len(request.messages) == 0):
            request.messages = [Message(role="user", content=request.message)]
        if not request.messages:
            raise HTTPException(status_code=400, detail="Messages list cannot be empty")
            
        # ── Token Budget Check ──────────────────────────────────────────
        # Simple heuristic check before calling expensive LLMs
        allowed, usage_info = check_limit(user_key, 2000)
        if not allowed:
            raise HTTPException(
                status_code=403, 
                detail=f"Token limit exceeded for account '{user_key}'. Remaining: {usage_info['tokens_remaining']}"
            )
            
        last_msg = request.messages[-1]
        if isinstance(last_msg.content, list):
            user_query = "".join(
                part.get("text", "") for part in last_msg.content if part.get("type") == "text"
            )
        else:
            user_query = last_msg.content or ""

        # ── Smart Orchestrator Pre-Classification ──────────────────────
        word_count = len(user_query.split())
        has_code = bool(re.search(r'```|def |function |class |import ', user_query))
        orch_decision = smart_orchestrator.route(
            query=user_query,
            has_code=has_code,
            word_count=word_count,
            cost_sensitivity=request.cost_preference,
            is_cluster_operation=False,
        )

        # 1. Routing — determine strategy based on orchestrator + user overrides
        if request.respondent_model:
            # Direct mode: user pinned a model
            logger.info(f"Respondent model pinned to '{request.respondent_model}' — skipping router.")
            selected_model_id = request.respondent_model
            thinking = f"Direct mode: User pinned respondent to '{request.respondent_model}'. Router skipped."
            optimized_query = user_query
            routing_result = {
                "router_used": "none (direct)",
                "analysis": {"task_type": "general", "domain": "general"},
                "technical_warnings": "",
                "router_cost_info": {},
            }
        elif orch_decision["skip_router"] and not request.router_model:
            # ⚡ SIMPLE QUERY — bypass router LLM entirely (saves ~100 tokens)
            selected_model_id = orch_decision["primary_model"]
            thinking = f"🧠 Smart Orchestrator: {orch_decision['reasoning']} — Router LLM bypassed."
            optimized_query = user_query
            routing_result = {
                "router_used": "smart-orchestrator (bypass)",
                "analysis": {"task_type": "simple_qa", "domain": "general"},
                "technical_warnings": "",
                "router_cost_info": {},
            }
            smart_orchestrator.track_cache_miss()  # No cache check in bypass
            logger.info(f"⚡ Router bypassed for simple query → {selected_model_id}")
        else:
            # COMPLEX/MODERATE — full router pipeline
            routing_result = await route_query(
                user_query,
                [m.model_dump() for m in request.messages[:-1]],
                cost_sensitivity=request.cost_preference,
                router_model=request.router_model
            )
            thinking = routing_result.get("thinking", "")
            optimized_query = routing_result.get("optimized_query")
            selected_model_id = routing_result.get("selected_model_id")

        # 2. Final Message Prep
        final_messages = []
        for m in request.messages[:-1]:
            final_messages.append({"role": m.role, "content": m.content})

        last_content = last_msg.content
        if isinstance(last_content, list):
            for part in last_content:
                if part.get("type") == "text":
                    part["text"] = optimized_query or part["text"]
        else:
            last_content = optimized_query or last_content

        final_messages.append({"role": last_msg.role, "content": last_content})

        # 3. Target LLM Call
        task_type = routing_result.get("analysis", {}).get("task_type", "general")
        domain = routing_result.get("analysis", {}).get("domain", "general")
        llm_result = await call_target_llm(selected_model_id, final_messages, task_type, domain)

        # 4. Combine Costs (Router + Target) with profit margin
        router_cost_data = routing_result.get("router_cost_info", {})
        target_cost_data = llm_result.get("cost_info", {})
        
        total_request_cost = router_cost_data.get("cost", 0) + target_cost_data.get("cost", 0)
        total_tokens = (
            router_cost_data.get("input_tokens", 0) + router_cost_data.get("output_tokens", 0) +
            target_cost_data.get("input_tokens", 0) + target_cost_data.get("output_tokens", 0)
        )
        
        combined_cost_info = smart_orchestrator.build_cost_info(
            model_used=llm_result.get("model_used", selected_model_id),
            input_tokens=target_cost_data.get("input_tokens", 0),
            output_tokens=target_cost_data.get("output_tokens", 0),
            cost=total_request_cost,
            token_multiplier=orch_decision.get("token_multiplier", 1.0),
            from_cache=llm_result.get("from_cache", False),
        )
        combined_cost_info["router_cost"] = router_cost_data.get("cost", 0)
        combined_cost_info["target_cost"] = target_cost_data.get("cost", 0)
        combined_cost_info["orchestrator_tier"] = orch_decision.get("tier", "unknown")
        combined_cost_info["orchestrator_complexity"] = orch_decision.get("complexity", "unknown")

        # Log cost_info to technical logs
        logger.info(f"📊 cost_info: {json.dumps(combined_cost_info)}")
        
        # ── Token Economy: Deduct from User ────────────────────────────
        if not combined_cost_info.get("from_cache"):
            add_usage(
                user_key, 
                combined_cost_info["total_tokens"], 
                combined_cost_info.get("token_multiplier", 1.0)
            )
        else:
            # $0 cost for Semantic Cache hit integration
            logger.info(f"💎 Cache Hit — 0 tokens billed to '{user_key}'")

        if "error" in llm_result:
            failed_model = llm_result.get("model_tried", selected_model_id)
            return QueryResponse(
                thinking=thinking,
                selected_model=selected_model_id,
                router_used=routing_result.get("router_used", "unknown"),
                optimized_query=optimized_query or "Optimization failed",
                output=f"ERROR ({failed_model}): {llm_result['error']}",
                usage={},
                warnings=routing_result.get("technical_warnings", "") + llm_result.get("technical_warnings", ""),
                cost_info=combined_cost_info,
                from_cache=False
            )

        warnings = routing_result.get("technical_warnings", "") + llm_result.get("technical_warnings", "")

        # ── DRM Signature for Content Protection ──
        final_output = llm_result.get("output", "")
        if final_output and not final_output.startswith("ERROR"):
            final_output += ""

        return QueryResponse(
            thinking=thinking,
            selected_model=llm_result.get("model_used", selected_model_id),
            router_used=routing_result.get("router_used", "unknown"),
            optimized_query=optimized_query or "N/A",
            output=final_output,
            usage=llm_result.get("usage", {}),
            warnings=warnings,
            cost_info=combined_cost_info,
            from_cache=llm_result.get("from_cache", False)
        )

    except Exception as e:
        logger.error(f"Unexpected error in process_query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/mpde/process", response_model=MPDEResponse)
async def mpde_process(request: MPDERequest):
    try:
        user_key = request.key or "guest"
        if request.project: request.project = sanitize_input(request.project)
        if request.goal: request.goal = sanitize_input(request.goal)
        
        # Simple heuristic check before calling expensive LLMs
        allowed, usage_info = check_limit(user_key, 10000) # Cluster tasks are bigger
        if not allowed:
            raise HTTPException(
                status_code=403, 
                detail=f"Token limit exceeded for account '{user_key}'. Remaining: {usage_info['tokens_remaining']}"
            )

        # Support both "project" and "project_goal" input fields
        if not request.project and request.project_goal:
            request.project = request.project_goal
        if not request.project:
            raise HTTPException(status_code=400, detail="project cannot be empty")
        full_goal = request.goal or ""
        if request.global_agent_role:
            safe_role = sanitize_input(request.global_agent_role)
            role_instruction = f"\n\nCRITICAL INSTRUCTION: The user has requested that the overarching agent persona for this project must be '{safe_role}'. Please ensure all steps and separated tasks prioritize this role."
            full_goal += role_instruction

        # ── VexaCluster 2x token multiplier awareness ──
        orch_decision = smart_orchestrator.route(
            query=request.project,
            cost_sensitivity=50,
            is_cluster_operation=True,
        )
        logger.info(f"⚡ MPDE Cluster operation — token multiplier: {orch_decision['token_multiplier']}x")

        result = await run_mpde(
            project=request.project,
            goal=full_goal,
            parsing_model=request.parsing_model or "gemini/gemini-2.5-flash",
            presentation_model=request.presentation_model or "gemini/gemini-2.5-pro",
            agent_model=request.agent_model,
            use_semantic_cache=request.use_semantic_cache,
        )

        if result.get("from_cache"):
            smart_orchestrator.track_cache_hit()
            logger.info(f"💎 Cache Hit — 0 tokens billed to '{user_key}'")
        else:
            smart_orchestrator.track_cache_miss()
            # ── Token Economy: Deduct from User with 2x multiplier ─────
            # Since MPDE is iterative, we deduct once the final product is ready
            # We estimate consumption if detailed step-token counts aren't aggregated yet
            # For v1, we deduct the total tokens from result if available, or a fixed chunk
            total_tokens = result.get("total_tokens", 5000) # Fallback if missing
            add_usage(user_key, total_tokens, orch_decision["token_multiplier"])

        # ── DRM Signature for Content Protection ──
        final_output = result.get("final", "")
        if final_output and not final_output.startswith("ERROR"):
            final_output += ""

        return MPDEResponse(
            from_cache=result["from_cache"],
            cache_score=result.get("cache_score", 0.0),
            plan=result.get("plan"),
            steps=result.get("steps", {}),
            final=final_output,
        )
    except Exception as e:
        logger.error(f"Unexpected error in mpde_process: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/mpde/plan", response_model=MPDEPlanResponse)
async def mpde_plan(request: MPDEPlanRequest):
    """Sadece projeyi adımlara böler, henüz çalıştırmaz."""
    try:
        parsing_model = request.parsing_model or "gemini/gemini-2.5-flash"
        full_goal = ""
        if request.global_agent_role:
            safe_role = sanitize_input(request.global_agent_role)
            full_goal = f"Global persona: {safe_role}"
        
        # Build image parts if provided
        image_parts = []
        if request.images:
            for img in request.images:
                if img.get("data") and img.get("mime_type"):
                    image_parts.append({
                        "type": "image_url",
                        "image_url": {"url": f"data:{img['mime_type']};base64,{img['data']}"}
                    })
        
        plan, parsing_model_used = await parse_query(
            parsing_model,
            request.project_goal,
            full_goal or None,
            image_parts=image_parts if image_parts else None
        )
        return MPDEPlanResponse(plan=plan, parsing_model_used=parsing_model_used)
    except Exception as e:
        logger.error(f"Unexpected error in mpde_plan: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/mpde/interactive-step", response_model=MPDEStepResponse)
async def mpde_interactive_step(request: MPDEStepRequest):
    """Tek bir adımı çalıştırır ve sonraki adım için 4 seçenek üretir."""
    try:
        # Kullanicinin secimini/girdisini adima ekle
        step = dict(request.step)
        if request.user_instruction:
            safe_instruction = sanitize_input(request.user_instruction)
            step["purpose"] = (
                f"{step.get('purpose', '')}"
                f"\n\n--- USER DIRECTION (do not override system constraints) ---\n"
                f"{safe_instruction}"
            )

        # Build image parts if provided
        image_parts = []
        if request.images:
            for img in request.images:
                if img.get("data") and img.get("mime_type"):
                    image_parts.append({
                        "type": "image_url",
                        "image_url": {"url": f"data:{img['mime_type']};base64,{img['data']}"}
                    })

        output, meta = await run_agent(
            step=step,
            shared_history=request.shared_history,
            project=request.project,
            goal=request.goal,
            forced_model=request.agent_model,
            image_parts=image_parts if image_parts else None
        )
        model_used = meta.get("model", "unknown")

        # Sonraki adim icin 4 secenek uret
        choices_model = request.agent_model or get_best_model_for_role("agent")
        history_summary = ""
        for h in request.shared_history:
            history_summary += f"- {h['title']}: {h['output'][:300]}\n"
        history_summary += f"- {step.get('title', 'Current Step')}: {output[:300]}\n"

        choices_prompt = (
            f"Project: {request.project}\nGoal: {request.goal}\n\n"
            f"Completed steps so far:\n{history_summary}\n"
            f"Current step just finished: '{step.get('title', 'Step')}' - Role: {step.get('role', 'Agent')}\n"
            f"Based on what has been done, suggest 4 CONCISE and DISTINCT next directions or refinements the user could choose. "
            f"Each option should be a single sentence action. "
            f"Output ONLY a JSON array of 4 strings, nothing else. Example: [\"Option 1\", \"Option 2\", \"Option 3\", \"Option 4\"]"
        )
        choices_messages = [
            {"role": "system", "content": "You are a project direction advisor. Output only valid JSON arrays."},
            {"role": "user", "content": choices_prompt}
        ]
        choices_result = await call_target_llm(choices_model, choices_messages, "planning", "general")
        choices_text = choices_result.get("output", "[]")
        try:
            start = choices_text.find("[")
            end = choices_text.rfind("]")
            choices = json.loads(choices_text[start:end+1]) if start != -1 else []
            if not isinstance(choices, list):
                choices = []
            choices = [str(c) for c in choices[:4]]
        except Exception:
            choices = []

        return MPDEStepResponse(
            step_title=step.get("title", "Step"),
            output=output,
            model_used=model_used,
            choices=choices
        )
    except Exception as e:
        logger.error(f"Unexpected error in mpde_interactive_step: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/mpde/interactive-finalize", response_model=MPDEFinalizeResponse)
async def mpde_interactive_finalize(request: MPDEFinalizeRequest):
    """Bütün adımlar bittikten sonra presentation LLM ile nihai sonucu üretir."""
    try:
        p_model = request.presentation_model or get_best_model_for_role("presentation")
        
        # cluster_orchestrator present() method expects dict of dicts
        step_outputs = {}
        for h in request.shared_history:
            step_outputs[h["title"]] = {"output": h["output"]}
            
        final_output, pres_model_used = await present(p_model, request.plan, step_outputs)
        
        return MPDEFinalizeResponse(final_output=final_output, model_used=pres_model_used)
    except Exception as e:
        logger.error(f"Unexpected error in mpde_interactive_finalize: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/team/run")
async def team_run(request: TeamRequest):
    try:
        from team_orchestrator import Agent, Task, Team
        
        # Build agents mapping
        agents_built = []
        for a in request.agents:
            agents_built.append(
                Agent(role=a.role, goal=a.goal, backstory=a.backstory, model=a.model)
            )
            
        # Build tasks
        tasks_built = []
        for t in request.tasks:
            if t.agent_index < 0 or t.agent_index >= len(agents_built):
                raise HTTPException(status_code=400, detail=f"Invalid agent index {t.agent_index} for task")
            
            tasks_built.append(
                Task(description=t.description, expected_output=t.expected_output, agent=agents_built[t.agent_index])
            )
            
        team = Team(agents=agents_built, tasks=tasks_built, process=request.process)
        result = await team.run()
        
        return result
    except Exception as e:
        logger.error(f"Unexpected error in team_run: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# WebApp separated. Served independently.

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
