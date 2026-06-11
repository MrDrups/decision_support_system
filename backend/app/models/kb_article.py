"""
Модель статьи базы знаний (KBArticle).
Используется как унифицированное представление
для индексации в Qdrant и поиска.
"""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class KBArticle(BaseModel):
    """Статья базы знаний (нормализованная из JIRA или другого источника)."""
    article_id: str = Field(..., description="Уникальный идентификатор статьи")
    source_type: str = Field("jira", description="Тип источника (jira/custom)")
    source_key: str = Field(..., description="Ключ источника (например, PROJ-123)")
    title: str = Field(..., description="Заголовок")
    symptoms: Optional[str] = Field(None, description="Описание проблемы")
    resolution: Optional[str] = Field(None, description="Решение/ответ")
    root_cause: Optional[str] = Field(None, description="Коренная причина")
    alternatives: Optional[str] = Field(None, description="Альтернативы/комментарии")
    tags: list[str] = Field(default_factory=list, description="Метки (components + labels)")
    embedding_text: str = Field("", description="Очищенный текст для эмбеддинга")


class JiraIssueList(BaseModel):
    """Ответ /api/jira/sync — список статей."""
    total: int
    articles: list[KBArticle]
