# MediBot Backend

FastAPI backend for **MediBot** — the internal AI knowledge assistant for MediAssist Health Network.
Answers staff questions using role-scoped document retrieval (hybrid RAG) and a SQL analytics chain,
both powered by Groq's hosted LLM.

---

## Architecture

```
backend/
├── main.py                        # FastAPI app, CORS, router wiring, startup hooks
├── app/mbot/
│   ├── auth/
│   │   ├── router.py              # POST /auth/login  ·  GET /auth/me
│   │   ├── users.py               # In-memory credential store + passlib verification
│   │   ├── jwt.py                 # Token creation / decoding (python-jose, HS256)
│   │   └── deps.py                # FastAPI dependency: get_current_user (HTTPBearer)
│   ├── rag/
│   │   ├── ingest.py              # Document loading, Docling chunking, Qdrant indexing
│   │   ├── retriveval.py          # Singleton vectorstore + RBAC-filtered retrievers
│   │   ├── langchain.py           # RAG chain builder (stuff + retrieval chain)
│   │   └── pipeline.py            # answer_using_ranking_retrieval / answer_using_sql_rag
│   ├── sql_rag/
│   │   └── sql_chain.py           # NL → SQL → execute → LLM summarise (SQLite)
│   ├── llms/
│   │   └── llmhelper.py           # Shared lru_cache'd ChatGroq singleton
│   └── router/
│       ├── v1.py                  # Aggregates auth + chat routers under /api/v1
│       └── chat.py                # POST /chat  ·  GET /collections/{role}
├── data/
│   ├── mediassist_pdf/            # Source documents (PDF / Markdown) per collection
│   │   ├── general/
│   │   ├── clinical/
│   │   ├── nursing/
│   │   ├── billing/
│   │   └── equipment/
│   ├── qdrant_local/              # Qdrant on-disk vector store (auto-created on ingest)
│   └── db/mediassist.db           # SQLite database for SQL RAG analytics
├── scripts/
│   └── pipeline_validator.py      # End-to-end smoke test for the RAG pipeline
└── tests/
    └── unit/                      # pytest unit tests
```

---

## Key Concepts

### 1. RBAC at the Retrieval Layer

Every document chunk is stored in Qdrant with an `access_roles` metadata field.
When a user asks a question, a Qdrant **metadata filter** is applied so only chunks
the user's role is permitted to see are ever returned — role isolation is enforced
inside the vector database, not after retrieval.

| Role | Accessible Collections |
|---|---|
| `doctor` | general, clinical, nursing |
| `nurse` | general, nursing |
| `billing_executive` | general, billing |
| `technician` | general, equipment |
| `admin` | all collections |

### 2. Hybrid RAG Pipeline

```
User question
    │
    ▼
HuggingFace Embeddings           ← dense vector (all-MiniLM-L6-v2)
    +
FastEmbed BM25 sparse            ← keyword overlap (Qdrant/bm25)
    │
    ▼
Qdrant hybrid search             ← RBAC metadata filter applied here
    │
    ▼
Cross-encoder reranker           ← ms-marco-MiniLM-L-6-v2, top_n=3
    │
    ▼
Groq LLM (llama-3.3-70b)        ← answers ONLY from retrieved context
    │
    ▼
Answer
```

### 3. SQL RAG Chain (analytics queries)

Analytical questions (`count`, `total`, `average`, `how many`, `sum`, `breakdown`, …)
from roles `billing_executive`, `technician`, and `admin` are routed to a separate chain:

```
NL question → LangChain SQL chain → generated SQL → SQLite → raw rows
                                                                │
                                               Groq LLM summarises rows
                                                                │
                                                    Natural language answer
```

### 4. Authentication

- Login returns a **signed JWT** (HS256, 8-hour expiry by default).
- All protected endpoints use `HTTPBearer` — pass the token as `Authorization: Bearer <token>`.
- Interactive Swagger UI at `/docs` has an **Authorize** button for browser-based testing.

---

## Setup

### Prerequisites

- Python 3.12+
- [`uv`](https://github.com/astral-sh/uv) package manager
- A [Groq API key](https://console.groq.com/)

### Install

```bash
cd backend
uv sync --all-groups
```

### Configure

```bash
cp .env.example .env
```

Edit `.env` and fill in the required values:

```env
GROQ_API_KEY=gsk_...          # Required — your Groq API key
GROQ_MODEL=llama-3.3-70b-versatile

# JWT
JWT_SECRET_KEY=change-me-in-production-medibot-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=480

# Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DEVICE=cpu           # or cuda

# Qdrant
QDRANT_MODE=local              # local (default) or remote
QDRANT_LOCAL_PATH=data/qdrant_local
QDRANT_COLLECTION=medibot

# SQL analytics
DB_PATH=data/db/mediassist.db

# Document source
MEDIASSIST_PDF_DIR=data/mediassist_pdf
```

### Add Documents

Place source PDFs or Markdown files into the appropriate collection folders:

```
data/mediassist_pdf/
├── general/          # All roles
├── clinical/         # doctor, admin
├── nursing/          # nurse, doctor, admin
├── billing/          # billing_executive, admin
└── equipment/        # technician, admin
```

### Ingest Documents

Run the server once with `AUTO_INGEST=true` to index all documents into Qdrant:

```bash
AUTO_INGEST=true PYTHONPATH=. uv run python main.py
```

Or trigger ingestion directly:

```bash
PYTHONPATH=. uv run python -c "from app.mbot.rag.ingest import initialize; initialize()"
```

> Ingestion only needs to run when documents are added or changed.
> Subsequent server starts do not re-index unless `AUTO_INGEST=true` is set.

---

## Running

```bash
# Development server (hot reload)
make dev

# Production-style (no reload)
make run
```

The API starts on `http://localhost:8000`.

| URL | Description |
|---|---|
| `http://localhost:8000/docs` | Swagger UI (interactive) |
| `http://localhost:8000/redoc` | ReDoc |
| `http://localhost:8000/health` | Liveness probe |

---

## API Reference

### Auth

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/v1/auth/login` | None | Get a Bearer JWT |
| `GET` | `/api/v1/auth/me` | Bearer | Current user identity |

**Login example:**

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "doctor", "password": "doctor123"}'
```

**Demo credentials:**

| Username | Password | Role |
|---|---|---|
| `doctor` | `doctor123` | doctor |
| `nurse` | `nurse123` | nurse |
| `billing` | `billing123` | billing_executive |
| `technician` | `tech123` | technician |
| `admin` | `admin123` | admin |

### Chat

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/v1/chat` | Bearer | Ask a question |
| `GET` | `/api/v1/collections/{role}` | Bearer | List accessible collections |

**Chat example:**

```bash
TOKEN=<your-token>

curl -X POST http://localhost:8000/api/v1/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the treatment protocol for hypertension?"}'
```

**Response:**

```json
{
  "answer": "...",
  "route": "rag",
  "role": "doctor",
  "sql_result": null
}
```

`route` is `"rag"` for document retrieval answers or `"sql"` for analytics queries.

---

## Development

```bash
make test      # Run pytest
make lint      # ruff check + mypy
make format    # ruff format
make validate  # End-to-end pipeline smoke test
```

---

## Environment Variables Reference

| Variable | Default | Description |
|---|---|---|
| `APP_ENV` | `development` | Environment name |
| `LOG_LEVEL` | `INFO` | Python logging level |
| `HOST` | `0.0.0.0` | Bind address |
| `PORT` | `8000` | Bind port |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Comma-separated allowed origins |
| `GROQ_API_KEY` | — | **Required.** Groq API key |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Groq model ID |
| `LLM_TEMPERATURE` | `0` | Generation temperature |
| `JWT_SECRET_KEY` | `change-me-...` | JWT signing secret — **change in production** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `480` | Token lifetime (8 h) |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Dense embedding model |
| `EMBEDDING_DEVICE` | `cpu` | `cpu` or `cuda` |
| `SPARSE_MODEL` | `Qdrant/bm25` | Sparse embedding model |
| `RERANKER_MODEL` | `cross-encoder/ms-marco-MiniLM-L-6-v2` | Cross-encoder reranker |
| `RERANKER_TOP_N` | `3` | Chunks kept after reranking |
| `RERANKER_FETCH_K` | `10` | Candidates fetched before reranking |
| `RETRIEVER_TOP_K` | `5` | Chunks returned (no reranker) |
| `QDRANT_MODE` | `local` | `local` (disk) or `remote` (server) |
| `QDRANT_LOCAL_PATH` | `data/qdrant_local` | On-disk Qdrant path |
| `QDRANT_URL` | `http://localhost:6333` | Remote Qdrant URL |
| `QDRANT_API_KEY` | — | Remote Qdrant API key |
| `QDRANT_COLLECTION` | `medibot` | Collection name |
| `CHUNK_MAX_TOKENS` | `512` | Max tokens per chunk |
| `MEDIASSIST_PDF_DIR` | `data/mediassist_pdf` | Source document root |
| `AUTO_INGEST` | `false` | Re-index documents on startup |
| `DB_PATH` | `data/db/mediassist.db` | SQLite database path |
