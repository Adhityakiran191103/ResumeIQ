
"""
Unified ATS Scoring Pipeline
----------------------------
Connects ResumeIQ's resume analysis, job analysis,
matching, scoring, and recommendation components.

Input:
    CandidateProfile
    JobDescription

Output:
    ATSScoringResult
"""

from resume_analysis.schemas import ( CandidateProfile,ResumeAnalysisResult )
from job_analysis.schemas import ( JobDescription, JobAnalysisResult )

from ai_engine.scoring.schemas import (
    ATSScoringResult,
    MatchLevel,
    RequirementType,
    SkillMatch,
)

from ai_engine.scoring.keyword_matcher import (
    match_job_skills,
    normalize_keyword,
)

from ai_engine.scoring.semantic_matcher import (
    match_semantic_skills,
)

from ai_engine.scoring.experience_matcher import (
    match_experience_requirement,
)

from ai_engine.scoring.education_matcher import (
    match_education_requirement,
)

from ai_engine.scoring.ats_scorer import (
    build_ats_score,
)

from ai_engine.scoring.recommendation_engine import (
    generate_recommendations,
)


def match_skills(
    resume: CandidateProfile,
    job: JobDescription,
) -> tuple[list[SkillMatch], list[SkillMatch]]:
    """
    Match required and preferred skills.

    Exact keyword matches take priority.
    Semantic matching is used for unmatched requirements.
    """

    def match_group(requirements):
        keyword_results = match_job_skills(
            resume.skills,
            requirements,
        )

        unmatched_indices = [
            index
            for index, result in enumerate(keyword_results)
            if result.match_level == MatchLevel.MISSING
        ]

        if not unmatched_indices or not resume.skills:
            return keyword_results

        unmatched_requirements = [
            requirements[index]
            for index in unmatched_indices
        ]

        semantic_results = match_semantic_skills(
            resume.skills,
            unmatched_requirements,
        )

        for index, semantic_result in zip(
            unmatched_indices,
            semantic_results,
        ):
            keyword_result = keyword_results[index]

            if semantic_result.confidence > keyword_result.confidence:
                keyword_results[index] = semantic_result

        return keyword_results

    required_matches = match_group(job.required_skills)
    preferred_matches = match_group(job.preferred_skills)

    return required_matches, preferred_matches


def match_certifications(
    resume: CandidateProfile,
    job: JobDescription,
) -> list[SkillMatch]:
    """Match certifications using normalized exact matching."""

    results = []

    for requirement in job.certifications:
        normalized_requirement = normalize_keyword(requirement)

        candidate_certification = next(
            (
                certification
                for certification in resume.certifications
                if normalize_keyword(
                    certification.certification_name
                ) == normalized_requirement
            ),
            None,
        )

        matched = candidate_certification is not None

        results.append(
            SkillMatch(
                skill_name=requirement,
                normalized_name=normalized_requirement,
                match_level=(
                    MatchLevel.EXACT
                    if matched
                    else MatchLevel.MISSING
                ),
                candidate_evidence=(
                    candidate_certification.evidence
                    or candidate_certification.certification_name
                    if matched
                    else None
                ),
                job_evidence=requirement,
                confidence=1.0 if matched else 0.0,
            )
        )

    return results


def match_languages(
    resume: CandidateProfile,
    job: JobDescription,
) -> list[SkillMatch]:
    """Match languages using normalized exact matching."""

    candidate_languages = {
        normalize_keyword(language)
        for language in resume.languages
    }

    results = []

    for requirement in job.languages:
        normalized_requirement = normalize_keyword(requirement)

        matched = normalized_requirement in candidate_languages

        results.append(
            SkillMatch(
                skill_name=requirement,
                normalized_name=normalized_requirement,
                match_level=(
                    MatchLevel.EXACT
                    if matched
                    else MatchLevel.MISSING
                ),
                candidate_evidence=(
                    requirement if matched else None
                ),
                job_evidence=requirement,
                confidence=1.0 if matched else 0.0,
            )
        )

    return results


def match_experience(
    resume: CandidateProfile,
    job: JobDescription,
) -> list[SkillMatch]:
    """Evaluate every experience requirement."""

    return [
        match_experience_requirement(
            resume.experience,
            requirement,
        )
        for requirement in job.experience_requirements
    ]


def match_education(
    resume: CandidateProfile,
    job: JobDescription,
) -> list[SkillMatch]:
    """Evaluate every education requirement."""

    return [
        match_education_requirement(
            resume.education,
            requirement,
        )
        for requirement in job.education_requirements
    ]


def score_resume_against_job(
    resume: CandidateProfile,
    job: JobDescription,
) -> ATSScoringResult:
    """
    Execute the complete ResumeIQ ATS scoring pipeline.
    """

    required_matches, preferred_matches = match_skills(
        resume,
        job,
    )

    experience_matches = match_experience(resume, job)
    education_matches = match_education(resume, job)

    certification_matches = match_certifications(
        resume,
        job,
    )

    language_matches = match_languages(
        resume,
        job,
    )

    scoring_result = build_ats_score(
        required_skills=required_matches,
        preferred_skills=preferred_matches,
        experience=experience_matches,
        education=education_matches,
        certifications=certification_matches,
        languages=language_matches,
    )

    recommendations = generate_recommendations(
        scoring_result
    )

    return scoring_result.model_copy(
        update={"recommendations": recommendations}
    )

def score_analysis_results(
    resume_result: ResumeAnalysisResult,
    job_result: JobAnalysisResult,
) -> ATSScoringResult:
    """
    Score a resume analysis result against a job analysis result.

    Validates both analysis results before passing their
    extracted profiles to the scoring pipeline.
    """

    # Step 1: Validate resume analysis
    if not resume_result.success:
        raise ValueError(
            "Resume analysis failed. "
            f"Errors: {resume_result.errors}"
        )

    if resume_result.profile is None:
        raise ValueError(
            "Resume analysis succeeded but no candidate profile exists."
        )

    # Step 2: Validate job description analysis
    if not job_result.success:
        raise ValueError(
            "Job description analysis failed. "
            f"Errors: {job_result.errors}"
        )

    if job_result.job is None:
        raise ValueError(
            "Job analysis succeeded but no job description exists."
        )

    # Step 3: Run the existing scoring pipeline
    return score_resume_against_job(
        resume=resume_result.profile,
        job=job_result.job,
    )