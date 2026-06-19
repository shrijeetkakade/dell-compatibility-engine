import structlog
from typing import List, Dict, Any
from app.agents.document_ingestion import document_ingestion_agent
from app.core.qdrant_client import ensure_collection, upsert_vectors
from app.core.openai_client import openai_client
import uuid
from qdrant_client.models import PointStruct

logger = structlog.get_logger()

class DocumentService:
    async def process_and_store_document(self, file_path: str, document_id: str) -> Dict[str, Any]:
        """Ingest document, chunk it, generate embeddings, and store in Qdrant."""
        logger.info("service_processing_document", document_id=document_id)
        
        # 1. Ingestion
        ingestion_result = await document_ingestion_agent.process_pdf(file_path)
        chunks = ingestion_result.get("chunks", [])
        
        # 2. Embeddings & Storage
        if chunks:
            await ensure_collection()
            points = []
            for i, chunk in enumerate(chunks):
                embedding = await openai_client.generate_embedding(chunk)
                points.append(
                    PointStruct(
                        id=str(uuid.uuid4()),
                        vector=embedding,
                        payload={
                            "document_id": document_id,
                            "chunk_index": i,
                            "text": chunk,
                            "metadata": ingestion_result.get("metadata", {})
                        }
                    )
                )
            
            # Batch upsert
            batch_size = 100
            for i in range(0, len(points), batch_size):
                await upsert_vectors(points[i:i+batch_size])
                
        return ingestion_result

document_service = DocumentService()
