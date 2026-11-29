"""Document processing utilities for the SLM-Defence project."""

from src.document_processing.pdf_extractor import (
    DocumentExtractionResult,
    ExtractionConfig,
    PageRecord,
    extract_all_pdfs,
    extract_pdf,
)

__all__ = [
    "DocumentExtractionResult",
    "ExtractionConfig",
    "PageRecord",
    "extract_all_pdfs",
    "extract_pdf",
]
