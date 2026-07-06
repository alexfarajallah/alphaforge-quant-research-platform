.PHONY: install test lint format typecheck smoke benchmark docker-up docker-down run-demo

install:
	python -m pip install -e ".[dev]"

test:
	python -m pytest

lint:
	python -m ruff check .

format:
	python -m ruff format .

typecheck:
	python -m mypy alphaforge

smoke:
	python scripts/smoke_test_api.py

benchmark:
	python scripts/benchmark_pipeline.py

docker-up:
	docker compose up --build

docker-down:
	docker compose down

run-demo:
	python scripts/run_research_demo.py
