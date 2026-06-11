# Task 09: Базовый Backend API (сборка модулей)

**Type:** Code Modification

## Goal

Объединить все роутеры, сервисы и модели в единое FastAPI-приложение. Добавить health-check, единый формат ошибок, структурированное логирование.

## What to Do

1. Переработать `backend/main.py`:
   - Создать экземпляр FastAPI с метаданными (`title="СППР — MVP", version="0.1.0"`)
   - CORS middleware: разрешить все origins (dev-режим), методы GET/POST/PUT/DELETE, заголовки
   - Подключить роутеры:
     - `app/routers/search.py` → префикс `/api`
     - `app/routers/alerts.py` → префикс `/api`
     - `app/routers/kb.py` → префикс `/api`
     - `app/routers/jira.py` → префикс `/api`
     - `app/routers/settings.py` → префикс `/api`
   - Добавить startup-событие: инициализация Qdrant коллекции (`QdrantService.ensure_collection()`)
   - Добавить shutdown-событие: закрытие HTTP-клиентов

2. Добавить global exception handler:
   - `@app.exception_handler(Exception)`:
     - Логирует ошибку
     - Возвращает `{"detail": "Internal server error", "status_code": 500}`
   - Для известных исключений (ConnectionError, TimeoutError) — специфичные коды и сообщения

3. Добавить структурированное логирование:
   - Использовать `logging` с JSON-форматом (или просто `logging` с форматом `[%(levelname)s] %(name)s: %(message)s`)
   - Логировать: method, path, status_code, duration для каждого запроса (через middleware)
   - Не логировать тела запросов с sensitive-полями

4. Добавить `GET /api/health`:
   - Проверяет:
     - Qdrant: `GET /health` на Qdrant REST API
     - Ollama: `GET /api/tags` на Ollama API
     - JIRA: не проверять (только по запросу, т.к. credentials)
   - Возвращает:
     ```json
     {
       "status": "ok | degraded | error",
       "components": {
         "qdrant": {"status": "ok", "latency_ms": 5},
         "ollama": {"status": "ok", "models": ["gemma-4-e4b", "..."]}
       },
       "version": "0.1.0"
     }
     ```

5. Настроить `static files mount`:
   - Монтировать директорию `frontend/` как статические файлы
   - Главная страница: `GET /` → `frontend/index.html`

## Files/Areas

- `backend/main.py` — переработать полностью
- `backend/app/__init__.py` — доработать
- `frontend/` — создать директорию (будет заполнена в Task 10)

## Key Points

- Все роутеры работают под единым префиксом `/api`
- Статические файлы отдаются из `frontend/`
- Health-check не требует авторизации
- При недоступности компонента статус `degraded`, а не `error` (система продолжает работу частично)
- Структурированное логирование упрощает отладку

## Done When

- [ ] `GET /docs` открывает Swagger UI со всеми эндпоинтами
- [ ] `GET /api/health` возвращает статусы Qdrant и Ollama
- [ ] `GET /` открывает `frontend/index.html` (или 404, если ещё не создан)
- [ ] При ошибке в любом роутере возвращается единый JSON: `{"detail": "...", "status_code": ...}`
- [ ] В консоли видны структурированные логи запросов: `[INFO] GET /api/health 200 15ms`