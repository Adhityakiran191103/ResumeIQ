
"""Tests for job skill requirement extraction."""

import pytest

from job_analysis.requirement_extractor import (
    split_requirement_sentences,
    classify_requirement_level,
    map_requirement_category,
    extract_sentence_requirements,
    deduplicate_requirements,
    extract_skill_requirements,
)

from job_analysis.schemas import (
    JobSkillRequirement,
    RequirementLevel,
    RequirementCategory,
)

from resume_analysis.schemas import SkillCategory


# ---------------------------------------------------------
# Sentence splitting
# ---------------------------------------------------------

def test_split_empty_text():
    assert split_requirement_sentences("") == []


def test_split_whitespace_text():
    assert split_requirement_sentences("   \n  ") == []


def test_split_multiple_sentences():
    result = split_requirement_sentences(
        "Python is required. SQL is preferred."
    )

    assert len(result) == 2


def test_split_multiple_lines():
    result = split_requirement_sentences(
        "Python required\nSQL preferred"
    )

    assert len(result) == 2


# ---------------------------------------------------------
# Requirement classification
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "sentence",
    [
        "Python is preferred.",
        "Python is nice to have.",
        "Python knowledge is desirable.",
        "Python would be beneficial.",
    ],
)
def test_preferred_classification(sentence):
    assert (
        classify_requirement_level(sentence)
        == RequirementLevel.PREFERRED
    )


@pytest.mark.parametrize(
    "sentence",
    [
        "Python is optional.",
        "Python is not mandatory.",
        "Python is not required.",
    ],
)
def test_optional_classification(sentence):
    assert (
        classify_requirement_level(sentence)
        == RequirementLevel.OPTIONAL
    )


def test_default_classification_is_required():
    assert (
        classify_requirement_level("Strong Python knowledge.")
        == RequirementLevel.REQUIRED
    )


def test_optional_takes_priority_over_preferred():
    sentence = "Python is preferred but not required."

    assert (
        classify_requirement_level(sentence)
        == RequirementLevel.OPTIONAL
    )


# ---------------------------------------------------------
# Category mapping
# ---------------------------------------------------------

def test_soft_skill_mapping():
    assert (
        map_requirement_category(SkillCategory.SOFT_SKILLS)
        == RequirementCategory.SOFT_SKILL
    )


def test_other_skill_mapping():
    assert (
        map_requirement_category(SkillCategory.OTHER)
        == RequirementCategory.OTHER
    )


def test_programming_skill_mapping():
    assert (
        map_requirement_category(SkillCategory.PROGRAMMING)
        == RequirementCategory.TECHNICAL_SKILL
    )


# ---------------------------------------------------------
# Sentence extraction
# ---------------------------------------------------------

def test_extract_python_requirement():
    results = extract_sentence_requirements(
        "Python programming experience is required."
    )

    assert any(
        item.normalized_name.casefold() == "python"
        for item in results
    )


def test_extracted_requirement_has_evidence():
    sentence = "Python programming experience is required."

    results = extract_sentence_requirements(sentence)

    assert all(item.evidence == sentence for item in results)


def test_extracted_requirement_has_valid_level():
    results = extract_sentence_requirements(
        "Python programming experience is preferred."
    )

    assert all(
        item.level == RequirementLevel.PREFERRED
        for item in results
    )


# ---------------------------------------------------------
# Deduplication
# ---------------------------------------------------------

def make_requirement(level, evidence):
    return JobSkillRequirement(
        skill_name="Python",
        normalized_name="python",
        level=level,
        category=RequirementCategory.TECHNICAL_SKILL,
        evidence=evidence,
    )


def test_deduplicate_same_skill():
    requirements = [
        make_requirement(RequirementLevel.REQUIRED, "Python required."),
        make_requirement(RequirementLevel.REQUIRED, "Python experience."),
    ]

    result = deduplicate_requirements(requirements)

    assert len(result) == 1


def test_required_overrides_preferred():
    requirements = [
        make_requirement(RequirementLevel.PREFERRED, "Python preferred."),
        make_requirement(RequirementLevel.REQUIRED, "Python required."),
    ]

    result = deduplicate_requirements(requirements)

    assert result[0].level == RequirementLevel.REQUIRED


def test_preferred_overrides_optional():
    requirements = [
        make_requirement(RequirementLevel.OPTIONAL, "Python optional."),
        make_requirement(RequirementLevel.PREFERRED, "Python preferred."),
    ]

    result = deduplicate_requirements(requirements)

    assert result[0].level == RequirementLevel.PREFERRED


def test_deduplication_preserves_evidence():
    requirements = [
        make_requirement(RequirementLevel.REQUIRED, "Python required."),
        make_requirement(RequirementLevel.REQUIRED, "Python experience."),
    ]

    result = deduplicate_requirements(requirements)

    assert "Python required." in result[0].evidence
    assert "Python experience." in result[0].evidence


# ---------------------------------------------------------
# Main extraction pipeline
# ---------------------------------------------------------

def test_empty_job_description():
    required, preferred = extract_skill_requirements("")

    assert required == []
    assert preferred == []


def test_whitespace_job_description():
    required, preferred = extract_skill_requirements("   \n  ")

    assert required == []
    assert preferred == []


def test_invalid_input_returns_empty_lists():
    required, preferred = extract_skill_requirements(None)

    assert required == []
    assert preferred == []


def test_required_and_preferred_are_separated():
    text = """
    Python programming experience is required.
    AWS cloud experience is preferred.
    """

    required, preferred = extract_skill_requirements(text)

    assert any(
        item.normalized_name.casefold() == "python"
        for item in required
    )

    assert any(
        item.normalized_name.casefold() == "aws"
        for item in preferred
    )


def test_optional_skill_is_in_preferred_collection():
    text = "Docker knowledge is optional."

    required, preferred = extract_skill_requirements(text)

    assert required == []

    assert any(
        item.level == RequirementLevel.OPTIONAL
        for item in preferred
    )


def test_duplicate_skills_are_removed():
    text = """
    Python programming experience is required.
    Strong Python knowledge is essential.
    """

    required, preferred = extract_skill_requirements(text)

    all_skills = required + preferred

    normalized_names = [
        item.normalized_name.casefold()
        for item in all_skills
    ]

    assert len(normalized_names) == len(set(normalized_names))


def test_result_contains_valid_schema_objects():
    required, preferred = extract_skill_requirements(
        "Python programming experience is required."
    )

    assert all(
        isinstance(item, JobSkillRequirement)
        for item in required + preferred
    )
