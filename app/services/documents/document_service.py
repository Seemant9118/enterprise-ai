from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.document_repository import create_document
from app.services.embedding_services.embedding_service import generate_embedding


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