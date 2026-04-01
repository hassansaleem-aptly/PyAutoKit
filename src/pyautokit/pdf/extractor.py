#!/usr/bin/env python3
"""
PDF Extractor
Extract text and tables from PDF files, with optional CSV export.
"""

import csv
import logging
from pathlib import Path
from dataclasses import dataclass, field


import pdfplumber

logger = logging.getLogger(__name__)


@dataclass
class TableResult:
    """Holds a single extracted table with its source location."""
    page: int
    table_index: int
    data: list[list[str]]


@dataclass
class ExtractionResult:
    """Full result for one PDF file."""
    source: Path
    text: str = ""
    tables: list[TableResult] = field(default_factory=list)


class PDFExtractor:
    """
    Opens a PDF and exposes methods to extract text and/or tables.
    All heavy lifting is delegated to pdfplumber.
    """

    def __init__(self, pdf_path: str | Path) -> None:
        self.pdf_path = Path(pdf_path)
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {self.pdf_path}")

    # ------------------------------------------------------------------ #
    # Extraction                                                           #
    # ------------------------------------------------------------------ #

    def extract_text(self) -> str:
        """Return all text from the PDF, with page separators."""
        pages = []
        with pdfplumber.open(self.pdf_path) as pdf:
            for i, page in enumerate(pdf.pages, start=1):
                text = page.extract_text()
                if text:
                    pages.append(f"--- Page {i} ---\n{text}")
        return "\n".join(pages)

    def extract_tables(self) -> list[TableResult]:
        """Return every table found in the PDF as a list of TableResult."""
        results: list[TableResult] = []
        with pdfplumber.open(self.pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                for table_idx, table in enumerate(page.extract_tables(), start=1):
                    results.append(
                        TableResult(
                            page=page_num,
                            table_index=table_idx,
                            data=table,
                        )
                    )
        return results

    def extract_all(self) -> ExtractionResult:
        """Run both text and table extraction in a single PDF open."""
        pages_text: list[str] = []
        tables: list[TableResult] = []

        with pdfplumber.open(self.pdf_path) as pdf:
            for i, page in enumerate(pdf.pages, start=1):
                text = page.extract_text()
                if text:
                    pages_text.append(f"--- Page {i} ---\n{text}")
                for table_idx, table in enumerate(page.extract_tables(), start=1):
                    tables.append(
                        TableResult(page=i, table_index=table_idx, data=table)
                    )

        return ExtractionResult(
            source=self.pdf_path,
            text="\n".join(pages_text),
            tables=tables,
        )

    # ------------------------------------------------------------------ #
    # Export helpers                                                       #
    # ------------------------------------------------------------------ #

    def save_text(self, output_path: str | Path) -> Path:
        """Write extracted text to a .txt file."""
        out = Path(output_path)
        out.write_text(self.extract_text(), encoding="utf-8")
        logger.info("Text saved → %s", out)
        return out

    def save_tables_to_csv(self, output_dir: str | Path) -> list[Path]:
        """
        Write each table to its own CSV file inside `output_dir`.
        Files are named  <stem>_p<page>_t<table>.csv.
        """
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        saved: list[Path] = []
        for table in self.extract_tables():
            filename = (
                f"{self.pdf_path.stem}"
                f"_p{table.page}_t{table.table_index}.csv"
            )
            csv_path = out_dir / filename
            with csv_path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                for row in table.data:
                    writer.writerow([cell or "" for cell in row])
            logger.info("Table saved → %s", csv_path)
            saved.append(csv_path)

        if not saved:
            logger.warning("No tables found in %s", self.pdf_path)
        return saved
