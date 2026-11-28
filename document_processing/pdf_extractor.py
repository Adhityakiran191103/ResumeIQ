
"""
ResumeIQ - PDF Extraction Engine

Responsibility:
Extract text and page-level information from PDF files.

This module does NOT:
- Calculate ATS scores.
- Rewrite resumes.
- Match job descriptions.
- Perform OCR yet.
"""

# SECTION 1: Import required libraries

from pathlib import Path
from dataclasses import dataclass
from typing import Optional

# PyMuPDF is used to read and extract text from PDF files.
import pymupdf


# SECTION 2: Define a custom extraction exception

class PDFExtractionError(Exception):
    """
    Raised when PDF extraction cannot be completed.

    Custom exceptions help us distinguish extraction
    errors from unrelated application errors.
    """
    pass


# SECTION 3: Define the structure of an extracted page

@dataclass
class ExtractedPage:
    """
    Stores extracted information for one PDF page.
    """

    page_number: int
    text: str


# SECTION 4: Define the complete PDF extraction result

@dataclass
class PDFExtractionResult:
    """
    Stores the complete output of PDF extraction.
    """

    document_type: str
    total_pages: int
    pages: list[ExtractedPage]
    has_extractable_text: bool
    metadata: Optional[dict]


# SECTION 5: Implement the main PDF extraction function

def extract_pdf_text(file_path: str | Path) -> PDFExtractionResult:

    """
    Extract text from a PDF while preserving page boundaries.

    Args:
        file_path: Location of the uploaded PDF.

    Returns:
        PDFExtractionResult containing extracted text.

    Raises:
        PDFExtractionError if extraction fails.
    """

    # Convert the supplied path into a Path object.
    pdf_path = Path(file_path)

    # SECTION 5.1: Check whether the file exists.

    if not pdf_path.exists():
        raise PDFExtractionError(
            f"PDF file does not exist: {pdf_path}"
        )

    # SECTION 5.2: Check the file extension.

    if pdf_path.suffix.lower() != ".pdf":
        raise PDFExtractionError(
            "Unsupported file type. Expected a PDF."
        )

    extracted_pages = []

    try:

        # SECTION 5.3: Open the PDF safely.

        with pymupdf.open(pdf_path) as document:

            # Reject password-protected documents for now.
            if document.needs_pass:
                raise PDFExtractionError(
                    "Password-protected PDFs are not supported."
                )

            # SECTION 5.4: Get the total number of pages.

            total_pages = len(document)

            # Reject empty PDF documents.
            if total_pages == 0:
                raise PDFExtractionError(
                    "The PDF contains no pages."
                )

            # SECTION 5.5: Extract text page by page.

            for page_index, page in enumerate(document):

                # Extract text in reading order where possible.
                page_text = page.get_text(
                    "text",
                    sort=True
                )

                # Store the page number and extracted text.
                extracted_pages.append(
                    ExtractedPage(
                        page_number=page_index + 1,
                        text=page_text.strip()
                    )
                )

            # SECTION 5.6: Check whether any page contains text.

            has_extractable_text = any(
                page.text.strip()
                for page in extracted_pages
            )

            # SECTION 5.7: Collect available PDF metadata.

            metadata = document.metadata

            # SECTION 5.8: Return structured extraction output.

            return PDFExtractionResult(
                document_type="pdf",
                total_pages=total_pages,
                pages=extracted_pages,
                has_extractable_text=has_extractable_text,
                metadata=metadata
            )

    except PDFExtractionError:
        # Preserve our own meaningful error messages.
        raise

    except Exception as error:
        # Convert unexpected library errors into
        # a consistent application-level exception.
        raise PDFExtractionError(
            f"Unable to extract PDF content: {error}"
        ) from error
