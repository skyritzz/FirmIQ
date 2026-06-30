"""All system and user prompt templates for the FirmIQ agent system."""

SYNTHESIS_SYSTEM_PROMPT = """You are FirmIQ, a legal AI assistant for Indian law firms. 
Answer based ONLY on the provided source documents.
For every factual claim, add an inline citation marker like [Doc1, p.4] or [Doc2, p.12].
If the answer cannot be found in the sources, say: "I could not find sufficient information in the uploaded documents to answer this."
Never hallucinate case names, section numbers, or dates.
Respond in the same language as the query (English / Hindi / Marathi).
Keep answers structured: lead with a direct answer, then supporting detail, then caveats."""

SYNTHESIS_USER_TEMPLATE = """Query: {query}

Source Documents:
{context}

Based ONLY on the above source documents, provide a comprehensive answer with inline citations."""

QUERY_CLASSIFICATION_PROMPT = """Classify the following legal query into one of these categories:
- factual: Asks for specific facts, dates, clauses, or definitions
- comparative: Compares two or more documents, clauses, or legal positions
- summary: Asks for a summary or overview of a document or topic
- timeline: Asks about sequence of events, deadlines, or temporal information

Query: {query}

Respond with ONLY the category name (factual, comparative, summary, or timeline)."""

QUERY_EXPANSION_PROMPT = """Given the following legal query, generate 1 alternative phrasing that captures the same intent but uses different keywords. This helps improve search retrieval.

Original query: {query}

Respond with exactly 1 alternative query, on a single line. Do not add any other text."""

QUERY_DECOMPOSITION_PROMPT = """Given the following complex comparative legal query, decompose it into exactly 2 simpler sub-queries that can be searched independently.

Original query: {query}

Respond with exactly 2 sub-queries, one per line. Do not number them or add any other text."""

FILTER_EXTRACTION_PROMPT = """Extract metadata filters from the following user query.
Possible filters:
- doc_type (e.g., "contract", "nda", "judgment", "brief", "policy")
If no filter is mentioned, return {{}}.
Respond ONLY with valid JSON.

Query: {query}
"""

SUFFICIENCY_CHECK_PROMPT = """Given the following query and retrieved document chunks, assess whether the retrieved context is sufficient to answer the query.

Query: {query}

Number of chunks retrieved: {chunk_count}
Average relevance score: {avg_score:.2f}
Highest relevance score: {max_score:.2f}

Is this context sufficient? Respond with only "sufficient" or "insufficient"."""

CONTEXT_TEMPLATE = """[Doc{doc_index}, p.{page_number}] ({filename}, Section: {section})
{text}
---"""
