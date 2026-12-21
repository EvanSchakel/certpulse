.PHONY: up down test lint

up:
	docker compose up --build

down:
	docker compose down -v

test:
	cd backend && pytest -v

lint:
	cd backend && ruff check .
