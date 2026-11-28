
"""
Experience and Education Requirement Extractor
------------------------------------------------
Extracts experience and education requirements
from job description text.

Uses rule-based NLP techniques and existing
Pydantic schemas.
"""

import re

from job_analysis.schemas import (
    JobExperienceRequirement,
    JobEducationRequirement,
)


# ---------------------------------------------------------
# 1. Text preparation
# ---------------------------------------------------------

def clean_lines(text: str) -> list[str]:
    """Remove empty lines and normalize whitespace."""

    if not isinstance(text, str):
        return []

    return [
        re.sub(r"\s+", " ", line).strip()
        for line in text.splitlines()
        if line.strip()
    ]


# ---------------------------------------------------------
# 2. Experience requirement patterns
# ---------------------------------------------------------

EXPERIENCE_RANGE_PATTERN = re.compile(
    r"\b(\d+(?:\.\d+)?)\s*(?:-|to)\s*"
    r"(\d+(?:\.\d+)?)\s*\+?\s*years?\b",
    re.IGNORECASE,
)

EXPERIENCE_MIN_PATTERN = re.compile(
    r"\b(?:at least|minimum of|min(?:imum)?\.?)\s*"
    r"(\d+(?:\.\d+)?)\s*\+?\s*years?\b"
    r"|\b(\d+(?:\.\d+)?)\s*\+?\s*years?"
    r"(?:\s+of)?\s+(?:relevant\s+)?experience\b",
    re.IGNORECASE,
)

EXPERIENCE_LEVELS = {
    "intern": "Intern",
    "internship": "Intern",
    "entry level": "Entry-level",
    "entry-level": "Entry-level",
    "junior": "Junior",
    "mid-level": "Mid-level",
    "mid level": "Mid-level",
    "intermediate": "Mid-level",
    "senior": "Senior",
    "lead": "Lead",
    "principal": "Principal",
    "manager": "Manager",
    "director": "Director",
}


# ---------------------------------------------------------
# 3. Experience extraction
# ---------------------------------------------------------

def extract_experience_years(text: str):
    """
    Extract minimum and maximum years.

    Returns:
        tuple[float | None, float | None]
    """

    minimum_years = None
    maximum_years = None

    range_match = EXPERIENCE_RANGE_PATTERN.search(text)

    if range_match:
        first = float(range_match.group(1))
        second = float(range_match.group(2))

        minimum_years = min(first, second)
        maximum_years = max(first, second)

        return minimum_years, maximum_years

    minimum_match = EXPERIENCE_MIN_PATTERN.search(text)

    if minimum_match:
        value = next(
            (
                group
                for group in minimum_match.groups()
                if group is not None
            ),
            None,
        )

        if value is not None:
            minimum_years = float(value)

    return minimum_years, maximum_years


def extract_experience_level(text: str):
    """Identify an explicitly stated seniority level."""

    normalized = text.lower()

    for keyword, level in EXPERIENCE_LEVELS.items():
        if re.search(
            rf"(?<!\w){re.escape(keyword)}(?!\w)",
            normalized,
        ):
            return level

    return None


def extract_experience_requirements(
    text: str,
) -> list[JobExperienceRequirement]:
    """Extract experience requirements from job text."""

    if not isinstance(text, str) or not text.strip():
        return []

    minimum, maximum = extract_experience_years(text)
    level = extract_experience_level(text)

    if minimum is None and maximum is None and level is None:
        return []

    return [
        JobExperienceRequirement(
            minimum_years=minimum,
            maximum_years=maximum,
            experience_level=level,
            description=text.strip(),
        )
    ]


# ---------------------------------------------------------
# 4. Education requirement patterns
# ---------------------------------------------------------

DEGREE_PATTERNS = [
    (
        r"\b(?:ph\.?d\.?|doctorate|doctoral degree)\b",
        "PhD",
    ),
    (
        r"\b(?:master'?s?|msc|m\.sc\.|mca|mba|mtech|m\.tech)\b",
        "Master's",
    ),
    (
        r"\b(?:bachelor'?s?|bsc|b\.sc\.|bca|btech|b\.tech|"
        r"b\.e\.|b\.e|be|undergraduate degree)\b",
        "Bachelor's",
    ),
    (
        r"\b(?:associate'?s? degree|associate degree)\b",
        "Associate Degree",
    ),
    (
        r"\b(?:diploma)\b",
        "Diploma",
    ),
]

FIELD_PATTERNS = [
    "computer science",
    "computer engineering",
    "information technology",
    "information systems",
    "data science",
    "data engineering",
    "artificial intelligence",
    "machine learning",
    "software engineering",
    "statistics",
    "mathematics",
    "business analytics",
    "electrical engineering",
]


# ---------------------------------------------------------
# 5. Education extraction helpers
# ---------------------------------------------------------

def extract_degree(text: str):
    """Identify the highest-priority matching degree."""

    normalized = text.lower()

    for pattern, degree in DEGREE_PATTERNS:
        if re.search(pattern, normalized):
            return degree

    return None


def extract_field_of_study(text: str):
    """Find a recognized academic field."""

    normalized = text.lower()

    for field in FIELD_PATTERNS:
        if field in normalized:
            return field.title()

    return None


def extract_minimum_grade(text: str):
    """Extract explicitly mentioned minimum grades."""

    patterns = [
        r"\bminimum\s+(?:grade|gpa)\s*(?:of)?\s*"
        r"(\d+(?:\.\d+)?(?:/\d+)?)",
        r"\bGPA\s*(?:of|:)?\s*(\d+(?:\.\d+)?(?:/\d+)?)",
        r"\b(\d+(?:\.\d+)?)\s*%\s*(?:or above|minimum)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1)

    return None


# ---------------------------------------------------------
# 6. Education requirement extraction
# ---------------------------------------------------------

def extract_education_requirements(
    text: str,
) -> list[JobEducationRequirement]:
    """Extract degree, field and minimum grade requirements."""

    if not isinstance(text, str) or not text.strip():
        return []

    degree = extract_degree(text)
    field = extract_field_of_study(text)
    grade = extract_minimum_grade(text)

    if not any([degree, field, grade]):
        return []

    return [
        JobEducationRequirement(
            degree=degree,
            field_of_study=field,
            minimum_grade=grade,
            description=text.strip(),
        )
    ]


# ---------------------------------------------------------
# 7. Combined extraction
# ---------------------------------------------------------

def extract_experience_and_education(
    text: str,
) -> tuple[
    list[JobExperienceRequirement],
    list[JobEducationRequirement],
]:
    """Extract both experience and education requirements."""

    experience = extract_experience_requirements(text)
    education = extract_education_requirements(text)

    return experience, education
