# Phase-Wise Learning Journey & Topic Explorations

This project was built iteratively as a hands-on learning playground, moving step by step from FastAPI basics to a PostgreSQL-backed RAG retrieval pipeline.

---

## Learning Progression Overview

```mermaid
flowchart LR
    P1["Phase 1: FastAPI & Validation"] --> P2["Phase 2: Gemini LLM & Structured Output"]
    P2 --> P3["Phase 3: Embeddings & Cosine Math"]
    P3 --> P4["Phase 4: PostgreSQL + pgvector"]
    P4 --> P5["Phase 5: Token Chunking & Chunk Retrieval"]
    P5 -.-> P6["Next: Phase 6 — End-to-End RAG Q&A"]
```

---

## Phase 1 — Project Setup, FastAPI Foundations & Validation

- **Git milestone:** `fc6f9a0 initialized enterprise ai playground - project`
- **Topics explored:**
  - Virtual environment isolation (`.venv`) and IDE interpreter resolution ([pyrightconfig.json](../pyrightconfig.json)).
  - Modular FastAPI router composition ([app/main.py](../app/main.py)) with health checks (`/`, `/health`).
  - Input validation with Pydantic `BaseModel` and `Field` constraints ([app/schemas/users/user.py](../app/schemas/users/user.py) -> `UserCreate` with `EmailStr`, string length bounds, and integer range checks).
  - Centralized environment variable loading with `python-dotenv` ([app/core/config.py](../app/core/config.py)).
- **Key lesson learned:** `load_dotenv()` must run before importing modules that initialize SDK clients or read `os.getenv(...)` at import time.

---

## Phase 2 — Gemini Text Generation & Structured Outputs

- **Git milestone:** `fc6f9a0` -> `a1fd917` (and migration from `openai` SDK to `google-genai`)
- **Topics explored:**
  - Async LLM calls with `google.genai.Client` (`client.aio.models.generate_content`) and `system_instruction` ([app/services/ai/ai_service.py](../app/services/ai/ai_service.py)).
  - Token usage accounting (`prompt_token_count`, `candidates_token_count`, `total_token_count`) mapped to [TokenUsage](../app/schemas/ai/ai.py).
  - **Structured Extraction:** Enforcing JSON schema adherence with `response_mime_type="application/json"` and `response_schema=InvoiceExtraction` ([app/schemas/invoice/invoice.py](../app/schemas/invoice/invoice.py)), extracting `invoice_number`, `vendor_name`, `invoice_date`, `total_amount`, `currency`, and `missing_fields` without hallucinating missing values.
  - Separating upstream connectivity errors (`httpx2.RequestError`), Gemini HTTP API errors (`genai_errors.APIError` like `503 UNAVAILABLE`), and backend errors in [app/api/routes/ai/ai.py](../app/api/routes/ai/ai.py).
- **Key lesson learned:** Never swallow exceptions behind a generic `500` without `logger.exception(...)` and `logging.basicConfig(...)`—detailed upstream error codes/statuses are essential to diagnose API quota or overload issues (`429` / `503`).

---

## Phase 3 — Embeddings, Cosine Similarity & In-Memory Semantic Search

- **Git milestone:** `a1fd917 undestanding rag piplines: chunking, embedding, searching, similarities findings`
- **Topics explored:**
  - Converting text to dense numerical vectors via `gemini-embedding-2` ([embedding_service.py](../app/services/embedding_services/embedding_service.py), [test_embeddings.py](../test_embeddings.py)).
  - Implementing cosine similarity from scratch with dot product and Euclidean norms ([similarity_service.py](../app/services/embedding_services/similarity_service.py), [test_similarity.py](../test_similarity.py)):
    $$\text{cosine\_similarity}(A, B) = \frac{A \cdot B}{\|A\| \|B\|}$$
  - In-memory semantic search ([test_semantic_search.py](../test_semantic_search.py)) demonstrating meaning-based retrieval (e.g., querying `"How can I apply for holidays?"` matches documents about `"vacation"` and `"leave"` without keyword overlap).
- **Key lesson learned:** Passing a `list[str]` directly to `gemini-embedding-2`'s `embed_content(contents=...)` combines the list into a single embedding vector instead of returning one vector per string; calling `embed_content` concurrently per text (bounded by `asyncio.Semaphore(10)`) guarantees one distinct vector per input string.

---

## Phase 4 — Persistent Vector Storage with PostgreSQL & `pgvector`

- **Git milestone:** `d8ab97c feat: add document management API with vector embeddings and database support`
- **Topics explored:**
  - Running `pgvector/pgvector:pg16` locally via [docker-compose.yml](../docker-compose.yml).
  - Async SQLAlchemy (`create_async_engine`, `asyncpg`, `AsyncSessionLocal`, `get_db`) and table creation ([create_tables.py](../create_tables.py), [test_db_connection.py](../test_db_connection.py)).
  - Defining vector columns with `pgvector.sqlalchemy.Vector(1536)` in [app/models/document.py](../app/models/document.py).
  - Repository pattern ([document_repository.py](../app/repositories/document_repository.py)) for persisting documents and querying nearest neighbors via `Document.embedding.cosine_distance(query_embedding)` (`similarity = 1 - cosine_distance`).
  - Document endpoints: `POST /api/documents/create` and `POST /api/documents/search`.
- **Key lesson learned:** `gemini-embedding-2` defaults to 3072 dimensions, which fails against a PostgreSQL `vector(1536)` column unless `EmbedContentConfig(output_dimensionality=1536)` is explicitly configured.

---

## Phase 5 — Token-Based Chunking, Chunk Ingestion & Chunk Retrieval (Current)

- **Git milestone:** Latest workspace changes on top of `d8ab97c`
- **Topics explored:**
  - Why whole-document embeddings break down on long documents and why RAG splits text into overlapping token-bounded chunks (`chunk_size=500`, `overlap=80`).
  - Local offline tokenization for Gemini (`LocalTokenizer(model_name="gemini-2.5-flash")` in [chunking_service.py](../app/services/documents/chunking_service.py), tested via [test_chunking.py](../test_chunking.py)).
  - Parent-child relational + vector schema: `documents` (1) -> `document_chunks` (N) with `ON DELETE CASCADE` and `(document_id, chunk_index)` uniqueness ([app/models/document_chunk.py](../app/models/document_chunk.py)).
  - Two-stage document workflow:
    1. `POST /api/documents/{document_id}/ingest` -> splits document content into chunks, batch-embeds them, and stores all chunks in `document_chunks`.
    2. `POST /api/documents/chunks/search` -> embeds a user query and retrieves the top-K matching chunks joined with parent `Document.title`.
- **Key lesson learned:** With `google-genai 3.9.0` and `sentencepiece 0.2.3`, `LocalTokenizer.compute_tokens()` fails because `EncodeAsImmutableProto` is unavailable on `SentencePieceProcessor`, whereas `tokenizer._tokenizer.encode(text)` and `tokenizer._tokenizer.decode(ids)` work reliably and cleanly reconstruct UTF-8 chunks.

---

## Upcoming Phase (Planned Next Step)

- **Phase 6 — End-to-End RAG Question Answering (Not yet implemented):**
  - Combine [chunk_search_service.py](../app/services/documents/chunk_search_service.py) (Retrieval) with [ai_service.py](../app/services/ai/ai_service.py) (Generation) into a `/api/rag/ask` (or `/api/ai/rag`) endpoint that retrieves top-K chunks, builds a grounded prompt with citations, and generates the final answer using Gemini.
