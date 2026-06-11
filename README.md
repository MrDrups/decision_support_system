# СППР MVP — Система поддержки принятия решений

MVP системы с интеграцией JIRA, векторной БД Qdrant, семантическим поиском (с LLM и без), генератором и агрегатором алертов и dashboard'ом.

---

## Предварительные требования

| Компонент | Версия | Примечание                                                          |
|-----------|--------|---------------------------------------------------------------------|
| Python | 3.11+ |                                                                     |
| Docker + Docker Compose | 24+ | Для Qdrant                                                          |
| Ollama | latest | Запускается как systemd service. Модель на тесте gemma4:26b-a4b-qat |

---

## Развёртывание

### Шаг 1 — Запустить Qdrant

```bash
docker compose -f docker/docker-compose.yml up -d
```

Проверить: `curl http://localhost:6333/healthz` → `{"title":"qdrant - up"}`

---

### Шаг 2 — Создать виртуальное окружение и установить зависимости

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

---

### Шаг 3 — Настроить `config/settings.json`

Откройте файл `config/settings.json` и заполните параметры:

```json
{
  "jira": {
    "url": "https://your-company.atlassian.net",
    "username": "your@email.com",
    "api_token": "YOUR_JIRA_API_TOKEN",
    "jql_query": "project = PROJ AND status != Closed",
    "max_results": 100,
    "embedding_fields": ["title", "symptoms", "resolution"],
    "field_mapping": {
      "summary": "title",
      "description": "symptoms",
      "resolution": "resolution",
      "customfield_10001": "root_cause",
      "labels": "tags",
      "components": "tags"
    }
  },
  "ollama": {
    "host": "localhost",
    "port": 11434,
    "model": "gemma4:26b-a4b-it-qat"
  }
}
```

> **field_mapping:** Ключ — field ID из JIRA (например `summary`, `description`, `customfield_12345`), значение — поле KB статьи (`title`, `symptoms`, `resolution`, `root_cause`, `tags`). Маппинг можно настроить через UI после вызова `GET /api/jira/fields`, который покажет все доступные поля.

> **embedding_fields:** Список полей KB, из которых формируется текст для эмбеддинга.

> Получить API-токен JIRA: https://id.atlassian.com/manage-profile/security/api-tokens

Все параметры также можно задать через переменные окружения (префикс `SPPR_`):

```bash
export SPPR_JIRA_URL=https://your-company.atlassian.net
export SPPR_JIRA_API_TOKEN=your_token
```

---

### Шаг 4 — Запустить backend

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

---

### Шаг 5 — Открыть dashboard

- Dashboard: http://localhost:8000
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

---

## Структура проекта

```
SPPR/
├── backend/
│   ├── main.py                  # Точка входа FastAPI
│   └── app/
│       ├── routers/             # API-эндпоинты по модулям
│       ├── services/            # Бизнес-логика
│       └── models/              # Pydantic-схемы
├── config/
│   ├── settings.py              # Загрузка и валидация конфигурации
│   └── settings.json            # Файл настроек (не коммитить с секретами!)
├── docker/
│   └── docker-compose.yml       # Qdrant
├── frontend/                    # Статический dashboard (HTML/JS/CSS)
├── requirements.txt
└── README.md
```

---

## API Endpoints

| Метод | Путь | Назначение |
|-------|------|------------|
| GET | `/api/health` | Health-check всех компонентов |
| GET | `/api/search` | Поиск (`q`, `limit`, `use_llm`) |
| POST | `/api/kb/index` | Индексация статей в Qdrant |
| POST | `/api/jira/sync` | Синхронизация JIRA → KB |
| GET | `/api/jira/fields` | Список полей JIRA (для настройки field_mapping) |
| GET | `/api/jira/issues` | Последний результат синхронизации |
| GET | `/api/alerts` | Список алертов |
| POST | `/api/alerts/ingest` | Приём алерта |
| GET | `/api/settings` | Все настройки |
| PUT | `/api/settings/{section}` | Обновить секцию настроек |

Полная документация: http://localhost:8000/api/docs
