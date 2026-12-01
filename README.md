<div align="center">

<img src="frontend/public/logo.png" alt="Vexorph" width="96" />

# VEXORPH

**A self-hosted, multi-model chat and orchestration UI that runs on your own API keys.**

Use Claude, Gemini, GPT, DeepSeek and Llama (via Groq) from one screen, and let a router pick a suitable model for each question.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](backend/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](backend/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](frontend/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](docker-compose.yml)

[Quick start](#-quick-start) · [Features](#-features) · [How it works](#-how-it-works) · [Configuration](#-configuration) · [API](docs/API_DOCUMENTATION.md)

</div>

---

## What is Vexorph?

Vexorph brings several LLM providers together in a single interface. When a question arrives, a small, fast **router model** analyzes it, improves the prompt and picks a suitable model. You can also choose the model yourself.

The application itself (UI, backend, chat history) runs on your machine or server. **The AI models are called through the providers' APIs**, so your prompts are sent to the provider you choose, using your own API keys. Local model support (for example Ollama) is not available yet.

## ✨ Features

| | Feature | What it does |
|---|---|---|
| 🔀 | **Smart routing** | A router model picks a model based on the type and complexity of the query and improves the prompt. If the router fails, local heuristics take over. |
| 🎚️ | **Cost / quality control** | Three modes in the UI (fast and economical, balanced, quality) change the routing preference. |
| 🛟 | **Fallback models** | If a model errors out or hits a rate limit, the next available model is tried. |
| 💬 | **Live streaming (SSE)** | Responses stream in as they are generated. Chats are saved per session ID. |
| 🧩 | **Cluster (MPDE)** | Splits a large goal into steps, runs each step with its own agent and merges the results into one output. |
| 👥 | **Team mode** | Runs agents such as Planner → Builder → Reviewer sequentially or in parallel. |
| ⚡ | **Caching** | Identical queries are cached in memory; Cluster uses a BM25-based similar-request cache backed by Redis. |
| 🔑 | **Key management** | Add provider keys through `.env` or from the Settings page (with an admin token). |
| 🌍 | **Turkish / English UI, light and dark theme** | |

## 🧠 How it works

```mermaid
flowchart LR
    U([User]) --> UI[React UI]
    UI -->|/api| B[FastAPI backend]
    B --> C{Cache}
    C -- hit --> UI
    C -- miss --> R[Router model]
    R -->|model + improved prompt| L[litellm]
    L --> P1[Anthropic]
    L --> P2[Google Gemini]
    L --> P3[OpenAI]
    L --> P4[DeepSeek / Groq]
    P1 & P2 & P3 & P4 -->|response| UI
    B <--> DB[(SQLite)]
    B <--> RD[(Redis)]
```

**Chat:** the router picks a model and improves the prompt, then the selected model answers. On errors, the fallback chain is used.

**Cluster:** goal → a parsing model splits it into steps → an agent runs each step → a presentation model merges the results.

**Team:** tasks are processed sequentially or in parallel by the roles you define (for example Planner, Builder, Reviewer); each agent sees previous outputs as context.

## 🚀 Quick start

**Requirements:** [Docker](https://docs.docker.com/get-docker/) with Docker Compose, and at least one provider API key. You can get a free Gemini key from [Google AI Studio](https://aistudio.google.com/apikey).

```bash
# 1. Clone
git clone https://github.com/alpermdr/vexorph.git
cd vexorph

# 2. Create your configuration
cp backend/.env.example backend/.env
#    open backend/.env and fill in at least one *_API_KEY

# 3. Start
docker compose up -d --build
```

Then open **http://localhost** in your browser.

> **Note:** The default setup is meant for local use. In Docker, requests reach the backend through Nginx, so to save keys from the Settings page define `ADMIN_TOKEN` in `.env` and enter the same value in the "Admin Token" field on the Settings page. The simplest option is to put your keys directly in `.env`.

### Development setup

```bash
# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000 --env-file .env

# Frontend (separate terminal)
cd frontend
npm ci
npm run dev        # http://localhost:5173
```

Tests: `cd backend && python3 -m pytest` · Frontend: `npm run lint && npm run build`

## ⚙️ Configuration

All settings use environment variables. Template: [`backend/.env.example`](backend/.env.example).

| Variable | Default | Description |
|---|---|---|
| `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `DEEPSEEK_API_KEY`, `GROQ_API_KEY` | – | Provider keys; at least one is required. |
| `ADMIN_TOKEN` | empty | Required to save keys from the Settings page. If empty, only loopback clients are accepted. |
| `CORS_ORIGINS` | local addresses | Allowed frontend origins (comma-separated). Use your own domain in production. |
| `RATE_LIMIT_PER_MINUTE` | `30` | Per-IP request limit per minute; `0` disables it. |
| `ROUTER_MODEL` | `gemini/gemini-3.5-flash-lite` | The model that performs routing. |
| `LLM_TIMEOUT` | `25` | Model call timeout (seconds). |
| `MAX_RETRIES` / `RETRY_TOTAL_TIMEOUT` | `3` / `10` | Number of retries and the total wait limit (seconds). |
| `CACHE_ENABLED` | `true` | Enables or disables caching. |
| `MPDE_MAX_STEPS` / `MPDE_PARALLELISM` / `MPDE_FORCE_SEQUENTIAL` | `8` / `3` / `true` | Cluster step limit, parallelism and sequential execution. |
| `WEB_CONCURRENCY` | `1` | Gunicorn worker count. `1` is recommended because settings and caches are kept per worker. |
| `MODEL_OVERRIDES_JSON` | empty | Extends or overrides the model list and prices with JSON. |

## 🤖 Supported models

The list is defined in [`backend/config.py`](backend/config.py). Prices there are examples; check the provider for current values.

| Provider | Models |
|---|---|
| **Anthropic** | Claude Haiku 4.5, Sonnet 4.5 / 4.6 / 5, Opus 4.7 / 4.8 / 5 |
| **Google** | Gemini 3.5 Flash Lite, 3.5 Flash, 3.6 Flash |
| **OpenAI** | GPT-4o, GPT-4o Mini |
| **DeepSeek** | DeepSeek-V3 (chat), DeepSeek-R1 (reasoner) |
| **Meta (via Groq)** | Llama 3.3 70B, Llama 3.1 405B |

To add a model, use `MODEL_OVERRIDES_JSON` or edit `config.py`.

## 🔌 API

Main endpoints (under `/api`): `POST /query` (supports SSE streaming), `POST /cluster/run`, `POST /team/run`, `GET /models`, `GET|POST /settings`, `GET /stats`, and `/chats` (chat CRUD). Health check: `GET /health`.

```bash
curl -X POST http://localhost/api/query \
  -H 'Content-Type: application/json' \
  -d '{"message": "Write a simple REST API example in Python", "cost_preference": 30}'
```

Details: [API documentation](docs/API_DOCUMENTATION.md).

## 📁 Project structure

```
vexorph/
├── backend/
│   ├── app/                    # FastAPI app (API, DB models, schemas)
│   ├── router.py               # Routing with a router model
│   ├── llm_manager.py          # Model calls, fallback chain, streaming
│   ├── prompt_analyzer.py      # Local query analysis (fallback if the router fails)
│   ├── cluster_orchestrator.py # Cluster (MPDE)
│   ├── team_orchestrator.py    # Team mode
│   ├── semantic_cache.py       # Redis / in-memory BM25 cache
│   ├── config.py               # Model list and settings
│   └── tests/                  # pytest tests
├── frontend/                   # React 19 + Vite UI
├── docs/                       # API docs and older notes
└── docker-compose.yml
```

## 🔒 Security

- Never commit your keys; `backend/.env` must stay local.
- Before exposing the server, set `ADMIN_TOKEN` and `CORS_ORIGINS` and terminate TLS with a reverse proxy. Details: [SECURITY.md](SECURITY.md).
- Chats are separated by a session ID generated in the browser. This is not user accounts or password protection. For a public, multi-user service you need to add authentication.

## 🗺️ Status and roadmap

Vexorph is an early, actively developed project.

- [x] Smart routing, fallback chain, SSE streaming
- [x] Cluster and Team modes
- [x] Docker setup, CI, tests
- [ ] Local model support (Ollama)
- [ ] User accounts and authentication
- [ ] Benchmarks measuring the cost and quality impact of routing

Open an [issue](https://github.com/alpermdr/vexorph/issues) for ideas and bugs.

## 🤝 Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first and open an issue before large changes. Report security issues through the process in [SECURITY.md](SECURITY.md) instead of a public issue.

## 📄 License

[MIT](LICENSE) © 2026 alpermdr
