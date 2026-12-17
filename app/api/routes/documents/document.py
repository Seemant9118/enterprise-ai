import logging
import httpx2
from fastapi import APIRouter, Depends, HTTPException
from google.genai import errors as genai_errors
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.dependencies import get_db
from app.schemas.documents.document import DocumentCreate, DocumentResponse
from app.services.documents.document_service import save_document
from app.schemas.documents.document import (
    DocumentSearchRequest,
    DocumentSearchResponse,
)
from app.services.documents.document_service import find_similar_documents
from app.services.documents.chunk_ingestion_service import (
    ingest_document_chunks,
)
from app.schemas.documents.document import (
    DocumentChunkIngestionResponse,
)
from fastapi import HTTPException
from app.models.document import Document
from app.schemas.documents.document import (
    ChunkSearchRequest,
    ChunkSearchResponse,
)

from app.services.documents.chunk_search_service import (
    find_relevant_chunks,
)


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

@router.post(
    "/search",
    response_model=DocumentSearchResponse,
)
async def search_documents_endpoint(
    payload: DocumentSearchRequest,
    db: AsyncSession = Depends(get_db),
):
    results = await find_similar_documents(
        db=db,
        query=payload.query,
        top_k=payload.top_k,
    )

    return {
        "query": payload.query,
        "results": results,
    }


@router.post(
    "/{document_id}/ingest",
    response_model=DocumentChunkIngestionResponse,
)
async def ingest_document_endpoint(
    document_id: int,
    db: AsyncSession = Depends(get_db),
):
    document = await db.get(Document, document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    saved_chunks = await ingest_document_chunks(
        db=db,
        document_id=document.id,
        content=document.content,
    )

    return {
        "document_id": document.id,
        "total_chunks": len(saved_chunks),
        "message": "Document chunks created successfully",
    }

@router.post(
    "/chunks/search",
    response_model=ChunkSearchResponse,
)
async def search_chunks_endpoint(
    payload: ChunkSearchRequest,
    db: AsyncSession = Depends(get_db),
):
    results = await find_relevant_chunks(
        db=db,
        query=payload.query,
        top_k=payload.top_k,
    )

    return {
        "query": payload.query,
        "results": results,
    }