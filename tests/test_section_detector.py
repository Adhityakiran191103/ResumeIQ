
"""
ResumeIQ - SECTION DETECTOR TESTS

File: tests/test_section_detector.py
"""

import pytest

from document_processing.schemas import (
    DocumentType,
    ExtractedDocument,
)

from document_processing.section_detector import (
    SectionType,
    detect_heading,
    detect_resume_sections,
)


# ----------------------------------------------------------
# Helper: Create a sample extracted document
# ----------------------------------------------------------

def create_sample_document(text):

    return ExtractedDocument(
        file_name="sample_resume.docx",
        document_type=DocumentType.DOCX,
        full_text=text,
        extraction_success=True,
    )


# ----------------------------------------------------------
# TEST 1: Detect common headings
# ----------------------------------------------------------

@pytest.mark.parametrize(
    "heading, expected",
    [
        ("TECHNICAL SKILLS", SectionType.SKILLS),
        ("Work Experience", SectionType.EXPERIENCE),
        ("EDUCATION", SectionType.EDUCATION),
        ("Projects", SectionType.PROJECTS),
        ("Certifications", SectionType.CERTIFICATIONS),
    ],
)
def test_detect_common_headings(heading, expected):

    assert detect_heading(heading) == expected


# ----------------------------------------------------------
# TEST 2: Detect numbered headings
# ----------------------------------------------------------

def test_detect_numbered_heading():

    assert (
        detect_heading("1. Professional Summary")
        == SectionType.SUMMARY
    )


# ----------------------------------------------------------
# TEST 3: Detect multiple resume sections
# ----------------------------------------------------------

def test_detect_multiple_sections():

    text = """
ADHITYA KIRAN
aditya@example.com

PROFESSIONAL SUMMARY
Aspiring Data Engineer.

TECHNICAL SKILLS
Python, SQL, AWS.

WORK EXPERIENCE
Data Analyst Intern.

EDUCATION
Bachelor of Computer Applications.
"""

    document = create_sample_document(text)

    result = detect_resume_sections(document)

    assert result.success is True

    detected_types = {
        section.section_type
        for section in result.sections
    }

    assert SectionType.CONTACT in detected_types
    assert SectionType.SUMMARY in detected_types
    assert SectionType.SKILLS in detected_types
    assert SectionType.EXPERIENCE in detected_types
    assert SectionType.EDUCATION in detected_types


# ----------------------------------------------------------
# TEST 4: Preserve section content
# ----------------------------------------------------------

def test_section_content_is_preserved():

    text = """
TECHNICAL SKILLS
Python
SQL
Power BI
"""

    result = detect_resume_sections(
        create_sample_document(text)
    )

    skills_section = next(
        section
        for section in result.sections
        if section.section_type == SectionType.SKILLS
    )

    assert "Python" in skills_section.content
    assert "SQL" in skills_section.content
    assert "Power BI" in skills_section.content


# ----------------------------------------------------------
# TEST 5: Handle empty documents
# ----------------------------------------------------------

def test_empty_document():

    result = detect_resume_sections(
        create_sample_document("")
    )

    assert result.success is False
    assert len(result.sections) == 0


# ----------------------------------------------------------
# TEST 6: Report missing important sections
# ----------------------------------------------------------

def test_missing_section_warnings():

    text = """
PROFESSIONAL SUMMARY
Python developer.
"""

    result = detect_resume_sections(
        create_sample_document(text)
    )

    assert any(
        "skills" in warning
        for warning in result.warnings
    )

    assert any(
        "experience" in warning
        for warning in result.warnings
    )
