
"""
ATS Scoring Engine
------------------
Combines individual matching results into a weighted
resume compatibility score.
"""

from ai_engine.scoring.schemas import (
    ATSScoringResult,
    CategoryScore,
    RequirementType,
    ScoreBreakdown,
    SkillMatch,
    MatchLevel,
)


DEFAULT_WEIGHTS = {
    RequirementType.REQUIRED_SKILL: 0.40,
    RequirementType.PREFERRED_SKILL: 0.15,
    RequirementType.EXPERIENCE: 0.20,
    RequirementType.EDUCATION: 0.10,
    RequirementType.CERTIFICATION: 0.10,
    RequirementType.LANGUAGE: 0.05,
}


def calculate_category_score(
    category: RequirementType,
    matches: list[SkillMatch],
) -> CategoryScore:
    """Calculate the percentage of requirements matched."""

    total_count = len(matches)

    matched_count = sum(
        match.match_level in {
            MatchLevel.EXACT,
            MatchLevel.SEMANTIC,
        }
        for match in matches
    )

    score = (
        (matched_count / total_count) * 100
        if total_count
        else 0.0
    )

    return CategoryScore(
        category=category,
        score=round(score, 2),
        matched_count=matched_count,
        total_count=total_count,
        explanation=(
            f"{matched_count} of {total_count} requirements matched."
            if total_count
            else "No requirements were provided for this category."
        ),
    )


def calculate_overall_score(
    category_scores: dict[RequirementType, CategoryScore],
    weights: dict[RequirementType, float] | None = None,
) -> float:
    """
    Calculate a weighted score.

    Categories without requirements are excluded.
    Remaining weights are normalized automatically.
    """

    active_weights = weights or DEFAULT_WEIGHTS

    active_categories = {
        category: score
        for category, score in category_scores.items()
        if score.total_count > 0
    }

    if not active_categories:
        return 0.0

    total_weight = sum(
        active_weights.get(category, 0.0)
        for category in active_categories
    )

    if total_weight <= 0:
        return 0.0

    weighted_score = sum(
        score.score * active_weights.get(category, 0.0)
        for category, score in active_categories.items()
    )

    return round(weighted_score / total_weight, 2)


def build_ats_score(
    required_skills: list[SkillMatch],
    preferred_skills: list[SkillMatch],
    experience: list[SkillMatch],
    education: list[SkillMatch],
    certifications: list[SkillMatch],
    languages: list[SkillMatch],
) -> ATSScoringResult:
    """Build the complete ATS scoring result."""

    category_inputs = {
        RequirementType.REQUIRED_SKILL: required_skills,
        RequirementType.PREFERRED_SKILL: preferred_skills,
        RequirementType.EXPERIENCE: experience,
        RequirementType.EDUCATION: education,
        RequirementType.CERTIFICATION: certifications,
        RequirementType.LANGUAGE: languages,
    }

    category_scores = {
        category: calculate_category_score(category, matches)
        for category, matches in category_inputs.items()
    }

    breakdown = ScoreBreakdown(
        required_skills=category_scores[
            RequirementType.REQUIRED_SKILL
        ],
        preferred_skills=category_scores[
            RequirementType.PREFERRED_SKILL
        ],
        experience=category_scores[RequirementType.EXPERIENCE],
        education=category_scores[RequirementType.EDUCATION],
        certifications=category_scores[
            RequirementType.CERTIFICATION
        ],
        languages=category_scores[RequirementType.LANGUAGE],
    )

    overall_score = calculate_overall_score(category_scores)

    all_matches = [
        match
        for matches in category_inputs.values()
        for match in matches
    ]

    missing_requirements = [
        match.skill_name
        for match in all_matches
        if match.match_level == MatchLevel.MISSING
    ]

    strengths = [
        match.skill_name
        for match in all_matches
        if match.match_level in {
            MatchLevel.EXACT,
            MatchLevel.SEMANTIC,
        }
    ]

    return ATSScoringResult(
        overall_score=overall_score,
        score_breakdown=breakdown,
        skill_matches=all_matches,
        missing_requirements=missing_requirements,
        strengths=strengths,
    )
