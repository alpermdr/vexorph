# 🚀 Vexorph: Professional LLM Orchestration Solution

> Archive note: This file is from the former DPE API period. For current setup and endpoints, see `../README.md` and `API_DOCUMENTATION.md`.

Vexorph is a FastAPI-based orchestration layer designed to reduce AI costs and maximize performance.

## 🌟 Key Features

- **Intelligent Routing:** Automatically selects the best cost/performance model for every query.
- **MPDE Orchestration:** Accelerates complex projects by parallelizing multi-step tasks.
- **Advanced Caching:** Eliminates costs for redundant queries using Semantic Cache technology.
- **Live Performance Tracking:** Real-time cost and usage statistics at your fingertips.
- **Model Agnostic:** Seamlessly switch between OpenAI, Anthropic, and Google models.

## 🛠️ Quick Start

### Local Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Start the application
python main.py
```

### Deployment with Docker
```bash
docker build -t dpe-api .
docker run -p 8000:8000 --env-file .env dpe-api
```

## 🔐 Configuration

Configure your `.env` file using the following template:
```env
GEMINI_API_KEY=your_api_key
OPENROUTER_API_KEY=your_api_key
CACHE_ENABLED=true
LOG_LEVEL=INFO
MPDE_PARALLELISM=3
```

## 📡 API Endpoints

| Method | Endpoint | Description |
|:---:|:---|:---|
| `POST` | `/api/query` | Intelligent query processing, routing and SSE stream. |
| `POST` | `/api/cluster/run` | MPDE multi-step project orchestration. |
| `POST` | `/api/team/run` | Sequential or parallel team orchestration. |
| `GET` | `/api/stats` | Detailed cost and usage reports. |
| `GET` | `/api/models` | List available models. |
| `POST` | `/api/settings` | Update API keys (admin token required). |
| `GET/POST/PUT/DELETE` | `/api/chats` | Session-owned chat records. |

## 📂 Documentation
- [Technical Documentation (API_DOCUMENTATION.md)](./API_DOCUMENTATION.md)
- [ROI Analysis (ANALYSIS.md)](./ANALYSIS.md)
- [Product Overview (PRODUCT_OVERVIEW.md)](./PRODUCT_OVERVIEW.md)

---
*Vexorph - Master Your AI Expenditures.*
