
"""
ResumeIQ - PDF Extraction Tests

Purpose:
Verify that the PDF extraction engine correctly
extracts text, identifies pages and handles errors.
"""

import fitz
import pytest

from document_processing.pdf_extractor import (
    extract_pdf_text,
    PDFExtractionError,
)


# TEST 1: Create a sample PDF for testing
@pytest.fixture
def sample_pdf(tmp_path):
    """Create a temporary PDF containing sample resume text."""

    pdf_path = tmp_path / "sample_resume.pdf"

    # Create a new PDF document
    document = fitz.open()

    # Add one page
    page = document.new_page()

    # Insert sample resume content
    page.insert_text(
        (50, 50),
        "Adhitya Kiran\nData Engineer\nPython SQL Power BI"
    )

    # Save and close the PDF
    document.save(pdf_path)
    document.close()

    return pdf_path


# TEST 2: Verify successful text extraction
def test_extract_pdf_text_success(sample_pdf):

    result = extract_pdf_text(sample_pdf)

    assert result.document_type == "pdf"
    assert result.total_pages == 1
    assert result.has_extractable_text is True

    # Verify extracted text
    assert "Adhitya Kiran" in result.pages[0].text
    assert "Data Engineer" in result.pages[0].text


# TEST 3: Verify extraction from an empty PDF
def test_extract_empty_pdf(tmp_path):

    pdf_path = tmp_path / "empty.pdf"

    document = fitz.open()
    document.new_page()
    document.save(pdf_path)
    document.close()

    result = extract_pdf_text(pdf_path)

    assert result.total_pages == 1
    assert result.has_extractable_text is False


# TEST 4: Verify missing PDF handling
def test_extract_missing_pdf(tmp_path):

    missing_file = tmp_path / "missing.pdf"

    with pytest.raises(PDFExtractionError):
        extract_pdf_text(missing_file)
