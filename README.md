# HR Assistant

## Run
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    make install
    cp .env.example .env             # Windows: copy .env.example .env
    make test
    make run                         # http://localhost:8000/docs

Without make (Windows): `pip install -r requirements.txt`, `pytest`, `uvicorn app.main:app --reload`.
Docker: `make docker-up`.
