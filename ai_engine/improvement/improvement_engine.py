"""
Resume Improvement Orchestration Engine
----------------------------------------
Connects the resume improvement modules into one unified pipeline.

Responsibilities:
1. Extract job-specific keywords.
2. Generate a professional summary.
3. Improve supported experience and project bullet points.
4. Optimize achievement statements.
5. Organize resume sections.
6. Collect warnings and improvement suggestions.
7. Return a validated ResumeImprovementResult.

All improvements must be supported by candidate evidence.
No qualifications, metrics, or achievements are invented.
"""

import traceback

from resume_analysis.schemas import CandidateProfile
from job_analysis.schemas import JobDescription

from ai_engine.improvement.schemas import (
    ContentImprovement,
    ImprovementType,
    ImprovementPriority,
    ResumeImprovementResult,
    SectionImprovement,
)

from ai_engine.improvement.bullet_point_improver import (
    improve_bullet_point,
)

from ai_engine.improvement.professional_summary_generator import (
    generate_professional_summary,
)

from ai_engine.improvement.achievement_optimizer import (
    analyze_achievement,
)

from ai_engine.improvement.section_optimizer import (
    optimize_resume_sections,
)


# ---------------------------------------------------------
# 1. JOB KEYWORD EXTRACTION
# ---------------------------------------------------------

def extract_job_keywords(
    job: JobDescription | None,
) -> list[str]:
    """Extract unique required and preferred job skills."""

    if job is None:
        return []

    keywords = []

    for requirement in job.required_skills:
        keywords.append(requirement.normalized_name)

    for requirement in job.preferred_skills:
        keywords.append(requirement.normalized_name)

    return list(dict.fromkeys(keywords))


# ---------------------------------------------------------
# 2. CONTENT IMPROVEMENT CREATION
# ---------------------------------------------------------

def create_content_improvement(
    improvement_type: ImprovementType,
    original_text: str,
    improved_text: str,
    reason: str,
    priority: ImprovementPriority = ImprovementPriority.MEDIUM,
    source_evidence: list[str] | None = None,
    related_requirement: str | None = None,
) -> ContentImprovement | None:
    """Create an improvement only when meaningful text changes."""

    if not isinstance(original_text, str):
        return None

    if not isinstance(improved_text, str):
        return None

    original = original_text.strip()
    improved = improved_text.strip()

    if not original or not improved:
        return None

    if original.casefold() == improved.casefold():
        return None

    return ContentImprovement(
        improvement_type=improvement_type,
        original_text=original,
        improved_text=improved,
        reason=reason,
        priority=priority,
        source_evidence=source_evidence or [original],
        related_requirement=related_requirement,
    )


# ---------------------------------------------------------
# 3. BULLET POINT IMPROVEMENT
# ---------------------------------------------------------


def improve_bullet_collection(
    bullet_points: list[str],
    job_keywords: list[str],
    improvement_type: ImprovementType,
) -> list[ContentImprovement]:
    """
    Improve supported bullet points.

    The bullet improver already returns ContentImprovement,
    so we reuse that object instead of creating another one.
    """

    improvements = []

    for bullet in bullet_points:

        if not isinstance(bullet, str) or not bullet.strip():
            continue

        # Generate a structured improvement.
        improvement = improve_bullet_point(
            original_text=bullet,
            job_keywords=job_keywords,
        )

        # Skip unsupported bullet points.
        if improvement is None:
            continue

        # Preserve the generated content while applying
        # the improvement type requested by the caller.
        improvement = improvement.model_copy(
            update={
                "improvement_type": improvement_type
            }
        )

        improvements.append(improvement)

    return improvements


# ---------------------------------------------------------
# 4. ACHIEVEMENT OPTIMIZATION
# ---------------------------------------------------------

def improve_achievement_collection(
    achievements: list[str],
) -> tuple[list[ContentImprovement], list[str]]:
    """Analyze achievements and collect safe improvements."""

    improvements = []
    warnings = []

    for achievement in achievements:

        if not isinstance(achievement, str) or not achievement.strip():
            continue

        analysis = analyze_achievement(achievement)

        warnings.extend(analysis.warnings)

        if analysis.changes_made:

            item = create_content_improvement(
                improvement_type=ImprovementType.ACHIEVEMENT,
                original_text=analysis.original_text,
                improved_text=analysis.improved_text,
                reason=(
                    "Strengthened the wording without inventing "
                    "measurable results."
                ),
                source_evidence=[analysis.original_text],
            )

            if item is not None:
                improvements.append(item)

    return improvements, list(dict.fromkeys(warnings))


# ---------------------------------------------------------
# 5. COLLECT RESUME BULLETS
# ---------------------------------------------------------

def collect_resume_bullets(
    profile: CandidateProfile,
) -> tuple[list[str], list[str]]:
    """Collect experience and project responsibilities."""

    experience_bullets = []
    project_bullets = []

    for experience in profile.experience:
        experience_bullets.extend(experience.responsibilities)

    for project in profile.projects:
        project_bullets.extend(project.responsibilities)

    return experience_bullets, project_bullets


# ---------------------------------------------------------
# 6. BUILD IMPROVED SECTIONS
# ---------------------------------------------------------

def build_improved_sections(
    profile: CandidateProfile,
    job: JobDescription | None,
    improvements: list[ContentImprovement],
) -> list[SectionImprovement]:
    """Build sections and attach their relevant suggestions."""

    sections = optimize_resume_sections(profile, job)

    section_lookup = {
        section.section_name.casefold(): section
        for section in sections
    }

    project_responsibilities = {
        item.strip()
        for project in profile.projects
        for item in project.responsibilities
        if isinstance(item, str)
    }

    for improvement in improvements:

        improvement_type = improvement.improvement_type

        if improvement_type == ImprovementType.BULLET_POINT:

            if improvement.original_text in project_responsibilities:
                section_name = "projects"
            else:
                section_name = "experience"

        elif improvement_type == ImprovementType.ACHIEVEMENT:
            section_name = "experience"

        elif improvement_type == ImprovementType.SKILLS_SECTION:
            section_name = "skills"

        elif improvement_type == ImprovementType.PROJECT_SECTION:
            section_name = "projects"

        elif improvement_type == ImprovementType.EDUCATION_SECTION:
            section_name = "education"

        else:
            # Professional summaries are not one of the four
            # sections returned by the section optimizer.
            continue

        section = section_lookup.get(section_name)

        if section is not None:
            section.improvements.append(improvement)

    return sections


# ---------------------------------------------------------
# 7. MAIN IMPROVEMENT PIPELINE
# ---------------------------------------------------------

def generate_improvements(
    profile: CandidateProfile,
    file_name: str = "resume",
    job: JobDescription | None = None,
) -> ResumeImprovementResult:
    """
    Execute the complete resume improvement pipeline.

    Args:
        profile: Candidate resume profile.
        file_name: Original resume filename.
        job: Optional analyzed job description.

    Returns:
        A validated ResumeImprovementResult.
    """

    # Validate inputs before starting the pipeline.
    if not isinstance(profile, CandidateProfile):
        raise TypeError(
            "profile must be a CandidateProfile instance."
        )

    if not isinstance(file_name, str) or not file_name.strip():
        raise ValueError(
            "file_name must be a non-empty string."
        )

    if job is not None and not isinstance(job, JobDescription):
        raise TypeError(
            "job must be a JobDescription instance or None."
        )

    improvements = []
    warnings = []

    try:

        # STEP 1: Extract job keywords.
        job_keywords = extract_job_keywords(job)

        # STEP 2: Generate a professional summary.
        generated_summary = generate_professional_summary(
            profile,
            job,
        )

        if generated_summary and profile.professional_summary:

            summary_improvement = create_content_improvement(
                improvement_type=ImprovementType.PROFESSIONAL_SUMMARY,
                original_text=profile.professional_summary,
                improved_text=generated_summary,
                reason=(
                    "Generated a structured professional summary "
                    "using information from the candidate profile."
                ),
                priority=ImprovementPriority.HIGH,
                source_evidence=[
                    profile.professional_summary,
                    *[
                        skill.normalized_name
                        for skill in profile.skills
                    ],
                ],
            )

            if summary_improvement is not None:
                improvements.append(summary_improvement)

        elif generated_summary and not profile.professional_summary:

            warnings.append(
                "A professional summary was generated, but the "
                "original resume does not contain one. "
                "Review it before adding it."
            )

        # STEP 3: Improve experience and project responsibilities.
        experience_bullets, project_bullets = (
            collect_resume_bullets(profile)
        )

        improvements.extend(
            improve_bullet_collection(
                experience_bullets,
                job_keywords,
                ImprovementType.BULLET_POINT,
            )
        )

        improvements.extend(
            improve_bullet_collection(
                project_bullets,
                job_keywords,
                ImprovementType.BULLET_POINT,
            )
        )

        # STEP 4: Optimize achievements and project outcomes.
        achievements = []

        for experience in profile.experience:
            achievements.extend(experience.achievements)

        for project in profile.projects:
            achievements.extend(project.outcomes)

        achievement_improvements, achievement_warnings = (
            improve_achievement_collection(achievements)
        )

        improvements.extend(achievement_improvements)
        warnings.extend(achievement_warnings)

        # STEP 5: Build the optimized resume sections.
        sections = build_improved_sections(
            profile,
            job,
            improvements,
        )

        # STEP 6: Generate an overall summary.
        if improvements:
            overall_summary = (
                f"Generated {len(improvements)} evidence-based "
                "resume improvement suggestions."
            )
        else:
            overall_summary = (
                "No safe wording changes were identified. "
                "The original candidate information was preserved."
            )

        # STEP 7: Return the validated result.
        return ResumeImprovementResult(
            success=True,
            file_name=file_name.strip(),
            overall_summary=overall_summary,
            sections=sections,
            improvements=improvements,
            warnings=list(dict.fromkeys(warnings)),
            errors=[],
        )

    except Exception as exc:

        # Preserve the full traceback for debugging.
        error_details = traceback.format_exc()

        return ResumeImprovementResult(
            success=False,
            file_name=file_name.strip(),
            overall_summary="Resume improvement pipeline failed.",
            sections=[],
            improvements=[],
            warnings=list(dict.fromkeys(warnings)),
            errors=[
                (
                    f"Resume improvement pipeline failed: "
                    f"{type(exc).__name__}: {exc}\n"
                    f"{error_details}"
                )
            ],
        )
