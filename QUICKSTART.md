# 🚀 Quick Start Guide

Get your Advanced Multimodal RAG system up and running in minutes!

## Prerequisites

Before starting, make sure you have:
- **Python 3.8+** installed
- **Node.js 16+** installed  
- **Weaviate cluster** (free tier available at [Weaviate Cloud](https://console.weaviate.cloud/))
- **Gemini API key** from [Google AI Studio](https://makersuite.google.com/app/apikey)

## 🏃‍♂️ Quick Setup

### 1. Clone and Setup Backend
```bash
cd backend

# Automated setup (Linux/Mac)
chmod +x setup.sh && ./setup.sh

# Or Windows
setup.bat

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate.bat  # Windows
```

### 2. Configure Environment Variables
Edit `backend/.env` file:
```bash
WEAVIATE_URL=https://your-cluster-url
WEAVIATE_API_KEY=your-weaviate-key
GEMINI_API_KEY=your-gemini-key
```

### 3. Start Backend
```bash
python run.py
```

### 4. Setup Frontend (New Terminal)
```bash
cd frontend
npm install
npm start
```

## 🎯 Test Your Setup

1. **Open** http://localhost:3000
2. **Upload** a document (PDF, image, or text file)
3. **Ask** a question about your document
4. **Watch** the AI provide detailed answers with sources!

## 🐳 Docker Alternative

```bash
# Create .env file with your API keys
cp backend/env.example .env

# Start everything with Docker
docker-compose up
```

## 🔧 Troubleshooting

### Backend Issues
- **Import Error**: Make sure virtual environment is activated
- **Connection Error**: Check your Weaviate URL and API key
- **Gemini Error**: Verify your Gemini API key is correct

### Frontend Issues  
- **Port 3000 in use**: Try `npm start -- --port 3001`
- **API Connection**: Ensure backend is running on port 8000

### Common Solutions
```bash
# Reinstall backend dependencies
cd backend
pip install -r requirements.txt

# Clear npm cache
cd frontend  
npm cache clean --force
npm install
```

## 📚 Next Steps

- **Upload Documents**: Add PDFs, images, and text files
- **Ask Questions**: Try complex queries about your documents
- **Explore Features**: Use chat history and export functionality
- **Customize**: Modify the UI or add new document types

## 🆘 Need Help?

- Check the full [README.md](README.md) for detailed documentation
- Review the [API documentation](http://localhost:8000/docs) when backend is running
- Ensure all environment variables are set correctly

---

**Happy RAG-ing! 🎉**
