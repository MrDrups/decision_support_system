"""
Роутер для интеграции с JIRA.
GET  /api/jira/fields — список полей JIRA
POST /api/jira/sync  — синхронизация JIRA → KBArticle
GET  /api/jira/issues — последний результат синхронизации
"""
from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, HTTPException

from backend.app.services.jira_client import JiraClient, JiraConnectionError, JiraClientError
from config.settings import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/jira", tags=["jira"])

# In-memory кэш последней синхронизации
_last_sync_result: list[dict[str, Any]] = []


def _build_client() -> JiraClient:
    """Создаёт JiraClient из текущих глобальных настроек."""
    jira = settings.jira
    return JiraClient(
        url=jira.url,
        username=jira.username,
        api_token=jira.api_token,
        field_mapping=jira.field_mapping.model_dump(),
        jql_query=getattr(jira, "jql_query", ""),
        max_results=getattr(jira, "max_results", 100),
        embedding_fields=getattr(jira, "embedding_fields", None),
    )


@router.get("/fields")
async def get_fields() -> list[dict]:
    """Возвращает список полей JIRA (для настройки field_mapping в UI)."""
    try:
        client = _build_client()
        fields = client.fetch_fields()
        return [
            {
                "id": f["id"],
                "name": f.get("name", f["id"]),
                "custom": f["id"].startswith("customfield_"),
                "schema_type": f.get("schema", {}).get("type", "unknown"),
            }
            for f in fields
        ]
    except JiraConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except JiraClientError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/sync")
async def sync_issues() -> dict:
    """
    Запускает синхронизацию JIRA → KB.
    Возвращает список нормализованных KBArticle.
    """
    global _last_sync_result

    try:
        client = _build_client()
        issues = client.fetch_issues()
        articles = [client.normalize_issue(issue) for issue in issues]

        _last_sync_result = [a.model_dump() for a in articles]

        logger.info("JIRA sync завершён: %d issues → %d articles", len(issues), len(articles))
        return {
            "total": len(articles),
            "articles": _last_sync_result,
        }
    except JiraConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except JiraClientError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/issues")
async def get_last_sync() -> dict:
    """Возвращает результат последней синхронизации."""
    return {
        "total": len(_last_sync_result),
        "articles": _last_sync_result,
    }
