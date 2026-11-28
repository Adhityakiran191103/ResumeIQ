
"""
Achievement Optimizer
---------------------
Improves resume achievement statements using deterministic,
evidence-preserving rules.

Important:
- Never invent metrics or results.
- Never add technologies that are not in the original statement.
- Do not turn responsibilities into unsupported achievements.
- Return warnings when measurable impact is missing.
"""

import re
from dataclasses import dataclass, field


@dataclass
class AchievementAnalysis:
    """Stores the quality analysis of one achievement."""

    original_text: str
    improved_text: str
    action_verb: str | None = None
    has_measurable_evidence: bool = False
    has_impact_language: bool = False
    warnings: list[str] = field(default_factory=list)
    changes_made: bool = False


# Common action verbs that can make achievement statements clearer.
ACTION_VERBS = {
    "analyzed",
    "automated",
    "built",
    "created",
    "developed",
    "designed",
    "implemented",
    "improved",
    "increased",
    "decreased",
    "delivered",
    "managed",
    "optimized",
    "reduced",
    "resolved",
    "streamlined",
    "supported",
    "transformed",
    "maintained",
    "documented",
    "integrated",
    "tested",
    "coordinated",
    "led",
}

# Conservative rewrites that do not introduce new outcomes.
WEAK_PHRASE_REWRITES = {
    r"\bworked on\b": "Contributed to",
    r"\bhelped with\b": "Supported",
    r"\bwas responsible for\b": "Handled",
    r"\bresponsible for\b": "Handled",
    r"\bparticipated in\b": "Contributed to",
    r"\bwas involved in\b": "Contributed to",
}

# Numbers, percentages, currency amounts, and other measurable evidence.
MEASUREMENT_PATTERN = re.compile(
    r"""
    (?:
        \b\d+(?:[.,]\d+)?\s*%
        |
        \b\d+(?:[.,]\d+)?\s*
        (?:users?|customers?|clients?|records?|projects?|reports?|hours?|days?|weeks?|months?|years?)
        \b
        |
        [$€£]\s*\d+(?:[.,]\d+)?
        |
        \b\d+(?:[.,]\d+)?\s*(?:k|m|million|billion)\b
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)

# Phrases that may indicate an outcome or impact.
IMPACT_TERMS = {
    "improved",
    "increased",
    "decreased",
    "reduced",
    "saved",
    "accelerated",
    "streamlined",
    "optimized",
    "enhanced",
    "delivered",
    "achieved",
    "resolved",
    "generated",
    "eliminated",
}


def normalize_achievement(text: str) -> str:
    """
    Normalize whitespace and remove common bullet characters.

    This function does not change the meaning of the statement.
    """
    if not isinstance(text, str):
        raise TypeError("Achievement must be a string.")

    normalized = text.strip()

    # Remove common bullet characters at the beginning.
    normalized = re.sub(r"^[\s•●▪\-*]+", "", normalized)

    # Collapse repeated whitespace.
    normalized = re.sub(r"\s+", " ", normalized)

    return normalized.strip()


def identify_action_verb(text: str) -> str | None:
    """
    Identify whether an achievement starts with a recognized action verb.
    """
    normalized = normalize_achievement(text)

    if not normalized:
        return None

    first_word_match = re.match(r"[A-Za-z]+", normalized)

    if not first_word_match:
        return None

    first_word = first_word_match.group(0).lower()

    if first_word in ACTION_VERBS:
        return first_word

    return None


def has_measurable_evidence(text: str) -> bool:
    """
    Check whether the statement contains a recognizable measurement.

    This is a simple heuristic, not a complete measurement detector.
    """
    normalized = normalize_achievement(text)

    return bool(MEASUREMENT_PATTERN.search(normalized))


def has_impact_language(text: str) -> bool:
    """
    Check whether the statement contains language associated with impact.
    """
    normalized = normalize_achievement(text).lower()

    words = set(re.findall(r"\b[a-z]+\b", normalized))

    return bool(words.intersection(IMPACT_TERMS))


def improve_achievement_text(text: str) -> str | None:
    """
    Improve weak wording without inventing achievements.

    Returns:
        Improved text when a safe rewrite is possible.
        None when no safe rewrite is available.
    """
    normalized = normalize_achievement(text)

    if not normalized:
        return None

    improved = normalized

    # Apply only conservative phrase replacements.
    for pattern, replacement in WEAK_PHRASE_REWRITES.items():
        improved = re.sub(
            pattern,
            replacement,
            improved,
            count=1,
            flags=re.IGNORECASE,
        )

    # Remove unnecessary trailing punctuation before adding one period.
    improved = improved.rstrip(" .")

    if not improved:
        return None

    improved += "."

    # Avoid returning a rewrite that changes nothing.
    if improved.casefold() == normalized.casefold():
        return None

    return improved


def analyze_achievement(text: str) -> AchievementAnalysis:
    """
    Analyze and improve a single achievement.

    The original text is retained for evidence and traceability.
    """
    if not isinstance(text, str):
        raise TypeError("Achievement must be a string.")

    normalized = normalize_achievement(text)

    if not normalized:
        raise ValueError("Achievement cannot be empty.")

    if len(normalized) > 2000:
        raise ValueError("Achievement cannot exceed 2000 characters.")

    improved = improve_achievement_text(normalized)

    # If no safe rewrite exists, retain the normalized original.
    final_text = improved if improved is not None else normalized

    action_verb = identify_action_verb(final_text)
    measurable = has_measurable_evidence(normalized)
    impact = has_impact_language(normalized)

    warnings = []

    if action_verb is None:
        warnings.append(
            "The achievement does not start with a recognized action verb."
        )

    if not measurable:
        warnings.append(
            "No measurable evidence was detected. Add a genuine metric "
            "or outcome if supporting evidence is available."
        )

    if not impact:
        warnings.append(
            "No clear impact language was detected. Explain the outcome "
            "if it can be supported by evidence."
        )

    return AchievementAnalysis(
        original_text=normalized,
        improved_text=final_text,
        action_verb=action_verb,
        has_measurable_evidence=measurable,
        has_impact_language=impact,
        warnings=warnings,
        changes_made=improved is not None,
    )


def optimize_achievements(
    achievements: list[str],
) -> list[AchievementAnalysis]:
    """
    Analyze a collection of achievements.

    Invalid individual entries raise an error rather than being silently
    discarded.
    """
    if not isinstance(achievements, list):
        raise TypeError("Achievements must be provided as a list.")

    results = []

    for achievement in achievements:
        results.append(analyze_achievement(achievement))

    return results
