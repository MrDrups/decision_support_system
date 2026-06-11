# Task 04: Поиск без LLM (семантический поиск)

**Type:** Code Modification

## Goal

Реализовать семантический поиск по Qdrant — вариант ответа без LLM. Запрос эмбеддируется той же моделью, ищутся ближайшие соседи, возвращаются статьи с оценкой релевантности.

## What to Do

1. Доработать `backend/app/services/qdrant_service.py`:
   - Добавить метод `search(query_text: str, limit: int = 5, score_threshold: float = None) -> list[dict]`:
     - Вычислить эмбеддинг для `query_text` через `EmbeddingService.embed()`
     - Выполнить `query_points()` в Qdrant с:
       - `limit = limit`
       - `score_threshold = score_threshold` (если не передан — из настроек)
       - `with_payload = True`
     - Вернуть список: `{"article_id": ..., "title": ..., "symptoms": ..., "resolution": ..., "root_cause": ..., "alternatives": ..., "tags": ..., "score": ...}`
   - Значение `score_threshold` по умолчанию из `config/settings.json` → `qdrant.score_threshold` (0.75)

2. Создать `backend/app/routers/search.py`:
   - `GET /api/search`:
     - **Параметры**:
       - `q: str` — текст запроса (обязательный)
       - `limit: int = 5` — количество результатов
       - `use_llm: bool = False` — false = семантический поиск (этот task)
     - **Логика при `use_llm=false`**:
       - Вызвать `QdrantService.search(q, limit)`
       - Если результатов нет или все score ниже порога — `{"results": [], "source": "semantic", "message": "База знаний не содержит релевантного ответа"}`
       - Иначе — `{"results": [...], "source": "semantic"}`
     - **Ошибки**: недоступность Qdrant → `{"results": [], "source": "semantic", "message": "Поиск временно недоступен"}`

3. Добавить в `config/settings.json` → `qdrant.score_threshold: float = 0.75`

## Files/Areas

- `backend/app/services/qdrant_service.py` — доработать (добавить search)
- `backend/app/routers/search.py` — новый
- `config/settings.json` — доработать (добавить score_threshold)

## Key Points

- Единый эндпоинт `/api/search` для обоих вариантов (без LLM / с LLM), различие по параметру `use_llm`
- Результаты содержат `score` — косинусная близость (0..1)
- Если score ниже порога — возвращать пустой массив с сообщением, а не результат с низкой релевантностью
- При недоступности Qdrant — не падать, а возвращать сообщение о временной недоступности

## Done When

- [ ] `GET /api/search?q=высокая+задержка+диска&limit=3&use_llm=false` возвращает топ-3 статьи со score
- [ ] Каждый результат содержит поля: article_id, title, resolution, score
- [ ] При score ниже порога возвращается пустой results с сообщением
- [ ] При недоступности Qdrant возвращается `{"message": "Поиск временно недоступен"}`
- [ ] В ответе присутствует `"source": "semantic"`