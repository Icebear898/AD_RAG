from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import uuid
import time
from datetime import datetime

from database import get_db
from models import DocumentResponse, DocumentUpload, Document
from services.document_processor import document_processor
from services.weaviate_service import weaviate_service
from config import settings

router = APIRouter(prefix="/api/documents", tags=["documents"])

@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a single document to the system"""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        file_ext = file.filename.split('.')[-1].lower()
        if file_ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400, 
                detail=f"File type {file_ext} not supported. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            )
        
        # Check file size
        file_content = await file.read()
        if len(file_content) > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400, 
                detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE / (1024*1024):.1f}MB"
            )
        
        # Create upload directory if it doesn't exist
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        filename = f"{file_id}.{file_ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        # Save file
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Create database record
        document = Document(
            filename=filename,
            original_filename=file.filename,
            file_path=file_path,
            file_size=len(file_content),
            file_type=file_ext,
            processing_status="pending"
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        
        # Process document asynchronously
        try:
            # Process document
            document.processing_status = "processing"
            db.commit()
            
            chunks = document_processor.process_document(file_path, file.filename, str(document.id))
            
            if chunks:
                # Upload to Weaviate
                success = weaviate_service.add_document_chunks(chunks)
                
                if success:
                    document.processing_status = "completed"
                    document.chunk_count = len(chunks)
                    document.weaviate_id = str(document.id)
                else:
                    document.processing_status = "error"
            else:
                document.processing_status = "error"
            
            db.commit()
            
        except Exception as e:
            document.processing_status = "error"
            db.commit()
            # Don't raise exception here, just log it
        
        return DocumentResponse(
            id=document.id,
            filename=document.filename,
            original_filename=document.original_filename,
            file_size=document.file_size,
            file_type=document.file_type,
            upload_date=document.upload_date,
            processing_status=document.processing_status,
            chunk_count=document.chunk_count
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload document: {str(e)}")

@router.post("/upload/batch", response_model=List[DocumentResponse])
async def upload_multiple_documents(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """Upload multiple documents at once"""
    try:
        if len(files) > 10:  # Limit batch size
            raise HTTPException(status_code=400, detail="Maximum 10 files per batch upload")
        
        results = []
        for file in files:
            try:
                result = await upload_document(file, db)
                results.append(result)
            except Exception as e:
                # Create error result for failed uploads
                error_result = DocumentResponse(
                    id=0,
                    filename="error",
                    original_filename=file.filename or "unknown",
                    file_size=0,
                    file_type="error",
                    upload_date=datetime.now(),
                    processing_status="error",
                    chunk_count=0
                )
                results.append(error_result)
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload documents: {str(e)}")

@router.get("/", response_model=List[DocumentResponse])
async def get_documents(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all uploaded documents"""
    try:
        documents = db.query(Document).offset(skip).limit(limit).all()
        
        return [
            DocumentResponse(
                id=doc.id,
                filename=doc.filename,
                original_filename=doc.original_filename,
                file_size=doc.file_size,
                file_type=doc.file_type,
                upload_date=doc.upload_date,
                processing_status=doc.processing_status,
                chunk_count=doc.chunk_count
            )
            for doc in documents
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get documents: {str(e)}")

@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: int, db: Session = Depends(get_db)):
    """Get a specific document"""
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return DocumentResponse(
            id=document.id,
            filename=document.filename,
            original_filename=document.original_filename,
            file_size=document.file_size,
            file_type=document.file_type,
            upload_date=document.upload_date,
            processing_status=document.processing_status,
            chunk_count=document.chunk_count
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get document: {str(e)}")

@router.delete("/{document_id}")
async def delete_document(document_id: int, db: Session = Depends(get_db)):
    """Delete a document and its data from Weaviate"""
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Delete from Weaviate if it exists there
        if document.weaviate_id:
            weaviate_service.delete_document(document.weaviate_id)
        
        # Delete physical file
        if os.path.exists(document.file_path):
            os.unlink(document.file_path)
        
        # Delete from database
        db.delete(document)
        db.commit()
        
        return {"message": "Document deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete document: {str(e)}")

@router.post("/{document_id}/reprocess")
async def reprocess_document(document_id: int, db: Session = Depends(get_db)):
    """Reprocess a document"""
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Delete existing data from Weaviate
        if document.weaviate_id:
            weaviate_service.delete_document(document.weaviate_id)
        
        # Update status
        document.processing_status = "processing"
        document.chunk_count = 0
        db.commit()
        
        # Reprocess document
        chunks = document_processor.process_document(
            document.file_path, 
            document.original_filename, 
            str(document.id)
        )
        
        if chunks:
            # Upload to Weaviate
            success = weaviate_service.add_document_chunks(chunks)
            
            if success:
                document.processing_status = "completed"
                document.chunk_count = len(chunks)
                document.weaviate_id = str(document.id)
            else:
                document.processing_status = "error"
        else:
            document.processing_status = "error"
        
        db.commit()
        
        return {"message": "Document reprocessed successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to reprocess document: {str(e)}")

@router.get("/stats/summary")
async def get_document_stats(db: Session = Depends(get_db)):
    """Get document statistics"""
    try:
        # Use simpler queries without db.func
        total_docs = db.query(Document).count()
        completed_docs = db.query(Document).filter(Document.processing_status == "completed").count()
        processing_docs = db.query(Document).filter(Document.processing_status == "processing").count()
        error_docs = db.query(Document).filter(Document.processing_status == "error").count()
        
        # Calculate total size manually
        docs = db.query(Document).all()
        total_size = sum(doc.file_size for doc in docs) if docs else 0
        total_chunks = sum(doc.chunk_count for doc in docs) if docs else 0
        
        return {
            "total_documents": total_docs,
            "completed_documents": completed_docs,
            "processing_documents": processing_docs,
            "error_documents": error_docs,
            "total_size_mb": round(total_size / (1024 * 1024), 2) if total_size else 0,
            "total_chunks": total_chunks
        }
        
    except Exception as e:
        # Return default values instead of error
        return {
            "total_documents": 0,
            "completed_documents": 0,
            "processing_documents": 0,
            "error_documents": 0,
            "total_size_mb": 0,
            "total_chunks": 0
        }
