
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.documents.chunking_service import split_text_into_chunks
from app.services.embedding_services.embedding_service import generate_embeddings

from app.repositories.document_chunk_repository import (
    create_document_chunks,
)


async def ingest_document_chunks(
    db: AsyncSession,
    document_id: int,
    content: str,
):
    # 1. Split document into chunks
    chunks = split_text_into_chunks(
        text=content,
        chunk_size=500,
        overlap=80,
    )

    if not chunks:
        raise ValueError("Document has no usable text")

    # 2. Generate embeddings in a batch
    embeddings = await generate_embeddings(chunks)

    # 3. Store chunks and embeddings
    saved_chunks = await create_document_chunks(
        db=db,
        document_id=document_id,
        chunks=chunks,
        embeddings=embeddings,
    )

    return saved_chunks
