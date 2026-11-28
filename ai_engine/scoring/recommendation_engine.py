
"""
Resume Recommendation Engine
----------------------------
Generates actionable resume improvement recommendations
from ATS scoring results and matching evidence.

Features:
1. Identifies missing requirements.
2. Identifies partially matched requirements.
3. Generates category-level recommendations.
4. Ignores categories without job requirements.
5. Removes duplicate recommendations.
"""

from ai_engine.scoring.schemas import (
    ATSScoringResult,
    MatchLevel,
    RecommendationPriority,
    ResumeRecommendation,
)


def recommend_missing_requirements(
    scoring_result: ATSScoringResult,
) -> list[ResumeRecommendation]:
    """Generate recommendations for missing job requirements."""

    recommendations = []

    for requirement in scoring_result.skill_matches:
        if requirement.match_level == MatchLevel.MISSING:
            recommendations.append(
                ResumeRecommendation(
                    title=(
                        f"Address missing requirement: "
                        f"{requirement.skill_name}"
                    ),
                    description=(
                        f"The job description mentions "
                        f"{requirement.skill_name}, but no matching "
                        f"evidence was identified in the resume. "
                        f"If you genuinely possess this skill, "
                        f"add relevant experience or project evidence."
                    ),
                    priority=RecommendationPriority.HIGH,
                    related_requirement=requirement.skill_name,
                    evidence=requirement.job_evidence,
                )
            )

    return recommendations


def recommend_partial_matches(
    scoring_result: ATSScoringResult,
) -> list[ResumeRecommendation]:
    """Suggest stronger evidence for partially matched skills."""

    recommendations = []

    for requirement in scoring_result.skill_matches:
        if requirement.match_level == MatchLevel.PARTIAL:
            recommendations.append(
                ResumeRecommendation(
                    title=(
                        f"Strengthen evidence for "
                        f"{requirement.skill_name}"
                    ),
                    description=(
                        f"The resume contains some related evidence "
                        f"for {requirement.skill_name}. Improve the "
                        f"description with specific responsibilities, "
                        f"tools, or project outcomes where accurate."
                    ),
                    priority=RecommendationPriority.MEDIUM,
                    related_requirement=requirement.skill_name,
                    evidence=requirement.candidate_evidence,
                )
            )

    return recommendations


def recommend_resume_improvements(
    scoring_result: ATSScoringResult,
) -> list[ResumeRecommendation]:
    """Generate general recommendations based on score breakdown."""

    recommendations = []

    breakdown = scoring_result.score_breakdown

    # Required skills
    if (
        breakdown.required_skills.total_count > 0
        and breakdown.required_skills.score < 70
    ):
        recommendations.append(
            ResumeRecommendation(
                title="Improve required skill coverage",
                description=(
                    "Review the required skills in the job description. "
                    "Highlight relevant skills and supporting evidence "
                    "that you genuinely possess."
                ),
                priority=RecommendationPriority.HIGH,
            )
        )

    # Preferred skills
    if (
        breakdown.preferred_skills.total_count > 0
        and breakdown.preferred_skills.score < 70
    ):
        recommendations.append(
            ResumeRecommendation(
                title="Highlight preferred skills",
                description=(
                    "Include relevant preferred skills when supported "
                    "by genuine experience or projects."
                ),
                priority=RecommendationPriority.MEDIUM,
            )
        )

    # Experience
    if (
        breakdown.experience.total_count > 0
        and breakdown.experience.score < 70
    ):
        recommendations.append(
            ResumeRecommendation(
                title="Strengthen relevant experience",
                description=(
                    "Make relevant work responsibilities, technical "
                    "contributions, and measurable outcomes clearer."
                ),
                priority=RecommendationPriority.HIGH,
            )
        )

    # Education
    if (
        breakdown.education.total_count > 0
        and breakdown.education.score < 70
    ):
        recommendations.append(
            ResumeRecommendation(
                title="Clarify educational qualifications",
                description=(
                    "Ensure your degree, institution, field of study, "
                    "and relevant academic qualifications are clearly "
                    "presented."
                ),
                priority=RecommendationPriority.MEDIUM,
            )
        )

    # Certifications
    if (
        breakdown.certifications.total_count > 0
        and breakdown.certifications.score < 70
    ):
        recommendations.append(
            ResumeRecommendation(
                title="Review certification requirements",
                description=(
                    "Review the certifications requested in the job "
                    "description. Include relevant credentials you "
                    "actually hold."
                ),
                priority=RecommendationPriority.MEDIUM,
            )
        )

    # Languages
    if (
        breakdown.languages.total_count > 0
        and breakdown.languages.score < 70
    ):
        recommendations.append(
            ResumeRecommendation(
                title="Clarify language proficiency",
                description=(
                    "Clearly list the languages you know and their "
                    "actual proficiency levels where available."
                ),
                priority=RecommendationPriority.MEDIUM,
            )
        )

    return recommendations


def generate_recommendations(
    scoring_result: ATSScoringResult,
) -> list[ResumeRecommendation]:
    """Generate and deduplicate all recommendations."""

    recommendations = (
        recommend_missing_requirements(scoring_result)
        + recommend_partial_matches(scoring_result)
        + recommend_resume_improvements(scoring_result)
    )

    unique_recommendations = {}

    for recommendation in recommendations:
        key = (
            recommendation.title.lower(),
            recommendation.related_requirement,
        )

        unique_recommendations[key] = recommendation

    return list(unique_recommendations.values())
