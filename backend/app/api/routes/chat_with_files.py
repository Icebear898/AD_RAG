import uuid
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import List

from app.models.chat import ChatResponse

router = APIRouter()

@router.post("/chat-with-files", response_model=ChatResponse)
async def chat_with_files(
    message: str = Form(""),
    session_id: str = Form(""),
    files: List[UploadFile] = File(...)
):
    """Chat endpoint that accepts files along with message"""
    
    # Import services here to ensure they're initialized
    from app.services.document_service import process_document
    from app.services.hybrid_search_service import adaptive_hybrid_search
    
    # Generate session ID if not provided
    session_id = session_id or str(uuid.uuid4())
    
    try:
        # Process uploaded files first
        uploaded_docs = []
        for file in files:
            if file.size > 50 * 1024 * 1024:  # 50MB limit
                raise HTTPException(
                    status_code=413, 
                    detail=f"File {file.filename} too large. Maximum size is 50MB"
                )
            
            file_content = await file.read()
            result = process_document(file_content, file.filename, file.content_type)
            uploaded_docs.append(result)
        
        # Use adaptive hybrid search with files
        response_data = adaptive_hybrid_search(
            message, 
            uploaded_files=uploaded_docs if uploaded_docs else None,
            limit=5
        )
        
        return ChatResponse(
            response=response_data["response"],
            session_id=session_id,
            sources=response_data["sources"],
            reasoning=response_data["reasoning"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat request with files: {str(e)}")
