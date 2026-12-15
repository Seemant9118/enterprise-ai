import logging
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

from fastapi import FastAPI
from app.api.routes.ai import router as ai_router

app = FastAPI(
    title="Enterprise AI Playground",
    version="1.0.0"
)

app.include_router(
    ai_router,
    prefix="/api/ai",
    tags=["AI"]
)

@app.get("/")
async def root():
    return {"message": "Enterprise AI Playground is running"}