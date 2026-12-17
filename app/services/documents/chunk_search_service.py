
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.embedding_services.embedding_service import generate_embedding

from app.repositories.document_chunk_repository import (
    search_document_chunks,
)


async def find_relevant_chunks(
    db: AsyncSession,
    query: str,
    top_k: int = 5,
):
    query_embedding = await generate_embedding(query)

    results = await search_document_chunks(
        db=db,
        query_embedding=query_embedding,
        top_k=top_k,
    )

    return results
