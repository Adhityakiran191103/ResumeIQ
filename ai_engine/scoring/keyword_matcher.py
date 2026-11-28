
"""
Keyword Matching Engine
-----------------------
Compares candidate resume skills with job requirements.

Supports:
1. Exact keyword matching.
2. Skill alias matching.
3. Missing skill identification.
4. Required and preferred skill matching.
5. Evidence tracking.
"""

import re

from resume_analysis.schemas import Skill
from job_analysis.schemas import JobSkillRequirement

from ai_engine.scoring.schemas import (
    MatchLevel,
    SkillMatch,
)


# Common aliases for technical skills.
# These mappings can be extended as the project grows.
SKILL_ALIASES = {
    "postgres": "postgresql",
    "postgresql database": "postgresql",
    "js": "javascript",
    "py": "python",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "tf": "tensorflow",
    "sklearn": "scikit-learn",
    "k8s": "kubernetes",
    "amazon web services": "aws",
    "google cloud platform": "gcp",
    "microsoft azure": "azure",
}


def normalize_keyword(keyword: str) -> str:
    """
    Normalize a skill name for reliable comparison.

    Converts text to lowercase, removes unnecessary punctuation,
    normalizes whitespace and resolves known aliases.
    """

    if not isinstance(keyword, str):
        return ""

    normalized = keyword.lower().strip()

    normalized = re.sub(r"[^a-z0-9+#.\s-]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()

    return SKILL_ALIASES.get(normalized, normalized)


def calculate_keyword_match(
    resume_skill: Skill,
    job_requirement: JobSkillRequirement,
) -> SkillMatch:
    """
    Compare one resume skill against one job requirement.
    """

    resume_name = normalize_keyword(resume_skill.normalized_name)
    job_name = normalize_keyword(job_requirement.normalized_name)

    if not resume_name or not job_name:
        match_level = MatchLevel.MISSING
        confidence = 0.0

    elif resume_name == job_name:
        match_level = MatchLevel.EXACT
        confidence = 1.0

    else:
        match_level = MatchLevel.MISSING
        confidence = 0.0

    return SkillMatch(
        skill_name=job_requirement.skill_name,
        normalized_name=job_name,
        match_level=match_level,
        candidate_evidence=(
            resume_skill.evidence
            if match_level == MatchLevel.EXACT
            else None
        ),
        job_evidence=job_requirement.evidence,
        confidence=confidence,
    )


def match_job_skills(
    resume_skills: list[Skill],
    job_requirements: list[JobSkillRequirement],
) -> list[SkillMatch]:
    """
    Match all job requirements against candidate skills.

    Each job requirement is evaluated independently.
    The strongest matching resume skill is retained.
    """

    results = []

    for requirement in job_requirements:
        matches = [
            calculate_keyword_match(skill, requirement)
            for skill in resume_skills
        ]

        best_match = max(
            matches,
            key=lambda item: item.confidence,
            default=SkillMatch(
                skill_name=requirement.skill_name,
                normalized_name=normalize_keyword(
                    requirement.normalized_name
                ),
                match_level=MatchLevel.MISSING,
                job_evidence=requirement.evidence,
                confidence=0.0,
            ),
        )

        results.append(best_match)

    return results


def identify_missing_skills(
    skill_matches: list[SkillMatch],
) -> list[str]:
    """
    Return skill names that have no exact keyword match.
    """

    return [
        match.skill_name
        for match in skill_matches
        if match.match_level == MatchLevel.MISSING
    ]


def calculate_keyword_coverage(
    skill_matches: list[SkillMatch],
) -> float:
    """
    Calculate keyword coverage as a percentage.

    Empty requirement lists return zero instead of dividing by zero.
    """

    if not skill_matches:
        return 0.0

    matched_count = sum(
        match.match_level == MatchLevel.EXACT
        for match in skill_matches
    )

    return round((matched_count / len(skill_matches)) * 100, 2)
