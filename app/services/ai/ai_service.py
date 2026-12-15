import logging
from typing import Any
from google import genai
from google.genai import types
from pydantic import BaseModel
from app.core.config import GEMINI_API_KEY, GEMINI_MODEL
from app.schemas.invoice.invoice import InvoiceExtraction

logger = logging.getLogger(__name__)

SYSTEM_INSTRUCTIONS = """You are an enterprise AI assistant.

1. Provide clear answers.
2. Never invent facts.
3. Explain concepts with practical examples.
4. If information is insufficient, say so."""

INVOICE_INSTRUCTIONS = """You are an invoice extraction assistant.

Extract the invoice information accurately.

Rules:
1. Never invent missing information.
2. Use null for unavailable values.
3. Include unavailable fields in missing_fields.
4. Preserve the original meaning of the data."""


def _create_client() -> genai.Client:
    """Create a configured Gemini client from application settings."""
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY environment variable is not set")
    return genai.Client(api_key=GEMINI_API_KEY)


client = _create_client()


def _get_model() -> str:
    """Return the configured Gemini model name or raise if missing."""
    if not GEMINI_MODEL:
        raise ValueError("GEMINI_MODEL environment variable is not set")
    return GEMINI_MODEL


def _extract_usage(response: types.GenerateContentResponse) -> dict[str, int] | None:
    """Map Gemini usage metadata to the API token usage dictionary."""
    usage_meta = response.usage_metadata
    if not usage_meta:
        return None
    return {
        "input_tokens": usage_meta.prompt_token_count or 0,
        "output_tokens": usage_meta.candidates_token_count or 0,
        "total_tokens": usage_meta.total_token_count or 0,
    }


async def _call_gemini(
    contents: str,
    *,
    system_instruction: str,
    response_schema: type[BaseModel] | None = None,
) -> types.GenerateContentResponse:
    """Call Gemini generate_content with shared logging and optional structured schema."""
    model_name = _get_model()
    config_kwargs: dict[str, Any] = {"system_instruction": system_instruction}
    if response_schema is not None:
        config_kwargs["response_mime_type"] = "application/json"
        config_kwargs["response_schema"] = response_schema

    logger.info("Sending request to Gemini | model=%s", model_name)
    response = await client.aio.models.generate_content(
        model=model_name,
        contents=contents,
        config=types.GenerateContentConfig(**config_kwargs),
    )

    response_id = response.response_id or ""
    usage = _extract_usage(response)
    logger.info(
        "Gemini response received | response_id=%s | total_tokens=%s",
        response_id,
        usage["total_tokens"] if usage else None,
    )
    return response


async def generate_response(prompt: str) -> dict[str, Any]:
    """Generate a free-form text response for the given prompt."""
    response = await _call_gemini(
        prompt,
        system_instruction=SYSTEM_INSTRUCTIONS,
    )

    answer = response.text or ""
    if not answer:
        raise ValueError("Gemini returned an empty response")

    return {
        "answer": answer,
        "response_id": response.response_id or "",
        "usage": _extract_usage(response),
    }


async def extract_invoice(invoice_text: str) -> InvoiceExtraction:
    """Extract structured invoice fields from raw invoice text."""
    response = await _call_gemini(
        invoice_text,
        system_instruction=INVOICE_INSTRUCTIONS,
        response_schema=InvoiceExtraction,
    )

    if response.parsed is not None:
        return InvoiceExtraction.model_validate(response.parsed)
    if response.text:
        return InvoiceExtraction.model_validate_json(response.text)
    raise ValueError("Gemini returned an empty invoice extraction response")
