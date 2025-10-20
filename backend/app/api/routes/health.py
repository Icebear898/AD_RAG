from fastapi import APIRouter
from app.core.database import weaviate_client
from app.services.ai_service import gemini_client, embedding_model

router = APIRouter()

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    
    status = {
        "weaviate": weaviate_client.is_ready() if weaviate_client else False,
        "gemini": gemini_client is not None,
        "embedding_model": embedding_model is not None
    }
    
    return {
        "status": "healthy" if all(status.values()) else "degraded", 
        "services": status
    }
