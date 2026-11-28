
"""
Job Description Parser
----------------------
Validates and normalizes raw job description text.

This module prepares input for later analysis stages.
It does not yet extract skills, responsibilities,
experience requirements, or education requirements.
"""

import re
import unicodedata

from job_analysis.schemas import (
    JobAnalysisResult,
    JobDescription,
)


# ---------------------------------------------------------
# 1. Configuration
# ---------------------------------------------------------

# Protect the application from excessively large input.
MAX_JOB_DESCRIPTION_LENGTH = 50_000


# ---------------------------------------------------------
# 2. Input validation
# ---------------------------------------------------------

def validate_job_description_text(text: object) -> list[str]:
    """
    Validate raw job description input.

    Returns an empty list when the input is valid.
    Otherwise, returns a list of validation errors.
    """

    errors = []

    # Ensure that the input is a string.
    if not isinstance(text, str):
        return ["Job description must be provided as text."]

    # Reject empty or whitespace-only input.
    if not text.strip():
        return ["Job description cannot be empty."]

    # Check the original input length.
    if len(text) > MAX_JOB_DESCRIPTION_LENGTH:
        return [
            f"Job description exceeds the maximum "
            f"allowed length of {MAX_JOB_DESCRIPTION_LENGTH} characters."
        ]

    # Reject text containing no meaningful characters.
    if not any(character.isalnum() for character in text):
        errors.append(
            "Job description must contain meaningful text."
        )

    return errors


# ---------------------------------------------------------
# 3. Text normalization
# ---------------------------------------------------------

def normalize_job_description(text: str) -> str:
    """
    Normalize job description text without removing
    meaningful information.

    Preserves:
    - Technical terms
    - Punctuation
    - Bullet points
    - Section headings
    - Paragraph boundaries
    """

    if not isinstance(text, str):
        raise TypeError("Job description must be a string.")

    # Normalize Unicode characters.
    normalized = unicodedata.normalize("NFKC", text)

    # Standardize Windows, Unix and old Mac line endings.
    normalized = normalized.replace("\r\n", "\n")
    normalized = normalized.replace("\r", "\n")

    # Remove null bytes and unwanted control characters.
    cleaned_characters = []

    for character in normalized:
        if character == "\n" or character == "\t":
            cleaned_characters.append(character)

        elif unicodedata.category(character) == "Cc":
            continue

        else:
            cleaned_characters.append(character)

    normalized = "".join(cleaned_characters)

    # Remove excessive spaces without joining paragraphs.
    normalized = re.sub(r"[ \t]+", " ", normalized)

    # Remove spaces around line boundaries.
    lines = [
        line.strip()
        for line in normalized.split("\n")
    ]

    # Preserve paragraph structure while limiting
    # excessive consecutive blank lines.
    normalized = "\n".join(lines)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)

    return normalized.strip()


# ---------------------------------------------------------
# 4. Main parsing function
# ---------------------------------------------------------

def parse_job_description(text: object) -> JobAnalysisResult:
    """
    Validate and normalize a raw job description.

    Returns a JobAnalysisResult containing either:
    - A successfully prepared JobDescription
    - Validation errors
    """

    errors = validate_job_description_text(text)

    if errors:
        return JobAnalysisResult(
            success=False,
            job=None,
            errors=errors,
        )

    try:
        normalized_text = normalize_job_description(text)

        # Build the existing Pydantic model.
        job = JobDescription(
            description=normalized_text,
            source_text=text,
        )

        return JobAnalysisResult(
            success=True,
            job=job,
            warnings=[],
            errors=[],
        )

    except Exception as exc:
        return JobAnalysisResult(
            success=False,
            job=None,
            errors=[
                f"Job description parsing failed: {str(exc)}"
            ],
        )
