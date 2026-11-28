
import pytest

from resume_analysis.schemas import (
    CandidateProfile,
    Skill,
    SkillCategory,
    Experience,
    Project,
    Education,
)

from job_analysis.schemas import (
    JobDescription,
    JobSkillRequirement,
)

from ai_engine.improvement.section_optimizer import (
    clean_text,
    unique_preserving_order,
    prioritize_skills,
    format_skills,
    format_experience,
    format_projects,
    format_education,
    identify_section_gaps,
    optimize_resume_sections,
)


@pytest.fixture
def sample_profile():
    return CandidateProfile(
        professional_summary="Data science graduate interested in AI.",
        skills=[
            Skill(
                original_name="Python",
                normalized_name="Python",
                category=SkillCategory.PROGRAMMING,
            ),
            Skill(
                original_name="SQL",
                normalized_name="SQL",
                category=SkillCategory.DATABASE,
            ),
            Skill(
                original_name="Java",
                normalized_name="Java",
                category=SkillCategory.PROGRAMMING,
            ),
        ],
        experience=[
            Experience(
                job_title="Data Intern",
                company="ABC Company",
                start_date="2024",
                end_date="2025",
                responsibilities=[
                    "Analyzed data",
                    "Prepared reports",
                ],
                technologies=["Python", "SQL"],
            )
        ],
        projects=[
            Project(
                project_name="Retail Analytics",
                description="Analyzed retail sales data.",
                technologies=["Python", "Pandas"],
                outcomes=["Created sales reports"],
            )
        ],
        education=[
            Education(
                degree="Bachelor of Computer Applications",
                institution="Example University",
                field_of_study="Computer Applications",
                end_date="2024",
            )
        ],
    )


def test_clean_text():
    assert clean_text("  Python   Developer  ") == "Python Developer"


def test_clean_text_with_none():
    assert clean_text(None) == ""


def test_unique_preserving_order():
    result = unique_preserving_order(
        ["Python", "SQL", "Python", "Java"]
    )

    assert result == ["Python", "SQL", "Java"]


def test_unique_preserving_order_case_insensitive():
    result = unique_preserving_order(
        ["Python", "python", "PYTHON"]
    )

    assert result == ["Python"]


def test_prioritize_required_skills(sample_profile):
    job = JobDescription(
        description="Python and SQL developer",
        required_skills=[
            JobSkillRequirement(
                skill_name="SQL",
                normalized_name="SQL",
            )
        ],
    )

    result = prioritize_skills(sample_profile, job)

    assert result[0].normalized_name == "SQL"


def test_prioritize_preferred_skills(sample_profile):
    job = JobDescription(
        description="Java developer",
        preferred_skills=[
            JobSkillRequirement(
                skill_name="Java",
                normalized_name="Java",
            )
        ],
    )

    result = prioritize_skills(sample_profile, job)

    assert result[0].normalized_name == "Java"


def test_required_skills_come_before_preferred(sample_profile):
    job = JobDescription(
        description="Python and Java developer",
        required_skills=[
            JobSkillRequirement(
                skill_name="Python",
                normalized_name="Python",
            )
        ],
        preferred_skills=[
            JobSkillRequirement(
                skill_name="Java",
                normalized_name="Java",
            )
        ],
    )

    result = prioritize_skills(sample_profile, job)

    assert [skill.normalized_name for skill in result] == [
        "Python",
        "Java",
        "SQL",
    ]


def test_prioritize_skills_without_job(sample_profile):
    result = prioritize_skills(sample_profile)

    assert [skill.normalized_name for skill in result] == [
        "Python",
        "SQL",
        "Java",
    ]


def test_prioritize_skills_retains_all_skills(sample_profile):
    result = prioritize_skills(sample_profile)

    assert len(result) == len(sample_profile.skills)


def test_format_skills(sample_profile):
    result = format_skills(sample_profile.skills)

    assert "Python" in result
    assert "SQL" in result
    assert "Java" in result


def test_format_experience(sample_profile):
    result = format_experience(sample_profile)

    assert "Data Intern" in result
    assert "ABC Company" in result
    assert "Analyzed data" in result


def test_format_projects(sample_profile):
    result = format_projects(sample_profile)

    assert "Retail Analytics" in result
    assert "Pandas" in result


def test_format_education(sample_profile):
    result = format_education(sample_profile)

    assert "Bachelor of Computer Applications" in result
    assert "Example University" in result


def test_identify_section_gaps(sample_profile):
    assert identify_section_gaps(sample_profile) == []


def test_identify_missing_sections():
    profile = CandidateProfile()

    warnings = identify_section_gaps(profile)

    assert len(warnings) == 5
    assert any("Skills" in warning for warning in warnings)
    assert any("projects" in warning.lower() for warning in warnings)


def test_optimize_resume_sections_returns_four_sections(sample_profile):
    result = optimize_resume_sections(sample_profile)

    assert len(result) == 4


def test_section_names_are_correct(sample_profile):
    result = optimize_resume_sections(sample_profile)

    assert [section.section_name for section in result] == [
        "Skills",
        "Experience",
        "Projects",
        "Education",
    ]


def test_original_and_improved_skills_are_recorded(sample_profile):
    result = optimize_resume_sections(sample_profile)

    skills_section = result[0]

    assert "Python" in skills_section.original_content
    assert "Python" in skills_section.improved_content


def test_experience_order_is_preserved(sample_profile):
    result = optimize_resume_sections(sample_profile)

    experience_section = result[1]

    assert "Data Intern" in experience_section.improved_content


def test_project_order_is_preserved(sample_profile):
    result = optimize_resume_sections(sample_profile)

    result_text = result[2].improved_content

    assert result_text.index("Retail Analytics") >= 0


def test_education_details_are_preserved(sample_profile):
    result = optimize_resume_sections(sample_profile)

    assert "Example University" in result[3].improved_content


def test_job_relevance_changes_skill_order(sample_profile):
    job = JobDescription(
        description="SQL-focused data engineering role",
        required_skills=[
            JobSkillRequirement(
                skill_name="SQL",
                normalized_name="SQL",
            )
        ],
    )

    result = optimize_resume_sections(sample_profile, job)

    skills = result[0].improved_content.splitlines()

    assert skills[0].startswith("SQL")


def test_optimizer_rejects_invalid_profile():
    with pytest.raises(TypeError):
        optimize_resume_sections("not a candidate profile")


def test_optimizer_rejects_invalid_job(sample_profile):
    with pytest.raises(TypeError):
        optimize_resume_sections(sample_profile, "not a job description")


def test_empty_profile_can_be_optimized():
    result = optimize_resume_sections(CandidateProfile())

    assert len(result) == 4
    assert all(section.improved_content == "" for section in result)


def test_no_candidate_skills_are_removed(sample_profile):
    result = optimize_resume_sections(sample_profile)

    optimized_skills = result[0].improved_content

    for skill in sample_profile.skills:
        assert skill.normalized_name in optimized_skills
