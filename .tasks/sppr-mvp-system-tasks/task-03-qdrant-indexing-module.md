# Task 03: Модуль индексации в Qdrant

**Type:** Code Modification

## Goal

Создать эмбеддинги статей базы знаний и проиндексировать их в локальном Qdrant для семантического поиска.

## What to Do

1. Создать `backend/app/services/embedding_service.py`:
   - Загрузить sentence-transformers модель (из `settings.embedding_model.name`)
   - По умолчанию: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384-мерные эмбеддинги)
   - Класс `EmbeddingService` с синглтон-паттерном (модель загружается один раз)
   - Метод `embed(text: str) -> list[float]`:
     - Принимает один текст
     - Возвращает список float размерности 384
   - Метод `embed_batch(texts: list[str]) -> list[list[float]]`:
     - Batch-обработка для производительности

2. Создать `backend/app/services/qdrant_service.py`:
   - Подключение к Qdrant по `settings.qdrant.host` и `settings.qdrant.port`
   - Класс `QdrantService`
   - Метод `ensure_collection()`:
     - Проверяет существование коллекции `knowledge_base`
     - Если нет — создаёт с:
       - Размерность вектора = 384
       - Distance = `Cosine`
       - Использовать `HNSW` конфиг по умолчанию
   - Метод `index_article(article: KBArticle) -> bool`:
     - Вычислить эмбеддинг через `EmbeddingService.embed(article.embedding_text)`
     - Upsert точки с `article_id` как идентификатор
     - Payload: все поля KBArticle кроме embedding_text
   - Метод `index_articles(articles: list[KBArticle]) -> int`:
     - Batch-индексация через `upsert` с несколькими точками сразу
     - Возвращает количество проиндексированных
   - Метод `delete_article(article_id: str) -> bool`:
     - Удаляет точку по ID

3. Создать `backend/app/routers/kb.py`:
   - `POST /api/kb/index`:
     - Принимает список KBArticle в теле
     - Индексирует в Qdrant
     - Возвращает `{"indexed": count}`
   - `GET /api/kb/collection`:
     - Возвращает информацию о коллекции (количество точек, размерность, статус)
   - `DELETE /api/kb/article/{article_id}`:
     - Удаляет статью из индекса

4. Интеграция с Task 02: при выполнении `POST /api/jira/sync` после нормализации автоматически вызывать индексацию

## Files/Areas

- `backend/app/services/embedding_service.py` — новый
- `backend/app/services/qdrant_service.py` — новый
- `backend/app/routers/kb.py` — новый
- `backend/app/routers/jira.py` — доработать (вызов индексации после sync)

## Key Points

- Модель эмбеддингов загружается лениво (lazy loading) — при первом вызове, а не при старте приложения
- Qdrant collection создаётся автоматически при старте сервиса
- Payload хранит все поля статьи (кроме embedding_text) — они вернутся при поиске
- Размерность вектора должна соответствовать выбранной модели (384 для MiniLM)

## Done When

- [ ] Qdrant коллекция `knowledge_base` создаётся автоматически при старте приложения
- [ ] `POST /api/kb/index` с массивом статей возвращает `{"indexed": N}`
- [ ] Точки в Qdrant содержат payload с полями статьи (title, symptoms, resolution, tags и т.д.)
- [ ] `DELETE /api/kb/article/{id}` удаляет точку
- [ ] `GET /api/kb/collection` показывает корректное количество точек
- [ ] `POST /api/jira/sync` автоматически индексирует полученные статьи