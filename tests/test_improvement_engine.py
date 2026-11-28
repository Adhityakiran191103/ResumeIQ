
import pytest

from resume_analysis.schemas import (
    CandidateProfile,
    Skill,
    SkillCategory,
    Experience,
    Project,
)

from job_analysis.schemas import (
    JobDescription,
    JobSkillRequirement,
)

from ai_engine.improvement.improvement_engine import (
    extract_job_keywords,
    create_content_improvement,
    improve_bullet_collection,
    improve_achievement_collection,
    collect_resume_bullets,
    build_improved_sections,
    generate_improvements,
)

from ai_engine.improvement.schemas import (
    ImprovementType,
)


@pytest.fixture
def sample_profile():
    return CandidateProfile(
        professional_summary="Worked on data analysis projects.",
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
        ],
        experience=[
            Experience(
                job_title="Data Analyst Intern",
                company="ABC Company",
                responsibilities=[
                    "Worked on data analysis",
                    "Helped with SQL reporting",
                ],
                achievements=[
                    "Worked on a reporting project",
                ],
            )
        ],
        projects=[
            Project(
                project_name="Retail Analytics",
                responsibilities=[
                    "Worked on retail sales analysis",
                ],
                outcomes=[
                    "Reduced processing time by 25%",
                ],
            )
        ],
    )


@pytest.fixture
def sample_job():
    return JobDescription(
        job_title="Data Engineer Intern",
        description="Python and SQL data engineering role.",
        required_skills=[
            JobSkillRequirement(
                skill_name="Python",
                normalized_name="Python",
            ),
            JobSkillRequirement(
                skill_name="SQL",
                normalized_name="SQL",
            ),
        ],
    )


def test_extract_job_keywords(sample_job):
    result = extract_job_keywords(sample_job)

    assert result == ["Python", "SQL"]


def test_extract_job_keywords_without_job():
    assert extract_job_keywords(None) == []


def test_create_content_improvement():
    result = create_content_improvement(
        improvement_type=ImprovementType.BULLET_POINT,
        original_text="Worked on data analysis",
        improved_text="Contributed to data analysis.",
        reason="Improved wording.",
    )

    assert result is not None
    assert result.original_text == "Worked on data analysis"


def test_create_content_improvement_rejects_unchanged_text():
    result = create_content_improvement(
        improvement_type=ImprovementType.BULLET_POINT,
        original_text="Python developer",
        improved_text="Python developer",
        reason="No change.",
    )

    assert result is None


def test_improve_bullet_collection():
    results = improve_bullet_collection(
        ["Helped with data analysis"],
        ["Python"],
        ImprovementType.BULLET_POINT,
    )

    assert len(results) == 1
    assert results[0].improved_text.casefold().startswith("supported")


def test_improve_bullet_collection_ignores_empty_entries():
    results = improve_bullet_collection(
        ["", "   "],
        [],
        ImprovementType.BULLET_POINT,
    )

    assert results == []


def test_improve_achievement_collection():
    results, warnings = improve_achievement_collection(
        ["Worked on reporting"]
    )

    assert len(results) == 1
    assert results[0].improved_text.startswith("Contributed to")
    assert isinstance(warnings, list)


def test_improve_achievement_collection_does_not_invent_metrics():
    results, warnings = improve_achievement_collection(
        ["Worked on reporting"]
    )

    assert "30%" not in results[0].improved_text
    assert any("measurable evidence" in item for item in warnings)


def test_collect_resume_bullets(sample_profile):
    experience, projects = collect_resume_bullets(sample_profile)

    assert len(experience) == 2
    assert len(projects) == 1


def test_build_improved_sections(sample_profile):
    sections = build_improved_sections(
        sample_profile,
        None,
        [],
    )

    assert len(sections) == 4


def test_generate_improvements_returns_success(sample_profile):
    result = generate_improvements(
        sample_profile,
        "sample_resume.pdf",
    )

    assert result.success is True
    assert result.file_name == "sample_resume.pdf"


def test_generate_improvements_contains_sections(sample_profile):
    result = generate_improvements(sample_profile)

    assert len(result.sections) == 4


def test_generate_improvements_contains_bullet_improvements(sample_profile):
    result = generate_improvements(sample_profile)

    assert any(
        item.improvement_type == ImprovementType.BULLET_POINT
        for item in result.improvements
    )


def test_generate_improvements_with_job(sample_profile, sample_job):
    result = generate_improvements(
        sample_profile,
        "sample_resume.pdf",
        sample_job,
    )

    assert result.success is True


def test_generate_improvements_rejects_invalid_profile():
    with pytest.raises(TypeError):
        generate_improvements("invalid")


def test_generate_improvements_rejects_invalid_filename(sample_profile):
    with pytest.raises(ValueError):
        generate_improvements(sample_profile, "")


def test_generate_improvements_rejects_invalid_job(sample_profile):
    with pytest.raises(TypeError):
        generate_improvements(
            sample_profile,
            job="invalid",
        )


def test_generated_summary_without_original_is_warning():
    profile = CandidateProfile(
        skills=[
            Skill(
                original_name="Python",
                normalized_name="Python",
                category=SkillCategory.PROGRAMMING,
            )
        ]
    )

    result = generate_improvements(profile)

    assert result.success is True
    assert any(
        "professional summary was generated" in warning.lower()
        for warning in result.warnings
    )


def test_empty_profile_returns_valid_result():
    result = generate_improvements(CandidateProfile())

    assert result.success is True
    assert isinstance(result.improvements, list)


def test_filename_is_trimmed(sample_profile):
    result = generate_improvements(
        sample_profile,
        "  resume.pdf  ",
    )

    assert result.file_name == "resume.pdf"
