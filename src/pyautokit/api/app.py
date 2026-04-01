"""
pyautokit/api/app.py  —  PyAutoKit REST API
--------------------------------------------
Exposes every automation module over HTTP so the toolkit can be
called from CI/CD pipelines, frontends, or third-party integrations.

Start with:
    pak serve
    # or directly:
    uvicorn pyautokit.api.app:app --reload

Docs available at: http://localhost:8000/docs

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from pyautokit.api.routers import email, health, notion, pdf, social

logger = logging.getLogger(__name__)

# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="PyAutoKit API",
    description=(
        "PyAutoKit — Python automation toolkit. "
        "Email sorting, PDF extraction, social posting, and Notion sync — all over HTTP. "
        "Built by Hassan Saleem."
    ),
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── Middleware ────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Restrict to your domain in production
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    """Attach a unique X-Request-ID and timing header to every response."""
    request_id = str(uuid.uuid4())[:8]
    start      = time.perf_counter()
    response   = await call_next(request)
    elapsed_ms = (time.perf_counter() - start) * 1000
    response.headers["X-Request-ID"]       = request_id
    response.headers["X-Process-Time-Ms"]  = f"{elapsed_ms:.2f}"
    return response


# ── Global exception handler ─────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "type": type(exc).__name__},
    )


# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(health.router,  prefix="/health",       tags=["Health"])
app.include_router(email.router,   prefix="/api/email",    tags=["Email"])
app.include_router(pdf.router,     prefix="/api/pdf",      tags=["PDF"])
app.include_router(social.router,  prefix="/api/social",   tags=["Social"])
app.include_router(notion.router,  prefix="/api/notion",   tags=["Notion"])
