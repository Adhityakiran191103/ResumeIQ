
import pytest

from resume_analysis.schemas import Experience
from job_analysis.schemas import JobExperienceRequirement

from ai_engine.scoring.schemas import MatchLevel

from ai_engine.scoring.experience_matcher import (
    parse_year_month,
    calculate_experience_years,
    match_experience_requirement,
)


def create_experience(start, end, is_current=False):
    return Experience(
        job_title="Data Analyst",
        company="Example Company",
        start_date=start,
        end_date=end,
        is_current=is_current,
    )


def test_parse_year_month():
    assert parse_year_month("2024-06") == (2024, 6)


def test_parse_month_year():
    assert parse_year_month("06/2024") == (2024, 6)


def test_parse_year_only():
    assert parse_year_month("2023") == (2023, 1)


def test_invalid_date():
    assert parse_year_month("invalid-date") is None


def test_calculate_experience():
    experiences = [
        create_experience("2022-01", "2022-12"),
        create_experience("2023-01", "2023-12"),
    ]

    assert calculate_experience_years(experiences) == 2.0


def test_overlapping_experience_is_not_double_counted():
    experiences = [
        create_experience("2022-01", "2023-12"),
        create_experience("2023-01", "2024-12"),
    ]

    assert calculate_experience_years(experiences) == 3.0


def test_empty_experience():
    assert calculate_experience_years([]) == 0.0


def test_meets_minimum_experience():
    experiences = [
        create_experience("2022-01", "2024-12")
    ]

    requirement = JobExperienceRequirement(
        minimum_years=2,
        description="At least 2 years of experience.",
    )

    result = match_experience_requirement(experiences, requirement)

    assert result.match_level == MatchLevel.EXACT
    assert result.confidence == 1.0


def test_below_minimum_experience():
    experiences = [
        create_experience("2024-01", "2024-12")
    ]

    requirement = JobExperienceRequirement(
        minimum_years=2,
        description="At least 2 years of experience.",
    )

    result = match_experience_requirement(experiences, requirement)

    assert result.match_level == MatchLevel.PARTIAL
    assert result.confidence == 0.5


def test_no_experience():
    requirement = JobExperienceRequirement(
        minimum_years=2,
        description="At least 2 years of experience.",
    )

    result = match_experience_requirement([], requirement)

    assert result.match_level == MatchLevel.MISSING
    assert result.confidence == 0.0
