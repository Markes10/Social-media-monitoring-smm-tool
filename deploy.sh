#!/bin/bash
# Docker Deployment Script for Social Media Monitoring Tool

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCKER_COMPOSE_FILE="${PROJECT_ROOT}/docker-compose.yml"

echo "🚀 Social Media Monitoring Tool - Docker Deployment"
echo "=================================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose are installed."

# Create .env if it doesn't exist
if [ ! -f "${PROJECT_ROOT}/.env" ]; then
    echo "📝 Creating .env file from .env.example..."
    cp "${PROJECT_ROOT}/.env.example" "${PROJECT_ROOT}/.env"
    echo "⚠️  Please edit .env file with your API keys before deploying!"
    echo "   Edit: ${PROJECT_ROOT}/.env"
fi

# Build and start services
echo ""
echo "🔨 Building Docker images..."
docker-compose -f "${DOCKER_COMPOSE_FILE}" build

echo ""
echo "🚀 Starting services..."
docker-compose -f "${DOCKER_COMPOSE_FILE}" up -d

# Wait for services to be ready
echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check health
echo ""
echo "🏥 Checking service health..."

API_HEALTH=$(docker-compose -f "${DOCKER_COMPOSE_FILE}" exec -T api curl -s http://localhost:8000/health || echo "failed")
if echo "$API_HEALTH" | grep -q "healthy"; then
    echo "✅ API Service is healthy"
else
    echo "⚠️  API Service status: $API_HEALTH"
fi

# Display service URLs
echo ""
echo "✅ Deployment Complete!"
echo "=================================================="
echo "📱 Frontend: http://localhost:3000"
echo "🔌 API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/api/docs"
echo "🗄️  PostgreSQL: localhost:5432"
echo "📊 Redis: localhost:6379"
echo ""
echo "💡 Useful Commands:"
echo "   View logs: docker-compose logs -f"
echo "   Stop services: docker-compose down"
echo "   Rebuild images: docker-compose build --no-cache"
echo "=================================================="
