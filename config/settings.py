"""
Загрузка и валидация конфигурации из config/settings.json.
Поддерживает переопределение через переменные окружения (префикс SPPR_).
"""
import json
import os
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

# Путь к JSON-файлу настроек
_SETTINGS_FILE = Path(__file__).parent / "settings.json"


class QdrantSettings(BaseModel):
    host: str = "localhost"
    port: int = 6333
    collection_name: str = "kb_articles"


class JiraFieldMapping(BaseModel):
    """Маппинг JIRA field ID → KB field name."""
    summary: str = "title"
    description: str = "symptoms"
    resolution: str = "resolution"
    labels: str = "tags"
    components: str = "tags"


class JiraSettings(BaseModel):
    url: str = ""
    username: str = ""
    api_token: str = ""
    jql_query: str = ""
    max_results: int = 100
    embedding_fields: list[str] = ["title", "symptoms", "resolution"]
    field_mapping: JiraFieldMapping = Field(default_factory=JiraFieldMapping)


class OllamaSettings(BaseModel):
    host: str = "localhost"
    port: int = 11434
    model: str = "gemma-4-e4b"

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}"


class EmbeddingModelSettings(BaseModel):
    name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class SearchSettings(BaseModel):
    score_threshold: float = 0.75
    top_k: int = 5


class Settings(BaseModel):
    qdrant: QdrantSettings = Field(default_factory=QdrantSettings)
    jira: JiraSettings = Field(default_factory=JiraSettings)
    ollama: OllamaSettings = Field(default_factory=OllamaSettings)
    embedding_model: EmbeddingModelSettings = Field(default_factory=EmbeddingModelSettings)
    search: SearchSettings = Field(default_factory=SearchSettings)


def _load_from_file() -> dict[str, Any]:
    """Загружает JSON-файл настроек; возвращает пустой dict, если файл отсутствует."""
    if _SETTINGS_FILE.exists():
        with open(_SETTINGS_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def _apply_env_overrides(data: dict[str, Any]) -> dict[str, Any]:
    """
    Переопределяет настройки через переменные окружения.
    Формат: SPPR_<SECTION>_<KEY>=value  (например SPPR_QDRANT_HOST=qdrant)
    """
    env_map = {
        "SPPR_QDRANT_HOST": ("qdrant", "host"),
        "SPPR_QDRANT_PORT": ("qdrant", "port"),
        "SPPR_JIRA_URL": ("jira", "url"),
        "SPPR_JIRA_USERNAME": ("jira", "username"),
        "SPPR_JIRA_API_TOKEN": ("jira", "api_token"),
        "SPPR_OLLAMA_HOST": ("ollama", "host"),
        "SPPR_OLLAMA_PORT": ("ollama", "port"),
        "SPPR_OLLAMA_MODEL": ("ollama", "model"),
    }
    for env_key, (section, field) in env_map.items():
        value = os.environ.get(env_key)
        if value is not None:
            data.setdefault(section, {})[field] = value
    return data


def load_settings() -> Settings:
    """Создаёт и возвращает объект Settings из файла + env-переменных."""
    raw = _load_from_file()
    raw = _apply_env_overrides(raw)
    return Settings(**raw)


def save_settings(settings: Settings) -> None:
    """Сохраняет объект Settings обратно в JSON-файл."""
    with open(_SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings.model_dump(), f, ensure_ascii=False, indent=2)


# Глобальный синглтон — загружается один раз при импорте
settings: Settings = load_settings()
