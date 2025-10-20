# Advanced Multimodal RAG System

A sophisticated Retrieval-Augmented Generation (RAG) system that combines text, images, tables, charts, and other multimodal content using Weaviate vector database, Gemini 2.5 Flash Lite with Google Search capabilities, and a modern React frontend.

## Features

### 🔍 Advanced Search Capabilities
- **Hybrid Search**: Combines semantic vector search with keyword-based BM25 search
- **Reranking**: Intelligent result reranking based on content type and relevance
- **Multimodal Retrieval**: Handles text, images, tables, charts, and scanned documents

### 🤖 AI-Powered Response Generation
- **Gemini 2.5 Flash Lite**: Latest Google AI model with Google Search integration
- **Context-Aware**: Uses retrieved documents to provide accurate, sourced responses
- **Elaborate Answers**: Generates detailed, comprehensive responses with reasoning

### 📚 Document Processing
- **Multiple Formats**: Supports PDFs, images (PNG, JPG, GIF), text files, Word documents
- **OCR Capabilities**: Extracts text from scanned documents and images
- **Content Analysis**: Identifies and processes tables, charts, and visual elements

### 💬 Interactive Chat Interface
- **Real-time Chat**: Modern React-based chat interface with markdown support
- **Chat History**: Persistent session management and conversation history
- **File Upload**: Drag-and-drop document upload with progress tracking

### 🔧 Technical Features
- **Weaviate Integration**: Advanced vector database with multi-vector support
- **Session Management**: Persistent chat sessions with export capabilities
- **RESTful API**: FastAPI backend with comprehensive endpoints
- **Responsive Design**: Mobile-friendly React frontend with Tailwind CSS

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend│    │  FastAPI Backend│    │  Weaviate DB    │
│                 │    │                 │    │                 │
│  • Chat Interface│◄──►│  • Modular API  │◄──►│  • Vector Store │
│  • File Upload  │    │  • AI Service   │    │  • Hybrid Search│
│  • Chat History │    │  • Search Service│   │  • Multi-vector │
│  • ScrapCo UI   │    │  • Document Svc │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Gemini 2.5    │
                       │  Flash Lite     │
                       │  + Google Search│
                       └─────────────────┘
```

### Modular Backend Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── core/                   # Core configuration and database
│   │   ├── __init__.py
│   │   ├── config.py          # Settings and configuration
│   │   └── database.py        # Weaviate connection and setup
│   ├── models/                 # Pydantic models
│   │   ├── __init__.py
│   │   ├── chat.py            # Chat request/response models
│   │   └── upload.py          # Upload response models
│   ├── services/              # Business logic services
│   │   ├── __init__.py
│   │   ├── ai_service.py      # Gemini AI integration
│   │   ├── search_service.py  # Hybrid search logic
│   │   └── document_service.py # Document processing
│   └── api/                   # API routes
│       ├── __init__.py
│       └── routes/
│           ├── __init__.py
│           ├── chat.py        # Chat endpoints
│           ├── upload.py      # Upload endpoints
│           └── health.py      # Health check endpoints
├── run.py                     # Application runner
├── requirements.txt           # Python dependencies
├── Dockerfile                 # Docker configuration
└── env.example               # Environment variables template
```

## Prerequisites

### Required Services
1. **Weaviate Cluster**: 
   - Create a free 14-day sandbox at [Weaviate Cloud](https://console.weaviate.cloud/)
   - Or use [Embedded Weaviate](https://docs.weaviate.io/deploy/installation-guides/embedded)
   - Or [Local deployment](https://docs.weaviate.io/deploy/installation-guides/docker-installation)

2. **Google Gemini API Key**:
   - Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)

### System Requirements
- Python 3.8+
- Node.js 16+
- 5-10 GB RAM (for model processing)
- GPU recommended (optional, for faster processing)

## Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd advanced-multimodal-rag
```

### 2. Backend Setup

#### Option A: Automated Setup (Recommended)
```bash
cd backend

# For Linux/Mac
chmod +x setup.sh
./setup.sh

# For Windows
setup.bat
```

#### Option B: Manual Setup
```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# Linux/Mac:
source venv/bin/activate
# Windows:
# venv\Scripts\activate.bat

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp env.example .env
```

#### Set Environment Variables
Update the `.env` file in the `backend` directory:
```bash
# Weaviate Configuration
WEAVIATE_URL=your_weaviate_cluster_url
WEAVIATE_API_KEY=your_weaviate_api_key

# Gemini Configuration
GEMINI_API_KEY=your_gemini_api_key

# Optional: Custom settings
MAX_FILE_SIZE=52428800  # 50MB
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

#### Run the Backend
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate.bat  # Windows

# Run the application
python run.py
```

The API will be available at `http://localhost:8000`

#### Alternative: Direct Uvicorn
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Frontend Setup

#### Install Node.js Dependencies
```bash
cd frontend
npm install
```

#### Set Environment Variables
Create a `.env` file in the `frontend` directory:
```bash
REACT_APP_API_URL=http://localhost:8000
```

#### Run the Frontend
```bash
npm start
```

The React app will be available at `http://localhost:3000`

## Usage

### 1. Upload Documents
- Navigate to the "Upload" tab
- Drag and drop or select files (images, PDFs, text files)
- Supported formats: PNG, JPG, GIF, PDF, TXT, DOC, DOCX
- Maximum file size: 50MB

### 2. Chat with Your Documents
- Go to the "Chat" tab
- Ask questions about your uploaded documents
- The system will:
  - Perform hybrid search across your document collection
  - Rerank results based on relevance and content type
  - Generate comprehensive answers using Gemini with Google Search
  - Provide source citations and reasoning

### 3. View Chat History
- Access the "History" tab to see all previous conversations
- Load previous sessions
- Export chat history as JSON
- Search and filter conversations

## API Endpoints

### Core Endpoints
- `GET /` - API status and information
- `GET /health` - Health check for all services
- `POST /chat` - Send a message and get AI response
- `POST /upload` - Upload and process documents

### Chat Endpoint
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the main findings in the research paper?",
    "session_id": "optional-session-id",
    "include_images": true
  }'
```

### Upload Endpoint
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@document.pdf"
```

## Configuration

### Weaviate Configuration
The system automatically creates a collection named "MultimodalDocuments" with:
- Text and image vector embeddings
- Metadata for document type, page numbers, timestamps
- Hybrid search capabilities

### Gemini Configuration
- Model: `gemini-2.5-flash-lite`
- Google Search integration enabled
- Temperature: 0.7 for balanced creativity and accuracy
- Max tokens: 2048 for detailed responses

### Embedding Model
- Default: `sentence-transformers/all-MiniLM-L6-v2`
- Dimension: 384
- Supports multiple languages

## Advanced Features

### Hybrid Search
Combines multiple search strategies:
1. **Semantic Search**: Vector similarity using embeddings
2. **Keyword Search**: BM25-based text matching
3. **Reranking**: Content-type aware scoring
4. **Multi-vector**: Separate embeddings for text and images

### Document Processing Pipeline
1. **Upload**: File validation and preprocessing
2. **Extraction**: Text extraction from various formats
3. **OCR**: Optical Character Recognition for images
4. **Chunking**: Intelligent document segmentation
5. **Embedding**: Multi-vector embedding generation
6. **Indexing**: Storage in Weaviate with metadata

### Response Generation
1. **Retrieval**: Hybrid search across document collection
2. **Context Building**: Aggregation of relevant content
3. **AI Generation**: Gemini with Google Search for comprehensive answers
4. **Source Attribution**: Detailed citation of retrieved documents

## Troubleshooting

### Common Issues

#### Weaviate Connection Error
```
Error: Weaviate client not initialized
```
**Solution**: Check your `WEAVIATE_URL` and `WEAVIATE_API_KEY` environment variables.

#### Gemini API Error
```
Error: GEMINI_API_KEY environment variable is required
```
**Solution**: Ensure your Gemini API key is set in the `.env` file.

#### Memory Issues
```
OutOfMemoryError: CUDA out of memory
```
**Solution**: Reduce batch size or use CPU instead of GPU for embedding generation.

#### File Upload Fails
```
Error: File too large
```
**Solution**: Check file size limits (default 50MB) and supported formats.

### Performance Optimization

#### For Large Document Collections
- Use GPU acceleration for embedding generation
- Implement batch processing for document uploads
- Configure Weaviate with appropriate vector index settings

#### For High Traffic
- Implement Redis caching for frequent queries
- Use connection pooling for database connections
- Consider horizontal scaling with load balancers

## Development

### Adding New Document Types
1. Update the `process_document` function in `backend/main.py`
2. Add file type validation in the upload endpoint
3. Update the frontend file type icons in `DocumentUpload.js`

### Customizing the AI Model
1. Modify the Gemini configuration in `generate_response_with_gemini`
2. Adjust temperature, max tokens, and other parameters
3. Implement custom prompt templates for specific use cases

### Extending Search Capabilities
1. Add new vector configurations in Weaviate
2. Implement custom reranking algorithms
3. Add support for additional embedding models

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Weaviate](https://weaviate.io/) for the vector database
- [Google Gemini](https://ai.google.dev/) for the AI model
- [FastAPI](https://fastapi.tiangolo.com/) for the backend framework
- [React](https://reactjs.org/) for the frontend framework
- [Tailwind CSS](https://tailwindcss.com/) for styling

## Support

For support and questions:
- Create an issue in the GitHub repository
- Check the [documentation](docs/) for detailed guides
- Review the [troubleshooting](#troubleshooting) section

---

**Note**: This system is designed for educational and development purposes. For production use, ensure proper security measures, error handling, and scalability considerations are implemented.
