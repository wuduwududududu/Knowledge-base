from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    success: bool
    document_id: int
    filename: str
    chunk_count: int
    category: str


class DocumentItem(BaseModel):
    id: int
    filename: str
    category: str
    chunk_count: int
    created_at: str


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


class SourceItem(BaseModel):
    document_id: int
    document_name: str
    category: str
    chunk_index: int
    content: str
    score: float


class AskResponse(BaseModel):
    answer: str
    category: str
    sources: list[SourceItem]
    fallback: bool = False
