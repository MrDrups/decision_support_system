"""
Клиент для работы с JIRA REST API.
Реализует получение полей, задач, комментариев и нормализацию в KBArticle.
"""
from __future__ import annotations

import json
import logging
import re
from typing import Any, Optional

import httpx

from backend.app.models.kb_article import KBArticle

logger = logging.getLogger(__name__)

# Константы очистки текста
_EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
_PHONE_PATTERN = re.compile(r"\+?7[-\s]?\(?\d{3}\)?[-\s]?\d{3}[-\s]?\d{2}[-\s]?\d{2}")
_SNILS_PATTERN = re.compile(r"\d{3}[-\s]?\d{3}[-\s]?\d{3}[-\s]?\d{2}")
_INN_PATTERN = re.compile(r"\d{12}|\d{10}")
_PASSPORT_PATTERN = re.compile(r"\d{4}\s?\d{6}")
_SYSTEM_FOOTER = re.compile(
    r"(---+\n?.+This message was sent by|"
    r"━━━━━━━━━━━━|"
    r"С уважением|"
    r"Best regards|"
    r"Sent from).*",
    re.DOTALL | re.IGNORECASE,
)
_ASSIGNEE_SIG = re.compile(
    r"(Assignee|Исполнитель):\s*.+"
)


class JiraClientError(Exception):
    """Базовое исключение для ошибок JIRA клиента."""


class JiraConnectionError(JiraClientError):
    """Ошибка подключения к JIRA."""


class JiraClient:
    """Клиент для взаимодействия с JIRA REST API."""

    def __init__(
        self,
        url: str,
        username: str,
        api_token: str,
        field_mapping: dict[str, str],
        jql_query: str = "",
        max_results: int = 100,
        embedding_fields: list[str] | None = None,
        timeout: int = 30,
    ) -> None:
        if not url:
            raise JiraClientError("JIRA URL не указан")

        self._base_url = url.rstrip("/")
        self._auth = (username, api_token)
        self._field_mapping = field_mapping
        self._jql_query = jql_query
        self._max_results = max_results
        self._embedding_fields = embedding_fields or ["title", "symptoms", "resolution"]
        self._timeout = timeout

        # reverse mapping: KB field → JIRA field
        self._kb_to_jira: dict[str, str] = {}
        for jira_field, kb_field in field_mapping.items():
            self._kb_to_jira[kb_field] = jira_field

    # ------------------------------------------------------------------
    # HTTP helpers
    # ------------------------------------------------------------------
    def _request(self, method: str, path: str, **kwargs) -> Any:
        url = f"{self._base_url}{path}"
        kwargs.setdefault("timeout", self._timeout)
        kwargs.setdefault("headers", {"Accept": "application/json"})

        try:
            with httpx.Client(auth=self._auth) as client:
                response = client.request(method, url, **kwargs)
                response.raise_for_status()
                return response.json()
        except httpx.ConnectError as exc:
            raise JiraConnectionError(f"Не удалось подключиться к JIRA: {exc}") from exc
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 401:
                raise JiraConnectionError("Неверные credentials JIRA") from exc
            if exc.response.status_code == 403:
                raise JiraConnectionError("Нет доступа к JIRA") from exc
            raise JiraConnectionError(
                f"JIRA HTTP {exc.response.status_code}: {exc.response.text[:200]}"
            ) from exc
        except httpx.TimeoutException as exc:
            raise JiraConnectionError(f"Таймаут подключения к JIRA: {exc}") from exc

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def fetch_fields(self) -> list[dict]:
        """Возвращает список всех полей JIRA."""
        return self._request("GET", "/rest/api/3/field")

    def fetch_issues(self, jql: str | None = None, max_results: int | None = None) -> list[dict]:
        """Получает задачи по JQL через /rest/api/3/search."""
        query = jql or self._jql_query
        params = {
            "jql": query,
            "maxResults": max_results or self._max_results,
            "fields": ["*all"],
        }
        data = self._request("POST", "/rest/api/3/search", json=params)
        return data.get("issues", [])

    def fetch_comments(self, issue_key: str) -> list[str]:
        """Получает комментарии к задаче."""
        data = self._request("GET", f"/rest/api/3/issue/{issue_key}/comment")
        comments = []
        for comment in data.get("comments", []):
            body = comment.get("body", "")
            if isinstance(body, dict):
                # Atlassian Document Format (ADF)
                body = self._adf_to_text(body)
            comments.append(body)
        return comments

    # ------------------------------------------------------------------
    # Normalisation
    # ------------------------------------------------------------------
    def normalize_issue(self, issue: dict) -> KBArticle:
        """Преобразует сырой issue из JIRA в KBArticle."""
        fields = issue.get("fields", {})
        key = issue.get("key", "")

        # 1. Извлечение полей по field_mapping
        article_data: dict[str, Any] = {
            "article_id": key,
            "source_type": "jira",
            "source_key": key,
            "tags": [],
        }

        # Маппинг JIRA → KB
        for jira_field, kb_field in self._field_mapping.items():
            value = self._get_field_value(fields, jira_field)
            if value is None:
                continue
            if kb_field in ("title", "symptoms", "resolution", "root_cause"):
                article_data[kb_field] = self._clean_text(str(value))
            elif kb_field == "tags":
                article_data["tags"] = self._extract_tags(fields)

        # 2. Комментарии → alternatives
        try:
            comments = self.fetch_comments(key)
            if comments:
                cleaned_comments = [self._clean_text(c) for c in comments]
                article_data["alternatives"] = "\n\n".join(
                    c for c in cleaned_comments if c
                )
        except JiraClientError:
            logger.warning("Не удалось получить комментарии для %s", key)

        # 3. Формирование embedding_text
        embedding_parts = []
        for kb_field in self._embedding_fields:
            val = article_data.get(kb_field)
            if val:
                if isinstance(val, list):
                    val = " ".join(val)
                embedding_parts.append(str(val))
        article_data["embedding_text"] = "\n".join(embedding_parts)

        return KBArticle(**article_data)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _get_field_value(fields: dict, field_name: str) -> Any:
        """Извлекает значение поля, поддерживает вложенные пути через точку."""
        parts = field_name.split(".")
        value = fields
        for part in parts:
            if isinstance(value, dict):
                value = value.get(part)
            else:
                return None
        return value

    @staticmethod
    def _extract_tags(fields: dict) -> list[str]:
        """Собирает tags из components[i].name + labels."""
        tags: list[str] = []

        # Компоненты
        components = fields.get("components") or []
        for c in components:
            name = c.get("name", "")
            if name:
                tags.append(name.lower().replace(" ", "-"))

        # Метки
        labels = fields.get("labels") or []
        tags.extend(str(l).lower().replace(" ", "-") for l in labels)

        return tags

    @staticmethod
    def _clean_text(text: str) -> str:
        """Очищает текст от ПДн, email, подписей и системного мусора."""
        text = _EMAIL_PATTERN.sub("[email]", text)
        text = _PHONE_PATTERN.sub("[phone]", text)
        text = _SNILS_PATTERN.sub("[snils]", text)
        text = _INN_PATTERN.sub("[inn]", text)
        text = _PASSPORT_PATTERN.sub("[passport]", text)
        text = _SYSTEM_FOOTER.sub("", text)
        text = _ASSIGNEE_SIG.sub("", text)

        # Удаление пустых строк в начале/конце
        text = "\n".join(line.rstrip() for line in text.splitlines())
        return text.strip()

    @staticmethod
    def _adf_to_text(adf: dict) -> str:
        """Конвертирует Atlassian Document Format в простой текст."""
        texts: list[str] = []

        def _walk(node):
            if isinstance(node, dict):
                if node.get("type") == "text":
                    texts.append(node.get("text", ""))
                for child in node.get("content", []):
                    _walk(child)

        _walk(adf)
        return " ".join(texts)
