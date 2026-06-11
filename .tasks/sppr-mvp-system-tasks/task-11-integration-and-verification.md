# Task 11: Интеграция и верификация

**Type:** Verification

## Goal

Проверить, что все модули работают вместе как единая система. Написать README с гайдом по развёртыванию (с учётом, что Ollama уже как systemd service, Qdrant в Docker). Провести E2E-тестирование полного цикла.

## What to Do

1. Создать `tests/test_e2e.py`:
   - Использовать `httpx` или `requests` для вызовов API
   - Тест-кейсы (можно с `pytest`):

   **Test 1: Health check**
   - GET /api/health → 200, status не error

   **Test 2: JIRA sync → Index → Search (full cycle)**
   - POST /api/jira/sync → 200, articles list
   - После синхронизации: GET /api/kb/collection → `points_count > 0`
   - GET /api/search?q=test+query&use_llm=false → 200, results array

   **Test 3: Alert generate → enrich → resolve**
   - POST /api/alerts/generate (template_id) → 200, alert с kb_result
   - GET /api/alerts → 200, firing alerts
   - PUT /api/alerts/{id}/resolve → 200, status = resolved
   - GET /api/alerts → 200, алерт больше не в firing списке

   **Test 4: Settings CRUD**
   - GET /api/settings → 200, все секции
   - PUT /api/settings/qdrant → 200, обновлённая секция
   - GET /api/settings/qdrant → 200, подтверждение изменений

   **Test 5: Custom alert**
   - POST /api/alerts/generate (custom_text) → 200, custom: true

2. Доработать `README.md`:
   - **Раздел 1: Требования**
     - Python 3.11+
     - Docker + Docker Compose
     - Ollama (systemd service) с моделью `gemma-4-e4b` (команда: `ollama pull gemma-4-e4b`)
   - **Раздел 2: Быстрый старт**
     - `git clone ...`
     - `docker compose -f docker/docker-compose.yml up -d` (Qdrant)
     - `python -m venv .venv && .venv\Scripts\activate` (Windows) или `source .venv/bin/activate` (Linux)
     - `pip install -r requirements.txt`
     - `cp config/settings.example.json config/settings.json` и заполнить
     - `uvicorn backend.main:app --host 0.0.0.0 --port 8000`
     - Открыть `http://localhost:8000`
   - **Раздел 3: Настройка**
     - JIRA: указать url, username, api_token, field_mapping
     - Qdrant: host:port (если не localhost)
     - Ollama: host:port, model name
     - Score threshold
   - **Раздел 4: Использование**
     - Панель поиска
     - Панель алертов (3 источника)
     - Панель настроек
   - **Раздел 5: Архитектура**
     - Краткая схема модулей и их взаимодействия
   - **Раздел 6: Запуск тестов**
     - `pytest tests/ -v`

3. Финальная проверка:
   - Приложение запускается без ошибок
   - Swagger UI доступен (GET /docs)
   - Frontend dashboard открывается (GET /)
   - Все тесты проходят

## Files/Areas

- `tests/test_e2e.py` — новый
- `README.md` — доработать / переписать

## Key Points

- E2E-тесты не должны требовать реальной JIRA — для теста синхронизации можно использовать mock или пропустить тест, если JIRA недоступен
- README должен быть понятен DevOps-инженеру: чёткие команды, без лишней теории
- Если какой-то компонент недоступен, тесты не падают, а отмечаются как `skipped`
- `pytest` + `httpx` — лёгкий стек для тестирования API

## Done When

- [ ] `pytest tests/ -v` — все тесты проходят (или skipped при недоступности компонентов)
- [ ] `uvicorn backend.main:app --host 0.0.0.0 --port 8000` запускается без ошибок
- [ ] README.md содержит пошаговую инструкцию: от клонирования до открытия dashboard
- [ ] README.md содержит примеры настройки JIRA field_mapping