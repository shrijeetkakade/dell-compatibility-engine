# ═══════════════════════════════════════════════════════════
# Dell Compatibility Engine — FastAPI Application Entry
# ═══════════════════════════════════════════════════════════

from __future__ import annotations

from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.neo4j_client import close_neo4j
from app.core.redis_client import close_redis
from app.core.qdrant_client import close_qdrant

logger = structlog.get_logger()
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown."""
    logger.info("starting_application", environment=settings.environment, version=settings.app_version)
    yield
    logger.info("shutting_down_application")
    await close_neo4j()
    await close_redis()
    await close_qdrant()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered enterprise compatibility intelligence platform",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# ─── CORS ─────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routes ──────────────────────────────────────────────
from app.api.routes.auth import router as auth_router
from app.api.routes.devices import router as devices_router
from app.api.routes.documents import router as documents_router
from app.api.routes.compliance import router as compliance_router
from app.api.routes.graph import router as graph_router

app.include_router(auth_router, prefix=settings.api_prefix)
app.include_router(devices_router, prefix=settings.api_prefix)
app.include_router(documents_router, prefix=settings.api_prefix)
app.include_router(compliance_router, prefix=settings.api_prefix)
app.include_router(graph_router, prefix=settings.api_prefix)

from app.api.routes.extract import router as extract_router
from app.api.routes.engine import router as engine_router
from app.api.routes.chat import router as chat_router

app.include_router(extract_router, prefix=settings.api_prefix)
app.include_router(engine_router, prefix=settings.api_prefix)
app.include_router(chat_router, prefix=settings.api_prefix)


# ─── Health ──────────────────────────────────────────────
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "version": settings.app_version,
        "environment": settings.environment,
    }


@app.get("/api/v1/dashboard")
async def get_dashboard():
    """Dashboard KPIs — returns mock data for frontend development."""
    from datetime import datetime, timezone
    return {
        "kpis": {
            "total_devices": 2847,
            "compliant_devices": 2341,
            "non_compliant_devices": 312,
            "compliance_percentage": 82.2,
            "total_violations": 487,
            "critical_violations": 23,
            "high_violations": 89,
            "total_rules": 1247,
            "active_rules": 1183,
            "documents_processed": 156,
            "risk_score": 34.7,
            "trend_data": [],
        },
        "recent_violations": [],
        "compliance_by_family": [],
        "severity_distribution": {"critical": 23, "high": 89, "medium": 198, "low": 177},
        "agent_activity": [],
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
