from pydantic import BaseModel, Field


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)


class DocumentResponse(BaseModel):
    id: int
    title: str
    content: str

    class Config:
        from_attributes = True

class DocumentSearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


class DocumentSearchResult(BaseModel):
    id: int
    title: str
    content: str
    similarity: float


class DocumentSearchResponse(BaseModel):
    query: str
    results: list[DocumentSearchResult]

class DocumentChunkIngestionResponse(BaseModel):
    document_id: int
    total_chunks: int
    message: str

class ChunkSearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


class ChunkSearchResult(BaseModel):
    chunk_id: int
    document_id: int
    document_title: str
    chunk_index: int
    content: str
    similarity: float


class ChunkSearchResponse(BaseModel):
    query: str
    results: list[ChunkSearchResult]