import asyncio
import json
import logging
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from core.database import get_db
from models.document import Document
from api.schemas import (
    TabularExtractionRequest,
    TabularExtractionResponse,
    DocumentExtractionRow,
    ExtractionCell,
)
from retrieval.hybrid_search import hybrid_search
from retrieval.reranker import get_reranker
from agents.query_agent import call_ollama

logger = logging.getLogger(__name__)
router = APIRouter()

# Load calibration threshold
CALIB_PATH = Path(__file__).parent.parent.parent / "core" / "calibration.json"

def get_sufficiency_threshold() -> float:
    try:
        if CALIB_PATH.exists():
            with open(CALIB_PATH) as f:
                calib = json.load(f)
                return calib.get("sufficiency_threshold", -1.8573)
    except Exception as e:
        logger.error(f"Error loading calibration threshold: {e}")
    return -1.8573

EXTRACTION_SYSTEM_PROMPT = """You are an expert legal data extraction system.
Your task is to extract the exact value for a specific field from the provided source document text.

If the text contains the requested information, extract it directly.
If the text does NOT contain the requested information, you MUST output exactly: "Not Found".

Rules:
1. Output ONLY the exact value. Do not write full sentences or conversational filler.
2. Extract the value as concisely as possible (e.g. "six months" or "30 days").
3. Do not infer or guess. If it is not explicitly stated in the text, output "Not Found".
4. DO NOT prefix your answer with the field name. Output ONLY the raw value."""

JUDGMENT_SYSTEM_PROMPT = """
You are a legal data validation assistant. Your job is to verify if an extracted value genuinely matches the requested field.

Many legal fields have compound qualifiers. For example:
- "post-probation termination notice period" requires BOTH "termination notice period" AND "post-probation". 
- "liquidated damages for delay" requires BOTH "liquidated damages" AND "for delay".

Step 1: Break the field name into its core qualifiers.
Step 2: For EACH qualifier, check if it is explicitly supported by the Source Text.
Step 3: If ANY qualifier is missing or contradicted, the field is NOT present.

Respond ONLY with a valid JSON object matching this schema. Do not include any conversational filler:
{
  "qualifier_analysis": [{"q": "qualifier1", "supported": true}, {"q": "qualifier2", "supported": false}],
  "is_present": true,
  "validated_value": "The exact value if present, else 'Not Found'"
}
"""

async def extract_field_for_document(
    document_id: int,
    document_title: str,
    field: str,
    semaphore: asyncio.Semaphore,
) -> tuple:
    """Run extraction pipeline for a single document and a single field. Returns (ExtractionCell, ExtractionLog)."""
    import time
    start_time = time.time()
    
    # 1. Retrieval
    search_results = await hybrid_search(
        query=field,
        top_k=10,
        filters={"document_id": document_id}
    )
    
    if not search_results:
        return ExtractionCell(
            field_name=field,
            extracted_value="Not Found",
            confidence="Insufficient Evidence",
            document_id=document_id
        )

    # 2. Reranking
    reranker = get_reranker()
    if not reranker:
        raise HTTPException(status_code=500, detail="Reranker not loaded.")
        
    texts_to_rerank = [r.get("text", "") for r in search_results]
    rerank_scores = list(reranker.rerank(field, texts_to_rerank))
    
    # Pair and sort
    scored_results = []
    for score_obj, result in zip(rerank_scores, search_results):
        score = float(score_obj)
        scored_results.append((score, result))
        
    scored_results.sort(key=lambda x: x[0], reverse=True)
    
    # 3. Calibration Sufficiency Gate
    best_score = scored_results[0][0] if scored_results else 0
    threshold = get_sufficiency_threshold()
    
    if best_score < threshold:
        return ExtractionCell(
            field_name=field,
            extracted_value="Not Found",
            confidence="Insufficient Evidence",
            reason="gate_rejected",
            document_id=document_id
        )
        
    # Group top 5 chunks by original document position
    top_k_chunks = [result for _, result in scored_results[:5]]
    top_k_chunks.sort(key=lambda c: (c.get("page", 0) or c.get("page_number", 0), c.get("chunk_index", 0)))
    
    combined_source_text = "\n\n...\n\n".join(c.get("text", "") for c in top_k_chunks)
    
    # 4. LLM Extraction Pass (with Semaphore)
    async with semaphore:
        extraction_prompt = f"Field: {field}\n\nContext:\n{combined_source_text}\n\nExtract the value for this field. Return only the value."
        
        raw_extracted_text = await call_ollama(
            prompt=extraction_prompt,
            system=EXTRACTION_SYSTEM_PROMPT,
            stream=False,
            num_predict=100,
            temperature=0.0
        )
        
        raw_extracted_text = raw_extracted_text.strip()
        is_present = None
        qualifier_analysis = None
        
        if "not found" in raw_extracted_text.lower() or raw_extracted_text.lower() in ["none", "n/a", "null"]:
            extracted_text = "Not Found"
            confidence = "Insufficient Evidence"
            reason = "extraction_empty"
        else:
            # 5. Second LLM Judgment Pass
            judgment_prompt = f"Field: {field}\nExtracted Value: {raw_extracted_text}\n\nSource Text:\n{combined_source_text}\n\nValidate this extraction."
            
            judgment_response = await call_ollama(
                prompt=judgment_prompt,
                system=JUDGMENT_SYSTEM_PROMPT,
                stream=False,
                num_predict=150,
                temperature=0.0
            )
            
            is_present = None
            qualifier_analysis = None
            try:
                clean_json = judgment_response.replace('```json', '').replace('```', '').strip()
                result = json.loads(clean_json)
                is_present_raw = result.get("is_present", False)
                if isinstance(is_present_raw, str):
                    is_present = is_present_raw.lower() == "true"
                else:
                    is_present = bool(is_present_raw)
                    
                extracted_text = str(result.get("validated_value", "Not Found"))
                qualifier_analysis = result.get("qualifier_analysis", "")
                
                if not is_present or "not found" in extracted_text.lower():
                    extracted_text = "Not Found"
                    confidence = "Insufficient Evidence"
                    reason = f"judgment_rejected: {qualifier_analysis}"
                else:
                    confidence = "Found"
                    reason = f"judgment_accepted: {qualifier_analysis}"
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse judgment JSON: {judgment_response} - {e}")
                extracted_text = raw_extracted_text
                if "not found" in extracted_text.lower() or extracted_text.lower() in ["none", "n/a", "null"]:
                    extracted_text = "Not Found"
                    confidence = "Insufficient Evidence"
                    reason = "extraction_empty"
                else:
                    confidence = "Found"
                    
        # Log to Database
        from models.extraction_log import ExtractionLog
        latency_ms = int((time.time() - start_time) * 1000)
        log_entry = ExtractionLog(
            document_id=document_id,
            field_name=field,
            extracted_value=extracted_text,
            confidence=1.0 if confidence == "Found" else 0.0,
            is_present=is_present,
            qualifier_analysis=qualifier_analysis if qualifier_analysis else None,
            chunks_used=[c.get("text", "") for c in top_k_chunks],
            latency_ms=latency_ms
        )
        
    cell = ExtractionCell(
        field_name=field,
        extracted_value=extracted_text,
        confidence=confidence,
        reason=reason,
        source_chunk=combined_source_text[:2000], 
        source_page=top_k_chunks[0].get("page", top_k_chunks[0].get("page_number")) if top_k_chunks else None,
        document_id=document_id
    )
    return cell, log_entry

@router.post("/extract-table", response_model=TabularExtractionResponse)
async def extract_tabular_data(
    request: TabularExtractionRequest,
    db: AsyncSession = Depends(get_db)
):
    """Run tabular extraction across multiple documents and fields."""
    
    doc_query = await db.execute(
        select(Document).where(Document.id.in_(request.document_ids))
    )
    documents = doc_query.scalars().all()
    
    if not documents:
        raise HTTPException(status_code=404, detail="No matching documents found.")
        
    doc_map = {doc.id: doc.title or doc.filename for doc in documents}
    
    # Fetch prior reviews
    from sqlalchemy import desc
    from models.extraction_log import ExtractionLog
    
    prior_logs_query = await db.execute(
        select(ExtractionLog)
        .where(
            ExtractionLog.document_id.in_(request.document_ids),
            ExtractionLog.field_name.in_(request.fields),
            ExtractionLog.human_label != 'unreviewed'
        )
        .order_by(desc(ExtractionLog.reviewed_at))
    )
    prior_logs = prior_logs_query.scalars().all()
    
    prior_review_map = {}
    for log in prior_logs:
        key = (log.document_id, log.field_name)
        if key not in prior_review_map:
            prior_review_map[key] = log
    
    import asyncio
    semaphore = asyncio.Semaphore(3)
    tasks = []
    task_info = []
    
    for doc_id in request.document_ids:
        if doc_id not in doc_map:
            continue
        doc_title = doc_map[doc_id]
        
        for field in request.fields:
            task = asyncio.create_task(
                extract_field_for_document(doc_id, doc_title, field, semaphore)
            )
            tasks.append(task)
            task_info.append((doc_id, doc_title, field))
            
    results = await asyncio.gather(*tasks)
    
    rows_map = {}
    logs_to_add = []
    
    for (doc_id, doc_title, field), result in zip(task_info, results):
        if isinstance(result, tuple):
            cell, log_entry = result
            if log_entry:
                logs_to_add.append((cell, log_entry))
        else:
            cell = result
            
        if doc_id not in rows_map:
            from api.schemas import DocumentExtractionRow
            rows_map[doc_id] = DocumentExtractionRow(
                document_id=doc_id,
                document_title=doc_title,
                cells={}
            )
            
        prior = prior_review_map.get((doc_id, field))
        if prior:
            cell.human_label = prior.human_label
            cell.corrected_value = prior.corrected_value
            cell.reviewed_by = prior.reviewed_by
            
        rows_map[doc_id].cells[field] = cell
        
    if logs_to_add:
        try:
            db.add_all([l for c, l in logs_to_add])
            await db.commit()
            for cell, log_entry in logs_to_add:
                cell.extraction_log_id = log_entry.id
        except Exception as log_e:
            logger.error(f"Failed to save extraction logs batch: {log_e}")
            await db.rollback()
        
    from api.schemas import TabularExtractionResponse
    return TabularExtractionResponse(
        status="success",
        rows=list(rows_map.values())
    )

@router.patch("/extraction-logs/{log_id}/review")
async def review_extraction_log(
    log_id: int,
    request: dict, # Using dict directly or import the schema
    db: AsyncSession = Depends(get_db)
):
    from api.schemas import ExtractionLogReviewRequest
    try:
        req = ExtractionLogReviewRequest(**request)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))
        
    if req.human_label not in ["correct", "incorrect"]:
        raise HTTPException(status_code=422, detail="human_label must be 'correct' or 'incorrect'")
        
    if req.human_label == "incorrect" and not req.corrected_value:
        raise HTTPException(status_code=422, detail="corrected_value is required when human_label is 'incorrect'")
        
    from models.extraction_log import ExtractionLog
    import datetime
    
    query = await db.execute(select(ExtractionLog).where(ExtractionLog.id == log_id))
    log = query.scalar_one_or_none()
    
    if not log:
        raise HTTPException(status_code=404, detail="Extraction log not found")
        
    log.human_label = req.human_label
    log.corrected_value = None if req.human_label == "correct" else req.corrected_value
    log.reviewed_by = req.reviewed_by
    log.reviewed_at = datetime.datetime.utcnow()
    
    await db.commit()
    await db.refresh(log)
    
    return {
        "id": log.id,
        "human_label": log.human_label,
        "corrected_value": log.corrected_value,
        "reviewed_by": log.reviewed_by,
        "reviewed_at": log.reviewed_at
    }