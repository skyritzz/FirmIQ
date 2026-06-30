"""Semantic text chunker — splits parsed documents into overlapping chunks."""

from dataclasses import dataclass
from typing import Optional

import tiktoken

from ingestion.parser import ParsedDocument


@dataclass
class Chunk:
    """A single text chunk with metadata."""
    text: str
    chunk_index: int
    page_number: int
    section: str
    char_count: int
    token_count: int
    parent_text: str = ""


def count_tokens(text: str, encoding_name: str = "cl100k_base") -> int:
    """Count the number of tokens in a text string."""
    try:
        encoding = tiktoken.get_encoding(encoding_name)
        return len(encoding.encode(text))
    except Exception:
        # Fallback: rough approximation
        return len(text.split()) * 4 // 3


def chunk_document(
    parsed_doc: ParsedDocument,
    max_tokens: int = 150,
    overlap_tokens: int = 50,
) -> list[Chunk]:
    """Split a parsed document into overlapping chunks.

    Strategy:
    1. Process page by page to maintain page number tracking
    2. Split each page's text into sentences
    3. Group sentences into chunks of max_tokens with overlap_tokens overlap
    4. Attach section context from the nearest preceding section heading

    Args:
        parsed_doc: The parsed PDF document
        max_tokens: Maximum tokens per chunk (default 512)
        overlap_tokens: Token overlap between chunks (default 50)

    Returns:
        List of Chunk objects with metadata
    """
    chunks = []
    chunk_index = 0

    # Build a mapping of (page_number, char_offset) → section
    current_section = "Document Start"

    for page in parsed_doc.pages:
        if page.sections:
            current_section = page.sections[0]

        text = page.text
        if not text.strip():
            continue

        # Split into sentences
        sentences = _split_into_sentences(text)
        if not sentences:
            continue

        # Group sentences into chunks
        current_chunk_sentences = []
        current_token_count = 0

        for sentence in sentences:
            sentence_tokens = count_tokens(sentence)

            if current_token_count + sentence_tokens > max_tokens and current_chunk_sentences:
                raw_chunk_text = " ".join(current_chunk_sentences)
                context_prefix = f"Document: {parsed_doc.title}\nSection: {current_section}\n\n"
                chunk_text = context_prefix + raw_chunk_text
                chunks.append(Chunk(
                    text=chunk_text,
                    chunk_index=chunk_index,
                    page_number=page.page_number,
                    section=current_section,
                    char_count=len(chunk_text),
                    token_count=current_token_count,
                    parent_text=text,
                ))
                chunk_index += 1

                # Keep overlap sentences
                overlap_sentences = []
                overlap_count = 0
                for s in reversed(current_chunk_sentences):
                    s_tokens = count_tokens(s)
                    if overlap_count + s_tokens > overlap_tokens:
                        break
                    overlap_sentences.insert(0, s)
                    overlap_count += s_tokens

                current_chunk_sentences = overlap_sentences
                current_token_count = overlap_count

            current_chunk_sentences.append(sentence)
            current_token_count += sentence_tokens

        # Finalize remaining sentences for this page
        if current_chunk_sentences:
            raw_chunk_text = " ".join(current_chunk_sentences)
            context_prefix = f"Document: {parsed_doc.title}\nSection: {current_section}\n\n"
            chunk_text = context_prefix + raw_chunk_text
            chunks.append(Chunk(
                text=chunk_text,
                chunk_index=chunk_index,
                page_number=page.page_number,
                section=current_section,
                char_count=len(chunk_text),
                token_count=current_token_count,
                parent_text=text,
            ))
            chunk_index += 1

        # Update section tracking
        if page.sections:
            current_section = page.sections[-1]

    return chunks


def _split_into_sentences(text: str) -> list[str]:
    """Split text into sentences using a simple heuristic."""
    import re

    # Split on sentence-ending punctuation followed by space or newline
    raw_sentences = re.split(r'(?<=[.!?])\s+|\n\n+', text)

    sentences = []
    for s in raw_sentences:
        s = s.strip()
        if s and len(s) > 5:  # Skip very short fragments
            sentences.append(s)

    return sentences
