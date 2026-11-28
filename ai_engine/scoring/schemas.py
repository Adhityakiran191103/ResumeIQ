
"""
ATS Scoring Schemas
-------------------
Defines validated data structures shared by the ResumeIQ
scoring and recommendation components.
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ScoringBaseModel(BaseModel):
    """Base model enforcing strict and consistent validation."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


class MatchLevel(str, Enum):
    """Describes how well a requirement matches the candidate."""

    EXACT = "exact"
    PARTIAL = "partial"
    SEMANTIC = "semantic"
    MISSING = "missing"


class RequirementType(str, Enum):
    """Types of job requirements evaluated by ResumeIQ."""

    REQUIRED_SKILL = "required_skill"
    PREFERRED_SKILL = "preferred_skill"
    EXPERIENCE = "experience"
    EDUCATION = "education"
    CERTIFICATION = "certification"
    LANGUAGE = "language"


class SkillMatch(ScoringBaseModel):
    """Stores the matching result for one job skill."""

    skill_name: str = Field(min_length=1)
    normalized_name: str = Field(min_length=1)

    match_level: MatchLevel = MatchLevel.MISSING

    candidate_evidence: Optional[str] = None
    job_evidence: Optional[str] = None

    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class CategoryScore(ScoringBaseModel):
    """Stores a score for one evaluation category."""

    category: RequirementType

    score: float = Field(ge=0.0, le=100.0)

    matched_count: int = Field(default=0, ge=0)
    total_count: int = Field(default=0, ge=0)

    explanation: str = ""


class ScoreBreakdown(ScoringBaseModel):
    """Stores individual ATS scoring dimensions."""

    required_skills: CategoryScore
    preferred_skills: CategoryScore
    experience: CategoryScore
    education: CategoryScore
    certifications: CategoryScore
    languages: CategoryScore


class RecommendationPriority(str, Enum):
    """Importance level of a resume improvement."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ResumeRecommendation(ScoringBaseModel):
    """Represents one actionable resume improvement."""

    title: str = Field(min_length=1)
    description: str = Field(min_length=1)

    priority: RecommendationPriority = RecommendationPriority.MEDIUM

    related_requirement: Optional[str] = None
    evidence: Optional[str] = None


class ATSScoringResult(ScoringBaseModel):
    """Complete ATS compatibility assessment."""

    overall_score: float = Field(ge=0.0, le=100.0)

    score_breakdown: ScoreBreakdown

    skill_matches: list[SkillMatch] = Field(default_factory=list)

    recommendations: list[ResumeRecommendation] = Field(
        default_factory=list
    )

    strengths: list[str] = Field(default_factory=list)
    missing_requirements: list[str] = Field(default_factory=list)

    scoring_version: str = "1.0.0"
