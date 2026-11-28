
"""
ResumeIQ - INTELLIGENT SKILL EXTRACTION ENGINE

File: resume_analysis/skill_extractor.py

PURPOSE:
Identify skills, normalize their names,
categorize them and preserve supporting evidence.
"""

import re

from resume_analysis.schemas import Skill

from resume_analysis.skill_dictionary import (
    SKILL_DICTIONARY,
)


# ==========================================================
# SECTION 1: NORMALIZE TEXT
# ==========================================================

def normalize_skill_text(text: str) -> str:
    """
    Normalize input text for consistent matching.

    Case normalization allows:
    PYTHON, Python and python
    to be recognized consistently.
    """

    if not isinstance(text, str):
        return ""

    return text.lower()


# ==========================================================
# SECTION 2: FIND SKILL EVIDENCE
# ==========================================================

def find_skill_matches(
    text: str,
    alias: str,
) -> list[str]:
    """
    Find occurrences of an alias in the resume.

    Returns the original matched text snippets.

    Escaping ensures special characters such as
    C++, C# and .NET are treated literally.
    """

    pattern = re.compile(
        r"(?<!\w)" + re.escape(alias) + r"(?!\w)",
        re.IGNORECASE,
    )

    matches = []

    for match in pattern.finditer(text):

        # Capture the sentence or line containing
        # the skill as its supporting evidence.
        line_start = text.rfind("\n", 0, match.start()) + 1

        line_end = text.find("\n", match.end())

        if line_end == -1:
            line_end = len(text)

        evidence = text[line_start:line_end].strip()

        if evidence:
            matches.append(evidence)

    return matches


# ==========================================================
# SECTION 3: EXTRACT SKILLS
# ==========================================================

def extract_skills(text: str) -> list[Skill]:
    """
    Identify all dictionary-supported skills.

    Returns:
        A list of unique Skill Pydantic objects.

    Duplicate aliases map to one normalized skill.
    """

    if not isinstance(text, str) or not text.strip():
        return []

    extracted_skills = []

    # Track normalized skill names to avoid duplicates.
    detected_skills = set()

    # Search each dictionary entry.
    for skill_entry in SKILL_DICTIONARY:

        normalized_name = skill_entry["normalized_name"]

        # Skip a skill if it has already been extracted.
        if normalized_name.lower() in detected_skills:
            continue

        evidence_found = []

        # Search every alias for this skill.
        for alias in skill_entry["aliases"]:

            matches = find_skill_matches(text, alias)

            evidence_found.extend(matches)

        # If no alias was found, skip this skill.
        if not evidence_found:
            continue

        # Deduplicate evidence while preserving order.
        unique_evidence = list(dict.fromkeys(evidence_found))

        # Use the first supporting line as the initial
        # evidence field. Later versions can preserve
        # multiple evidence locations.
        skill = Skill(
            original_name=unique_evidence[0],
            normalized_name=normalized_name,
            category=skill_entry["category"],
            evidence=" | ".join(unique_evidence),
        )

        extracted_skills.append(skill)

        detected_skills.add(normalized_name.lower())

    return extracted_skills
