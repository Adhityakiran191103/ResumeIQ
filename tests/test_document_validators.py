
# ==========================================================
# ResumeIQ - VALIDATION ENGINE TESTS
# File: tests/test_document_validators.py
#
# PURPOSE:
# Test valid documents, invalid documents, file limits,
# unsupported extensions and corrupted DOCX packages.
# ==========================================================

import pytest

from zipfile import ZipFile, ZIP_DEFLATED

from document_processing.validators import (
    validate_resume_file
)


# ----------------------------------------------------------
# TEST 1: Reject unsupported file formats
# ----------------------------------------------------------

def test_reject_unsupported_extension(tmp_path):

    file_path = tmp_path / "resume.txt"

    file_path.write_text("Sample resume")

    result = validate_resume_file(file_path)

    assert result.is_valid is False
    assert result.error_code == "DOCUMENT_VALIDATION_ERROR"


# ----------------------------------------------------------
# TEST 2: Reject empty files
# ----------------------------------------------------------

def test_reject_empty_pdf(tmp_path):

    file_path = tmp_path / "resume.pdf"

    file_path.write_bytes(b"")

    result = validate_resume_file(file_path)

    assert result.is_valid is False
    assert "empty" in result.message.lower()


# ----------------------------------------------------------
# TEST 3: Reject files with incorrect PDF signatures
# ----------------------------------------------------------

def test_reject_fake_pdf(tmp_path):

    file_path = tmp_path / "resume.pdf"

    file_path.write_text("This is not a PDF document.")

    result = validate_resume_file(file_path)

    assert result.is_valid is False
    assert "signature" in result.message.lower()


# ----------------------------------------------------------
# TEST 4: Reject missing files
# ----------------------------------------------------------

def test_reject_missing_file(tmp_path):

    file_path = tmp_path / "missing.pdf"

    result = validate_resume_file(file_path)

    assert result.is_valid is False
    assert "does not exist" in result.message.lower()


# ----------------------------------------------------------
# TEST 5: Reject oversized files
# ----------------------------------------------------------

def test_reject_oversized_file(tmp_path):

    file_path = tmp_path / "large.pdf"

    # Create a file larger than the permitted upload limit.
    # Extension validation succeeds, but size validation fails.

    file_path.write_bytes(
        b"%PDF-" + b"A" * (11 * 1024 * 1024)
    )

    result = validate_resume_file(file_path)

    assert result.is_valid is False
    assert "exceeds" in result.message.lower()


# ----------------------------------------------------------
# TEST 6: Reject corrupted DOCX archives
# ----------------------------------------------------------

def test_reject_corrupted_docx(tmp_path):

    file_path = tmp_path / "corrupted.docx"

    # Create a file that is not a valid ZIP archive
    file_path.write_bytes(b"Not a valid DOCX file")

    result = validate_resume_file(file_path)

    assert result.is_valid is False


# ----------------------------------------------------------
# TEST 7: Accept a structurally valid DOCX package
# ----------------------------------------------------------

def test_accept_valid_docx_structure(tmp_path):

    file_path = tmp_path / "sample.docx"

    # Create a minimal ZIP package containing the
    # essential DOCX structure.
    # This tests structural validation, not full Word compatibility.

    with ZipFile(file_path, "w", ZIP_DEFLATED) as archive:

        archive.writestr(
            "[Content_Types].xml",
            "<Types></Types>"
        )

        archive.writestr(
            "word/document.xml",
            "<document></document>"
        )

    result = validate_resume_file(file_path)

    assert result.is_valid is True
    assert result.document_type == "docx"
