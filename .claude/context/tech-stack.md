# Tech Stack

## Backend

### Language & Runtime
| | |
|---|---|
| Language | Python 3.12 |
| Package manager | `uv` |
| Entry point | `main.py` → `uvicorn` ASGI server |

### Web Framework
| Library | Version | Role |
|---|---|---|
| FastAPI | `>=0.115` | REST API framework, auto OpenAPI/Swagger docs |
| Uvicorn | `>=0.30` | ASGI server (dev: `--reload`, prod: direct) |
| Pydantic v2 | `>=2.9` | Request/response validation and serialisation |
| pydantic-settings | `>=2.5` | `.env`-driven settings |

### AI / LLM
| Library | Version | Role |
|---|---|---|
| LangChain | `>=0.3` | Chain orchestration (retrieval, stuff, SQL) |
| langchain-groq | `>=1.1.3` | Groq LLM client (`ChatGroq`) |
| langchain-huggingface | `>=1.2.2` | Dense embeddings (`HuggingFaceEmbeddings`) |
| langchain-qdrant | `>=0.2` | Qdrant vectorstore integration |
| langchain-community | `>=0.3` | `SQLDatabase`, `CrossEncoderReranker`, utilities |
| langchain-classic | — | `create_retrieval_chain`, `create_stuff_documents_chain`, `create_sql_query_chain` |

### Models
| Purpose | Model |
|---|---|
| LLM (generation) | `llama-3.3-70b-versatile` via Groq |
| Dense embeddings | `sentence-transformers/all-MiniLM-L6-v2` |
| Sparse embeddings | `Qdrant/bm25` (FastEmbed) |
| Cross-encoder reranker | `cross-encoder/ms-marco-MiniLM-L-6-v2` |

### RAG & Document Processing
| Library | Version | Role |
|---|---|---|
| Docling | `>=2.0` | PDF parsing + hierarchical chunking (`HybridChunker`) |
| docling-core | — | `HuggingFaceTokenizer` for token-aware splitting |
| sentence-transformers | `>=3.0` | Local embedding model runtime |
| fastembed | `>=0.4` | BM25 sparse vectors (`FastEmbedSparse`) |

### Vector Store
| Library | Version | Role |
|---|---|---|
| Qdrant client | `>=1.11` | Vector DB (local disk or remote server) |
| langchain-qdrant | `>=0.2` | Hybrid retrieval (`RetrievalMode.HYBRID`) |

### Database (SQL RAG)
| | |
|---|---|
| Database | SQLite (`data/db/mediassist.db`) |
| ORM / Query | SQLAlchemy `>=2.0`, LangChain `create_sql_query_chain` |
| Migrations | Alembic `>=1.13` |

### Authentication
| Library | Version | Role |
|---|---|---|
| python-jose | `>=3.5.0` | JWT creation and decoding (HS256) |
| passlib | `>=1.7.4` | Password hashing (`sha256_crypt`) |
| bcrypt | `>=5.0.0` | passlib backend |

### Dev & Quality
| Tool | Version | Role |
|---|---|---|
| pytest | `>=8.0` | Unit and integration tests |
| pytest-cov | `>=5.0` | Coverage reporting |
| httpx | `>=0.27` | Async test client for FastAPI |
| ruff | `>=0.6` | Linting + formatting |
| mypy | `>=1.10` | Static type checking |

---

## Frontend

### Language & Build
| | |
|---|---|
| Language | TypeScript `^5.6.3` (strict mode) |
| Build tool | Vite `^5.4.9` |
| Dev server | Vite dev server on port 5173, proxy `/api` → `http://localhost:8000` |

### UI Framework
| Library | Version | Role |
|---|---|---|
| React | `^18.3.1` | UI library (concurrent mode, Strict mode) |
| react-dom | `^18.3.1` | DOM renderer |
| react-router-dom | `^6.27.0` | Client-side routing, `ProtectedRoute` pattern |

### Styling
| Library | Version | Role |
|---|---|---|
| Tailwind CSS | `^3.4.14` | Utility-first CSS |
| PostCSS + Autoprefixer | `^8.4.47` / `^10.4.20` | CSS processing |
| clsx | `^2.1.1` | Conditional class merging |
| tailwind-merge | `^2.5.3` | Conflict-safe Tailwind class merging |
| lucide-react | `^0.453.0` | Icon library |

### State & Data Fetching
| Library | Version | Role |
|---|---|---|
| Zustand | `^5.0.1` | Global client state (auth token, theme) with `persist` middleware |
| @tanstack/react-query | `^5.59.0` | Server state, caching, and mutations |
| axios | `^1.7.7` | HTTP client with request/response interceptors (auth header injection, 401 redirect) |

### Forms & Validation
| Library | Version | Role |
|---|---|---|
| react-hook-form | `^7.80.0` | Performant form state management |
| zod | `^4.4.3` | Schema validation |
| @hookform/resolvers | `^5.4.0` | Bridge between react-hook-form and zod |

### Testing
| Library | Version | Role |
|---|---|---|
| Vitest | `^4.1.9` | Unit test runner (Vite-native) |
| @vitest/ui | `^4.1.9` | Vitest browser UI |
| @testing-library/react | `^16.3.2` | Component testing utilities |
| @testing-library/jest-dom | `^6.9.1` | Custom DOM matchers |
| @testing-library/user-event | `^14.6.1` | User interaction simulation |
| msw | `^2.14.6` | API mocking (Mock Service Worker) |
| jsdom | `^29.1.1` | DOM environment for unit tests |
| @playwright/test | `^1.61.1` | End-to-end tests (`e2e/`) |

### Code Quality
| Tool | Version | Role |
|---|---|---|
| ESLint | `^9.13.0` | Linting |
| @typescript-eslint | `^8.11.0` | TypeScript-aware ESLint rules |
| eslint-plugin-react-hooks | `^5.0.0` | Hooks rules enforcement |
| eslint-plugin-react-refresh | `^0.4.13` | HMR compatibility checks |

---

## Infrastructure

| Concern | Choice |
|---|---|
| Vector store | Qdrant (local disk by default; switchable to remote via `QDRANT_MODE=remote`) |
| SQL store | SQLite (dev/demo); swap `DATABASE_URL` for PostgreSQL in production |
| LLM hosting | Groq (hosted inference, no GPU required) |
| Embedding inference | Local CPU (HuggingFace) — set `EMBEDDING_DEVICE=cuda` for GPU |
| Frontend–backend communication | Vite dev proxy in development; reverse proxy (nginx / cloud LB) in production |
