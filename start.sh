#!/bin/bash
# Quick start script for Contract Intelligence API

echo "🚀 Contract Intelligence API - Quick Start"
echo "=========================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Installing with Docker is recommended."
    echo "   See: https://docs.docker.com/get-docker/"
    echo ""
    echo "Proceeding with local Python setup..."
fi

# Create .env if not exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please set OPENAI_API_KEY in .env"
fi

# Check if running in Docker
if [ -f /.dockerenv ]; then
    echo "🐳 Running in Docker"
    echo "Starting API server..."
    uvicorn app.main:app --host 0.0.0.0 --port 8000
else
    echo "💻 Running locally"
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        echo "🔧 Creating virtual environment..."
        python -m venv venv
    fi
    
    # Activate virtual environment
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
    fi
    
    # Install dependencies
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
    
    # Create directories
    mkdir -p uploads vectorstore
    
    # Start server
    echo "🚀 Starting API server..."
    echo "📖 Docs: http://localhost:8000/docs"
    echo "❤️  Health: http://localhost:8000/healthz"
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
fi
