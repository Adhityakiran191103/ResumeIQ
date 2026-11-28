
from resume_analysis.schemas import Education
from job_analysis.schemas import JobEducationRequirement

from ai_engine.scoring.schemas import MatchLevel

from ai_engine.scoring.education_matcher import (
    normalize_education,
    normalize_degree,
    match_education_requirement,
)


def create_education(degree, field):
    return Education(
        degree=degree,
        field_of_study=field,
        institution="Example University",
    )


def test_normalize_education():
    assert normalize_education("  Data Science  ") == "data science"


def test_normalize_degree_bca():
    assert normalize_degree("BCA") == "bachelor"


def test_normalize_degree_msc():
    assert normalize_degree("MSc") == "master"


def test_normalize_degree_phd():
    assert normalize_degree("PhD") == "doctorate"


def test_exact_education_match():
    education = [
        create_education("BCA", "Computer Applications")
    ]

    requirement = JobEducationRequirement(
        degree="Bachelor",
        field_of_study="Computer Applications",
    )

    result = match_education_requirement(education, requirement)

    assert result.match_level == MatchLevel.EXACT
    assert result.confidence == 1.0


def test_partial_education_match():
    education = [
        create_education("BCA", "Computer Applications")
    ]

    requirement = JobEducationRequirement(
        degree="Bachelor",
        field_of_study="Computer Science",
    )

    result = match_education_requirement(education, requirement)

    assert result.match_level == MatchLevel.PARTIAL
    assert result.confidence == 0.70


def test_missing_education():
    requirement = JobEducationRequirement(
        degree="Master",
        field_of_study="Data Science",
    )

    result = match_education_requirement([], requirement)

    assert result.match_level == MatchLevel.MISSING
    assert result.confidence == 0.0


def test_unmatched_education():
    education = [
        create_education("Bachelor", "History")
    ]

    requirement = JobEducationRequirement(
        degree="Master",
        field_of_study="Data Science",
    )

    result = match_education_requirement(education, requirement)

    assert result.match_level == MatchLevel.MISSING
    assert result.confidence == 0.0


def test_degree_match_without_field_requirement():
    education = [
        create_education("BCA", "Computer Applications")
    ]

    requirement = JobEducationRequirement(
        degree="Bachelor",
    )

    result = match_education_requirement(education, requirement)

    assert result.match_level == MatchLevel.EXACT
    assert result.confidence == 1.0
