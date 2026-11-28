
import pytest

from ai_engine.improvement.achievement_optimizer import (
    normalize_achievement,
    identify_action_verb,
    has_measurable_evidence,
    has_impact_language,
    improve_achievement_text,
    analyze_achievement,
    optimize_achievements,
)


def test_normalize_achievement():
    result = normalize_achievement("  •  Worked   on Python project  ")
    assert result == "Worked on Python project"


def test_identify_action_verb():
    assert identify_action_verb("Developed a Python application") == "developed"


def test_identify_action_verb_when_missing():
    assert identify_action_verb("Some experience with Python") is None


def test_detect_percentage_measurement():
    assert has_measurable_evidence("Reduced processing time by 25%")


def test_detect_quantity_measurement():
    assert has_measurable_evidence("Processed 500 records")


def test_no_measurement_detected():
    assert not has_measurable_evidence("Developed a Python application")


def test_detect_impact_language():
    assert has_impact_language("Improved the reporting process")


def test_no_impact_language_detected():
    assert not has_impact_language("Worked on a reporting project")


def test_improve_worked_on_phrase():
    result = improve_achievement_text(
        "Worked on a retail sales analysis project"
    )
    assert result == "Contributed to a retail sales analysis project."


def test_improve_helped_with_phrase():
    result = improve_achievement_text("Helped with data cleaning")
    assert result == "Supported data cleaning."


def test_improve_responsible_for_phrase():
    result = improve_achievement_text("Responsible for report preparation")
    assert result == "Handled report preparation."


def test_no_rewrite_for_already_clear_statement():
    result = improve_achievement_text(
        "Developed a Python application."
    )
    assert result is None


def test_original_evidence_is_preserved():
    original = "Worked on Python and SQL data analysis"
    result = analyze_achievement(original)

    assert "Python" in result.improved_text
    assert "SQL" in result.improved_text


def test_no_metrics_are_invented():
    result = analyze_achievement("Worked on a Python project")

    assert not result.has_measurable_evidence
    assert not any(
        character.isdigit() for character in result.improved_text
    )


def test_missing_measurement_generates_warning():
    result = analyze_achievement("Developed a Python application")

    assert any(
        "measurable evidence" in warning.lower()
        for warning in result.warnings
    )


def test_measurement_is_detected_in_analysis():
    result = analyze_achievement(
        "Reduced processing time by 25%"
    )

    assert result.has_measurable_evidence


def test_changes_made_is_true_when_rewritten():
    result = analyze_achievement("Worked on data analysis")

    assert result.changes_made is True


def test_changes_made_is_false_when_not_rewritten():
    result = analyze_achievement(
        "Developed a Python application."
    )

    assert result.changes_made is False


def test_empty_achievement_is_rejected():
    with pytest.raises(ValueError):
        analyze_achievement("   ")


def test_non_string_achievement_is_rejected():
    with pytest.raises(TypeError):
        analyze_achievement(123)


def test_achievement_over_2000_characters_is_rejected():
    with pytest.raises(ValueError):
        analyze_achievement("A" * 2001)


def test_optimize_multiple_achievements():
    results = optimize_achievements([
        "Worked on Python project",
        "Developed a data pipeline",
        "Helped with SQL reporting",
    ])

    assert len(results) == 3
    assert results[0].improved_text.startswith("Contributed to")
    assert results[1].improved_text.startswith("Developed")
    assert results[2].improved_text.startswith("Supported")


def test_optimize_empty_list():
    assert optimize_achievements([]) == []


def test_optimize_requires_list():
    with pytest.raises(TypeError):
        optimize_achievements("Worked on Python")


def test_result_preserves_original_text():
    original = "Worked on a machine learning project"

    result = analyze_achievement(original)

    assert result.original_text == original
