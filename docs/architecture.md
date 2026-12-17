# Architecture & Design Patterns

This project follows a **clean layered FastAPI architecture** that separates HTTP routing, request/response validation, AI & business orchestration, database persistence, and configuration.

---

## Layered Architecture

```mermaid
flowchart TD
    Client["HTTP Client / Swagger UI"] --> Main["app/main.py (FastAPI + Logging)"]

    Main --> UsersRoute["users.py (/api/users)"]
    Main --> AIRoute["ai.py (/api/ai)"]
    Main --> DocsRoute["document.py (/api/documents)"]

    AIRoute --> AISchemas["schemas/ai & schemas/invoice"]
    AIRoute --> AIService["services/ai/ai_service.py"]

    DocsRoute --> DocSchemas["schemas/documents"]
    DocsRoute --> DocService["services/documents/document_service.py"]
    DocsRoute --> IngestService["services/documents/chunk_ingestion_service.py"]
    DocsRoute --> SearchService["services/documents/chunk_search_service.py"]

    DocService --> EmbService["services/embedding_services/embedding_service.py"]
    IngestService --> ChunkService["services/documents/chunking_service.py"]
    IngestService --> EmbService
    SearchService --> EmbService

    DocService --> DocRepo["repositories/document_repository.py"]
    IngestService --> ChunkRepo["repositories/document_chunk_repository.py"]
    SearchService --> ChunkRepo

    DocRepo --> DB["PostgreSQL 16 + pgvector (Async SQLAlchemy / asyncpg)"]
    ChunkRepo --> DB

    AIService --> Gemini["Google Gemini API (google-genai)"]
    EmbService --> Gemini
```

### Responsibility of Each Layer

| Layer | Location | Responsibility |
| :--- | :--- | :--- |
| **Entrypoint** | [app/main.py](../app/main.py) | Configures `logging.basicConfig`, creates the `FastAPI` instance, mounts routers (`/api/users`, `/api/ai`, `/api/documents`), and exposes `/` and `/health`. |
| **Core Config** | [app/core/config.py](../app/core/config.py) | Calls `load_dotenv()` once and validates required env vars (`GEMINI_API_KEY`, `GEMINI_MODEL`, `DATABASE_URL`) plus defaults (`GEMINI_EMBEDDING_MODEL`, `GEMINI_EMBEDDING_DIMENSIONS`). |
| **Routes (API)** | [app/api/routes/](../app/api/routes/) | Parses HTTP payloads via Pydantic, injects `AsyncSession` via `Depends(get_db)`, delegates to services, and maps exceptions to HTTP status codes. |
| **Schemas** | [app/schemas/](../app/schemas/) | Pydantic v2 models enforcing input constraints (`Field(min_length=..., max_length=...)`, `EmailStr`, `ge`/`le`) and response contracts. |
| **Services** | [app/services/](../app/services/) | Pure AI and business logic: Gemini generation, structured extraction, token chunking, embedding generation, and cosine similarity. |
| **Repositories** | [app/repositories/](../app/repositories/) | All SQLAlchemy queries (`INSERT`, `SELECT`, `cosine_distance` ordering, `JOIN`s). Keeps SQL out of services and routes. |
| **Models** | [app/models/](../app/models/) | SQLAlchemy 2.0 ORM definitions (`Document`, `DocumentChunk`) mapped to PostgreSQL + `pgvector` `Vector(1536)` columns. |
| **Database** | [app/db/](../app/db/) | Async engine (`create_async_engine`), session factory (`AsyncSessionLocal`), declarative `Base`, and `get_db()` generator dependency. |

---

## Database Schema

PostgreSQL runs via [docker-compose.yml](../docker-compose.yml) using `pgvector/pgvector:pg16` (`enterprise-ai-db`), and tables are created by [create_tables.py](../create_tables.py).

```mermaid
erDiagram
    DOCUMENTS ||--o{ DOCUMENT_CHUNKS : "has many (CASCADE delete)"

    DOCUMENTS {
        int id PK
        varchar title "max 255, NOT NULL"
        text content "NOT NULL"
        vector embedding "Vector(1536), NOT NULL"
        timestamptz created_at "server_default now()"
    }

    DOCUMENT_CHUNKS {
        int id PK
        int document_id FK "-> documents.id, ON DELETE CASCADE"
        int chunk_index "NOT NULL, unique per document"
        text content "NOT NULL"
        vector embedding "Vector(1536), NOT NULL"
        timestamptz created_at "server_default now()"
    }
```

### Key Schema Details

- **1536-dimension alignment:** Both `documents.embedding` and `document_chunks.embedding` use `Vector(1536)`, matching `GEMINI_EMBEDDING_DIMENSIONS=1536` passed to `gemini-embedding-2` via `types.EmbedContentConfig(output_dimensionality=1536)`.
- **Idempotency / integrity:** `document_chunks` enforces `UniqueConstraint("document_id", "chunk_index", name="uq_document_chunk_index")` and `ondelete="CASCADE"` when a parent document is deleted.

---

## Cross-Cutting Concerns

### Error Handling & Observability

- **Logging:** [app/main.py](../app/main.py) initializes `logging.basicConfig(level=logging.INFO)` before importing routers so module loggers (`app.*`) and `google_genai` / `httpx2` logs appear in `uvicorn` stdout.
- **Structured HTTP error mapping:** Both [ai.py](../app/api/routes/ai/ai.py) (`_handle_ai_call`) and [document.py](../app/api/routes/documents/document.py) (`create_document_endpoint`) distinguish:
  - `httpx2.RequestError` / `TimeoutError` / `ConnectionError` -> `502 Bad Gateway` (connectivity/timeout issue)
  - `google.genai.errors.APIError` -> `502 Bad Gateway` with Gemini `code`, `status`, and `message`
  - `SQLAlchemyError` / unexpected `Exception` -> `500 Internal Server Error` with `await db.rollback()` and full `logger.exception(...)` traceback.

### Tech Stack

| Component | Technology |
| :--- | :--- |
| Web Framework | FastAPI (`0.168.1`) + Uvicorn (`0.57.0`) |
| Validation | Pydantic (`2.14.4`) + `email-validator` |
| LLM & Embeddings | Google GenAI SDK (`google-genai 3.9.0`) — `gemini-2.5-flash` & `gemini-embedding-2` |
| Local Tokenization | `google.genai.local_tokenizer.LocalTokenizer` + `sentencepiece` |
| Database & Vector Store | PostgreSQL 16 (`pgvector/pgvector:pg16`), `SQLAlchemy` (`2.1.10`), `asyncpg` (`0.32.0`), `pgvector` (`0.5.1`) |
| Config | `python-dotenv` (`1.2.4`) |
