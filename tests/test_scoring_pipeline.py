
import pytest
from unittest.mock import patch

from resume_analysis.schemas import (
    CandidateProfile,
    Skill,
    Certification,
    ResumeAnalysisResult,
)

from job_analysis.schemas import (
    JobDescription,
    JobSkillRequirement,
    JobAnalysisResult,
)

from ai_engine.scoring.schemas import MatchLevel

from ai_engine.scoring.scoring_pipeline import (
    match_certifications,
    match_languages,
    match_skills,
    score_resume_against_job,
    score_analysis_results,
)


# ---------------------------------------------------------
# TEST DATA FACTORIES
# ---------------------------------------------------------

def create_resume():
    """Create a sample candidate profile for testing."""

    return CandidateProfile(
        skills=[
            Skill(
                original_name="Python",
                normalized_name="python",
                evidence="Built Python applications.",
            ),
            Skill(
                original_name="SQL",
                normalized_name="sql",
                evidence="Used SQL for data analysis.",
            ),
        ],
        certifications=[
            Certification(
                certification_name="AWS Certified Cloud Practitioner",
                issuing_organization="Amazon",
            )
        ],
        languages=["English", "French"],
    )


def create_job():
    """Create a sample job description for testing."""

    return JobDescription(
        job_title="Data Engineer Intern",
        description="Looking for a Python and SQL developer.",
        required_skills=[
            JobSkillRequirement(
                skill_name="Python",
                normalized_name="python",
            ),
            JobSkillRequirement(
                skill_name="SQL",
                normalized_name="sql",
            ),
            JobSkillRequirement(
                skill_name="AWS",
                normalized_name="aws",
            ),
        ],
        preferred_skills=[
            JobSkillRequirement(
                skill_name="Docker",
                normalized_name="docker",
            )
        ],
        certifications=[
            "AWS Certified Cloud Practitioner",
            "Azure Certification",
        ],
        languages=["English", "German"],
    )


# ---------------------------------------------------------
# CERTIFICATION MATCHING TESTS
# ---------------------------------------------------------

def test_match_certifications():
    """Check exact and missing certification matches."""

    resume = create_resume()
    job = create_job()

    results = match_certifications(resume, job)

    assert len(results) == 2
    assert results[0].match_level == MatchLevel.EXACT
    assert results[1].match_level == MatchLevel.MISSING


# ---------------------------------------------------------
# LANGUAGE MATCHING TESTS
# ---------------------------------------------------------

def test_match_languages():
    """Check exact and missing language matches."""

    resume = create_resume()
    job = create_job()

    results = match_languages(resume, job)

    assert len(results) == 2
    assert results[0].match_level == MatchLevel.EXACT
    assert results[1].match_level == MatchLevel.MISSING


# ---------------------------------------------------------
# KEYWORD AND SEMANTIC MATCHING TESTS
# ---------------------------------------------------------

@patch("ai_engine.scoring.scoring_pipeline.match_semantic_skills")
def test_exact_skill_matches_skip_semantic_matching(mock_semantic):
    """Exact keyword matches should not need semantic matching."""

    resume = create_resume()

    job = JobDescription(
        description="Python and SQL required.",
        required_skills=[
            JobSkillRequirement(
                skill_name="Python",
                normalized_name="python",
            )
        ],
    )

    required, preferred = match_skills(resume, job)

    assert len(required) == 1
    assert required[0].match_level == MatchLevel.EXACT
    assert preferred == []

    mock_semantic.assert_not_called()


@patch("ai_engine.scoring.scoring_pipeline.match_semantic_skills")
def test_semantic_matching_is_used_for_unmatched_skills(mock_semantic):
    """Semantic matching should be used for unmatched keywords."""

    from ai_engine.scoring.schemas import SkillMatch

    mock_semantic.return_value = [
        SkillMatch(
            skill_name="Machine Learning",
            normalized_name="machine learning",
            match_level=MatchLevel.SEMANTIC,
            confidence=0.90,
        )
    ]

    resume = create_resume()

    job = JobDescription(
        description="Machine learning required.",
        required_skills=[
            JobSkillRequirement(
                skill_name="Machine Learning",
                normalized_name="machine learning",
            )
        ],
    )

    required, _ = match_skills(resume, job)

    assert required[0].match_level == MatchLevel.SEMANTIC
    mock_semantic.assert_called_once()


# ---------------------------------------------------------
# UNIFIED SCORING PIPELINE TESTS
# ---------------------------------------------------------

@patch("ai_engine.scoring.scoring_pipeline.match_semantic_skills")
def test_unified_scoring_pipeline(mock_semantic):
    """Test the complete scoring pipeline."""

    from ai_engine.scoring.schemas import SkillMatch

    # Return missing matches for semantic fallback.
    mock_semantic.side_effect = lambda skills, requirements: [
        SkillMatch(
            skill_name=req.skill_name,
            normalized_name=req.normalized_name,
            match_level=MatchLevel.MISSING,
            confidence=0.0,
        )
        for req in requirements
    ]

    resume = create_resume()
    job = create_job()

    result = score_resume_against_job(resume, job)

    assert 0 <= result.overall_score <= 100
    assert len(result.skill_matches) == 8
    assert len(result.recommendations) > 0
    assert "AWS" in result.missing_requirements


def test_empty_job_requirements():
    """An empty job description should not generate recommendations."""

    resume = create_resume()

    job = JobDescription(
        description="General internship opportunity."
    )

    result = score_resume_against_job(resume, job)

    assert result.overall_score == 0.0
    assert result.skill_matches == []
    assert result.recommendations == []


# ---------------------------------------------------------
# PHASE 3 + PHASE 4 + PHASE 5 INTEGRATION TESTS
# ---------------------------------------------------------

def test_score_analysis_results_success():
    """Successful resume and job analyses should be scored."""

    resume = create_resume()
    job = create_job()

    resume_result = ResumeAnalysisResult(
        success=True,
        file_name="resume.pdf",
        profile=resume,
    )

    job_result = JobAnalysisResult(
        success=True,
        job=job,
    )

    result = score_analysis_results(
        resume_result,
        job_result,
    )

    assert 0 <= result.overall_score <= 100
    assert len(result.skill_matches) > 0


def test_score_analysis_results_rejects_failed_resume():
    """A failed resume analysis must not be scored."""

    resume_result = ResumeAnalysisResult(
        success=False,
        file_name="resume.pdf",
        errors=["Unable to extract resume text."],
    )

    job_result = JobAnalysisResult(
        success=True,
        job=create_job(),
    )

    with pytest.raises(
        ValueError,
        match="Resume analysis failed",
    ):
        score_analysis_results(
            resume_result,
            job_result,
        )


def test_score_analysis_results_rejects_missing_resume_profile():
    """A successful resume result without a profile must be rejected."""

    resume_result = ResumeAnalysisResult(
        success=True,
        file_name="resume.pdf",
        profile=None,
    )

    job_result = JobAnalysisResult(
        success=True,
        job=create_job(),
    )

    with pytest.raises(
        ValueError,
        match="no candidate profile",
    ):
        score_analysis_results(
            resume_result,
            job_result,
        )


def test_score_analysis_results_rejects_failed_job():
    """A failed job analysis must not be scored."""

    resume_result = ResumeAnalysisResult(
        success=True,
        file_name="resume.pdf",
        profile=create_resume(),
    )

    job_result = JobAnalysisResult(
        success=False,
        errors=["Unable to parse job description."],
    )

    with pytest.raises(
        ValueError,
        match="Job description analysis failed",
    ):
        score_analysis_results(
            resume_result,
            job_result,
        )


def test_score_analysis_results_rejects_missing_job():
    """A successful job result without a job description must be rejected."""

    resume_result = ResumeAnalysisResult(
        success=True,
        file_name="resume.pdf",
        profile=create_resume(),
    )

    job_result = JobAnalysisResult(
        success=True,
        job=None,
    )

    with pytest.raises(
        ValueError,
        match="no job description",
    ):
        score_analysis_results(
            resume_result,
            job_result,
        )
