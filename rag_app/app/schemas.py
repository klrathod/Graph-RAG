from pydantic import BaseModel
from typing import List, Dict, Any


class QueryRequest(BaseModel):
    query: str


class Source(BaseModel):
    text: str
    metadata: Dict[str, Any]
    score: float | None = None


class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]


class UploadResponse(BaseModel):
    filename: str
    pages: int
    chunks: int
    message: str