# СППР MVP — План выполнения

## Your Mission

Разработать MVP системы поддержки принятия решений (СППР) с интеграцией JIRA, векторной БД Qdrant, семантическим поиском (с LLM и без), генератором и агрегатором алертов, а также минимальным dashboard'ом.

**Plan File:** `.tasks/sppr-mvp-system-tasks/PLAN.md`
**Tasks Directory:** `.tasks/sppr-mvp-system-tasks/`

## Execution Steps

### 1. Read This Plan
Review this file for the next incomplete task, key decisions, and information from previous agents.

### 2. Understand Your Task
Read your task file from the tasks directory.
- **Goal** — What you are trying to achieve
- **Key Points** — Important considerations
- **Done When** — Objective acceptance criteria

### 3. Execute the Task
- Make necessary code changes
- Ensure code compiles without errors
- Verify all Done When criteria are met

### 4. Update This Plan
- Mark the task as completed in `## Task Plan`
- Add a 1-2 sentence outcome summary in `## Shared Context`
- Document only critical decisions that affect future tasks

### 5. Await Approval (MANDATORY)
Wait for user confirmation before proceeding to the next task.

### 6. Review Task List (MANDATORY)
Analyze remaining tasks based on what you learned:
- Did you encounter unexpected complexity?
- Should any tasks be split, merged, removed, or reordered?
- Are there missing tasks?

### 7. Present Review Findings (MANDATORY)
Always present your findings — even if no changes are needed — and await user approval before proceeding.

### 8. Update Task Files (if approved)
- Modify/create task files as needed
- Update `## Task Plan` in PLAN.md accordingly

---

## Task Plan

- [x] task-01-deployment-and-infrastructure.md: Развёртывание и инфраструктура (FastAPI, Docker Compose Qdrant, конфиг, README)
- [x] task-02-jira-integration-module.md: Модуль интеграции с JIRA (реальный API, конфигурируемый field_mapping)
- [ ] task-03-qdrant-indexing-module.md: Модуль индексации в Qdrant (sentence-transformers, embedding, upsert)
- [ ] task-04-search-without-llm.md: Поиск без LLM (семантический, косинусная близость, score_threshold)
- [ ] task-05-search-with-llm.md: Поиск с LLM (RAG, Ollama, Gemma 4 E4B, обогащение ответа)
- [ ] task-06-alert-generator-module.md: Модуль генерации алертов (3 источника + кастомный ввод)
- [ ] task-07-alert-aggregator-module.md: Модуль агрегации алертов (ingest, enrich, lifecycle)
- [ ] task-08-settings-backend-api.md: Backend API настроек (CRUD для конфигурации компонентов)
- [ ] task-09-core-backend-api.md: Сборка всех модулей (health, error handling, logging)
- [ ] task-10-frontend-dashboard.md: Frontend dashboard (5 панелей: поиск, алерты, БЗ, настройки, статус)
- [ ] task-11-integration-and-verification.md: Интеграция и верификация (E2E-тесты, README)

---

## Shared Context

### Overview
MVP системы поддержки принятия решений: интеграция JIRA → эмбеддинги → Qdrant → семантический поиск (с/без LLM) + генерация/агрегация алертов + dashboard.

### Project Context
- **FastAPI backend** — Python 3.11+, порт 8000
- **Qdrant** — локально в Docker (порт 6333)
- **Ollama** — уже установлен как systemd service на сервере, модель `gemma-4-e4b`
- **Embedding model** — `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384-dim)
- **Frontend** — vanilla HTML/JS/CSS (SPA), тёмная тема Grafana
- **JIRA** — реальное подключение через API, поле `field_mapping` конфигурируемое
- **Алерты** — симулированные, 3 источника (OpenSearch/Zabbix/Prometheus) + кастомный ввод

### API Endpoints (итоговые)
| Метод | Путь | Назначение |
|-------|------|------------|
| GET | `/api/health` | Health-check всех компонентов |
| GET | `/api/search?q=&limit=&use_llm=` | Поиск (семантический или RAG) |
| GET | `/api/kb/collection` | Информация о коллекции Qdrant |
| POST | `/api/kb/index` | Индексация статей в Qdrant |
| DELETE | `/api/kb/article/{id}` | Удаление статьи |
| POST | `/api/jira/sync` | Синхронизация JIRA → KB |
| GET | `/api/jira/fields` | Список полей JIRA |
| POST | `/api/alerts/ingest` | Приём алерта |
| GET | `/api/alerts` | Список алертов |
| PUT | `/api/alerts/{id}/resolve` | Разрешить алерт |
| GET | `/api/alerts/templates` | Шаблоны алертов |
| POST | `/api/alerts/generate` | Генерация алерта |
| GET | `/api/settings` | Все настройки |
| GET | `/api/settings/{section}` | Секция настроек |
| PUT | `/api/settings/{section}` | Обновить секцию |
| PUT | `/api/settings/{section}/test` | Тест подключения |

### Key Decisions
- **Один эндпоинт поиска** — `GET /api/search` с параметром `use_llm=true/false`
- **Ответ всегда содержит top-5 статей** + `answer` (resolution топ-1 для семантики / обогащённый LLM-ответ)
- **Алерты хранятся in-memory** (MVP, без БД) — при перезапуске теряются, допустимо
- **Настройки в JSON-файле** — `config/settings.json`, изменяются через API, клиенты пересоздаются
- **3 источника алертов** — отдельные вкладки в UI, единый формат на backend
- **Ollama НЕ в Docker** — уже работает как systemd service на сервере

### Task 01 — Outcome
Создан каркас проекта: `backend/main.py` (FastAPI + CORS), `config/settings.py` (Pydantic, JSON + env override), `docker/docker-compose.yml` (Qdrant), `requirements.txt`, `README.md`. Сервер запускается, `/api/health` → HTTP 200.

### Task 02 — Outcome
Реализован модуль интеграции с JIRA: `JiraClient` (fetch_fields, fetch_issues, fetch_comments, normalize_issue с очисткой ПДн и конфигурируемым field_mapping), роутер с эндпоинтами `GET /api/jira/fields`, `POST /api/jira/sync`, `GET /api/jira/issues`. Все 3 эндпоинта подключены и отображаются в OpenAPI. При отсутствии настроек JIRA возвращается HTTP 400/503.

### Caveats & Problems
- **JIRA field_mapping** — для каждого сервера JIRA свой набор customfield ID, нужно настраивать через панель Settings
- **Score threshold 0.75** — рекомендованное значение, может потребовать калибровки на реальных данных
- **In-memory алерты** — при перезапуске backend активные алерты теряются; для продакшена нужна БД (SQLite/OpenSearch)
- **Gemma 4 E4B** — если модель недоступна в Ollama, fallback на семантический поиск
- **CORS** — в dev-режиме разрешены все origins; для продакшена сузить