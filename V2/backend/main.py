from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
import logging

from config import settings
from database import create_tables
from routers import chat, documents, search

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting Advanced Multimodal RAG API...")
    
    # Create database tables
    create_tables()
    logger.info("Database tables created")
    
    # Create upload directory
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    logger.info(f"Upload directory created: {settings.UPLOAD_DIR}")
    
    # Test connections
    try:
        from services.weaviate_service import weaviate_service
        if weaviate_service.client.is_ready():
            logger.info("Weaviate connection successful")
        else:
            logger.warning("Weaviate connection failed")
    except Exception as e:
        logger.error(f"Weaviate connection error: {e}")
        logger.error("Please check your WEAVIATE_URL and WEAVIATE_API_KEY in the .env file")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Advanced Multimodal RAG API...")
    try:
        from services.weaviate_service import weaviate_service
        weaviate_service.close()
        logger.info("Weaviate connection closed")
    except:
        pass

# Create FastAPI app
app = FastAPI(
    title="Advanced Multimodal RAG API",
    description="A comprehensive RAG system with Weaviate integration, multimodal document processing, and Gemini 2.0 Flash",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS + ["http://localhost:8080", "http://127.0.0.1:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for uploads
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Include routers
app.include_router(chat.router)
app.include_router(documents.router)
app.include_router(search.router)

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Advanced Multimodal RAG API",
        "version": "1.0.0",
        "description": "A comprehensive RAG system with Weaviate integration, multimodal document processing, and Gemini 2.0 Flash",
        "endpoints": {
            "chat": "/api/chat",
            "documents": "/api/documents",
            "search": "/api/search"
        },
        "features": [
            "Weaviate Cloud Integration",
            "Hybrid Search with Reranking",
            "Multimodal Document Processing",
            "Gemini 2.0 Flash Integration",
            "Chat History Management",
            "Batch Document Upload"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        from services.weaviate_service import weaviate_service
        
        weaviate_status = "connected" if weaviate_service.client.is_ready() else "disconnected"
        
        return {
            "status": "healthy",
            "timestamp": "2024-01-01T00:00:00Z",
            "services": {
                "weaviate": weaviate_status,
                "database": "connected",
                "file_system": "accessible"
            },
            "configuration": {
                "max_file_size_mb": settings.MAX_FILE_SIZE / (1024 * 1024),
                "upload_dir": settings.UPLOAD_DIR,
                "chunk_size": settings.CHUNK_SIZE,
                "top_k_results": settings.TOP_K_RESULTS
            }
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": "2024-01-01T00:00:00Z"
        }

@app.get("/api/status")
async def api_status():
    """Detailed API status"""
    try:
        from services.weaviate_service import weaviate_service
        
        # Check Weaviate
        weaviate_info = {
            "connected": weaviate_service.client.is_ready(),
            "url": settings.WEAVIATE_URL,
            "collection": "MultimodalDocuments"
        }
        
        # Check upload directory
        upload_dir_info = {
            "exists": os.path.exists(settings.UPLOAD_DIR),
            "path": settings.UPLOAD_DIR,
            "writable": os.access(settings.UPLOAD_DIR, os.W_OK)
        }
        
        return {
            "api_version": "1.0.0",
            "weaviate": weaviate_info,
            "upload_directory": upload_dir_info,
            "features_enabled": {
                "hybrid_search": True,
                "reranking": True,
                "multimodal_processing": True,
                "gemini_integration": bool(settings.GEMINI_API_KEY),
                "chat_history": True,
                "batch_upload": True
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Status check failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )