"""Document SQLAlchemy model."""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, DateTime, Float, Text
from core.database import Base


class Document(Base):
    """Represents an uploaded document in the system."""

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(500), nullable=False, index=True)
    original_filename = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    file_size = Column(Integer, default=0)  # bytes
    page_count = Column(Integer, default=0)
    chunk_count = Column(Integer, default=0)
    status = Column(
        String(20), default="pending", index=True
    )  # pending | processing | ready | partial | failed
    doc_type = Column(
        String(50), default="other"
    )  # contract | judgment | brief | compliance | other
    embedding_model_version = Column(String(100), nullable=True)
    error_message = Column(Text, nullable=True)
    upload_time = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    processed_time = Column(DateTime, nullable=True)
    title = Column(String(500), nullable=True)
    extracted_text_preview = Column(Text, nullable=True)  # First 500 chars

    def __repr__(self):
        return f"<Document(id={self.id}, filename='{self.filename}', status='{self.status}')>"
