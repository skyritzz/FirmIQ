"""Knowledge Graph Extractor using LLM."""

import logging
from typing import List, Tuple
from sqlalchemy.orm import Session

from core.config import settings
from models.graph import Entity, Relationship

logger = logging.getLogger(__name__)

GRAPH_EXTRACTION_PROMPT = """Extract the key entities and their relationships from the following text.
Entities can be People, Companies, Roles, Legal Sections, Dates, or Jurisdictions.
Output ONLY one relationship per line in this EXACT format:
[Entity 1] | [Relation] | [Entity 2]

Example:
[John Doe] | [is CEO of] | [Acme Corp]
[Section 4] | [defines liability for] | [Breach of Contract]

Text to analyze:
{text}
"""

import requests

def extract_and_store_graph(document_id: int, text: str, sync_session: Session):
    """Extract entities and relationships and save to SQLite."""
    try:
        prompt = GRAPH_EXTRACTION_PROMPT.format(text=text)
        # We need a large enough token limit to capture all relationships
        response = requests.post(
            f"{settings.OLLAMA_URL}/api/generate",
            json={
                "model": settings.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"num_predict": 1024}
            },
            timeout=120.0
        )
        response.raise_for_status()
        result = response.json().get("response", "")
        
        lines = result.strip().split('\n')
        relationships_added = 0
        
        for line in lines:
            line = line.strip()
            if not line or '|' not in line:
                continue
                
            parts = [p.strip().strip('[]') for p in line.split('|')]
            if len(parts) >= 3:
                source_name = parts[0][:255]
                relation = parts[1][:255]
                target_name = parts[2][:255]
                
                # We won't strictly type entities here to save API calls, just store the relationship
                # Save source entity
                source_ent = sync_session.query(Entity).filter_by(document_id=document_id, name=source_name).first()
                if not source_ent:
                    source_ent = Entity(document_id=document_id, name=source_name, entity_type="Unknown")
                    sync_session.add(source_ent)
                
                # Save target entity
                target_ent = sync_session.query(Entity).filter_by(document_id=document_id, name=target_name).first()
                if not target_ent:
                    target_ent = Entity(document_id=document_id, name=target_name, entity_type="Unknown")
                    sync_session.add(target_ent)
                
                # Save relationship
                rel = Relationship(
                    document_id=document_id,
                    source=source_name,
                    target=target_name,
                    relation=relation
                )
                sync_session.add(rel)
                relationships_added += 1
                
        sync_session.commit()
        logger.info(f"Extracted {relationships_added} relationships from text chunk")
        
    except Exception as e:
        logger.error(f"Graph extraction failed: {e}")
        sync_session.rollback()
