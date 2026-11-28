
import pytest

from resume_analysis.project_extractor import (
    clean_line,
    extract_relevant_sections,
    extract_project_technologies,
    extract_project_url,
    is_achievement,
    extract_projects,
    extract_standalone_achievements,
    extract_projects_and_achievements,
)


# ---------------------------------------------------------
# Text cleaning tests
# ---------------------------------------------------------

def test_clean_line_removes_bullet():
    assert clean_line("• Developed an application") == (
        "Developed an application"
    )


def test_clean_line_removes_numbered_bullet():
    assert clean_line("1. Built a dashboard") == "Built a dashboard"


def test_clean_line_strips_whitespace():
    assert clean_line("  Python project  ") == "Python project"


# ---------------------------------------------------------
# Section detection tests
# ---------------------------------------------------------

def test_extract_project_section():
    text = """
    PROJECTS
    Retail Intelligence System
    Built using Python and SQL.
    """

    sections = extract_relevant_sections(text)

    assert "Retail Intelligence System" in sections["projects"]


def test_extract_achievement_section():
    text = """
    ACHIEVEMENTS
    Improved processing speed by 30%.
    """

    sections = extract_relevant_sections(text)

    assert "Improved processing speed by 30%." in (
        sections["achievements"]
    )


def test_other_section_stops_project_extraction():
    text = """
    PROJECTS
    Fraud Detection System
    Built using Python.

    EDUCATION
    Bachelor of Computer Applications
    """

    sections = extract_relevant_sections(text)

    assert "Bachelor of Computer Applications" not in (
        sections["projects"]
    )


def test_heading_detection_is_case_insensitive():
    text = """
    projects
    Retail Analytics
    """

    sections = extract_relevant_sections(text)

    assert "Retail Analytics" in sections["projects"]


# ---------------------------------------------------------
# Technology and URL tests
# ---------------------------------------------------------

def test_extract_python_and_sql():
    result = extract_project_technologies(
        "Developed a solution using Python and SQL."
    )

    assert "python" in result
    assert "sql" in result


def test_extract_technology_alias():
    result = extract_project_technologies(
        "Used PostgreSQL and sklearn."
    )

    assert "postgresql" in result
    assert "scikit-learn" in result


def test_technology_does_not_match_inside_larger_word():
    result = extract_project_technologies(
        "The project used a pythonic approach."
    )

    assert "python" not in result


def test_extract_project_url():
    url = extract_project_url(
        "Source code: https://github.com/example/project."
    )

    assert url == "https://github.com/example/project"


def test_extract_www_url():
    url = extract_project_url("Project: www.example.com")

    assert url == "https://www.example.com"


def test_missing_url_returns_none():
    assert extract_project_url("No link available") is None


# ---------------------------------------------------------
# Achievement tests
# ---------------------------------------------------------

def test_percentage_is_achievement():
    assert is_achievement("Reduced processing time by 25%.")


def test_measurable_result_is_achievement():
    assert is_achievement("Processed 10000 records.")


def test_outcome_verb_is_achievement():
    assert is_achievement("Automated the data pipeline.")


def test_regular_description_is_not_achievement():
    assert not is_achievement(
        "A web application for analysing retail data."
    )


# ---------------------------------------------------------
# Project extraction tests
# ---------------------------------------------------------

def test_extract_single_project():
    text = """
    PROJECTS
    Retail Intelligence System
    Built a retail analytics application.
    - Developed data processing using Python and Pandas.
    - Reduced processing time by 25%.
    """

    projects = extract_projects(text)

    assert len(projects) == 1
    assert projects[0].project_name == "Retail Intelligence System"


def test_project_description():
    text = """
    PROJECTS
    Retail Analytics
    Built a dashboard for analysing sales data.
    """

    projects = extract_projects(text)

    assert projects[0].description == (
        "Built a dashboard for analysing sales data."
    )


def test_project_technologies():
    text = """
    PROJECTS
    Data Pipeline
    - Developed using Python, SQL and PostgreSQL.
    """

    projects = extract_projects(text)

    assert "python" in projects[0].technologies
    assert "sql" in projects[0].technologies
    assert "postgresql" in projects[0].technologies


def test_project_responsibilities():
    text = """
    PROJECTS
    Sales Dashboard
    - Designed dashboard components.
    - Created data visualisations.
    """

    projects = extract_projects(text)

    assert len(projects[0].responsibilities) == 2


def test_project_outcomes():
    text = """
    PROJECTS
    Fraud Detection
    - Reduced false positives by 20%.
    """

    projects = extract_projects(text)

    assert "Reduced false positives by 20%." in (
        projects[0].outcomes
    )


def test_project_url_is_attached():
    text = """
    PROJECTS
    Retail System
    https://github.com/example/retail
    - Developed using Python.
    """

    projects = extract_projects(text)

    assert projects[0].project_url == (
        "https://github.com/example/retail"
    )


def test_project_evidence_is_preserved():
    text = """
    PROJECTS
    Retail System
    - Developed using Python.
    """

    projects = extract_projects(text)

    assert "Developed using Python." in projects[0].evidence


def test_no_project_section_returns_empty_list():
    text = """
    EDUCATION
    Bachelor of Computer Applications
    """

    assert extract_projects(text) == []


def test_multiple_projects():
    text = """
    PROJECTS
    Retail Analytics
    - Developed using Python.

    Fraud Detection
    - Implemented using Java.
    """

    projects = extract_projects(text)

    assert len(projects) == 2
    assert projects[0].project_name == "Retail Analytics"
    assert projects[1].project_name == "Fraud Detection"


# ---------------------------------------------------------
# Standalone achievement tests
# ---------------------------------------------------------

def test_extract_standalone_achievements():
    text = """
    ACHIEVEMENTS
    - Improved report generation speed by 30%.
    - Received first place in a coding competition.
    """

    achievements = extract_standalone_achievements(text)

    assert len(achievements) == 2


def test_duplicate_achievements_are_removed():
    text = """
    ACHIEVEMENTS
    - Won first place.
    - Won first place.
    """

    achievements = extract_standalone_achievements(text)

    assert achievements == ["Won first place."]


def test_project_outcome_not_repeated_as_standalone_achievement():
    text = """
    PROJECTS
    Retail System
    - Reduced processing time by 25%.

    ACHIEVEMENTS
    - Reduced processing time by 25%.
    - Won a university competition.
    """

    projects, achievements = extract_projects_and_achievements(text)

    assert len(projects) == 1
    assert achievements == ["Won a university competition."]


def test_empty_resume_returns_empty_results():
    projects, achievements = extract_projects_and_achievements("")

    assert projects == []
    assert achievements == []
