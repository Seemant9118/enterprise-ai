
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document_chunk import DocumentChunk

from sqlalchemy import select

from app.models.document import Document


async def create_document_chunks(
    db: AsyncSession,
    document_id: int,
    chunks: list[str],
    embeddings: list[list[float]],
) -> list[DocumentChunk]:

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Chunks and embeddings count must match"
        )

    document_chunks = [
        DocumentChunk(
            document_id=document_id,
            chunk_index=index,
            content=chunk,
            embedding=embedding,
        )
        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        )
    ]

    db.add_all(document_chunks)

    await db.commit()

    return document_chunks


async def search_document_chunks(
    db: AsyncSession,
    query_embedding: list[float],
    top_k: int = 5,
):
    distance = DocumentChunk.embedding.cosine_distance(
        query_embedding
    )

    statement = (
        select(
            DocumentChunk,
            Document.title,
            distance.label("cosine_distance"),
        )
        .join(
            Document,
            Document.id == DocumentChunk.document_id,
        )
        .order_by(distance.asc())
        .limit(top_k)
    )

    result = await db.execute(statement)
    rows = result.all()

    return [
        {
            "chunk_id": chunk.id,
            "document_id": chunk.document_id,
            "document_title": document_title,
            "chunk_index": chunk.chunk_index,
            "content": chunk.content,
            "similarity": round(1 - cosine_distance, 4),
        }
        for chunk, document_title, cosine_distance in rows
    ]

