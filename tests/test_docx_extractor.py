
import pytest
from docx import Document
from pathlib import Path

from document_processing.docx_extractor import extract_docx_text
from document_processing.schemas import DocumentType


def create_sample_docx(file_path):
    """Create a sample resume document."""

    document = Document()

    document.add_heading("John Doe", level=1)

    document.add_heading("Professional Summary", level=2)
    document.add_paragraph(
        "Experienced Python developer with knowledge of AI."
    )

    document.add_heading("Technical Skills", level=2)
    document.add_paragraph("Python, SQL, Machine Learning")

    document.add_heading("Education", level=2)
    document.add_paragraph("Bachelor of Computer Applications")

    document.add_heading("Projects", level=2)
    document.add_paragraph("ResumeIQ Document Processing System")

    document.save(file_path)


def test_extract_valid_docx(tmp_path):

    file_path = tmp_path / "sample_resume.docx"

    create_sample_docx(file_path)

    result = extract_docx_text(file_path)

    assert result.success is True
    assert result.document is not None
    assert result.document.document_type == DocumentType.DOCX
    assert "John Doe" in result.document.full_text


def test_extract_docx_paragraphs(tmp_path):

    file_path = tmp_path / "paragraphs.docx"

    document = Document()
    document.add_paragraph("Python Developer")
    document.add_paragraph("Machine Learning Engineer")
    document.save(file_path)

    result = extract_docx_text(file_path)

    assert result.success is True
    assert "Python Developer" in result.document.full_text
    assert "Machine Learning Engineer" in result.document.full_text


def test_extract_docx_table(tmp_path):

    file_path = tmp_path / "table.docx"

    document = Document()

    table = document.add_table(rows=2, cols=2)

    table.cell(0, 0).text = "Skill"
    table.cell(0, 1).text = "Experience"

    table.cell(1, 0).text = "Python"
    table.cell(1, 1).text = "2 years"

    document.save(file_path)

    result = extract_docx_text(file_path)

    assert result.success is True
    assert result.document is not None
    assert any(
        block.block_type == "table"
        for block in result.document.blocks
    )


def test_extract_missing_docx(tmp_path):

    file_path = tmp_path / "missing.docx"

    result = extract_docx_text(file_path)

    assert result.success is False
    assert result.error is not None
