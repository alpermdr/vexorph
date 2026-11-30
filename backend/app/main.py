import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse
from app.api.v1.api import api_router
from app.db.models import init_db
from logging_config import logger

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIST = os.path.join(os.path.dirname(BASE_DIR), "frontend", "dist")
FRONTEND_PUBLIC = os.path.join(os.path.dirname(BASE_DIR), "frontend", "public")

app = FastAPI(
    title="Vexorph API",
    description="Modernized Intelligent LLM Routing Backend",
    version="2.0"
)

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost,http://127.0.0.1",
    ).split(",")
    if origin.strip()
]
# Wildcard origin and credentials are mutually exclusive by spec.
ALLOW_CREDENTIALS = "*" not in CORS_ORIGINS

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=ALLOW_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    logger.info("🚀 Vexorph Backend Modernization booting up...")
    init_db()
    logger.info("✅ Database initialized (SQLModel)")

app.include_router(api_router, prefix="/api")

@app.get("/health")
async def health():
    return {"status": "running", "version": "2.0", "engine": "FastAPI + SQLModel"}

if os.path.isdir(FRONTEND_DIST):
    logger.info(f"📦 Mounting frontend production build from: {FRONTEND_DIST}")
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa_fallback(full_path: str):
        if full_path == "api" or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not Found")
        index_path = os.path.join(FRONTEND_DIST, "index.html")
        if os.path.isfile(index_path):
            return FileResponse(index_path)
        return {"status": "running", "version": "2.0", "tip": "Frontend not built yet: run 'cd frontend && npm run build'"}
elif os.path.isdir(FRONTEND_PUBLIC):
    logger.info(f"📁 Frontend build not found. Run 'cd frontend && npm install && npm run dev' for development mode")
    @app.get("/", include_in_schema=False)
    async def root_info():
        return {
            "status": "running",
            "version": "2.0",
            "engine": "FastAPI + SQLModel",
            "frontend_status": "dev_mode_required",
            "docs": "/docs",
            "health": "/health",
            "commands": {
                "install": "cd vexorph_v1/frontend && npm install",
                "dev": "cd vexorph_v1/frontend && npm run dev",
                "build": "cd vexorph_v1/frontend && npm run build"
            }
        }
else:
    @app.get("/", include_in_schema=False)
    async def root():
        return {"status": "running", "version": "2.0", "engine": "FastAPI + SQLModel", "docs": "/docs"}
