
"""
Semantic Matching Engine
------------------------
Measures meaning-based similarity between resume evidence
and job requirements using a locally running embedding model.
"""

from functools import lru_cache

from sentence_transformers import SentenceTransformer

from resume_analysis.schemas import Skill
from job_analysis.schemas import JobSkillRequirement

from ai_engine.scoring.schemas import MatchLevel, SkillMatch


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

DEFAULT_SIMILARITY_THRESHOLD = 0.65


@lru_cache(maxsize=1)
def load_embedding_model() -> SentenceTransformer:
    """Load and cache the local sentence embedding model."""
    return SentenceTransformer(MODEL_NAME)


def calculate_semantic_similarity(
    candidate_text: str,
    job_text: str,
) -> float:
    """
    Calculate cosine similarity between two text passages.

    Returns a value between 0 and 1.
    """

    if not candidate_text.strip() or not job_text.strip():
        return 0.0

    model = load_embedding_model()

    embeddings = model.encode(
        [candidate_text, job_text],
        normalize_embeddings=True,
        convert_to_numpy=True,
    )

    similarity = float(embeddings[0] @ embeddings[1])

    return round(max(0.0, min(1.0, similarity)), 4)


def calculate_semantic_match(
    resume_skill: Skill,
    job_requirement: JobSkillRequirement,
    threshold: float = DEFAULT_SIMILARITY_THRESHOLD,
) -> SkillMatch:
    """Compare resume skill evidence with a job requirement."""

    candidate_text = " ".join(
        part for part in [
            resume_skill.normalized_name,
            resume_skill.evidence or "",
        ]
        if part
    )

    job_text = " ".join(
        part for part in [
            job_requirement.normalized_name,
            job_requirement.evidence or "",
        ]
        if part
    )

    similarity = calculate_semantic_similarity(
        candidate_text,
        job_text,
    )

    if similarity >= 0.85:
        match_level = MatchLevel.SEMANTIC
    elif similarity >= threshold:
        match_level = MatchLevel.PARTIAL
    else:
        match_level = MatchLevel.MISSING

    return SkillMatch(
        skill_name=job_requirement.skill_name,
        normalized_name=job_requirement.normalized_name,
        match_level=match_level,
        candidate_evidence=resume_skill.evidence,
        job_evidence=job_requirement.evidence,
        confidence=similarity,
    )


def match_semantic_skills(
    resume_skills: list[Skill],
    job_requirements: list[JobSkillRequirement],
    threshold: float = DEFAULT_SIMILARITY_THRESHOLD,
) -> list[SkillMatch]:
    """Find the strongest semantic match for each job requirement."""

    results = []

    for requirement in job_requirements:
        best_match = None
        best_confidence = -1.0

        for resume_skill in resume_skills:
            match = calculate_semantic_match(
                resume_skill,
                requirement,
                threshold,
            )

            if match.confidence > best_confidence:
                best_match = match
                best_confidence = match.confidence

        if best_match is None:
            best_match = SkillMatch(
                skill_name=requirement.skill_name,
                normalized_name=requirement.normalized_name,
                match_level=MatchLevel.MISSING,
                job_evidence=requirement.evidence,
                confidence=0.0,
            )

        results.append(best_match)

    return results
