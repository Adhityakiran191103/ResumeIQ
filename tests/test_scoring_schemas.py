
import pytest
from pydantic import ValidationError

from ai_engine.scoring.schemas import (
    ATSScoringResult,
    CategoryScore,
    MatchLevel,
    RecommendationPriority,
    RequirementType,
    ResumeRecommendation,
    ScoreBreakdown,
    SkillMatch,
)


def create_category_score(category):
    return CategoryScore(
        category=category,
        score=80,
        matched_count=4,
        total_count=5,
        explanation="Four out of five requirements matched.",
    )


def test_skill_match_creation():
    skill = SkillMatch(
        skill_name="Python",
        normalized_name="python",
        match_level=MatchLevel.EXACT,
        confidence=1.0,
    )

    assert skill.normalized_name == "python"
    assert skill.match_level == MatchLevel.EXACT


def test_skill_match_rejects_invalid_confidence():
    with pytest.raises(ValidationError):
        SkillMatch(
            skill_name="Python",
            normalized_name="python",
            confidence=1.5,
        )


def test_category_score_rejects_invalid_score():
    with pytest.raises(ValidationError):
        CategoryScore(
            category=RequirementType.EXPERIENCE,
            score=120,
        )


def test_recommendation_creation():
    recommendation = ResumeRecommendation(
        title="Add measurable achievements",
        description="Include quantified project outcomes.",
        priority=RecommendationPriority.HIGH,
    )

    assert recommendation.priority == RecommendationPriority.HIGH


def test_complete_ats_result_creation():
    breakdown = ScoreBreakdown(
        required_skills=create_category_score(
            RequirementType.REQUIRED_SKILL
        ),
        preferred_skills=create_category_score(
            RequirementType.PREFERRED_SKILL
        ),
        experience=create_category_score(
            RequirementType.EXPERIENCE
        ),
        education=create_category_score(
            RequirementType.EDUCATION
        ),
        certifications=create_category_score(
            RequirementType.CERTIFICATION
        ),
        languages=create_category_score(
            RequirementType.LANGUAGE
        ),
    )

    result = ATSScoringResult(
        overall_score=82.0,
        score_breakdown=breakdown,
    )

    assert result.overall_score == 82.0
    assert len(result.skill_matches) == 0
    assert result.scoring_version == "1.0.0"
