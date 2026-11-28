
"""
Tests for the Contextual Resume Analyzer.

These tests verify:
- Sentence splitting
- Action verb extraction
- Measurable outcome extraction
- Contextual skill extraction
- Skill usage classification
- Sentence-level analysis
- Resume-level analysis
- Evidence preservation
"""

import pytest

from resume_analysis.contextual_analyzer import (
    split_sentences,
    extract_action_verbs,
    extract_measurable_outcomes,
    extract_contextual_skills,
    classify_skill_usage,
    analyze_sentence,
    build_skill_contexts,
    analyze_resume_context,
)


# ---------------------------------------------------------
# 1. Sentence splitting tests
# ---------------------------------------------------------

def test_split_sentences():
    text = "Developed a Python model. Analyzed the results."

    result = split_sentences(text)

    assert len(result) == 2
    assert result[0] == "Developed a Python model."
    assert result[1] == "Analyzed the results."


def test_split_empty_text():
    assert split_sentences("") == []


# ---------------------------------------------------------
# 2. Action verb extraction tests
# ---------------------------------------------------------

def test_extract_action_verbs():
    result = extract_action_verbs(
        "Developed and deployed a Python application."
    )

    assert "developed" in result
    assert "deployed" in result


def test_extract_action_verbs_without_actions():
    assert extract_action_verbs("Python and SQL.") == []


def test_duplicate_action_verbs_are_removed():
    result = extract_action_verbs(
        "Developed and developed a Python application."
    )

    assert result.count("developed") == 1


# ---------------------------------------------------------
# 3. Measurable outcome tests
# ---------------------------------------------------------

def test_extract_percentage_outcome():
    result = extract_measurable_outcomes(
        "Improved accuracy by 18%."
    )

    assert len(result) == 1


def test_no_measurable_outcome():
    result = extract_measurable_outcomes(
        "Developed a machine learning model."
    )

    assert result == []


def test_multiple_measurable_patterns():
    result = extract_measurable_outcomes(
        "Processed 10000 records and reduced processing time by 25%."
    )

    assert len(result) == 1


# ---------------------------------------------------------
# 4. Contextual skill extraction tests
# ---------------------------------------------------------

def test_extract_contextual_python():
    result = extract_contextual_skills(
        "Developed an application using Python."
    )

    assert "python" in result


def test_extract_contextual_sql():
    result = extract_contextual_skills(
        "Created database queries using SQL."
    )

    assert "sql" in result


def test_multiple_skills_in_sentence():
    result = extract_contextual_skills(
        "Built a data pipeline using Python, SQL and PostgreSQL."
    )

    assert "python" in result
    assert "sql" in result
    assert "postgresql" in result


# ---------------------------------------------------------
# 5. Skill usage classification tests
# ---------------------------------------------------------

def test_classify_learning():
    result = classify_skill_usage(
        "Currently learning Python."
    )

    assert result == "learning"


def test_classify_practical_use():
    result = classify_skill_usage(
        "Developed a Python application."
    )

    assert result == "practical_use"


def test_classify_mentioned():
    result = classify_skill_usage(
        "Python and SQL."
    )

    assert result == "mentioned"


# ---------------------------------------------------------
# 6. Sentence-level analysis tests
# ---------------------------------------------------------

def test_analyze_sentence():
    result = analyze_sentence(
        "Developed a Python model with 95% accuracy."
    )

    assert "developed" in result.action_verbs
    assert "python" in result.technologies
    assert result.has_measurable_result is True


# ---------------------------------------------------------
# 7. Skill context building tests
# ---------------------------------------------------------

def test_build_skill_contexts():
    analysis = analyze_sentence(
        "Developed a Python application."
    )

    result = build_skill_contexts([analysis])

    assert len(result) >= 1
    assert result[0].skill == "python"
    assert result[0].usage_type == "practical_use"


# ---------------------------------------------------------
# 8. Complete resume context analysis tests
# ---------------------------------------------------------

def test_analyze_resume_context():
    text = (
        "Developed a Python model. "
        "Improved prediction accuracy by 18%."
    )

    result = analyze_resume_context(text)

    assert len(result.sentences) == 2
    assert "developed" in result.action_verbs
    assert len(result.measurable_outcomes) == 1


def test_empty_resume_context():
    result = analyze_resume_context("")

    assert result.sentences == []
    assert result.skill_contexts == []
    assert result.warnings


# ---------------------------------------------------------
# 9. Evidence preservation tests
# ---------------------------------------------------------

def test_resume_context_preserves_evidence():
    text = "Developed a Python application."

    result = analyze_resume_context(text)

    assert result.skill_contexts[0].evidence == text


# ---------------------------------------------------------
# 10. Additional contextual analysis tests
# ---------------------------------------------------------

def test_contextual_analysis_without_recognized_skills():
    result = analyze_resume_context(
        "Managed a team and delivered the project."
    )

    assert result.skill_contexts == []

    assert any(
        "technologies" in warning.lower()
        for warning in result.warnings
    )
