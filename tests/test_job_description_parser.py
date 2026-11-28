
"""
Tests for Job Description Parser.
"""

import pytest

from job_analysis.job_description_parser import (
    MAX_JOB_DESCRIPTION_LENGTH,
    validate_job_description_text,
    normalize_job_description,
    parse_job_description,
)

from job_analysis.schemas import JobAnalysisResult


# ---------------------------------------------------------
# 1. Input validation tests
# ---------------------------------------------------------

def test_valid_job_description():
    text = "We are looking for a Python developer."

    assert validate_job_description_text(text) == []


def test_empty_input():
    errors = validate_job_description_text("")

    assert len(errors) == 1


def test_whitespace_only_input():
    errors = validate_job_description_text("   \n   ")

    assert len(errors) == 1


def test_non_string_input():
    errors = validate_job_description_text(123)

    assert errors == [
        "Job description must be provided as text."
    ]


def test_excessively_large_input():
    text = "A" * (MAX_JOB_DESCRIPTION_LENGTH + 1)

    errors = validate_job_description_text(text)

    assert "maximum" in errors[0]


def test_input_without_meaningful_characters():
    errors = validate_job_description_text("!@#$%^&*")

    assert "meaningful text" in errors[0]


# ---------------------------------------------------------
# 2. Normalization tests
# ---------------------------------------------------------

def test_normalize_multiple_spaces():
    result = normalize_job_description(
        "Python     Developer"
    )

    assert result == "Python Developer"


def test_normalize_windows_line_endings():
    result = normalize_job_description(
        "Python Developer\r\nSQL Engineer"
    )

    assert result == "Python Developer\nSQL Engineer"


def test_normalize_old_mac_line_endings():
    result = normalize_job_description(
        "Python Developer\rSQL Engineer"
    )

    assert result == "Python Developer\nSQL Engineer"


def test_normalize_excessive_blank_lines():
    result = normalize_job_description(
        "Python Developer\n\n\n\nSQL Engineer"
    )

    assert result == "Python Developer\n\nSQL Engineer"


def test_normalize_removes_null_bytes():
    result = normalize_job_description(
        "Python\x00 Developer"
    )

    assert result == "Python Developer"


def test_normalize_preserves_technical_terms():
    text = "Python, SQL, PostgreSQL, AWS and Docker"

    result = normalize_job_description(text)

    assert "PostgreSQL" in result
    assert "AWS" in result
    assert "Docker" in result


def test_normalize_preserves_bullet_points():
    text = "Responsibilities:\n• Develop APIs\n• Analyze data"

    result = normalize_job_description(text)

    assert "• Develop APIs" in result
    assert "• Analyze data" in result


def test_normalize_preserves_paragraphs():
    text = "First paragraph.\n\nSecond paragraph."

    result = normalize_job_description(text)

    assert "\n\n" in result


def test_normalize_rejects_non_string():
    with pytest.raises(TypeError):
        normalize_job_description(123)


# ---------------------------------------------------------
# 3. Main parser tests
# ---------------------------------------------------------

def test_parse_valid_job_description():
    text = """
    Data Engineer

    Requirements:
    Python, SQL, PostgreSQL and AWS.
    """

    result = parse_job_description(text)

    assert isinstance(result, JobAnalysisResult)
    assert result.success is True
    assert result.job is not None


def test_parser_preserves_original_source_text():
    text = "Python Developer   "

    result = parse_job_description(text)

    assert result.job is not None
    assert result.job.source_text == text.strip()


def test_parser_stores_normalized_description():
    text = "Python     Developer"

    result = parse_job_description(text)

    assert result.job is not None
    assert result.job.description == "Python Developer"


def test_parser_returns_failure_for_empty_input():
    result = parse_job_description("")

    assert result.success is False
    assert result.job is None
    assert len(result.errors) > 0


def test_parser_returns_failure_for_non_string():
    result = parse_job_description(None)

    assert result.success is False
    assert result.job is None


def test_parser_preserves_unicode():
    text = "Développeur Python – expérience en données"

    result = parse_job_description(text)

    assert result.success is True
    assert "Développeur" in result.job.description


def test_parser_returns_empty_warnings_for_valid_input():
    result = parse_job_description(
        "Looking for a Python developer."
    )

    assert result.success is True
    assert result.warnings == []
    assert result.errors == []
