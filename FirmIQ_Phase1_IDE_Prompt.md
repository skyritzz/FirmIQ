# FirmIQ Phase 1 — Agentic IDE Build Prompt
### Paste this prompt directly into Cursor / Windsurf / Claude Code

---

## PROJECT IDENTITY

You are building **FirmIQ** — an AI-powered legal intelligence platform for Indian law firms. The system allows lawyers to query their firm's private document corpus (contracts, judgments, briefs, compliance documents) in natural language and receive cited, grounded answers with full source attribution.

This is a **Phase 1 working demo** — not a mockup, not a wireframe. Build a fully functional application with real AI inference, real document ingestion, real vector search, and a polished production-grade UI.

---

## TECH STACK (mandatory — do not substitute)

### Backend
- **Python 3.11+** with **FastAPI** (async throughout)
- **LangGraph** for multi-step agent orchestration
- **Qdrant** (local Docker instance) as vector database
- **BGE-M3** via `FlagEmbedding` for multilingual embeddings (handles English + Hindi + Marathi)
- **Ollama** running **Llama 3.1 8B** locally for LLM inference (use `llama3.1:8b` model tag)
- **PyMuPDF (fitz)** for PDF parsing
- **BM25 via `rank_bm25`** for keyword search
- **Celery + Redis** for async document ingestion tasks
- **SQLite** (via SQLAlchemy async) for document metadata, audit logs, user sessions
- **sentence-transformers** as fallback embedder if BGE-M3 unavailable

### Frontend
- **React 18** with **TypeScript**
- **Vite** as build tool
- **Tailwind CSS** for styling
- **AG Grid Community** for document table views
- **Mermaid.js** for auto-generated legal workflow diagrams
- **Recharts** for analytics panels
- **React Flow** for source citation graph visualization
- **Lucide React** for icons

### Infrastructure
- Everything runs locally via **Docker Compose**
- Services: `api`, `worker`, `redis`, `qdrant`, `ollama`

---

## REPOSITORY STRUCTURE

```
firmiq/
├── docker-compose.yml
├── .env.example
├── README.md
│
├── backend/
│   ├── main.py                    # FastAPI app entry point
│   ├── requirements.txt
│   ├── Dockerfile
│   │
│   ├── core/
│   │   ├── config.py              # Settings via pydantic-settings
│   │   ├── database.py            # SQLAlchemy async engine
│   │   └── security.py            # JWT auth helpers
│   │
│   ├── ingestion/
│   │   ├── parser.py              # PyMuPDF PDF → chunks with metadata
│   │   ├── chunker.py             # Semantic chunking (512 token max, 50 overlap)
│   │   ├── embedder.py            # BGE-M3 embedding wrapper
│   │   └── tasks.py               # Celery tasks for async ingestion
│   │
│   ├── retrieval/
│   │   ├── vector_store.py        # Qdrant client wrapper (upsert, search)
│   │   ├── bm25_store.py          # BM25 index over document metadata
│   │   ├── hybrid_search.py       # RRF fusion of vector + BM25 results
│   │   └── reranker.py            # Cross-encoder reranking (bge-reranker-base)
│   │
│   ├── agents/
│   │   ├── query_agent.py         # LangGraph agent: query → retrieve → synthesize
│   │   ├── citation_agent.py      # Extracts and scores source citations
│   │   └── prompts.py             # All system/user prompt templates
│   │
│   ├── api/
│   │   ├── routes/
│   │   │   ├── documents.py       # Upload, list, delete, status endpoints
│   │   │   ├── query.py           # Query endpoint (streaming SSE)
│   │   │   ├── analytics.py       # Usage stats, query logs
│   │   │   └── auth.py            # Login, token refresh
│   │   └── schemas.py             # Pydantic request/response models
│   │
│   └── models/
│       ├── document.py            # SQLAlchemy Document model
│       ├── query_log.py           # QueryLog model
│       └── user.py                # User model
│
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   │
│   └── src/
│       ├── App.tsx
│       ├── main.tsx
│       │
│       ├── pages/
│       │   ├── QueryPage.tsx          # Main chat/query interface
│       │   ├── DocumentsPage.tsx      # Document library with AG Grid
│       │   ├── AnalyticsPage.tsx      # Usage analytics dashboard
│       │   └── SettingsPage.tsx       # Config panel
│       │
│       ├── components/
│       │   ├── layout/
│       │   │   ├── Sidebar.tsx
│       │   │   └── TopBar.tsx
│       │   ├── query/
│       │   │   ├── QueryInput.tsx     # Multi-line input with language selector
│       │   │   ├── AnswerPanel.tsx    # Streamed answer with citation highlights
│       │   │   ├── SourceCard.tsx     # Individual source citation card
│       │   │   ├── CitationGraph.tsx  # React Flow graph of source relationships
│       │   │   └── ConfidenceBar.tsx  # Grounding confidence indicator
│       │   ├── documents/
│       │   │   ├── UploadZone.tsx     # Drag-and-drop PDF upload
│       │   │   ├── DocumentGrid.tsx   # AG Grid document table
│       │   │   └── StatusBadge.tsx    # Ingestion status indicator
│       │   └── shared/
│       │       ├── StreamingText.tsx  # Token-by-token text renderer
│       │       └── LoadingStates.tsx
│       │
│       ├── hooks/
│       │   ├── useQuery.ts            # SSE streaming query hook
│       │   ├── useDocuments.ts        # Document CRUD hooks
│       │   └── useAnalytics.ts
│       │
│       ├── store/
│       │   └── queryStore.ts          # Zustand store for query state
│       │
│       └── lib/
│           ├── api.ts                 # Axios client with interceptors
│           └── utils.ts
│
└── scripts/
    ├── seed_documents.py          # Load 5 sample Indian legal PDFs for demo
    └── health_check.py
```

---

## FEATURE SPECIFICATIONS — BUILD ALL OF THESE

### Feature 1: Document Ingestion Pipeline

**What it does:** Accept PDF uploads, parse them, chunk them, embed them, store in Qdrant.

**Implementation details:**
- `POST /api/documents/upload` — accepts multipart PDF, queues Celery task, returns `document_id`
- `GET /api/documents/{id}/status` — returns `pending | processing | ready | failed`
- Parser must extract: full text, page numbers, section headings (via font-size heuristic), document title (first large-font line)
- Chunker: 512 token max per chunk, 50 token overlap, preserve section context in chunk metadata
- Each chunk stored in Qdrant with payload: `{document_id, filename, page_number, section, chunk_index, text, char_count}`
- SQLite `documents` table: id, filename, upload_time, status, chunk_count, file_size, doc_type (auto-classified: contract / judgment / brief / compliance / other)

**Auto-classification:** Use a simple keyword heuristic to classify doc_type on first 500 chars of text:
- "whereas", "agreement", "party of the first" → contract
- "petitioner", "respondent", "hon'ble", "coram" → judgment
- "writ petition", "memorandum of appeal" → brief
- "SEBI", "RBI", "compliance", "regulation" → compliance

### Feature 2: Hybrid Retrieval Engine

**What it does:** Given a query, retrieve the most relevant chunks using both semantic and keyword search, fuse results, rerank.

**Pipeline:**
1. **Query expansion:** Use Ollama to generate 2 alternative phrasings of the query (HyDE-lite)
2. **Vector search:** BGE-M3 embed the query → Qdrant top-20 by cosine similarity
3. **BM25 search:** Query the in-memory BM25 index → top-20 by BM25 score
4. **RRF fusion:** Reciprocal Rank Fusion with k=60, merge to top-10
5. **Reranking:** BGE reranker cross-encoder, final top-5
6. Return: list of `{chunk_text, document_id, filename, page_number, section, score, rank}`

### Feature 3: LangGraph Query Agent

**What it does:** Orchestrates the full query → retrieve → synthesize → cite pipeline as a stateful graph.

**Graph nodes:**
- `classify_query` — detect query type: factual / comparative / summary / timeline
- `retrieve` — calls hybrid retrieval engine
- `assess_sufficiency` — checks if retrieved context is sufficient (simple heuristic: >2 chunks with score >0.7)
- `synthesize` — streams Llama 3.1 response with context injection
- `extract_citations` — parses model output for citation markers, maps to source chunks
- `compute_grounding_score` — ratio of answer sentences with at least one supporting source

**System prompt for synthesis node:**
```
You are FirmIQ, a legal AI assistant for Indian law firms. 
Answer based ONLY on the provided source documents.
For every factual claim, add an inline citation marker like [Doc1, p.4] or [Doc2, p.12].
If the answer cannot be found in the sources, say: "I could not find sufficient information in the uploaded documents to answer this."
Never hallucinate case names, section numbers, or dates.
Respond in the same language as the query (English / Hindi / Marathi).
Keep answers structured: lead with a direct answer, then supporting detail, then caveats.
```

### Feature 4: Streaming Query API

**What it does:** Stream the LLM response token-by-token to the frontend via Server-Sent Events.

- `POST /api/query` — accepts `{query: string, language: "en"|"hi"|"mr", filters?: {doc_type?, date_range?}}`
- Stream events:
  - `event: status` → `{"stage": "retrieving"|"synthesizing"|"citing"}`
  - `event: token` → `{"text": "..."}` (one per LLM token)
  - `event: citations` → `{"sources": [{document_id, filename, page, section, chunk_text, score}]}`
  - `event: metadata` → `{"grounding_score": 0.87, "chunks_used": 5, "latency_ms": 2340}`
  - `event: done`
- Log every query to SQLite `query_logs` table: query, response_preview, grounding_score, latency, timestamp, doc_ids_used

### Feature 5: Query UI (Main Interface)

**Design language:** Dark professional. Background `#0A0E1A` (deep navy), primary surface `#111827`, accent `#6366F1` (indigo), success `#10B981`, warning `#F59E0B`. Font: Inter for body, JetBrains Mono for citations/code. Sidebar is `#0D1117`.

**Layout:** Left sidebar (240px) + main content area.

**Sidebar items:**
- FirmIQ logo (top)
- New Query (primary CTA)
- Query History (last 10 queries, clickable to reload)
- Documents (nav to document library)
- Analytics (nav to analytics page)
- Settings (bottom)

**Main query panel:**
- Large centered query input (multi-line textarea, placeholder: "Ask anything about your documents... e.g. What are the penalty clauses in the Sharma & Co agreement?")
- Language selector pill: EN / हिं / मर (English / Hindi / Marathi)
- Document filter chips: All / Contracts / Judgments / Briefs / Compliance
- Submit button with keyboard shortcut (Cmd+Enter)

**Answer panel (appears after query):**
- Status strip: animated stages (Searching documents → Reading context → Generating answer)
- Streamed answer text with inline citation markers highlighted in indigo
- **Grounding score badge** (0–100%) — green >80%, amber 60–80%, red <60% — with tooltip: "This score measures how much of this answer is directly supported by your documents"
- Source cards below the answer: each shows filename, page number, section heading, and the exact chunk excerpt with the relevant sentence highlighted

**Citation Graph (toggle):** React Flow graph showing the query node → answer node → source document nodes, with edge weights proportional to citation score. Use `dagre` layout.

### Feature 6: Document Library

**Layout:** Full-width AG Grid with the following columns:
- Filename (with doc type icon)
- Upload Date
- Status badge (Pending / Processing / Ready / Failed)
- Document Type (auto-classified tag)
- Page Count
- Chunk Count
- Actions (View, Delete)

**Features:**
- Drag-and-drop upload zone above the grid (accepts multiple PDFs)
- Real-time status polling (every 3s) for documents in Processing state
- Bulk delete with confirmation
- Click row to open document detail drawer (filename, metadata, first 500 chars of extracted text, chunk list)

### Feature 7: Analytics Dashboard

**Charts (use Recharts):**
- Queries per day (last 30 days) — area chart
- Average grounding score over time — line chart
- Document type distribution — donut chart
- Top 10 most queried documents — horizontal bar chart
- Query latency distribution — histogram

**KPI cards at top:**
- Total Documents Ingested
- Total Queries Run
- Average Grounding Score
- Average Query Latency (ms)

### Feature 8: Seed Data Script

`scripts/seed_documents.py` must:
- Download or include 5 realistic Indian legal document PDFs (use publicly available judgment PDFs from Indian Kanoon or create synthetic ones with `fpdf2`)
- If downloading fails, generate synthetic PDFs with realistic legal text using `fpdf2`
- Run full ingestion pipeline on all 5 documents
- Print ingestion summary: chunks created, embeddings stored, time taken

Synthetic document types to generate if needed:
1. "Sharma_Associates_Service_Agreement_2023.pdf" — 8-page service contract
2. "Delhi_HC_Judgment_Writ_2024.pdf" — 12-page High Court judgment
3. "SEBI_Compliance_Audit_2024.pdf" — 6-page compliance report
4. "Merger_Agreement_Draft_2023.pdf" — 10-page M&A agreement
5. "Employment_Contract_Template.pdf" — 4-page employment agreement

---

## DOCKER COMPOSE SPECIFICATION

```yaml
services:
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]

  qdrant:
    image: qdrant/qdrant:latest
    ports: ["6333:6333"]
    volumes: ["qdrant_data:/qdrant/storage"]

  ollama:
    image: ollama/ollama:latest
    ports: ["11434:11434"]
    volumes: ["ollama_data:/root/.ollama"]
    # On startup: pull llama3.1:8b

  api:
    build: ./backend
    ports: ["8000:8000"]
    depends_on: [redis, qdrant, ollama]
    environment:
      - QDRANT_URL=http://qdrant:6333
      - REDIS_URL=redis://redis:6379
      - OLLAMA_URL=http://ollama:11434
      - DATABASE_URL=sqlite+aiosqlite:///./firmiq.db

  worker:
    build: ./backend
    command: celery -A core.celery_app worker --loglevel=info
    depends_on: [redis, qdrant, ollama]

  frontend:
    build: ./frontend
    ports: ["3001:80"]
    depends_on: [api]
```

---

## DEMO FLOW (the IDE should make this work end-to-end)

1. User opens `http://localhost:3001`
2. Sees the FirmIQ query interface with the 5 seeded documents already ingested and ready
3. Types: *"What are the termination clauses in the Sharma Associates service agreement?"*
4. Sees: status stages animate, answer streams in with `[Doc1, p.4]` style citations
5. Grounding score appears: e.g. 91%
6. Source cards appear below: Sharma_Associates_Service_Agreement_2023.pdf, Page 4, Section "Termination"
7. Clicks "Show Citation Graph" — sees React Flow graph
8. Navigates to Documents page — sees all 5 documents in AG Grid with status Ready
9. Drags a new PDF onto the upload zone — sees it process in real time
10. Navigates to Analytics — sees query logged, charts populated

---

## QUALITY REQUIREMENTS

- **No mock data in the query flow.** The retrieval and LLM inference must be real.
- **Hallucination guard:** If grounding score < 0.4, display a prominent warning banner: "⚠️ Low confidence — this answer may not be fully supported by your documents. Verify before use."
- **Streaming must actually stream** — use SSE, not polling, not a single response dump.
- **Error states must be handled** — Ollama down, Qdrant down, file parse failure — all must show meaningful UI error states, not crashes.
- **Loading states for every async operation** — upload, ingestion, query, analytics fetch.
- **Mobile responsive** — the query page must work on a tablet viewport (768px+).

---

## STARTUP INSTRUCTIONS TO GENERATE

Include a `README.md` with:
```
1. Prerequisites: Docker Desktop, 16GB RAM, 20GB disk
2. git clone / cd firmiq
3. cp .env.example .env
4. docker-compose up -d
5. Wait ~3 minutes for Ollama to pull llama3.1:8b (first run only)
6. Wait for all containers to be `Healthy`/`Up`
7. python scripts/seed_documents.py
8. Open http://localhost:3001
9. Type query and verify it works
```

---

## FINAL INSTRUCTION TO THE IDE

Build the entire repository from scratch. Create every file listed in the structure. Wire all services together. The demo must run with a single `docker-compose up` after seeding. Prioritize the query flow (Features 1–5) first, then documents page, then analytics. Do not leave any TODOs or placeholder functions — implement everything fully.
