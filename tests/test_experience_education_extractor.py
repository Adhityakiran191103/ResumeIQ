
"""Tests for experience and education extraction."""

from job_analysis.experience_education_extractor import (
    clean_lines,
    extract_experience_years,
    extract_experience_level,
    extract_experience_requirements,
    extract_degree,
    extract_field_of_study,
    extract_minimum_grade,
    extract_education_requirements,
    extract_experience_and_education,
)

from job_analysis.schemas import (
    JobExperienceRequirement,
    JobEducationRequirement,
)


# ---------------------------------------------------------
# Text preparation
# ---------------------------------------------------------

def test_clean_lines_removes_empty_lines():
    result = clean_lines("Python\n\nSQL\n  ")

    assert result == ["Python", "SQL"]


def test_clean_lines_normalizes_whitespace():
    result = clean_lines("Python   Developer")

    assert result == ["Python Developer"]


def test_clean_lines_handles_empty_input():
    assert clean_lines("") == []


# ---------------------------------------------------------
# Experience years
# ---------------------------------------------------------

def test_extract_experience_range():
    minimum, maximum = extract_experience_years(
        "Requires 2-4 years of experience."
    )

    assert minimum == 2.0
    assert maximum == 4.0


def test_extract_experience_range_with_to():
    minimum, maximum = extract_experience_years(
        "Requires 3 to 5 years."
    )

    assert minimum == 3.0
    assert maximum == 5.0


def test_extract_minimum_experience():
    minimum, maximum = extract_experience_years(
        "At least 3 years of experience required."
    )

    assert minimum == 3.0
    assert maximum is None


def test_extract_plus_years():
    minimum, maximum = extract_experience_years(
        "5+ years of relevant experience."
    )

    assert minimum == 5.0
    assert maximum is None


def test_extract_experience_without_requirement():
    assert extract_experience_years(
        "We are looking for a developer."
    ) == (None, None)


def test_extract_decimal_experience():
    minimum, maximum = extract_experience_years(
        "Requires 2.5 years of experience."
    )

    assert minimum == 2.5
    assert maximum is None


# ---------------------------------------------------------
# Experience levels
# ---------------------------------------------------------

def test_extract_junior_level():
    assert extract_experience_level(
        "We need a Junior Developer."
    ) == "Junior"


def test_extract_senior_level():
    assert extract_experience_level(
        "Looking for a Senior Engineer."
    ) == "Senior"


def test_extract_intern_level():
    assert extract_experience_level(
        "This is an internship position."
    ) == "Intern"


def test_extract_mid_level():
    assert extract_experience_level(
        "We need a Mid-level developer."
    ) == "Mid-level"


def test_extract_missing_level():
    assert extract_experience_level(
        "Looking for a developer."
    ) is None


# ---------------------------------------------------------
# Experience requirement objects
# ---------------------------------------------------------

def test_experience_requirement_returns_schema_object():
    result = extract_experience_requirements(
        "Senior developer with 5+ years of experience."
    )

    assert len(result) == 1
    assert isinstance(result[0], JobExperienceRequirement)


def test_experience_requirement_preserves_years():
    result = extract_experience_requirements(
        "Requires 3-5 years of experience."
    )

    assert result[0].minimum_years == 3.0
    assert result[0].maximum_years == 5.0


def test_empty_experience_returns_empty_list():
    assert extract_experience_requirements("") == []


# ---------------------------------------------------------
# Education extraction
# ---------------------------------------------------------

def test_extract_phd_degree():
    assert extract_degree(
        "PhD in Computer Science preferred."
    ) == "PhD"


def test_extract_masters_degree():
    assert extract_degree(
        "Master's degree in Data Science."
    ) == "Master's"


def test_extract_bachelors_degree():
    assert extract_degree(
        "Bachelor's degree required."
    ) == "Bachelor's"


def test_extract_bca_degree():
    assert extract_degree(
        "BCA qualification is accepted."
    ) == "Bachelor's"


def test_extract_diploma():
    assert extract_degree(
        "Diploma in Information Technology."
    ) == "Diploma"


def test_extract_computer_science_field():
    assert extract_field_of_study(
        "Degree in Computer Science."
    ) == "Computer Science"


def test_extract_data_science_field():
    assert extract_field_of_study(
        "Master's in Data Science."
    ) == "Data Science"


def test_extract_missing_field():
    assert extract_field_of_study(
        "A university degree is required."
    ) is None


# ---------------------------------------------------------
# Minimum grade
# ---------------------------------------------------------

def test_extract_minimum_gpa():
    assert extract_minimum_grade(
        "Minimum GPA of 3.5."
    ) == "3.5"


def test_extract_percentage_requirement():
    assert extract_minimum_grade(
        "Minimum 75% or above."
    ) == "75"


def test_extract_missing_grade():
    assert extract_minimum_grade(
        "Bachelor's degree required."
    ) is None


# ---------------------------------------------------------
# Education requirement objects
# ---------------------------------------------------------

def test_education_requirement_returns_schema_object():
    result = extract_education_requirements(
        "Bachelor's degree in Computer Science."
    )

    assert len(result) == 1
    assert isinstance(result[0], JobEducationRequirement)


def test_education_requirement_contains_degree_and_field():
    result = extract_education_requirements(
        "Bachelor's degree in Computer Science."
    )

    assert result[0].degree == "Bachelor's"
    assert result[0].field_of_study == "Computer Science"


def test_empty_education_returns_empty_list():
    assert extract_education_requirements("") == []


# ---------------------------------------------------------
# Combined extraction
# ---------------------------------------------------------

def test_combined_extraction():
    text = """
    Senior Data Engineer.
    Requires 4-6 years of experience.
    Master's degree in Data Science.
    Minimum GPA of 3.0.
    """

    experience, education = (
        extract_experience_and_education(text)
    )

    assert len(experience) == 1
    assert len(education) == 1

    assert experience[0].minimum_years == 4.0
    assert experience[0].maximum_years == 6.0

    assert education[0].degree == "Master's"
    assert education[0].field_of_study == "Data Science"
    assert education[0].minimum_grade == "3.0"


def test_combined_extraction_handles_empty_input():
    experience, education = (
        extract_experience_and_education("")
    )

    assert experience == []
    assert education == []
