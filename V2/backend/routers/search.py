from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import time

from database import get_db
from models import RAGSearchRequest, RAGSearchResponse
from services.weaviate_service import weaviate_service
from config import settings

router = APIRouter(prefix="/api/search", tags=["search"])

@router.post("/rag", response_model=RAGSearchResponse)
async def rag_search(request: RAGSearchRequest):
    """Perform RAG search with hybrid search and reranking"""
    try:
        import time
        start_time = time.time()
        
        if request.use_hybrid_search:
            # Use hybrid search (combines semantic and keyword search)
            results = weaviate_service.hybrid_search(
                query=request.query,
                top_k=request.top_k,
                alpha=0.5,  # Balance between semantic and keyword search
                rerank=request.rerank
            )
        else:
            # Use semantic search only
            results = weaviate_service.semantic_search(
                query=request.query,
                top_k=request.top_k
            )
        
        query_time = time.time() - start_time
        
        return RAGSearchResponse(
            results=results,
            query_time=query_time,
            total_results=len(results)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@router.post("/semantic")
async def semantic_search(
    query: str,
    top_k: int = 5,
    similarity_threshold: float = 0.7
):
    """Perform semantic search only"""
    try:
        import time
        start_time = time.time()
        
        results = weaviate_service.semantic_search(
            query=query,
            top_k=top_k
        )
        
        # Filter by similarity threshold if needed
        filtered_results = [
            result for result in results 
            if result.get('distance', 1.0) <= (1 - similarity_threshold)
        ]
        
        query_time = time.time() - start_time
        
        return {
            "results": filtered_results,
            "query_time": query_time,
            "total_results": len(filtered_results),
            "search_type": "semantic"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Semantic search failed: {str(e)}")

@router.post("/keyword")
async def keyword_search(
    query: str,
    top_k: int = 5
):
    """Perform BM25 keyword search only"""
    try:
        import time
        start_time = time.time()
        
        results = weaviate_service.keyword_search(
            query=query,
            top_k=top_k
        )
        
        query_time = time.time() - start_time
        
        return {
            "results": results,
            "query_time": query_time,
            "total_results": len(results),
            "search_type": "keyword"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Keyword search failed: {str(e)}")

@router.post("/hybrid")
async def hybrid_search(
    query: str,
    top_k: int = 5,
    alpha: float = 0.5,
    rerank: bool = True
):
    """Perform hybrid search with custom parameters"""
    try:
        import time
        start_time = time.time()
        
        results = weaviate_service.hybrid_search(
            query=query,
            top_k=top_k,
            alpha=alpha,
            rerank=rerank
        )
        
        query_time = time.time() - start_time
        
        return {
            "results": results,
            "query_time": query_time,
            "total_results": len(results),
            "search_type": "hybrid",
            "alpha": alpha,
            "reranked": rerank
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Hybrid search failed: {str(e)}")

@router.get("/collections")
async def get_weaviate_collections():
    """Get information about Weaviate collections"""
    try:
        # This would require extending the weaviate service
        # For now, return basic info about the main collection
        return {
            "collections": [
                {
                    "name": "MultimodalDocuments",
                    "description": "Main collection for multimodal documents",
                    "vectorizer": "text2vec-google",
                    "generative_model": "gemini-2.0-flash-exp"
                }
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get collections: {str(e)}")

@router.get("/health")
async def search_health_check():
    """Health check for search services"""
    try:
        # Test Weaviate connection
        weaviate_connected = False
        try:
            weaviate_connected = weaviate_service.client.is_ready()
        except:
            pass
        
        return {
            "status": "healthy" if weaviate_connected else "degraded",
            "weaviate_connected": weaviate_connected,
            "timestamp": time.time()
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": time.time()
        }
