# =============================================================
# PyAutoKit — Makefile
# Author: Hassan Saleem (github.com/hassansaleem-aptly)
# =============================================================

.DEFAULT_GOAL := help
CYAN  := \033[36m
RESET := \033[0m

.PHONY: help install install-dev lint format typecheck test test-cov \
        serve docker-build docker-up docker-down clean pre-commit

help: ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	  awk 'BEGIN {FS = ":.*?## "}; {printf "$(CYAN)%-20s$(RESET) %s\n", $$1, $$2}'

install: ## Install runtime dependencies
	pip install -e .

install-dev: ## Install all dependencies including dev
	pip install -e ".[dev]"
	pre-commit install

lint: ## Lint with ruff
	ruff check src/ tests/

format: ## Auto-format with ruff
	ruff check --fix src/ tests/

typecheck: ## Type-check with mypy
	mypy src/

test: ## Run all tests (no network, <3s)
	pytest tests/ -v --tb=short

test-cov: ## Run tests with coverage
	pytest tests/ --cov=src --cov-report=term-missing --cov-report=html

test-api: ## Run only API tests
	pytest tests/test_api.py -v --tb=short

serve: ## Start API server in dev mode
	uvicorn pyautokit.api.app:app --host 0.0.0.0 --port 8000 --reload

serve-prod: ## Start API server in production mode
	uvicorn pyautokit.api.app:app --host 0.0.0.0 --port 8000 --workers 4

check-env: ## Run environment pre-flight checker
	python scripts/check_env.py

docker-build: ## Build Docker image
	docker build -t pyautokit:latest .

docker-up: ## Start all services
	docker compose up --build

docker-down: ## Stop all containers
	docker compose down

clean: ## Remove build artifacts and caches
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null; true
	find . -type f -name "*.pyc" -delete 2>/dev/null; true
	rm -rf dist/ build/ *.egg-info .pytest_cache .coverage htmlcov/ .mypy_cache .ruff_cache

pre-commit: ## Run pre-commit hooks on all files
	pre-commit run --all-files
