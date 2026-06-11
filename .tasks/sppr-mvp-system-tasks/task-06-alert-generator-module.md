# Task 06: Модуль генерации алертов (3 источника)

**Type:** Code Modification

## Goal

Реализовать генератор симулированных алертов с 3 источниками: OpenSearch Alerts, Zabbix Alerts, Prometheus Alerting. Пользователь может отправить типовой (предустановленный) алерт или написать свой текст. Каждый источник представлен отдельной вкладкой в UI.

## What to Do

1. Создать `backend/app/services/alert_generator.py`:
   - Класс `AlertGenerator`
   - **Типовые шаблоны** для каждого источника (3-5 шт.):

     **OpenSearch Alerts:**
     - `cluster_red` — "Cluster status is RED on {host}. {N} unassigned shards."
     - `high_cpu` — "CPU usage on node {host} is {value}%, threshold 80%."
     - `disk_watermark` — "Disk usage on {host} reached flood-stage watermark (95%)."
     - `search_latency` — "Search latency on {host} is {value}ms, exceeds 500ms."

     **Zabbix Alerts:**
     - `high_memory` — "Memory usage on {host}: {value}% (threshold 90%)."
     - `service_down` — "Service {service} is down on {host}."
     - `disk_io` — "Disk I/O wait on {host} is {value}% (threshold 20%)."
     - `tcp_connections` — "Number of TCP connections on {host}: {value} (threshold 1000)."
     - `ssl_cert_expiry` — "SSL certificate for {domain} expires in {days} days."

     **Prometheus Alerting:**
     - `high_request_rate` — "High request rate on {host}: {value} req/s (threshold 1000)."
     - `instance_down` — "Instance {host} has been down for {minutes} minutes."
     - `latency_high` — "99th percentile latency on {host}: {value}ms (threshold 200ms)."
     - `error_rate` — "Error rate on {host}: {value}% (threshold 5%)."

   - Каждый шаблон содержит:
     - `id`: уникальный ID шаблона
     - `source`: `opensearch | zabbix | prometheus`
     - `title`: название
     - `template`: строка шаблона с плейсхолдерами `{host}`, `{value}` и т.д.
     - `default_params`: значения по умолчанию для плейсхолдеров
     - `severity`: `high | medium | low`
     - `host`: хост по умолчанию

   - Метод `get_templates(source: str = None) -> list[dict]`:
     - Если source передан — фильтр по источнику
     - Иначе — все шаблоны

   - Метод `generate_alert(template_id: str, params: dict = None, custom_text: str = None) -> dict`:
     - Если `custom_text` передан — игнорировать template, вернуть алерт с кастомным текстом
     - Если `template_id` — найти шаблон, подставить params (или default_params)
     - Вернуть нормализованный алерт:
       ```json
       {
         "alert_id": "gen-{source}-{timestamp}",
         "source": "opensearch | zabbix | prometheus",
         "host": "db-server-1",
         "alert_text": "Cluster status is RED on db-server-1...",
         "status": "firing",
         "severity": "high",
         "timestamp": "2025-01-15T10:30:00Z",
         "custom": true/false
       }
       ```

2. Создать `backend/app/routers/alerts.py`:
   - `GET /api/alerts/templates?source=opensearch` — возвращает шаблоны для указанного источника
   - `GET /api/alerts/templates` — возвращает все шаблоны (сгруппированные по source)
   - `POST /api/alerts/generate`:
     - Тело: `{"template_id": "...", "params": {...}}` или `{"custom_text": "...", "source": "...", "host": "...", "severity": "..."}`
     - Генерирует алерт через `AlertGenerator`
     - Отправляет его в модуль агрегации (вызов `AlertAggregator.ingest()` из Task 07)
     - Возвращает созданный алерт

## Files/Areas

- `backend/app/services/alert_generator.py` — новый
- `backend/app/routers/alerts.py` — новый

## Key Points

- Три источника как отдельные логические группы (вкладки в UI), не как отдельные endpoint'ы
- Кастомный алерт: пользователь пишет свой текст, выбирает source, host, severity — всё остальное система заполняет
- После генерации алерт сразу передаётся в агрегатор (Task 07) для обогащения
- Плейсхолдеры в шаблонах позволяют варьировать host, значения, severity

## Done When

- [ ] `GET /api/alerts/templates` возвращает 12+ шаблонов, сгруппированных по 3 источникам
- [ ] `POST /api/alerts/generate` с `template_id` и `params` создаёт и возвращает нормализованный алерт
- [ ] `POST /api/alerts/generate` с `custom_text` создаёт кастомный алерт с указанным текстом
- [ ] Сгенерированный алерт передаётся в модуль агрегации (Task 07)
- [ ] В ответе присутствует поле `custom: true/false` для различия типов алертов