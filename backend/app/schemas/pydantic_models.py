from typing import List, Optional, Union, Dict, Any, Literal
from pydantic import BaseModel, ConfigDict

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

class SettingsRequest(BaseModel):
    gemini_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    deepseek_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None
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
    session_uuid: Optional[str] = None
    images: Optional[List[Dict[str, str]]] = None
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
    images: Optional[List[Dict[str, str]]] = None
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
    user_instruction: Optional[str] = None
    images: Optional[List[Dict[str, str]]] = None
    model_config = ConfigDict(extra="ignore")

class MPDEStepResponse(BaseModel):
    step_title: str
    output: str
    model_used: str
    choices: List[str] = []

class MPDEFinalizeRequest(BaseModel):
    project: str
    goal: str
    plan: Dict[str, Any]
    shared_history: List[Dict[str, str]]
    presentation_model: Optional[str] = None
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
    process: Literal["sequential", "parallel"] = "sequential"
    session_uuid: Optional[str] = None

# ── Chat & ChatMessage (Sohbet Kaydetme) ──────────────────────────────

class ChatMessageOut(BaseModel):
    id: Optional[int] = None
    role: str
    content: str = ""
    warnings: str = ""
    meta_model: str = ""
    meta_router: str = ""
    meta_from_cache: bool = False
    meta_usage: Dict[str, Any] = {}
    is_error: bool = False
    order_index: int = 0
    created_at: Optional[str] = None

class ChatCreate(BaseModel):
    title: Optional[str] = None
    session_uuid: Optional[str] = None
    selected_model: Optional[str] = None
    router_logic: Optional[str] = None
    messages: List[ChatMessageOut] = []
    model_config = ConfigDict(extra="ignore")

class ChatUpdate(BaseModel):
    title: Optional[str] = None
    selected_model: Optional[str] = None
    router_logic: Optional[str] = None
    is_pinned: Optional[bool] = None
    is_archived: Optional[bool] = None
    messages: Optional[List[ChatMessageOut]] = None   # Tam mesaj listesini güncelle
    model_config = ConfigDict(extra="ignore")

class ChatOut(BaseModel):
    id: int
    title: str
    summary: str
    user_id: Optional[int] = None
    session_uuid: str = ""
    selected_model: str = ""
    router_logic: str = "balanced"
    messages_count: int = 0
    is_pinned: bool = False
    is_archived: bool = False
    created_at: str
    updated_at: str
    messages: List[ChatMessageOut] = []

class ChatListItem(BaseModel):
    id: int
    title: str
    summary: str
    selected_model: str = ""
    router_logic: str = "balanced"
    messages_count: int = 0
    is_pinned: bool = False
    is_archived: bool = False
    created_at: str
    updated_at: str
