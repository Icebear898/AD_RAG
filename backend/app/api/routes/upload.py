from fastapi import APIRouter, HTTPException, UploadFile, File

from app.models.upload import DocumentUploadResponse
from app.core.config import settings

router = APIRouter()

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload and process documents"""
    
    # Import service here to ensure it's initialized
    from app.services.document_service import process_document
    
    try:
        # Check file size
        file_content = await file.read()
        if len(file_content) > settings.max_file_size:
            raise HTTPException(
                status_code=413, 
                detail=f"File too large. Maximum size is {settings.max_file_size} bytes"
            )
        
        # Process document
        result = process_document(file_content, file.filename, file.content_type)
        
        return DocumentUploadResponse(
            document_id=result["document_id"],
            message=result["message"],
            pages_processed=result["pages_processed"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")
