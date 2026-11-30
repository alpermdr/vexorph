
# Vexorph

> Архивная заметка: этот файл относится к старому периоду DPE API. Актуальные инструкции и эндпоинты: `../README.md` и `API_DOCUMENTATION.md`.

API на базе FastAPI для маршрутизации LLM и оркестрации MPDE.

## Возможности
- Маршрутизация одиночного запроса: `/api/query`
- Оркестрация многошаговых проектов: `/api/cluster/run`
- Последовательная и параллельная работа команд: `/api/team/run`
- Управление моделями и настройками
- Кэширование и трекинг производительности

## Требования
- Python 3.11+
- Docker (опционально)

## Локальный запуск
```bash
pip install -r requirements.txt
python main.py
```

## Запуск в Docker
```bash
docker build -t dpe-api .
docker run -p 8000:8000 --env-file .env dpe-api
```

## Переменные окружения
Пример `.env`:
```
GEMINI_API_KEY=your_gemini_key_here
OPENROUTER_API_KEY=your_openrouter_key_here
API_BASE=
CACHE_ENABLED=true
LOG_LEVEL=INFO
MPDE_PARALLELISM=3
```

## Основные эндпоинты
- `GET /health` — Проверка здоровья
- `GET /api/models` — Список доступных моделей
- `POST /api/query` — Одиночный запрос и SSE stream
- `POST /api/cluster/run` — Оркестрация MPDE
- `POST /api/team/run` — Оркестрация команды (`sequential`/`parallel`)
- `GET /api/stats` — Статистика сессии
- `GET /api/settings` — Маскированные настройки
- `POST /api/settings` — Обновление ключей (нужен admin token)
- `GET/POST/PUT/DELETE /api/chats` — Чаты, привязанные к `session_uuid`

## Заметки
- `.env` не коммитится в репозиторий.
- Порт по умолчанию: `8000`.
