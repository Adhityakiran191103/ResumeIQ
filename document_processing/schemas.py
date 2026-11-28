
# ==========================================================
# ResumeIQ - DOCUMENT DATA SCHEMAS
# File: document_processing/schemas.py
#
# PURPOSE:
# Define the standard data structures used throughout
# our document processing pipeline.
#
# Both PDF and DOCX extractors will eventually produce
# compatible structured outputs using these models.
# ==========================================================


# ----------------------------------------------------------
# SECTION 1: Import required libraries
# ----------------------------------------------------------

from enum import Enum
from typing import Optional, Literal

from pydantic import BaseModel, Field


# ----------------------------------------------------------
# SECTION 2: Define supported document formats
# ----------------------------------------------------------

class DocumentType(str, Enum):

    # Supported input formats
    PDF = "pdf"
    DOCX = "docx"


# ----------------------------------------------------------
# SECTION 3: Define individual document text blocks
# ----------------------------------------------------------

class DocumentBlock(BaseModel):

    # Identifies the type of content extracted
    block_type: Literal[
        "paragraph",
        "heading",
        "table",
        "header",
        "footer"
    ]

    # Extracted text from the document block
    text: str

    # Position of the block in the extracted sequence
    sequence_index: int = Field(ge=0)

    # Page where the block was found.
    # DOCX extraction may not always provide this.
    page_number: Optional[int] = Field(default=None, ge=1)

    # Bounding box coordinates for PDF layout information.
    # Format: (x0, y0, x1, y1)
    bounding_box: Optional[tuple[float, float, float, float]] = None

    # Table information when the block represents a table
    table_rows: Optional[list[list[str]]] = None


# ----------------------------------------------------------
# SECTION 4: Define the complete extracted document
# ----------------------------------------------------------

class ExtractedDocument(BaseModel):

    # Original uploaded filename
    file_name: str

    # Original document format
    document_type: DocumentType

    # Total number of pages where available
    page_count: int = Field(default=0, ge=0)

    # Complete extracted text
    full_text: str = ""

    # Individual structured text blocks
    blocks: list[DocumentBlock] = Field(default_factory=list)

    # Document metadata
    metadata: dict[str, str] = Field(default_factory=dict)

    # Warnings generated during extraction
    warnings: list[str] = Field(default_factory=list)

    # Whether meaningful text was extracted
    extraction_success: bool = False


# ----------------------------------------------------------
# SECTION 5: Define document processing result
# ----------------------------------------------------------

class DocumentProcessingResult(BaseModel):

    # Indicates whether processing succeeded
    success: bool

    # Structured extracted document
    document: Optional[ExtractedDocument] = None

    # Error message, if processing failed
    error: Optional[str] = None

    # Processing stage where an issue occurred
    failed_stage: Optional[str] = None
