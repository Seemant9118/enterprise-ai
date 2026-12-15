from pydantic import BaseModel, Field

class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=10000)

class GenerateResponse(BaseModel):
    answer: str
    response_id: str
    total_tokens: int | None = None