
"""
Unified Resume Analysis Engine
--------------------------------

Connects the existing resume extraction modules and
builds one structured CandidateProfile.

This module does not duplicate extraction logic.
It delegates each responsibility to its existing extractor.
"""

from pathlib import Path
from typing import Optional

from resume_analysis.schemas import (
    CandidateProfile,
    ResumeAnalysisResult,
)

from resume_analysis.contact_extractor import (
    extract_contact_information,
)

from resume_analysis.skill_extractor import (
    extract_skills,
)

from resume_analysis.work_experience_extractor import (
    extract_experiences,
)

from resume_analysis.education_extractor import (
    extract_education_and_certifications,
)

from resume_analysis.project_extractor import (
    extract_projects_and_achievements,
)

from resume_analysis.contextual_analyzer import (
    analyze_resume_context,
)


ANALYSIS_VERSION = "1.0.0"


def analyze_resume_text(
    text: str,
    file_name: str = "resume.txt",
    default_region: Optional[str] = None,
) -> ResumeAnalysisResult:
    """
    Analyze resume text using all existing extraction modules.

    Args:
        text: Extracted plain text from a resume.
        file_name: Original resume filename.
        default_region: Optional country code for phone parsing,
                        such as FR or IN.

    Returns:
        ResumeAnalysisResult containing the structured profile.
    """

    # -------------------------------------------------
    # 1. Validate input
    # -------------------------------------------------

    if not isinstance(text, str):
        return ResumeAnalysisResult(
            success=False,
            file_name=file_name,
            errors=["Resume text must be a string."],
            analysis_version=ANALYSIS_VERSION,
        )

    cleaned_text = text.strip()

    if not cleaned_text:
        return ResumeAnalysisResult(
            success=False,
            file_name=file_name,
            errors=["Resume text is empty."],
            warnings=["No resume content was available for analysis."],
            analysis_version=ANALYSIS_VERSION,
        )

    warnings: list[str] = []
    errors: list[str] = []

    # -------------------------------------------------
    # 2. Extract contact information
    # -------------------------------------------------

    try:
        contact = extract_contact_information(
            cleaned_text,
            default_region=default_region,
        )
    except Exception as exc:
        warnings.append(
            f"Contact extraction failed: {type(exc).__name__}"
        )
        from resume_analysis.schemas import ContactInformation
        contact = ContactInformation()

    # -------------------------------------------------
    # 3. Extract technical and professional skills
    # -------------------------------------------------

    try:
        skills = extract_skills(cleaned_text)
    except Exception as exc:
        warnings.append(
            f"Skill extraction failed: {type(exc).__name__}"
        )
        skills = []

    # -------------------------------------------------
    # 4. Extract work experience
    # -------------------------------------------------

    try:
        experiences = extract_experiences(cleaned_text)
    except Exception as exc:
        warnings.append(
            f"Work experience extraction failed: {type(exc).__name__}"
        )
        experiences = []

    # -------------------------------------------------
    # 5. Extract education and certifications
    # -------------------------------------------------

    try:
        education, certifications = (
            extract_education_and_certifications(cleaned_text)
        )
    except Exception as exc:
        warnings.append(
            f"Education and certification extraction failed: "
            f"{type(exc).__name__}"
        )
        education = []
        certifications = []

    # -------------------------------------------------
    # 6. Extract projects and standalone achievements
    # -------------------------------------------------

    try:
        projects, achievements = (
            extract_projects_and_achievements(cleaned_text)
        )
    except Exception as exc:
        warnings.append(
            f"Project extraction failed: {type(exc).__name__}"
        )
        projects = []
        achievements = []

    # -------------------------------------------------
    # 7. Perform contextual analysis
    # -------------------------------------------------

    try:
        contextual_result = analyze_resume_context(cleaned_text)

        # Preserve contextual-analysis warnings.
        warnings.extend(contextual_result.warnings)

    except Exception as exc:
        warnings.append(
            f"Contextual analysis failed: {type(exc).__name__}"
        )

    # -------------------------------------------------
    # 8. Build the unified candidate profile
    # -------------------------------------------------

    try:
        profile = CandidateProfile(
            contact=contact,
            skills=skills,
            experience=experiences,
            education=education,
            projects=projects,
            certifications=certifications,
            achievements=achievements,
        )

    except Exception as exc:
        return ResumeAnalysisResult(
            success=False,
            file_name=file_name,
            errors=[
                f"Could not construct candidate profile: "
                f"{type(exc).__name__}: {exc}"
            ],
            warnings=warnings,
            analysis_version=ANALYSIS_VERSION,
        )

    # -------------------------------------------------
    # 9. Generate analysis warnings
    # -------------------------------------------------

    if not contact.full_name:
        warnings.append("Candidate name was not identified.")

    if not skills:
        warnings.append("No recognized skills were identified.")

    if not experiences:
        warnings.append("No work experience records were identified.")

    if not education:
        warnings.append("No education records were identified.")

    if not projects:
        warnings.append("No project records were identified.")

    # -------------------------------------------------
    # 10. Return the unified result
    # -------------------------------------------------

    return ResumeAnalysisResult(
        success=True,
        file_name=Path(file_name).name,
        profile=profile,
        warnings=list(dict.fromkeys(warnings)),
        errors=errors,
        analysis_version=ANALYSIS_VERSION,
    )


def analyze_resume_file_text(
    file_name: str,
    extracted_text: str,
    default_region: Optional[str] = None,
) -> ResumeAnalysisResult:
    """
    Convenience entry point for text already extracted
    from a PDF or DOCX resume.
    """

    return analyze_resume_text(
        text=extracted_text,
        file_name=file_name,
        default_region=default_region,
    )
