.PHONY: install dev run test lint format validate

install:
	uv sync --all-groups

dev:
	PYTHONPATH=. uv run python main.py

run:
	PYTHONPATH=. uv run uvicorn main:app --host 0.0.0.0 --port 8000 --reload

test:
	PYTHONPATH=. uv run pytest

lint:
	PYTHONPATH=. uv run ruff check .
	PYTHONPATH=. uv run mypy app

format:
	PYTHONPATH=. uv run ruff format .

validate:
	PYTHONPATH=. uv run python scripts/pipeline_validator.py
