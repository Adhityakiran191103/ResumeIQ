
"""
ResumeIQ - RESUME ANALYSIS SCHEMA TESTS

File: tests/test_resume_analysis_schemas.py
"""

import pytest

from pydantic import ValidationError

from resume_analysis.schemas import (
    ContactInformation,
    Skill,
    SkillCategory,
    ProficiencyLevel,
    Experience,
    Education,
    Project,
    Certification,
    CandidateProfile,
    ResumeAnalysisResult,
)


def test_contact_information():

    contact = ContactInformation(
        full_name="Adhitya Kiran",
        email="adhitya@example.com",
        location="France",
    )

    assert contact.full_name == "Adhitya Kiran"
    assert contact.email == "adhitya@example.com"


def test_optional_contact_information():

    contact = ContactInformation(
        full_name="Adhitya Kiran"
    )

    assert contact.email is None
    assert contact.phone is None


def test_skill_model():

    skill = Skill(
        original_name="Python",
        normalized_name="Python",
        category=SkillCategory.PROGRAMMING,
        proficiency=ProficiencyLevel.NOT_SPECIFIED,
        evidence="Technical Skills: Python, SQL",
    )

    assert skill.normalized_name == "Python"
    assert skill.category == SkillCategory.PROGRAMMING


def test_empty_skill_name_rejected():

    with pytest.raises(ValidationError):

        Skill(
            original_name="",
            normalized_name="",
        )


def test_experience_model():

    experience = Experience(
        job_title="Data Analyst Intern",
        company="ABC Company",
        responsibilities=[
            "Data cleaning",
            "Report generation",
        ],
        technologies=["Python", "SQL"],
    )

    assert experience.job_title == "Data Analyst Intern"
    assert len(experience.responsibilities) == 2


def test_education_model():

    education = Education(
        degree="Bachelor of Computer Applications",
        institution="Example University",
        field_of_study="Computer Applications",
    )

    assert education.degree == (
        "Bachelor of Computer Applications"
    )


def test_project_model():

    project = Project(
        project_name="Retail Intelligence System",
        technologies=["Python", "Pandas", "SQL"],
        outcomes=["Created a sales analytics pipeline"],
    )

    assert project.project_name == "Retail Intelligence System"
    assert "Python" in project.technologies


def test_certification_model():

    certification = Certification(
        certification_name="Python Certification",
        issuing_organization="Example Institute",
    )

    assert certification.certification_name == (
        "Python Certification"
    )


def test_candidate_profile():

    profile = CandidateProfile(
        contact=ContactInformation(
            full_name="Adhitya Kiran"
        ),
        skills=[
            Skill(
                original_name="Python",
                normalized_name="Python",
                category=SkillCategory.PROGRAMMING,
            )
        ],
        experience=[
            Experience(
                job_title="Data Analyst Intern",
                company="ABC Company",
            )
        ],
    )

    assert profile.contact.full_name == "Adhitya Kiran"
    assert len(profile.skills) == 1
    assert len(profile.experience) == 1


def test_candidate_profiles_have_independent_lists():

    profile_one = CandidateProfile()
    profile_two = CandidateProfile()

    profile_one.languages.append("English")

    assert profile_one.languages == ["English"]
    assert profile_two.languages == []


def test_resume_analysis_result():

    result = ResumeAnalysisResult(
        success=True,
        file_name="resume.pdf",
        profile=CandidateProfile(
            contact=ContactInformation(
                full_name="Adhitya Kiran"
            )
        ),
    )

    assert result.success is True
    assert result.file_name == "resume.pdf"

    assert (
        result.profile.contact.full_name
        == "Adhitya Kiran"
    )


def test_unexpected_profile_field_rejected():

    with pytest.raises(ValidationError):

        CandidateProfile(
            unknown_field="Unexpected data"
        )
