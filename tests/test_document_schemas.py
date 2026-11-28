
# ==========================================================
# ResumeIQ - DOCUMENT SCHEMA TESTS
# File: tests/test_document_schemas.py
#
# PURPOSE:
# Verify that our document data models accept valid
# information and reject invalid information.
# ==========================================================


# ----------------------------------------------------------
# SECTION 1: Import required libraries and schemas
# ----------------------------------------------------------

import pytest

from pydantic import ValidationError

from document_processing.schemas import (
    DocumentType,
    DocumentBlock,
    ExtractedDocument,
    DocumentProcessingResult
)


# ----------------------------------------------------------
# SECTION 2: Test valid document block creation
# ----------------------------------------------------------

def test_valid_document_block():

    block = DocumentBlock(
        block_type="heading",
        text="Professional Experience",
        sequence_index=0,
        page_number=1
    )

    assert block.text == "Professional Experience"
    assert block.sequence_index == 0


# ----------------------------------------------------------
# SECTION 3: Test invalid sequence index
# ----------------------------------------------------------

def test_invalid_sequence_index():

    # A negative sequence index must be rejected.

    with pytest.raises(ValidationError):

        DocumentBlock(
            block_type="paragraph",
            text="Python Developer",
            sequence_index=-1
        )


# ----------------------------------------------------------
# SECTION 4: Test extracted document creation
# ----------------------------------------------------------

def test_extracted_document():

    document = ExtractedDocument(
        file_name="sample_resume.pdf",
        document_type=DocumentType.PDF,
        page_count=2,
        full_text="Python Developer",
        extraction_success=True
    )

    assert document.document_type == DocumentType.PDF
    assert document.page_count == 2
    assert document.extraction_success is True


# ----------------------------------------------------------
# SECTION 5: Test processing result
# ----------------------------------------------------------

def test_processing_result():

    result = DocumentProcessingResult(
        success=False,
        error="Unsupported document format",
        failed_stage="validation"
    )

    assert result.success is False
    assert result.failed_stage == "validation"
