"""Analytics API routes — usage stats, query logs, charts data."""

import logging
from datetime import datetime, timezone, timedelta
from typing import Optional
from collections import Counter

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from models.query_log import QueryLog
from models.document import Document
from api.schemas import (
    KPIResponse,
    QueryLogResponse,
    DailyQueryCount,
    DocTypeDistribution,
    TopDocumentQuery,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/kpis", response_model=KPIResponse)
async def get_kpis(db: AsyncSession = Depends(get_db)):
    """Get key performance indicators."""
    # Total documents
    doc_count = await db.execute(
        select(func.count(Document.id)).where(Document.status == "ready")
    )
    total_documents = doc_count.scalar() or 0

    # Total queries
    query_count = await db.execute(select(func.count(QueryLog.id)))
    total_queries = query_count.scalar() or 0

    # Avg grounding score
    avg_score = await db.execute(
        select(func.avg(QueryLog.grounding_score)).where(
            QueryLog.grounding_score.isnot(None)
        )
    )
    avg_grounding = avg_score.scalar() or 0.0

    # Avg latency
    avg_lat = await db.execute(
        select(func.avg(QueryLog.latency_ms)).where(QueryLog.latency_ms.isnot(None))
    )
    avg_latency = avg_lat.scalar() or 0.0

    return KPIResponse(
        total_documents=total_documents,
        total_queries=total_queries,
        avg_grounding_score=round(float(avg_grounding), 2),
        avg_latency_ms=round(float(avg_latency), 0),
    )


@router.get("/queries", response_model=list[QueryLogResponse])
async def get_query_logs(
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """Get recent query logs."""
    result = await db.execute(
        select(QueryLog)
        .order_by(QueryLog.timestamp.desc())
        .limit(limit)
        .offset(offset)
    )
    logs = result.scalars().all()
    return [QueryLogResponse.model_validate(log) for log in logs]


@router.get("/queries-per-day", response_model=list[DailyQueryCount])
async def get_queries_per_day(
    days: int = Query(default=30, le=90),
    db: AsyncSession = Depends(get_db),
):
    """Get query counts per day for the last N days."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    result = await db.execute(
        select(QueryLog.timestamp).where(QueryLog.timestamp >= cutoff)
    )
    timestamps = [row[0] for row in result.all()]

    # Group by date
    date_counts = Counter()
    for ts in timestamps:
        if ts:
            date_str = ts.strftime("%Y-%m-%d")
            date_counts[date_str] += 1

    # Fill in missing dates
    daily = []
    for i in range(days):
        date = (datetime.now(timezone.utc) - timedelta(days=days - i - 1)).strftime(
            "%Y-%m-%d"
        )
        daily.append(DailyQueryCount(date=date, count=date_counts.get(date, 0)))

    return daily


@router.get("/grounding-over-time")
async def get_grounding_over_time(
    days: int = Query(default=30, le=90),
    db: AsyncSession = Depends(get_db),
):
    """Get average grounding score over time."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    result = await db.execute(
        select(QueryLog.timestamp, QueryLog.grounding_score)
        .where(QueryLog.timestamp >= cutoff)
        .where(QueryLog.grounding_score.isnot(None))
        .order_by(QueryLog.timestamp)
    )
    rows = result.all()

    # Group by date
    date_scores = {}
    for ts, score in rows:
        if ts:
            date_str = ts.strftime("%Y-%m-%d")
            if date_str not in date_scores:
                date_scores[date_str] = []
            date_scores[date_str].append(score)

    data = []
    for date_str, scores in sorted(date_scores.items()):
        data.append({
            "date": date_str,
            "avg_score": round(sum(scores) / len(scores), 2),
            "count": len(scores),
        })

    return data


@router.get("/doc-type-distribution", response_model=list[DocTypeDistribution])
async def get_doc_type_distribution(db: AsyncSession = Depends(get_db)):
    """Get document type distribution."""
    result = await db.execute(
        select(Document.doc_type, func.count(Document.id))
        .where(Document.status == "ready")
        .group_by(Document.doc_type)
    )
    rows = result.all()

    return [
        DocTypeDistribution(doc_type=doc_type or "other", count=count)
        for doc_type, count in rows
    ]


@router.get("/top-queried-documents")
async def get_top_queried_documents(
    limit: int = Query(default=10, le=20),
    db: AsyncSession = Depends(get_db),
):
    """Get top most queried documents."""
    result = await db.execute(select(QueryLog.doc_ids_used).where(QueryLog.doc_ids_used.isnot(None)))
    rows = result.all()

    # Count document appearances
    doc_counts = Counter()
    for (doc_ids,) in rows:
        if doc_ids:
            for doc_id in doc_ids:
                doc_counts[doc_id] += 1

    # Get document names
    top_docs = []
    for doc_id, count in doc_counts.most_common(limit):
        doc_result = await db.execute(select(Document).where(Document.id == doc_id))
        doc = doc_result.scalar_one_or_none()
        if doc:
            top_docs.append({
                "document_id": doc_id,
                "filename": doc.original_filename,
                "query_count": count,
            })

    return top_docs


@router.get("/latency-distribution")
async def get_latency_distribution(db: AsyncSession = Depends(get_db)):
    """Get query latency distribution for histogram."""
    result = await db.execute(
        select(QueryLog.latency_ms).where(QueryLog.latency_ms.isnot(None))
    )
    latencies = [row[0] for row in result.all()]

    if not latencies:
        return []

    # Create histogram buckets (0-1s, 1-2s, 2-3s, 3-5s, 5-10s, 10s+)
    buckets = [
        {"range": "0-1s", "min": 0, "max": 1000, "count": 0},
        {"range": "1-2s", "min": 1000, "max": 2000, "count": 0},
        {"range": "2-3s", "min": 2000, "max": 3000, "count": 0},
        {"range": "3-5s", "min": 3000, "max": 5000, "count": 0},
        {"range": "5-10s", "min": 5000, "max": 10000, "count": 0},
        {"range": "10s+", "min": 10000, "max": float("inf"), "count": 0},
    ]

    for latency in latencies:
        for bucket in buckets:
            if bucket["min"] <= latency < bucket["max"]:
                bucket["count"] += 1
                break

    return [{"range": b["range"], "count": b["count"]} for b in buckets]
