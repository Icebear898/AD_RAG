# Advanced Multimodal RAG System - Complete Documentation

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Technology Stack](#technology-stack)
4. [Backend Structure](#backend-structure)
5. [Frontend Structure](#frontend-structure)
6. [Configuration](#configuration)
7. [API Endpoints](#api-endpoints)
8. [Services & Modules](#services--modules)
9. [Models & AI Integration](#models--ai-integration)
10. [Database Schema](#database-schema)
11. [Installation & Setup](#installation--setup)
12. [Usage Examples](#usage-examples)
13. [Deployment](#deployment)

---

## 🚀 Project Overview

**Advanced Multimodal RAG System** is a sophisticated Retrieval-Augmented Generation (RAG) application that combines multiple AI models and technologies to provide intelligent document analysis and question-answering capabilities. The system supports various document types including PDFs, images, text files, and more.

### Key Features
- **Multimodal Document Processing**: Handles text, images, PDFs, and other formats
- **Advanced Search**: Hybrid search combining semantic and keyword matching
- **Real-time Chat Interface**: ChatGPT-like UI for document interaction
- **File Upload Integration**: Direct file upload in chat interface
- **Vector Database**: Weaviate for efficient document storage and retrieval
- **AI-Powered Responses**: Gemini 2.5 Flash Lite for intelligent responses

---

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   External      │
│   (React)       │◄──►│   (FastAPI)     │◄──►│   Services      │
│                 │    │                 │    │                 │
│ • Chat UI       │    │ • API Routes    │    │ • Weaviate DB   │
│ • File Upload   │    │ • AI Services   │    │ • Gemini AI     │
│ • Document View │    │ • Document Proc │    │ • Embedding     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## 🛠️ Technology Stack

### Backend Technologies
- **FastAPI**: Modern, fast web framework for building APIs
- **Python 3.13**: Programming language
- **Weaviate**: Vector database for document storage and retrieval
- **Google Gemini 2.5 Flash Lite**: AI model for text generation and vision
- **Sentence Transformers**: For text embeddings
- **PyTorch**: Deep learning framework
- **Pillow**: Image processing
- **PyPDF2**: PDF document processing
- **Uvicorn**: ASGI server

### Frontend Technologies
- **React 18**: JavaScript library for building user interfaces
- **Tailwind CSS**: Utility-first CSS framework
- **Axios**: HTTP client for API requests
- **React Markdown**: Markdown rendering
- **React Dropzone**: File upload component
- **Lucide React**: Icon library

### AI & ML Models
- **Gemini 2.5 Flash Lite**: Primary AI model for text generation and vision
- **Sentence Transformers**: Text embedding models
- **Custom Hybrid Search**: Combines semantic and keyword search

---

## 📁 Backend Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   ├── core/                      # Core configuration and database
│   │   ├── __init__.py
│   │   ├── config.py              # Application configuration
│   │   └── database.py            # Weaviate database setup
│   ├── models/                    # Pydantic models
│   │   ├── __init__.py
│   │   ├── chat.py               # Chat-related models
│   │   └── upload.py             # Upload-related models
│   ├── services/                  # Business logic services
│   │   ├── __init__.py
│   │   ├── ai_service.py         # AI/Gemini integration
│   │   ├── document_service.py   # Document processing
│   │   ├── hybrid_search_service.py # Hybrid search logic
│   │   ├── search_service.py     # Basic search functionality
│   │   └── weaviate_rag_service.py # Weaviate RAG operations
│   └── api/                      # API routes
│       ├── __init__.py
│       └── routes/
│           ├── __init__.py
│           ├── chat.py           # Chat endpoints
│           ├── chat_with_files.py # Chat with file upload
│           ├── health.py         # Health check endpoints
│           └── upload.py         # File upload endpoints
├── requirements.txt               # Python dependencies
├── Dockerfile                    # Docker configuration
├── env.example                   # Environment variables template
└── run.py                        # Application runner
```

---

## 🎨 Frontend Structure

```
frontend/
├── public/                       # Static files
│   ├── index.html
│   ├── favicon.ico
│   └── manifest.json
├── src/
│   ├── App.js                    # Main React component
│   ├── App.css                   # Main styles
│   ├── index.js                  # React entry point
│   ├── index.css                 # Global styles
│   ├── components/               # React components
│   │   ├── ChatInterface.js      # Main chat interface
│   │   ├── ChatHistory.js        # Chat history display
│   │   └── DocumentUpload.js     # File upload component
│   └── services/
│       └── api.js                # API service functions
├── package.json                  # Node.js dependencies
├── tailwind.config.js            # Tailwind CSS configuration
└── Dockerfile                    # Docker configuration
```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```bash
# Weaviate Configuration
WEAVIATE_URL=https://your-cluster-url.weaviate.network
WEAVIATE_API_KEY=your-weaviate-api-key-here

# Gemini AI Configuration
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-2.0-flash-exp

# Application Configuration
DEBUG=True
LOG_LEVEL=INFO
```

### Frontend Environment

Create `frontend/.env.local`:

```bash
REACT_APP_API_URL=http://localhost:8000
```

---

## 🔌 API Endpoints

### Health Check
- `GET /api/health` - Check system health and service status

### Chat Endpoints
- `POST /api/chat` - Chat without file upload
- `POST /api/chat-with-files` - Chat with file upload support

### Upload Endpoints
- `POST /api/upload` - Upload and process documents

### Request/Response Models

#### Chat Request
```json
{
  "query": "What is computer network?",
  "session_id": "optional-session-id"
}
```

#### Chat with Files Request
```json
FormData with:
- message: "What is in this document?"
- files: [file1.pdf, image1.jpg, ...]
```

#### Response
```json
{
  "response": "Computer network is...",
  "session_id": "session-id",
  "sources": [
    {
      "document_id": "doc-123",
      "page_number": 1,
      "content_type": "pdf",
      "score": 0.95
    }
  ],
  "reasoning": "Generated using hybrid search"
}
```

---

## 🔧 Services & Modules

### 1. AI Service (`ai_service.py`)

**Purpose**: Handles all AI model interactions and response generation.

**Key Functions**:
- `init_gemini()`: Initialize Gemini AI client
- `init_embedding_model()`: Initialize text embedding model
- `generate_response_with_gemini()`: Generate responses using Gemini
- `analyze_image_with_gemini()`: Extract text from images using Gemini Vision
- `get_embedding()`: Generate text embeddings

**Configuration**:
- Model: Gemini 2.5 Flash Lite
- Features: Text generation, image analysis, web search integration

### 2. Document Service (`document_service.py`)

**Purpose**: Handles document processing and storage.

**Key Functions**:
- `process_document()`: Main document processing function
- `process_image_document()`: Process and analyze images
- `process_pdf_document()`: Extract text from PDFs
- `process_text_document()`: Handle text documents
- `analyze_image_with_gemini()`: Use Gemini Vision for image analysis

**Supported Formats**:
- Images: PNG, JPG, JPEG, GIF, BMP, WebP
- Documents: PDF, TXT, DOCX, XLSX, CSV

### 3. Hybrid Search Service (`hybrid_search_service.py`)

**Purpose**: Implements advanced search combining multiple techniques.

**Key Functions**:
- `adaptive_hybrid_search()`: Main search function with adaptive parameters
- `hybrid_search_with_files()`: Search with uploaded file context
- `hybrid_search()`: Basic hybrid search implementation

**Search Types**:
- **Semantic Search**: Vector similarity search
- **Keyword Search**: BM25-based search
- **Hybrid Search**: Weighted combination of both
- **Adaptive Search**: Automatically adjusts weights based on query type

### 4. Database Service (`database.py`)

**Purpose**: Manages Weaviate database operations.

**Key Functions**:
- `init_weaviate()`: Initialize Weaviate connection
- `create_collections()`: Create database collections
- `get_collection()`: Retrieve collection instance

**Configuration**:
- Vectorizer: text2vec-weaviate
- Vector Index: HNSW
- Collection: MULTIMODAL_RAG_V2

### 5. Weaviate RAG Service (`weaviate_rag_service.py`)

**Purpose**: Handles RAG-specific database operations.

**Key Functions**:
- `store_document()`: Store documents in Weaviate
- `search_documents()`: Search stored documents
- `get_document_by_id()`: Retrieve specific documents

---

## 🤖 Models & AI Integration

### Primary AI Model: Gemini 2.5 Flash Lite

**Capabilities**:
- **Text Generation**: Natural language responses
- **Vision Processing**: Image analysis and text extraction
- **Web Search**: Real-time information retrieval
- **Multimodal Understanding**: Handles text and images together

**Configuration**:
```python
model_name = "gemini-2.0-flash-exp"
features = ["text", "vision", "web_search"]
```

### Embedding Model: Sentence Transformers

**Model**: All-MiniLM-L6-v2 (default)
**Purpose**: Convert text to vector embeddings for semantic search
**Dimensions**: 384-dimensional vectors

### Search Algorithm: Hybrid Search

**Components**:
1. **Dense Search**: Semantic similarity using embeddings
2. **Sparse Search**: Keyword matching using BM25
3. **Adaptive Weighting**: Dynamic alpha parameter based on query type

**Alpha Values**:
- Technical queries: α = 0.8 (more semantic)
- Conceptual queries: α = 0.6 (balanced)
- General queries: α = 0.4 (more keyword-based)

---

## 🗄️ Database Schema

### Weaviate Collection: MULTIMODAL_RAG_V2

**Properties**:
```json
{
  "document_id": "string",      // Unique document identifier
  "page_number": "int",         // Page number (for multi-page docs)
  "content_type": "string",     // Document type (pdf, image, text)
  "extracted_text": "text",     // Extracted text content
  "metadata": "text",           // JSON metadata (filename, size, etc.)
  "upload_timestamp": "date"    // Upload timestamp
}
```

**Vector Configuration**:
- Vectorizer: text2vec-weaviate
- Vector Index: HNSW
- Distance Metric: Cosine similarity

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.13+
- Node.js 18+
- Weaviate Cloud account
- Google AI Studio account

### Backend Setup

1. **Clone and Navigate**:
```bash
cd backend
```

2. **Create Virtual Environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure Environment**:
```bash
cp env.example .env
# Edit .env with your API keys
```

5. **Run Application**:
```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

1. **Navigate to Frontend**:
```bash
cd frontend
```

2. **Install Dependencies**:
```bash
npm install
```

3. **Configure Environment**:
```bash
cp env.example .env.local
# Edit .env.local with API URL
```

4. **Run Development Server**:
```bash
npm start
```

### Docker Setup

1. **Build and Run**:
```bash
docker-compose up --build
```

---

## 💡 Usage Examples

### 1. Upload and Chat with Documents

```bash
# Upload a PDF document
curl -X POST http://localhost:8000/api/upload \
  -F "file=@document.pdf"

# Chat with uploaded document
curl -X POST http://localhost:8000/api/chat-with-files \
  -F "message=What is this document about?" \
  -F "files=@document.pdf"
```

### 2. Image Analysis

```bash
# Upload and analyze image
curl -X POST http://localhost:8000/api/chat-with-files \
  -F "message=What text is in this image?" \
  -F "files=@image.jpg"
```

### 3. Frontend Usage

1. Open `http://localhost:3000`
2. Upload documents using the file upload area
3. Type questions in the chat interface
4. Get intelligent responses based on uploaded content

---

## 🐳 Deployment

### Docker Deployment

1. **Build Images**:
```bash
docker-compose build
```

2. **Run Services**:
```bash
docker-compose up -d
```

### Production Deployment

1. **Environment Setup**:
```bash
# Set production environment variables
export ENVIRONMENT=production
export DEBUG=False
```

2. **Run with Production Server**:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

3. **Frontend Build**:
```bash
cd frontend
npm run build
```

---

## 🔍 Key Features Explained

### 1. Multimodal Processing
- **Images**: Uses Gemini Vision to extract text and analyze content
- **PDFs**: Extracts text using PyPDF2 and processes page by page
- **Text Files**: Direct processing and embedding generation

### 2. Hybrid Search
- **Semantic Search**: Finds documents by meaning using embeddings
- **Keyword Search**: Finds documents by exact word matches
- **Adaptive Weighting**: Automatically adjusts search strategy based on query type

### 3. Real-time Chat
- **File Upload Integration**: Upload files directly in chat interface
- **Context Awareness**: Maintains conversation context
- **Source Attribution**: Shows which documents were used for responses

### 4. Advanced AI Integration
- **Gemini 2.5 Flash Lite**: Latest Google AI model for generation
- **Vision Capabilities**: Advanced image analysis and text extraction
- **Web Search**: Real-time information when needed

---

## 🛡️ Security & Best Practices

### Security Features
- **API Key Management**: Secure storage of API keys
- **CORS Configuration**: Proper cross-origin resource sharing
- **Input Validation**: Pydantic models for request validation
- **Error Handling**: Comprehensive error handling and logging

### Performance Optimizations
- **Vector Indexing**: Efficient HNSW indexing for fast search
- **Caching**: Model initialization and connection pooling
- **Async Processing**: Asynchronous operations for better performance
- **Resource Management**: Proper cleanup of connections and resources

---

## 📊 Monitoring & Logging

### Health Monitoring
- **Health Check Endpoint**: `/api/health`
- **Service Status**: Individual service health monitoring
- **Connection Status**: Database and AI service connectivity

### Logging
- **Request Logging**: All API requests and responses
- **Error Logging**: Comprehensive error tracking
- **Performance Metrics**: Response times and throughput

---

## 🔧 Troubleshooting

### Common Issues

1. **Weaviate Connection Error**:
   - Check WEAVIATE_URL and WEAVIATE_API_KEY
   - Verify network connectivity
   - Check Weaviate cluster status

2. **Gemini API Error**:
   - Verify GEMINI_API_KEY is correct
   - Check API quota and limits
   - Ensure model name is correct

3. **File Upload Issues**:
   - Check file size limits (50MB)
   - Verify supported file formats
   - Check server storage space

### Debug Mode
```bash
export DEBUG=True
export LOG_LEVEL=DEBUG
```

---

## 📈 Future Enhancements

### Planned Features
- **Multi-language Support**: Support for multiple languages
- **Advanced OCR**: Integration with specialized OCR tools
- **Document Comparison**: Compare multiple documents
- **Export Functionality**: Export conversations and results
- **User Authentication**: User management and access control
- **Advanced Analytics**: Usage analytics and insights

### Performance Improvements
- **Caching Layer**: Redis integration for response caching
- **Load Balancing**: Multiple worker instances
- **Database Optimization**: Query optimization and indexing
- **CDN Integration**: Static asset delivery optimization
- **Extended Timeouts**: 10-minute timeout configuration for advanced preprocessing
- **Progress Indicators**: Enhanced loading messages for complex document analysis

---

## 📞 Support & Contact

For technical support, issues, or feature requests:
- **Documentation**: This comprehensive guide
- **API Documentation**: Available at `/docs` when running the server
- **Health Check**: Use `/api/health` to verify system status

---

## 📄 License

This project is part of the Advanced RAG development series and follows standard open-source licensing practices.

---

**Last Updated**: December 2024
**Version**: 1.0.0
**Status**: Production Ready ✅
