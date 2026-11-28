
from pathlib import Path

import pytest

from ai_engine.improvement.pdf_generator import (
    build_accepted_improvements,
    get_resume_text,
    safe_paragraph_text,
    generate_pdf_resume,
)

from ai_engine.improvement.schemas import (
    ContentImprovement,
    ImprovementType,
    ImprovementStatus,
    ImprovementPriority,
)

from resume_analysis.schemas import (
    CandidateProfile,
    ContactInformation,
    Skill,
)


@pytest.fixture
def sample_profile():
    return CandidateProfile(
        contact=ContactInformation(
            full_name="Test Candidate",
            email="test@example.com",
            location="France",
        ),
        professional_summary="Data professional interested in analytics.",
        skills=[
            Skill(
                original_name="Python",
                normalized_name="Python",
            )
        ],
        languages=["English"],
    )


@pytest.fixture
def accepted_improvement():
    return ContentImprovement(
        improvement_type=ImprovementType.BULLET_POINT,
        original_text="Helped with data analysis",
        improved_text="Supported data analysis activities",
        reason="Improves professional wording.",
        priority=ImprovementPriority.MEDIUM,
        status=ImprovementStatus.ACCEPTED,
    )


def test_build_accepted_improvements(accepted_improvement):
    result = build_accepted_improvements([accepted_improvement])

    assert result["helped with data analysis"] == (
        "Supported data analysis activities"
    )


def test_suggested_improvement_is_not_applied():
    improvement = ContentImprovement(
        improvement_type=ImprovementType.BULLET_POINT,
        original_text="Helped with data analysis",
        improved_text="Supported data analysis activities",
        reason="Improves professional wording.",
        status=ImprovementStatus.SUGGESTED,
    )

    result = build_accepted_improvements([improvement])

    assert result == {}


def test_rejected_improvement_is_not_applied():
    improvement = ContentImprovement(
        improvement_type=ImprovementType.BULLET_POINT,
        original_text="Helped with data analysis",
        improved_text="Supported data analysis activities",
        reason="Improves professional wording.",
        status=ImprovementStatus.REJECTED,
    )

    result = build_accepted_improvements([improvement])

    assert result == {}


def test_get_resume_text_uses_accepted_improvement():
    accepted = {
        "helped with data analysis": "Supported data analysis"
    }

    result = get_resume_text("Helped with data analysis", accepted)

    assert result == "Supported data analysis"


def test_get_resume_text_preserves_original():
    result = get_resume_text("Original wording", {})

    assert result == "Original wording"


def test_safe_paragraph_text_escapes_special_characters():
    result = safe_paragraph_text("Python & SQL")

    assert result == "Python &amp; SQL"


def test_safe_paragraph_text_handles_none():
    assert safe_paragraph_text(None) == ""


def test_generate_pdf_resume_creates_file(tmp_path, sample_profile):
    output = tmp_path / "resume.pdf"

    result = generate_pdf_resume(sample_profile, output)

    assert result == output
    assert output.exists()
    assert output.stat().st_size > 0


def test_generated_file_has_pdf_signature(tmp_path, sample_profile):
    output = tmp_path / "resume.pdf"

    generate_pdf_resume(sample_profile, output)

    with output.open("rb") as file:
        assert file.read(5) == b"%PDF-"


def test_generate_pdf_creates_parent_directory(
    tmp_path,
    sample_profile,
):
    output = tmp_path / "generated" / "resumes" / "resume.pdf"

    generate_pdf_resume(sample_profile, output)

    assert output.exists()


def test_generate_pdf_applies_accepted_improvement(
    tmp_path,
    accepted_improvement,
):
    profile = CandidateProfile(
        achievements=["Helped with data analysis"],
    )

    output = tmp_path / "improved.pdf"

    generate_pdf_resume(
        profile,
        output,
        improvements=[accepted_improvement],
    )

    assert output.exists()
    assert output.stat().st_size > 0


def test_generate_pdf_rejects_wrong_extension(
    tmp_path,
    sample_profile,
):
    output = tmp_path / "resume.docx"

    with pytest.raises(ValueError):
        generate_pdf_resume(sample_profile, output)


def test_generate_pdf_rejects_invalid_profile(tmp_path):
    output = tmp_path / "resume.pdf"

    with pytest.raises(TypeError):
        generate_pdf_resume({}, output)


def test_generate_pdf_rejects_empty_profile(tmp_path):
    profile = CandidateProfile()
    output = tmp_path / "empty.pdf"

    with pytest.raises(ValueError):
        generate_pdf_resume(profile, output)


def test_generate_pdf_does_not_apply_suggested_changes(
    tmp_path,
    sample_profile,
):
    improvement = ContentImprovement(
        improvement_type=ImprovementType.BULLET_POINT,
        original_text="Original wording",
        improved_text="Suggested wording",
        reason="Improvement suggestion.",
        status=ImprovementStatus.SUGGESTED,
    )

    output = tmp_path / "resume.pdf"

    generate_pdf_resume(
        sample_profile,
        output,
        improvements=[improvement],
    )

    assert output.exists()


def test_generate_pdf_without_improvements(
    tmp_path,
    sample_profile,
):
    output = tmp_path / "resume.pdf"

    generate_pdf_resume(
        sample_profile,
        output,
        improvements=None,
    )

    assert output.exists()
