"""Query API route — SSE streaming endpoint."""

import json
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sse_starlette.sse import EventSourceResponse
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from models.query_log import QueryLog
from api.schemas import QueryRequest
from agents.query_agent import run_query_pipeline

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/query")
async def query_documents(
    request: QueryRequest,
    db: AsyncSession = Depends(get_db),
):
    """Stream a query response using Server-Sent Events.

    Accepts a query and streams events:
    - status: Pipeline stage updates
    - token: Individual LLM tokens
    - citations: Source document citations
    - metadata: Grounding score, latency, etc.
    - done: Stream complete
    """

    async def event_generator():
        metadata = {}
        full_text = ""
        try:
            async for event in run_query_pipeline(
                query=request.query,
                language=request.language,
                filters=request.filters,
            ):
                event_type = event.get("event", "unknown")
                event_data = event.get("data", {})

                # Capture metadata for logging
                if event_type == "metadata":
                    metadata.update(event_data)
                elif event_type == "token":
                    full_text += event_data.get("text", "")

                yield {
                    "event": event_type,
                    "data": json.dumps(event_data),
                }

        except Exception as e:
            logger.exception(f"Query pipeline error: {e}")
            yield {
                "event": "error",
                "data": json.dumps({"message": str(e)}),
            }
            yield {
                "event": "done",
                "data": json.dumps({}),
            }

        # Log the query after streaming completes
        try:
            query_log = QueryLog(
                query=request.query,
                language=request.language,
                query_type=metadata.get("query_type"),
                response_preview=full_text[:500] if full_text else None,
                grounding_score=metadata.get("grounding_score"),
                latency_ms=metadata.get("latency_ms"),
                chunks_used=metadata.get("chunks_used", 0),
                doc_ids_used=metadata.get("doc_ids_used"),
                filters_applied=request.filters,
                timestamp=datetime.now(timezone.utc),
            )
            db.add(query_log)
            await db.commit()
        except Exception as e:
            logger.error(f"Failed to log query: {e}")

    return EventSourceResponse(event_generator())
