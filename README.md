# 🤝 HR Assistant Platform

AI-powered HR assistant that answers policy questions, checks leave balances, and books HR meetings in Arabic and English, through text or voice.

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

- 📚 Answers HR policy questions using uploaded documents and identifies sources.
- 🔎 Hybrid search combining semantic similarity and keyword matching.
- 🌍 Supports Arabic and English questions.
- 🎙️ Voice input using faster-whisper.
- 🔊 Reads responses aloud in the browser.
- ✅ Handles leave requests, HR tickets, and meeting bookings, with user confirmation before saving.
- 🛡️ Basic rule-based prompt injection filtering.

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

## 🏗️ Architecture

The application consists of three main services:

- **Frontend:** React web application.
- **Backend:** FastAPI API with a LangGraph-based HR assistant.
- **Vector database:** Qdrant for storing and retrieving HR policy embeddings.

The backend also connects to OpenRouter for LLM access and uses faster-whisper for speech-to-text.

---

# 🚀 Getting Started

There are two ways to run the project:

1. **Local development:** Run FastAPI and React on your computer, with Qdrant running in Docker.
2. **Full Docker:** Run the backend, frontend, and Qdrant using Docker Compose.

## 1. Prerequisites

Make sure you have installed:

- Python (use the version required by the project).
- Conda or another Python environment manager.
- Node.js and npm.
- Docker Desktop with Docker Compose.
- An OpenRouter API key.

## 2. Environment configuration

From the project root, copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the required variables, including your OpenRouter API key.

Keep `.env` private. Never commit API keys or other secrets to Git.

---

# 💻 Option A: Local Development

**Recommended for everyday development, debugging, and testing code changes.**

In this setup:

| Component | Where it runs |
| --- | --- |
| FastAPI backend | Locally on your computer |
| React frontend | Locally on your computer |
| Qdrant | Docker container |

## A.1 First-time setup

### Step 1: Create and activate the Python environment

```powershell
conda create -n hr_assistant python=3.11 -y
conda activate hr_assistant
```

Use the Python version specified by your project if it differs.

### Step 2: Install Python dependencies

From the project root:

```powershell
pip install -r requirements.txt
```

### Step 3: Start Qdrant

```powershell
docker compose up -d qdrant
```

This starts only the Qdrant service, not the entire application.

### Step 4: Index the HR policies

```powershell
python -m app.ingestion.indexer
```

This processes the policy documents, generates embeddings, and stores them in Qdrant.

You normally only need to run indexing when adding or updating documents, or when rebuilding the collection.

### Step 5: Install frontend dependencies

```powershell
cd frontend
npm install
```

## A.2 Run the project (every time)

You need two terminals.

**Terminal 1 – Backend**

Run from the project root:

```powershell
conda activate hr_assistant
docker compose up -d qdrant
uvicorn app.main:app --reload
```

The API will usually be available at:

- API: `http://localhost:8000`
- API documentation: `http://localhost:8000/docs`

**Terminal 2 – Frontend**

Run from the frontend directory:

```powershell
cd frontend
npm run dev
```

Open the frontend URL printed in the terminal.

Vite commonly uses `http://localhost:5173`, but check the actual URL in your terminal.

## A.3 Stop the project

- Press `Ctrl + C` in the backend terminal.
- Press `Ctrl + C` in the frontend terminal.

To stop Qdrant:

```powershell
docker compose stop qdrant
```

You can leave Qdrant running between development sessions if you want.

---

# 🐳 Option B: Full Docker Setup

**Recommended for testing the complete application in a consistent environment.**

In this setup, Docker Compose manages the backend, frontend, and Qdrant.

## B.1 First-time setup

Make sure Docker Desktop is running and your `.env` file is configured.

Build the images and start all services:

```powershell
docker compose up --build -d
```

Index the HR policies inside the running API container:

```powershell
docker compose exec api python -m app.ingestion.indexer
```

The `exec api` command runs the indexer inside the API container, using the container's Python environment.

## B.2 Run the project (every time)

Once the images have been built, start the application with:

```powershell
docker compose up -d
```

Docker will start the configured services.

You do not need `--build` every time. Use it when changes to the Docker image or its dependencies require a rebuild.

Check the actual frontend and API URLs using the ports configured in `docker-compose.yml`.

## B.3 Stop the project

Stop and remove the containers and Compose network:

```powershell
docker compose down
```

This normally preserves named volumes, including persistent Qdrant data.

To stop containers without removing them:

```powershell
docker compose stop
```

## B.4 Useful Docker commands

```powershell
# Check running containers
docker compose ps

# View logs from all services
docker compose logs -f

# View API logs only
docker compose logs -f api

# Restart the API service
docker compose restart api

# Rebuild images and restart services
docker compose up --build -d

# Run tests inside the API container
docker compose exec api python -m pytest -q

# Index policies inside the API container
docker compose exec api python -m app.ingestion.indexer
```

The test command requires pytest to be installed in the API image.

---

# 🔄 Local Development vs Docker

| Feature | Local development | Full Docker |
| --- | --- | --- |
| Backend | Runs locally | Runs in a container |
| Frontend | Runs locally | Runs in a container |
| Qdrant | Docker container | Docker container |
| Python dependencies | Conda environment | Docker image |
| Code changes | Automatic reload with Uvicorn/Vite | Depends on volume mounts |
| Debugging | Easier with local IDE | Usually through container logs |
| Environment consistency | Depends on local setup | More consistent |
| Best use | Daily development | Integration testing and deployment |

### What happens when you change code?

**Local development:**

- Python changes are normally detected by Uvicorn's `--reload`.
- React changes are normally detected by Vite.
- If Python dependencies change, reinstall them:

```powershell
pip install -r requirements.txt
```

- If frontend dependencies change, run:

```powershell
cd frontend
npm install
```

**Docker:**

Whether code changes require rebuilding depends on your Compose configuration.

- If source code is mounted as a volume, changes may be reflected without rebuilding.
- If source code is copied into the Docker image, rebuild the affected service:

```powershell
docker compose up --build -d
```

---

# 🧪 Tests and Code Quality

Run these commands from the project root with your Python environment activated.

### Run tests

```powershell
python -m pytest -q
```

### Check code quality

```powershell
python -m ruff check .
```

### Format the code

```powershell
python -m ruff format .
```

### Recommended pre-commit check

```powershell
python -m ruff check .
python -m pytest -q
```

If formatting is needed, run Ruff format and repeat the checks.

---

# 🛠️ Makefile Shortcuts

The project includes a Makefile to simplify common commands.

| Command | Description |
| --- | --- |
| `make install` | Install Python dependencies |
| `make frontend-install` | Install frontend dependencies |
| `make qdrant` | Start Qdrant |
| `make ingest` | Load, clean, and chunk documents |
| `make index` | Generate embeddings and index documents |
| `make run` | Start the API |
| `make frontend` | Start the web application |
| `make agent` | Run the agent in the terminal |
| `make test` | Run tests |
| `make lint` | Check code quality |
| `make format` | Format code |
| `make check` | Run lint and tests |
| `make docker-up` | Start Docker services |
| `make docker-down` | Stop Docker services |
| `make docker-index` | Index documents inside Docker |
| `make docker-logs` | View API logs |
| `make clean` | Remove Python, pytest, and Ruff caches |

On Windows, install Make using Conda:

```powershell
conda install -c conda-forge make
```

Run Make commands from the project root.

---

# 🎙️ Voice Input

1. Press the microphone button.
2. Ask your question.
3. Press stop.
4. The audio is transcribed using faster-whisper.
5. The transcript is processed like a regular typed message.
6. The browser reads the assistant's response aloud.

**Notes:**

- The first request may take longer while the speech recognition model downloads.
- The microphone works on `localhost` or over HTTPS.
- Browser microphone permissions must be enabled.

---

# 📁 Project Structure

```text
hr-assistant/
│
├── app/
│   ├── agents/       # LangGraph router and HR tools
│   ├── api/          # FastAPI routes
│   ├── config/       # Application settings and prompts
│   ├── guardrails/   # Prompt injection filter
│   ├── ingestion/    # Load, clean, chunk, embed, and index
│   ├── rag/          # Search and answer chain
│   ├── voice/        # Speech-to-text
│   └── main.py       # FastAPI application entry point
│
├── data/
│   └── raw/          # Sample HR policy documents
│
├── evaluation/       # Quality evaluation (planned)
├── frontend/         # React web application
├── tests/            # Automated tests
│
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── requirements.txt
└── README.md
```

---

# ⚠️ Troubleshooting and Important Notes

### 1. Port already in use

If FastAPI cannot start because port `8000` is already in use, another API instance or Docker container may be using it.

Check running containers:

```powershell
docker compose ps
```

Avoid running the local API and Docker API on the same host port simultaneously.

### 2. Qdrant is unavailable

Check whether the Qdrant container is running:

```powershell
docker compose ps qdrant
```

If it is stopped:

```powershell
docker compose up -d qdrant
```

### 3. Policy answers are missing or outdated

If you added or changed policy documents, run the indexer again:

```powershell
python -m app.ingestion.indexer
```

For Docker:

```powershell
docker compose exec api python -m app.ingestion.indexer
```

### 4. Docker image changes

If you changed dependencies or Dockerfile instructions, rebuild:

```powershell
docker compose up --build -d
```

### 5. Protect your data

Avoid deleting Docker volumes unless you intentionally want to remove persistent data.

For example:

```powershell
docker compose down -v
```

The `-v` flag removes Compose-managed named volumes and can delete your indexed Qdrant data.

---

# ⚠️ Limitations

- HR policies are invented sample data.
- There is no user authentication or login system.
- Requests and conversation state are not persistent across server restarts.
- The prompt injection filter is basic and can be bypassed by rewording.
- Evaluation is planned but not yet implemented.

---

## 📌 Quick Reference: Daily Commands

**Local development (recommended):**

Terminal 1:

```powershell
conda activate hr_assistant
docker compose up -d qdrant
uvicorn app.main:app --reload
```

Terminal 2:

```powershell
cd frontend
npm run dev
```

**Full Docker:**

```powershell
docker compose up -d
```

**Stop Docker:**

```powershell
docker compose down
```

**Run tests:**

```powershell
python -m pytest -q
python -m ruff check .
```

**Re-index policies:**

```powershell
python -m app.ingestion.indexer
```

**Remember:** You do not need to reinstall dependencies, rebuild Docker images, or re-index documents every time you start the project. Only repeat those steps when the relevant dependencies, images, or policy documents change.