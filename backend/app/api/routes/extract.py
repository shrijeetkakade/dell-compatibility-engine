import uuid
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.sql_models import Document, DocumentStatusEnum
from app.services.document_service import document_service
from app.services.extraction_service import extraction_service

router = APIRouter(prefix="/documents/jobs", tags=["Document Processing"])

class ExtractRequest(BaseModel):
    document_id: str

@router.post("/extract")
async def extract_rules(
    req: ExtractRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Trigger processing and extraction for a document."""
    try:
        doc_uuid = uuid.UUID(req.document_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid Document ID")

    result = await db.execute(select(Document).where(Document.id == doc_uuid))
    doc = result.scalar_one_or_none()
    
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    if doc.status == DocumentStatusEnum.processing:
        raise HTTPException(status_code=400, detail="Document already processing")
        
    doc.status = DocumentStatusEnum.processing
    await db.commit()
    
    # We run the ingestion and extraction in background normally, but for the API demo we'll trigger it here.
    async def process_doc():
        try:
            # 1. Ingest and embed
            ingest_result = await document_service.process_and_store_document(doc.file_path, str(doc.id))
            
            # 2. Extract rules from raw text
            text_chunks = ingest_result.get("chunks", [])
            full_text = " ".join(text_chunks[:5]) # just sample for API
            await extraction_service.extract_and_store_rules(full_text, str(doc.id))
            
            async with get_db() as background_db:
                res = await background_db.execute(select(Document).where(Document.id == doc_uuid))
                d = res.scalar_one_or_none()
                if d:
                    d.status = DocumentStatusEnum.processed
                    await background_db.commit()
        except Exception as e:
            async with get_db() as background_db:
                res = await background_db.execute(select(Document).where(Document.id == doc_uuid))
                d = res.scalar_one_or_none()
                if d:
                    d.status = DocumentStatusEnum.failed
                    await background_db.commit()

    background_tasks.add_task(process_doc)
    
    return {"message": "Extraction started", "document_id": str(doc.id)}
