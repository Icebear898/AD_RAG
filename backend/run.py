#!/usr/bin/env python3
"""
Advanced Multimodal RAG Application
Main entry point for the FastAPI backend
"""

import uvicorn
import os
from app.main import app

if __name__ == "__main__":
    # Get configuration from environment variables
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "true").lower() == "true"
    
    print(f"Starting Advanced Multimodal RAG API on {host}:{port}")
    print("Make sure to set the following environment variables:")
    print("- WEAVIATE_URL")
    print("- WEAVIATE_API_KEY") 
    print("- GEMINI_API_KEY")
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )
