import os
import base64
from typing import List, Dict, Any
from io import BytesIO

from google import genai
from google.genai import types
import torch
from transformers import AutoModel, AutoTokenizer

from app.core.config import settings

gemini_client = None
embedding_model = None
embedding_tokenizer = None

def init_gemini():
    """Initialize Gemini client"""
    global gemini_client
    
    if not settings.gemini_api_key or settings.gemini_api_key == "your-gemini-api-key-here":
        print("⚠️  Warning: GEMINI_API_KEY not configured.")
        gemini_client = None
        return
    
    try:
        gemini_client = genai.Client(api_key=settings.gemini_api_key)
        print("Gemini client initialized")
    except Exception as e:
        print(f"⚠️  Warning: Failed to initialize Gemini: {e}")
        gemini_client = None

def init_embedding_model():
    """Initialize embedding model"""
    global embedding_model, embedding_tokenizer
    
    model_name = settings.embedding_model
    embedding_tokenizer = AutoTokenizer.from_pretrained(model_name)
    embedding_model = AutoModel.from_pretrained(model_name)
    embedding_model.eval()
    print("Embedding model initialized")

def get_embedding(text: str) -> List[float]:
    """Generate text embedding using the embedding model"""
    global embedding_model, embedding_tokenizer
    
    # Check if embedding model is available, if not try to initialize
    if not embedding_model or not embedding_tokenizer:
        init_embedding_model()
        if not embedding_model or not embedding_tokenizer:
            raise Exception("Embedding model not initialized.")
    
    inputs = embedding_tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
    
    with torch.no_grad():
        outputs = embedding_model(**inputs)
        embeddings = outputs.last_hidden_state.mean(dim=1).squeeze().numpy()
    
    return embeddings.tolist()

def process_image_for_embedding(image) -> List[float]:
    """Process image and return a simple embedding representation"""
    import numpy as np
    from PIL import Image
    
    # Convert image to base64 for Gemini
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
    
    # For now, use a simple hash-based embedding
    # In production, use a proper vision model like CLIP
    img_array = np.array(image.convert('RGB'))
    embedding = img_array.flatten()[:settings.embedding_dimension]
    
    # Normalize
    norm = np.linalg.norm(embedding)
    if norm > 0:
        embedding = embedding / norm
    
    return embedding.tolist()

def generate_response_with_gemini(query: str, context_docs: List[Dict], session_id: str, uploaded_files: List[Dict] = None) -> Dict[str, Any]:
    """Generate response using Gemini with Google Search tools"""
    global gemini_client
    
    # Check if Gemini is available, if not try to initialize
    if not gemini_client:
        init_gemini()
        if not gemini_client:
            raise Exception("Gemini client not initialized. Please check your GEMINI_API_KEY in the .env file.")
    
    # Import session context service
    from app.services.session_service import session_context
    
    # Get conversation context
    conversation_context = session_context.get_context(session_id)
    last_command_topic = session_context.get_last_command_topic(session_id)
    
    # Prepare context from retrieved documents
    context_text = ""
    sources = []
    
    # Add uploaded files context
    if uploaded_files:
        context_text += "\n=== Recently Uploaded Files ===\n"
        for i, file_doc in enumerate(uploaded_files):
            context_text += f"\n--- Uploaded File {i+1} ---\n"
            context_text += f"Document ID: {file_doc.get('document_id')}\n"
            context_text += f"Message: {file_doc.get('message')}\n"
            context_text += f"Pages Processed: {file_doc.get('pages_processed')}\n"
    
    # Add retrieved documents context
    for i, doc in enumerate(context_docs):
        obj = doc["object"]
        props = obj.properties
        
        context_text += f"\n--- Retrieved Document {i+1} ---\n"
        context_text += f"Content Type: {props.get('content_type', 'unknown')}\n"
        context_text += f"Extracted Text: {props.get('extracted_text', '')}\n"
        
        sources.append({
            "document_id": props.get("document_id"),
            "page_number": props.get("page_number"),
            "content_type": props.get("content_type"),
            "score": doc["final_score"]
        })
    
    # Prepare the prompt
    
    if uploaded_files:
        # When files are uploaded, ONLY use the uploaded files - ignore all retrieved documents
        prompt = f"""
You are an advanced AI assistant specializing in both text documents and technical diagrams. The user has uploaded {len(uploaded_files)} file(s) and asked: "{query}"

IMPORTANT: You must ONLY analyze the uploaded files. Do NOT reference any other documents or sources.
The uploaded files contain the exact information needed to answer the user's question.

Context from uploaded files:
{context_text}

Please provide a CONCISE and DIRECT answer based ONLY on the uploaded files. 

SPECIAL INSTRUCTIONS FOR TECHNICAL DIAGRAMS:
- If the uploaded file is a technical diagram, plot, or geometric shape, provide detailed analysis
- Extract all coordinates, measurements, dimensions, and geometric properties
- Calculate areas, perimeters, and other mathematical properties where applicable
- Identify shapes, vertices, and spatial relationships
- Note compass directions, scales, and reference systems

CRITICAL: 
- If the user asks for a specific command (like "which command is used to change directory"), give ONLY the command name and brief explanation
- If the uploaded files contain text content, focus ONLY on the specific information requested
- For technical diagrams, provide comprehensive geometric and spatial analysis
- Do NOT provide the entire document content unless specifically asked
- Be direct and to the point
- Do not mention any other documents or sources

Answer:
"""
    else:
        # When no files are uploaded, use retrieved documents as normal
        prompt = f"""
You are an advanced AI assistant with access to a multimodal document collection and Google Search, specializing in both text documents and technical diagrams.

User Query: {query}

{f"CONVERSATION CONTEXT:{chr(10)}{conversation_context}{chr(10)}{chr(10)}" if conversation_context else ""}
{f"LAST COMMAND TOPIC DISCUSSED: {last_command_topic}{chr(10)}{chr(10)}" if last_command_topic else ""}

Context from retrieved documents:
{context_text}

CRITICAL CONTEXTUAL INTELLIGENCE RULES:
1. **Follow-up Questions**: If the user asks "how to use it?" or similar follow-up questions, focus ONLY on the specific command/topic from the previous context
2. **Context Awareness**: Understand what "it" refers to based on the conversation flow and last command topic
3. **Specificity**: For command-related questions, provide ONLY the specific command information requested
4. **Avoid Information Dumps**: Do NOT list all available commands when asked about one specific command
5. **Reference Resolution**: If user says "it", "this command", "how to use it", refer to the last command topic discussed

SPECIAL INSTRUCTIONS FOR TECHNICAL DIAGRAMS:
- If the retrieved documents contain technical diagrams, plots, or geometric shapes, provide detailed analysis
- Extract all coordinates, measurements, dimensions, and geometric properties
- Calculate areas, perimeters, and other mathematical properties where applicable
- Identify shapes, vertices, and spatial relationships
- Note compass directions, scales, and reference systems
- Provide step-by-step calculations for geometric problems

Requirements:
1. **Contextual Responses**: If user asks about a specific command, provide ONLY that command's usage
2. **Follow-up Intelligence**: Understand references like "it", "this command", "how to use it" in context
3. **Conciseness**: Be direct and focused - avoid lengthy explanations unless requested
4. **Relevance**: Only provide information directly related to the specific question
5. **No Command Dumps**: Never list all commands when asked about one specific command
6. **Context Priority**: Use conversation context to understand what "it" refers to

Answer:
"""
    
    # Prepare content for Gemini
    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=prompt),
            ],
        ),
    ]
    
    # Configure Gemini with Google Search
    tools = [
        types.Tool(googleSearch=types.GoogleSearch()),
    ]
    
    generate_content_config = types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(
            thinking_budget=0,
        ),
        tools=tools,
        temperature=settings.gemini_temperature,
        max_output_tokens=settings.gemini_max_tokens,
    )
    
    try:
        response_text = ""
        reasoning = ""
        
        for chunk in gemini_client.models.generate_content_stream(
            model=settings.gemini_model,
            contents=contents,
            config=generate_content_config,
        ):
            if chunk.text:
                response_text += chunk.text
        
        # Track the conversation in session context
        session_context.add_message(session_id, "user", query)
        session_context.add_message(session_id, "assistant", response_text, sources)
        
        return {
            "response": response_text,
            "sources": sources,
            "reasoning": reasoning
        }
        
    except Exception as e:
        raise Exception(f"Error generating response: {str(e)}")

def get_mock_gemini_response(query: str, context_docs: List[Dict]) -> Dict[str, Any]:
    """Return mock response for testing without Gemini"""
    # Prepare sources from context docs
    sources = []
    for doc in context_docs:
        obj = doc["object"]
        props = obj.properties
        sources.append({
            "document_id": props.get("document_id", "mock_doc"),
            "page_number": props.get("page_number", 1),
            "content_type": props.get("content_type", "text"),
            "score": doc.get("final_score", 0.9)
        })
    
    # Generate a mock response
    mock_response = f"""
I understand you're asking about: "{query}"

Based on the available information in our document collection, I can provide you with some insights. The search found {len(context_docs)} relevant documents that contain information related to your query.

**Key Findings:**
- This is a mock response for testing purposes
- The system is running in demo mode without external AI services
- Your query was: "{query}"
- Found {len(sources)} relevant documents in the knowledge base

**Sources:**
{chr(10).join([f"- Document {i+1}: {source['document_id']} (Page {source['page_number']}, Type: {source['content_type']})" for i, source in enumerate(sources)])}

**Note:** This is a demonstration response. In the full system with configured AI services, you would receive detailed, contextual answers based on your document collection and real-time web search capabilities.

To enable full functionality, please configure your Weaviate and Gemini API credentials in the .env file.
"""
    
    return {
        "response": mock_response.strip(),
        "sources": sources,
        "reasoning": "Mock response generated for testing without external AI services. Configure API keys to enable full functionality."
    }
