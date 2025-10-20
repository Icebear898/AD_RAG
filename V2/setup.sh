#!/bin/bash

# Advanced Multimodal RAG Setup Script
# This script sets up both frontend and backend for the Advanced RAG system

set -e  # Exit on any error

echo "🚀 Setting up Advanced Multimodal RAG System..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if we're in the right directory
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    print_error "Please run this script from the project root directory"
    exit 1
fi

# Check for required tools
print_status "Checking system requirements..."

# Check Python
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is required but not installed"
    exit 1
fi

# Check Node.js
if ! command -v node &> /dev/null; then
    print_error "Node.js is required but not installed"
    exit 1
fi

# Check npm
if ! command -v npm &> /dev/null; then
    print_error "npm is required but not installed"
    exit 1
fi

print_success "System requirements check passed"

# Setup Backend
print_status "Setting up backend..."

cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    print_status "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
print_status "Upgrading pip..."
pip install --upgrade pip

# Install backend dependencies
print_status "Installing backend dependencies..."
pip install -r requirements.txt

# Check for environment file
if [ ! -f ".env" ]; then
    print_warning "Environment file not found. Creating from template..."
    cp env.example .env
    print_warning "Please edit .env file with your API keys before running the backend"
fi

# Create upload directory
print_status "Creating upload directory..."
mkdir -p uploads

print_success "Backend setup completed"

cd ..

# Setup Frontend
print_status "Setting up frontend..."

cd frontend/multi-vision-rag

# Install frontend dependencies
print_status "Installing frontend dependencies..."
npm install

# Check for environment file
if [ ! -f ".env" ]; then
    print_status "Creating frontend environment file..."
    echo "VITE_API_URL=http://localhost:8000" > .env
fi

print_success "Frontend setup completed"

cd ../..

# Install Tesseract OCR (optional but recommended)
print_status "Checking for Tesseract OCR..."

if ! command -v tesseract &> /dev/null; then
    print_warning "Tesseract OCR not found. This is required for image text extraction."
    print_warning "Please install Tesseract OCR:"
    print_warning "  macOS: brew install tesseract"
    print_warning "  Ubuntu/Debian: sudo apt-get install tesseract-ocr"
    print_warning "  Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki"
else
    print_success "Tesseract OCR found"
fi

# Create startup scripts
print_status "Creating startup scripts..."

# Backend startup script
cat > start-backend.sh << 'EOF'
#!/bin/bash
cd backend
source venv/bin/activate
python start.py
EOF

# Frontend startup script
cat > start-frontend.sh << 'EOF'
#!/bin/bash
cd frontend/multi-vision-rag
npm run dev
EOF

# Make scripts executable
chmod +x start-backend.sh start-frontend.sh

print_success "Startup scripts created"

# Final instructions
echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "📋 Next steps:"
echo ""
echo "1. Configure your environment variables:"
echo "   - Edit backend/.env with your Weaviate and Gemini API keys"
echo ""
echo "2. Start the backend server:"
echo "   ./start-backend.sh"
echo "   or"
echo "   cd backend && source venv/bin/activate && python start.py"
echo ""
echo "3. Start the frontend development server:"
echo "   ./start-frontend.sh"
echo "   or"
echo "   cd frontend/multi-vision-rag && npm run dev"
echo ""
echo "4. Access the application:"
echo "   - Frontend: http://localhost:5173"
echo "   - Backend API: http://localhost:8000"
echo "   - API Documentation: http://localhost:8000/docs"
echo ""
echo "🔧 Configuration:"
echo "   - Backend config: backend/.env"
echo "   - Frontend config: frontend/multi-vision-rag/.env"
echo ""
echo "📚 Documentation:"
echo "   - Backend README: backend/README.md"
echo "   - API docs: http://localhost:8000/docs (when backend is running)"
echo ""
echo "🐛 Troubleshooting:"
echo "   - Check logs in the terminal where you start each service"
echo "   - Ensure all environment variables are set correctly"
echo "   - Verify Weaviate and Gemini API keys are valid"
echo ""
print_success "Setup script completed!"
