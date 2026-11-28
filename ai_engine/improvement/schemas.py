
"""
Resume Improvement Schemas
--------------------------
Defines structured models for storing resume improvement
suggestions, revised content, and supporting evidence.

The models ensure that improvements remain traceable
to the candidate's original resume information.
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


# ---------------------------------------------------------
# BASE MODEL
# ---------------------------------------------------------

class ImprovementBaseModel(BaseModel):
    """
    Common configuration for all improvement models.

    extra='forbid' prevents unexpected fields.
    str_strip_whitespace removes unnecessary surrounding spaces.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


# ---------------------------------------------------------
# ENUMS
# ---------------------------------------------------------

class ImprovementType(str, Enum):
    BULLET_POINT = "bullet_point"
    PROFESSIONAL_SUMMARY = "professional_summary"
    ACHIEVEMENT = "achievement"
    SKILLS_SECTION = "skills_section"
    EXPERIENCE_SECTION = "experience_section"
    PROJECT_SECTION = "project_section"
    EDUCATION_SECTION = "education_section"


class ImprovementPriority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ImprovementStatus(str, Enum):
    SUGGESTED = "suggested"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


# ---------------------------------------------------------
# INDIVIDUAL CONTENT IMPROVEMENT
# ---------------------------------------------------------

class ContentImprovement(ImprovementBaseModel):
    """
    Represents one suggested improvement to resume content.

    original_text:
        Existing text from the candidate's resume.

    improved_text:
        Suggested replacement text.

    source_evidence:
        Supporting information from the original resume.

    related_requirement:
        Optional requirement from the target job description.
    """

    improvement_type: ImprovementType

    original_text: str = Field(min_length=1)

    improved_text: str = Field(min_length=1)

    reason: str = Field(min_length=1)

    priority: ImprovementPriority = ImprovementPriority.MEDIUM

    source_evidence: list[str] = Field(default_factory=list)

    related_requirement: Optional[str] = None

    status: ImprovementStatus = ImprovementStatus.SUGGESTED

    @model_validator(mode="after")
    def validate_improvement(self):
        """Ensure that the suggestion actually changes the text."""

        if self.original_text == self.improved_text:
            raise ValueError(
                "Improved text must differ from original text."
            )

        return self


# ---------------------------------------------------------
# SECTION-LEVEL IMPROVEMENT
# ---------------------------------------------------------

class SectionImprovement(ImprovementBaseModel):
    """
    Stores improvements belonging to one resume section.
    """

    section_name: str = Field(min_length=1)

    original_content: str = ""

    improved_content: str = ""

    improvements: list[ContentImprovement] = Field(
        default_factory=list
    )


# ---------------------------------------------------------
# COMPLETE RESUME IMPROVEMENT RESULT
# ---------------------------------------------------------

class ResumeImprovementResult(ImprovementBaseModel):
    """
    Stores the complete output of the resume improvement engine.
    """

    success: bool

    file_name: str

    overall_summary: str = ""

    sections: list[SectionImprovement] = Field(
        default_factory=list
    )

    improvements: list[ContentImprovement] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(default_factory=list)

    errors: list[str] = Field(default_factory=list)

    improvement_version: str = "1.0.0"

    @model_validator(mode="after")
    def validate_result(self):
        """Prevent a successful result from containing errors."""

        if self.success and self.errors:
            raise ValueError(
                "A successful improvement result cannot contain errors."
            )

        if not self.success and not self.errors:
            raise ValueError(
                "A failed improvement result must contain at least one error."
            )

        return self
