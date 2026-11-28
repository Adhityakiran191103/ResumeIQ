
"""
Experience Matching Engine
--------------------------
Compares candidate work experience with job experience requirements.
"""

import re
from datetime import date

from resume_analysis.schemas import Experience
from job_analysis.schemas import JobExperienceRequirement

from ai_engine.scoring.schemas import MatchLevel, SkillMatch


def parse_year_month(value: str | None) -> tuple[int, int] | None:
    """Parse common year/month formats into a (year, month) tuple."""

    if not value:
        return None

    value = value.strip().lower()

    if value in {"present", "current", "now"}:
        today = date.today()
        return today.year, today.month

    patterns = [
        (r"^(\d{4})-(\d{1,2})$", "year_month"),
        (r"^(\d{1,2})/(\d{4})$", "month_year"),
        (r"^(\d{4})$", "year"),
    ]

    for pattern, format_type in patterns:
        match = re.match(pattern, value)

        if match:
            if format_type == "year_month":
                year, month = map(int, match.groups())
            elif format_type == "month_year":
                month, year = map(int, match.groups())
            else:
                year = int(match.group(1))
                month = 1

            if 1 <= month <= 12:
                return year, month

    return None


def calculate_experience_years(
    experiences: list[Experience],
) -> float:
    """
    Calculate approximate total professional experience.

    Overlapping employment periods are merged to avoid double counting.
    Records with missing or invalid dates are ignored.
    """

    intervals = []

    for experience in experiences:
        start = parse_year_month(experience.start_date)
        end = parse_year_month(
            "present" if experience.is_current else experience.end_date
        )

        if not start or not end or end < start:
            continue

        intervals.append((start, end))

    if not intervals:
        return 0.0

    intervals.sort()

    merged = []
    current_start, current_end = intervals[0]

    for start, end in intervals[1:]:
        if start <= current_end:
            current_end = max(current_end, end)
        else:
            merged.append((current_start, current_end))
            current_start, current_end = start, end

    merged.append((current_start, current_end))

    total_months = sum(
        (end[0] - start[0]) * 12 + end[1] - start[1] + 1
        for start, end in merged
    )

    return round(total_months / 12, 2)


def match_experience_requirement(
    experiences: list[Experience],
    requirement: JobExperienceRequirement,
) -> SkillMatch:
    """Compare candidate experience with a minimum-years requirement."""

    actual_years = calculate_experience_years(experiences)
    minimum_years = requirement.minimum_years

    if minimum_years is None:
        return SkillMatch(
            skill_name="Professional experience",
            normalized_name="professional experience",
            match_level=MatchLevel.MISSING,
            confidence=0.0,
            candidate_evidence=f"{actual_years} years calculated",
            job_evidence=requirement.description,
        )

    if actual_years >= minimum_years:
        confidence = 1.0
        match_level = MatchLevel.EXACT
    elif minimum_years == 0:
        confidence = 1.0
        match_level = MatchLevel.EXACT
    else:
        confidence = round(actual_years / minimum_years, 4)
        match_level = (
            MatchLevel.PARTIAL
            if actual_years > 0
            else MatchLevel.MISSING
        )

    return SkillMatch(
        skill_name="Professional experience",
        normalized_name="professional experience",
        match_level=match_level,
        confidence=confidence,
        candidate_evidence=f"{actual_years} years calculated",
        job_evidence=requirement.description,
    )
