
from ai_engine.scoring.schemas import (
    ATSScoringResult,
    CategoryScore,
    MatchLevel,
    RecommendationPriority,
    RequirementType,
    ScoreBreakdown,
    SkillMatch,
)

from ai_engine.scoring.recommendation_engine import (
    recommend_missing_requirements,
    recommend_partial_matches,
    recommend_resume_improvements,
    generate_recommendations,
)


def create_category(category, score, total=1):
    matched = round(total * score / 100)

    return CategoryScore(
        category=category,
        score=score,
        matched_count=matched,
        total_count=total,
    )


def create_scoring_result():
    breakdown = ScoreBreakdown(
        required_skills=create_category(
            RequirementType.REQUIRED_SKILL, 50, 2
        ),
        preferred_skills=create_category(
            RequirementType.PREFERRED_SKILL, 50, 2
        ),
        experience=create_category(
            RequirementType.EXPERIENCE, 50
        ),
        education=create_category(
            RequirementType.EDUCATION, 50
        ),
        certifications=create_category(
            RequirementType.CERTIFICATION, 100
        ),
        languages=create_category(
            RequirementType.LANGUAGE, 100
        ),
    )

    return ATSScoringResult(
        overall_score=60,
        score_breakdown=breakdown,
        skill_matches=[
            SkillMatch(
                skill_name="Python",
                normalized_name="python",
                match_level=MatchLevel.MISSING,
                job_evidence="Python is required.",
            ),
            SkillMatch(
                skill_name="SQL",
                normalized_name="sql",
                match_level=MatchLevel.PARTIAL,
                candidate_evidence="Used SQL in a project.",
            ),
        ],
    )


def test_recommend_missing_requirements():
    result = create_scoring_result()

    recommendations = recommend_missing_requirements(result)

    assert len(recommendations) == 1
    assert recommendations[0].related_requirement == "Python"
    assert recommendations[0].priority == RecommendationPriority.HIGH


def test_recommend_partial_matches():
    result = create_scoring_result()

    recommendations = recommend_partial_matches(result)

    assert len(recommendations) == 1
    assert recommendations[0].related_requirement == "SQL"
    assert recommendations[0].priority == RecommendationPriority.MEDIUM


def test_recommend_resume_improvements():
    result = create_scoring_result()

    recommendations = recommend_resume_improvements(result)

    titles = [item.title for item in recommendations]

    assert "Improve required skill coverage" in titles
    assert "Strengthen relevant experience" in titles
    assert "Clarify educational qualifications" in titles
    assert "Highlight preferred skills" in titles


def test_generate_recommendations():
    result = create_scoring_result()

    recommendations = generate_recommendations(result)

    assert len(recommendations) >= 4
    assert all(item.title for item in recommendations)
    assert all(item.description for item in recommendations)


def test_no_recommendations_for_strong_resume():
    result = create_scoring_result()

    result.score_breakdown.required_skills.score = 100
    result.score_breakdown.experience.score = 100
    result.score_breakdown.education.score = 100
    result.score_breakdown.preferred_skills.score = 100

    result.skill_matches = [
        SkillMatch(
            skill_name="Python",
            normalized_name="python",
            match_level=MatchLevel.EXACT,
            confidence=1.0,
        )
    ]

    recommendations = generate_recommendations(result)

    assert recommendations == []


def test_recommendations_do_not_invent_skills():
    result = create_scoring_result()

    recommendations = generate_recommendations(result)

    missing_recommendation = next(
        item for item in recommendations
        if item.related_requirement == "Python"
    )

    assert "If you genuinely possess this skill" in (
        missing_recommendation.description
    )
