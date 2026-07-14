# FirmIQ — AI-Powered Legal Intelligence for Indian Law Firms

FirmIQ allows lawyers to query their firm's private document corpus (contracts, judgments, briefs, compliance documents) in natural language and receive cited, grounded answers with full source attribution.

## Features

- **Premium Legal UX** — High-end Ivory & Burgundy aesthetic with Merriweather typography and glass-morphism components
- **Document Ingestion** — Upload PDFs, auto-parse, contextual chunking (injects titles to preserve context), embed, and index
- **Hybrid Retrieval** — Vector search (BGE-M3) + BM25 keyword search with RRF fusion
- **Typo-Tolerant Search** — LLM automatically rewrites queries to fix typos and expand search terms
- **Cross-Encoder Reranking** — BGE-reranker prioritizes the most relevant chunks using Dynamic Logit Scaling
- **Qualitative Relevance Badges** — UI displays High/Medium/Low tags instead of confusing mathematical percentages
- **LangGraph Query Agent** — Multi-step orchestration: classify → rewrite → retrieve → synthesize → cite
- **Streaming Responses** — Token-by-token SSE streaming with inline citations and complex alphanumeric regex parsing
- **Multilingual** — English, Hindi, and Marathi support
- **Analytics Dashboard** — Query stats, grounding scores, document distribution
- **Citation Graph** — Visual source attribution with React Flow (includes fuzzy graph search)

## Tech Stack

| Layer | Technologies |
|---|---|
| Backend | Python 3.11, FastAPI, LangGraph, Celery |
| LLM | Ollama (Llama 3.1 8B) (Running on Host Mac) |
| Embeddings | FastEmbed (Runs inside local container) |
| Vector DB | Qdrant |
| Search | BM25 + Vector + RRF + Cross-Encoder Reranking |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| Visualization | AG Grid, Recharts, React Flow, Mermaid.js |
| Infrastructure | Docker Compose, Redis, SQLite |

## Prerequisites

- Apple Silicon Mac (M1/M2/M3/M4) with 16 GB unified memory
- Docker Desktop for Mac (Apple Silicon native)
- 20 GB free disk space
- Python 3.11+ (for seed script)
- **Ollama installed natively on your Mac** (NOT via Docker)

> **Note:** Ollama must be running natively on your Mac (port 11434). It uses Apple Metal GPU acceleration automatically on M-series chips — no extra configuration needed.

## Quick Start

```bash
# 1. Clone the repository
git clone <repo-url> firmiq
cd firmiq

# 2. Start local Ollama and pull Llama 3.1
ollama pull llama3.1:8b

# 3. Copy environment config
cp .env.example .env

# 4. Start all services (Backend, Frontend, DB, Redis)
# Note: On first run, it will download embedding/reranker models (~1.5GB) to a persistent volume.
docker-compose up -d

# 5. Seed with sample legal documents
pip install httpx fpdf2
python scripts/seed_documents.py

# 6. Open the application
open http://localhost:3001
```

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│   Frontend   │────▶│   FastAPI    │────▶│   Qdrant     │
│  React/Vite  │     │   Backend    │     │  Vector DB   │
│  Port 3001   │     │  Port 8000   │     │  Port 6333   │
└─────────────┘     └──────┬───────┘     └──────────────┘
                           │
                    ┌──────┴───────┐
                    │              │
              ┌─────▼─────┐ 
              │  Celery    │ 
              │  Worker    │ 
              │  (Redis)   │ 
              │  Port 6379 │ 
              └───────────┘ 
                            
                       (Ollama runs natively on Host)
```

## Services

| Service | Port | Description |
|---|---|---|
| frontend | 3001 | React application (nginx) |
| api | 8000 | FastAPI backend (Runs FastEmbed natively) |
| worker | — | Celery worker for async ingestion |
| redis | 6379 | Message broker for Celery |
| qdrant | 6333 | Vector database |
| ollama | 11434 | Local LLM inference (Runs on Host Mac) |

## Demo Flow

1. Open `http://localhost:3001`
2. See the FirmIQ query interface with 5 seeded documents
3. Type: *"What are the termination clauses in the Sharma Associates service agreement?"*
4. Watch: status stages animate, answer streams with `[Doc1, p.4]` citations
5. See grounding score (e.g., 91%)
6. Click "Show Citation Graph" for visual source attribution
7. Navigate to Documents — see all 5 documents in AG Grid
8. Drag a new PDF to upload — watch real-time processing
9. Navigate to Analytics — see query logs and charts

## License

Proprietary — Internal use only.
