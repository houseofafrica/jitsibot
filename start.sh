#!/bin/bash
# JitsiBot Platform - Quick Start Script

set -e

echo "========================================="
echo "JitsiBot Platform - Quick Start"
echo "========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo ""
    echo "❗ IMPORTANT: Edit .env and add your API keys before continuing"
    echo "   nano .env"
    echo ""
    exit 1
fi

# Check if pipecat-bot image exists
if ! docker images | grep -q pipecat-bot; then
    echo "🔨 Building bot Docker image (this may take a few minutes)..."
    cd bot
    docker build -t pipecat-bot:latest .
    cd ..
    echo "✅ Bot image built successfully"
    echo ""
fi

echo "🚀 Starting JitsiBot Platform services..."
echo ""

# Start services
docker compose up -d

echo ""
echo "⏳ Waiting for services to start..."
sleep 5

echo ""
echo "========================================="
echo "✅ JitsiBot Platform is running!"
echo "========================================="
echo ""
echo "📊 Dashboard: http://localhost:3000"
echo "🔧 API:       http://localhost:8000"
echo "📚 API Docs:  http://localhost:8000/docs"
echo ""
echo "To view logs:"
echo "  docker compose logs -f"
echo ""
echo "To stop:"
echo "  docker compose down"
echo ""
echo "Next steps:"
echo "1. Open http://localhost:3000"
echo "2. Create a Persona"
echo "3. Create a Daily.co room at https://dashboard.daily.co"
echo "4. Deploy a bot to your room!"
echo ""
