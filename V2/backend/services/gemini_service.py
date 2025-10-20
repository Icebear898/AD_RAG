import google.generativeai as genai
from typing import List, Dict, Any, Optional
import base64
from config import settings
import logging

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.multimodal_model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    def generate_text(self, prompt: str, context: Optional[str] = None) -> str:
        """Generate text response using Gemini"""
        try:
            if context:
                full_prompt = f"Context: {context}\n\nUser Question: {prompt}\n\nPlease provide a comprehensive answer based on the context:"
            else:
                full_prompt = prompt
            
            response = self.model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            logger.error(f"Text generation failed: {e}")
            return "I apologize, but I'm having trouble generating a response right now."
    
    def generate_multimodal(self, prompt: str, images: List[str], context: Optional[str] = None) -> str:
        """Generate response with text and images using Gemini"""
        try:
            if context:
                full_prompt = f"Context: {context}\n\nUser Question: {prompt}\n\nPlease analyze the provided images and provide a comprehensive answer:"
            else:
                full_prompt = prompt
            
            # Prepare content with images
            content = [full_prompt]
            for image_base64 in images:
                content.append({
                    'mime_type': 'image/jpeg',
                    'data': image_base64
                })
            
            response = self.multimodal_model.generate_content(content)
            return response.text
        except Exception as e:
            logger.error(f"Multimodal generation failed: {e}")
            return "I apologize, but I'm having trouble processing your request right now."
    
    def rag_generate(self, query: str, search_results: List[Dict[str, Any]], use_images: bool = False) -> str:
        """Generate RAG response with context from search results"""
        try:
            # Prepare context from search results
            context_parts = []
            images = []
            
            for i, result in enumerate(search_results[:3]):  # Use top 3 results
                source_info = f"Source: {result.get('filename', 'Unknown')} (Chunk {result.get('chunk_index', 0)})"
                content = result.get('content', '')
                
                context_parts.append(f"{source_info}\n{content}")
                
                # Add images if available and requested
                if use_images and result.get('image_data'):
                    images.append(result['image_data'])
            
            context = "\n\n".join(context_parts)
            
            if use_images and images:
                return self.generate_multimodal(query, images, context)
            else:
                return self.generate_text(query, context)
                
        except Exception as e:
            logger.error(f"RAG generation failed: {e}")
            return "I apologize, but I'm having trouble generating a response right now."
    
    def analyze_image(self, image_base64: str, prompt: str = "Analyze this image and describe what you see") -> str:
        """Analyze a single image"""
        try:
            content = [
                prompt,
                {
                    'mime_type': 'image/jpeg',
                    'data': image_base64
                }
            ]
            
            response = self.multimodal_model.generate_content(content)
            return response.text
        except Exception as e:
            logger.error(f"Image analysis failed: {e}")
            return "I apologize, but I'm having trouble analyzing the image right now."
    
    def extract_text_from_image(self, image_base64: str) -> str:
        """Extract text from image using OCR"""
        try:
            prompt = "Extract all text from this image. If there are tables, charts, or structured data, organize it clearly."
            
            content = [
                prompt,
                {
                    'mime_type': 'image/jpeg',
                    'data': image_base64
                }
            ]
            
            response = self.multimodal_model.generate_content(content)
            return response.text
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return ""
    
    def analyze_document_structure(self, content: str, file_type: str) -> Dict[str, Any]:
        """Analyze document structure and extract metadata"""
        try:
            prompt = f"""Analyze this {file_type} document and extract:
1. Main topics/themes
2. Key entities (people, places, organizations, dates)
3. Document structure (sections, headings)
4. Important facts or data points
5. Document summary (2-3 sentences)

Document content:
{content[:2000]}..."""  # Limit content for analysis
            
            response = self.model.generate_content(prompt)
            analysis = response.text
            
            return {
                "analysis": analysis,
                "word_count": len(content.split()),
                "has_tables": "table" in content.lower(),
                "has_images": "image" in content.lower() or "figure" in content.lower(),
                "document_type": file_type
            }
        except Exception as e:
            logger.error(f"Document analysis failed: {e}")
            return {
                "analysis": "Analysis failed",
                "word_count": len(content.split()),
                "has_tables": False,
                "has_images": False,
                "document_type": file_type
            }

# Global instance
gemini_service = GeminiService()
