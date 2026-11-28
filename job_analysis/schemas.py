
"""
Job Description Schemas
-----------------------
Defines validated data structures for job description analysis.

These schemas will later be used by:
- Job description parsing
- Required/preferred skill extraction
- Experience and education analysis
- Resume-to-job matching
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------
# 1. Base model
# ---------------------------------------------------------

class JobBaseModel(BaseModel):
    """Common validation rules for all job analysis models."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


# ---------------------------------------------------------
# 2. Requirement classification
# ---------------------------------------------------------

class RequirementLevel(str, Enum):
    REQUIRED = "required"
    PREFERRED = "preferred"
    OPTIONAL = "optional"


class RequirementCategory(str, Enum):
    TECHNICAL_SKILL = "technical_skill"
    SOFT_SKILL = "soft_skill"
    EXPERIENCE = "experience"
    EDUCATION = "education"
    CERTIFICATION = "certification"
    LANGUAGE = "language"
    OTHER = "other"


# ---------------------------------------------------------
# 3. Job skill requirements
# ---------------------------------------------------------

class JobSkillRequirement(JobBaseModel):
    """Represents one skill requested in a job description."""

    skill_name: str = Field(min_length=1)
    normalized_name: str = Field(min_length=1)

    level: RequirementLevel = RequirementLevel.REQUIRED

    category: RequirementCategory = (
        RequirementCategory.TECHNICAL_SKILL
    )

    evidence: Optional[str] = None


# ---------------------------------------------------------
# 4. Experience requirements
# ---------------------------------------------------------

class JobExperienceRequirement(JobBaseModel):
    """Represents the experience expected from a candidate."""

    minimum_years: Optional[float] = Field(
        default=None,
        ge=0,
    )

    maximum_years: Optional[float] = Field(
        default=None,
        ge=0,
    )

    experience_level: Optional[str] = None

    description: Optional[str] = None


# ---------------------------------------------------------
# 5. Education requirements
# ---------------------------------------------------------

class JobEducationRequirement(JobBaseModel):
    """Represents the educational qualifications requested."""

    degree: Optional[str] = None

    field_of_study: Optional[str] = None

    minimum_grade: Optional[str] = None

    description: Optional[str] = None


# ---------------------------------------------------------
# 6. Complete job description
# ---------------------------------------------------------

class JobDescription(JobBaseModel):
    """Structured representation of a job posting."""

    job_title: Optional[str] = None

    company_name: Optional[str] = None

    location: Optional[str] = None

    employment_type: Optional[str] = None

    seniority_level: Optional[str] = None

    description: str = Field(min_length=1)

    responsibilities: list[str] = Field(
        default_factory=list
    )

    required_skills: list[JobSkillRequirement] = Field(
        default_factory=list
    )

    preferred_skills: list[JobSkillRequirement] = Field(
        default_factory=list
    )

    experience_requirements: list[
        JobExperienceRequirement
    ] = Field(default_factory=list)

    education_requirements: list[
        JobEducationRequirement
    ] = Field(default_factory=list)

    certifications: list[str] = Field(
        default_factory=list
    )

    languages: list[str] = Field(
        default_factory=list
    )

    source_text: Optional[str] = None


# ---------------------------------------------------------
# 7. Job analysis result
# ---------------------------------------------------------

class JobAnalysisResult(JobBaseModel):
    """Standard output returned by the job analysis engine."""

    success: bool

    job: Optional[JobDescription] = None

    warnings: list[str] = Field(
        default_factory=list
    )

    errors: list[str] = Field(
        default_factory=list
    )

    analysis_version: str = "1.0.0"
