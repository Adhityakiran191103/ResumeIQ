
import pytest
from pydantic import ValidationError

from ai_engine.improvement.schemas import (
    ImprovementType,
    ImprovementPriority,
    ImprovementStatus,
    ContentImprovement,
    SectionImprovement,
    ResumeImprovementResult,
)


def create_improvement():
    """Create a valid sample improvement."""

    return ContentImprovement(
        improvement_type=ImprovementType.BULLET_POINT,
        original_text="Worked with Python and SQL.",
        improved_text=(
            "Used Python and SQL to perform structured "
            "data analysis."
        ),
        reason="Improves clarity and action-oriented wording.",
        priority=ImprovementPriority.HIGH,
        source_evidence=[
            "Python",
            "SQL",
            "Data analysis",
        ],
        related_requirement="Python and SQL",
    )


def test_create_content_improvement():
    result = create_improvement()

    assert result.improvement_type == ImprovementType.BULLET_POINT
    assert result.priority == ImprovementPriority.HIGH
    assert result.status == ImprovementStatus.SUGGESTED


def test_content_improvement_has_source_evidence():
    result = create_improvement()

    assert "Python" in result.source_evidence
    assert "SQL" in result.source_evidence


def test_content_improvement_rejects_empty_original_text():
    with pytest.raises(ValidationError):
        ContentImprovement(
            improvement_type=ImprovementType.BULLET_POINT,
            original_text="",
            improved_text="Improved description.",
            reason="Improves clarity.",
        )


def test_content_improvement_rejects_empty_improved_text():
    with pytest.raises(ValidationError):
        ContentImprovement(
            improvement_type=ImprovementType.BULLET_POINT,
            original_text="Original description.",
            improved_text="",
            reason="Improves clarity.",
        )


def test_content_improvement_rejects_unchanged_text():
    with pytest.raises(
        ValidationError,
        match="Improved text must differ",
    ):
        ContentImprovement(
            improvement_type=ImprovementType.BULLET_POINT,
            original_text="Worked with Python.",
            improved_text="Worked with Python.",
            reason="Improves clarity.",
        )


def test_create_section_improvement():
    improvement = create_improvement()

    section = SectionImprovement(
        section_name="Work Experience",
        original_content="Worked with Python and SQL.",
        improved_content=(
            "Used Python and SQL to perform structured data analysis."
        ),
        improvements=[improvement],
    )

    assert section.section_name == "Work Experience"
    assert len(section.improvements) == 1


def test_create_successful_resume_improvement_result():
    improvement = create_improvement()

    result = ResumeImprovementResult(
        success=True,
        file_name="resume.pdf",
        overall_summary="Resume content improvements generated.",
        improvements=[improvement],
    )

    assert result.success is True
    assert result.file_name == "resume.pdf"
    assert len(result.improvements) == 1


def test_failed_result_requires_error():
    with pytest.raises(
        ValidationError,
        match="must contain at least one error",
    ):
        ResumeImprovementResult(
            success=False,
            file_name="resume.pdf",
        )


def test_successful_result_rejects_errors():
    with pytest.raises(
        ValidationError,
        match="cannot contain errors",
    ):
        ResumeImprovementResult(
            success=True,
            file_name="resume.pdf",
            errors=["Unexpected processing error."],
        )


def test_improvement_status_can_be_updated():
    result = create_improvement()

    updated = result.model_copy(
        update={"status": ImprovementStatus.ACCEPTED}
    )

    assert updated.status == ImprovementStatus.ACCEPTED
