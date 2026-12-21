.PHONY: help setup dev test lint format clean stop demo doctor

help:
	@echo "ToonNova AI Studio - Development Commands"
	@echo ""
	@echo "Setup & Environment:"
	@echo "  make setup          - Install dependencies"
	@echo "  make doctor         - System health check"
	@echo ""
	@echo "Development:"
	@echo "  make dev            - Start development services (docker-compose)"
	@echo "  make stop           - Stop all services"
	@echo "  make logs           - View service logs"
	@echo ""
	@echo "Testing & Quality:"
	@echo "  make test           - Run all tests"
	@echo "  make test-unit      - Run unit tests only"
	@echo "  make test-cov       - Run tests with coverage"
	@echo "  make lint           - Run linters"
	@echo "  make format         - Auto-format code"
	@echo ""
	@echo "Demo & CLI:"
	@echo "  make demo           - Run demo episode generation"
	@echo "  make cli            - Start CLI shell"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean          - Clean up generated files"
	@echo "  make clean-all      - Clean + remove volumes"

setup:
	@echo "📦 Setting up ToonNova AI Studio..."
	python -m pip install --upgrade pip setuptools wheel
	python -m pip install -e ".[dev,docs]"
	npm install --prefix apps/dashboard
	@echo "✅ Setup complete!"

doctor:
	@echo "🏥 Running system diagnostics..."
	@echo ""
	@echo "Python version:"
	@python --version
	@echo ""
	@echo "Node.js version:"
	@node --version
	@echo ""
	@echo "npm version:"
	@npm --version
	@echo ""
	@echo "Git version:"
	@git --version
	@echo ""
	@echo "Docker version:"
	@docker --version
	@echo ""
	@echo "Docker Compose version:"
	@docker compose --version
	@echo ""
	@echo "Redis (checking connectivity):"
	@redis-cli ping 2>/dev/null || echo "  ⚠️  Redis not running (OK for first setup)"
	@echo ""
	@echo "✅ Diagnostics complete!"

dev:
	@echo "🚀 Starting ToonNova development environment..."
	@echo "   API:        http://localhost:8000"
	@echo "   Dashboard:  http://localhost:3000"
	@echo "   Docs:       http://localhost:8000/docs"
	@echo ""
	docker compose up -d
	@echo "✅ Services started! Waiting for health checks..."
	@sleep 10
	@echo "📊 Service status:"
	@docker compose ps
	@echo ""
	@echo "View logs with: make logs"
	@echo "Stop services with: make stop"

dev-logs:
	docker compose logs -f --tail=50

logs:
	docker compose logs -f

stop:
	@echo "🛑 Stopping all services..."
	docker compose down
	@echo "✅ Services stopped"

test:
	@echo "🧪 Running all tests..."
	pytest tests/ -v --tb=short

test-unit:
	@echo "🧪 Running unit tests..."
	pytest tests/ -v -m "unit" --tb=short

test-cov:
	@echo "📊 Running tests with coverage..."
	pytest tests/ -v --cov=toonnova --cov-report=html --cov-report=term

lint:
	@echo "🔍 Running linters..."
	ruff check apps/ --show-source
	mypy apps/ --ignore-missing-imports

format:
	@echo "✨ Formatting code..."
	black apps/ tests/
	ruff check apps/ --fix

demo:
	@echo "🎬 Running demo episode generation..."
	python -m apps.cli generate_demo --dry-run

cli:
	@echo "💻 Starting CLI interface..."
	python -m apps.cli

clean:
	@echo "🧹 Cleaning up generated files..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name ".pytest_cache" -delete
	find . -type d -name ".mypy_cache" -delete
	find . -type d -name ".ruff_cache" -delete
	find . -type d -name "htmlcov" -delete
	rm -f .coverage
	rm -rf build/ dist/ *.egg-info
	@echo "✅ Cleanup complete!"

clean-all: clean
	@echo "🗑️  Removing Docker volumes..."
	docker compose down -v
	rm -rf data/ logs/ output/
	@echo "✅ All cleaned!"

requirements:
	pip freeze > requirements.txt

.DEFAULT_GOAL := help
