
"""
Integration tests for DOCX and PDF resume generation.

Verifies that both generators accept the same CandidateProfile
and produce valid output files.
"""

import zipfile

import pytest

from ai_engine.improvement import (
    generate_docx_resume,
    generate_pdf_resume,
)

from resume_analysis.schemas import (
    CandidateProfile,
    ContactInformation,
    Skill,
    Experience,
    Education,
    Project,
)


@pytest.fixture
def candidate_profile():
    """Create a realistic candidate profile for integration tests."""

    return CandidateProfile(
        contact=ContactInformation(
            full_name="Alex Johnson",
            email="alex@example.com",
            phone="+33123456789",
            location="France",
            linkedin_url="https://linkedin.com/in/alex",
            github_url="https://github.com/alex",
        ),
        professional_summary=(
            "Data professional with experience in Python and SQL."
        ),
        skills=[
            Skill(
                original_name="Python",
                normalized_name="Python",
            ),
            Skill(
                original_name="SQL",
                normalized_name="SQL",
            ),
        ],
        experience=[
            Experience(
                job_title="Data Analyst Intern",
                company="Example Company",
                start_date="2025",
                end_date="2026",
                responsibilities=[
                    "Worked with data analysis",
                ],
                technologies=["Python", "SQL"],
            )
        ],
        education=[
            Education(
                degree="Bachelor's Degree",
                institution="Example University",
                field_of_study="Computer Applications",
                end_date="2025",
            )
        ],
        projects=[
            Project(
                project_name="Sales Analytics",
                description="An analytical project using Python.",
                technologies=["Python", "Pandas"],
                outcomes=["Created sales analysis reports"],
            )
        ],
        languages=["English"],
        achievements=["Completed a data analytics project"],
    )


def test_generate_docx_from_candidate_profile(
    tmp_path,
    candidate_profile,
):
    output = tmp_path / "resume.docx"

    result = generate_docx_resume(
        candidate_profile,
        output,
    )

    assert result.exists()
    assert result.stat().st_size > 0
    assert zipfile.is_zipfile(result)


def test_generate_pdf_from_candidate_profile(
    tmp_path,
    candidate_profile,
):
    output = tmp_path / "resume.pdf"

    result = generate_pdf_resume(
        candidate_profile,
        output,
    )

    assert result.exists()
    assert result.stat().st_size > 0

    with result.open("rb") as file:
        assert file.read(5) == b"%PDF-"


def test_both_formats_can_be_generated_from_same_profile(
    tmp_path,
    candidate_profile,
):
    docx_path = tmp_path / "resume.docx"
    pdf_path = tmp_path / "resume.pdf"

    docx_result = generate_docx_resume(
        candidate_profile,
        docx_path,
    )

    pdf_result = generate_pdf_resume(
        candidate_profile,
        pdf_path,
    )

    assert docx_result.exists()
    assert pdf_result.exists()

    assert zipfile.is_zipfile(docx_result)

    with pdf_result.open("rb") as file:
        assert file.read(5) == b"%PDF-"


def test_generators_are_available_from_package():
    assert callable(generate_docx_resume)
    assert callable(generate_pdf_resume)
