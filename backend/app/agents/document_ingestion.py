import fitz  # PyMuPDF
import pdfplumber
from unstructured.partition.pdf import partition_pdf
import structlog
from typing import List, Dict, Any

logger = structlog.get_logger()

class DocumentIngestionAgent:
    def __init__(self):
        pass

    async def process_pdf(self, file_path: str) -> Dict[str, Any]:
        """Process a PDF and extract text, metadata, and tables."""
        logger.info("processing_pdf", file_path=file_path)
        
        # 1. PyMuPDF for basic metadata and text fast extraction
        text_content = ""
        metadata = {}
        try:
            doc = fitz.open(file_path)
            metadata = doc.metadata
            for page in doc:
                text_content += page.get_text()
            doc.close()
        except Exception as e:
            logger.error("pymupdf_extraction_failed", error=str(e))

        # 2. pdfplumber for table extraction
        tables = []
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    extracted_tables = page.extract_tables()
                    for table in extracted_tables:
                        tables.append(table)
        except Exception as e:
            logger.error("pdfplumber_extraction_failed", error=str(e))

        # 3. Unstructured for document classification and chunks
        chunks = []
        try:
            elements = partition_pdf(filename=file_path)
            for element in elements:
                chunks.append({
                    "type": type(element).__name__,
                    "text": str(element)
                })
        except Exception as e:
            logger.error("unstructured_extraction_failed", error=str(e))

        # Chunk generation (simple sliding window or paragraph based)
        processed_chunks = self._generate_chunks(text_content)

        return {
            "metadata": metadata,
            "raw_text_length": len(text_content),
            "tables_extracted": len(tables),
            "chunks": processed_chunks,
            "structured_elements": chunks
        }

    def _generate_chunks(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Simple chunk generation."""
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start = end - overlap
        return chunks

document_ingestion_agent = DocumentIngestionAgent()
