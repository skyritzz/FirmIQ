"""Pydantic request/response schemas for the FirmIQ API."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# --- Auth Schemas ---

class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class RegisterRequest(BaseModel):
    email: str
    username: str
    password: str
    full_name: Optional[str] = None


# --- Document Schemas ---

class DocumentResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    file_size: int
    page_count: int
    chunk_count: int
    status: str
    doc_type: str
    title: Optional[str] = None
    upload_time: datetime
    processed_time: Optional[datetime] = None
    error_message: Optional[str] = None
    extracted_text_preview: Optional[str] = None

    class Config:
        from_attributes = True


class DocumentStatusResponse(BaseModel):
    id: int
    status: str
    chunk_count: int = 0
    error_message: Optional[str] = None


class UploadResponse(BaseModel):
    document_id: int
    filename: str
    status: str
    message: str


# --- Query Schemas ---

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=2000)
    language: str = Field(default="en", pattern="^(en|hi|mr)$")
    filters: Optional[dict] = None


class SourceCitation(BaseModel):
    document_id: Optional[int] = None
    filename: str
    page: Optional[int] = None
    section: str = "General"
    chunk_text: str = ""
    score: float = 0.0


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceCitation]
    grounding_score: float
    chunks_used: int
    latency_ms: int
    query_type: str


# --- Analytics Schemas ---

class KPIResponse(BaseModel):
    total_documents: int
    total_queries: int
    avg_grounding_score: float
    avg_latency_ms: float


class QueryLogResponse(BaseModel):
    id: int
    query: str
    language: str
    query_type: Optional[str] = None
    response_preview: Optional[str] = None
    grounding_score: Optional[float] = None
    latency_ms: Optional[int] = None
    chunks_used: int
    timestamp: datetime

    class Config:
        from_attributes = True


class DailyQueryCount(BaseModel):
    date: str
    count: int


class DocTypeDistribution(BaseModel):
    doc_type: str
    count: int


class TopDocumentQuery(BaseModel):
    filename: str
    query_count: int
