import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from weaviate.classes.query import HybridFusion, MetadataQuery
from typing import List, Dict, Any, Optional
import os
from config import settings
import logging

logger = logging.getLogger(__name__)

class WeaviateService:
    def __init__(self):
        self.client = None
        self.collection_name = "MultimodalDocuments"
        self.connect()
    
    def connect(self):
        """Connect to Weaviate Cloud"""
        try:
            cluster_url = settings.WEAVIATE_URL
            if not cluster_url.startswith(('http://', 'https://')):
                cluster_url = f"https://{cluster_url}"
            
            self.client = weaviate.connect_to_weaviate_cloud(
                cluster_url=cluster_url,
                auth_credentials=Auth.api_key(settings.WEAVIATE_API_KEY),
                headers={
                    "X-Google-Api-Key": settings.GEMINI_API_KEY
                }
            )
            logger.info("Successfully connected to Weaviate")
            self._ensure_collection_exists()
        except Exception as e:
            logger.error(f"Failed to connect to Weaviate: {e}")
            raise RuntimeError(f"Could not connect to Weaviate: {e}. Please check your WEAVIATE_URL and WEAVIATE_API_KEY in the .env file.")
    
    def _ensure_collection_exists(self):
        """Create collection if it doesn't exist"""
        try:
            if not self.client.collections.exists(self.collection_name):
                self.client.collections.create(
                    name=self.collection_name,
                    properties=[
                        Property(name="content", data_type=DataType.TEXT),
                        Property(name="metadata", data_type=DataType.TEXT),
                        Property(name="document_id", data_type=DataType.TEXT),
                        Property(name="chunk_index", data_type=DataType.INT),
                        Property(name="file_type", data_type=DataType.TEXT),
                        Property(name="filename", data_type=DataType.TEXT),
                        Property(name="image_data", data_type=DataType.BLOB),
                        Property(name="table_data", data_type=DataType.TEXT),
                    ],
                    vector_config=Configure.Vectors.text2vec_weaviate(
                        vector_index_config=Configure.VectorIndex.hnsw(
                            max_connections=32,
                            quantizer=Configure.VectorIndex.Quantizer.rq()
                        )
                    )
                )
                logger.info(f"Created collection: {self.collection_name}")
        except Exception as e:
            logger.warning(f"Could not create collection: {e}")
    
    def add_document_chunks(self, chunks: List[Dict[str, Any]]) -> bool:
        """Add document chunks to Weaviate"""
        try:
            collection = self.client.collections.use(self.collection_name)
            
            with collection.batch.fixed_size(batch_size=50) as batch:
                for chunk in chunks:
                    batch.add_object(
                        properties={
                            "content": chunk["content"],
                            "metadata": chunk.get("metadata", ""),
                            "document_id": chunk["document_id"],
                            "chunk_index": chunk["chunk_index"],
                            "file_type": chunk["file_type"],
                            "filename": chunk["filename"],
                            "image_data": chunk.get("image_data"),
                            "table_data": chunk.get("table_data", ""),
                        }
                    )
            
            logger.info(f"Successfully added {len(chunks)} chunks to Weaviate")
            return True
        except Exception as e:
            logger.error(f"Failed to add chunks to Weaviate: {e}")
            return False
    
    def hybrid_search(self, query: str, top_k: int = 5, alpha: float = 0.5, rerank: bool = True) -> List[Dict[str, Any]]:
        """Perform hybrid search with optional reranking"""
        try:
            collection = self.client.collections.use(self.collection_name)
            
            # Perform hybrid search
            response = collection.query.hybrid(
                query=query,
                alpha=alpha,
                fusion_type=HybridFusion.RELATIVE_SCORE,
                limit=top_k * 2 if rerank else top_k,  # Get more results for reranking
                return_metadata=MetadataQuery(
                    score=True,
                    explain_score=True,
                    distance=True
                )
            )
            
            results = []
            for obj in response.objects:
                result = {
                    "content": obj.properties["content"],
                    "metadata": obj.properties.get("metadata", ""),
                    "document_id": obj.properties["document_id"],
                    "chunk_index": obj.properties["chunk_index"],
                    "file_type": obj.properties["file_type"],
                    "filename": obj.properties["filename"],
                    "score": obj.metadata.score,
                    "distance": obj.metadata.distance,
                    "explain_score": obj.metadata.explain_score
                }
                results.append(result)
            
            # Simple reranking based on score and content relevance
            if rerank:
                results = self._rerank_results(results, query, top_k)
            
            return results[:top_k]
            
        except Exception as e:
            logger.error(f"Hybrid search failed: {e}")
            return []
    
    def _rerank_results(self, results: List[Dict[str, Any]], query: str, top_k: int) -> List[Dict[str, Any]]:
        """Simple reranking based on score and content relevance"""
        # Simple keyword-based reranking
        query_lower = query.lower()
        
        for result in results:
            content_lower = result["content"].lower()
            keyword_matches = sum(1 for word in query_lower.split() if word in content_lower)
            result["rerank_score"] = result["score"] + (keyword_matches * 0.1)
        
        # Sort by rerank score
        results.sort(key=lambda x: x["rerank_score"], reverse=True)
        return results
    
    def semantic_search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Perform semantic search"""
        try:
            collection = self.client.collections.use(self.collection_name)
            
            response = collection.query.near_text(
                query=query,
                limit=top_k,
                return_metadata=MetadataQuery(distance=True)
            )
            
            results = []
            for obj in response.objects:
                result = {
                    "content": obj.properties["content"],
                    "metadata": obj.properties.get("metadata", ""),
                    "document_id": obj.properties["document_id"],
                    "chunk_index": obj.properties["chunk_index"],
                    "file_type": obj.properties["file_type"],
                    "filename": obj.properties["filename"],
                    "distance": obj.metadata.distance
                }
                results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
            return []
    
    def keyword_search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Perform BM25 keyword search"""
        try:
            collection = self.client.collections.use(self.collection_name)
            
            response = collection.query.bm25(
                query=query,
                query_properties=["content", "metadata"],
                limit=top_k,
                return_metadata=MetadataQuery(score=True)
            )
            
            results = []
            for obj in response.objects:
                result = {
                    "content": obj.properties["content"],
                    "metadata": obj.properties.get("metadata", ""),
                    "document_id": obj.properties["document_id"],
                    "chunk_index": obj.properties["chunk_index"],
                    "file_type": obj.properties["file_type"],
                    "filename": obj.properties["filename"],
                    "score": obj.metadata.score
                }
                results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Keyword search failed: {e}")
            return []
    
    def rag_generate(self, query: str, search_results: List[Dict[str, Any]]) -> str:
        """Generate response using RAG with Gemini"""
        try:
            collection = self.client.collections.use(self.collection_name)
            
            # Prepare context from search results
            context = "\n\n".join([
                f"Source: {result['filename']} (Chunk {result['chunk_index']})\n{result['content']}"
                for result in search_results[:3]  # Use top 3 results
            ])
            
            prompt = f"""Based on the following context from the knowledge base, please provide a comprehensive and accurate answer to the user's question. If the context doesn't contain enough information to answer the question, please say so.

Context:
{context}

User Question: {query}

Please provide a detailed and helpful response:"""

            response = collection.generate.near_text(
                query=query,
                limit=3,
                grouped_task=prompt
            )
            
            return response.generative.text
            
        except Exception as e:
            logger.error(f"RAG generation failed: {e}")
            return "I apologize, but I'm having trouble generating a response right now. Please try again."
    
    def delete_document(self, document_id: str) -> bool:
        """Delete all chunks for a specific document"""
        try:
            collection = self.client.collections.use(self.collection_name)
            
            # Query to find all chunks for this document
            response = collection.query.fetch_objects(
                where={"path": ["document_id"], "operator": "Equal", "valueText": document_id}
            )
            
            # Delete each chunk
            for obj in response.objects:
                collection.data.delete_by_id(obj.uuid)
            
            logger.info(f"Deleted document {document_id} from Weaviate")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete document {document_id}: {e}")
            return False
    
    def close(self):
        """Close Weaviate connection"""
        if self.client:
            self.client.close()

# Global instance
weaviate_service = WeaviateService()
