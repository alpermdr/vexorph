from typing import List, Optional, Union, Dict, Any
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
    key: Optional[str] = None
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
    key: Optional[str] = None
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
    key: Optional[str] = None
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
    key: Optional[str] = None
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
    key: Optional[str] = None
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
    key: Optional[str] = None

class PurchaseRequest(BaseModel):
    tier: str = "starter"
