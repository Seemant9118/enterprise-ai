# API Endpoints & Scripts Reference

Base URL when running locally: `http://localhost:8000` (Swagger UI: `http://localhost:8000/docs`).

---

## FastAPI Endpoints

### System

| Method | Path | Handler | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | [main.py](../app/main.py) | Returns `{"message": "Enterprise AI Playground is running!"}`. |
| `GET` | `/health` | [main.py](../app/main.py) | Returns `{"status": "healthy"}`. |

---

### Users (`/api/users`)

Defined in [users.py](../app/api/routes/users/users.py).

- **`POST /api/users/`** — Validates user payload via [UserCreate](../app/schemas/users/user.py) (`name`, `email`, `role="user"`, `age` between `18` and `99`).

---

### AI (`/api/ai`)

Defined in [ai.py](../app/api/routes/ai/ai.py).

#### `POST /api/ai/generate`
Generates a text response using Gemini (`GEMINI_MODEL`, currently `gemini-2.5-flash`) with `SYSTEM_INSTRUCTIONS`.

- **Request ([GenerateRequest](../app/schemas/ai/ai.py)):**
  ```json
  {
    "prompt": "Who are you?"
  }
  ```
- **Response ([GenerateResponse](../app/schemas/ai/ai.py)):**
  ```json
  {
    "answer": "I am an enterprise AI assistant...",
    "response_id": "hxkha-SXFKOh4t4P0KrjkAc",
    "usage": {
      "input_tokens": 47,
      "output_tokens": 41,
      "total_tokens": 88
    }
  }
  ```

#### `POST /api/ai/extract-invoice`
Extracts structured fields from raw invoice text using Gemini JSON schema output.

- **Request ([InvoiceExtractionRequest](../app/schemas/invoice/invoice.py)):**
  *(Remember to escape newlines as `\n` in JSON.)*
  ```json
  {
    "invoice_text": "Invoice Number: INV-2026-001\nVendor: ABC Technologies\nDate: 15 December 2026\nTotal Amount: INR 45,000"
  }
  ```
- **Response ([InvoiceExtraction](../app/schemas/invoice/invoice.py)):**
  ```json
  {
    "invoice_number": "INV-2026-001",
    "vendor_name": "ABC Technologies",
    "invoice_date": "15 December 2026",
    "total_amount": 45000.0,
    "currency": "INR",
    "missing_fields": []
  }
  ```

---

### Documents & RAG Retrieval (`/api/documents`)

Defined in [document.py](../app/api/routes/documents/document.py).

#### `POST /api/documents/create`
Embeds full `content` (`1536` dims) and persists a row in `documents`.

- **Request ([DocumentCreate](../app/schemas/documents/document.py)):** `{"title": "...", "content": "..."}`
- **Response ([DocumentResponse](../app/schemas/documents/document.py)):** `{"id": 1, "title": "...", "content": "..."}`

#### `POST /api/documents/search`
Document-level semantic search over `documents.embedding`.

- **Request ([DocumentSearchRequest](../app/schemas/documents/document.py)):** `{"query": "...", "top_k": 5}` (`top_k` `1..20`)
- **Response ([DocumentSearchResponse](../app/schemas/documents/document.py)):** `{"query": "...", "results": [{"id", "title", "content", "similarity"}]}`

#### `POST /api/documents/{document_id}/ingest`
Splits `Document.content` into token chunks (`chunk_size=500`, `overlap=80`), batch-embeds them, and stores rows in `document_chunks`. Returns `404` if `document_id` does not exist.

- **Response ([DocumentChunkIngestionResponse](../app/schemas/documents/document.py)):**
  ```json
  {
    "document_id": 1,
    "total_chunks": 3,
    "message": "Document chunks created successfully"
  }
  ```

#### `POST /api/documents/chunks/search`
Chunk-level semantic search over `document_chunks.embedding`, joined with `documents.title`.

- **Request ([ChunkSearchRequest](../app/schemas/documents/document.py)):** `{"query": "...", "top_k": 5}` (`top_k` `1..20`)
- **Response ([ChunkSearchResponse](../app/schemas/documents/document.py)):**
  `{"query": "...", "results": [{"chunk_id", "document_id", "document_title", "chunk_index", "content", "similarity"}]}`

---

## Standalone Learning & Setup Scripts

Run any script from the workspace root using `.venv`:

| Script | Purpose | Command |
| :--- | :--- | :--- |
| [test_db_connection.py](../test_db_connection.py) | Verifies async PostgreSQL connection (`SELECT version()`). | `.\.venv\Scripts\python.exe test_db_connection.py` |
| [create_tables.py](../create_tables.py) | Creates `documents` and `document_chunks` tables via `Base.metadata.create_all`. | `.\.venv\Scripts\python.exe create_tables.py` |
| [test_embeddings.py](../test_embeddings.py) | Generates one Gemini embedding and prints its dimensions (`1536`) and sample values. | `.\.venv\Scripts\python.exe test_embeddings.py` |
| [test_similarity.py](../test_similarity.py) | Tests `cosine_similarity` math on small 3D vectors. | `.\.venv\Scripts\python.exe test_similarity.py` |
| [test_semantic_search.py](../test_semantic_search.py) | In-memory semantic search demo over 5 HR sentences using `generate_embeddings` + `cosine_similarity`. | `.\.venv\Scripts\python.exe test_semantic_search.py` |
| [test_chunking.py](../test_chunking.py) | Tests `split_text_into_chunks(chunk_size=100, overlap=20)` and `count_tokens` locally. | `.\.venv\Scripts\python.exe test_chunking.py` |
