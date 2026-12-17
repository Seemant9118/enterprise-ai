# Current RAG Pipeline & Diagrams

This document describes the **Retrieval-Augmented Generation (RAG)** pipeline currently implemented in the repository. Right now, **Document Creation**, **Chunk Ingestion**, and **Semantic Chunk Retrieval** are fully implemented and persisted in PostgreSQL + `pgvector`, while **LLM Generation** exists in [ai_service.py](../app/services/ai/ai_service.py) and is ready to be wired to retrieved chunks in the next phase.

---

## End-to-End RAG Architecture (Current State)

```mermaid
flowchart TD
    subgraph Ingestion["1. Document & Chunk Ingestion Pipeline"]
        A["POST /api/documents/create"] --> B["Embed full content (1536 dims)"]
        B --> C[("PostgreSQL: documents table")]

        D["POST /api/documents/{id}/ingest"] --> E["Fetch Document.content"]
        E --> F["Split into token chunks (size=500, overlap=80)"]
        F --> G["Batch embed chunks (gemini-embedding-2, 1536 dims)"]
        G --> H[("PostgreSQL: document_chunks table")]
    end

    subgraph Retrieval["2. Semantic Retrieval Pipeline"]
        Q["POST /api/documents/chunks/search"] --> QE["Embed query (gemini-embedding-2, 1536 dims)"]
        QE --> VS["pgvector cosine_distance ORDER BY ASC LIMIT top_k"]
        H --> VS
        C -.->|"JOIN document_title"| VS
        VS --> R["Ranked chunks with similarity = 1 - cosine_distance"]
    end

    subgraph Generation["3. Generation Layer (Standalone Today)"]
        G1["POST /api/ai/generate"] --> LLM["Gemini 2.5 Flash (ai_service.py)"]
        R -.->|"Next Phase: inject top-K chunks as context"| LLM
    end
```

---

## Stage 1: Ingestion Pipeline Walkthrough

### A. Document Creation (`POST /api/documents/create`)

1. Request validated by [DocumentCreate](../app/schemas/documents/document.py) (`title`, `content`).
2. [save_document](../app/services/documents/document_service.py) calls `generate_embedding(content)` via [embedding_service.py](../app/services/embedding_services/embedding_service.py).
3. [create_document](../app/repositories/document_repository.py) stores the document and its 1536-dimensional embedding in `documents`.

### B. Chunk Ingestion (`POST /api/documents/{document_id}/ingest`)

```mermaid
sequenceDiagram
    participant Client
    participant Route as document.py
    participant DB as PostgreSQL (pgvector)
    participant Chunk as chunking_service.py
    participant Embed as embedding_service.py
    participant Gemini as Gemini Embedding API

    Client->>Route: POST /api/documents/{document_id}/ingest
    Route->>DB: db.get(Document, document_id)
    DB-->>Route: Document(id, title, content)
    Route->>Chunk: split_text_into_chunks(content, chunk_size=500, overlap=80)
    Chunk-->>Route: list[str] chunks
    Route->>Embed: generate_embeddings(chunks)
    Embed->>Gemini: embed_content(model=gemini-embedding-2, output_dimensionality=1536)
    Gemini-->>Embed: list[list[float]] (1536-dim vectors)
    Embed-->>Route: embeddings
    Route->>DB: create_document_chunks(document_id, chunks, embeddings)
    DB-->>Client: DocumentChunkIngestionResponse(document_id, total_chunks, message)
```

- **Tokenization & Chunking ([chunking_service.py](../app/services/documents/chunking_service.py)):**
  - Uses `LocalTokenizer(model_name="gemini-2.5-flash")` (`SentencePieceProcessor`) locally with zero API calls.
  - Encodes `content` into token IDs, slices windows of `500` tokens with `80` overlapping tokens (`stride = 420`), and decodes each slice back to UTF-8 text.
- **Embedding ([embedding_service.py](../app/services/embedding_services/embedding_service.py)):**
  - Calls `client.aio.models.embed_content` concurrently per chunk (capped at `_MAX_CONCURRENT_EMBEDDINGS = 10`).
  - Enforces `output_dimensionality=1536` (`GEMINI_EMBEDDING_DIMENSIONS`) so vectors match `Vector(1536)` in PostgreSQL.
- **Storage ([document_chunk_repository.py](../app/repositories/document_chunk_repository.py)):**
  - Inserts ordered `DocumentChunk(document_id, chunk_index, content, embedding)` rows in `document_chunks`.

---

## Stage 2: Retrieval Pipeline Walkthrough

Two retrieval levels are available:

| Level | Endpoint | Service -> Repository | Table Queried |
| :--- | :--- | :--- | :--- |
| **Document-level** | `POST /api/documents/search` | `find_similar_documents` -> `search_documents` | `documents` |
| **Chunk-level (RAG)** | `POST /api/documents/chunks/search` | `find_relevant_chunks` -> `search_document_chunks` | `document_chunks` JOIN `documents` |

### How Similarity Scoring Works

1. The user query is embedded into a 1536-dimensional vector using the same `gemini-embedding-2` model (`output_dimensionality=1536`).
2. `pgvector` computes `DocumentChunk.embedding.cosine_distance(query_embedding)` (or `Document.embedding.cosine_distance(query_embedding)`), sorts ascending (`ORDER BY distance ASC`), and limits to `top_k` (default `5`, allowed `1..20`).
3. Cosine distance ($1 - \cos(\theta)$) is converted back to cosine similarity rounded to 4 decimal places:
   `similarity = round(1 - cosine_distance, 4)`.
4. Chunk search returns `chunk_id`, `document_id`, `document_title`, `chunk_index`, `content`, and `similarity`.

---

## Stage 3: Generation (Current Gap to Full RAG)

Currently, [ai_service.py](../app/services/ai/ai_service.py) exposes:
- `generate_response(prompt)` -> `POST /api/ai/generate` (standalone LLM call with `SYSTEM_INSTRUCTIONS`)
- `extract_invoice(invoice_text)` -> `POST /api/ai/extract-invoice` (structured extraction into `InvoiceExtraction`)

To complete end-to-end **RAG Q&A**, the only missing piece is an orchestrator (e.g. `answer_with_rag(query, db, top_k)`) that:
1. Calls `find_relevant_chunks(db, query, top_k)` to retrieve grounded context chunks.
2. Formats those chunks (with `document_title` and `chunk_index`) into the prompt/instructions sent to `generate_response(...)`.
3. Returns the generated `answer` alongside source citations (`chunks` / `document_id`s) and `usage`.
