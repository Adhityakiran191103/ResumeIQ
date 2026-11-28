
"""
ResumeIQ - EXTRACTION QUALITY TESTS

File: tests/test_quality_evaluator.py
"""

from document_processing.schemas import (
    DocumentType,
    ExtractedDocument,
    DocumentBlock,
)

from document_processing.quality_evaluator import (
    evaluate_extraction_quality,
)


# ----------------------------------------------------------
# TEST 1: Create a well-structured sample resume
# ----------------------------------------------------------

def create_good_resume():

    text = """
ADHITYA KIRAN
aditya@example.com

PROFESSIONAL SUMMARY
Data Engineer with experience in Python, SQL and AWS.
Experienced in data pipelines, analytics and databases.

TECHNICAL SKILLS
Python, SQL, AWS, Power BI, PostgreSQL.

WORK EXPERIENCE
Data Analyst Intern at ABC Company.
Developed reports and analyzed business datasets.

PROJECTS
Retail Intelligence System.
Created an analytics pipeline using Python.

EDUCATION
Bachelor of Computer Applications.
"""

    blocks = [
        DocumentBlock(
            block_type="paragraph",
            text=line,
            sequence_index=index,
        )
        for index, line in enumerate(
            text.splitlines()
        )
        if line.strip()
    ]

    return ExtractedDocument(
        file_name="good_resume.docx",
        document_type=DocumentType.DOCX,
        full_text=text,
        blocks=blocks,
        extraction_success=True,
    )


# ----------------------------------------------------------
# TEST 2: Evaluate a document with meaningful content
# ----------------------------------------------------------

def test_good_resume_quality():

    result = evaluate_extraction_quality(
        create_good_resume()
    )

    assert result.score > 0
    assert result.score <= 100
    assert result.word_count > 0
    assert result.character_count > 0


# ----------------------------------------------------------
# TEST 3: Confirm important sections are identified
# ----------------------------------------------------------

def test_required_sections_are_detected():

    result = evaluate_extraction_quality(
        create_good_resume()
    )

    assert "skills" in result.detected_sections
    assert "experience" in result.detected_sections
    assert "education" in result.detected_sections

    assert result.missing_sections == []


# ----------------------------------------------------------
# TEST 4: Handle an empty document
# ----------------------------------------------------------

def test_empty_document_quality():

    document = ExtractedDocument(
        file_name="empty.pdf",
        document_type=DocumentType.PDF,
        full_text="",
        extraction_success=False,
    )

    result = evaluate_extraction_quality(document)

    assert result.score == 0
    assert result.quality_label == "Poor"
    assert result.word_count == 0


# ----------------------------------------------------------
# TEST 5: Identify missing required sections
# ----------------------------------------------------------

def test_missing_sections_are_reported():

    document = ExtractedDocument(
        file_name="incomplete.docx",
        document_type=DocumentType.DOCX,
        full_text="""
PROFESSIONAL SUMMARY
Python developer.
""",
        extraction_success=True,
    )

    result = evaluate_extraction_quality(document)

    assert "skills" in result.missing_sections
    assert "experience" in result.missing_sections
    assert "education" in result.missing_sections


# ----------------------------------------------------------
# TEST 6: Score remains within valid boundaries
# ----------------------------------------------------------

def test_quality_score_is_within_boundaries():

    result = evaluate_extraction_quality(
        create_good_resume()
    )

    assert 0 <= result.score <= 100
