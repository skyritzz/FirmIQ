"""FirmIQ Backend — FastAPI application entry point."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from core.database import engine, Base
from api.routes import documents, query, analytics, auth, extraction
from retrieval.vector_store import ensure_collection


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle."""
    # Create database tables
    import models.graph  # ensure graph models are registered
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create upload directory
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    # Initialize Qdrant collection
    try:
        ensure_collection()
    except Exception as e:
        print(f"⚠️ Failed to initialize Qdrant collection: {e}")

    # Preload embedding model so first query doesn't hang
    try:
        from ingestion.embedder import get_embedder
        print("⏳ Preloading embedding model (this may take a few minutes)...")
        get_embedder()
        print("✅ Embedding model preloaded")
    except Exception as e:
        print(f"⚠️ Failed to preload embedding model: {e}")

    try:
        from retrieval.bm25_store import load_from_qdrant
        print("⏳ Loading BM25 index from Qdrant...")
        load_from_qdrant()
        print("✅ BM25 index loaded")
    except Exception as e:
        print(f"⚠️ Failed to load BM25 index: {e}")

    print("✅ FirmIQ API started successfully")
    yield
    print("🛑 FirmIQ API shutting down")


app = FastAPI(
    title="FirmIQ API",
    description="AI-Powered Legal Intelligence for Indian Law Firms",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3001", "http://127.0.0.1:3001", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(documents.router, prefix="/api/documents", tags=["Documents"])
app.include_router(query.router, prefix="/api", tags=["Query"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(extraction.router, prefix="/api", tags=["Extraction"])


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "firmiq-api",
        "version": "1.0.0",
    }
