
"""
Resume Section Optimizer
------------------------
Organizes resume sections and identifies opportunities for improvement.

Design principles:
- Preserve the candidate's original information.
- Never invent qualifications, skills, or achievements.
- Prioritize job-relevant skills when a job description is provided.
- Preserve the original order of experience, projects, and education.
- Report missing information through warnings.
"""

import re
from collections import Counter

from resume_analysis.schemas import CandidateProfile
from job_analysis.schemas import JobDescription

from ai_engine.improvement.schemas import SectionImprovement


def clean_text(value: str | None) -> str:
    """Normalize whitespace without changing the meaning of text."""
    if not value:
        return ""

    return re.sub(r"\s+", " ", value).strip()


def unique_preserving_order(values: list[str]) -> list[str]:
    """Remove duplicate strings while preserving their first occurrence."""
    result = []
    seen = set()

    for value in values:
        cleaned = clean_text(value)

        if not cleaned:
            continue

        key = cleaned.casefold()

        if key not in seen:
            seen.add(key)
            result.append(cleaned)

    return result


def prioritize_skills(
    profile: CandidateProfile,
    job: JobDescription | None = None,
) -> list:
    """
    Prioritize skills mentioned in the job description.

    Original candidate skill objects are returned unchanged.
    Skills not mentioned in the job description are retained.
    """
    skills = profile.skills

    if not job:
        return skills.copy()

    required_names = {
        skill.normalized_name.casefold()
        for skill in job.required_skills
    }

    preferred_names = {
        skill.normalized_name.casefold()
        for skill in job.preferred_skills
    }

    def priority(skill):
        normalized = skill.normalized_name.casefold()

        if normalized in required_names:
            return 0

        if normalized in preferred_names:
            return 1

        return 2

    # Python's sorting is stable, so skills with equal priority
    # retain their original relative order.
    return sorted(skills, key=priority)


def format_skills(skills: list) -> str:
    """Convert skill objects into readable section content."""
    lines = []

    for skill in skills:
        lines.append(
            f"{skill.normalized_name} "
            f"[{skill.category.value}]"
        )

    return "\n".join(lines)


def format_experience(profile: CandidateProfile) -> str:
    """Format experience records without changing their order."""
    records = []

    for experience in profile.experience:
        heading_parts = [
            experience.job_title,
            experience.company,
        ]

        heading = " | ".join(
            clean_text(part)
            for part in heading_parts
            if clean_text(part)
        )

        details = []

        if experience.start_date or experience.end_date:
            date_range = " - ".join(
                part
                for part in [
                    clean_text(experience.start_date),
                    clean_text(experience.end_date)
                    or ("Present" if experience.is_current else ""),
                ]
                if part
            )

            if date_range:
                details.append(date_range)

        if experience.location:
            details.append(clean_text(experience.location))

        lines = [heading] if heading else []

        if details:
            lines.append(" | ".join(details))

        lines.extend(
            f"- {clean_text(item)}"
            for item in unique_preserving_order(
                experience.responsibilities
            )
        )

        lines.extend(
            f"- Achievement: {clean_text(item)}"
            for item in unique_preserving_order(
                experience.achievements
            )
        )

        if experience.technologies:
            technologies = unique_preserving_order(
                experience.technologies
            )
            lines.append(
                "Technologies: " + ", ".join(technologies)
            )

        if lines:
            records.append("\n".join(lines))

    return "\n\n".join(records)


def format_projects(profile: CandidateProfile) -> str:
    """Format project records while preserving original project order."""
    records = []

    for project in profile.projects:
        lines = []

        if project.project_name:
            lines.append(clean_text(project.project_name))

        if project.description:
            lines.append(clean_text(project.description))

        if project.technologies:
            lines.append(
                "Technologies: "
                + ", ".join(
                    unique_preserving_order(project.technologies)
                )
            )

        lines.extend(
            f"- {clean_text(item)}"
            for item in unique_preserving_order(
                project.responsibilities
            )
        )

        lines.extend(
            f"- Outcome: {clean_text(item)}"
            for item in unique_preserving_order(project.outcomes)
        )

        if lines:
            records.append("\n".join(lines))

    return "\n\n".join(records)


def format_education(profile: CandidateProfile) -> str:
    """Format education records without inventing missing details."""
    records = []

    for education in profile.education:
        lines = []

        heading = " | ".join(
            clean_text(part)
            for part in [
                education.degree,
                education.institution,
            ]
            if clean_text(part)
        )

        if heading:
            lines.append(heading)

        if education.field_of_study:
            lines.append(
                "Field: " + clean_text(education.field_of_study)
            )

        if education.location:
            lines.append(
                "Location: " + clean_text(education.location)
            )

        if education.start_date or education.end_date:
            dates = " - ".join(
                part
                for part in [
                    clean_text(education.start_date),
                    clean_text(education.end_date),
                ]
                if part
            )

            if dates:
                lines.append("Dates: " + dates)

        if education.grade:
            lines.append("Grade: " + clean_text(education.grade))

        if lines:
            records.append("\n".join(lines))

    return "\n\n".join(records)


def identify_section_gaps(
    profile: CandidateProfile,
) -> list[str]:
    """
    Identify missing or incomplete resume sections.

    These are advisory warnings, not assumptions that the candidate
    lacks the corresponding qualification.
    """
    warnings = []

    if not profile.professional_summary:
        warnings.append(
            "Professional summary is missing. "
            "Consider adding a short, evidence-based introduction."
        )

    if not profile.skills:
        warnings.append(
            "Skills section is empty. Add relevant skills "
            "that you can demonstrate."
        )

    if not profile.experience:
        warnings.append(
            "No experience records were detected. "
            "Add relevant employment, internships, or practical experience "
            "if available."
        )

    if not profile.projects:
        warnings.append(
            "No projects were detected. Consider adding relevant "
            "academic or personal projects."
        )

    if not profile.education:
        warnings.append(
            "Education details are missing. Add your verified "
            "educational qualifications."
        )

    return warnings


def create_section(
    section_name: str,
    original_content: str,
    improved_content: str,
) -> SectionImprovement:
    """Create a validated section improvement object."""
    return SectionImprovement(
        section_name=section_name,
        original_content=original_content,
        improved_content=improved_content,
        improvements=[],
    )


def optimize_resume_sections(
    profile: CandidateProfile,
    job: JobDescription | None = None,
) -> list[SectionImprovement]:
    """
    Optimize and organize resume sections.

    Currently:
    - Reorders skills according to job relevance.
    - Removes duplicate entries when formatting experience and projects.
    - Standardizes section formatting.
    - Preserves experience, project, and education record order.

    Returns a list of SectionImprovement objects.
    """
    if not isinstance(profile, CandidateProfile):
        raise TypeError(
            "profile must be a CandidateProfile instance."
        )

    if job is not None and not isinstance(job, JobDescription):
        raise TypeError(
            "job must be a JobDescription instance or None."
        )

    # Skills: prioritize required and preferred job skills.
    original_skills = format_skills(profile.skills)

    prioritized = prioritize_skills(profile, job)

    improved_skills = format_skills(prioritized)

    # Experience: retain the original record order.
    original_experience = format_experience(profile)
    improved_experience = original_experience

    # Projects: retain the original project order.
    original_projects = format_projects(profile)
    improved_projects = original_projects

    # Education: retain the original education order.
    original_education = format_education(profile)
    improved_education = original_education

    sections = [
        create_section(
            "Skills",
            original_skills,
            improved_skills,
        ),
        create_section(
            "Experience",
            original_experience,
            improved_experience,
        ),
        create_section(
            "Projects",
            original_projects,
            improved_projects,
        ),
        create_section(
            "Education",
            original_education,
            improved_education,
        ),
    ]

    return sections
