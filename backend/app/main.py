import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.api import api_router
from app.db.models import init_db
from logging_config import logger

app = FastAPI(
    title="Vexorph API",
    description="Modernized Intelligent LLM Routing Backend",
    version="2.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    logger.info("🚀 Vexorph Backend Modernization booting up...")
    init_db()
    logger.info("✅ Database initialized (SQLModel)")

# Include Routers
app.include_router(api_router)

@app.get("/")
async def root():
    return {"status": "running", "version": "2.0", "engine": "FastAPI + SQLModel"}
