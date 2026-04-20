from fastapi import APIRouter
from app.api.v1.endpoints import auth, chat, settings, team

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/api", tags=["auth"])
api_router.include_router(settings.router, prefix="/api", tags=["settings"])
api_router.include_router(team.router, prefix="/api", tags=["team"])
api_router.include_router(chat.router, tags=["chat"])

# Add legacy or direct paths if needed
api_router.include_router(settings.router, tags=["system"]) 
