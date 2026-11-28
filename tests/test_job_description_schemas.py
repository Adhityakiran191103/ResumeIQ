
"""
Tests for Job Description Schemas.
"""

import pytest
from pydantic import ValidationError

from job_analysis.schemas import (
    RequirementLevel,
    RequirementCategory,
    JobSkillRequirement,
    JobExperienceRequirement,
    JobEducationRequirement,
    JobDescription,
    JobAnalysisResult,
)


def test_required_skill_creation():
    skill = JobSkillRequirement(
        skill_name="Python",
        normalized_name="python",
    )

    assert skill.skill_name == "Python"
    assert skill.normalized_name == "python"
    assert skill.level == RequirementLevel.REQUIRED


def test_preferred_skill_creation():
    skill = JobSkillRequirement(
        skill_name="AWS",
        normalized_name="aws",
        level=RequirementLevel.PREFERRED,
    )

    assert skill.level == RequirementLevel.PREFERRED


def test_skill_category():
    skill = JobSkillRequirement(
        skill_name="Communication",
        normalized_name="communication",
        category=RequirementCategory.SOFT_SKILL,
    )

    assert skill.category == RequirementCategory.SOFT_SKILL


def test_empty_skill_name_is_rejected():
    with pytest.raises(ValidationError):
        JobSkillRequirement(
            skill_name="",
            normalized_name="python",
        )


def test_experience_requirement():
    requirement = JobExperienceRequirement(
        minimum_years=0,
        maximum_years=2,
        experience_level="Entry level",
    )

    assert requirement.minimum_years == 0
    assert requirement.maximum_years == 2


def test_negative_experience_is_rejected():
    with pytest.raises(ValidationError):
        JobExperienceRequirement(
            minimum_years=-1,
        )


def test_education_requirement():
    education = JobEducationRequirement(
        degree="Master's degree",
        field_of_study="Computer Science",
    )

    assert education.degree == "Master's degree"
    assert education.field_of_study == "Computer Science"


def test_job_description_creation():
    job = JobDescription(
        job_title="Data Engineer Intern",
        company_name="Example Company",
        location="Paris, France",
        description="Looking for a Python and SQL developer.",
    )

    assert job.job_title == "Data Engineer Intern"
    assert job.company_name == "Example Company"
    assert job.required_skills == []


def test_job_description_with_skills():
    job = JobDescription(
        job_title="Data Engineer",
        description="Build data pipelines.",
        required_skills=[
            JobSkillRequirement(
                skill_name="Python",
                normalized_name="python",
            ),
            JobSkillRequirement(
                skill_name="SQL",
                normalized_name="sql",
            ),
        ],
    )

    assert len(job.required_skills) == 2
    assert job.required_skills[0].normalized_name == "python"


def test_job_description_with_preferred_skills():
    job = JobDescription(
        description="Data engineering role.",
        preferred_skills=[
            JobSkillRequirement(
                skill_name="Docker",
                normalized_name="docker",
                level=RequirementLevel.PREFERRED,
            )
        ],
    )

    assert len(job.preferred_skills) == 1
    assert job.preferred_skills[0].level == RequirementLevel.PREFERRED


def test_job_description_with_responsibilities():
    job = JobDescription(
        description="Data engineering role.",
        responsibilities=[
            "Develop data pipelines",
            "Maintain databases",
        ],
    )

    assert len(job.responsibilities) == 2


def test_job_description_with_experience():
    job = JobDescription(
        description="Entry-level position.",
        experience_requirements=[
            JobExperienceRequirement(
                minimum_years=0,
                maximum_years=2,
            )
        ],
    )

    assert job.experience_requirements[0].maximum_years == 2


def test_job_description_with_education():
    job = JobDescription(
        description="Engineering position.",
        education_requirements=[
            JobEducationRequirement(
                degree="Bachelor's degree",
                field_of_study="Computer Science",
            )
        ],
    )

    assert len(job.education_requirements) == 1


def test_job_description_with_certifications_and_languages():
    job = JobDescription(
        description="Cloud engineering role.",
        certifications=["AWS Certified Cloud Practitioner"],
        languages=["English", "French"],
    )

    assert "English" in job.languages
    assert len(job.certifications) == 1


def test_job_description_rejects_empty_description():
    with pytest.raises(ValidationError):
        JobDescription(description="")


def test_job_description_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        JobDescription(
            description="Data Engineer role.",
            unknown_field="invalid",
        )


def test_job_description_defaults_are_independent():
    first = JobDescription(description="First job.")
    second = JobDescription(description="Second job.")

    first.responsibilities.append("Build pipelines")

    assert second.responsibilities == []


def test_successful_job_analysis_result():
    job = JobDescription(
        job_title="Data Analyst",
        description="Analyze business data.",
    )

    result = JobAnalysisResult(
        success=True,
        job=job,
    )

    assert result.success is True
    assert result.job.job_title == "Data Analyst"
    assert result.errors == []


def test_failed_job_analysis_result():
    result = JobAnalysisResult(
        success=False,
        errors=["Job description could not be parsed."],
    )

    assert result.success is False
    assert result.job is None
    assert len(result.errors) == 1


def test_analysis_result_defaults():
    result = JobAnalysisResult(success=True)

    assert result.warnings == []
    assert result.errors == []
    assert result.analysis_version == "1.0.0"

