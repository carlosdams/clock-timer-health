.PHONY: build run test clean docker-build docker-run docker-stop

# Development commands
install:
	pdm install

test:
	pdm run pytest

lint:
	pdm run ruff check .
	pdm run black --check .

format:
	pdm run black .
	pdm run ruff check . --fix

# Docker commands
docker-build:
	docker build -t clock-timer .

docker-run:
	docker run --rm clock-timer

docker-compose-up:
	docker-compose up --build

docker-compose-down:
	docker-compose down

# Clean up
clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .coverage htmlcov/

# Full development cycle
dev: install lint test

# Production build
build: clean lint test docker-build