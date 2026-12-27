.PHONY: db dev

db:
	docker compose --env-file backend/.env up -d

dev:
	./manage runserver