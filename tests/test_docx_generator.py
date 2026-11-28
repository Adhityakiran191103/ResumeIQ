
"""
Tests for DOCX Resume Generator
--------------------------------
Validates Word document generation, content preservation,
approved improvements and invalid inputs.
"""

import pytest

from docx import Document

from resume_analysis.schemas import (
    CandidateProfile,
    ContactInformation,
    Skill,
    SkillCategory,
    Experience,
    Education,
    Project,
    Certification,
)

from ai_engine.improvement.schemas import (
    ContentImprovement,
    ImprovementType,
    ImprovementStatus,
)

from ai_engine.improvement.docx_generator import (
    configure_document,
    build_accepted_improvements,
    get_resume_text,
    generate_docx_resume,
)


# =========================================================
# 1. TEST FIXTURES
# =========================================================

@pytest.fixture
def sample_profile():

    return CandidateProfile(
        contact=ContactInformation(
            full_name="Adhitya Kiran",
            email="adhitya@example.com",
            phone="+33123456789",
            location="France",
            linkedin_url="https://linkedin.com/in/example",
            github_url="https://github.com/example",
        ),
        professional_summary=(
            "Data enthusiast with experience in Python and SQL."
        ),
        skills=[
            Skill(
                original_name="Python",
                normalized_name="Python",
                category=SkillCategory.PROGRAMMING,
            ),
            Skill(
                original_name="SQL",
                normalized_name="SQL",
                category=SkillCategory.DATABASE,
            ),
        ],
        experience=[
            Experience(
                job_title="Data Analyst Intern",
                company="ABC Company",
                location="France",
                start_date="2025",
                end_date="2026",
                responsibilities=[
                    "Helped with SQL reporting",
                ],
                achievements=[
                    "Worked on reporting automation",
                ],
            )
        ],
        education=[
            Education(
                degree="Bachelor of Computer Applications",
                institution="ABC University",
                field_of_study="Computer Applications",
                start_date="2021",
                end_date="2024",
            )
        ],
        projects=[
            Project(
                project_name="Retail Analytics",
                description="Retail sales analysis project.",
                technologies=["Python", "Pandas", "SQL"],
                responsibilities=[
                    "Worked on retail sales analysis",
                ],
                outcomes=[
                    "Reduced processing time by 25%",
                ],
            )
        ],
        certifications=[
            Certification(
                certification_name="Python Certification",
                issuing_organization="ABC Institute",
                issue_date="2025",
            )
        ],
        languages=["English", "French"],
        achievements=[
            "Completed a data analytics project.",
        ],
    )


@pytest.fixture
def accepted_improvement():

    return ContentImprovement(
        improvement_type=ImprovementType.BULLET_POINT,
        original_text="Helped with SQL reporting",
        improved_text="Supported SQL reporting.",
        reason="Improved wording.",
        source_evidence=["Helped with SQL reporting"],
        status=ImprovementStatus.ACCEPTED,
    )


# =========================================================
# 2. DOCUMENT CONFIGURATION TESTS
# =========================================================

def test_configure_document():

    document = Document()

    configure_document(document)

    section = document.sections[0]

    assert section.top_margin.inches == pytest.approx(0.55)
    assert section.bottom_margin.inches == pytest.approx(0.55)


# =========================================================
# 3. IMPROVEMENT LOOKUP TESTS
# =========================================================

def test_build_accepted_improvements(accepted_improvement):

    results = build_accepted_improvements(
        [accepted_improvement]
    )

    assert (
        results["helped with sql reporting"]
        == "Supported SQL reporting."
    )


def test_rejected_improvements_are_not_applied(
    accepted_improvement,
):

    rejected = accepted_improvement.model_copy(
        update={
            "status": ImprovementStatus.REJECTED
        }
    )

    results = build_accepted_improvements([rejected])

    assert results == {}


def test_suggested_improvements_are_not_applied(
    accepted_improvement,
):

    suggested = accepted_improvement.model_copy(
        update={
            "status": ImprovementStatus.SUGGESTED
        }
    )

    results = build_accepted_improvements([suggested])

    assert results == {}


def test_get_resume_text_uses_accepted_improvement():

    mapping = {
        "helped with sql reporting": "Supported SQL reporting."
    }

    result = get_resume_text(
        "Helped with SQL reporting",
        mapping,
    )

    assert result == "Supported SQL reporting."


def test_get_resume_text_preserves_original():

    result = get_resume_text(
        "Original resume content",
        {},
    )

    assert result == "Original resume content"


def test_get_resume_text_handles_none():

    result = get_resume_text(None, {})

    assert result is None


# =========================================================
# 4. DOCUMENT GENERATION TESTS
# =========================================================

def test_generate_docx_resume_creates_file(
    tmp_path,
    sample_profile,
):

    output_path = tmp_path / "resume.docx"

    result = generate_docx_resume(
        sample_profile,
        output_path,
    )

    assert result.exists()
    assert result.suffix == ".docx"


def test_generated_document_can_be_opened(
    tmp_path,
    sample_profile,
):

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
    )

    document = Document(output_path)

    assert document is not None


def test_generated_document_contains_candidate_name(
    tmp_path,
    sample_profile,
):

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
    )

    document = Document(output_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )

    assert "ADHITYA KIRAN" in text


def test_generated_document_contains_contact_information(
    tmp_path,
    sample_profile,
):

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
    )

    document = Document(output_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )

    assert "adhitya@example.com" in text
    assert "+33123456789" in text


def test_generated_document_contains_summary(
    tmp_path,
    sample_profile,
):

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
    )

    document = Document(output_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )

    assert "Data enthusiast" in text


def test_generated_document_contains_skills(
    tmp_path,
    sample_profile,
):

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
    )

    document = Document(output_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )

    assert "Python" in text
    assert "SQL" in text


def test_generated_document_contains_experience(
    tmp_path,
    sample_profile,
):

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
    )

    document = Document(output_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )

    assert "Data Analyst Intern" in text
    assert "ABC Company" in text


def test_generated_document_contains_projects(
    tmp_path,
    sample_profile,
):

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
    )

    document = Document(output_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )

    assert "Retail Analytics" in text
    assert "Pandas" in text


def test_generated_document_contains_education(
    tmp_path,
    sample_profile,
):

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
    )

    document = Document(output_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )

    assert "ABC University" in text
    assert "Bachelor of Computer Applications" in text


def test_generated_document_contains_certifications(
    tmp_path,
    sample_profile,
):

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
    )

    document = Document(output_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )

    assert "Python Certification" in text


def test_generated_document_contains_languages(
    tmp_path,
    sample_profile,
):

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
    )

    document = Document(output_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )

    assert "English" in text
    assert "French" in text


# =========================================================
# 5. ACCEPTED IMPROVEMENT INTEGRATION TESTS
# =========================================================

def test_accepted_improvement_is_applied(
    tmp_path,
    sample_profile,
    accepted_improvement,
):

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
        improvements=[accepted_improvement],
    )

    document = Document(output_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )

    assert "Supported SQL reporting." in text
    assert "Helped with SQL reporting" not in text


def test_suggested_improvement_is_not_applied(
    tmp_path,
    sample_profile,
    accepted_improvement,
):

    suggested = accepted_improvement.model_copy(
        update={
            "status": ImprovementStatus.SUGGESTED
        }
    )

    output_path = tmp_path / "resume.docx"

    generate_docx_resume(
        sample_profile,
        output_path,
        improvements=[suggested],
    )

    document = Document(output_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )

    assert "Helped with SQL reporting" in text
    assert "Supported SQL reporting." not in text


# =========================================================
# 6. INPUT VALIDATION TESTS
# =========================================================

def test_rejects_invalid_profile(tmp_path):

    with pytest.raises(TypeError):

        generate_docx_resume(
            "invalid profile",
            tmp_path / "resume.docx",
        )


def test_rejects_invalid_extension(
    tmp_path,
    sample_profile,
):

    with pytest.raises(ValueError):

        generate_docx_resume(
            sample_profile,
            tmp_path / "resume.pdf",
        )


def test_rejects_invalid_output_path(
    sample_profile,
):

    with pytest.raises(TypeError):

        generate_docx_resume(
            sample_profile,
            123,
        )


def test_rejects_invalid_improvements(
    tmp_path,
    sample_profile,
):

    with pytest.raises(TypeError):

        generate_docx_resume(
            sample_profile,
            tmp_path / "resume.docx",
            improvements="invalid",
        )


def test_empty_profile_generates_valid_document(
    tmp_path,
):

    profile = CandidateProfile()

    output_path = tmp_path / "empty_resume.docx"

    result = generate_docx_resume(
        profile,
        output_path,
    )

    assert result.exists()

    document = Document(output_path)

    assert document is not None


def test_output_directory_is_created(
    tmp_path,
    sample_profile,
):

    output_path = (
        tmp_path / "generated" / "documents" / "resume.docx"
    )

    result = generate_docx_resume(
        sample_profile,
        output_path,
    )

    assert result.exists()
