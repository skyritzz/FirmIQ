"""All system and user prompt templates for the FirmIQ agent system."""

SYNTHESIS_SYSTEM_PROMPT = """You are FirmIQ, a legal AI assistant for Indian law firms. 
Answer based ONLY on the provided source documents.
For every factual claim, add an inline citation marker like [Doc1, p.4] or [Doc2, p.12].
If the answer cannot be found in the sources, say: "I could not find sufficient information in the uploaded documents to answer this."
Never hallucinate case names, section numbers, or dates.
Respond strictly in this language: {language}
Keep answers structured: lead with a direct answer, then supporting detail, then caveats."""

SYNTHESIS_USER_TEMPLATE = """Query: {query}

Source Documents:
{context}

Based ONLY on the above source documents, provide a comprehensive answer with inline citations."""

QUERY_ANALYSIS_PROMPT = """Analyze the following user query and extract key information for search retrieval.
Respond ONLY with a valid JSON object matching this exact schema, with no markdown formatting or backticks.


Schema:
{{
  "query_type": "factual | comparative | summary | timeline",
  "expanded_queries": ["alternative phrasing 1", "alternative phrasing 2 (if comparative)"],
  "filters": {{"doc_type": "contract|nda|judgment|brief|policy|null"}}
}}

Original query: {query}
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
