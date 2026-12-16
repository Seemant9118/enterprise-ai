import logging
import httpx2
from fastapi import APIRouter, Depends, HTTPException
from google.genai import errors as genai_errors
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.dependencies import get_db
from app.schemas.documents.document import DocumentCreate, DocumentResponse
from app.services.documents.document_service import save_document

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/create",
    response_model=DocumentResponse,
)
async def create_document_endpoint(
    payload: DocumentCreate,
    db: AsyncSession = Depends(get_db),
):
    try:
        return await save_document(
            db=db,
            title=payload.title,
            content=payload.content,
        )

    except (httpx2.RequestError, TimeoutError, ConnectionError) as error:
        logger.exception("Gemini connectivity/timeout error in /api/documents")
        raise HTTPException(
            status_code=502,
            detail="Document creation failed: Gemini connectivity error",
        ) from error

    except genai_errors.APIError as error:
        logger.exception(
            "Gemini API error in /api/documents | code=%s | status=%s | message=%s",
            error.code,
            error.status,
            error.message,
        )
        raise HTTPException(
            status_code=502,
            detail=f"Document creation failed: Gemini API error ({error.code} {error.status}): {error.message}",
        ) from error

    except SQLAlchemyError as error:
        await db.rollback()
        logger.exception("Database error in /api/documents")
        raise HTTPException(
            status_code=500,
            detail="Document creation failed: database error",
        ) from error

    except Exception as error:
        await db.rollback()
        logger.exception("Unexpected error in /api/documents")
        raise HTTPException(
            status_code=500,
            detail="Document creation failed: internal server error",
        ) from error
