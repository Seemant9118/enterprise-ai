from google.genai.local_tokenizer import LocalTokenizer

# Initialize once (loads/caches the SentencePiece model file on first run)
tokenizer = LocalTokenizer(model_name="gemini-2.5-flash")


def count_tokens(text: str) -> int:
    """Count Gemini tokens in a text string using the local tokenizer."""
    if not text:
        return 0
    return len(tokenizer._tokenizer.encode(text))


def split_text_into_chunks(
    text: str,
    chunk_size: int = 500,
    overlap: int = 80,
) -> list[str]:
    """Split text into overlapping chunks bounded by Gemini token count."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be non-negative and smaller than chunk_size"
        )

    if not text or not text.strip():
        return []

    token_ids = tokenizer._tokenizer.encode(text)
    chunks: list[str] = []
    start = 0

    while start < len(token_ids):
        end = min(start + chunk_size, len(token_ids))
        chunk_text = tokenizer._tokenizer.decode(token_ids[start:end])

        if chunk_text.strip():
            chunks.append(chunk_text)

        if end == len(token_ids):
            break

        start += chunk_size - overlap

    return chunks
