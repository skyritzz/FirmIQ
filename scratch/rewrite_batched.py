import re

with open("backend/api/routes/extraction.py", "r") as f:
    content = f.read()

batched_code = """
@router.post("/extract-table", response_model=TabularExtractionResponse)
async def extract_tabular_data(
    request: TabularExtractionRequest,
    db: AsyncSession = Depends(get_db)
):
    \"\"\"Run tabular extraction across multiple documents and fields.
    SINGLE_PASS_BATCHED_EXTRACTION_MARKER
    \"\"\"
    
    doc_query = await db.execute(
        select(Document).where(Document.id.in_(request.document_ids))
    )
    documents = doc_query.scalars().all()
    
    if not documents:
        raise HTTPException(status_code=404, detail="No matching documents found.")
        
    doc_map = {doc.id: doc.title or doc.filename for doc in documents}
    
    rows = []
    for doc_id in request.document_ids:
        if doc_id not in doc_map:
            continue
        
        # Combine top chunks for all fields
        all_chunks = []
        for field in request.fields:
            from retrieval.hybrid_search import hybrid_search
            search_results = await hybrid_search(query=field, top_k=5, filters={"document_id": doc_id})
            all_chunks.extend([r.get("text", "") for r in search_results])
            
        combined_source_text = "\\n\\n...\\n\\n".join(list(set(all_chunks))[:10])
        
        fields_str = "\\n".join(f"- {f}" for f in request.fields)
        extraction_prompt = f"Fields to extract:\\n{fields_str}\\n\\nSource Text:\\n{combined_source_text}\\n\\nExtract all fields and return a JSON object mapping each field to its extracted value or 'Not Found'."
        
        from retrieval.llm import call_ollama
        import json
        extraction_response = await call_ollama(
            prompt=extraction_prompt,
            system="You are an extraction assistant. Return ONLY a JSON object mapping field names to extracted values.",
            stream=False,
            num_predict=800
        )
        
        judgment_prompt = f"Extracted Values:\\n{extraction_response}\\n\\nSource Text:\\n{combined_source_text}\\n\\nValidate these extractions. Return ONLY a JSON object mapping each field to a 'validated_value' or 'Not Found'."
        judgment_response = await call_ollama(
            prompt=judgment_prompt,
            system="You are a validation assistant. Return ONLY a JSON object mapping each field to a 'validated_value' or 'Not Found'.",
            stream=False,
            num_predict=800
        )
        
        try:
            clean_json = judgment_response.replace('```json', '').replace('```', '').strip()
            final_vals = json.loads(clean_json)
        except:
            final_vals = {f: "Not Found" for f in request.fields}
            
        cells = {}
        from api.schemas import ExtractionCell
        for field in request.fields:
            val = final_vals.get(field, "Not Found")
            cells[field] = ExtractionCell(
                field_name=field,
                extracted_value=str(val),
                confidence="Found" if val != "Not Found" else "Insufficient Evidence",
                reason="batched_pass",
                document_id=doc_id
            )
            
        from api.schemas import DocumentExtractionRow
        rows.append(DocumentExtractionRow(
            document_id=doc_id,
            document_title=doc_map[doc_id],
            cells=cells
        ))
        
    from api.schemas import TabularExtractionResponse
    return TabularExtractionResponse(
        status="success",
        rows=rows
    )
"""

new_content = re.sub(
    r'@router\.post\("/extract-table", response_model=TabularExtractionResponse\).*',
    batched_code.strip(),
    content,
    flags=re.DOTALL
)

with open("backend/api/routes/extraction.py", "w") as f:
    f.write(new_content)
