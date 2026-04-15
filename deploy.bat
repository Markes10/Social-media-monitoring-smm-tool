@echo off
REM Docker Deployment Script for Social Media Monitoring Tool (Windows)

setlocal enabledelayedexpansion

echo.
echo 🚀 Social Media Monitoring Tool - Docker Deployment (Windows)
echo ==============================================================

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed. Please install Docker Desktop for Windows.
    echo    Download from: https://www.docker.com/products/docker-desktop
    exit /b 1
)

echo ✅ Docker is installed.

REM Check if Docker Compose is available
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Docker Compose not found. Trying 'docker compose'...
    docker compose version >nul 2>&1
    if errorlevel 1 (
        echo ❌ Docker Compose is not available.
        exit /b 1
    )
    set DOCKER_COMPOSE=docker compose
) else (
    set DOCKER_COMPOSE=docker-compose
)

echo ✅ Docker Compose is available.

REM Create .env if it doesn't exist
if not exist ".env" (
    echo 📝 Creating .env file from .env.example...
    copy .env.example .env
    echo ⚠️  Please edit .env file with your API keys before deploying!
    echo    Edit: .env
)

echo.
echo 🔨 Building Docker images...
%DOCKER_COMPOSE% build

echo.
echo 🚀 Starting services...
%DOCKER_COMPOSE% up -d

echo.
echo ⏳ Waiting for services to be ready (15 seconds)...
timeout /t 15 /nobreak

echo.
echo ✅ Deployment Complete!
echo ==============================================================
echo 📱 Frontend: http://localhost:3000
echo 🔌 API: http://localhost:8000
echo 📚 API Docs: http://localhost:8000/api/docs
echo 🗄️  PostgreSQL: localhost:5432
echo 📊 Redis: localhost:6379
echo.
echo 💡 Useful Commands:
echo    View logs: %DOCKER_COMPOSE% logs -f
echo    Stop services: %DOCKER_COMPOSE% down
echo    Rebuild images: %DOCKER_COMPOSE% build --no-cache
echo ==============================================================
echo.

pause
