import re
from fastapi import APIRouter, HTTPException, Depends
from app.schemas.pydantic_models import QueryRequest, QueryResponse, Message
from app.core.security import sanitize_input
from token_manager import check_limit, add_usage
from smart_orchestrator import smart_orchestrator
from router import route_query
from llm_manager import call_target_llm
from cost_tracker import cost_tracker
from logging_config import logger

router = APIRouter()

@router.post("/process", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    try:
        user_key = sanitize_input(request.key) or "guest"
        
        if request.message and not request.messages:
            request.messages = [Message(role="user", content=request.message)]
            
        allowed, usage_info = check_limit(user_key, 2000)
        if not allowed:
            raise HTTPException(status_code=403, detail="Token limit exceeded")
            
        last_msg = request.messages[-1]
        user_query = last_msg.content if isinstance(last_msg.content, str) else ""

        # Simplified logic for now, maintaining compatibility with existing modules
        word_count = len(user_query.split())
        has_code = bool(re.search(r'```|def |function |class ', user_query))
        
        orch_decision = smart_orchestrator.route(
            query=user_query,
            has_code=has_code,
            word_count=word_count,
            cost_sensitivity=request.cost_preference
        )

        if request.respondent_model:
            selected_model_id = request.respondent_model
            thinking = "Direct mode enabled."
            optimized_query = user_query
            router_used = "none"
        else:
            routing_result = await route_query(
                user_query,
                [m.model_dump() for m in request.messages[:-1]],
                cost_sensitivity=request.cost_preference
            )
            selected_model_id = routing_result.get("selected_model_id")
            thinking = routing_result.get("thinking", "")
            optimized_query = routing_result.get("optimized_query")
            router_used = routing_result.get("router_used", "default")

        # Call target LLM
        response_data = await call_target_llm(
            selected_model_id,
            optimized_query,
            [m.model_dump() for m in request.messages[:-1]]
        )

        # Track usage with model-specific credits
        add_usage(user_key, response_data.get("usage", {}).get("total_tokens", 0), selected_model_id)
        
        return QueryResponse(
            thinking=thinking,
            selected_model=selected_model_id,
            router_used=router_used,
            optimized_query=optimized_query,
            output=response_data.get("output", ""),
            usage=response_data.get("usage", {}),
            cost_info=response_data.get("cost_info", {})
        )
    except Exception as e:
        logger.error(f"Error in process_query: {e}")
        raise HTTPException(status_code=500, detail=str(e))
