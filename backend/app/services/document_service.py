import json
import uuid
from datetime import datetime
from typing import Dict, Any
from io import BytesIO
from dateutil import parser

from PIL import Image
import numpy as np

from app.core.database import get_collection
from app.services.ai_service import get_embedding, process_image_for_embedding
from app.core.config import settings

def analyze_image_with_gemini(image, filename: str) -> str:
    """Analyze image content using Gemini vision capabilities with enhanced technical diagram processing"""
    try:
        # Import Gemini client
        from google import genai
        from google.genai import types
        import base64
        from io import BytesIO
        
        # Initialize Gemini client
        if not settings.gemini_api_key or settings.gemini_api_key == "your-gemini-api-key-here":
            return f"Image content from {filename} (Gemini API not configured)"
        
        client = genai.Client(api_key=settings.gemini_api_key)
        
        # Convert image to base64 - handle different image modes
        buffer = BytesIO()
        
        # Handle different image modes properly
        if image.mode in ('RGBA', 'LA', 'P'):
            # Convert to RGB before saving as JPEG
            rgb_image = Image.new('RGB', image.size, (255, 255, 255))  # White background
            if image.mode == 'P':
                image = image.convert('RGBA')
            rgb_image.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
            rgb_image.save(buffer, format="JPEG")
        else:
            # For RGB and other modes, convert to RGB and save
            image.convert('RGB').save(buffer, format="JPEG")
        
        img_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
        
        # Enhanced prompt for technical diagrams and complex document analysis
        prompt_text = """You are an advanced image analysis specialist capable of processing text documents, technical diagrams, and complex multi-layered documents. Analyze this image and provide a comprehensive analysis.

CRITICAL INSTRUCTIONS:
1. If this is a TEXT DOCUMENT (handwritten notes, printed text, documents):
   - Extract ALL text content including tables, headers, and data
   - Preserve exact structure and formatting
   - Include all headings, paragraphs, bullet points, and tabular data
   - Extract column headers and table entries
   - NO visual descriptions or commentary

2. If this is a TECHNICAL DIAGRAM, PLOT, or GEOMETRIC SHAPE:
   - Identify the type of diagram (deed plot, graph, chart, technical drawing, etc.)
   - Extract ALL text labels, coordinates, measurements, and annotations
   - Identify geometric shapes (rectangles, circles, polygons, etc.)
   - Extract coordinate systems and axes information
   - Calculate dimensions, areas, perimeters where possible
   - Identify vertices, points, and their coordinates
   - Note any compass directions, scales, or reference points

3. If this is a COMPLEX MULTI-LAYERED DOCUMENT:
   - Identify ALL different types of content present
   - Extract text from tables, ledgers, and structured data
   - Include column headers like "GRANTORS", "GRANTEES", "DATED", "FILED", etc.
   - Extract all names, dates, document types, and numerical values
   - Identify overlaid or superimposed content (books, diagrams, etc.)
   - Extract ALL visible text regardless of font or position

SPECIFIC ANALYSIS FOR GEOMETRIC SHAPES:
- Identify shape type (rectangle, circle, polygon, etc.)
- Extract all coordinate points with their exact values
- Calculate dimensions (width, height, length, etc.)
- Calculate area and perimeter if applicable
- Note any measurements or dimensions shown
- Identify compass directions (N, S, E, W) if present

SPECIFIC ANALYSIS FOR TABULAR DATA:
- Extract all column headers and row data
- Include names, dates, document types, file numbers
- Extract all numerical values and considerations
- Include all remarks and annotations
- Preserve the table structure and relationships

OUTPUT FORMAT:
For TEXT DOCUMENTS: Extract text exactly as written including all tabular data
For TECHNICAL DIAGRAMS: Provide structured analysis including:
- Diagram type and title
- All coordinate points and measurements
- Geometric calculations (area, perimeter, dimensions)
- Text labels and annotations
- Compass directions or reference systems
For COMPLEX DOCUMENTS: Provide comprehensive analysis including:
- All text content from different layers
- Tabular data with headers and entries
- Any geometric or diagrammatic elements
- All visible text regardless of source

Begin analysis now:"""
        
        # Prepare content for Gemini
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=prompt_text),
                    types.Part.from_bytes(
                        mime_type="image/jpeg",
                        data=base64.b64decode(img_base64)
                    )
                ],
            ),
        ]
        
        # Generate content configuration
        generate_content_config = types.GenerateContentConfig(
            temperature=0.1,  # Low temperature for consistent analysis
            max_output_tokens=8000,
        )
        
        # Generate response
        response_text = ""
        for chunk in client.models.generate_content_stream(
            model=settings.gemini_model,
            contents=contents,
            config=generate_content_config,
        ):
            if chunk.text:
                response_text += chunk.text
        
        print(f"GEMINI ENHANCED ANALYSIS RESULT for {filename}: {response_text[:200]}...")
        return response_text if response_text else f"Image content from {filename} (analysis failed)"
        
    except Exception as e:
        print(f"Error analyzing image with Gemini: {e}")
        return f"Image content from {filename} (analysis error: {str(e)})"

def process_image_document(file_content: bytes, filename: str, content_type: str) -> Dict[str, Any]:
    """Process image document with advanced preprocessing for complex documents"""
    try:
        # Initialize Weaviate if needed
        from app.core.database import init_weaviate
        init_weaviate()
        
        # Read image
        image = Image.open(BytesIO(file_content))
        
        # Check if this might be a complex document that needs preprocessing
        is_complex_document = _is_complex_document(image, filename)
        
        if is_complex_document:
            print(f"Detected complex document: {filename}. Applying advanced preprocessing...")
            # Use advanced preprocessing for complex documents
            from app.services.image_preprocessing_service import image_preprocessor
            
            # Apply preprocessing to create multiple enhanced versions
            processed_images = image_preprocessor.preprocess_image(image, filename)
            
            # Analyze the complex document using multiple versions
            extracted_text = image_preprocessor.analyze_complex_document(processed_images, filename)
            
        else:
            print(f"Processing standard document: {filename}")
            # Use standard analysis for simple documents
            extracted_text = analyze_image_with_gemini(image, filename)
        
        # Generate document ID
        document_id = str(uuid.uuid4())
        
        # Store in Weaviate (vectorization handled automatically)
        collection = get_collection()
        
        collection.data.insert({
            "document_id": document_id,
            "page_number": 1,
            "content_type": "image",
            "extracted_text": extracted_text,
            "metadata": json.dumps({
                "filename": filename,
                "content_type": content_type,
                "size": len(file_content),
                "image_analysis": True,
                "complex_document": is_complex_document,
                "preprocessing_applied": is_complex_document
            }),
            "upload_timestamp": datetime.now().isoformat() + "Z",
        })
        
        return {
            "document_id": document_id,
            "message": f"Image analyzed and indexed successfully. Content: {extracted_text[:100]}...",
            "pages_processed": 1
        }
        
    except Exception as e:
        raise Exception(f"Error processing image: {str(e)}")

def _is_complex_document(image: Image.Image, filename: str) -> bool:
    """Determine if a document is complex and needs preprocessing"""
    try:
        # Convert to grayscale for analysis
        gray_image = image.convert('L')
        
        # Convert to numpy array
        img_array = np.array(gray_image)
        
        # Calculate image complexity metrics
        height, width = img_array.shape
        
        # Check for multiple indicators of complexity
        complexity_indicators = 0
        
        # 1. Check image size (larger images are more likely to be complex)
        if height > 2000 or width > 2000:
            complexity_indicators += 1
        
        # 2. Check for high variance (indicates multiple content types)
        variance = np.var(img_array)
        if variance > 5000:  # High variance indicates complex content
            complexity_indicators += 1
        
        # 3. Check filename for indicators of complexity
        complex_keywords = ['ledger', 'deed', 'plot', 'survey', 'record', 'index', 'register']
        if any(keyword in filename.lower() for keyword in complex_keywords):
            complexity_indicators += 1
        
        # 4. Check for multiple intensity levels (indicates layered content)
        unique_values = len(np.unique(img_array))
        if unique_values > 200:  # High number of unique values indicates complexity
            complexity_indicators += 1
        
        # 5. Check for text density (complex documents often have dense text)
        # Simple edge detection to estimate text density
        edges = np.abs(np.diff(img_array, axis=1))
        edge_density = np.sum(edges > 30) / (height * width)
        if edge_density > 0.1:  # High edge density indicates dense text
            complexity_indicators += 1
        
        # Consider complex if 3 or more indicators are present
        is_complex = complexity_indicators >= 3
        
        print(f"Complexity analysis for {filename}: {complexity_indicators}/5 indicators (Complex: {is_complex})")
        return is_complex
        
    except Exception as e:
        print(f"Error in complexity detection: {e}")
        # Default to complex if we can't determine
        return True

def process_text_document(file_content: bytes, filename: str, content_type: str) -> Dict[str, Any]:
    """Process text document and store in Weaviate"""
    try:
        # Initialize Weaviate if needed
        from app.core.database import init_weaviate
        init_weaviate()
        
        # Decode text content
        text_content = file_content.decode('utf-8', errors='ignore')
        
        # Split into chunks (simplified)
        chunks = [text_content[i:i+1000] for i in range(0, len(text_content), 1000)]
        
        # Generate document ID
        document_id = str(uuid.uuid4())
        
        collection = get_collection()
        
        for i, chunk in enumerate(chunks):
            collection.data.insert({
                "document_id": document_id,
                "page_number": i + 1,
                "content_type": "text",
                "extracted_text": chunk,
                "metadata": json.dumps({
                    "filename": filename,
                    "content_type": content_type,
                    "chunk_index": i
                }),
                "upload_timestamp": datetime.now().isoformat() + "Z",
            })
        
        return {
            "document_id": document_id,
            "message": f"Document processed and indexed successfully. Split into {len(chunks)} chunks.",
            "pages_processed": len(chunks)
        }
        
    except Exception as e:
        raise Exception(f"Error processing text document: {str(e)}")

def process_pdf_document(file_content: bytes, filename: str, content_type: str) -> Dict[str, Any]:
    """Process PDF document with proper PDF parsing"""
    try:
        # Initialize Weaviate if needed
        from app.core.database import init_weaviate
        init_weaviate()
        
        # Try to import PyPDF2 for PDF processing
        try:
            import PyPDF2
        except ImportError:
            # Fallback: treat as text document with a note
            print("⚠️  PyPDF2 not available, treating PDF as binary text")
            extracted_text = f"PDF document: {filename} (binary content, text extraction not available)"
        else:
            # Extract text from PDF
            pdf_reader = PyPDF2.PdfReader(BytesIO(file_content))
            extracted_text = ""
            
            # Limit to first 10 pages to avoid timeout on very large PDFs
            max_pages = min(len(pdf_reader.pages), 10)
            
            for page_num in range(max_pages):
                try:
                    page = pdf_reader.pages[page_num]
                    page_text = page.extract_text()
                    if page_text.strip():
                        extracted_text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
                except Exception as page_error:
                    print(f"Warning: Could not extract text from page {page_num + 1}: {page_error}")
                    continue
            
            if not extracted_text.strip():
                extracted_text = f"PDF document: {filename} (text extraction failed or document is image-based)"
        
        # Split into manageable chunks
        chunk_size = 2000  # Smaller chunks for better processing
        chunks = []
        
        if len(extracted_text) > chunk_size:
            # Split by paragraphs first, then by sentences
            paragraphs = extracted_text.split('\n\n')
            current_chunk = ""
            
            for paragraph in paragraphs:
                if len(current_chunk) + len(paragraph) <= chunk_size:
                    current_chunk += paragraph + "\n\n"
                else:
                    if current_chunk.strip():
                        chunks.append(current_chunk.strip())
                    current_chunk = paragraph + "\n\n"
            
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
        else:
            chunks = [extracted_text] if extracted_text.strip() else [f"PDF document: {filename}"]
        
        # Generate document ID
        document_id = str(uuid.uuid4())
        
        collection = get_collection()
        
        # Process each chunk
        for i, chunk in enumerate(chunks):
            if not chunk.strip():
                continue
            
            collection.data.insert({
                "document_id": document_id,
                "page_number": i + 1,
                "content_type": "pdf",
                "extracted_text": chunk,
                "metadata": json.dumps({
                    "filename": filename,
                    "content_type": content_type,
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                    "file_size": len(file_content)
                }),
                "upload_timestamp": datetime.now().isoformat() + "Z",
            })
        
        return {
            "document_id": document_id,
            "message": f"PDF processed and indexed successfully. Split into {len(chunks)} chunks from {max_pages} pages.",
            "pages_processed": len(chunks)
        }
        
    except Exception as e:
        raise Exception(f"Error processing PDF document: {str(e)}")

def process_document(file_content: bytes, filename: str, content_type: str) -> Dict[str, Any]:
    """Main document processing function"""
    
    if content_type.startswith("image/"):
        return process_image_document(file_content, filename, content_type)
    elif content_type == "application/pdf":
        return process_pdf_document(file_content, filename, content_type)
    else:
        # Default to text processing
        return process_text_document(file_content, filename, content_type)
