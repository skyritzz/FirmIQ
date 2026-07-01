# FIRMIQ: CURRENT STATE PRD
*Internal Engineering Review*

## 1. Executive Summary
FirmIQ is currently a fully functional, locally hosted Retrieval-Augmented Generation (RAG) prototype for legal documents. In its actual deployed state, it successfully ingests PDFs, chunks and embeds them via **FastEmbed**, and stores them in a local Qdrant instance. It features a working hybrid search (BM25 + semantic) and a LangGraph agent that streams cited answers back to a React frontend. The visual citation graph component is fully implemented with premium glassmorphism styling and animated React Flow edges.

## 2. Feature Status Table

| Feature | Status | Key Files | Known Issues / Notes |
|---------|--------|-----------|----------------------|
| **Document Ingestion** | Complete | `backend/ingestion/parser.py`, `chunker.py`, `embedder.py` | Embedding uses local FastEmbed. Async event-loop bugs resolved. |
| **Hybrid Retrieval** | Complete | `backend/retrieval/vector_store.py`, `bm25_store.py`, `hybrid_search.py` | BM25 and Vector search are functioning and fused via RRF. |
| **Contextual Chunking** | Complete | `backend/ingestion/chunker.py` | Document title and section are permanently injected into chunks to prevent context loss. |
| **Query Rewriting** | Complete | `backend/agents/query_agent.py`, `prompts.py` | All queries are rewritten by LLM to fix typos and expand search terms (HyDE). |
| **Reranking** | Complete | `backend/retrieval/reranker.py`, `docker-compose.yml` | `bge-reranker-base` is fully active using Dynamic Logit Scaling to anchor scores. |
| **LangGraph Agent** | Complete | `backend/agents/query_agent.py`, `citation_agent.py` | Extracts citations using robust alphanumeric regex, computes grounding score, and handles JSON parsing robustly. |
| **Streaming API** | Complete | `backend/api/routes/query.py` | Token accumulation resolved, `response_preview` successfully saves to logs. |
| **Query UI** | Complete | `frontend/src/components/query/AnswerPanel.tsx` | Redesigned with premium Ivory & Burgundy theme. Source cards use Qualitative Relevance Badges instead of % Match. |
| **Document Library** | Complete | `backend/api/routes/documents.py`, `frontend/.../DocumentGrid.tsx` | Full CRUD and status polling implemented with AG Grid. |
| **Analytics Dashboard** | Complete | `backend/api/routes/analytics.py`, `frontend/.../AnalyticsPage.tsx` | Charts render correctly via Recharts based on SQLite logs. |
| **Citation Graph** | Complete | `frontend/src/components/query/CitationGraph.tsx` | Premium glassmorphism design, glowing nodes, animated data-flow edges. |

## 3. Actual Tech Stack

- **Backend Framework:** FastAPI with SQLAlchemy (SQLite)
- **Vector DB:** Qdrant (via Docker)
- **Task Queue:** Celery + Redis (via Docker)
- **Frontend:** React 18 + Vite + Tailwind
- **LLM Engine:** Ollama running `llama3.1:8b-instruct-q4_0` (Runs on Host machine).
- **Embeddings & Reranking:** `FastEmbed` running entirely locally inside the FastAPI/Worker containers. Models are permanently cached in the `api_data` persistent volume.

## 4. Resolved Bugs & Improvements
- **Silent Embedding Failures:** Fixed by migrating to `FastEmbed`. Embedding errors now raise proper RuntimeErrors, allowing Celery to track failures.
- **Analytics Data Loss:** Fixed token accumulation bug in SSE stream. Full response text is now correctly saved to SQLite `query_logs`.
- **FastEmbed Model Reloading:** Solved container rebuilding delays by explicitly mapping `FASTEMBED_CACHE_PATH=/app/data/fastembed_cache` to the permanent Docker volume.
- **Memory Bloat:** Fixed Ollama memory issues by setting `"keep_alive": "5m"` instead of infinite caching.

## 5. API Endpoints (Actually Implemented)
Scanned from `backend/api/routes/`:
- **Documents:** `POST /api/documents/upload`, `GET /api/documents/`, `GET /api/documents/{id}`, `GET /api/documents/{id}/status`, `DELETE /api/documents/{id}`, `DELETE /api/documents/`
- **Query:** `POST /api/query/query` (SSE Stream)
- **Analytics:** `GET /api/analytics/kpis`, `GET /api/analytics/queries`, `GET /api/analytics/queries-per-day`, `GET /api/analytics/grounding-over-time`, `GET /api/analytics/doc-type-distribution`, `GET /api/analytics/top-queried-documents`, `GET /api/analytics/latency-distribution`

## 6. Performance Notes
- **Hardware Constraints:** Running Llama 3.1 8B (Q4_0) natively on macOS takes about ~5GB of Unified Memory. 
- **Configuration:** The API container sets `OMP_NUM_THREADS=1` and `TOKENIZERS_PARALLELISM=false` to prevent CPU thrashing.

## 7. Pilot Demo Ready
Phase 1 is complete. The application is ready for the pilot demo.
