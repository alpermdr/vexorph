import os
from fastapi import APIRouter, HTTPException
from app.schemas.pydantic_models import SettingsRequest
from app.core.security import update_env
from config import ModelInfo, upsert_model, remove_model, get_model_overrides_json, get_default_model_ids, get_override_model_ids
from cost_tracker import cost_tracker
from cache_manager import cache_manager
from smart_orchestrator import smart_orchestrator
from logging_config import logger
from datetime import datetime

router = APIRouter()
startup_time = datetime.now()

@router.get("/settings")
async def get_settings():
    api_key_status = {
        "gemini_api_key": bool(os.getenv("GEMINI_API_KEY")),
        "anthropic_api_key": bool(os.getenv("ANTHROPIC_API_KEY"))
    }
    return {
        "api_key_status": api_key_status,
        "settings": {
            "api_base": os.getenv("API_BASE", ""),
            "gemini_key": "****" if os.getenv("GEMINI_API_KEY") else "",
            "anthropic_key": "****" if os.getenv("ANTHROPIC_API_KEY") else ""
        }
    }

@router.post("/settings")
async def save_settings(settings: SettingsRequest):
    try:
        updated_keys = {}
        if settings.gemini_api_key is not None:
            updated_keys["GEMINI_API_KEY"] = settings.gemini_api_key
        if settings.anthropic_api_key is not None:
            updated_keys["ANTHROPIC_API_KEY"] = settings.anthropic_api_key
        if settings.api_base is not None:
            updated_keys["API_BASE"] = settings.api_base
        
        if updated_keys:
            for k, v in updated_keys.items():
                os.environ[k] = v
            update_env(updated_keys)
            
        return {"status": "success", "message": "Settings saved"}
    except Exception as e:
        logger.error(f"Error saving settings: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    uptime = datetime.now() - startup_time
    return {"status": "healthy", "uptime": str(uptime)}

@router.get("/stats")
async def get_stats():
    return cost_tracker.get_session_stats()

@router.post("/cache/clear")
async def clear_cache():
    cache_manager.clear_all()
    return {"status": "success"}

@router.get("/orchestrator/stats")
async def orchestrator_stats():
    return smart_orchestrator.get_stats()
