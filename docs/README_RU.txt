
# DPE API

API на базе FastAPI для маршрутизации LLM и оркестрации MPDE.

## Возможности
- Маршрутизация одиночного запроса: `/process`
- Оркестрация многошаговых проектов: `/mpde/process`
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
- `GET /` — Статус и версия
- `GET /health` — Проверка здоровья
- `GET /stats` — Статистика сессии
- `POST /process` — Одиночный запрос
- `POST /mpde/process` — Оркестрация MPDE
- `GET /api/models` — Список моделей
- `POST /api/models` — Добавить или обновить модель
- `DELETE /api/models/{model_id}` — Удалить модель
- `GET /api/settings` — Настройки
- `POST /api/settings` — Обновить настройки
- `POST /cache/clear` — Очистить кэш

## Заметки
- `.env` не коммитится в репозиторий.
- Порт по умолчанию: `8000`.
