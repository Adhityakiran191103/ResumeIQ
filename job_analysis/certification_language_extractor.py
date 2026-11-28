
"""
Certification and Language Requirement Extractor
--------------------------------------------------
Extracts recognized certifications and spoken languages
from job descriptions.

Uses rule-based matching and existing job schemas.
"""

import re


# ---------------------------------------------------------
# 1. Certification dictionary
# ---------------------------------------------------------

CERTIFICATION_ALIASES = {
    "AWS Certified Solutions Architect": [
        "aws certified solutions architect",
        "aws solutions architect",
        "solutions architect certification",
    ],
    "AWS Certified Developer": [
        "aws certified developer",
        "aws developer certification",
    ],
    "AWS Certified Data Engineer": [
        "aws certified data engineer",
        "aws data engineer certification",
    ],
    "Microsoft Azure Fundamentals": [
        "azure fundamentals",
        "az-900",
        "microsoft certified azure fundamentals",
    ],
    "Microsoft Azure Data Engineer Associate": [
        "azure data engineer associate",
        "dp-203",
    ],
    "Microsoft Azure AI Engineer Associate": [
        "azure ai engineer associate",
        "ai-102",
    ],
    "Google Cloud Professional Data Engineer": [
        "google cloud professional data engineer",
        "professional data engineer certification",
    ],
    "Google Cloud Associate Cloud Engineer": [
        "google associate cloud engineer",
        "associate cloud engineer certification",
    ],
    "Project Management Professional (PMP)": [
        "project management professional",
        "pmp certification",
        "pmp",
    ],
    "Certified ScrumMaster (CSM)": [
        "certified scrummaster",
        "scrum master certification",
        "csm certification",
    ],
    "CompTIA Security+": [
        "comptia security+",
        "security+ certification",
    ],
    "Certified Information Systems Security Professional (CISSP)": [
        "cissp",
        "certified information systems security professional",
    ],
    "Oracle Certified Professional": [
        "oracle certified professional",
        "oracle certification",
    ],
}


# ---------------------------------------------------------
# 2. Spoken language dictionary
# ---------------------------------------------------------

LANGUAGE_ALIASES = {
    "English": ["english"],
    "French": ["french"],
    "German": ["german"],
    "Spanish": ["spanish"],
    "Italian": ["italian"],
    "Portuguese": ["portuguese"],
    "Dutch": ["dutch"],
    "Arabic": ["arabic"],
    "Chinese": ["chinese", "mandarin"],
    "Japanese": ["japanese"],
    "Korean": ["korean"],
    "Hindi": ["hindi"],
    "Tamil": ["tamil"],
    "Telugu": ["telugu"],
    "Bengali": ["bengali"],
    "Russian": ["russian"],
}


# ---------------------------------------------------------
# 3. Shared matching helper
# ---------------------------------------------------------

def contains_alias(text: str, alias: str) -> bool:
    """
    Match an alias as a phrase rather than as part
    of an unrelated word.
    """

    pattern = (
        r"(?<!\w)"
        + re.escape(alias)
        + r"(?!\w)"
    )

    return re.search(pattern, text, re.IGNORECASE) is not None


def normalize_input(text: str) -> str:
    """Normalize input text for matching."""

    if not isinstance(text, str):
        return ""

    return re.sub(r"\s+", " ", text).strip().lower()


# ---------------------------------------------------------
# 4. Certification extraction
# ---------------------------------------------------------

def extract_certifications(text: str) -> list[str]:
    """
    Extract recognized certification names.

    Returns canonical certification names.
    """

    normalized = normalize_input(text)

    if not normalized:
        return []

    certifications = []

    for canonical_name, aliases in CERTIFICATION_ALIASES.items():

        if any(
            contains_alias(normalized, alias)
            for alias in aliases
        ):
            certifications.append(canonical_name)

    return certifications


# ---------------------------------------------------------
# 5. Language extraction
# ---------------------------------------------------------

def extract_languages(text: str) -> list[str]:
    """
    Extract spoken languages.

    Programming languages such as Python and Java
    are intentionally not included.
    """

    normalized = normalize_input(text)

    if not normalized:
        return []

    languages = []

    for canonical_name, aliases in LANGUAGE_ALIASES.items():

        if any(
            contains_alias(normalized, alias)
            for alias in aliases
        ):
            languages.append(canonical_name)

    return languages


# ---------------------------------------------------------
# 6. Combined extraction
# ---------------------------------------------------------

def extract_certification_and_language_requirements(
    text: str,
) -> tuple[list[str], list[str]]:
    """
    Extract certifications and spoken languages.

    Returns:
        certifications, languages
    """

    certifications = extract_certifications(text)
    languages = extract_languages(text)

    return certifications, languages
