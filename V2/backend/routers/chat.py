from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from typing import List, Optional
import time
import base64
import tempfile
import os
import logging

from database import get_db
from models import (
    ChatRequest, ChatResponse, ChatMessageCreate, ChatMessageResponse,
    ChatSessionCreate, ChatSessionResponse, ChatSession, ChatMessage
)
from services.weaviate_service import weaviate_service
from services.gemini_service import gemini_service
from services.document_processor import document_processor
from config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])

@router.post("/sessions", response_model=ChatSessionResponse)
async def create_chat_session(
    session_data: ChatSessionCreate,
    db: Session = Depends(get_db)
):
    """Create a new chat session"""
    try:
        db_session = ChatSession(
            title=session_data.title,
            rag_type=session_data.rag_type
        )
        db.add(db_session)
        db.commit()
        db.refresh(db_session)
        
        return ChatSessionResponse(
            id=db_session.id,
            title=db_session.title,
            created_at=db_session.created_at,
            updated_at=db_session.updated_at,
            rag_type=db_session.rag_type,
            message_count=db_session.message_count
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create chat session: {str(e)}")

@router.get("/sessions", response_model=List[ChatSessionResponse])
async def get_chat_sessions(db: Session = Depends(get_db)):
    """Get all chat sessions"""
    try:
        sessions = db.query(ChatSession).order_by(ChatSession.updated_at.desc()).all()
        return [
            ChatSessionResponse(
                id=session.id,
                title=session.title,
                created_at=session.created_at,
                updated_at=session.updated_at,
                rag_type=session.rag_type,
                message_count=session.message_count
            )
            for session in sessions
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chat sessions: {str(e)}")

@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(session_id: int, db: Session = Depends(get_db)):
    """Get a specific chat session"""
    try:
        session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        return ChatSessionResponse(
            id=session.id,
            title=session.title,
            created_at=session.created_at,
            updated_at=session.updated_at,
            rag_type=session.rag_type,
            message_count=session.message_count
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chat session: {str(e)}")

@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
async def get_chat_messages(session_id: int, db: Session = Depends(get_db)):
    """Get messages for a specific chat session"""
    try:
        messages = db.query(ChatMessage).filter(
            ChatMessage.session_id == session_id
        ).order_by(ChatMessage.timestamp.asc()).all()
        
        return [
            ChatMessageResponse(
                id=message.id,
                role=message.role,
                content=message.content,
                timestamp=message.timestamp,
                message_metadata=message.message_metadata
            )
            for message in messages
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chat messages: {str(e)}")

@router.post("/send", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """Send a message and get AI response"""
    start_time = time.time()
    
    try:
        # Create or get chat session
        if request.session_id:
            session = db.query(ChatSession).filter(ChatSession.id == request.session_id).first()
            if not session:
                raise HTTPException(status_code=404, detail="Chat session not found")
        else:
            # Create new session
            session = ChatSession(
                title=request.message[:50] + "..." if len(request.message) > 50 else request.message,
                rag_type="weaviate" if request.use_weaviate else "file"
            )
            db.add(session)
            db.commit()
            db.refresh(session)
        
        # Save user message
        user_message = ChatMessage(
            session_id=session.id,
            role="user",
            content=request.message,
            message_metadata=f'{{"use_weaviate": {str(request.use_weaviate).lower()}}}'
        )
        db.add(user_message)
        
        # Process the request
        ai_response = ""
        sources = []
        
        if request.use_weaviate:
            # Use Weaviate RAG
            ai_response, sources = await process_weaviate_query(request.message)
        else:
            # Use file upload RAG
            ai_response, sources = await process_file_query(request.message, request.file_upload)
        
        # Save AI response
        ai_message = ChatMessage(
            session_id=session.id,
            role="assistant",
            content=ai_response,
            message_metadata=f'{{"sources": {len(sources)}, "processing_time": {time.time() - start_time}}}'
        )
        db.add(ai_message)
        
        # Update session
        session.message_count += 2  # User + AI message
        session.updated_at = func.now()
        
        db.commit()
        
        return ChatResponse(
            message=ai_response,
            session_id=session.id,
            sources=sources,
            processing_time=time.time() - start_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to process message: {str(e)}")

async def process_weaviate_query(query: str) -> tuple[str, List[dict]]:
    """Process query using Weaviate RAG"""
    try:
        # Perform hybrid search
        search_results = weaviate_service.hybrid_search(
            query=query,
            top_k=settings.TOP_K_RESULTS,
            alpha=0.5,  # Balance between semantic and keyword search
            rerank=True
        )
        
        # Generate response using RAG
        response = weaviate_service.rag_generate(query, search_results)
        
        # Format sources
        sources = []
        for result in search_results[:3]:  # Top 3 sources
            sources.append({
                "filename": result.get("filename", "Unknown"),
                "chunk_index": result.get("chunk_index", 0),
                "score": result.get("score", 0),
                "preview": result.get("content", "")[:200] + "..."
            })
        
        return response, sources
        
    except Exception as e:
        logger.error(f"Weaviate query processing failed: {e}")
        return "I apologize, but I'm having trouble accessing the knowledge base right now.", []

async def process_file_query(query: str, file_data: Optional[str]) -> tuple[str, List[dict]]:
    """Process query using uploaded file"""
    try:
        if not file_data:
            return "Please upload a file to analyze.", []
        
        # Decode base64 file data
        file_bytes = base64.b64decode(file_data.split(',')[1] if ',' in file_data else file_data)
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            temp_file.write(file_bytes)
            temp_file_path = temp_file.name
        
        try:
            # Process the document
            filename = "uploaded_document.pdf"
            document_id = f"temp_{int(time.time())}"
            
            chunks = document_processor.process_document(temp_file_path, filename, document_id)
            
            if not chunks:
                return "I couldn't extract any content from the uploaded file.", []
            
            # Search through chunks (simple keyword search)
            relevant_chunks = []
            query_lower = query.lower()
            
            for chunk in chunks:
                content_lower = chunk['content'].lower()
                if any(word in content_lower for word in query_lower.split()):
                    relevant_chunks.append(chunk)
            
            # If no relevant chunks found, use first few chunks
            if not relevant_chunks:
                relevant_chunks = chunks[:3]
            
            # Generate response using Gemini
            response = gemini_service.rag_generate(query, relevant_chunks, use_images=True)
            
            # Format sources
            sources = []
            for chunk in relevant_chunks[:3]:
                sources.append({
                    "filename": chunk.get("filename", "Uploaded Document"),
                    "chunk_index": chunk.get("chunk_index", 0),
                    "preview": chunk.get("content", "")[:200] + "..."
                })
            
            return response, sources
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except Exception as e:
        logger.error(f"File query processing failed: {e}")
        return "I apologize, but I'm having trouble processing the uploaded file right now.", []

@router.delete("/sessions/{session_id}")
async def delete_chat_session(session_id: int, db: Session = Depends(get_db)):
    """Delete a chat session and all its messages"""
    try:
        # Delete messages first
        db.query(ChatMessage).filter(ChatMessage.session_id == session_id).delete()
        
        # Delete session
        session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        db.delete(session)
        db.commit()
        
        return {"message": "Chat session deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete chat session: {str(e)}")

@router.post("/sessions/{session_id}/messages", response_model=ChatMessageResponse)
async def add_message_to_session(
    session_id: int,
    message_data: ChatMessageCreate,
    db: Session = Depends(get_db)
):
    """Add a message to an existing chat session"""
    try:
        # Verify session exists
        session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        # Create message
        message = ChatMessage(
            session_id=session_id,
            role=message_data.role,
            content=message_data.content,
            message_metadata=message_data.metadata
        )
        db.add(message)
        
        # Update session message count
        session.message_count += 1
        session.updated_at = func.now()
        
        db.commit()
        db.refresh(message)
        
        return ChatMessageResponse(
            id=message.id,
            role=message.role,
            content=message.content,
            timestamp=message.timestamp,
            message_metadata=message.message_metadata
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to add message: {str(e)}")
