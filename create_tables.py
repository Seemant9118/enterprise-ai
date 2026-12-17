import asyncio

from app.db.base import Base
from app.db.database import engine
from app.models import Document, DocumentChunk


async def create_tables():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    print("Database tables created successfully!")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(create_tables())