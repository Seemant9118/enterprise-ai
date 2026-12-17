from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.document_repository import create_document
from app.services.embedding_services.embedding_service import generate_embedding
from app.repositories.document_repository import search_documents


async def save_document(
    db: AsyncSession,
    title: str,
    content: str,
):
    embedding = await generate_embedding(content)

    document = await create_document(
        db=db,
        title=title,
        content=content,
        embedding=embedding,
    )

    return document

async def find_similar_documents(
    db: AsyncSession,
    query: str,
    top_k: int = 5,
):
    query_embedding = await generate_embedding(query)

    results = await search_documents(
        db=db,
        query_embedding=query_embedding,
        top_k=top_k,
    )

    return [
        {
            "id": item["document"].id,
            "title": item["document"].title,
            "content": item["document"].content,
            "similarity": item["similarity"],
        }
        for item in results
    ]