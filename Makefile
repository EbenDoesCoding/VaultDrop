PORT ?= 3000
TEST_DATABASE_PORT ?= 55433

.PHONY: install db test dev run down build clean lint format reinstall help
.DELETE_ON_ERROR:

.env: ## creates DROP_KEY env
	uv run python3 -c "from cryptography.fernet import Fernet; print('DROP_KEY=' + Fernet.generate_key().decode())" > .env

install: ## Installs dependencies & venv
	uv sync

reinstall: ## Use if venv causes you issues
	uv sync --reinstall

db: ## Starts PostgreSQL
	docker compose up -d --wait db

test: ## Tests systems and Docker 
	TEST_DATABASE_PORT=$(TEST_DATABASE_PORT) docker compose up -d --wait test-db
	TEST_DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:$(TEST_DATABASE_PORT)/vaultdrop_test uv run --locked pytest -v

dev: db .env ## Starts dev server
	uv run --env-file .env uvicorn src.main:app --port $(PORT)

build: ## Builds app
	docker compose build

run: .env ## Runs the app
	docker compose up --build

down: ## Stops Docker
	docker compose --profile test down

clean: ## Removes junk files in current dir (Use with caution)
	find . -name '*.un~' -delete
	find . -name '__pycache__' -type d -exec rm -rf {} +
	rm -rf .pytest_cache

lint: ## Checks python code using Ruff (check only)
	uv run --locked ruff check .
	uv run --locked ruff format --check .

format: ## Formats python code using Ruff (check & formats)
	uv run --locked ruff check --fix .
	uv run --locked ruff format .

help: ## View available commands in the Makefile
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	awk 'BEGIN {FS = ":.*?## "}; {printf "  %-15s %s\n", $$1, $$2}'
