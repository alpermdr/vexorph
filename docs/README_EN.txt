# 🚀 DPE API: Professional LLM Orchestration Solution

DPE (Dynamic Prompt Engineer) API is a powerful orchestration layer designed to reduce AI costs and maximize performance. Its modern, FastAPI-based architecture provides a flexible and fast solution tailored for enterprise needs.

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
| `POST` | `/process` | Intelligent query processing and model routing. |
| `POST` | `/mpde/process` | Complex project orchestration. |
| `GET` | `/stats` | Detailed cost and usage reports. |
| `GET` | `/api/models` | List and manage registered models. |
| `POST` | `/api/settings` | Update API keys and global settings. |

## 📂 Documentation
- [Technical Documentation (API_DOCUMENTATION.md)](./API_DOCUMENTATION.md)
- [ROI Analysis (ANALYSIS.md)](./ANALYSIS.md)
- [Product Overview (PRODUCT_OVERVIEW.md)](./PRODUCT_OVERVIEW.md)

---
*DPE API - Master Your AI Expenditures.*
