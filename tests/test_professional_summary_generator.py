
import pytest

from resume_analysis.schemas import (
    CandidateProfile,
    Skill,
    Experience,
    Education,
    Project,
)

from job_analysis.schemas import JobDescription

from ai_engine.improvement.professional_summary_generator import (
    remove_duplicates,
    extract_candidate_skills,
    extract_experience_titles,
    extract_project_names,
    extract_education_details,
    generate_professional_summary,
)


# ---------------------------------------------------------
# TEST DATA FACTORY
# ---------------------------------------------------------

def create_resume():
    return CandidateProfile(
        skills=[
            Skill(
                original_name="Python",
                normalized_name="python",
            ),
            Skill(
                original_name="SQL",
                normalized_name="sql",
            ),
            Skill(
                original_name="Machine Learning",
                normalized_name="machine learning",
            ),
        ],
        experience=[
            Experience(
                job_title="Data Analyst Intern",
                company="ABC Company",
            )
        ],
        education=[
            Education(
                degree="Bachelor of Computer Applications",
                field_of_study="Computer Applications",
                institution="ABC University",
            )
        ],
        projects=[
            Project(
                project_name="Retail Data Science",
            )
        ],
        languages=["English", "French"],
    )


# ---------------------------------------------------------
# DUPLICATE REMOVAL TESTS
# ---------------------------------------------------------

def test_remove_duplicates():
    result = remove_duplicates(
        ["Python", "SQL", "Python", "Machine Learning"]
    )

    assert result == [
        "Python",
        "SQL",
        "Machine Learning",
    ]


def test_remove_duplicates_case_insensitive():
    result = remove_duplicates(
        ["Python", "python", "PYTHON"]
    )

    assert result == ["Python"]


def test_remove_duplicates_removes_empty_values():
    result = remove_duplicates(
        ["Python", "", "  ", "SQL"]
    )

    assert result == ["Python", "SQL"]


# ---------------------------------------------------------
# SKILL EXTRACTION TESTS
# ---------------------------------------------------------

def test_extract_candidate_skills():
    resume = create_resume()

    result = extract_candidate_skills(resume)

    assert result == [
        "Python",
        "SQL",
        "Machine Learning",
    ]


def test_extract_candidate_skills_respects_limit():
    resume = create_resume()

    result = extract_candidate_skills(
        resume,
        max_skills=2,
    )

    assert len(result) == 2


def test_extract_candidate_skills_rejects_invalid_limit():
    resume = create_resume()

    with pytest.raises(ValueError):
        extract_candidate_skills(
            resume,
            max_skills=0,
        )


# ---------------------------------------------------------
# EXPERIENCE EXTRACTION TESTS
# ---------------------------------------------------------

def test_extract_experience_titles():
    resume = create_resume()

    result = extract_experience_titles(resume)

    assert result == ["Data Analyst Intern"]


def test_extract_experience_titles_empty():
    resume = CandidateProfile()

    result = extract_experience_titles(resume)

    assert result == []


# ---------------------------------------------------------
# PROJECT EXTRACTION TESTS
# ---------------------------------------------------------

def test_extract_project_names():
    resume = create_resume()

    result = extract_project_names(resume)

    assert result == ["Retail Data Science"]


def test_extract_project_names_empty():
    resume = CandidateProfile()

    result = extract_project_names(resume)

    assert result == []


# ---------------------------------------------------------
# EDUCATION EXTRACTION TESTS
# ---------------------------------------------------------

def test_extract_education_details():
    resume = create_resume()

    result = extract_education_details(resume)

    assert result == [
        "Bachelor of Computer Applications in Computer Applications"
    ]


def test_extract_education_details_empty():
    resume = CandidateProfile()

    result = extract_education_details(resume)

    assert result == []


# ---------------------------------------------------------
# PROFESSIONAL SUMMARY TESTS
# ---------------------------------------------------------

def test_generate_summary_with_job():
    resume = create_resume()

    job = JobDescription(
        job_title="Data Engineer Intern",
        description="Looking for a data engineering intern.",
    )

    result = generate_professional_summary(
        resume,
        job,
    )

    assert "Data Engineer Intern" in result
    assert "Python" in result
    assert "SQL" in result
    assert "Retail Data Science" in result


def test_generate_summary_without_job():
    resume = create_resume()

    result = generate_professional_summary(resume)

    assert result is not None
    assert "Python" in result
    assert "Data Analyst Intern" in result


def test_generate_summary_with_empty_profile():
    resume = CandidateProfile()

    result = generate_professional_summary(resume)

    assert result is None


def test_generate_summary_rejects_invalid_resume():
    with pytest.raises(TypeError):
        generate_professional_summary("invalid resume")


def test_generate_summary_rejects_invalid_job():
    resume = create_resume()

    with pytest.raises(TypeError):
        generate_professional_summary(
            resume,
            job="invalid job",
        )


def test_generate_summary_rejects_invalid_skill_limit():
    resume = create_resume()

    with pytest.raises(ValueError):
        generate_professional_summary(
            resume,
            max_skills=0,
        )


def test_generate_summary_preserves_candidate_skills():
    resume = create_resume()

    result = generate_professional_summary(resume)

    assert "Python" in result
    assert "SQL" in result
    assert "Machine Learning" in result


def test_generate_summary_includes_languages():
    resume = create_resume()

    result = generate_professional_summary(resume)

    assert "English" in result
    assert "French" in result
