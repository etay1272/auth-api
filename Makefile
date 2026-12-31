.PHONY: install run migrate test lint check docker-up docker-down

install:
	python -m pip install -e '.[dev]'

run:
	uvicorn app.main:app --reload

migrate:
	alembic upgrade head

test:
	pytest -q

lint:
	ruff check app tests alembic

check: lint test

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down
