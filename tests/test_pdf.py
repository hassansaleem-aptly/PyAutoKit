"""
Tests for PDFExtractor.
"""

import csv
import os
import tempfile
from pathlib import Path

import pytest

from pyautokit.pdf.extractor import PDFExtractor, TableResult, ExtractionResult


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        PDFExtractor("nonexistent.pdf")


def test_table_result_dataclass():
    t = TableResult(page=1, table_index=1, data=[["A", "B"], ["1", "2"]])
    assert t.page == 1
    assert t.data[0] == ["A", "B"]


def test_extraction_result_defaults():
    r = ExtractionResult(source=Path("test.pdf"))
    assert r.text == ""
    assert r.tables == []


def test_save_tables_creates_no_files_when_empty(tmp_path):
    """save_tables_to_csv should return [] and create no files when no tables exist."""
    # Create a minimal blank PDF via reportlab if available, else skip
    pytest.importorskip("reportlab")
    from reportlab.pdfgen import canvas

    pdf_path = tmp_path / "blank.pdf"
    c = canvas.Canvas(str(pdf_path))
    c.drawString(100, 750, "No tables here.")
    c.save()

    extractor = PDFExtractor(pdf_path)
    saved = extractor.save_tables_to_csv(tmp_path / "out")
    assert saved == []
