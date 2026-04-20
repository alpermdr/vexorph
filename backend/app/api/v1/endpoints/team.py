from fastapi import APIRouter, HTTPException, Depends
from app.schemas.pydantic_models import TeamRequest
from team_orchestrator import Team, Agent, Task
from logging_config import logger

router = APIRouter()

@router.post("/team/run")
async def execute_team_swarm(request: TeamRequest):
    try:
        # Convert Pydantic request models to internal orchestrator models
        agents = [Agent(**a.model_dump()) for a in request.agents]
        tasks = []
        for t in request.tasks:
            agent = agents[t.agent_index]
            tasks.append(Task(description=t.description, expected_output=t.expected_output, agent=agent))
        
        team = Team(agents=agents, tasks=tasks, process=request.process)
        result = await team.run()
        return {"status": "success", "results": result}
    except Exception as e:
        logger.error(f"Error in team execution: {e}")
        raise HTTPException(status_code=500, detail=str(e))
