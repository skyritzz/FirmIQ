import re

with open("backend/api/routes/extraction.py", "r") as f:
    content = f.read()

parallel_code = """
@router.post("/extract-table", response_model=TabularExtractionResponse)
async def extract_tabular_data(
    request: TabularExtractionRequest,
    db: AsyncSession = Depends(get_db)
):
    \"\"\"Run tabular extraction across multiple documents and fields.\"\"\"
    
    doc_query = await db.execute(
        select(Document).where(Document.id.in_(request.document_ids))
    )
    documents = doc_query.scalars().all()
    
    if not documents:
        raise HTTPException(status_code=404, detail="No matching documents found.")
        
    doc_map = {doc.id: doc.title or doc.filename for doc in documents}
    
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
    for (doc_id, doc_title, field), cell in zip(task_info, results):
        if doc_id not in rows_map:
            from api.schemas import DocumentExtractionRow
            rows_map[doc_id] = DocumentExtractionRow(
                document_id=doc_id,
                document_title=doc_title,
                cells={}
            )
        rows_map[doc_id].cells[field] = cell
        
    from api.schemas import TabularExtractionResponse
    return TabularExtractionResponse(
        status="success",
        rows=list(rows_map.values())
    )
"""

new_content = re.sub(
    r'@router\.post\("/extract-table", response_model=TabularExtractionResponse\).*',
    parallel_code.strip(),
    content,
    flags=re.DOTALL
)

with open("backend/api/routes/extraction.py", "w") as f:
    f.write(new_content)
