
import pytest

from resume_analysis.schemas import Experience
from resume_analysis.work_experience_extractor import (
    clean_line,
    clean_resume_lines,
    extract_employment_dates,
    extract_experience_technologies,
    is_achievement,
    extract_header_fields,
    extract_experiences,
)


def test_clean_line():
    assert clean_line(" • Python Developer ") == "Python Developer"


def test_clean_resume_lines():
    result = clean_resume_lines(
        "Software Engineer\n\n• Developed APIs"
    )

    assert result == [
        "Software Engineer",
        "Developed APIs",
    ]


def test_invalid_resume_text():
    with pytest.raises(TypeError):
        clean_resume_lines(None)


def test_extract_present_dates():
    result = extract_employment_dates(
        "Jan 2023 - Present"
    )

    assert result == (
        "Jan 2023",
        "Present",
        True,
    )


def test_extract_historical_dates():
    result = extract_employment_dates(
        "January 2021 - December 2022"
    )

    assert result == (
        "January 2021",
        "December 2022",
        False,
    )


def test_extract_year_dates():
    result = extract_employment_dates("2020 - 2022")

    assert result == ("2020", "2022", False)


def test_no_dates():
    result = extract_employment_dates(
        "Software Engineer"
    )

    assert result == (None, None, None)


def test_achievement_percentage():
    assert is_achievement(
        "Reduced processing time by 30%"
    )


def test_achievement_users():
    assert is_achievement(
        "Supported 500 users"
    )


def test_non_achievement():
    assert not is_achievement(
        "Developed backend applications"
    )


def test_extract_technologies():
    result = extract_experience_technologies(
        "Developed APIs using Python, Java and PostgreSQL"
    )

    assert result == [
        "Python",
        "Java",
        "PostgreSQL",
    ]


def test_extract_header_fields():
    result = extract_header_fields(
        "Data Engineer | ABC Technologies | Paris"
    )

    assert result == (
        "Data Engineer",
        "ABC Technologies",
        "Paris",
    )


def test_extract_single_experience():
    resume_text = """
    Software Engineer | ABC Technologies | Paris
    Jan 2023 - Present
    Developed backend APIs using Python and SQL.
    Reduced processing time by 30%.
    """

    result = extract_experiences(resume_text)

    assert len(result) == 1

    experience = result[0]

    assert isinstance(experience, Experience)
    assert experience.job_title == "Software Engineer"
    assert experience.company == "ABC Technologies"
    assert experience.location == "Paris"
    assert experience.start_date == "Jan 2023"
    assert experience.is_current is True
    assert len(experience.responsibilities) == 1
    assert len(experience.achievements) == 1
    assert "Python" in experience.technologies


def test_extract_multiple_experiences():
    resume_text = """
    Data Analyst | Company A | Paris
    Jan 2023 - Present
    Analyzed business data using Python.

    Junior Developer | Company B | Lyon
    Jan 2021 - Dec 2022
    Developed applications using Java.
    """

    result = extract_experiences(resume_text)

    assert len(result) == 2

    assert result[0].job_title == "Data Analyst"
    assert result[0].company == "Company A"

    assert result[1].job_title == "Junior Developer"
    assert result[1].company == "Company B"
    assert result[1].is_current is False


def test_empty_resume():
    assert extract_experiences("") == []


def test_no_experience_dates():
    result = extract_experiences(
        "Python Developer\nABC Technologies"
    )

    assert result == []


def test_evidence_is_preserved():
    resume_text = """
    Data Engineer | Company A
    2023 - Present
    Built data pipelines using Python.
    """

    result = extract_experiences(resume_text)

    assert "Built data pipelines" in result[0].evidence

def test_education_is_not_extracted_as_work_experience():
    resume_text = """
    EDUCATION

    MSc Data Science | EURECOM | France
    September 2025 - Present

    BCA | ABC College | India
    June 2021 - May 2024

    PROFESSIONAL EXPERIENCE

    AI Intern | UNIQ Technologies | Chennai
    November 2024 - December 2024
    Developed machine learning applications using Python.
    """

    result = extract_experiences(resume_text)

    assert len(result) == 1
    assert result[0].job_title == "AI Intern"
    assert result[0].company == "UNIQ Technologies"