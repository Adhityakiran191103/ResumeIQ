
"""
ResumeIQ - RESUME ANALYSIS DATA SCHEMAS

File: resume_analysis/schemas.py

PURPOSE:
Define standardized data structures for information
extracted and analyzed from a candidate's resume.

Document processing extracts document content.
Resume analysis understands candidate information.
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


# ==========================================================
# SECTION 1: COMMON BASE MODEL
# ==========================================================

class ResumeBaseModel(BaseModel):
    """
    Shared configuration for all analysis models.

    extra='forbid':
        Reject unexpected fields.

    str_strip_whitespace=True:
        Remove unnecessary whitespace around strings.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


# ==========================================================
# SECTION 2: ENUMERATIONS
# ==========================================================

class SkillCategory(str, Enum):

    PROGRAMMING = "programming"
    DATABASE = "database"
    CLOUD = "cloud"
    DATA_ANALYTICS = "data_analytics"
    MACHINE_LEARNING = "machine_learning"
    WEB_DEVELOPMENT = "web_development"
    DEVOPS = "devops"
    TOOLS = "tools"
    SOFT_SKILLS = "soft_skills"
    OTHER = "other"


class ProficiencyLevel(str, Enum):

    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"
    NOT_SPECIFIED = "not_specified"


# ==========================================================
# SECTION 3: CONTACT INFORMATION
# ==========================================================

class ContactInformation(ResumeBaseModel):

    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None

    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None


# ==========================================================
# SECTION 4: SKILLS
# ==========================================================

class Skill(ResumeBaseModel):

    original_name: str = Field(min_length=1)

    normalized_name: str = Field(min_length=1)

    category: SkillCategory = SkillCategory.OTHER

    proficiency: ProficiencyLevel = (
        ProficiencyLevel.NOT_SPECIFIED
    )

    evidence: Optional[str] = None


# ==========================================================
# SECTION 5: WORK EXPERIENCE
# ==========================================================

class Experience(ResumeBaseModel):

    job_title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None

    start_date: Optional[str] = None
    end_date: Optional[str] = None

    is_current: Optional[bool] = None

    responsibilities: list[str] = Field(
        default_factory=list
    )

    achievements: list[str] = Field(
        default_factory=list
    )

    technologies: list[str] = Field(
        default_factory=list
    )

    evidence: Optional[str] = None


# ==========================================================
# SECTION 6: EDUCATION
# ==========================================================

class Education(ResumeBaseModel):

    degree: Optional[str] = None
    institution: Optional[str] = None
    field_of_study: Optional[str] = None
    location: Optional[str] = None

    start_date: Optional[str] = None
    end_date: Optional[str] = None

    grade: Optional[str] = None
    evidence: Optional[str] = None


# ==========================================================
# SECTION 7: PROJECTS
# ==========================================================

class Project(ResumeBaseModel):

    project_name: Optional[str] = None
    description: Optional[str] = None

    technologies: list[str] = Field(
        default_factory=list
    )

    responsibilities: list[str] = Field(
        default_factory=list
    )

    outcomes: list[str] = Field(
        default_factory=list
    )

    project_url: Optional[str] = None
    evidence: Optional[str] = None


# ==========================================================
# SECTION 8: CERTIFICATIONS
# ==========================================================

class Certification(ResumeBaseModel):

    certification_name: str = Field(min_length=1)

    issuing_organization: Optional[str] = None

    issue_date: Optional[str] = None
    expiration_date: Optional[str] = None

    credential_id: Optional[str] = None
    credential_url: Optional[str] = None

    evidence: Optional[str] = None


# ==========================================================
# SECTION 9: COMPLETE CANDIDATE PROFILE
# ==========================================================

class CandidateProfile(ResumeBaseModel):

    contact: ContactInformation = Field(
        default_factory=ContactInformation
    )

    professional_summary: Optional[str] = None

    skills: list[Skill] = Field(
        default_factory=list
    )

    experience: list[Experience] = Field(
        default_factory=list
    )

    education: list[Education] = Field(
        default_factory=list
    )

    projects: list[Project] = Field(
        default_factory=list
    )

    certifications: list[Certification] = Field(
        default_factory=list
    )

    languages: list[str] = Field(
        default_factory=list
    )

    achievements: list[str] = Field(
        default_factory=list
    )


# ==========================================================
# SECTION 10: FINAL ANALYSIS RESULT
# ==========================================================

class ResumeAnalysisResult(ResumeBaseModel):

    success: bool

    file_name: str

    profile: Optional[CandidateProfile] = None

    warnings: list[str] = Field(
        default_factory=list
    )

    errors: list[str] = Field(
        default_factory=list
    )

    analysis_version: str = "1.0.0"
