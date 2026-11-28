
"""
Education Matching Engine
-------------------------
Compares candidate education with job education requirements.
"""

import re

from resume_analysis.schemas import Education
from job_analysis.schemas import JobEducationRequirement

from ai_engine.scoring.schemas import MatchLevel, SkillMatch


DEGREE_ALIASES = {
    "bachelor": "bachelor",
    "bachelors": "bachelor",
    "bachelor's": "bachelor",
    "bsc": "bachelor",
    "bca": "bachelor",
    "btech": "bachelor",
    "b.tech": "bachelor",
    "master": "master",
    "masters": "master",
    "master's": "master",
    "msc": "master",
    "mca": "master",
    "mtech": "master",
    "m.tech": "master",
    "phd": "doctorate",
    "doctorate": "doctorate",
}


def normalize_education(value: str | None) -> str:
    """Normalize education text for comparison."""

    if not value:
        return ""

    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9+#.\s'-]", " ", value)
    value = re.sub(r"\s+", " ", value).strip()

    return value


def normalize_degree(value: str | None) -> str:
    """Map known degree abbreviations to broad degree categories."""

    normalized = normalize_education(value)

    for alias, category in DEGREE_ALIASES.items():
        if re.search(
            rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])",
            normalized,
        ):
            return category

    return normalized


def match_education_requirement(
    education_records: list[Education],
    requirement: JobEducationRequirement,
) -> SkillMatch:
    """Evaluate candidate education against one job requirement."""

    if not education_records:
        return SkillMatch(
            skill_name="Education",
            normalized_name="education",
            match_level=MatchLevel.MISSING,
            confidence=0.0,
            job_evidence=requirement.description,
        )

    best_score = 0.0
    best_record = None

    required_degree = normalize_degree(requirement.degree)
    required_field = normalize_education(requirement.field_of_study)

    for record in education_records:
        candidate_degree = normalize_degree(record.degree)
        candidate_field = normalize_education(record.field_of_study)

        degree_match = (
            bool(required_degree)
            and required_degree == candidate_degree
        )

        field_match = (
            bool(required_field)
            and required_field in candidate_field
        )

        # Degree and field are evaluated independently.
        # A field match alone is partial evidence.
        if degree_match and (field_match or not required_field):
            score = 1.0
            match_level = MatchLevel.EXACT
        elif degree_match or field_match:
            score = 0.70
            match_level = MatchLevel.PARTIAL
        else:
            score = 0.0
            match_level = MatchLevel.MISSING

        if score > best_score:
            best_score = score
            best_record = record
            best_level = match_level

    if best_record is None:
        return SkillMatch(
            skill_name="Education",
            normalized_name="education",
            match_level=MatchLevel.MISSING,
            confidence=0.0,
            job_evidence=requirement.description,
        )

    return SkillMatch(
        skill_name=requirement.degree or "Education",
        normalized_name=required_degree or "education",
        match_level=best_level,
        confidence=best_score,
        candidate_evidence=(
            f"{best_record.degree or 'Degree not specified'} "
            f"in {best_record.field_of_study or 'field not specified'}"
        ),
        job_evidence=requirement.description,
    )
