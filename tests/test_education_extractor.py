
import pytest

from resume_analysis.schemas import Education, Certification

from resume_analysis.education_extractor import (
    clean_lines,
    extract_sections,
    is_degree_line,
    extract_degree,
    extract_field_of_study,
    extract_grade,
    extract_education_dates,
    extract_education_records,
    extract_certification_dates,
    extract_credential_id,
    extract_credential_url,
    extract_certifications,
    extract_education_and_certifications,
)


def test_clean_lines():
    assert clean_lines(
        "Education\n• MSc in Data Science"
    ) == [
        "Education",
        "MSc in Data Science",
    ]


def test_invalid_text():
    with pytest.raises(TypeError):
        clean_lines(None)


def test_detect_degree():
    assert is_degree_line(
        "Bachelor of Computer Applications"
    )


def test_non_degree_line():
    assert not is_degree_line(
        "ABC University"
    )


def test_extract_degree():
    assert extract_degree(
        "MSc in Data Science"
    ) == "MSc in Data Science"


def test_extract_field_of_study():
    assert extract_field_of_study(
        "MSc in Data Science"
    ) == "Data Science"


def test_extract_field_of_study_of():
    assert extract_field_of_study(
        "Bachelor of Science in Computer Science"
    ) == "Computer Science"


def test_extract_grade():
    assert extract_grade(
        "CGPA: 8.5"
    ) == "8.5"


def test_extract_percentage():
    assert extract_grade(
        "Percentage: 85%"
    ) == "85%"


def test_extract_education_dates():
    assert extract_education_dates(
        "2022 - 2025"
    ) == ("2022", "2025")


def test_no_education_dates():
    assert extract_education_dates(
        "MSc in Data Science"
    ) == (None, None)


def test_extract_education_record():
    text = """
    EDUCATION
    MSc in Data Science
    EURECOM, France
    2024 - 2026
    """

    result = extract_education_records(text)

    assert len(result) == 1
    assert isinstance(result[0], Education)
    assert result[0].degree == "MSc in Data Science"
    assert result[0].institution == "EURECOM"
    assert result[0].location == "France"
    assert result[0].field_of_study == "Data Science"
    assert result[0].start_date == "2024"
    assert result[0].end_date == "2026"


def test_extract_multiple_education_records():
    text = """
    EDUCATION
    MSc in Data Science
    University A, France
    2024 - 2026

    Bachelor of Computer Applications
    College B, India
    2021 - 2024
    """

    result = extract_education_records(text)

    assert len(result) == 2
    assert result[0].institution == "University A"
    assert result[1].institution == "College B"


def test_extract_education_grade():
    text = """
    EDUCATION
    Bachelor of Computer Applications
    College B, India
    2021 - 2024
    CGPA: 8.5
    """

    result = extract_education_records(text)

    assert result[0].grade == "8.5"


def test_education_stops_at_next_section():
    text = """
    EDUCATION
    MSc in Data Science
    University A
    2024 - 2026

    SKILLS
    Python
    SQL
    """

    result = extract_education_records(text)

    assert len(result) == 1
    assert "Python" not in result[0].evidence


def test_extract_certification_dates():
    result = extract_certification_dates(
        "Issued: March 2025. Expires: March 2028"
    )

    assert result == ("March 2025", "March 2028")


def test_extract_credential_id():
    assert extract_credential_id(
        "Credential ID: ABCD1234"
    ) == "ABCD1234"


def test_extract_credential_url():
    assert extract_credential_url(
        "Verify: https://example.com/certificate"
    ) == "https://example.com/certificate"


def test_extract_certification():
    text = """
    CERTIFICATIONS
    AWS Certified Cloud Practitioner
    Issued: March 2025
    Credential ID: ABCD1234
    """

    result = extract_certifications(text)

    assert len(result) == 1
    assert isinstance(result[0], Certification)
    assert (
        result[0].certification_name
        == "AWS Certified Cloud Practitioner"
    )
    assert result[0].issue_date == "March 2025"
    assert result[0].credential_id == "ABCD1234"


def test_certification_stops_at_next_section():
    text = """
    CERTIFICATIONS
    AWS Certified Cloud Practitioner

    PROJECTS
    ResumeIQ
    """

    result = extract_certifications(text)

    assert len(result) == 1
    assert result[0].certification_name == (
        "AWS Certified Cloud Practitioner"
    )


def test_empty_input():
    education, certifications = (
        extract_education_and_certifications("")
    )

    assert education == []
    assert certifications == []


def test_combined_extraction():
    text = """
    EDUCATION
    MSc in Data Science
    University A, France
    2024 - 2026

    CERTIFICATIONS
    AWS Certified Cloud Practitioner
    Issued: March 2025
    """

    education, certifications = (
        extract_education_and_certifications(text)
    )

    assert len(education) == 1
    assert len(certifications) == 1
