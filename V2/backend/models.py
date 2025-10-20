from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

Base = declarative_base()

# Database Models
class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    rag_type = Column(String, nullable=False)  # "weaviate" or "file"
    message_count = Column(Integer, default=0)

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, nullable=False, index=True)
    role = Column(String, nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    message_metadata = Column(Text)  # JSON string for additional data

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String, nullable=False)
    upload_date = Column(DateTime(timezone=True), server_default=func.now())
    processing_status = Column(String, default="pending")  # pending, processing, completed, error
    weaviate_id = Column(String)  # ID in Weaviate if uploaded there
    chunk_count = Column(Integer, default=0)

# Pydantic Models for API
class ChatMessageCreate(BaseModel):
    role: str
    content: str
    session_id: Optional[int] = None
    metadata: Optional[str] = None

class ChatMessageResponse(BaseModel):
    id: int
    role: str
    content: str
    timestamp: datetime
    message_metadata: Optional[str] = None

class ChatSessionCreate(BaseModel):
    title: str
    rag_type: str

class ChatSessionResponse(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    rag_type: str
    message_count: int

class DocumentUpload(BaseModel):
    filename: str
    file_size: int
    file_type: str

class DocumentResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    file_size: int
    file_type: str
    upload_date: datetime
    processing_status: str
    chunk_count: int

class ChatRequest(BaseModel):
    message: str
    use_weaviate: bool = True
    session_id: Optional[int] = None
    file_upload: Optional[str] = None  # Base64 encoded file if not using Weaviate

class ChatResponse(BaseModel):
    message: str
    session_id: int
    sources: Optional[List[dict]] = None
    processing_time: Optional[float] = None

class RAGSearchRequest(BaseModel):
    query: str
    use_hybrid_search: bool = True
    top_k: int = 5
    rerank: bool = True

class RAGSearchResponse(BaseModel):
    results: List[dict]
    query_time: float
    total_results: int
