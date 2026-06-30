"""Knowledge Graph SQLAlchemy models."""

from sqlalchemy import Column, Integer, String, ForeignKey
from core.database import Base


class Entity(Base):
    __tablename__ = "entities"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    name = Column(String(255), index=True)
    entity_type = Column(String(100), index=True)  # e.g., "Company", "Person", "Date", "Section"


class Relationship(Base):
    __tablename__ = "relationships"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    source = Column(String(255), index=True)
    target = Column(String(255), index=True)
    relation = Column(String(255))
