
"""
Tests for the ResumeIQ frontend resume processing service.

These tests mock Phase 2 and Phase 3 so that the integration
logic can be tested independently.
"""

from types import SimpleNamespace

from frontend.services import resume_service


def test_rejects_empty_file():
    result = resume_service.process_uploaded_resume(
        "resume.pdf",
        b"",
    )

    assert result["success"] is False
    assert result["failed_stage"] == "input_validation"


def test_rejects_unsupported_file():
    result = resume_service.process_uploaded_resume(
        "resume.txt",
        b"Some text",
    )

    assert result["success"] is False
    assert result["failed_stage"] == "input_validation"


def test_rejects_invalid_filename():
    result = resume_service.process_uploaded_resume(
        "",
        b"some content",
    )

    assert result["success"] is False
    assert result["failed_stage"] == "input_validation"


def test_successful_resume_processing(monkeypatch):
    # Mock Phase 2 document-processing output.
    mock_document = SimpleNamespace(
        full_text="John Doe\nPython Developer\nSkills: Python, SQL",
        warnings=[],
    )

    mock_processing_result = SimpleNamespace(
        success=True,
        document=mock_document,
        error=None,
        failed_stage=None,
    )

    monkeypatch.setattr(
        resume_service,
        "process_resume",
        lambda file_path: mock_processing_result,
    )

    # Mock Phase 3 analysis output.
    mock_profile = SimpleNamespace(
        contact=SimpleNamespace(full_name="John Doe"),
        skills=[],
    )

    mock_analysis_result = SimpleNamespace(
        success=True,
        profile=mock_profile,
        warnings=[],
        errors=[],
    )

    def mock_analyzer(**kwargs):
        assert kwargs["file_name"] == "resume.pdf"
        assert "Python Developer" in kwargs["extracted_text"]
        return mock_analysis_result

    monkeypatch.setattr(
        resume_service,
        "analyze_resume_file_text",
        mock_analyzer,
    )

    # Execute the integration service.
    result = resume_service.process_uploaded_resume(
        "resume.pdf",
        b"%PDF-1.7 mock content",
    )

    assert result["success"] is True
    assert result["file_name"] == "resume.pdf"
    assert result["document"] is mock_document
    assert result["profile"] is mock_profile


def test_handles_document_processing_failure(monkeypatch):
    mock_processing_result = SimpleNamespace(
        success=False,
        document=None,
        error="Invalid PDF document",
        failed_stage="pdf_extraction",
    )

    monkeypatch.setattr(
        resume_service,
        "process_resume",
        lambda file_path: mock_processing_result,
    )

    result = resume_service.process_uploaded_resume(
        "resume.pdf",
        b"%PDF-1.7 mock content",
    )

    assert result["success"] is False
    assert result["error"] == "Invalid PDF document"
    assert result["failed_stage"] == "pdf_extraction"
