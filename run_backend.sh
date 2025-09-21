#!/bin/bash

echo "🚀 Starting SQL Query Optimizer Backend..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run ./setup.sh first"
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Set Python path for imports
export PYTHONPATH=/Users/aryanbhutyal/sql-optimized

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "✅ Created .env file. Please edit it with your configuration."
fi

# Start the Flask application
echo "🌐 Starting Flask server on port 5001..."
echo "📊 Backend will be available at: http://localhost:5001"
echo "🔍 Health check: http://localhost:5001/health"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python backend/app.py
