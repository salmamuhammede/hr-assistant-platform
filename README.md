# 🤝 HR Assistant Platform

AI-powered HR assistant that answers policy questions, checks leave balances and books HR meetings, in Arabic and English, by text or voice.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?logo=langchain&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-D7FF64?logo=ruff&logoColor=black)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?logo=pytest&logoColor=white)
![Whisper](https://img.shields.io/badge/faster--whisper-412991)

## 📸 Demo

| Home (dark) | Home (light) |
| --- | --- |
| ![Home page, dark mode](docs/screenshots/home-dark.png) | ![Home page, light mode](docs/screenshots/home-light.png) |

| Policy answer with sources | Request confirmation |
| --- | --- |
| ![Chat answer with sources](docs/screenshots/chat-answer-dark.png) | ![Confirmation step](docs/screenshots/chat-answer-light.png) |

## ✨ Features

- 📚 Answers HR policy questions from your documents and names the source
- 🔎 Hybrid search: meaning and keywords
- 🌍 Arabic and English questions
- 🎙️ Voice input
- ✅ Leave requests, HR tickets and meetings, saved only after you confirm
- 🛡️ Basic rule-based prompt injection filter

## 🧠 How it works

```mermaid
flowchart LR
    M[Message] --> R{Route}
    R -->|question| Q[RAG answer]
    R -->|balance| B[Leave balance]
    R -->|leave, ticket, meeting| C{Confirm?}
    C -->|yes| S[Save]
    C -->|no| X[Cancel]
```

## 🚀 Getting started

1. Copy `.env.example` to `.env` and add your OpenRouter API key.
2. Install, start Qdrant and index the policies:

```bash
pip install -r requirements.txt
docker compose up -d qdrant
python -m app.ingestion.indexer
```

3. Start the API:

```bash
uvicorn app.main:app --reload
```

4. In a second terminal, start the web app:

```bash
cd frontend
npm install
npm run dev
```

### 🐳 Docker

```bash
docker compose up --build -d
docker compose exec api python -m app.ingestion.indexer
```

## 🧪 Tests and code quality

```bash
python -m pytest -q        # run the tests
python -m ruff check .     # find problems
python -m ruff format .    # format the code
```

## 🛠️ Makefile shortcuts

| Command | What it does |
| --- | --- |
| `make install` / `make frontend-install` | Install Python or web packages |
| `make qdrant` | Start the Qdrant container |
| `make ingest` | Run document loading and chunking |
| `make index` | Embed and store the documents |
| `make run` / `make frontend` | Start the API or the web app |
| `make agent` | Try the agent in the terminal |
| `make test` / `make lint` / `make format` | Test, check or format the code |
| `make check` | Lint, then test |
| `make docker-up` / `make docker-down` | Start or stop Docker |
| `make docker-index` / `make docker-logs` | Index inside Docker or read API logs |
| `make clean` | Delete Python, pytest and Ruff caches |

On Windows, install Make first: `conda install -c conda-forge make`.

## 🎙️ Voice

Press the microphone, ask your question and press stop. The audio is transcribed by faster-whisper, answered like a typed message, and the browser reads the reply aloud. The first request can be slow while the model downloads. The microphone works on `localhost` or over HTTPS.

## 📁 Project structure

```text
hr-assistant/
├── app/
│   ├── agents/       LangGraph router and HR tools
│   ├── api/          API routes
│   ├── config/       settings
│   ├── guardrails/   prompt injection filter
│   ├── ingestion/    load, clean, chunk, embed, index
│   ├── rag/          search and answer chain
│   ├── voice/        speech to text
│   └── main.py
├── data/raw/         HR policy documents (sample data)
├── evaluation/       quality evaluation (planned)
├── frontend/         React web app
├── tests/
├── docker-compose.yml
└── Dockerfile
```

## ⚠️ Limitations

- The HR policies are invented sample data.
- There is no login, and requests are lost when the server restarts.
- The injection filter can be bypassed by rewording.