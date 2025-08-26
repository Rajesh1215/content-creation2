#!/bin/bash

echo "🚀 Starting Video Editor Platform Backend..."
echo "============================================"

# Navigate to backend directory
cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv venv"
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
fi

# Start the server
echo "🎬 Starting FastAPI server on http://localhost:8000"
echo "💡 Press Ctrl+C to stop"
echo "============================================"
python -m app.main