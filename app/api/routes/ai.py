import logging
from fastapi import APIRouter, HTTPException
from openai import APIConnectionError, APITimeoutError, OpenAIError
from app.schemas.ai import GenerateRequest, GenerateResponse
from app.services.ai_service import generate_response

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/generate", response_model=GenerateResponse)
async def generate(request: GenerateRequest):

    try:
        result = await generate_response(request.prompt)
        return result

    except (APIConnectionError, APITimeoutError) as error:
        logger.exception("Gemini connectivity/timeout error in /api/ai/generate")
        raise HTTPException(
            status_code=502,
            detail="AI generation failed: Gemini connectivity error",
        ) from error

    except OpenAIError as error:
        logger.exception("Gemini API error in /api/ai/generate")
        raise HTTPException(
            status_code=502,
            detail="AI generation failed: Gemini API error",
        ) from error

    except Exception as error:
        logger.exception("Backend logic error in /api/ai/generate")
        raise HTTPException(
            status_code=500,
            detail="AI generation failed: backend error",
        ) from error