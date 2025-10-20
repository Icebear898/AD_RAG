# Advanced Multimodal RAG Backend

A comprehensive FastAPI backend for advanced multimodal Retrieval-Augmented Generation (RAG) with Weaviate integration, supporting documents with images, scanned pages, graphs, plots, tables, and charts.

## Features

- **Weaviate Cloud Integration**: Hybrid search with reranking
- **Multimodal Document Processing**: PDF, DOCX, images, text files
- **Gemini 2.0 Flash Integration**: Advanced AI responses
- **Chat History Management**: Persistent chat sessions
- **Batch Document Upload**: Multiple file processing
- **OCR and Image Analysis**: Text extraction from images
- **Table and Chart Processing**: Structured data extraction

## Prerequisites

- Python 3.8+
- Weaviate Cloud account
- Google Gemini API key
- Tesseract OCR (for image processing)

## Installation

1. **Clone and navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Tesseract OCR:**
   
   **macOS:**
   ```bash
   brew install tesseract
   ```
   
   **Ubuntu/Debian:**
   ```bash
   sudo apt-get install tesseract-ocr
   ```
   
   **Windows:**
   Download from: https://github.com/UB-Mannheim/tesseract/wiki

4. **Environment Setup:**
   
   Copy the example environment file:
   ```bash
   cp env.example .env
   ```
   
   Edit `.env` with your credentials:
   ```env
   # Weaviate Configuration
   WEAVIATE_URL=your_weaviate_cloud_url_here
   WEAVIATE_API_KEY=your_weaviate_api_key_here
   
   # Gemini Configuration
   GEMINI_API_KEY=your_gemini_api_key_here
   
   # Database Configuration
   DATABASE_URL=sqlite:///./rag_chat.db
   
   # Server Configuration
   HOST=0.0.0.0
   PORT=8000
   DEBUG=True
   
   # File Upload Configuration
   MAX_FILE_SIZE=20971520  # 20MB in bytes
   UPLOAD_DIR=./uploads
   ALLOWED_EXTENSIONS=pdf,doc,docx,txt,png,jpg,jpeg
   
   # CORS Configuration
   CORS_ORIGINS=http://localhost:3000,http://localhost:5173
   ```

## Quick Start

1. **Using the startup script (recommended):**
   ```bash
   python start.py
   ```

2. **Manual startup:**
   ```bash
   python main.py
   ```

3. **Using uvicorn directly:**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Chat Endpoints
- `POST /api/chat/send` - Send message and get AI response
- `GET /api/chat/sessions` - Get all chat sessions
- `POST /api/chat/sessions` - Create new chat session
- `GET /api/chat/sessions/{id}/messages` - Get chat messages
- `DELETE /api/chat/sessions/{id}` - Delete chat session

### Document Endpoints
- `POST /api/documents/upload` - Upload single document
- `POST /api/documents/upload/batch` - Upload multiple documents
- `GET /api/documents/` - Get all documents
- `GET /api/documents/{id}` - Get specific document
- `DELETE /api/documents/{id}` - Delete document
- `POST /api/documents/{id}/reprocess` - Reprocess document
- `GET /api/documents/stats/summary` - Get document statistics

### Search Endpoints
- `POST /api/search/rag` - Perform RAG search
- `POST /api/search/semantic` - Semantic search only
- `POST /api/search/keyword` - Keyword search only
- `POST /api/search/hybrid` - Hybrid search with custom parameters

## Configuration

### Weaviate Setup
1. Create a Weaviate Cloud instance
2. Get your cluster URL and API key
3. The system will automatically create the required collection

### Supported File Types
- **PDF**: Text extraction, image extraction, table detection
- **DOCX**: Text and embedded images
- **Images**: PNG, JPG, JPEG with OCR
- **Text**: Plain text files

### Processing Features
- **Chunking**: Configurable chunk size (default: 1000 chars)
- **Overlap**: Chunk overlap for context preservation (default: 200 chars)
- **OCR**: Automatic text extraction from images
- **Table Detection**: Structured data extraction
- **Metadata**: Automatic document analysis and tagging

## Usage Examples

### Upload Documents
```python
import requests

# Upload a single document
with open('document.pdf', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8000/api/documents/upload', files=files)
    print(response.json())
```

### Send Chat Message
```python
import requests

# Send message with Weaviate RAG
data = {
    "message": "What is machine learning?",
    "use_weaviate": True
}
response = requests.post('http://localhost:8000/api/chat/send', json=data)
print(response.json())
```

### Perform Search
```python
import requests

# Hybrid search with reranking
data = {
    "query": "artificial intelligence",
    "use_hybrid_search": True,
    "top_k": 5,
    "rerank": True
}
response = requests.post('http://localhost:8000/api/search/rag', json=data)
print(response.json())
```

## Architecture

```
backend/
├── main.py                 # FastAPI application entry point
├── config.py              # Configuration management
├── database.py            # Database connection and setup
├── models.py              # SQLAlchemy models and Pydantic schemas
├── requirements.txt       # Python dependencies
├── start.py              # Startup script with dependency checks
├── env.example           # Environment variables template
├── routers/              # API route handlers
│   ├── chat.py          # Chat endpoints
│   ├── documents.py     # Document management
│   └── search.py        # Search functionality
└── services/            # Business logic services
    ├── weaviate_service.py    # Weaviate integration
    ├── gemini_service.py      # Gemini AI integration
    └── document_processor.py  # Document processing
```

## Troubleshooting

### Common Issues

1. **Weaviate Connection Failed**
   - Check your WEAVIATE_URL and WEAVIATE_API_KEY
   - Ensure your Weaviate instance is running

2. **Gemini API Errors**
   - Verify your GEMINI_API_KEY is valid
   - Check API quota limits

3. **OCR Issues**
   - Ensure Tesseract is installed and in PATH
   - For better OCR, consider using cloud OCR services

4. **File Upload Errors**
   - Check file size limits (default: 20MB)
   - Verify file extensions are supported
   - Ensure upload directory has write permissions

### Logs
The application logs important events. Check the console output for:
- Weaviate connection status
- Document processing progress
- API request/response logs

## Development

### Adding New File Types
1. Extend `ALLOWED_EXTENSIONS` in config
2. Add processor method in `document_processor.py`
3. Update `supported_types` dictionary

### Custom Vectorizers
Modify `weaviate_service.py` to use different vectorizers:
- OpenAI embeddings
- Cohere embeddings
- Custom embeddings

### Extending Search
Add new search methods in `search.py`:
- Custom similarity metrics
- Advanced filtering
- Result post-processing

## Production Deployment

### Environment Variables
Set production values:
```env
DEBUG=False
HOST=0.0.0.0
PORT=8000
DATABASE_URL=postgresql://user:pass@localhost/rag_db
```

### Database
For production, use PostgreSQL:
```bash
pip install psycopg2-binary
```

### Security
- Use environment variables for secrets
- Enable HTTPS in production
- Implement proper CORS settings
- Add authentication if needed

## License

This project is part of the Advanced RAG system for educational purposes.
