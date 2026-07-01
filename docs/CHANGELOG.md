# Changelog & Architectural Decisions

This document tracks significant changes, bug fixes, and architectural decisions made during the development of FirmIQ.

## [1.1.0] - UX Redesign & Grounding Engine Fixes

### Changed
- **Premium UX Redesign**: Re-themed the entire frontend to use a high-end "Ivory & Burgundy" aesthetic. Upgraded typography to `Merriweather` (serif) to mimic authoritative legal briefs.
- **SourceCard Redesign**: Migrated from squished row-based document displays to premium glass-morphism stacked cards (`rounded-2xl` with hover transitions).
- **Relevance Badges vs % Match**: Replaced confusing mathematical `% Match` badges with qualitative UX tags (`High Relevance`, `Medium Relevance`, `Low Relevance`) to resolve deep-seated user confusion between Retrieval Match % and Generation Grounding %.

### Fixed
- **Citation Regex Bug**: Fixed a critical bug in `citation_agent.py` where complex alphanumeric legal citations (e.g., `[Doc1, p.3.2(a)]` or `[Doc1, p.3-4]`) were crashing the regex parser, resulting in a false `0% Grounded` score despite perfectly accurate LLM synthesis.
- **Dynamic Logit Shifting**: Implemented mathematical dynamic logit scaling for the cross-encoder to anchor the most relevant retrieved document at a high subjective relevance (prior to swapping to qualitative tags), fixing a bug where perfect documents were receiving a 36% raw match score due to conservative BGE logits.

## [1.0.0] - Phase 1 Finalization

### Added
- **Visual Citation Graph**: Implemented a React Flow-based citation graph in the Answer Panel. Upgraded from basic nodes to premium "glassmorphism" UI with pulsing animations, animated particle data-flow edges, and visual relevance score bars.
- **FastEmbed Caching**: Added `FASTEMBED_CACHE_PATH=/app/data/fastembed_cache` in `docker-compose.yml` to permanently cache the 1.1GB BGE-reranker model in the persistent `api_data` volume. This prevents the API from having to re-download the model on every container rebuild.

### Changed
- **Embedding Architecture Swap**: Shifted from using Ollama for embeddings to using **FastEmbed** natively inside the Python containers. 
  - *Why*: Ollama was silently failing and returning empty vectors (`[0.0] * 384`) under high concurrency. FastEmbed runs directly in the Python process, is faster, and raises proper exceptions for Celery to track.
- **Ollama Memory Optimization**: Changed the `keep_alive` parameter in LLM API calls from `-1` (infinite) to `5m`.
  - *Why*: Ollama was pinning the 5GB Llama 3.1 model into RAM permanently, causing the Mac to use 13GB+ of memory and swap heavily. The 5-minute timeout frees up memory when the system is idle.

### Fixed
- **Analytics Data Loss**: Fixed a bug where the `response_preview` was saving as `None` in the SQLite database.
  - *Why*: The SSE stream was yielding tokens but not accumulating them into a final string to save to the database.
- **JSON Parsing Errors**: Enhanced the `query_agent.py` to robustly parse JSON outputs from the LLM, even when it hallucinates markdown code blocks (e.g., ` ```json `).
- **React Flow Controls UI**: Overrode the default bright white React Flow buttons with custom CSS to match the dark theme and look natively integrated.

---

*Note: This log is maintained to ensure context is preserved for future development phases.*
