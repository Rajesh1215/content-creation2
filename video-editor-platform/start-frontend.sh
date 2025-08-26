#!/bin/bash

echo "🎨 Starting Video Editor Platform Frontend..."
echo "=============================================="

# Navigate to frontend directory
cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📥 Installing dependencies..."
    npm install
fi

# Start the development server
echo "🌐 Starting Next.js development server on http://localhost:3000"
echo "💡 Press Ctrl+C to stop"
echo "=============================================="
npm run dev