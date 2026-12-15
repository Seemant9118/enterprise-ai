import logging
import os
from openai import AsyncOpenAI

logger = logging.getLogger(__name__)

GEMINI_OPENAI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url=os.getenv("GEMINI_BASE_URL", GEMINI_OPENAI_BASE_URL),
)

SYSTEM_INSTRUCTIONS = """You are an enterprise AI assistant.

1. Provide clear answers.
2. Never invent facts.
3. Explain concepts with practical examples.
4. If information is insufficient, say so."""


async def generate_response(prompt: str):
    model = os.getenv("GEMINI_MODEL")
    if not model:
        raise ValueError("GEMINI_MODEL environment variable is not set")

    logger.info("Sending request to Gemini | model=%s", model)
    response = await client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_INSTRUCTIONS},
            {"role": "user", "content": prompt},
        ],
    )
    if not response.choices:
        raise ValueError("Gemini returned an empty choices list")

    answer = response.choices[0].message.content or ""
    response_id = response.id or ""
    total_tokens = response.usage.total_tokens if response.usage else None
    logger.info(
        "Gemini response received | response_id=%s | total_tokens=%s",
        response_id,
        total_tokens,
    )

    return {
        "answer": answer,
        "response_id": response_id,
        "total_tokens": total_tokens,
    }