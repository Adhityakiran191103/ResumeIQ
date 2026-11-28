
"""
Professional Summary Generator
--------------------------------
Generates a professional resume summary using verified
information from the candidate profile and target job.

Design principles:
1. Use only information present in the candidate profile.
2. Avoid inventing experience or qualifications.
3. Include relevant skills and project information.
4. Support optional job-specific targeting.
5. Avoid generating empty or misleading summaries.
"""

from typing import Optional

from resume_analysis.schemas import CandidateProfile
from job_analysis.schemas import JobDescription


# ---------------------------------------------------------
# HELPER: REMOVE DUPLICATE VALUES
# ---------------------------------------------------------

def remove_duplicates(values: list[str]) -> list[str]:
    """
    Remove duplicate strings while preserving their order.
    Comparison is case-insensitive.
    """

    unique_values = []
    seen = set()

    for value in values:

        if not isinstance(value, str):
            continue

        cleaned = value.strip()

        if not cleaned:
            continue

        normalized = cleaned.casefold()

        if normalized not in seen:
            unique_values.append(cleaned)
            seen.add(normalized)

    return unique_values


# ---------------------------------------------------------
# HELPER: EXTRACT CANDIDATE SKILLS
# ---------------------------------------------------------

def extract_candidate_skills(
    resume: CandidateProfile,
    max_skills: int = 5,
) -> list[str]:
    """
    Extract skills directly from the candidate profile.

    The original skill names are used for readability.
    """

    if max_skills < 1:
        raise ValueError("max_skills must be at least 1.")

    skill_names = [
        skill.original_name
        for skill in resume.skills
    ]

    return remove_duplicates(skill_names)[:max_skills]


# ---------------------------------------------------------
# HELPER: EXTRACT EXPERIENCE TITLES
# ---------------------------------------------------------

def extract_experience_titles(
    resume: CandidateProfile,
    max_titles: int = 3,
) -> list[str]:
    """
    Extract job titles from the candidate's work history.
    """

    if max_titles < 1:
        raise ValueError("max_titles must be at least 1.")

    titles = [
        experience.job_title
        for experience in resume.experience
        if experience.job_title
    ]

    return remove_duplicates(titles)[:max_titles]


# ---------------------------------------------------------
# HELPER: EXTRACT PROJECT NAMES
# ---------------------------------------------------------

def extract_project_names(
    resume: CandidateProfile,
    max_projects: int = 3,
) -> list[str]:
    """
    Extract project names from the candidate profile.
    """

    if max_projects < 1:
        raise ValueError("max_projects must be at least 1.")

    project_names = [
        project.project_name
        for project in resume.projects
        if project.project_name
    ]

    return remove_duplicates(project_names)[:max_projects]


# ---------------------------------------------------------
# HELPER: EXTRACT EDUCATION
# ---------------------------------------------------------

def extract_education_details(
    resume: CandidateProfile,
    max_records: int = 2,
) -> list[str]:
    """
    Extract degree and field-of-study information.

    Only available education details are included.
    """

    if max_records < 1:
        raise ValueError("max_records must be at least 1.")

    education_details = []

    for education in resume.education:

        parts = []

        if education.degree:
            parts.append(education.degree)

        if education.field_of_study:
            parts.append(education.field_of_study)

        if parts:
            education_details.append(" in ".join(parts))

    return remove_duplicates(education_details)[:max_records]


# ---------------------------------------------------------
# MAIN PROFESSIONAL SUMMARY GENERATOR
# ---------------------------------------------------------

def generate_professional_summary(
    resume: CandidateProfile,
    job: Optional[JobDescription] = None,
    max_skills: int = 5,
) -> Optional[str]:
    """
    Generate a professional summary using verified profile data.

    Args:
        resume:
            Candidate profile extracted from the resume.

        job:
            Optional target job description.

        max_skills:
            Maximum number of skills to include.

    Returns:
        A professional summary string, or None when
        insufficient candidate information is available.
    """

    if max_skills < 1:
        raise ValueError("max_skills must be at least 1.")

    if not isinstance(resume, CandidateProfile):
        raise TypeError("resume must be a CandidateProfile.")

    if job is not None and not isinstance(job, JobDescription):
        raise TypeError("job must be a JobDescription or None.")

    # Extract verified information.
    skills = extract_candidate_skills(
        resume,
        max_skills=max_skills,
    )

    experience_titles = extract_experience_titles(resume)

    project_names = extract_project_names(resume)

    education_details = extract_education_details(resume)

    # Collect summary sentences.
    summary_parts = []

    # Target role.
    if job and job.job_title:
        summary_parts.append(
            f"Candidate targeting a {job.job_title} role"
        )

    # Skills.
    if skills:
        summary_parts.append(
            f"with skills in {', '.join(skills)}"
        )

    # Work background.
    if experience_titles:
        summary_parts.append(
            f"professional background includes "
            f"{', '.join(experience_titles)}"
        )

    # Education.
    if education_details:
        summary_parts.append(
            f"academic background includes "
            f"{', '.join(education_details)}"
        )

    # Projects.
    if project_names:
        summary_parts.append(
            f"projects include {', '.join(project_names)}"
        )

    # Languages are included only when available.
    languages = remove_duplicates(resume.languages)

    if languages:
        summary_parts.append(
            f"languages include {', '.join(languages)}"
        )

    # No factual information means no generated summary.
    if not summary_parts:
        return None

    # Join sentences into one readable paragraph.
    summary = "; ".join(summary_parts)

    summary = summary[0].upper() + summary[1:]

    return summary.rstrip(".") + "."
