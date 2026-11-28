
"""Tests for the unified resume analysis engine."""

import pytest

from resume_analysis.analyzer import (
    analyze_resume_text,
    analyze_resume_file_text,
)

from resume_analysis.schemas import ResumeAnalysisResult


def test_empty_resume_returns_failure():
    result = analyze_resume_text("")

    assert result.success is False
    assert result.profile is None
    assert result.errors


def test_non_string_input_returns_failure():
    result = analyze_resume_text(None)

    assert result.success is False
    assert result.errors


def test_basic_resume_returns_analysis_result():
    text = """
    Adhitya Kiran
    adhitya@example.com

    SKILLS
    Python, SQL, PostgreSQL

    EDUCATION
    Bachelor of Computer Applications
    ABC University

    PROJECTS
    Retail Analytics System
    Built a data analysis system using Python and SQL.
    """

    result = analyze_resume_text(
        text,
        file_name="sample_resume.txt",
    )

    assert isinstance(result, ResumeAnalysisResult)
    assert result.success is True
    assert result.profile is not None
    assert result.file_name == "sample_resume.txt"


def test_profile_contains_extracted_skills():
    text = """
    SKILLS
    Python, SQL, PostgreSQL
    """

    result = analyze_resume_text(text)

    assert result.profile is not None
    assert len(result.profile.skills) > 0


def test_profile_contains_contact_information():
    text = """
    Adhitya Kiran
    adhitya@example.com
    """

    result = analyze_resume_text(text)

    assert result.profile is not None
    assert result.profile.contact.email == "adhitya@example.com"


def test_file_name_is_normalized():
    result = analyze_resume_text(
        "Python developer",
        file_name="folder/sample_resume.pdf",
    )

    assert result.file_name == "sample_resume.pdf"


def test_analysis_version_is_present():
    result = analyze_resume_text("Python developer")

    assert result.analysis_version == "1.0.0"


def test_file_text_entry_point():
    result = analyze_resume_file_text(
        file_name="resume.pdf",
        extracted_text="Skills\nPython, SQL",
    )

    assert result.success is True
    assert result.file_name == "resume.pdf"


def test_profile_defaults_are_available():
    result = analyze_resume_text("Python developer")

    assert result.profile is not None
    assert isinstance(result.profile.skills, list)
    assert isinstance(result.profile.experience, list)
    assert isinstance(result.profile.education, list)
    assert isinstance(result.profile.projects, list)
    assert isinstance(result.profile.certifications, list)


def test_empty_whitespace_resume_returns_failure():
    result = analyze_resume_text("     \n   ")

    assert result.success is False
    assert result.profile is None
