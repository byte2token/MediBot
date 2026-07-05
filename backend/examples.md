# MediBot API — curl Examples

All examples target `http://localhost:8000`. Start the server first:

```bash
cd backend
uvicorn main:app --reload
```

---

## Health Check

```bash
curl -s http://localhost:8000/health | python3 -m json.tool
```

**Expected response:**
```json
{
    "status": "ok",
    "service": "MediBot API",
    "version": "0.1.0"
}
```

---

## Authentication

### Login — all roles

```bash
# Admin
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}' | python3 -m json.tool

# Doctor
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "doctor", "password": "doctor123"}' | python3 -m json.tool

# Nurse
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "nurse", "password": "nurse123"}' | python3 -m json.tool

# Billing executive
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "billing", "password": "billing123"}' | python3 -m json.tool

# Technician
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "technician", "password": "tech123"}' | python3 -m json.tool
```

**Expected response:**
```json
{
    "access_token": "<jwt>",
    "token_type": "bearer",
    "role": "doctor"
}
```

### Login — error cases

```bash
# Wrong password → 401
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "wrong"}'

# Unknown user → 401
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "ghost", "password": "ghost"}'
```

### Capture a token for subsequent requests

```bash
# Save the doctor token to a shell variable
DOCTOR_TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "doctor", "password": "doctor123"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Save the admin token
ADMIN_TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Save the billing token
BILLING_TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "billing", "password": "billing123"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Save the nurse token
NURSE_TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "nurse", "password": "nurse123"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Save the technician token
TECH_TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "technician", "password": "tech123"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
```

---

## /me — Current user info

```bash
# Valid token
curl -s http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer $DOCTOR_TOKEN" | python3 -m json.tool

# No token → 401
curl -s http://localhost:8000/api/v1/auth/me

# Invalid token → 401
curl -s http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer invalid.token.here"
```

**Expected response (valid token):**
```json
{
    "username": "doctor",
    "role": "doctor"
}
```

---

## Collections — RBAC-scoped document access

### Each role's accessible collections

```bash
# Doctor — sees: general, clinical, nursing
curl -s "http://localhost:8000/api/v1/collections/doctor" \
  -H "Authorization: Bearer $DOCTOR_TOKEN" | python3 -m json.tool

# Nurse — sees: general, nursing
curl -s "http://localhost:8000/api/v1/collections/nurse" \
  -H "Authorization: Bearer $NURSE_TOKEN" | python3 -m json.tool

# Billing executive — sees: general, billing
curl -s "http://localhost:8000/api/v1/collections/billing_executive" \
  -H "Authorization: Bearer $BILLING_TOKEN" | python3 -m json.tool

# Technician — sees: general, equipment
curl -s "http://localhost:8000/api/v1/collections/technician" \
  -H "Authorization: Bearer $TECH_TOKEN" | python3 -m json.tool

# Admin — sees all collections for any role
curl -s "http://localhost:8000/api/v1/collections/admin" \
  -H "Authorization: Bearer $ADMIN_TOKEN" | python3 -m json.tool
```

**Expected response (doctor):**
```json
{
    "role": "doctor",
    "collections": ["general", "clinical", "nursing"]
}
```

### Admin queries any role's collections

```bash
# Admin can inspect collections for every role
for ROLE in doctor nurse billing_executive technician admin; do
  echo "--- $ROLE ---"
  curl -s "http://localhost:8000/api/v1/collections/$ROLE" \
    -H "Authorization: Bearer $ADMIN_TOKEN" | python3 -m json.tool
done
```

### RBAC rejection — cross-role access

```bash
# Nurse tries to query doctor's collections → 403
curl -s "http://localhost:8000/api/v1/collections/doctor" \
  -H "Authorization: Bearer $NURSE_TOKEN"

# Billing tries to query clinical collections → 403
curl -s "http://localhost:8000/api/v1/collections/doctor" \
  -H "Authorization: Bearer $BILLING_TOKEN"

# No auth header → 401
curl -s "http://localhost:8000/api/v1/collections/doctor"
```

---

## Chat — RAG-powered Q&A

### Vector RAG path — clinical / document questions

```bash
# Doctor asks a clinical question (RAG path)
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $DOCTOR_TOKEN" \
  -d '{"question": "What is the treatment protocol for hypertension?"}' \
  | python3 -m json.tool

# Nurse asks a nursing procedure question (RAG path)
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $NURSE_TOKEN" \
  -d '{"question": "What are the ICU medication administration steps?"}' \
  | python3 -m json.tool

# Admin asks a general policy question (RAG path)
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"question": "What is the employee leave policy?"}' \
  | python3 -m json.tool
```

**Expected response (RAG route):**
```json
{
    "answer": "According to the treatment protocols ...",
    "sources": [
        {
            "document": "treatment_protocols.pdf",
            "collection": "clinical",
            "section": "Hypertension Management",
            "chunk_type": "text"
        }
    ],
    "route": "rag",
    "role": "doctor"
}
```

### SQL RAG path — analytical / numerical questions

These questions are routed to the SQL chain for billing executives, technicians, and admins when the question contains analytical keywords (count, total, average, how many, etc.).

```bash
# Billing asks an aggregation question → SQL route
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $BILLING_TOKEN" \
  -d '{"question": "What is the total billing amount this month?"}' \
  | python3 -m json.tool

# Admin asks a count question → SQL route
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"question": "How many patients were admitted per department last week?"}' \
  | python3 -m json.tool

# Technician asks an equipment statistic → SQL route
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TECH_TOKEN" \
  -d '{"question": "What is the average maintenance cost per equipment type?"}' \
  | python3 -m json.tool
```

**Expected response (SQL route):**
```json
{
    "answer": "The total billing amount for this month is $1,240,500 across all departments.",
    "sources": [],
    "route": "sql",
    "role": "billing_executive"
}
```

### SQL keyword with non-SQL role stays on RAG

```bash
# Nurse asks "how many steps" — analytical keyword but nurse is NOT in SQL_ALLOWED_ROLES
# → forced to RAG path
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $NURSE_TOKEN" \
  -d '{"question": "How many steps are in the wound care checklist?"}' \
  | python3 -m json.tool
```

### Chat — auth error cases

```bash
# No auth header → 401
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the leave policy?"}'

# Invalid token → 401
curl -s -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer bad.token.here" \
  -d '{"question": "What is the leave policy?"}'
```

---

## Interactive API Docs

FastAPI's built-in Swagger UI is available at:

```
http://localhost:8000/docs
```

ReDoc is at:

```
http://localhost:8000/redoc
```

---

## Environment variables reference

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | — | Required. Groq API key for LLM calls |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Groq model name |
| `JWT_SECRET_KEY` | `change-me-in-production-...` | HS256 signing key |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `480` | Token TTL (8 hours) |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Dense embedding model |
| `EMBEDDING_DEVICE` | `cpu` | `cpu` or `cuda` |
| `SPARSE_MODEL` | `Qdrant/bm25` | BM25 sparse model |
| `QDRANT_MODE` | `local` | `local` or `remote` |
| `QDRANT_LOCAL_PATH` | `data/qdrant_local` | Local Qdrant data path |
| `QDRANT_URL` | `http://localhost:6333` | Remote Qdrant URL |
| `QDRANT_COLLECTION` | `medibot` | Collection name |
| `RETRIEVER_TOP_K` | `5` | Hybrid retrieval candidate count |
| `AUTO_INGEST` | `false` | Run ingestion pipeline on startup |
| `DB_PATH` | `data/db/mediassist.db` | SQLite database path |
| `LOG_LEVEL` | `INFO` | Logging level |

Copy `.env.example` to `.env` and fill in `GROQ_API_KEY` before starting the server.
