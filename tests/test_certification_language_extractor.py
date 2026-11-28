
"""Tests for certification and language extraction."""

from job_analysis.certification_language_extractor import (
    normalize_input,
    contains_alias,
    extract_certifications,
    extract_languages,
    extract_certification_and_language_requirements,
)


# ---------------------------------------------------------
# Input normalization
# ---------------------------------------------------------

def test_normalize_input():
    assert normalize_input("  AWS   Certification  ") == (
        "aws certification"
    )


def test_normalize_input_handles_empty_input():
    assert normalize_input("") == ""


def test_normalize_input_handles_non_string():
    assert normalize_input(None) == ""


# ---------------------------------------------------------
# Alias matching
# ---------------------------------------------------------

def test_contains_alias_matches_case_insensitively():
    assert contains_alias(
        "AWS CERTIFIED DEVELOPER",
        "aws certified developer",
    )


def test_contains_alias_does_not_match_partial_word():
    assert not contains_alias(
        "Frenchman",
        "french",
    )


# ---------------------------------------------------------
# Certification extraction
# ---------------------------------------------------------

def test_extract_aws_solutions_architect():
    result = extract_certifications(
        "AWS Certified Solutions Architect required."
    )

    assert "AWS Certified Solutions Architect" in result


def test_extract_azure_fundamentals():
    result = extract_certifications(
        "AZ-900 certification is preferred."
    )

    assert "Microsoft Azure Fundamentals" in result


def test_extract_azure_data_engineer():
    result = extract_certifications(
        "DP-203 certification is an advantage."
    )

    assert "Microsoft Azure Data Engineer Associate" in result


def test_extract_google_cloud_certification():
    result = extract_certifications(
        "Google Cloud Professional Data Engineer preferred."
    )

    assert (
        "Google Cloud Professional Data Engineer"
        in result
    )


def test_extract_pmp():
    result = extract_certifications(
        "PMP certification is desirable."
    )

    assert "Project Management Professional (PMP)" in result


def test_extract_multiple_certifications():
    text = """
    AWS Certified Solutions Architect.
    Azure Fundamentals.
    PMP certification.
    """

    result = extract_certifications(text)

    assert len(result) == 3


def test_certification_duplicates_are_removed():
    result = extract_certifications(
        "PMP certification. PMP is preferred."
    )

    assert result.count(
        "Project Management Professional (PMP)"
    ) == 1


def test_extract_certifications_empty_input():
    assert extract_certifications("") == []


def test_extract_certifications_unknown_name():
    assert extract_certifications(
        "Experience in software development required."
    ) == []


# ---------------------------------------------------------
# Language extraction
# ---------------------------------------------------------

def test_extract_english():
    result = extract_languages(
        "Fluent English is required."
    )

    assert result == ["English"]


def test_extract_french():
    result = extract_languages(
        "French language skills are preferred."
    )

    assert result == ["French"]


def test_extract_multiple_languages():
    result = extract_languages(
        "Fluent English and French required."
    )

    assert result == ["English", "French"]


def test_extract_language_case_insensitively():
    result = extract_languages(
        "GERMAN language proficiency."
    )

    assert result == ["German"]


def test_extract_chinese_mandarin_alias():
    result = extract_languages(
        "Mandarin communication skills."
    )

    assert result == ["Chinese"]


def test_extract_language_duplicates():
    result = extract_languages(
        "English is required. Fluent English is preferred."
    )

    assert result == ["English"]


def test_programming_languages_are_not_spoken_languages():
    result = extract_languages(
        "Python, Java and SQL development experience."
    )

    assert result == []


def test_extract_languages_empty_input():
    assert extract_languages("") == []


# ---------------------------------------------------------
# Combined extraction
# ---------------------------------------------------------

def test_combined_certification_and_language_extraction():
    text = """
    AWS Certified Solutions Architect required.
    PMP certification preferred.
    Fluent English and French required.
    """

    certifications, languages = (
        extract_certification_and_language_requirements(text)
    )

    assert len(certifications) == 2
    assert languages == ["English", "French"]


def test_combined_extraction_empty_input():
    certifications, languages = (
        extract_certification_and_language_requirements("")
    )

    assert certifications == []
    assert languages == []
