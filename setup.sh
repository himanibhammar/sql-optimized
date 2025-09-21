#!/bin/bash

echo "🚀 Setting up SQL Query Optimizer Project..."

# Create virtual environment
echo "📦 Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "📚 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Install Ollama models
echo "🤖 Installing Ollama models..."
ollama pull codellama:7b
ollama pull wizardcoder:7b

# Create environment file
echo "⚙️ Creating environment configuration..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Created .env file from .env.example"
    echo "⚠️  Please edit .env file with your configuration"
else
    echo "✅ .env file already exists"
fi

# Initialize RAG system
echo "🧠 Initializing RAG system..."
python backend/initialize_rag.py

# Install frontend dependencies
echo "🎨 Installing frontend dependencies..."
cd frontend
npm install
cd ..

echo "✅ Setup complete!"
echo ""
echo "To start the application:"
echo "1. Backend: source venv/bin/activate && python backend/app.py"
echo "2. Frontend: cd frontend && npm start"
echo ""
echo "Or use the helper scripts:"
echo "- ./run_backend.sh (for backend)"
echo "- cd frontend && npm start (for frontend)"
