from __future__ import annotations

import logging
import os

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from app.mbot.router.v1 import router as v1_router  # noqa: E402 — after load_dotenv

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)
logger = logging.getLogger("medibot")

_TAGS = [
    {
        "name": "infra",
        "description": "Health and readiness probes.",
    },
    {
        "name": "auth",
        "description": (
            "Obtain a **Bearer JWT** via `/login`, then click the **Authorize** button "
            "at the top of this page and paste the token to unlock protected endpoints."
        ),
    },
    {
        "name": "chat",
        "description": (
            "RAG-powered Q&A for MediAssist staff. "
            "Factual questions are answered from role-scoped document collections (vector RAG). "
            "Analytical/aggregation questions (count, total, average …) are routed to "
            "the SQL chain for users with the `billing_executive`, `technician`, or `admin` role."
        ),
    },
]

app = FastAPI(
    title="MediBot API",
    version="0.1.0",
    description=(
        "**MediBot** is the internal AI knowledge assistant for MediAssist Health Network.\n\n"
        "Access is role-scoped via JWT Bearer tokens. Each role sees only the document "
        "collections it is authorised for — enforced at the Qdrant retrieval layer.\n\n"
        "### Roles\n"
        "| Role | Collections |\n"
        "|---|---|\n"
        "| `doctor` | general, clinical, nursing |\n"
        "| `nurse` | general, nursing |\n"
        "| `billing_executive` | general, billing |\n"
        "| `technician` | general, equipment |\n"
        "| `admin` | all collections |\n\n"
        "### Quick start\n"
        "1. Call `POST /api/v1/auth/login` with your credentials.\n"
        "2. Copy the `access_token` from the response.\n"
        "3. Click **Authorize** above, paste the token, and click **Authorize**.\n"
        "4. All protected endpoints will now use your token automatically."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=_TAGS,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(v1_router, prefix="/api/v1")


@app.on_event("startup")
def on_startup():
    logger.info("=" * 60)
    logger.info("MediBot API  v0.1.0  starting up")
    logger.info("=" * 60)

    # One-time document ingestion — only when AUTO_INGEST=true
    if os.getenv("AUTO_INGEST", "false").lower() == "true":
        logger.info("AUTO_INGEST=true — running document ingestion pipeline ...")
        try:
            from app.mbot.rag.ingest import initialize
            initialize()
            logger.info("Ingestion complete.")
        except Exception:
            logger.exception("Ingestion failed — server will start without indexed documents")
    else:
        logger.info("Skipping ingest (set AUTO_INGEST=true to index documents on startup)")

    # Warm up cached singletons so the first request is not slow
    logger.info("Warming up vectorstore and LLM connections ...")
    try:
        from app.mbot.rag.retriveval import _get_llm, _get_vectorstore_client
        _get_vectorstore_client()
        _get_llm()
        logger.info("Singletons ready.")
    except Exception as exc:
        logger.warning("Could not warm up singletons: %s", exc)
        logger.warning("Chat endpoints will initialise lazily on first request.")

    logger.info("MediBot API is ready — http://localhost:%s", os.getenv("PORT", "8000"))
    logger.info("Interactive docs  → http://localhost:%s/docs", os.getenv("PORT", "8000"))


@app.on_event("shutdown")
def on_shutdown():
    logger.info("MediBot API shutting down. Goodbye.")


@app.get(
    "/health",
    tags=["infra"],
    summary="Liveness probe",
    description="Returns `200 OK` when the API process is running. No auth required.",
    response_description="Service status",
)
def health():
    return {"status": "ok", "service": "MediBot API", "version": "0.1.0"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
        reload=os.getenv("APP_ENV", "development") == "development",
        log_level=os.getenv("LOG_LEVEL", "info").lower(),
    )
