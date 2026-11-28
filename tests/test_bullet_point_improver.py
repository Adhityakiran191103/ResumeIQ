
import pytest

from ai_engine.improvement.bullet_point_improver import (
    normalize_bullet_point,
    identify_supported_requirement,
    improve_bullet_point,
    improve_bullet_points,
)

from ai_engine.improvement.schemas import (
    ImprovementType,
    ImprovementPriority,
)


# ---------------------------------------------------------
# NORMALIZATION TESTS
# ---------------------------------------------------------

def test_normalize_bullet_point():
    result = normalize_bullet_point(
        "  Worked   with Python   for analysis.  "
    )

    assert result == "Worked with Python for analysis."


def test_normalize_rejects_non_string():
    with pytest.raises(TypeError):
        normalize_bullet_point(123)


# ---------------------------------------------------------
# JOB REQUIREMENT ALIGNMENT TESTS
# ---------------------------------------------------------

def test_identify_supported_requirement():
    result = identify_supported_requirement(
        "Worked with Python and SQL.",
        ["Python", "AWS"],
    )

    assert result == "Python"


def test_identify_unsupported_requirement():
    result = identify_supported_requirement(
        "Worked with Python and SQL.",
        ["AWS", "Docker"],
    )

    assert result is None


def test_requirement_matching_is_case_insensitive():
    result = identify_supported_requirement(
        "Worked with PYTHON.",
        ["python"],
    )

    assert result == "python"


# ---------------------------------------------------------
# SINGLE BULLET IMPROVEMENT TESTS
# ---------------------------------------------------------

def test_improve_worked_with_bullet():
    result = improve_bullet_point(
        "Worked with Python and SQL for data analysis."
    )

    assert result is not None
    assert result.improved_text == (
        "Used Python and SQL to support data analysis."
    )


def test_improve_helped_with_bullet():
    result = improve_bullet_point(
        "Helped with report preparation."
    )

    assert result is not None
    assert result.improved_text == (
        "Supported report preparation."
    )


def test_improve_responsible_for_bullet():
    result = improve_bullet_point(
        "Responsible for database maintenance."
    )

    assert result is not None
    assert result.improved_text == (
        "Managed database maintenance."
    )


def test_improvement_contains_original_evidence():
    original = "Worked with Python for data analysis."

    result = improve_bullet_point(original)

    assert result is not None
    assert original in result.source_evidence


def test_improvement_preserves_technical_terms():
    result = improve_bullet_point(
        "Worked with Python and SQL for data analysis."
    )

    assert result is not None
    assert "Python" in result.improved_text
    assert "SQL" in result.improved_text


def test_improvement_has_correct_type_and_priority():
    result = improve_bullet_point(
        "Helped with report preparation."
    )

    assert result is not None
    assert result.improvement_type == ImprovementType.BULLET_POINT
    assert result.priority == ImprovementPriority.MEDIUM


def test_unsupported_bullet_returns_none():
    result = improve_bullet_point(
        "Developed a machine learning application."
    )

    assert result is None


def test_empty_bullet_is_rejected():
    with pytest.raises(ValueError, match="cannot be empty"):
        improve_bullet_point("   ")


def test_oversized_bullet_is_rejected():
    with pytest.raises(ValueError, match="maximum supported length"):
        improve_bullet_point("A" * 2001)


def test_job_requirement_is_linked_only_when_supported():
    result = improve_bullet_point(
        "Worked with Python for data analysis.",
        job_keywords=["Python", "AWS"],
    )

    assert result is not None
    assert result.related_requirement == "Python"


# ---------------------------------------------------------
# MULTIPLE BULLET IMPROVEMENT TESTS
# ---------------------------------------------------------

def test_improve_multiple_bullet_points():
    bullets = [
        "Worked with Python for data analysis.",
        "Helped with report preparation.",
        "Developed a machine learning application.",
    ]

    results = improve_bullet_points(bullets)

    assert len(results) == 2


def test_multiple_bullets_rejects_invalid_input():
    with pytest.raises(TypeError):
        improve_bullet_points("Not a list")


def test_empty_bullet_list():
    results = improve_bullet_points([])

    assert results == []
