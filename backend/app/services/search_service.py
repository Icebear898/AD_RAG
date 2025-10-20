from typing import List, Dict, Any
from weaviate.classes.query import MetadataQuery

from app.core.database import get_collection, weaviate_client
from app.services.ai_service import get_embedding
from app.core.config import settings

def hybrid_search(query: str, limit: int = None) -> List[Dict[str, Any]]:
    """Perform hybrid search combining text and semantic search"""
    if limit is None:
        limit = settings.default_search_limit
    
    # Check if Weaviate is available, if not try to initialize
    if not weaviate_client:
        from app.core.database import init_weaviate
        init_weaviate()
        if not weaviate_client:
            raise Exception("Weaviate client not initialized. Please check your WEAVIATE_URL and WEAVIATE_API_KEY in the .env file.")
    
    collection = get_collection()
    
    # Generate query embedding
    query_embedding = get_embedding(query)
    
    # Text search (BM25-like)
    text_results = collection.query.bm25(
        query=query,
        limit=limit,
        return_metadata=MetadataQuery(score=True)
    )
    
    # Vector search
    vector_results = collection.query.near_vector(
        near_vector=query_embedding,
        limit=limit,
        return_metadata=MetadataQuery(distance=True)
    )
    
    # Combine and rerank results
    combined_results = []
    
    # Add text search results
    for obj in text_results.objects:
        combined_results.append({
            "object": obj,
            "score": obj.metadata.score,
            "search_type": "text"
        })
    
    # Add vector search results
    for obj in vector_results.objects:
        combined_results.append({
            "object": obj,
            "score": -obj.metadata.distance,  # Convert distance to similarity
            "search_type": "vector"
        })
    
    # Simple reranking: combine scores
    reranked_results = []
    for result in combined_results:
        obj = result["object"]
        base_score = result["score"]
        
        # Boost score based on metadata
        boost = 1.0
        if obj.properties.get("content_type") == "table":
            boost += 0.2
        elif obj.properties.get("content_type") == "image":
            boost += 0.1
        
        final_score = base_score * boost
        
        reranked_results.append({
            "object": obj,
            "final_score": final_score,
            "search_type": result["search_type"]
        })
    
    # Sort by final score
    reranked_results.sort(key=lambda x: x["final_score"], reverse=True)
    
    return reranked_results[:limit]

def get_mock_search_results(query: str, limit: int) -> List[Dict[str, Any]]:
    """Return mock search results for testing without Weaviate"""
    mock_results = [
        {
            "object": type('MockObject', (), {
                'properties': {
                    'document_id': 'mock_doc_1',
                    'page_number': 1,
                    'content_type': 'text',
                    'extracted_text': f'This is a mock document containing information about: {query}. This is a sample response for testing purposes.',
                    'metadata': '{"source": "mock", "type": "test"}',
                    'upload_timestamp': '2024-01-01T00:00:00Z'
                }
            })(),
            "final_score": 0.95,
            "search_type": "mock"
        },
        {
            "object": type('MockObject', (), {
                'properties': {
                    'document_id': 'mock_doc_2',
                    'page_number': 2,
                    'content_type': 'table',
                    'extracted_text': f'Mock table data related to: {query}. This contains structured information for testing.',
                    'metadata': '{"source": "mock", "type": "test_table"}',
                    'upload_timestamp': '2024-01-01T00:00:00Z'
                }
            })(),
            "final_score": 0.87,
            "search_type": "mock"
        }
    ]
    
    return mock_results[:limit]
