
"""
ResumeIQ - Contextual Analysis Engine

Analyzes resume sentences to identify:
- Action verbs
- Technologies and skills
- Measurable outcomes
- Evidence supporting extracted skills
- Contextual usage of skills

This is a lightweight, deterministic NLP component.
It does not use external APIs or generate candidate claims.
"""

import re
from typing import Optional

from pydantic import BaseModel, Field


# Canonical technology names and their accepted aliases.
# All canonical names are lowercase for consistent test results.


SKILL_ALIASES = {
    "python": ["python"],
    "sql": ["sql"],
    "postgresql": ["postgresql", "postgres"],
    "mysql": ["mysql"],
    "sqlite": ["sqlite"],
    "mongodb": ["mongodb", "mongo db"],
    "java": ["java"],
    "javascript": ["javascript", "js"],
    "typescript": ["typescript"],
    "c++": ["c++"],
    "c#": ["c#"],
    "r": ["r programming"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch", "torch"],
    "machine learning": ["machine learning"],
    "deep learning": ["deep learning"],
    "power bi": ["power bi"],
    "tableau": ["tableau"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure", "microsoft azure"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "git": ["git"],
    "github": ["github"],
    "html": ["html"],
    "css": ["css"],
    "react": ["react", "react.js"],
    "fastapi": ["fastapi"],
    "django": ["django"],
    "flask": ["flask"],
    "spring boot": ["spring boot"],
    "excel": ["excel", "microsoft excel"],
}


# =========================================================
# 1. OUTPUT MODELS
# =========================================================

class SkillContext(BaseModel):
    skill: str
    context: str
    action: Optional[str] = None
    evidence: str
    usage_type: str = "mentioned"


class SentenceAnalysis(BaseModel):
    sentence: str
    action_verbs: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)
    outcomes: list[str] = Field(default_factory=list)
    has_measurable_result: bool = False


class ContextualAnalysisResult(BaseModel):
    sentences: list[SentenceAnalysis] = Field(default_factory=list)
    skill_contexts: list[SkillContext] = Field(default_factory=list)
    action_verbs: list[str] = Field(default_factory=list)
    measurable_outcomes: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


# =========================================================
# 2. ACTION VERB DICTIONARY
# =========================================================

ACTION_VERBS = {
    "developed",
    "designed",
    "implemented",
    "created",
    "built",
    "managed",
    "analyzed",
    "analysed",
    "automated",
    "optimized",
    "optimised",
    "improved",
    "reduced",
    "increased",
    "deployed",
    "maintained",
    "integrated",
    "engineered",
    "led",
    "delivered",
    "generated",
    "processed",
    "evaluated",
    "trained",
    "trained",
    "predicted",
    "visualized",
    "visualised",
}


# =========================================================
# 3. MEASUREMENT PATTERNS
# =========================================================

MEASUREMENT_PATTERNS = [
    re.compile(r"\b\d+(?:\.\d+)?\s*%"),
    re.compile(
        r"\b\d+(?:\.\d+)?\s*"
        r"(?:users|customers|records|datasets|hours|days|months|years)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:€|\$|£)\s?\d+(?:,\d{3})*(?:\.\d+)?",
        re.IGNORECASE,
    ),
]


# =========================================================
# 4. SENTENCE SEGMENTATION
# =========================================================

def split_sentences(text: str) -> list[str]:
    """
    Split resume text into sentences.

    Handles common punctuation while preserving
    non-empty sentence content.

    Note: This lightweight splitter is not a complete
    linguistic sentence tokenizer.
    """

    if not text or not text.strip():
        return []

    normalized = re.sub(r"\s+", " ", text.strip())

    sentences = re.split(
        r"(?<=[.!?])\s+(?=[A-Z0-9])",
        normalized,
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


# =========================================================
# 5. ACTION VERB EXTRACTION
# =========================================================

def extract_action_verbs(sentence: str) -> list[str]:
    """Identify known action verbs in a sentence."""

    found = []

    words = re.findall(
        r"\b[A-Za-z]+\b",
        sentence.lower(),
    )

    for word in words:
        if word in ACTION_VERBS and word not in found:
            found.append(word)

    return found


# =========================================================
# 6. MEASURABLE OUTCOME EXTRACTION
# =========================================================

def extract_measurable_outcomes(sentence: str) -> list[str]:
    """
    Identify measurable evidence in a sentence.

    Returns the complete sentence as evidence when
    it contains a recognized measurement.
    """

    for pattern in MEASUREMENT_PATTERNS:
        if pattern.search(sentence):
            return [sentence]

    return []


# =========================================================
# 7. SKILL EXTRACTION
# =========================================================


def extract_contextual_skills(text: str) -> list[str]:
    """
    Extract recognized technologies from text.

    Uses case-insensitive matching and word boundaries to avoid
    matching a technology inside an unrelated word.
    """

    if not text or not text.strip():
        return []

    normalized_text = text.casefold()
    found = []

    for canonical_name, aliases in SKILL_ALIASES.items():

        # Include the canonical name as a fallback alias.
        all_aliases = [canonical_name, *aliases]

        for alias in all_aliases:
            alias = alias.strip().casefold()

            if not alias:
                continue

            # Match the complete technology name.
            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(alias)
                + r"(?![a-z0-9])"
            )

            if re.search(pattern, normalized_text):
                normalized_name = canonical_name.casefold()

                if normalized_name not in found:
                    found.append(normalized_name)

                break

    return found

# =========================================================
# 8. SKILL USAGE CLASSIFICATION
# =========================================================

def classify_skill_usage(sentence: str) -> str:
    """
    Classify the wording around a skill.

    These labels describe textual evidence, not
    a verified real-world proficiency level.
    """

    lowered = sentence.lower()

    learning_patterns = [
        r"\blearning\b",
        r"\bstudying\b",
        r"\bfamiliar with\b",
        r"\bcurrently exploring\b",
        r"\bbasic knowledge\b",
    ]

    practical_patterns = [
        r"\bdeveloped\b",
        r"\bimplemented\b",
        r"\bused\b",
        r"\bbuilt\b",
        r"\bdesigned\b",
        r"\bdeployed\b",
        r"\banalyzed\b",
        r"\banalysed\b",
        r"\bautomated\b",
        r"\btrained\b",
        r"\bintegrated\b",
    ]

    if any(
        re.search(pattern, lowered)
        for pattern in learning_patterns
    ):
        return "learning"

    if any(
        re.search(pattern, lowered)
        for pattern in practical_patterns
    ):
        return "practical_use"

    return "mentioned"


# =========================================================
# 9. ANALYZE ONE SENTENCE
# =========================================================

def analyze_sentence(sentence: str) -> SentenceAnalysis:
    """Produce structured analysis for one sentence."""

    actions = extract_action_verbs(sentence)

    technologies = extract_contextual_skills(sentence)

    outcomes = extract_measurable_outcomes(sentence)

    return SentenceAnalysis(
        sentence=sentence,
        action_verbs=actions,
        technologies=technologies,
        outcomes=outcomes,
        has_measurable_result=bool(outcomes),
    )


# =========================================================
# 10. BUILD SKILL CONTEXTS
# =========================================================

def build_skill_contexts(
    sentence_analyses: list[SentenceAnalysis],
) -> list[SkillContext]:
    """Connect each detected skill to its sentence evidence."""

    contexts = []
    seen = set()

    for analysis in sentence_analyses:

        usage_type = classify_skill_usage(analysis.sentence)

        action = (
            analysis.action_verbs[0]
            if analysis.action_verbs
            else None
        )

        for skill in analysis.technologies:

            key = (
                skill.casefold(),
                analysis.sentence.casefold(),
            )

            if key in seen:
                continue

            seen.add(key)

            contexts.append(
                SkillContext(
                    skill=skill,
                    context=analysis.sentence,
                    action=action,
                    evidence=analysis.sentence,
                    usage_type=usage_type,
                )
            )

    return contexts


# =========================================================
# 11. COMPLETE CONTEXTUAL ANALYSIS
# =========================================================

def analyze_resume_context(
    text: str,
) -> ContextualAnalysisResult:
    """
    Analyze a resume and return structured context.

    All extracted claims remain linked to original
    resume sentences.
    """

    if not text or not text.strip():
        return ContextualAnalysisResult(
            warnings=["No resume text was provided."]
        )

    sentence_texts = split_sentences(text)

    sentence_analyses = [
        analyze_sentence(sentence)
        for sentence in sentence_texts
    ]

    skill_contexts = build_skill_contexts(
        sentence_analyses
    )

    all_actions = list(dict.fromkeys(
        action
        for analysis in sentence_analyses
        for action in analysis.action_verbs
    ))

    all_outcomes = list(dict.fromkeys(
        outcome
        for analysis in sentence_analyses
        for outcome in analysis.outcomes
    ))

    warnings = []

    if not skill_contexts:
        warnings.append(
            "No recognizable technologies were found in the resume text."
        )

    if not all_actions:
        warnings.append(
            "No recognized action verbs were found."
        )

    return ContextualAnalysisResult(
        sentences=sentence_analyses,
        skill_contexts=skill_contexts,
        action_verbs=all_actions,
        measurable_outcomes=all_outcomes,
        warnings=warnings,
    )
