from collections.abc import Awaitable, Callable
import logging
from typing import TypeVar
import httpx2
from fastapi import APIRouter, HTTPException
from google.genai import errors as genai_errors
from app.schemas.ai.ai import GenerateRequest, GenerateResponse
from app.schemas.invoice.invoice import InvoiceExtraction, InvoiceExtractionRequest
from app.services.ai.ai_service import extract_invoice, generate_response

logger = logging.getLogger(__name__)
router = APIRouter()

T = TypeVar("T")


async def _handle_ai_call(
    endpoint: str,
    operation: Callable[[], Awaitable[T]],
) -> T:
    """Execute an AI service call with consistent Gemini error logging and HTTP mapping."""
    try:
        return await operation()

    except (httpx2.RequestError, TimeoutError, ConnectionError) as error:
        logger.exception("Gemini connectivity/timeout error in %s", endpoint)
        raise HTTPException(
            status_code=502,
            detail="AI generation failed: Gemini connectivity error",
        ) from error

    except genai_errors.APIError as error:
        logger.exception(
            "Gemini API error in %s | code=%s | status=%s | message=%s",
            endpoint,
            error.code,
            error.status,
            error.message,
        )
        raise HTTPException(
            status_code=502,
            detail=f"AI generation failed: Gemini API error ({error.code} {error.status}): {error.message}",
        ) from error

    except Exception as error:
        logger.exception("Backend logic error in %s", endpoint)
        raise HTTPException(
            status_code=500,
            detail="AI generation failed: backend error",
        ) from error


@router.post("/generate", response_model=GenerateResponse)
async def generate(request: GenerateRequest):
    return await _handle_ai_call(
        "/api/ai/generate",
        lambda: generate_response(request.prompt),
    )


@router.post("/extract-invoice", response_model=InvoiceExtraction)
async def extract_invoice_endpoint(request: InvoiceExtractionRequest):
    return await _handle_ai_call(
        "/api/ai/extract-invoice",
        lambda: extract_invoice(request.invoice_text),
    )
