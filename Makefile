.PHONY: run test lint typecheck fmt install

install:
	pip install -e ".[dev]"

run:
	uvicorn viser.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest -v

lint:
	ruff check src/ tests/

fmt:
	ruff format src/ tests/

typecheck:
	mypy src/
