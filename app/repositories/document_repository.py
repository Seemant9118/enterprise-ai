from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.document import Document

# create document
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


# search document
async def search_documents(
    db: AsyncSession,
    query_embedding: list[float],
    top_k: int = 5,
):
    distance = Document.embedding.cosine_distance(query_embedding)

    statement = (
        select(Document, distance.label("cosine_distance"))
        .order_by(distance.asc())
        .limit(top_k)
    )

    result = await db.execute(statement)
    rows = result.all()

    return [
        {
            "document": document,
            "similarity": round(1 - cosine_distance, 4),
        }
        for document, cosine_distance in rows
    ]