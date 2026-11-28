
"""
ResumeIQ - RESUME SECTION DETECTION ENGINE

File: document_processing/section_detector.py

PURPOSE:
Identify and categorize sections inside an extracted resume.

SUPPORTED SECTIONS:
- Contact information
- Professional summary
- Technical skills
- Work experience
- Projects
- Education
- Certifications
- Awards
- Languages
- Other

IMPORTANT:
This is a rule-based section detector.
It does not use an LLM or paid API.
"""

import re
from enum import Enum

from pydantic import BaseModel, Field

from document_processing.schemas import ExtractedDocument


# ----------------------------------------------------------
# SECTION 1: Define supported resume section categories
# ----------------------------------------------------------

class SectionType(str, Enum):

    CONTACT = "contact"
    SUMMARY = "summary"
    SKILLS = "skills"
    EXPERIENCE = "experience"
    PROJECTS = "projects"
    EDUCATION = "education"
    CERTIFICATIONS = "certifications"
    AWARDS = "awards"
    LANGUAGES = "languages"
    OTHER = "other"


# ----------------------------------------------------------
# SECTION 2: Define the detected section structure
# ----------------------------------------------------------

class ResumeSection(BaseModel):

    section_type: SectionType

    heading: str

    content: str

    start_line: int = Field(ge=0)

    end_line: int = Field(ge=0)


class SectionDetectionResult(BaseModel):

    success: bool

    sections: list[ResumeSection] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )


# ----------------------------------------------------------
# SECTION 3: Define heading aliases
# ----------------------------------------------------------

SECTION_ALIASES = {

    SectionType.SUMMARY: {
        "summary",
        "professional summary",
        "profile",
        "professional profile",
        "career summary",
        "objective",
        "career objective",
        "about me",
    },

    SectionType.SKILLS: {
        "skills",
        "technical skills",
        "core skills",
        "key skills",
        "technical expertise",
        "technologies",
        "tech stack",
    },

    SectionType.EXPERIENCE: {
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "work history",
        "career history",
        "internship experience",
    },

    SectionType.PROJECTS: {
        "projects",
        "personal projects",
        "academic projects",
        "technical projects",
        "key projects",
    },

    SectionType.EDUCATION: {
        "education",
        "academic background",
        "educational background",
        "academic qualifications",
        "qualifications",
    },

    SectionType.CERTIFICATIONS: {
        "certifications",
        "certificates",
        "licenses and certifications",
        "professional certifications",
    },

    SectionType.AWARDS: {
        "awards",
        "achievements",
        "honors",
        "honours",
        "accomplishments",
    },

    SectionType.LANGUAGES: {
        "languages",
        "language skills",
    },
}


# ----------------------------------------------------------
# SECTION 4: Normalize potential section headings
# ----------------------------------------------------------

def normalize_heading(text: str) -> str:

    """
    Convert a heading into a comparable format.

    Example:
        ' TECHNICAL SKILLS: ' -> 'technical skills'
    """

    text = text.strip().lower()

    # Remove numbering such as '1. Experience'.
    text = re.sub(
        r"^\d+[\.\)\-]\s*",
        "",
        text,
    )

    # Remove trailing punctuation.
    text = re.sub(
        r"[:\-–—]+$",
        "",
        text,
    )

    return " ".join(text.split())


# ----------------------------------------------------------
# SECTION 5: Identify whether a line is a section heading
# ----------------------------------------------------------

def detect_heading(line: str):

    normalized = normalize_heading(line)

    if not normalized:
        return None

    for section_type, aliases in SECTION_ALIASES.items():

        if normalized in aliases:
            return section_type

    return None


# ----------------------------------------------------------
# SECTION 6: Detect sections from extracted resume text
# ----------------------------------------------------------

def detect_resume_sections(
    document: ExtractedDocument,
) -> SectionDetectionResult:

    """
    Detect resume sections using extracted document text.

    The detector:
    1. Reads the normalized document text.
    2. Identifies known section headings.
    3. Groups lines under their corresponding headings.
    4. Returns structured ResumeSection objects.
    """

    # Handle documents without extractable text.
    if not document.full_text.strip():

        return SectionDetectionResult(
            success=False,
            warnings=[
                "No document text is available for section detection."
            ],
        )

    lines = document.full_text.splitlines()

    detected_sections = []

    current_heading = None
    current_type = None
    current_content = []
    current_start = 0

    # ------------------------------------------------------
    # Helper: Save the currently collected section
    # ------------------------------------------------------

    def save_current_section(end_line: int):

        if current_heading is None:
            return

        content = "\n".join(current_content).strip()

        detected_sections.append(
            ResumeSection(
                section_type=current_type,
                heading=current_heading,
                content=content,
                start_line=current_start,
                end_line=max(current_start, end_line),
            )
        )

    # ------------------------------------------------------
    # Process each line in document order
    # ------------------------------------------------------

    for line_index, line in enumerate(lines):

        cleaned_line = line.strip()

        if not cleaned_line:
            continue

        detected_type = detect_heading(cleaned_line)

        if detected_type is not None:

            # Save the previous section before starting
            # a new section.
            save_current_section(line_index - 1)

            current_heading = cleaned_line
            current_type = detected_type
            current_content = []
            current_start = line_index + 1

        else:

            # Lines before the first recognized heading
            # are treated as contact/introduction content.
            if current_heading is None:

                current_heading = "Contact Information"
                current_type = SectionType.CONTACT
                current_content = []
                current_start = line_index

            current_content.append(cleaned_line)

    # Save the final section.
    save_current_section(len(lines) - 1)

    warnings = []

    if not detected_sections:

        warnings.append(
            "No recognizable resume sections were detected."
        )

    # Check for commonly expected sections.
    detected_types = {
        section.section_type
        for section in detected_sections
    }

    for required_type in [
        SectionType.SKILLS,
        SectionType.EXPERIENCE,
        SectionType.EDUCATION,
    ]:

        if required_type not in detected_types:

            warnings.append(
                f"Could not identify the "
                f"{required_type.value} section."
            )

    return SectionDetectionResult(
        success=bool(detected_sections),
        sections=detected_sections,
        warnings=warnings,
    )
