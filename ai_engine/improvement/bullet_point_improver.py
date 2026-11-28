
"""
Bullet Point Improvement Engine
--------------------------------
Improves weak resume bullet points using conservative,
rule-based rewriting.

Design principles:
1. Preserve the original meaning.
2. Never invent achievements or metrics.
3. Preserve existing technical terms.
4. Connect job requirements only when supported
   by the original bullet point.
5. Return None when no safe improvement is available.
"""

import re
from typing import Optional

from ai_engine.improvement.schemas import (
    ContentImprovement,
    ImprovementType,
    ImprovementPriority,
)


# =========================================================
# 1. REWRITING RULES
# =========================================================

REWRITING_RULES = [
    (
        re.compile(
            r"^\s*worked with\s+(.+?)\s+for\s+(.+?)[.!]?\s*$",
            re.IGNORECASE,
        ),
        lambda match: (
            f"Used {match.group(1)} to support {match.group(2)}."
        ),
        "Replaced a vague opening with clearer action-oriented wording.",
    ),
    (
        re.compile(
            r"^\s*helped with\s+(.+?)[.!]?\s*$",
            re.IGNORECASE,
        ),
        lambda match: (
            f"Supported {match.group(1)}."
        ),
        "Replaced vague wording with a clearer description of contribution.",
    ),
    (
        re.compile(
            r"^\s*responsible for\s+(.+?)[.!]?\s*$",
            re.IGNORECASE,
        ),
        lambda match: (
            f"Managed {match.group(1)}."
        ),
        "Replaced passive responsibility wording with an action verb.",
    ),
]


# =========================================================
# 2. INPUT NORMALIZATION
# =========================================================

def normalize_bullet_point(text: str) -> str:
    """
    Normalize whitespace in a bullet point.

    Does not remove technical terms or change factual content.
    """

    if not isinstance(text, str):
        raise TypeError("Bullet point must be a string.")

    normalized = " ".join(text.split())

    return normalized.strip()


# =========================================================
# 3. JOB REQUIREMENT ALIGNMENT
# =========================================================

def identify_supported_requirement(
    original_text: str,
    job_keywords: Optional[list[str]] = None,
) -> Optional[str]:
    """
    Find a job keyword that already appears in the original bullet.

    Never inserts missing job keywords into a resume.
    """

    if not isinstance(original_text, str):
        raise TypeError("Original text must be a string.")

    if not job_keywords:
        return None

    normalized_text = original_text.casefold()

    for keyword in job_keywords:

        if not isinstance(keyword, str):
            continue

        keyword = keyword.strip()

        if not keyword:
            continue

        pattern = (
            r"(?<!\w)"
            + re.escape(keyword.casefold())
            + r"(?!\w)"
        )

        if re.search(pattern, normalized_text):
            return keyword

    return None


# =========================================================
# 4. CORE BULLET POINT IMPROVEMENT
# =========================================================

def improve_bullet_point(
    original_text: str,
    job_keywords: Optional[list[str]] = None,
) -> Optional[ContentImprovement]:
    """
    Improve a single resume bullet point using safe rewriting rules.

    Returns:
        ContentImprovement: If a safe rewrite is available.
        None: If no safe rewrite can be generated.
    """

    # Validate and normalize input.
    original = normalize_bullet_point(original_text)

    if not original:
        raise ValueError("Bullet point cannot be empty.")

    if len(original) > 2000:
        raise ValueError(
            "Bullet point exceeds the maximum supported length."
        )

    # Apply supported rewriting rules.
    for pattern, rewrite_function, reason in REWRITING_RULES:

        match = pattern.match(original)

        if not match:
            continue

        improved = rewrite_function(match)

        # Avoid returning unchanged content.
        if improved.casefold() == original.casefold():
            continue

        # Identify a job requirement only when it is
        # already supported by the original bullet.
        related_requirement = identify_supported_requirement(
            original,
            job_keywords,
        )

        # Return the structured improvement.
        return ContentImprovement(
            improvement_type=ImprovementType.BULLET_POINT,
            original_text=original,
            improved_text=improved,
            reason=reason,
            priority=ImprovementPriority.MEDIUM,
            source_evidence=[original],
            related_requirement=related_requirement,
        )

    # No safe rewriting rule matched.
    return None


# =========================================================
# 5. MULTIPLE BULLET POINT IMPROVEMENT
# =========================================================

def improve_bullet_points(
    bullet_points: list[str],
    job_keywords: Optional[list[str]] = None,
) -> list[ContentImprovement]:
    """
    Improve multiple resume bullet points.

    Unsupported or already-clear statements are skipped.
    """

    if not isinstance(bullet_points, list):
        raise TypeError(
            "Bullet points must be provided as a list."
        )

    results = []

    for bullet in bullet_points:

        improvement = improve_bullet_point(
            original_text=bullet,
            job_keywords=job_keywords,
        )

        if improvement is not None:
            results.append(improvement)

    return results
