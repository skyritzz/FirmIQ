"""QueryLog SQLAlchemy model."""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, DateTime, Float, Text, JSON
from core.database import Base


class QueryLog(Base):
    """Logs every query made to the system for analytics."""

    __tablename__ = "query_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    query = Column(Text, nullable=False)
    language = Column(String(10), default="en")  # en | hi | mr
    query_type = Column(
        String(50), nullable=True
    )  # factual | comparative | summary | timeline
    response_preview = Column(Text, nullable=True)  # First 500 chars of response
    grounding_score = Column(Float, nullable=True)
    latency_ms = Column(Integer, nullable=True)
    chunks_used = Column(Integer, default=0)
    doc_ids_used = Column(JSON, nullable=True)  # List of document IDs
    filters_applied = Column(JSON, nullable=True)
    timestamp = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True
    )

    def __repr__(self):
        return f"<QueryLog(id={self.id}, query='{self.query[:50]}...', score={self.grounding_score})>"
