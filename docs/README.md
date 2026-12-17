# Enterprise AI Playground — Documentation

Welcome to the **Enterprise AI Playground** documentation. This is a hands-on learning repository built progressively to understand and implement production-style AI backend patterns in Python: FastAPI APIs, Google Gemini text generation & structured extraction, vector embeddings, semantic similarity, PostgreSQL + `pgvector` storage, token-based chunking, and Retrieval-Augmented Generation (RAG).

---

## Documentation Index

| Document | Purpose |
| :--- | :--- |
| **[Architecture & Design](./architecture.md)** | Layered backend structure (`routes` -> `schemas` -> `services` -> `repositories` -> `models`), database ER diagram, configuration, logging, and error handling. |
| **[Learning Phases & Topics](./learning-phases.md)** | Chronological phase-by-phase breakdown of what was learned and built (Phases 1–5), key engineering lessons, and what comes next. |
| **[RAG Pipeline & Diagrams](./rag-pipeline.md)** | Visual Mermaid diagrams and step-by-step walkthrough of document ingestion, token chunking, batch embedding, vector search, and RAG readiness. |
| **[API & Scripts Reference](./api-reference.md)** | All FastAPI endpoints with request/response shapes, plus standalone exploration and verification scripts (`test_*.py`, `create_tables.py`). |

---

## Quickstart

### 1. Environment & Dependencies

Use the project virtual environment (`.venv`):

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Configure `.env` (already ignored by `.gitignore`):

```env
GEMINI_API_KEY="your-gemini-api-key"
GEMINI_MODEL="gemini-2.5-flash"
GEMINI_EMBEDDING_MODEL="gemini-embedding-2"
GEMINI_EMBEDDING_DIMENSIONS=1536
DATABASE_URL="postgresql+asyncpg://postgres:local_dev_password@localhost:5432/enterprise_ai"
```

### 2. Start PostgreSQL (`pgvector`) & Create Tables

```powershell
docker compose up -d
.\.venv\Scripts\python.exe test_db_connection.py
.\.venv\Scripts\python.exe create_tables.py
```

### 3. Run the API Server

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Interactive Swagger docs are available at `http://localhost:8000/docs`.

---

## Repository Map

```text
Enterprise-playground/
├── app/
│   ├── main.py                                   # FastAPI app, logging config, router mounting
│   ├── api/routes/
│   │   ├── ai/ai.py                              # /api/ai/* endpoints (generate, extract-invoice)
│   │   ├── documents/document.py                 # /api/documents/* endpoints (create, search, ingest, chunks/search)
│   │   └── users/users.py                        # /api/users/* starter validation endpoint
│   ├── core/
│   │   └── config.py                             # Loads .env and validates required settings
│   ├── db/
│   │   ├── base.py                               # SQLAlchemy DeclarativeBase
│   │   ├── database.py                           # Async engine & AsyncSessionLocal factory
│   │   └── dependencies.py                       # FastAPI get_db async session dependency
│   ├── models/
│   │   ├── __init__.py                           # Exports Document & DocumentChunk
│   │   ├── document.py                           # documents table (Vector 1536)
│   │   └── document_chunk.py                     # document_chunks table (FK + Vector 1536)
│   ├── repositories/
│   │   ├── document_repository.py                # Document persistence & cosine-distance search
│   │   └── document_chunk_repository.py          # Chunk batch insert & chunk cosine-distance search
│   ├── schemas/
│   │   ├── ai/ai.py                              # GenerateRequest, GenerateResponse, TokenUsage
│   │   ├── documents/document.py                 # Document & chunk request/response schemas
│   │   ├── invoice/invoice.py                    # InvoiceExtractionRequest, InvoiceExtraction
│   │   └── users/user.py                         # UserCreate schema
│   └── services/
│       ├── ai/ai_service.py                      # Gemini text generation & structured invoice extraction
│       ├── documents/
│       │   ├── document_service.py               # Document save & full-doc semantic search
│       │   ├── chunking_service.py               # LocalTokenizer token counting & chunk splitting
│       │   ├── chunk_ingestion_service.py        # Chunking + batch embedding + DB storage
│       │   └── chunk_search_service.py           # Query embedding + chunk similarity retrieval
│       └── embedding_services/
│           ├── embedding_service.py              # Single & concurrent Gemini embedding generation
│           └── similarity_service.py             # Pure Python cosine_similarity math helper
├── docs/                                         # Project & learning documentation (this folder)
├── create_tables.py                              # Creates SQLAlchemy tables in PostgreSQL
├── docker-compose.yml                            # pgvector/pgvector:pg16 local database container
├── pyrightconfig.json                            # Points Pyright/Pylance to .venv
├── requirements.txt                              # Locked Python dependencies
├── test_chunking.py                              # Verifies token-based chunking & token counts
├── test_db_connection.py                         # Verifies async PostgreSQL connectivity
├── test_embeddings.py                            # Verifies single Gemini embedding dimensions
├── test_semantic_search.py                       # In-memory semantic search demo (cosine similarity)
└── test_similarity.py                            # Unit-style check of cosine_similarity math
```
