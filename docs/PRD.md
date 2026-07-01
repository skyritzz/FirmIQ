# FirmIQ: Product Requirements Document (PRD)

## 1. Product Vision & Overview
**Product Name:** FirmIQ  
**Target Audience:** Indian Law Firms, Corporate Legal Departments  
**Core Value Proposition:** An AI-powered, completely on-premise legal intelligence platform that allows lawyers to query their private document corpus (contracts, judgments, briefs, compliance docs) in natural language, receiving highly accurate, cited, and grounded answers without compromising client confidentiality.

## 2. Problem Statement
Lawyers spend countless hours manually reviewing hundreds of pages of legal documents to find specific clauses, dates, or obligations. Existing AI solutions rely on public cloud providers (OpenAI, Anthropic), which introduces unacceptable data privacy and confidentiality risks for sensitive client information.

## 3. Goals & Objectives
- **Speed & Efficiency:** Reduce document review and legal research time by up to 80%.
- **Absolute Privacy:** 100% local deployment. Data never leaves the firm's physical or private network premises.
- **High Trust (Grounding):** Provide verifiable answers. The AI must never hallucinate; every factual claim must be backed by an exact citation to the source document.
- **Multilingual Support:** Support English, Hindi, and Marathi to cater to the diverse Indian legal ecosystem.

## 4. Target User Personas
1. **The Partner / Senior Associate:** Needs quick summaries of case files, compliance audits, and contract comparisons to make strategic decisions.
2. **The Junior Associate:** Spends hours drafting and researching. Uses FirmIQ to instantly locate specific clauses across a massive repository of past firm precedents.
3. **The IT Administrator:** Needs a system that is easy to deploy securely, monitor for usage, and maintain without risking external data leaks.

---

## 5. Feature Requirements

### Phase 1: The Core MVP (Pilot Ready) - *Completed*
| Feature | Description | Status |
|---------|-------------|--------|
| **Local Ingestion Pipeline** | Upload PDFs. System automatically parses text, extracts headings, chunks data semantically, and stores it in a local vector database. | ✅ Done |
| **Document Classification** | Automatically tags documents as Contract, Judgment, Brief, or Compliance based on textual heuristics. | ✅ Done |
| **Hybrid Search Engine** | Combines Semantic Vector Search (BGE-M3) with Keyword Search (BM25) and Reranking for maximum retrieval accuracy. | ✅ Done |
| **LangGraph Query Agent** | Orchestrates the query logic: categorizes the query, retrieves context, synthesizes the answer, and extracts complex alphanumeric citations. | ✅ Done |
| **Streaming UI with Qualitative UX** | Premium Ivory & Burgundy interface. Streams answers token-by-token. Displays Qualitative Relevance Badges (High/Medium/Low) for documents and an explicit Grounding Score. | ✅ Done |
| **Citation Graph UI** | A visual node-based graph (React Flow) showing how the query connects to the answer and specific source documents using glassmorphism components. | ✅ Done |
| **Analytics Dashboard** | Administrator view showing query latency, usage metrics, and document statistics. | ✅ Done |
| **Total Offline Capability** | Powered by local Llama 3.1 8B, Qdrant, and Redis. No external internet connection required post-installation. | ✅ Done |

### Phase 2: Collaboration & Scale (Upcoming)
| Feature | Description | Priority |
|---------|-------------|----------|
| **Multi-Document Upload & Folders** | Support for bulk uploading ZIP files, connecting to local file servers (SMB/NFS), and organizing documents into Case Folders. | High |
| **Advanced OCR Support** | Integrate local Tesseract OCR to handle scanned PDFs and image-based legal documents (very common in Indian courts). | High |
| **User Authentication & RBAC** | Role-based access control. Ensure Junior Associates can only query documents they are authorized to see. | Medium |
| **Chat History & Export** | Ability to save chat sessions, rename threads, and export findings as a formatted Word Document or PDF. | Medium |

---

## 6. Non-Functional Requirements
- **Security:** All processing must occur on the host machine. No telemetry or data sent externally. 
- **Performance (Latency):** Time to first token (TTFT) for queries should be under 3 seconds. Total ingestion time for a 50-page PDF should be under 15 seconds.
- **Hardware Profile:** Optimized to run on Apple Silicon (M-series Max chips with 32GB+ RAM) or equivalent NVIDIA RTX 3090/4090 workstations.
- **Reliability:** Background workers (Celery) must gracefully handle malformed PDFs without crashing the main API.

## 7. Success Metrics (KPIs for Pilot)
- **Time Saved:** Average time to locate a specific clause reduced from >15 minutes to <30 seconds.
- **User Adoption:** At least 70% of pilot users run more than 5 queries per week.
- **Grounding Accuracy:** Average Grounding Score remains above 85% for factual queries.
- **System Uptime:** 99.9% uptime during business hours throughout the pilot period.
