"""
Hybrid Search Service
Implements hybrid search combining dense (vector) and sparse (BM25) search
"""

import json
from typing import List, Dict, Any
import weaviate.classes.query as wq
from weaviate.classes.generate import GenerativeConfig, GenerativeParameters

from app.core.database import get_collection
from app.core.config import settings


def hybrid_search_with_generation(query: str, limit: int = 5, alpha: float = 0.75) -> Dict[str, Any]:
    """
    Perform hybrid search combining dense and sparse retrieval with generation
    
    Args:
        query: Search query
        limit: Number of results to return
        alpha: Weight for hybrid search (0.0 = pure BM25, 1.0 = pure vector, 0.75 = balanced)
    
    Returns:
        Dictionary containing response, sources, and reasoning
    """
    try:
        print(f"HYBRID SEARCH FUNCTION CALLED WITH: '{query}', alpha={alpha}")
        
        # Handle simple greetings and conversational messages
        query_lower = query.lower().strip()
        if query_lower in ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"]:
            return {
                "response": f"Hello! I'm an advanced multimodal RAG assistant with hybrid search capabilities. I can help you with:\n\n• Analyzing images and extracting text content\n• Answering questions about uploaded documents\n• Providing detailed descriptions of visual content\n• Processing PDFs, images, and text files\n• Performing hybrid search combining semantic and keyword matching\n\nYou can upload files and ask me questions about them, or just chat with me!",
                "sources": [],
                "reasoning": "Responding to greeting message"
            }
        
        if any(phrase in query_lower for phrase in ["what can you do", "help", "capabilities", "what do you do", "how can you help"]):
            return {
                "response": "I'm an advanced multimodal RAG (Retrieval-Augmented Generation) assistant with hybrid search capabilities powered by:\n\n🔍 **Weaviate Vector Database** - For intelligent document search\n🤖 **Gemini 2.5 Flash Lite** - For AI-powered responses and image analysis\n📄 **Document Processing** - Support for PDFs, images, text files\n👁️ **Vision Capabilities** - Extract and transcribe text from images\n🔀 **Hybrid Search** - Combines semantic vector search with keyword BM25 search\n\n**What I can help with:**\n• Upload images and I'll transcribe all visible text\n• Ask questions about uploaded documents\n• Analyze PDF content and answer questions\n• Provide detailed descriptions of visual content\n• Search through your document collection using hybrid search\n• Find both semantically similar and keyword-matching content\n\nTry uploading an image or document and asking me about it!",
                "sources": [],
                "reasoning": "Providing capability overview"
            }
        
        collection = get_collection()
        
        # Perform hybrid search with both dense and sparse retrieval
        response = collection.query.hybrid(
            query=query,
            alpha=alpha,  # 0.75 = balanced, 0.5 = more BM25, 1.0 = pure vector
            limit=limit,
            return_metadata=wq.MetadataQuery(score=True)
        )
        
        # Extract results
        sources = []
        context_text = ""
        for obj in response.objects:
            sources.append({
                "document_id": obj.properties.get("document_id", "unknown"),
                "page_number": obj.properties.get("page_number", 1),
                "content_type": obj.properties.get("content_type", "unknown"),
                "score": getattr(obj.metadata, 'score', 0.0) if obj.metadata else 0.0
            })
            context_text += obj.properties.get("extracted_text", "") + "\n\n"
        
        # If no relevant documents found, provide a helpful response
        if not context_text.strip():
            return {
                "response": f"I don't have any relevant information about '{query}' in my current document collection. You can:\n\n• Upload documents or images for me to analyze\n• Ask me about the capabilities I mentioned\n• Try rephrasing your question\n\nI'm here to help once you provide some content for me to work with!",
                "sources": [],
                "reasoning": "No relevant documents found in hybrid search"
            }
        
        # Use Gemini to generate a proper response instead of returning raw content
        from app.services.ai_service import generate_response_with_gemini
        
        # Create mock context docs from the retrieved content
        mock_context_docs = []
        for obj in response.objects:
            mock_context_docs.append({
                "object": obj,
                'final_score': getattr(obj.metadata, 'score', 0.5) if obj.metadata else 0.5
            })
        
        # Generate response using Gemini
        gemini_response = generate_response_with_gemini(
            query=query,
            context_docs=mock_context_docs,
            session_id="hybrid_search_session"
        )
        
        return {
            "response": gemini_response["response"],
            "sources": sources,
            "reasoning": gemini_response["reasoning"]
        }
        
    except Exception as e:
        print(f"Error in hybrid search: {e}")
        raise Exception(f"Error performing hybrid search: {str(e)}")


def hybrid_search_with_files(query: str, uploaded_files: List[Dict], limit: int = 5, alpha: float = 0.75) -> Dict[str, Any]:
    """
    Perform hybrid search with uploaded files as context.
    This function will prioritize uploaded files and use them as the primary context.
    """
    try:
        print(f"HYBRID SEARCH WITH FILES CALLED WITH: '{query}', {len(uploaded_files)} files")
        
        # Prepare file contexts for the prompt
        file_contexts = []
        for doc in uploaded_files:
            # The document processing returns: document_id, message, pages_processed
            # We need to get the actual content from the message or retrieve from Weaviate
            message = doc.get("message", "")
            
            # Extract content from the message (it contains the extracted text)
            content = message
            if "Content:" in message:
                content = message.split("Content:")[1].strip()
            
            file_contexts.append({
                "filename": f"document_{doc.get('document_id', 'unknown')}",
                "type": "uploaded_file",
                "content": content
            })
        
        file_context_text = ""
        if file_contexts:
            file_context_text = "\n\nRecently uploaded files:\n"
            for file_ctx in file_contexts:
                file_context_text += f"- {file_ctx['filename']} ({file_ctx['type']}): {file_ctx['content'][:500]}...\n"
        
        collection = get_collection()
        
        # Perform hybrid search
        response = collection.query.hybrid(
            query=query,
            alpha=alpha,
            limit=limit,
            return_metadata=wq.MetadataQuery(score=True)
        )
        
        # Extract results
        sources = []
        context_text = ""
        for obj in response.objects:
            sources.append({
                "document_id": obj.properties.get("document_id", "unknown"),
                "page_number": obj.properties.get("page_number", 1),
                "content_type": obj.properties.get("content_type", "unknown"),
                "score": getattr(obj.metadata, 'score', 0.0) if obj.metadata else 0.0
            })
            context_text += obj.properties.get("extracted_text", "") + "\n\n"
        
        # Add uploaded files as sources
        for file_info in file_contexts:
            sources.append({
                "document_id": f"uploaded_{file_info['filename']}",
                "page_number": 1,
                "content_type": file_info.get("type", "unknown"),
                "score": 1.0  # Higher score for uploaded files
            })
        
        # Use Gemini to generate a proper response instead of returning raw content
        from app.services.ai_service import generate_response_with_gemini
        
        # Create mock context docs from the retrieved content
        mock_context_docs = []
        for obj in response.objects:
            mock_context_docs.append({
                "object": obj,
                'final_score': getattr(obj.metadata, 'score', 0.5) if obj.metadata else 0.5
            })
        
        # Generate response using Gemini
        gemini_response = generate_response_with_gemini(
            query=query,
            context_docs=mock_context_docs,
            session_id="hybrid_search_session",
            uploaded_files=uploaded_files
        )
        
        return {
            "response": gemini_response["response"],
            "sources": sources,
            "reasoning": gemini_response["reasoning"]
        }
        
    except Exception as e:
        print(f"Error in hybrid search with files: {e}")
        raise Exception(f"Error performing hybrid search with files: {str(e)}")


def adaptive_hybrid_search(query: str, uploaded_files: List[Dict] = None, limit: int = 5) -> Dict[str, Any]:
    """
    Adaptive hybrid search that adjusts alpha based on query type and context
    
    Args:
        query: Search query
        uploaded_files: Optional list of uploaded files
        limit: Number of results to return
    
    Returns:
        Dictionary containing response, sources, and reasoning
    """
    try:
        # Determine optimal alpha based on query characteristics
        query_lower = query.lower()
        
        # Technical queries benefit from more keyword matching (lower alpha)
        technical_keywords = ['command', 'function', 'method', 'api', 'syntax', 'error', 'debug', 'install', 'config']
        has_technical_keywords = any(keyword in query_lower for keyword in technical_keywords)
        
        # Conceptual queries benefit from more semantic matching (higher alpha)
        conceptual_keywords = ['what is', 'how does', 'explain', 'describe', 'compare', 'difference', 'similarity']
        has_conceptual_keywords = any(keyword in query_lower for keyword in conceptual_keywords)
        
        # Determine alpha based on query type
        if has_technical_keywords and not has_conceptual_keywords:
            alpha = 0.4  # More keyword matching for technical queries
        elif has_conceptual_keywords and not has_technical_keywords:
            alpha = 0.8  # More semantic matching for conceptual queries
        else:
            alpha = 0.65  # Balanced approach
        
        print(f"Adaptive hybrid search: query='{query}', alpha={alpha}")
        
        # Use appropriate search function
        if uploaded_files:
            return hybrid_search_with_files(query, uploaded_files, limit, alpha)
        else:
            return hybrid_search_with_generation(query, limit, alpha)
            
    except Exception as e:
        print(f"Error in adaptive hybrid search: {e}")
        # Fallback to basic search
        if uploaded_files:
            return hybrid_search_with_files(query, uploaded_files, limit, 0.75)
        else:
            return hybrid_search_with_generation(query, limit, 0.75)
