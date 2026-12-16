from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document


async def create_document(
    db: AsyncSession,
    title: str,
    content: str,
    embedding: list[float],
) -> Document:

    document = Document(
        title=title,
        content=content,
        embedding=embedding,
    )

    db.add(document)

    await db.commit()
    await db.refresh(document)

    return document