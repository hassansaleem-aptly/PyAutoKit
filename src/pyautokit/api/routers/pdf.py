"""
api/routers/pdf.py  —  POST /api/pdf/extract

Accepts a PDF file upload and returns extracted text and table data as JSON.

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel

router = APIRouter()


# ── Schemas ───────────────────────────────────────────────────────────────────

class TableData(BaseModel):
    page:        int
    table_index: int
    rows:        int
    data:        list[list[str]]


class PDFExtractResponse(BaseModel):
    filename:   str
    page_count: int
    text:       str
    tables:     list[TableData]


# ── Route ─────────────────────────────────────────────────────────────────────

@router.post("/extract", response_model=PDFExtractResponse)
async def extract_pdf(file: UploadFile = File(..., description="PDF file to extract.")) -> PDFExtractResponse:
    """
    Extract all text and tables from an uploaded PDF file.

    Returns text content and a list of table structures as JSON.
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    from pyautokit.pdf.extractor import PDFExtractor

    # Write upload to a temp file — pdfplumber needs a real path
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = Path(tmp.name)

    try:
        extractor = PDFExtractor(tmp_path)
        result    = extractor.extract_all()
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"PDF extraction failed: {exc}")
    finally:
        tmp_path.unlink(missing_ok=True)

    tables = [
        TableData(
            page=t.page,
            table_index=t.table_index,
            rows=len(t.data),
            data=[[cell or "" for cell in row] for row in t.data],
        )
        for t in result.tables
    ]

    # Count pages from text separators as proxy
    page_count = result.text.count("--- Page ")

    return PDFExtractResponse(
        filename=file.filename,
        page_count=page_count,
        text=result.text,
        tables=tables,
    )
