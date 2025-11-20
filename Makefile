.PHONY: help install setup dev up down logs clean test

help:
	@echo "Available commands:"
	@echo "  make install    - Install all dependencies"
	@echo "  make setup      - Initial project setup"
	@echo "  make dev        - Start development servers"
	@echo "  make up         - Start all Docker services"
	@echo "  make down       - Stop all Docker services"
	@echo "  make logs       - View Docker logs"
	@echo "  make clean      - Clean temporary files and containers"
	@echo "  make test       - Run tests"

install:
	@echo "Installing backend dependencies..."
	cd backend && pip install -r requirements.txt
	@echo "Installing frontend dependencies..."
	cd frontend && npm install
	@echo "Installing ML pipeline dependencies..."
	cd ml-pipeline && pip install -r requirements.txt

setup:
	@echo "Setting up environment..."
	cp .env.example .env
	@echo "Creating data directories..."
	mkdir -p data/pcaps data/datasets data/memory_dumps logs models
	@echo "Setup complete! Please edit .env file with your configuration."

dev:
	@echo "Starting development servers..."
	@echo "Backend will run on http://localhost:8000"
	@echo "Frontend will run on http://localhost:3000"

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

clean:
	@echo "Cleaning temporary files..."
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.log" -delete
	rm -rf frontend/node_modules frontend/build
	docker-compose down -v

test:
	@echo "Running backend tests..."
	cd backend && pytest
	@echo "Running frontend tests..."
	cd frontend && npm test
