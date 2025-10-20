import os
import base64
import fitz  # PyMuPDF
import docx
from PIL import Image
import pytesseract
import cv2
import numpy as np
from typing import List, Dict, Any, Tuple
import logging
from config import settings
from services.gemini_service import gemini_service

logger = logging.getLogger(__name__)

class DocumentProcessor:
    def __init__(self):
        self.supported_types = {
            'pdf': self._process_pdf,
            'docx': self._process_docx,
            'doc': self._process_docx,
            'txt': self._process_text,
            'png': self._process_image,
            'jpg': self._process_image,
            'jpeg': self._process_image
        }
    
    def process_document(self, file_path: str, filename: str, document_id: str) -> List[Dict[str, Any]]:
        """Process a document and return chunks"""
        try:
            file_ext = filename.split('.')[-1].lower()
            
            if file_ext not in self.supported_types:
                raise ValueError(f"Unsupported file type: {file_ext}")
            
            # Process based on file type
            processor = self.supported_types[file_ext]
            chunks = processor(file_path, filename, document_id)
            
            logger.info(f"Processed {filename}: {len(chunks)} chunks created")
            return chunks
            
        except Exception as e:
            logger.error(f"Failed to process document {filename}: {e}")
            return []
    
    def _process_pdf(self, file_path: str, filename: str, document_id: str) -> List[Dict[str, Any]]:
        """Process PDF document"""
        chunks = []
        
        try:
            doc = fitz.open(file_path)
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                
                # Extract text
                text = page.get_text()
                
                # Extract images
                image_list = page.get_images()
                page_images = []
                
                for img_index, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        pix = fitz.Pixmap(doc, xref)
                        
                        if pix.n - pix.alpha < 4:  # GRAY or RGB
                            img_data = pix.tobytes("png")
                            img_base64 = base64.b64encode(img_data).decode()
                            page_images.append({
                                'index': img_index,
                                'data': img_base64,
                                'width': pix.width,
                                'height': pix.height
                            })
                        
                        pix = None
                    except Exception as e:
                        logger.warning(f"Failed to extract image {img_index} from page {page_num}: {e}")
                
                # Extract tables (basic extraction)
                tables = self._extract_tables_from_text(text)
                
                # Create chunks
                if text.strip():
                    text_chunks = self._chunk_text(text, filename, document_id, page_num)
                    chunks.extend(text_chunks)
                
                # Add image chunks
                for img_data in page_images:
                    img_chunk = {
                        'content': f"[Image {img_data['index']} from page {page_num + 1}]",
                        'metadata': f"Page {page_num + 1}, Image {img_data['index']}",
                        'document_id': document_id,
                        'chunk_index': len(chunks),
                        'file_type': 'pdf',
                        'filename': filename,
                        'image_data': img_data['data'],
                        'page_number': page_num + 1
                    }
                    chunks.append(img_chunk)
                
                # Add table chunks
                for table_index, table_data in enumerate(tables):
                    table_chunk = {
                        'content': f"[Table {table_index + 1} from page {page_num + 1}]\n{table_data}",
                        'metadata': f"Page {page_num + 1}, Table {table_index + 1}",
                        'document_id': document_id,
                        'chunk_index': len(chunks),
                        'file_type': 'pdf',
                        'filename': filename,
                        'table_data': table_data,
                        'page_number': page_num + 1
                    }
                    chunks.append(table_chunk)
            
            doc.close()
            
        except Exception as e:
            logger.error(f"Failed to process PDF {filename}: {e}")
        
        return chunks
    
    def _process_docx(self, file_path: str, filename: str, document_id: str) -> List[Dict[str, Any]]:
        """Process DOCX document"""
        chunks = []
        
        try:
            doc = docx.Document(file_path)
            
            # Extract text
            full_text = []
            for paragraph in doc.paragraphs:
                full_text.append(paragraph.text)
            
            text = '\n'.join(full_text)
            
            # Extract images (embedded in docx)
            image_chunks = []
            for rel in doc.part.rels.values():
                if "image" in rel.target_ref:
                    try:
                        image_data = rel.target_part.blob
                        img_base64 = base64.b64encode(image_data).decode()
                        image_chunks.append(img_base64)
                    except Exception as e:
                        logger.warning(f"Failed to extract image from DOCX: {e}")
            
            # Create text chunks
            if text.strip():
                text_chunks = self._chunk_text(text, filename, document_id, 0)
                chunks.extend(text_chunks)
            
            # Add image chunks
            for img_index, img_data in enumerate(image_chunks):
                img_chunk = {
                    'content': f"[Image {img_index + 1} from document]",
                    'metadata': f"Document image {img_index + 1}",
                    'document_id': document_id,
                    'chunk_index': len(chunks),
                    'file_type': 'docx',
                    'filename': filename,
                    'image_data': img_data
                }
                chunks.append(img_chunk)
            
        except Exception as e:
            logger.error(f"Failed to process DOCX {filename}: {e}")
        
        return chunks
    
    def _process_text(self, file_path: str, filename: str, document_id: str) -> List[Dict[str, Any]]:
        """Process text file"""
        chunks = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            if text.strip():
                text_chunks = self._chunk_text(text, filename, document_id, 0)
                chunks.extend(text_chunks)
                
        except Exception as e:
            logger.error(f"Failed to process text file {filename}: {e}")
        
        return chunks
    
    def _process_image(self, file_path: str, filename: str, document_id: str) -> List[Dict[str, Any]]:
        """Process image file"""
        chunks = []
        
        try:
            # Load and preprocess image for OCR
            image = cv2.imread(file_path)
            
            # Convert to base64
            with open(file_path, 'rb') as f:
                img_data = f.read()
                img_base64 = base64.b64encode(img_data).decode()
            
            # Perform OCR
            ocr_text = pytesseract.image_to_string(image)
            
            # Use Gemini for enhanced text extraction and analysis
            enhanced_text = gemini_service.extract_text_from_image(img_base64)
            
            # Create chunks
            if ocr_text.strip() or enhanced_text.strip():
                content = enhanced_text if enhanced_text.strip() else ocr_text
                
                chunk = {
                    'content': content,
                    'metadata': f"Image OCR and analysis",
                    'document_id': document_id,
                    'chunk_index': 0,
                    'file_type': 'image',
                    'filename': filename,
                    'image_data': img_base64,
                    'ocr_text': ocr_text
                }
                chunks.append(chunk)
            
        except Exception as e:
            logger.error(f"Failed to process image {filename}: {e}")
        
        return chunks
    
    def _chunk_text(self, text: str, filename: str, document_id: str, page_number: int = 0) -> List[Dict[str, Any]]:
        """Split text into chunks"""
        chunks = []
        
        # Simple chunking by sentences and paragraphs
        sentences = text.split('. ')
        current_chunk = ""
        chunk_index = 0
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) < settings.CHUNK_SIZE:
                current_chunk += sentence + ". "
            else:
                if current_chunk.strip():
                    chunk = {
                        'content': current_chunk.strip(),
                        'metadata': f"Page {page_number + 1}, Chunk {chunk_index + 1}",
                        'document_id': document_id,
                        'chunk_index': chunk_index,
                        'file_type': filename.split('.')[-1],
                        'filename': filename,
                        'page_number': page_number + 1
                    }
                    chunks.append(chunk)
                    chunk_index += 1
                
                current_chunk = sentence + ". "
        
        # Add remaining text as last chunk
        if current_chunk.strip():
            chunk = {
                'content': current_chunk.strip(),
                'metadata': f"Page {page_number + 1}, Chunk {chunk_index + 1}",
                'document_id': document_id,
                'chunk_index': chunk_index,
                'file_type': filename.split('.')[-1],
                'filename': filename,
                'page_number': page_number + 1
            }
            chunks.append(chunk)
        
        return chunks
    
    def _extract_tables_from_text(self, text: str) -> List[str]:
        """Extract table-like structures from text"""
        tables = []
        
        # Simple table detection based on patterns
        lines = text.split('\n')
        current_table = []
        
        for line in lines:
            # Look for lines with multiple separators (tabs, spaces, pipes)
            if '\t' in line or '|' in line or line.count('  ') > 2:
                current_table.append(line.strip())
            else:
                if len(current_table) > 1:  # At least 2 rows
                    tables.append('\n'.join(current_table))
                current_table = []
        
        # Add last table if exists
        if len(current_table) > 1:
            tables.append('\n'.join(current_table))
        
        return tables
    
    def analyze_document_content(self, chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze document content and return metadata"""
        try:
            # Combine all text content for analysis
            full_text = '\n'.join([chunk['content'] for chunk in chunks])
            
            # Use Gemini to analyze the document
            analysis = gemini_service.analyze_document_structure(full_text, chunks[0]['file_type'])
            
            return {
                'total_chunks': len(chunks),
                'total_words': analysis['word_count'],
                'has_tables': analysis['has_tables'],
                'has_images': analysis['has_images'],
                'document_type': analysis['document_type'],
                'analysis': analysis['analysis']
            }
            
        except Exception as e:
            logger.error(f"Document analysis failed: {e}")
            return {
                'total_chunks': len(chunks),
                'total_words': 0,
                'has_tables': False,
                'has_images': False,
                'document_type': 'unknown',
                'analysis': 'Analysis failed'
            }

# Global instance
document_processor = DocumentProcessor()
