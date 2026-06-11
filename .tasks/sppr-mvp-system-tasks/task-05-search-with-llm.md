# Task 05: Поиск с LLM (RAG — обогащение ответа)

**Type:** Code Modification

## Goal

Реализовать RAG-пайплайн: найти топ-5 релевантных статей в Qdrant, передать их как контекст в Gemma 4 E4B через Ollama, вернуть обогащённый ответ + сами статьи.

## What to Do

1. Создать `backend/app/services/ollama_service.py`:
   - Класс `OllamaService`, инициализируется из `settings.ollama` (host, port, model)
   - HTTP-клиент к Ollama API: `POST http://{host}:{port}/api/generate`
   - Метод `generate(prompt: str, context: str = None, system_prompt: str = None) -> str`:
     - Формирует тело запроса: `{"model": model, "prompt": prompt, "stream": false, "system": system_prompt}`
     - Отправляет запрос
     - Возвращает `response["response"]`
   - Обработка ошибок: таймаут (5 сек), connection refused → raise custom exception

2. Доработать `backend/app/routers/search.py` (логика `use_llm=true`):
   - **Шаг 1**: Поиск в Qdrant через `QdrantService.search(q, limit=5)` (те же top_articles, что и для семантического варианта)
   - **Шаг 2**: Если статей нет — сразу вернуть `{"source": "llm", "top_articles": [], "answer": "База знаний не содержит релевантного ответа"}`
   - **Шаг 3**: Если статьи есть — сформировать промпт:
     - **System prompt**: "Ты — ассистент системы поддержки принятия решений. На основе предоставленного контекста из базы знаний дай развёрнутый ответ с рекомендациями. Используй только информацию из контекста."
     - **Prompt**:
       ```
       Контекст из базы знаний (статьи, отсортированные по релевантности):
       
       Статья 1: {title}
       Симптомы: {symptoms}
       Решение: {resolution}
       Причина: {root_cause}
       
       Статья 2: ...
       ...
       
       Вопрос пользователя: {query}
       
       На основе контекста дай развёрнутый ответ с конкретными рекомендациями.
       ```
   - **Шаг 4**: Отправить в Ollama. Если успешно → `answer = response`
   - **Fallback**: Если Ollama недоступен → `source = "semantic"`, `answer = top_articles[0].resolution`
   - **Ответ**:
     ```json
     {
       "source": "llm",
       "top_articles": [
         {"article_id": "...", "title": "...", "symptoms": "...", "resolution": "...", "root_cause": "...", "alternatives": "...", "tags": [...], "source_key": "...", "score": 0.95}
       ],
       "answer": "Обогащённый ответ LLM..."
     }
     ```

3. Обновить `config/settings.json` → секция `ollama`:
   - `host: str = "localhost"`
   - `port: int = 11434`
   - `model: str = "gemma-4-e4b"`

## Files/Areas

- `backend/app/services/ollama_service.py` — новый
- `backend/app/routers/search.py` — доработать (use_llm=true)
- `config/settings.json` — доработать (ollama секция)

## Key Points

- Ответ ВСЕГДА содержит `top_articles` (максимум 5, прошедших score_threshold) — единая структура для обоих вариантов
- `answer` для LLM-варианта — обогащённый, сгенерированный ответ
- Бесшовный fallback: если Ollama недоступен, система автоматически переключается на семантический режим без потери данных
- Таймаут для Ollama — 5 секунд, чтобы не блокировать API
- Промпт содержит ТОЛЬКО информацию из найденных статей, без внешних данных

## Done When

- [ ] `GET /api/search?q=502+bad+gateway&use_llm=true` возвращает `top_articles` (массив из 5 статей) + обогащённый `answer` от LLM
- [ ] `answer` от LLM содержит развёрнутые рекомендации на основе контекста
- [ ] При недоступности Ollama — бесшовный fallback на семантический режим (`source: "semantic"`)
- [ ] В `top_articles` присутствуют все поля: title, symptoms, resolution, root_cause, alternatives, tags, source_key, score
- [ ] Если в Qdrant нет релевантных статей — `answer: "База знаний не содержит релевантного ответа"`