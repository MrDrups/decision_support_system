# Task 01: Развёртывание и инфраструктура

**Type:** Plan Management

## Goal

Создать каркас проекта FastAPI, настроить Docker Compose для Qdrant, подготовить конфигурацию и гайд по развёртыванию.

## What to Do

1. Создать структуру директорий:
   - `backend/` — FastAPI приложение
   - `frontend/` — статические файлы dashboard
   - `config/` — конфигурационные файлы
   - `docker/` — Docker-файлы
   - `.tasks/` — директория с task-файлами

2. Создать `docker/docker-compose.yml`:
   - Cервис `qdrant` (образ `qdrant/qdrant`, порт `6333:6333`)
   - Volume для данных: `qdrant_data`
   - Сервис Ollama и пул модели gemma4:26b-a4b-qat

3. Создать `config/settings.py`:
   - Загрузка настроек из JSON-файла `config/settings.json` с fallback на переменные окружения
   - Структура настроек:
     - `qdrant`: `host` (default: localhost), `port` (default: 6333)
     - `jira`: `url`, `username`, `api_token`
     - `ollama`: `host` (default: localhost), `port` (default: 11434), `model` (default: gemma-4-e4b)
     - `embedding_model`: `name` (default: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2)
   - Pydantic models для валидации

4. Создать `backend/main.py`:
   - FastAPI app с CORS middleware
   - Импорт и монтирование роутеров (заглушки)
   - `app/__init__.py`, `app/routers/`, `app/services/`, `app/models/`

5. Создать `requirements.txt`:
   - `fastapi`, `uvicorn[standard]`, `qdrant-client`, `sentence-transformers`, `httpx`, `python-dotenv`, `pydantic`

6. Создать `README.md`, в которых должны быть описаны шаги:
   - **Предварительные требования**: Python 3.11+, Docker, Ollama (systemd service с моделью gemma-4-e4b)
   - **Шаг 1**: Запуск Qdrant — `docker compose -f docker/docker-compose.yml up -d`
   - **Шаг 2**: Установка зависимостей — `pip install -r requirements.txt`
   - **Шаг 3**: Настройка `config/settings.json`
   - **Шаг 4**: Запуск — `uvicorn backend.main:app --host 0.0.0.0 --port 8000`
   - **Шаг 5**: Открыть `http://localhost:8000` для dashboard

## Files/Areas

- `docker/docker-compose.yml` — новый
- `config/settings.py` — новый
- `config/settings.json` — новый (шаблон)
- `backend/main.py` — новый
- `backend/app/__init__.py` — новый
- `backend/app/routers/` — пустая директория
- `backend/app/services/` — пустая директория
- `backend/app/models/` — пустая директория
- `requirements.txt` — новый
- `README.md` — новый

## Key Points

- Настройки загружаются из JSON с возможностью переопределения через переменные окружения
- Все модули подключаются как роутеры в `backend/main.py`
- CORS настроен для доступа с любого origin (dev-режим)

## Done When

- [ ] `uvicorn backend.main:app` запускается без ошибок (стартовая страница / docs доступна)
- [ ] `config/settings.py` загружает настройки из JSON-файла
- [ ] README.md содержит полный пошаговый гайд по развёртыванию