.PHONY: install frontend-install qdrant ingest index run agent frontend \
        test lint format check smoke smoke-docker eval eval-quick \
        docker-up docker-down docker-index docker-logs clean

PYTHON ?= python

# Setup
install:
	$(PYTHON) -m pip install -r requirements.txt

frontend-install:
	npm --prefix frontend install

# Data
qdrant:
	docker compose up -d qdrant

ingest:
	$(PYTHON) -m app.ingestion.run

index:
	$(PYTHON) -m app.ingestion.indexer

# Run
run:
	$(PYTHON) -m uvicorn app.main:app --reload

agent:
	$(PYTHON) -m app.agents.graph

frontend:
	npm --prefix frontend run dev

# Quality
test:
	$(PYTHON) -m pytest -q

lint:
	$(PYTHON) -m ruff check .

format:
	$(PYTHON) -m ruff check --fix .
	$(PYTHON) -m ruff format .

check: lint test

# End-to-end check (the API must be running)
smoke:
	$(PYTHON) scripts/smoke_test.py

smoke-docker:
	$(PYTHON) scripts/smoke_test.py http://localhost:3000/api

# RAGAS evaluation (Qdrant must be running and indexed)
eval-quick:
	$(PYTHON) -m evaluation.run_ragas --limit 1

eval:
	$(PYTHON) -m evaluation.run_ragas

# Docker
docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

docker-index:
	docker compose exec api python -m app.ingestion.indexer

docker-logs:
	docker compose logs -f api

# Cleanup
clean:
	$(PYTHON) -c "import pathlib, shutil; [shutil.rmtree(p, ignore_errors=True) for n in ('__pycache__', '.pytest_cache', '.ruff_cache') for p in pathlib.Path('.').rglob(n)]"