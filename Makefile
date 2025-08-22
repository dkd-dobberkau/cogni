.PHONY: help install install-dev test test-cov lint format type-check clean run dev docs

# Default target
help:
	@echo "Available commands:"
	@echo "  install      Install production dependencies"
	@echo "  install-dev  Install development dependencies"
	@echo "  test         Run tests"
	@echo "  test-cov     Run tests with coverage"
	@echo "  lint         Run linter"
	@echo "  format       Format code with black and isort"
	@echo "  type-check   Run type checker"
	@echo "  clean        Clean up build artifacts"
	@echo "  run          Run the application"
	@echo "  dev          Run the application in development mode"
	@echo "  docs         Generate documentation"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -e ".[dev]"

test:
	pytest

test-cov:
	pytest --cov=cogni --cov-report=html --cov-report=term

lint:
	ruff check cogni tests
	black --check cogni tests
	isort --check-only cogni tests

format:
	black cogni tests
	isort cogni tests
	ruff check --fix cogni tests

type-check:
	mypy cogni

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf htmlcov/
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

run:
	uvicorn cogni.api.main:app --host 0.0.0.0 --port 8000

dev:
	uvicorn cogni.api.main:app --reload --host 0.0.0.0 --port 8000

docs:
	@echo "Documentation generation not yet implemented"

# Quick development setup
setup: install-dev
	@echo "Development environment ready!"
	@echo "Run 'make dev' to start the development server"