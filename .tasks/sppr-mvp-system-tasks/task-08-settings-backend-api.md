# Task 08: Backend API настроек (Settings)

**Type:** Code Modification

## Goal

Реализовать REST API для управления конфигурацией всех компонентов системы. Настройки сохраняются в JSON-файл и применяются без перезапуска приложения.

## What to Do

1. Создать Pydantic модели для каждой секции настроек (можно в `backend/app/models/settings_models.py`):
   - `QdrantConfig`: `host: str`, `port: int`, `score_threshold: float`
   - `JiraConfig`: `url: str`, `username: str`, `api_token: str`, `jql_query: str`, `max_results: int`, `field_mapping: dict`, `embedding_fields: list`
   - `OllamaConfig`: `host: str`, `port: int`, `model: str`
   - `EmbeddingConfig`: `name: str`
   - `AlertsConfig`: `default_polling_interval: int`

2. Доработать `config/settings.py`:
   - Добавить метод `get_settings() -> dict` — загружает из `config/settings.json`
   - Добавить метод `update_section(section: str, data: dict) -> dict`:
     - Читает текущий JSON
     - Обновляет указанную секцию
     - Записывает обратно
     - Возвращает обновлённую секцию
   - Метод `reload_service(section: str)`:
     - После обновления настроек пересоздаёт соответствующий сервисный клиент (например, новый Qdrant клиент при смене host:port)

3. Создать `backend/app/routers/settings.py`:
   - `GET /api/settings` — возвращает полную конфигурацию (все секции)
   - `GET /api/settings/{section}` — возвращает указанную секцию (qdrant, jira, ollama, embedding, alerts)
   - `PUT /api/settings/{section}` — обновляет секцию:
     - Принимает body с полями секции
     - Валидирует через Pydantic
     - Вызывает `update_section(section, data)`
     - Вызывает `reload_service(section)` для применения
     - Возвращает обновлённую секцию
   - `PUT /api/settings/jira/test` — тест подключения к JIRA с текущими настройками
   - `PUT /api/settings/ollama/test` — тест подключения к Ollama
   - `PUT /api/settings/qdrant/test` — тест подключения к Qdrant

## Files/Areas

- `backend/app/models/settings_models.py` — новый (Pydantic models)
- `backend/app/routers/settings.py` — новый
- `config/settings.py` — доработать (get_settings, update_section, reload_service)

## Key Points

- Настройки хранятся в `config/settings.json`, не в БД
- При обновлении sensitive полей (api_token) они должны сохраняться, но в ответе GET /api/settings маскироваться или не возвращаться
- При изменении host/port Qdrant или Ollama — клиент пересоздаётся
- Endpoint'ы тестирования подключения (`/test`) позволяют UI показать статус "подключено" / "ошибка"
- Настройки JIRA field_mapping тоже редактируются через этот API

## Done When

- [ ] `GET /api/settings` возвращает все секции конфигурации
- [ ] `GET /api/settings/qdrant` возвращает `{"host": "localhost", "port": 6333, "score_threshold": 0.75}`
- [ ] `PUT /api/settings/qdrant` с `{"host": "192.168.1.100", "port": 6333}` обновляет JSON и переподключает клиент
- [ ] При повторном `GET /api/settings/qdrant` возвращаются обновлённые значения
- [ ] `PUT /api/settings/jira/test` возвращает `{"ok": true/false, "message": "..."}`