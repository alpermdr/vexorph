import asyncio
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
        
    async def run(self) -> Dict[str, Any]:
        """
        Executes the tasks sequentially, sharing context between them.
        """
        shared_history = ""
        step_outputs = []
        final_output = ""
        
        for idx, task in enumerate(self.tasks):
            agent = task.agent
            
            system_prompt = (
                f"Role: {_clean(agent.role)}\n"
                f"Goal: {_clean(agent.goal)}\n"
                f"Backstory: {_clean(agent.backstory)}\n"
                f"--- SHARED CONTEXT FROM PREVIOUS TASKS ---\n"
                f"The following tasks have been completed so far:\n"
            )
            
            if not shared_history:
                system_prompt += "No previous tasks completed yet.\n"
            else:
                system_prompt += shared_history
                
            system_prompt += (
                f"-----------------------------------------\n\n"
                f"Your Task: {task.description}\n"
                f"Expected Output: {task.expected_output}\n\n"
                f"Instructions:\n"
                f"1. You MUST ONLY perform tasks strictly within the scope of your assigned Role ({agent.role}).\n"
                f"2. Ensure your output is direct, actionable, and strictly fulfills your expected output.\n"
                f"3. Do not break character.\n"
            )
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Complete your task and provide the expected output."}
            ]
            
            # Determine which model to use. If agent has a pinned model, use it.
            # Otherwise use our DPE performance tracker to select the best model.
            model_to_use = agent.model or select_model_for_step({"type": "execution", "role": agent.role})
            
            # Execute LLM Call
            result = await call_target_llm(model_to_use, messages, "execution", "general")
            if result.get("error"):
                raise RuntimeError(result["error"])
            task_output = result.get("output", "")
            task.output = task_output
            
            step_outputs.append({
                "task": task.description,
                "agent_role": agent.role,
                "model_used": result.get("model_used", model_to_use),
                "output": task_output
            })
            
            # Append to shared history (truncate if it gets too large)
            snippet = task_output if len(task_output) < 1500 else task_output[:1500] + "\n...[truncated]"
            shared_history += f"\n[Task {idx+1} Output by {agent.role}]\n{snippet}\n"
            
            final_output = task_output
            
        return {
            "status": "success",
            "final_output": final_output,
            "tasks": step_outputs
        }


async def run_team(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Adapt the API payload into Team/Task objects and execute them.
    """
    raw_agents = payload.get("agents", []) or []
    raw_tasks = payload.get("tasks", []) or []
    process = payload.get("process", "sequential")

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
