# Development commands
start-api:
	uv run -m main

start-frontend:
	cd frontend && npm run dev

# Data pipeline
run-flow:
	uv run -m src.flow run

# Testing
test:
	uv run pytest tests/ -v

test-flows:
	uv run python scripts/test_flows.py

test-langsmith:
	uv run python scripts/test_with_langsmith.py

# Docker
docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

# Utilities
lint:
	uv run ruff check src/ tests/

format:
	uv run ruff format src/ tests/
