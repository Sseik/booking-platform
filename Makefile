.PHONY: db dev

db:
	docker compose --env-file backend/.env up -d

dev:
	cd backend && uv run --env-file .env manage.py runserver