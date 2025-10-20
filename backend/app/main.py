import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_weaviate
from app.api.routes import chat, upload, health, chat_with_files
from app.services.ai_service import init_gemini, init_embedding_model

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize all services on startup and cleanup on shutdown"""
    # Startup
    try:
        init_weaviate()
        init_gemini()
        init_embedding_model()
        print("All services initialized successfully")
    except Exception as e:
        print(f"Error during startup: {e}")
        # Don't raise to allow the app to start in mock mode
    
    yield
    
    # Shutdown
    from app.core.database import weaviate_client
    if weaviate_client:
        weaviate_client.close()

app = FastAPI(
    title="Advanced Multimodal RAG",
    description="A sophisticated RAG system with multimodal capabilities",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(upload.router, prefix="/api", tags=["upload"])
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(chat_with_files.router, prefix="/api", tags=["chat-with-files"])

@app.get("/")
async def root():
    return {
        "message": "Advanced Multimodal RAG API",
        "status": "running",
        "version": "1.0.0"
    }
