"""ExtractionLog SQLAlchemy model."""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, DateTime, Float, Text, JSON, Boolean
from core.database import Base


class ExtractionLog(Base):
    """Logs tabular extraction queries and LLM reasoning for human-in-the-loop validation."""

    __tablename__ = "extraction_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Core Extraction Fields
    document_id = Column(Integer, nullable=False, index=True)
    field_name = Column(String(500), nullable=False)
    extracted_value = Column(Text, nullable=True)
    confidence = Column(Float, nullable=True)
    is_present = Column(Boolean, nullable=True)
    qualifier_analysis = Column(JSON, nullable=True)
    chunks_used = Column(JSON, nullable=True)
    latency_ms = Column(Integer, nullable=True)
    
    # Labeling / Validation Fields
    human_label = Column(String(50), default="unreviewed", index=True) # unreviewed | correct | incorrect
    corrected_value = Column(Text, nullable=True)
    reviewed_by = Column(String(255), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    
    timestamp = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True
    )

    def __repr__(self):
        return f"<ExtractionLog(id={self.id}, doc_id={self.document_id}, field='{self.field_name}', status='{self.human_label}')>"
