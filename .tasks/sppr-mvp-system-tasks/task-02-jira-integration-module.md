# Task 02: Модуль интеграции с JIRA

**Type:** Code Modification

## Goal

Реализовать модуль для подключения к реальному JIRA API, извлечения задач и нормализации в формат статей базы знаний. Маппинг полей JIRA → поля статьи конфигурируемый.

## What to Do

1. Создать Pydantic модель `KBArticle` в `backend/app/models/kb_article.py`:
   - `article_id: str` — уникальный идентификатор
   - `source_type: str` — `"jira"`
   - `source_key: str` — ключ задачи JIRA
   - `title: str` — заголовок
   - `symptoms: Optional[str]` — описание проблемы
   - `resolution: Optional[str]` — решение
   - `root_cause: Optional[str]` — причина
   - `alternatives: Optional[str]` — альтернативы
   - `tags: list[str]` — метки
   - `embedding_text: str` — очищенный текст для эмбеддинга

2. Создать `backend/app/services/jira_client.py`:
   - Класс `JiraClient`, инициализируется из `settings.jira`
   - Метод `fetch_fields() -> list[dict]` — получает список всех доступных полей проекта через `/rest/api/3/field`
   - Метод `fetch_issues(jql: str, max_results: int = 100) -> list[dict]` — получает задачи по JQL через `/rest/api/3/search`
   - Метод `fetch_comments(issue_key: str) -> list[str]` — получает комментарии к задаче
   - Метод `normalize_issue(issue: dict, field_mapping: dict) -> KBArticle`:
     - Применяет field_mapping из настроек (например `{"summary": "title", "description": "symptoms", "customfield_12345": "resolution"}`)
     - Собирает `tags` из `components[i].name` + `labels`
     - Собирает комментарии в `alternatives`
     - Очищает текст: удаляет ПДн, email-адреса, служебные подписи, системные фразы (регулярные выражения)
     - Формирует `embedding_text` из набора полей, указанного в настройках (например `["title", "symptoms", "resolution"]`)

3. Расширить `config/settings.json` секцией `jira`:
   - `url`, `username`, `api_token`, `jql_query`, `max_results`
   - `field_mapping: dict[str, str]` — JIRA field ID → KB field name
   - `embedding_fields: list[str]` — какие поля KB включать в embedding_text

4. Создать `backend/app/routers/jira.py`:
   - `GET /api/jira/fields` — возвращает список полей из JIRA (для UI настройки)
   - `POST /api/jira/sync` — запускает синхронизацию:
     - Получает issues по JQL
     - Для каждой нормализует в KBArticle
     - Возвращает список нормализованных статей
     - (индексация в Qdrant будет в Task 03)
   - `GET /api/jira/issues` — возвращает последний результат синхронизации (из памяти)

5. Добавить обработку ошибок: недоступность JIRA, неверные credentials, таймауты → логирование + HTTP 503

## Files/Areas

- `backend/app/models/kb_article.py` — новый
- `backend/app/services/jira_client.py` — новый
- `backend/app/routers/jira.py` — новый
- `config/settings.json` — доработать (добавить jira секцию)

## Key Points

- Маппинг полей не хардкодится — загружается из `config/settings.json`
- Пользователь через UI может увидеть список полей JIRA (`GET /api/jira/fields`) и настроить маппинг
- Очистка текста обязательна: убрать ПДн, email, подписи, повторяющиеся уведомления
- embedding_text формируется ТОЛЬКО из полей, указанных в `embedding_fields`

## Done When

- [ ] `POST /api/jira/sync` с корректными настройками возвращает список KBArticle
- [ ] `GET /api/jira/fields` возвращает список полей из реальной JIRA
- [ ] При изменении `field_mapping` в settings.json новый sync использует обновлённый маппинг
- [ ] embedding_text очищен от ПДн и служебных фраз
- [ ] Ошибки подключения к JIRA логируются и возвращают HTTP 503