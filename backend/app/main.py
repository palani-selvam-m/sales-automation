"""FastAPI application entry point."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import configure_logging, get_logger
from app.infrastructure.workers.queue import get_arq_pool
from app.interface.api.v1 import campaigns, exports, leads

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    app.state.arq_pool = await get_arq_pool()
    logger.info("API started (env=%s)", settings.environment)
    try:
        yield
    finally:
        await app.state.arq_pool.aclose()
        logger.info("API shutdown complete")


app = FastAPI(
    title="AI Sales — Lead Generation & Qualification",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS for the React UI (Vite dev server + configurable origins).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(campaigns.router, prefix="/api/v1")
app.include_router(leads.router, prefix="/api/v1")
app.include_router(exports.router, prefix="/api/v1")


@app.get("/health", tags=["health"])
async def health() -> dict:
    return {"status": "ok", "service": "lead-gen", "environment": settings.environment}
