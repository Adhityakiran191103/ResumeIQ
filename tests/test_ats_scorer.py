
import pytest

from ai_engine.scoring.schemas import (
    MatchLevel,
    RequirementType,
    SkillMatch,
)

from ai_engine.scoring.ats_scorer import (
    calculate_category_score,
    calculate_overall_score,
    build_ats_score,
)


def create_match(name, level):
    return SkillMatch(
        skill_name=name,
        normalized_name=name.lower(),
        match_level=level,
        confidence=1.0 if level == MatchLevel.EXACT else 0.0,
    )


def test_category_score():
    matches = [
        create_match("Python", MatchLevel.EXACT),
        create_match("SQL", MatchLevel.EXACT),
        create_match("AWS", MatchLevel.MISSING),
    ]

    result = calculate_category_score(
        RequirementType.REQUIRED_SKILL,
        matches,
    )

    assert result.score == pytest.approx(66.67)
    assert result.matched_count == 2
    assert result.total_count == 3


def test_empty_category():
    result = calculate_category_score(
        RequirementType.REQUIRED_SKILL,
        [],
    )

    assert result.score == 0.0
    assert result.total_count == 0


def test_semantic_match_counts_as_matched():
    matches = [
        create_match("Machine Learning", MatchLevel.SEMANTIC),
        create_match("AWS", MatchLevel.MISSING),
    ]

    result = calculate_category_score(
        RequirementType.REQUIRED_SKILL,
        matches,
    )

    assert result.score == 50.0


def test_partial_match_does_not_count_as_fully_matched():
    matches = [
        create_match("Python", MatchLevel.PARTIAL),
        create_match("SQL", MatchLevel.EXACT),
    ]

    result = calculate_category_score(
        RequirementType.REQUIRED_SKILL,
        matches,
    )

    assert result.score == 50.0


def test_weighted_overall_score():
    scores = {
        RequirementType.REQUIRED_SKILL:
            calculate_category_score(
                RequirementType.REQUIRED_SKILL,
                [
                    create_match("Python", MatchLevel.EXACT),
                    create_match("AWS", MatchLevel.MISSING),
                ],
            ),
        RequirementType.EXPERIENCE:
            calculate_category_score(
                RequirementType.EXPERIENCE,
                [create_match("Experience", MatchLevel.EXACT)],
            ),
    }

    result = calculate_overall_score(scores)

    # Required skills: 50% at weight 40.
    # Experience: 100% at weight 20.
    # Normalized score: (50*0.4 + 100*0.2) / 0.6
    assert result == pytest.approx(66.67)


def test_empty_categories_are_excluded():
    scores = {
        RequirementType.REQUIRED_SKILL:
            calculate_category_score(
                RequirementType.REQUIRED_SKILL,
                [create_match("Python", MatchLevel.EXACT)],
            ),
        RequirementType.EXPERIENCE:
            calculate_category_score(
                RequirementType.EXPERIENCE,
                [],
            ),
    }

    assert calculate_overall_score(scores) == 100.0


def test_no_active_categories():
    scores = {
        RequirementType.REQUIRED_SKILL:
            calculate_category_score(
                RequirementType.REQUIRED_SKILL,
                [],
            )
    }

    assert calculate_overall_score(scores) == 0.0


def test_build_complete_ats_score():
    result = build_ats_score(
        required_skills=[
            create_match("Python", MatchLevel.EXACT),
            create_match("AWS", MatchLevel.MISSING),
        ],
        preferred_skills=[
            create_match("Docker", MatchLevel.EXACT),
        ],
        experience=[
            create_match("Experience", MatchLevel.EXACT),
        ],
        education=[],
        certifications=[],
        languages=[],
    )

    assert 0 <= result.overall_score <= 100
    assert len(result.skill_matches) == 4
    assert "AWS" in result.missing_requirements
    assert "Python" in result.strengths


def test_overall_score_stays_within_range():
    scores = {
        RequirementType.REQUIRED_SKILL:
            calculate_category_score(
                RequirementType.REQUIRED_SKILL,
                [create_match("Python", MatchLevel.EXACT)],
            )
    }

    result = calculate_overall_score(scores)

    assert 0 <= result <= 100
