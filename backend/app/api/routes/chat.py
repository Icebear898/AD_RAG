import uuid
from fastapi import APIRouter, HTTPException

from app.models.chat import ChatMessage, ChatResponse

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(message_data: ChatMessage):
    """Main chat endpoint with multimodal RAG"""
    
    # Import services here to ensure they're initialized
    from app.services.hybrid_search_service import adaptive_hybrid_search
    
    # Generate session ID if not provided
    session_id = message_data.session_id or str(uuid.uuid4())
    
    try:
        # Use adaptive hybrid search
        response_data = adaptive_hybrid_search(
            message_data.message, 
            limit=5
        )
        
        return ChatResponse(
            response=response_data["response"],
            session_id=session_id,
            sources=response_data["sources"],
            reasoning=response_data["reasoning"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat request: {str(e)}")
