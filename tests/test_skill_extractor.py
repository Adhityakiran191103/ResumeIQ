
"""
ResumeIQ - SKILL EXTRACTION TESTS

File: tests/test_skill_extractor.py
"""

from resume_analysis.skill_extractor import (
    extract_skills,
    find_skill_matches,
    normalize_skill_text,
)

from resume_analysis.schemas import SkillCategory


# ----------------------------------------------------------
# TEST 1: Normalize skill text
# ----------------------------------------------------------

def test_normalize_skill_text():

    assert normalize_skill_text("PYTHON") == "python"


# ----------------------------------------------------------
# TEST 2: Extract Python
# ----------------------------------------------------------

def test_extract_python():

    skills = extract_skills("Technical Skills: Python")

    names = [skill.normalized_name for skill in skills]

    assert "Python" in names


# ----------------------------------------------------------
# TEST 3: Extract database skills
# ----------------------------------------------------------

def test_extract_database_skills():

    text = "SQL, PostgreSQL, MySQL and MongoDB"

    skills = extract_skills(text)

    names = [skill.normalized_name for skill in skills]

    assert "SQL" in names
    assert "PostgreSQL" in names
    assert "MySQL" in names
    assert "MongoDB" in names


# ----------------------------------------------------------
# TEST 4: Normalize PostgreSQL alias
# ----------------------------------------------------------

def test_postgres_alias():

    skills = extract_skills("Experience with Postgres")

    names = [skill.normalized_name for skill in skills]

    assert names == ["PostgreSQL"]


# ----------------------------------------------------------
# TEST 5: Categorize programming skills
# ----------------------------------------------------------

def test_programming_category():

    skills = extract_skills("Python and Java")

    python_skill = next(
        skill for skill in skills
        if skill.normalized_name == "Python"
    )

    assert python_skill.category == SkillCategory.PROGRAMMING


# ----------------------------------------------------------
# TEST 6: Categorize cloud skills
# ----------------------------------------------------------

def test_cloud_category():

    skills = extract_skills("AWS and Azure")

    aws_skill = next(
        skill for skill in skills
        if skill.normalized_name == "AWS"
    )

    assert aws_skill.category == SkillCategory.CLOUD


# ----------------------------------------------------------
# TEST 7: Extract machine learning skills
# ----------------------------------------------------------

def test_machine_learning_skills():

    skills = extract_skills(
        "Machine Learning, TensorFlow and PyTorch"
    )

    names = [skill.normalized_name for skill in skills]

    assert "Machine Learning" in names
    assert "TensorFlow" in names
    assert "PyTorch" in names


# ----------------------------------------------------------
# TEST 8: Avoid duplicate normalized skills
# ----------------------------------------------------------

def test_duplicate_skill_removal():

    skills = extract_skills(
        "PostgreSQL, Postgres and Postgre SQL"
    )

    names = [
        skill.normalized_name
        for skill in skills
    ]

    assert names.count("PostgreSQL") == 1


# ----------------------------------------------------------
# TEST 9: Preserve evidence
# ----------------------------------------------------------

def test_skill_evidence():

    skills = extract_skills(
        "Technical Skills: Python, SQL"
    )

    python_skill = next(
        skill for skill in skills
        if skill.normalized_name == "Python"
    )

    assert "Python" in python_skill.evidence


# ----------------------------------------------------------
# TEST 10: Avoid partial R matching
# ----------------------------------------------------------

def test_r_does_not_match_python():

    skills = extract_skills("Python developer")

    names = [skill.normalized_name for skill in skills]

    assert "R" not in names


# ----------------------------------------------------------
# TEST 11: Handle empty input
# ----------------------------------------------------------

def test_empty_input():

    assert extract_skills("") == []


# ----------------------------------------------------------
# TEST 12: Handle non-string input
# ----------------------------------------------------------

def test_non_string_input():

    assert extract_skills(None) == []


# ----------------------------------------------------------
# TEST 13: Handle special characters
# ----------------------------------------------------------

def test_special_character_skill():

    skills = extract_skills("C++ programming")

    names = [skill.normalized_name for skill in skills]

    assert "C++" in names


# ----------------------------------------------------------
# TEST 14: Preserve original evidence
# ----------------------------------------------------------

def test_find_skill_matches():

    text = "Developed applications using Python."

    matches = find_skill_matches(text, "python")

    assert len(matches) == 1
    assert "Python" in matches[0]
