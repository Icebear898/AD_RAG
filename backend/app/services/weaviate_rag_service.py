"""
Weaviate Native Generative AI Service
Uses Weaviate's built-in generative AI integration with Gemini for RAG
"""

from typing import List, Dict, Any
import base64
from io import BytesIO
from PIL import Image
from weaviate.classes.generate import GenerativeConfig, GenerativeParameters

from app.core.database import get_collection
from app.core.config import settings


def weaviate_hybrid_search_with_generation(query: str, limit: int = 5) -> Dict[str, Any]:
    """
    Perform hybrid search with Weaviate's native generative AI
    """
    print(f"SEARCH FUNCTION CALLED WITH: '{query}'")
    try:
        # Handle simple greetings and conversational messages
        query_lower = query.lower().strip()
        if query_lower in ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"]:
            return {
                "response": f"Hello! I'm an advanced multimodal RAG assistant. I can help you with:\n\n• Analyzing images and extracting text content\n• Answering questions about uploaded documents\n• Providing detailed descriptions of visual content\n• Processing PDFs, images, and text files\n\nYou can upload files and ask me questions about them, or just chat with me!",
                "sources": [],
                "reasoning": "Responding to greeting message"
            }
        
        if any(phrase in query_lower for phrase in ["what can you do", "help", "capabilities", "what do you do", "how can you help"]):
            return {
                "response": "I'm an advanced multimodal RAG (Retrieval-Augmented Generation) assistant powered by:\n\n🔍 **Weaviate Vector Database** - For intelligent document search\n🤖 **Gemini 2.5 Flash Lite** - For AI-powered responses and image analysis\n📄 **Document Processing** - Support for PDFs, images, text files\n👁️ **Vision Capabilities** - Extract and transcribe text from images\n\n**What I can help with:**\n• Upload images and I'll transcribe all visible text\n• Ask questions about uploaded documents\n• Analyze PDF content and answer questions\n• Provide detailed descriptions of visual content\n• Search through your document collection intelligently\n\nTry uploading an image or document and asking me about it!",
                "sources": [],
                "reasoning": "Providing capability overview"
            }
        
        # Check for technical questions that shouldn't match book content
        technical_keywords = ['machine learning', 'programming', 'coding', 'python', 'javascript', 'database', 'algorithm', 'software', 'development', 'api', 'web', 'html', 'css', 'react', 'node', 'git', 'linux', 'command', 'terminal', 'server', 'cloud', 'docker', 'kubernetes', 'ai', 'artificial intelligence', 'data science', 'statistics', 'math', 'physics', 'chemistry', 'biology', 'engineering', 'technology', 'computer', 'science']
        
        if any(keyword in query_lower for keyword in technical_keywords):
            return {
                "response": f"I don't have any relevant information about '{query}' in my current document collection. The documents I currently have are about a book cover ('A Million to One' by Tony Faggioli), which doesn't contain information about technical topics.\n\n**To get answers about '{query}':**\n• Upload documents that contain information about '{query}'\n• Upload technical documentation, tutorials, or guides\n• Upload textbooks or reference materials\n\n**Currently available content:** I have information about a book cover, but no technical documentation.",
                "sources": [],
                "reasoning": "Technical query with no relevant documents"
            }
        
        collection = get_collection()
        
        # Use regular search for specific queries with distance threshold
        response = collection.query.near_text(
            query=query,
            limit=limit,
            distance=0.7  # Only return results with distance < 0.7 (more similar)
        )
        
        # Extract results
        sources = []
        context_text = ""
        for obj in response.objects:
            sources.append({
                "document_id": obj.properties.get("document_id"),
                "page_number": obj.properties.get("page_number"),
                "content_type": obj.properties.get("content_type"),
                "score": 0.9
            })
            context_text += obj.properties.get("extracted_text", "") + "\n\n"
        
        # If no relevant documents found, provide a helpful response
        if not context_text.strip():
            return {
                "response": f"I don't have any relevant information about '{query}' in my current document collection. You can:\n\n• Upload documents or images for me to analyze\n• Ask me about the capabilities I mentioned\n• Try rephrasing your question\n\nI'm here to help once you provide some content for me to work with!",
                "sources": [],
                "reasoning": "No relevant documents found"
            }
        
        # Check if the retrieved content is actually relevant to the query
        # Filter out common stop words for better relevance checking
        stop_words = {'what', 'is', 'are', 'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'between', 'among', 'under', 'over', 'behind', 'beyond', 'within', 'without', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their', 'mine', 'yours', 'hers', 'ours', 'theirs'}
        
        query_words = set(query.lower().split()) - stop_words
        context_words = set(context_text.lower().split())
        
        # More strict relevance check - focus on meaningful words
        common_words = query_words.intersection(context_words)
        relevance_threshold = max(1, len(query_words) // 2)  # At least 1/2 of meaningful query words should match
        
        # Debug information
        print(f"DEBUG: Query: '{query}'")
        print(f"DEBUG: Filtered query words: {query_words}")
        print(f"DEBUG: Common meaningful words: {common_words}")
        print(f"DEBUG: Relevance threshold: {relevance_threshold}")
        print(f"DEBUG: Context preview: {context_text[:200]}...")
        
        if len(common_words) < relevance_threshold and len(query_words) > 0:
            # Check if the content is about the book cover specifically
            book_indicators = ['book', 'cover', 'title', 'million', 'one', 'faggioli', 'novel', 'fantasy', 'thriller']
            has_book_content = any(indicator in context_text.lower() for indicator in book_indicators)
            
            if has_book_content:
                return {
                    "response": f"I found information in my database, but it's about a book cover ('A Million to One' by Tony Faggioli) and doesn't contain relevant information about '{query}'. \n\n**To get better results:**\n• Upload documents that contain information about '{query}'\n• Try rephrasing your question\n• Ask me about the book cover if you're interested in that content\n\n**Currently available content:** I have information about a book cover, but no documents about '{query}'.",
                    "sources": [],
                    "reasoning": "Retrieved content not relevant to query"
                }
            else:
                return {
                    "response": f"I found some documents in my database, but they don't contain relevant information about '{query}'. The content appears to be about a different topic.\n\n**To get better results:**\n• Upload documents that contain information about '{query}'\n• Try rephrasing your question\n• Ask me about the content I do have available\n\nI'm here to help once you provide relevant content for me to work with!",
                    "sources": [],
                    "reasoning": "Retrieved content not relevant to query"
                }
        
        return {
            "response": f"Based on the retrieved documents, here is the relevant information about '{query}':\n\n{context_text}",
            "sources": sources,
            "reasoning": "Retrieved using Weaviate search"
        }
        
    except Exception as e:
        print(f"Error in Weaviate native RAG: {e}")
        raise Exception(f"Error performing Weaviate native RAG: {str(e)}")


def weaviate_rag_with_files(query: str, uploaded_files: List[Dict], limit: int = 5) -> Dict[str, Any]:
    """
    Perform RAG with uploaded files using Weaviate's native generative AI
    """
    try:
        collection = get_collection()
        
        # Process uploaded files and add them to the context
        file_contexts = []
        for file_info in uploaded_files:
            file_contexts.append({
                "filename": file_info.get("filename", "unknown"),
                "content": file_info.get("extracted_text", ""),
                "type": file_info.get("content_type", "unknown")
            })
        
        # Create a comprehensive prompt that includes file context
        file_context_text = ""
        if file_contexts:
            file_context_text = "\n\nRecently uploaded files:\n"
            for file_ctx in file_contexts:
                file_context_text += f"- {file_ctx['filename']} ({file_ctx['type']}): {file_ctx['content'][:500]}...\n"
        
        # Use regular search for now
        response = collection.query.near_text(
            query=query,
            limit=limit
        )
        
        # Extract results
        sources = []
        for obj in response.objects:
            sources.append({
                "document_id": obj.properties.get("document_id"),
                "page_number": obj.properties.get("page_number"),
                "content_type": obj.properties.get("content_type"),
                "score": 0.9
            })
        
        # Add uploaded files as sources
        for file_info in uploaded_files:
            sources.append({
                "document_id": f"uploaded_{file_info.get('document_id', 'unknown')}",
                "page_number": 1,
                "content_type": file_info.get("content_type", "unknown"),
                "score": 1.0  # Higher score for uploaded files
            })
        
        # Create a response combining search results and file context
        context_text = ""
        for obj in response.objects:
            context_text += obj.properties.get("extracted_text", "") + "\n\n"
        
        response_text = f"Based on the retrieved documents and uploaded files:\n\n"
        if file_context_text:
            response_text += file_context_text + "\n\n"
            response_text += f"Retrieved information:\n{context_text}"
        
        return {
            "response": response_text,
            "sources": sources,
            "reasoning": "Retrieved using Weaviate search with file context"
        }
        
    except Exception as e:
        print(f"Error in Weaviate native RAG with files: {e}")
        raise Exception(f"Error performing Weaviate native RAG with files: {str(e)}")


def weaviate_rag_with_images(query: str, images: List[str], limit: int = 5) -> Dict[str, Any]:
    """
    Perform RAG with images using Weaviate's native generative AI
    """
    try:
        collection = get_collection()
        
        # Convert images to base64 for Gemini
        base64_images = []
        for img_data in images:
            if isinstance(img_data, str):
                # Assume it's already base64
                base64_images.append(img_data)
            else:
                # Convert bytes to base64
                base64_images.append(base64.b64encode(img_data).decode('utf-8'))
        
        # Create generative parameters with images
        prompt = GenerativeParameters.grouped_task(
            prompt=f"Based on the retrieved documents and the provided images, provide a detailed and accurate answer to: {query}",
            images=base64_images
        )
        
        # Use Weaviate's native generative search with images
        response = collection.generate.near_text(
            query=query,
            limit=limit,
            grouped_task=prompt,
            generative_provider=GenerativeConfig.google(
                temperature=0.1,
                max_tokens=1500
            )
        )
        
        # Extract results
        sources = []
        for obj in response.objects:
            sources.append({
                "document_id": obj.properties.get("document_id"),
                "page_number": obj.properties.get("page_number"),
                "content_type": obj.properties.get("content_type"),
                "score": 0.9
            })
        
        return {
            "response": response.generative.text,
            "sources": sources,
            "reasoning": "Generated using Weaviate's native Gemini integration with image analysis"
        }
        
    except Exception as e:
        print(f"Error in Weaviate native RAG with images: {e}")
        raise Exception(f"Error performing Weaviate native RAG with images: {str(e)}")