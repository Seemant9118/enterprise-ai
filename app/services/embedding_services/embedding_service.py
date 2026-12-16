import asyncio
import logging
from google import genai
from google.genai import types
from app.core.config import (
    GEMINI_API_KEY,
    GEMINI_EMBEDDING_DIMENSIONS,
    GEMINI_EMBEDDING_MODEL,
)

logger = logging.getLogger(__name__)

_MAX_CONCURRENT_EMBEDDINGS = 10


def _create_client() -> genai.Client:
    """Create a configured Gemini client from application settings."""
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY environment variable is not set")
    return genai.Client(api_key=GEMINI_API_KEY)


client = _create_client()


def _get_embedding_model() -> str:
    """Return the configured Gemini embedding model name or raise if missing."""
    if not GEMINI_EMBEDDING_MODEL:
        raise ValueError("GEMINI_EMBEDDING_MODEL environment variable is not set")
    return GEMINI_EMBEDDING_MODEL


async def generate_embedding(text: str) -> list[float]:
    """Generate an embedding vector for a single text input using Gemini."""
    model_name = _get_embedding_model()
    logger.info(
        "Generating Gemini embedding | model=%s | dims=%d",
        model_name,
        GEMINI_EMBEDDING_DIMENSIONS,
    )
    response = await client.aio.models.embed_content(
        model=model_name,
        contents=text,
        config=types.EmbedContentConfig(
            output_dimensionality=GEMINI_EMBEDDING_DIMENSIONS,
        ),
    )

    if not response.embeddings or response.embeddings[0].values is None:
        raise ValueError("Gemini returned an empty embedding")

    embedding = list(response.embeddings[0].values)
    logger.info("Gemini embedding received | dims=%d", len(embedding))
    return embedding


async def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate one embedding vector per text input using Gemini."""
    if not texts:
        return []

    semaphore = asyncio.Semaphore(_MAX_CONCURRENT_EMBEDDINGS)

    async def _embed_with_limit(text: str) -> list[float]:
        async with semaphore:
            return await generate_embedding(text)

    # Call per text so models like gemini-embedding-2 produce one vector per item
    # rather than combining a list of strings into a single embedding.
    return list(await asyncio.gather(*(_embed_with_limit(text) for text in texts)))
