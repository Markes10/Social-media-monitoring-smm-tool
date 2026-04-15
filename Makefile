.PHONY: help build up down restart logs clean build-ui build-api \
         status health db-shell api-shell frontend-shell db-backup db-restore test lint

help:
	@echo "Social Media Monitoring Tool - Available Commands"
	@echo "=================================================="
	@echo ""
	@echo "Deployment:"
	@echo "  make build          - Build all Docker images"
	@echo "  make up             - Start all services"
	@echo "  make down           - Stop all services"
	@echo "  make restart        - Restart all services"
	@echo "  make status         - Show service status"
	@echo "  make health         - Check health of all services"
	@echo ""
	@echo "Logs & Debugging:"
	@echo "  make logs           - View all logs"
	@echo "  make logs-api       - View API logs"
	@echo "  make logs-db        - View database logs"
	@echo "  make logs-redis     - View Redis logs"
	@echo "  make logs-frontend  - View frontend logs"
	@echo ""
	@echo "Shell Access:"
	@echo "  make api-shell      - Access API container shell"
	@echo "  make db-shell       - Access database shell"
	@echo "  make frontend-shell - Access frontend container shell"
	@echo ""
	@echo "Database:"
	@echo "  make db-backup      - Backup PostgreSQL database"
	@echo "  make db-restore     - Restore PostgreSQL database"
	@echo "  make db-reset       - Reset database to fresh state"
	@echo ""
	@echo "Development:"
	@echo "  make dev            - Start services in development mode (hot reload)"
	@echo "  make build-api      - Rebuild API image only"
	@echo "  make build-ui       - Rebuild frontend image only"
	@echo "  make test           - Run backend tests"
	@echo "  make lint           - Lint backend code"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean          - Remove containers and volumes"
	@echo "  make clean-build    - Clean build cache"
	@echo ""

build:
	@echo "Building all Docker images..."
	docker-compose build

up:
	@echo "Starting all services..."
	docker-compose up -d
	@echo ""
	@echo "✅ Services started!"
	@echo "📱 Frontend: http://localhost:3000"
	@echo "🔌 API: http://localhost:8000"
	@echo "📚 Docs: http://localhost:8000/api/docs"

down:
	@echo "Stopping all services..."
	docker-compose down

restart:
	@echo "Restarting all services..."
	docker-compose restart

status:
	@echo "Service Status:"
	@docker-compose ps

health:
	@echo "Checking service health..."
	@echo ""
	@echo "🔌 API Health:"
	@docker-compose exec -T api curl -s http://localhost:8000/health || echo "API is down"
	@echo ""
	@echo "🗄️  Database Health:"
	@docker-compose exec -T db pg_isready -U smmuser || echo "Database is down"
	@echo ""
	@echo "📊 Redis Health:"
	@docker-compose exec -T redis redis-cli ping || echo "Redis is down"

logs:
	docker-compose logs -f

logs-api:
	docker-compose logs -f api

logs-db:
	docker-compose logs -f db

logs-redis:
	docker-compose logs -f redis

logs-frontend:
	docker-compose logs -f frontend

api-shell:
	docker-compose exec api /bin/bash

db-shell:
	docker-compose exec db psql -U smmuser -d smm_db

frontend-shell:
	docker-compose exec frontend sh

db-backup:
	@echo "Backing up database..."
	docker-compose exec -T db pg_dump -U smmuser smm_db > smm_db_backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "✅ Database backed up"

db-restore:
	@echo "Restoring database from file..."
	@read -p "Enter backup file path: " FILE; \
	docker-compose exec -T db psql -U smmuser smm_db < $$FILE
	@echo "✅ Database restored"

db-reset:
	@echo "⚠️  WARNING: This will delete all data!"
	@read -p "Are you sure? (y/N) " confirm; \
	if [ "$$confirm" = "y" ]; then \
		docker-compose down -v; \
		docker-compose up -d db; \
		sleep 5; \
		docker-compose up -d; \
		echo "✅ Database reset"; \
	fi

dev:
	@echo "Starting services in development mode (hot reload)..."
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
	@echo "✅ Development mode started"

build-api:
	@echo "Building API image..."
	docker-compose build --no-cache api
	docker-compose up -d api

build-ui:
	@echo "Building Frontend image..."
	docker-compose build --no-cache frontend
	docker-compose up -d frontend

test:
	@echo "Running backend tests..."
	docker-compose exec api pytest -v

lint:
	@echo "Linting backend code..."
	docker-compose exec api flake8 backend/

clean:
	@echo "Removing containers and volumes..."
	docker-compose down -v
	@echo "✅ Cleanup complete"

clean-build:
	@echo "Cleaning Docker build cache..."
	docker-compose build --no-cache
	@echo "✅ Clean build complete"

# Development helpers
format:
	@echo "Formatting backend code..."
	docker-compose exec api black backend/

security:
	@echo "Running security checks..."
	docker-compose exec api bandit -r backend/

# Production helpers
prod-build:
	docker-compose build --no-cache
	@echo "✅ Production images built"

prod-up:
	docker-compose up -d
	docker-compose exec -T api curl -s http://localhost:8000/health
	@echo "✅ Production deployment complete"
