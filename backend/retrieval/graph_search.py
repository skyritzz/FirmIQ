"""GraphRAG search logic."""

import logging
from sqlalchemy import or_
from core.database import async_session_factory
from models.graph import Entity, Relationship

logger = logging.getLogger(__name__)

async def search_graph(query: str, filters: dict = None) -> list[str]:
    """Extract entities from query and return related graph relationships."""
    
    # Very basic entity matching - in a production system we'd use an LLM or SpaCy
    # Here we just check if words from the query exist in the entity names
    query_words = [w.lower() for w in query.split() if len(w) > 3]
    if not query_words:
        return []
        
    relationships = []
    
    async with async_session_factory() as session:
        # Find matching relationships
        # This is simplified: if any query word matches a source or target, pull the relationship
        from sqlalchemy.future import select
        
        stmt = select(Relationship)
        
        conditions = []
        for word in query_words:
            conditions.append(Relationship.source.ilike(f"%{word}%"))
            conditions.append(Relationship.target.ilike(f"%{word}%"))
            
        if conditions:
            stmt = stmt.where(or_(*conditions))
            
        # We don't apply doc_type filter directly to relationships yet as they are joined by doc_id
        # But this is sufficient for a lightweight GraphRAG MVP
        
        result = await session.execute(stmt)
        rels = result.scalars().all()
        
        for rel in rels[:15]:  # Limit to top 15 relationships to not blow up context
            relationships.append(f"[{rel.source}] | [{rel.relation}] | [{rel.target}]")
            
    if relationships:
        logger.info(f"Graph Search found {len(relationships)} relevant relationships")
        
    return relationships
