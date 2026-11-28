
from unittest.mock import MagicMock, patch

import numpy as np

from resume_analysis.schemas import Skill
from job_analysis.schemas import JobSkillRequirement
from ai_engine.scoring.schemas import MatchLevel

from ai_engine.scoring.semantic_matcher import (
    calculate_semantic_similarity,
    calculate_semantic_match,
    match_semantic_skills,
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


def test_empty_text_similarity():
    assert calculate_semantic_similarity("", "Python") == 0.0
    assert calculate_semantic_similarity("Python", "") == 0.0


@patch("ai_engine.scoring.semantic_matcher.load_embedding_model")
def test_similarity_uses_embedding_model(mock_loader):
    mock_model = MagicMock()
    mock_model.encode.return_value = np.array([
        [1.0, 0.0],
        [0.8, 0.6],
    ])
    mock_loader.return_value = mock_model

    score = calculate_semantic_similarity(
        "machine learning",
        "predictive modelling",
    )

    assert score == 0.8
    mock_model.encode.assert_called_once()


@patch("ai_engine.scoring.semantic_matcher.calculate_semantic_similarity")
def test_semantic_match(mock_similarity):
    mock_similarity.return_value = 0.90

    resume = create_resume_skill(
        "Machine Learning",
        "Built predictive models.",
    )
    job = create_job_requirement(
        "Machine Learning",
        "Develop machine learning models.",
    )

    result = calculate_semantic_match(resume, job)

    assert result.match_level == MatchLevel.SEMANTIC
    assert result.confidence == 0.90


@patch("ai_engine.scoring.semantic_matcher.calculate_semantic_similarity")
def test_partial_match(mock_similarity):
    mock_similarity.return_value = 0.72

    resume = create_resume_skill(
        "Python",
        "Created data processing scripts.",
    )
    job = create_job_requirement(
        "Data Engineering",
        "Build data pipelines.",
    )

    result = calculate_semantic_match(resume, job)

    assert result.match_level == MatchLevel.PARTIAL



@patch("ai_engine.scoring.semantic_matcher.calculate_semantic_match")
def test_match_multiple_requirements(mock_match):
    mock_match.side_effect = [
        MagicMock(confidence=0.90, skill_name="Python"),
        MagicMock(confidence=0.75, skill_name="Python"),
        MagicMock(confidence=0.70, skill_name="SQL"),
        MagicMock(confidence=0.95, skill_name="SQL"),
    ]

    resume_skills = [
        create_resume_skill("Python"),
        create_resume_skill("SQL"),
    ]

    requirements = [
        create_job_requirement("Python"),
        create_job_requirement("SQL"),
    ]

    results = match_semantic_skills(resume_skills, requirements)

    assert len(results) == 2
    assert results[0].skill_name == "Python"
    assert results[0].confidence == 0.90
    assert results[1].skill_name == "SQL"
    assert results[1].confidence == 0.95
    assert mock_match.call_count == 4


def test_empty_resume_skills():
    requirements = [create_job_requirement("Python")]

    results = match_semantic_skills([], requirements)

    assert len(results) == 1
    assert results[0].match_level == MatchLevel.MISSING
    assert results[0].confidence == 0.0


@patch("ai_engine.scoring.semantic_matcher.load_embedding_model")
def test_similarity_is_clamped_to_valid_range(mock_loader):
    mock_model = MagicMock()

    # Simulate an invalid similarity above 1.0.
    mock_model.encode.return_value = np.array([
        [1.2, 0.0],
        [1.0, 0.0],
    ])

    mock_loader.return_value = mock_model

    result = calculate_semantic_similarity(
        "Python",
        "Programming",
    )

    assert result == 1.0
