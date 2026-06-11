"""
Точка входа FastAPI-приложения СППР.
Запуск: uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
"""
import logging
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Позволяет делать `from config.settings import settings` из любого места
sys.path.insert(0, str(Path(__file__).parent.parent))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="СППР MVP",
    description="Система поддержки принятия решений — MVP",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# CORS — dev-режим, разрешены все origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Роутеры (подключаются по мере реализации)
# ---------------------------------------------------------------------------
# from backend.app.routers import search, kb, alerts, settings_router
# app.include_router(search.router, prefix="/api")
# app.include_router(kb.router, prefix="/api/kb")
# app.include_router(alerts.router, prefix="/api/alerts")
# app.include_router(settings_router.router, prefix="/api/settings")

from backend.app.routers import jira
app.include_router(jira.router)

# ---------------------------------------------------------------------------
# Временный health-check (до реализации полного роутера)
# ---------------------------------------------------------------------------
@app.get("/api/health", tags=["health"])
async def health_check():
    return {"status": "ok", "service": "СППР MVP"}


# ---------------------------------------------------------------------------
# Раздача статического frontend (если папка существует)
# ---------------------------------------------------------------------------
_FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
if _FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(_FRONTEND_DIR), html=True), name="frontend")
    logger.info("Frontend смонтирован из %s", _FRONTEND_DIR)
else:
    logger.warning("Директория frontend/ не найдена — статика не раздаётся")


@app.on_event("startup")
async def on_startup():
    logger.info("СППР MVP запущен. Docs: http://localhost:8000/api/docs")
