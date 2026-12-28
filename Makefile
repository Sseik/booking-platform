.PHONY: db dev test lint format typecheck

db:
	docker compose --env-file backend/.env up -d

dev:
	./manage runserver

test:
	cd backend && uv run --env-file .env pytest

lint:
	cd backend && uv run ruff check && uv run ruff format --check

format:
	cd backend && uv run ruff check --fix && uv run ruff format

typecheck:
	cd backend && uv run --env-file .env mypy
