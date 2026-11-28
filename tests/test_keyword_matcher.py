
import pytest

from resume_analysis.schemas import Skill
from job_analysis.schemas import JobSkillRequirement

from ai_engine.scoring.schemas import MatchLevel

from ai_engine.scoring.keyword_matcher import (
    normalize_keyword,
    calculate_keyword_match,
    match_job_skills,
    identify_missing_skills,
    calculate_keyword_coverage,
)


def create_resume_skill(name, evidence=None):
    return Skill(
        original_name=name,
        normalized_name=name.lower(),
        evidence=evidence,
    )


def create_job_requirement(name, evidence=None):
    return JobSkillRequirement(
        skill_name=name,
        normalized_name=name.lower(),
        evidence=evidence,
    )


def test_normalize_keyword():
    assert normalize_keyword(" Python ") == "python"


def test_normalize_keyword_alias():
    assert normalize_keyword("Postgres") == "postgresql"


def test_exact_keyword_match():
    resume = create_resume_skill(
        "Python",
        "Developed applications using Python."
    )
    job = create_job_requirement(
        "Python",
        "Python experience required."
    )

    result = calculate_keyword_match(resume, job)

    assert result.match_level == MatchLevel.EXACT
    assert result.confidence == 1.0


def test_missing_keyword_match():
    resume = create_resume_skill("Python")
    job = create_job_requirement("AWS")

    result = calculate_keyword_match(resume, job)

    assert result.match_level == MatchLevel.MISSING
    assert result.confidence == 0.0


def test_alias_keyword_match():
    resume = create_resume_skill("Postgres")
    job = create_job_requirement("PostgreSQL")

    result = calculate_keyword_match(resume, job)

    assert result.match_level == MatchLevel.EXACT


def test_match_multiple_requirements():
    resume_skills = [
        create_resume_skill("Python"),
        create_resume_skill("SQL"),
    ]

    requirements = [
        create_job_requirement("Python"),
        create_job_requirement("SQL"),
        create_job_requirement("AWS"),
    ]

    results = match_job_skills(resume_skills, requirements)

    assert len(results) == 3

    assert results[0].match_level == MatchLevel.EXACT
    assert results[1].match_level == MatchLevel.EXACT
    assert results[2].match_level == MatchLevel.MISSING


def test_identify_missing_skills():
    resume_skills = [create_resume_skill("Python")]

    requirements = [
        create_job_requirement("Python"),
        create_job_requirement("AWS"),
    ]

    results = match_job_skills(resume_skills, requirements)

    missing = identify_missing_skills(results)

    assert missing == ["AWS"]


def test_keyword_coverage():
    resume_skills = [
        create_resume_skill("Python"),
        create_resume_skill("SQL"),
    ]

    requirements = [
        create_job_requirement("Python"),
        create_job_requirement("SQL"),
        create_job_requirement("AWS"),
        create_job_requirement("Docker"),
    ]

    results = match_job_skills(resume_skills, requirements)

    assert calculate_keyword_coverage(results) == 50.0


def test_empty_keyword_coverage():
    assert calculate_keyword_coverage([]) == 0.0


def test_empty_resume_skills():
    requirements = [create_job_requirement("Python")]

    results = match_job_skills([], requirements)

    assert len(results) == 1
    assert results[0].match_level == MatchLevel.MISSING


def test_evidence_is_preserved():
    resume = create_resume_skill(
        "Python",
        "Built ETL pipelines using Python."
    )
    job = create_job_requirement(
        "Python",
        "Python is required."
    )

    result = calculate_keyword_match(resume, job)

    assert result.candidate_evidence == (
        "Built ETL pipelines using Python."
    )
    assert result.job_evidence == "Python is required."
