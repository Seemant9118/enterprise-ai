import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

from fastapi import FastAPI
from app.api.routes.users.users import router as users_router
from app.api.routes.ai.ai import router as ai_router
from app.api.routes.documents.document import router as document_router


app = FastAPI(
    title="Enterprise AI Playground",
    version="1.0.0"
)

app.include_router(
    users_router,
    prefix="/api/users",
    tags=["Users"]
)

app.include_router(
    ai_router,
    prefix="/api/ai",
    tags=["AI"]
)

app.include_router(
    document_router,
    prefix="/api/documents",
    tags=["Documents"]
)

@app.get("/")
async def root():
    return {"message": "Enterprise AI Playground is running!"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}