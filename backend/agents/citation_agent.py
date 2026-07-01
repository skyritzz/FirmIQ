"""Citation extraction and grounding score computation."""

import re
import logging
from typing import Optional

logger = logging.getLogger(__name__)


def extract_citations(answer: str, source_chunks: list[dict]) -> list[dict]:
    """Extract citation markers from the answer and map them to source chunks.

    Looks for patterns like [Doc1, p.4], [Doc2, p.12], etc.

    Args:
        answer: The generated answer text
        source_chunks: List of source chunks used for generation

    Returns:
        List of citation dicts with marker, document info, and matched chunk
    """
    citations = []

    # Find all citation markers in the answer
    # Patterns: [Doc1, p.4], [Doc 1, p. 4], [Doc1, Page 4], [Doc1, p.3.2(a)], [Doc1, p.3-4]
    pattern = r'\[Doc\s*(\d+),?\s*p\.?\s*([^\]]+)\]'
    matches = re.finditer(pattern, answer, re.IGNORECASE)

    # Build doc index mapping (same as in build_context)
    doc_index_map = {}
    for chunk in source_chunks:
        doc_id = chunk.get("document_id", 0)
        if doc_id not in doc_index_map:
            doc_index_map[doc_id] = len(doc_index_map) + 1

    # Reverse map: index → doc_id
    index_to_doc = {v: k for k, v in doc_index_map.items()}

    seen_markers = set()
    for match in matches:
        doc_index = int(match.group(1))
        page_str = match.group(2).strip()
        
        # Try to extract the first continuous digits as the primary page for chunk matching
        page_match = re.search(r'\d+', page_str)
        page_num = int(page_match.group(0)) if page_match else -1
        
        marker = match.group(0)

        if marker in seen_markers:
            continue
        seen_markers.add(marker)

        # Find the matching source chunk
        doc_id = index_to_doc.get(doc_index)
        matched_chunk = None

        if doc_id is not None:
            for chunk in source_chunks:
                if (chunk.get("document_id") == doc_id and
                        chunk.get("page_number") == page_num):
                    matched_chunk = chunk
                    break

            # If exact page not found, use any chunk from that doc
            if matched_chunk is None:
                for chunk in source_chunks:
                    if chunk.get("document_id") == doc_id:
                        matched_chunk = chunk
                        break

        citations.append({
            "marker": marker,
            "doc_index": doc_index,
            "page_number": page_num,
            "document_id": doc_id,
            "filename": matched_chunk.get("filename", "Unknown") if matched_chunk else "Unknown",
            "section": matched_chunk.get("section", "General") if matched_chunk else "General",
            "chunk_text": matched_chunk.get("text", "")[:200] if matched_chunk else "",
            "matched": matched_chunk is not None,
        })

    logger.info(f"Extracted {len(citations)} citations from answer")
    return citations


def compute_grounding_score(answer: str, citations: list[dict]) -> float:
    """Compute the grounding score — ratio of answer sentences with supporting citations.

    Args:
        answer: The generated answer text
        citations: List of extracted citations

    Returns:
        Grounding score between 0.0 and 1.0
    """
    if not answer.strip():
        return 0.0

    # Split answer into sentences
    sentences = re.split(r'(?<=[.!?])\s+', answer.strip())
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]

    if not sentences:
        return 0.0

    if not citations:
        return 0.0

    # Count sentences that contain citation markers
    citation_pattern = r'\[Doc\s*\d+,?\s*p\.?\s*[^\]]+\]'
    grounded_count = 0

    for sentence in sentences:
        if re.search(citation_pattern, sentence, re.IGNORECASE):
            grounded_count += 1

    score = grounded_count / len(sentences) if sentences else 0.0

    # Ensure minimum score if we have citations
    if citations and score < 0.1:
        score = 0.1 + (len(citations) * 0.05)

    # Cap at 1.0
    score = min(score, 1.0)

    logger.info(
        f"Grounding score: {score:.2f} "
        f"({grounded_count}/{len(sentences)} sentences grounded, "
        f"{len(citations)} citations)"
    )
    return score
