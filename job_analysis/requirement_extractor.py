
"""
Requirement Extractor
---------------------
Extracts technical and soft-skill requirements from job descriptions.

Reuses the existing ResumeIQ skill extraction engine.
Classifies each skill as required, preferred, or optional.
Preserves the sentence that provides evidence for the requirement.
"""

import re

from job_analysis.schemas import (
    JobSkillRequirement,
    RequirementLevel,
    RequirementCategory,
)

from resume_analysis.skill_extractor import extract_skills
from resume_analysis.schemas import SkillCategory


# ---------------------------------------------------------
# 1. Requirement classification keywords
# ---------------------------------------------------------

PREFERRED_KEYWORDS = (
    "preferred",
    "preferably",
    "nice to have",
    "nice-to-have",
    "desirable",
    "a plus",
    "bonus",
    "ideally",
    "would be beneficial",
)

OPTIONAL_KEYWORDS = (
    "optional",
    "not mandatory",
    "not required",
    "not essential",
    "additional advantage",
)


# ---------------------------------------------------------
# 2. Sentence splitting
# ---------------------------------------------------------

def split_requirement_sentences(text: str) -> list[str]:
    """
    Split a job description into individual sentences.

    Newlines are also treated as sentence boundaries because
    job postings frequently use bullet points.
    """

    if not isinstance(text, str) or not text.strip():
        return []

    lines = []

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        sentences = re.split(r"(?<=[.!?])\s+", line)

        lines.extend(
            sentence.strip()
            for sentence in sentences
            if sentence.strip()
        )

    return lines


# ---------------------------------------------------------
# 3. Classify requirement level
# ---------------------------------------------------------

def classify_requirement_level(sentence: str) -> RequirementLevel:
    """
    Determine whether a skill is required, preferred, or optional.

    Default: REQUIRED.

    This is a rule-based approximation. It does not claim to
    understand every possible wording used by recruiters.
    """

    normalized = sentence.lower()

    # Check explicit optional language first.
    if any(keyword in normalized for keyword in OPTIONAL_KEYWORDS):
        return RequirementLevel.OPTIONAL

    # Then check preferred language.
    if any(keyword in normalized for keyword in PREFERRED_KEYWORDS):
        return RequirementLevel.PREFERRED

    return RequirementLevel.REQUIRED


# ---------------------------------------------------------
# 4. Map resume skill categories to job requirement categories
# ---------------------------------------------------------

def map_requirement_category(
    skill_category: SkillCategory,
) -> RequirementCategory:
    """
    Convert the existing resume skill category into the
    corresponding job requirement category.
    """

    if skill_category == SkillCategory.SOFT_SKILLS:
        return RequirementCategory.SOFT_SKILL

    if skill_category == SkillCategory.OTHER:
        return RequirementCategory.OTHER

    return RequirementCategory.TECHNICAL_SKILL


# ---------------------------------------------------------
# 5. Extract skill requirements from one sentence
# ---------------------------------------------------------

def extract_sentence_requirements(
    sentence: str,
) -> list[JobSkillRequirement]:
    """
    Extract all recognized skills from one sentence.

    Each result includes:
    - Original skill name
    - Normalized skill name
    - Requirement level
    - Requirement category
    - Evidence sentence
    """

    extracted_skills = extract_skills(sentence)

    level = classify_requirement_level(sentence)

    requirements = []

    for skill in extracted_skills:

        requirement = JobSkillRequirement(
            skill_name=skill.original_name,
            normalized_name=skill.normalized_name,
            level=level,
            category=map_requirement_category(skill.category),
            evidence=sentence,
        )

        requirements.append(requirement)

    return requirements


# ---------------------------------------------------------
# 6. Remove duplicate skills
# ---------------------------------------------------------

def deduplicate_requirements(
    requirements: list[JobSkillRequirement],
) -> list[JobSkillRequirement]:
    """
    Remove duplicate normalized skills.

    If the same skill appears under different requirement
    levels, retain the strongest requirement:

    REQUIRED > PREFERRED > OPTIONAL.

    Evidence from repeated occurrences is preserved.
    """

    priority = {
        RequirementLevel.REQUIRED: 3,
        RequirementLevel.PREFERRED: 2,
        RequirementLevel.OPTIONAL: 1,
    }

    unique = {}

    for requirement in requirements:

        key = requirement.normalized_name.casefold()

        if key not in unique:
            unique[key] = requirement
            continue

        existing = unique[key]

        # Keep the stronger requirement classification.
        if priority[requirement.level] > priority[existing.level]:
            existing.level = requirement.level

        # Preserve additional evidence without duplicating it.
        old_evidence = existing.evidence or ""

        if (
            requirement.evidence
            and requirement.evidence not in old_evidence
        ):
            existing.evidence = (
                f"{old_evidence} | {requirement.evidence}"
                if old_evidence
                else requirement.evidence
            )

    return list(unique.values())


# ---------------------------------------------------------
# 7. Main extraction function
# ---------------------------------------------------------

def extract_skill_requirements(
    text: str,
) -> tuple[
    list[JobSkillRequirement],
    list[JobSkillRequirement],
]:
    """
    Extract and classify job skills.

    Returns:
        required_skills:
            Skills classified as required.

        preferred_skills:
            Skills classified as preferred or optional.
    """

    if not isinstance(text, str) or not text.strip():
        return [], []

    all_requirements = []

    sentences = split_requirement_sentences(text)

    for sentence in sentences:

        sentence_requirements = extract_sentence_requirements(
            sentence
        )

        all_requirements.extend(sentence_requirements)

    unique_requirements = deduplicate_requirements(
        all_requirements
    )

    required_skills = []
    preferred_skills = []

    for requirement in unique_requirements:

        if requirement.level == RequirementLevel.REQUIRED:
            required_skills.append(requirement)

        else:
            # Preferred and optional requirements are kept
            # in the preferred_skills collection.
            preferred_skills.append(requirement)

    return required_skills, preferred_skills
