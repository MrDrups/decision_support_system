# Task 07: Модуль агрегации и обогащения алертов

**Type:** Code Modification

## Goal

Реализовать приём алертов (от генератора), нормализацию, обогащение через семантический поиск в Qdrant и управление жизненным циклом firing → resolved.

## What to Do

1. Создать `backend/app/models/alert.py`:
   - Pydantic model `Alert`:
     - `alert_id: str` — детерминированный ID (из источника или хэш source+host+alertText)
     - `host: str` — хост из алерта
     - `alert_text: str` — текст алерта
     - `source: str` — `opensearch | zabbix | prometheus | custom`
     - `status: str` — `firing | resolved`
     - `severity: str` — `high | medium | low`
     - `timestamp: datetime`
     - `kb_result: Optional[KBSearchResult]` — результат поиска (см. ниже)
   - Pydantic model `KBSearchResult`:
     - `found: bool`
     - `top_articles: list[dict]` — до 5 статей
     - `answer: Optional[str]` — решение из топ-1 или LLM-ответ
     - `score: float`

2. Создать `backend/app/services/alert_aggregator.py`:
   - Класс `AlertAggregator`
   - **Хранение**: in-memory dict `{alert_id: Alert}` (для MVP; при перезапуске алерты теряются — допустимо)
   - Метод `ingest(alert: Alert) -> Alert`:
     - Upsert: если alert_id существует — обновить (например, resolved)
     - Если `status == "firing"`:
       - Запустить семантический поиск по `alert.alert_text` через `QdrantService.search()`
       - Если результаты есть и score ≥ threshold:
         - `kb_result.found = true`
         - `kb_result.top_articles = результаты`
         - `kb_result.answer = top_articles[0].resolution`
         - `kb_result.score = top_articles[0].score`
       - Если результатов нет:
         - `kb_result.found = false`
         - `kb_result.answer = "База знаний не содержит релевантного ответа"`
     - Если `status == "resolved"`:
       - Установить `status = "resolved"`, не изменять kb_result
     - Сохранить в хранилище
     - Вернуть Alert с kb_result
   - Метод `get_alerts(status: str = None, source: str = None) -> list[Alert]`:
     - Фильтр по статусу и/или источнику
     - По умолчанию — только `firing`, отсортированные по severity (high→low), затем по timestamp (новые→старые)
   - Метод `resolve_alert(alert_id: str) -> Alert`:
     - Обновить статус на `resolved`
     - Вернуть обновлённый Alert

3. Доработать `backend/app/routers/alerts.py`:
   - `POST /api/alerts/ingest` — принять Alert, вызвать `AlertAggregator.ingest()`, вернуть результат
   - `GET /api/alerts` — параметры: `status` (default: firing), `source` (optional)
   - `PUT /api/alerts/{alert_id}/resolve` — разрешить алерт
   - `GET /api/alerts/{alert_id}` — получить конкретный алерт
   - `POST /api/alerts/generate` (из Task 06) должен вызывать `AlertAggregator.ingest()` после генерации

4. Добавить в `config/settings.json` → `alerts`:
   - `default_polling_interval: int = 15` (секунд, для UI)

## Files/Areas

- `backend/app/models/alert.py` — новый
- `backend/app/services/alert_aggregator.py` — новый
- `backend/app/routers/alerts.py` — доработать (добавить ingest, get_alerts, resolve)
- `config/settings.json` — доработать (alerts секция)

## Key Points

- Upsert по alert_id — повторный ingest обновляет, не дублирует
- Обогащение (семантический поиск) происходит ТОЛЬКО при статусе firing
- kb_result сохраняется вместе с алертом и отдаётся в UI
- In-memory хранение для MVP (не требует БД)
- Интеграция: POST /api/alerts/generate → генератор → ingest → обогащение → ответ

## Done When

- [ ] `POST /api/alerts/ingest` с Alert принимает, обогащает kb_result и возвращает полный объект
- [ ] `GET /api/alerts` возвращает только firing алерты с kb_result
- [ ] Повторный `POST /api/alerts/ingest` с тем же alert_id обновляет статус
- [ ] `PUT /api/alerts/{id}/resolve` меняет статус на resolved
- [ ] `POST /api/alerts/generate` возвращает алерт, уже содержащий kb_result