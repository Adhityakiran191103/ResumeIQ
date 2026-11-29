
"""ResumeIQ - Backend analysis integration service."""

from job_analysis.analyzer import analyze_job_description
from ai_engine.scoring.scoring_pipeline import score_resume_against_job


def analyze_job_and_score(candidate_profile, job_description_text):
    """Analyze a job description and calculate the ATS score."""

    if candidate_profile is None:
        raise ValueError("Resume profile is missing. Upload a resume first.")

    if not job_description_text or not job_description_text.strip():
        raise ValueError("Please provide a valid job description.")

    # Step 1: Analyze the job description
    job_result = analyze_job_description(job_description_text)

    if not job_result.success:
        raise ValueError(
            f"Job analysis failed: {job_result.errors}"
        )

    if job_result.job is None:
        raise ValueError("Job analysis did not produce a valid job profile.")

    # Step 2: Calculate ATS score
    ats_result = score_resume_against_job(
        resume=candidate_profile,
        job=job_result.job,
    )

    return {
        "job_result": job_result,
        "ats_result": ats_result,
    }
