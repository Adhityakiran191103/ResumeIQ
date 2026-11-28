
"""
ResumeIQ - UNIFIED PIPELINE TESTS

File: tests/test_document_pipeline.py

Tests the integration of:
- File validation
- PDF extraction
- DOCX extraction
- PDF schema conversion
- Text normalization
"""

from pathlib import Path

import pytest
from docx import Document

from document_processing.pipeline import (
    process_resume,
)


# ----------------------------------------------------------
# TEST 1: Reject a missing file
# ----------------------------------------------------------

def test_pipeline_rejects_missing_file(tmp_path):

    missing_file = tmp_path / "missing.pdf"

    result = process_resume(missing_file)

    assert result.success is False
    assert result.failed_stage == "validation"
    assert result.document is None


# ----------------------------------------------------------
# TEST 2: Reject an unsupported extension
# ----------------------------------------------------------

def test_pipeline_rejects_unsupported_file(tmp_path):

    unsupported_file = tmp_path / "resume.txt"
    unsupported_file.write_text(
        "This is not a supported resume format."
    )

    result = process_resume(unsupported_file)

    assert result.success is False
    assert result.failed_stage == "validation"


# ----------------------------------------------------------
# TEST 3: Process a valid DOCX resume
# ----------------------------------------------------------

def test_pipeline_processes_valid_docx(tmp_path):

    resume_path = tmp_path / "resume.docx"

    document = Document()

    document.add_heading(
        "Professional Experience",
        level=1,
    )

    document.add_paragraph(
        "Python Developer with experience in SQL."
    )

    document.add_heading(
        "Technical Skills",
        level=1,
    )

    document.add_paragraph(
        "Python, SQL, FastAPI"
    )

    document.save(resume_path)

    result = process_resume(resume_path)

    assert result.success is True
    assert result.document is not None

    assert result.document.file_name == "resume.docx"
    assert result.document.document_type.value == "docx"

    assert "Python Developer" in result.document.full_text
    assert "FastAPI" in result.document.full_text

    assert result.document.extraction_success is True


# ----------------------------------------------------------
# TEST 4: Process a valid PDF resume
# ----------------------------------------------------------

def test_pipeline_processes_valid_pdf(tmp_path):

    import pymupdf

    resume_path = tmp_path / "resume.pdf"

    # Generate a real PDF fixture for this test.
    pdf = pymupdf.open()

    page = pdf.new_page()

    page.insert_text(
        (72, 72),
        "Python Developer\n\nSkills: Python, SQL, FastAPI",
    )

    pdf.save(resume_path)
    pdf.close()

    result = process_resume(resume_path)

    assert result.success is True
    assert result.document is not None

    assert result.document.file_name == "resume.pdf"
    assert result.document.document_type.value == "pdf"

    assert "Python Developer" in result.document.full_text
    assert "FastAPI" in result.document.full_text

    assert result.document.page_count == 1
    assert result.document.extraction_success is True


# ----------------------------------------------------------
# TEST 5: Confirm normalized text is returned
# ----------------------------------------------------------

def test_pipeline_returns_normalized_text(tmp_path):

    resume_path = tmp_path / "normalized.docx"

    document = Document()

    document.add_paragraph(
        "Python     Developer"
    )

    document.save(resume_path)

    result = process_resume(resume_path)

    assert result.success is True
    assert result.document is not None

    assert "Python Developer" in result.document.full_text
    assert "Python     Developer" not in result.document.full_text
