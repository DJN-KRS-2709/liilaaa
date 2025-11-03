.PHONY: help install setup test lint format clean run init-db

help:  ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install:  ## Install dependencies
	python3.11 -m venv venv
	./venv/bin/pip install --upgrade pip
	./venv/bin/pip install -r requirements.txt

setup:  ## Initial setup (copy .env.example, create dirs)
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "✅ Created .env file. Please edit it with your credentials."; \
	else \
		echo "⚠️  .env already exists. Skipping."; \
	fi
	@mkdir -p data logs
	@echo "✅ Created data/ and logs/ directories"

init-db:  ## Initialize database
	./venv/bin/python src/cli.py init-db

test:  ## Run tests
	./venv/bin/pytest tests/ -v --cov=src --cov-report=html

lint:  ## Run linters
	./venv/bin/flake8 src/ tests/
	./venv/bin/mypy src/

format:  ## Format code with black
	./venv/bin/black src/ tests/

clean:  ## Clean up generated files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .coverage htmlcov/ .mypy_cache/

run:  ## Start the scheduler (daily briefing)
	./venv/bin/python src/scheduler.py

# Task management shortcuts
add-task:  ## Add a task (usage: make add-task TASK="Your task description")
	./venv/bin/python src/cli.py add-task "$(TASK)"

list-tasks:  ## List all pending tasks
	./venv/bin/python src/cli.py list-tasks

list-today:  ## List today's tasks
	./venv/bin/python src/cli.py list-today

plan-today:  ## Get today's plan
	./venv/bin/python src/cli.py plan-today

send-briefing:  ## Send briefing immediately
	./venv/bin/python src/cli.py send-briefing

test-email:  ## Test email connection
	./venv/bin/python src/cli.py test-email

test-calendar:  ## Test calendar connection
	./venv/bin/python src/cli.py test-calendar



