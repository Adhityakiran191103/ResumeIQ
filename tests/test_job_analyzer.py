
"""
Unified Job Analysis Engine
---------------------------
Combines job-description parsing and requirement extraction
into one validated JobAnalysisResult.
"""

import re

from job_analysis.schemas import JobAnalysisResult, JobDescription

from job_analysis.job_description_parser import parse_job_description

from job_analysis.requirement_extractor import extract_skill_requirements

from job_analysis.experience_education_extractor import (
    extract_experience_and_education,
)

from job_analysis.certification_language_extractor import (
    extract_certification_and_language_requirements,
)


# Recognized section headings used to identify section boundaries.
SECTION_HEADINGS = {
    "responsibilities",
    "requirements",
    "required skills",
    "preferred skills",
    "experience",
    "education",
    "certifications",
    "certification",
    "languages",
    "benefits",
    "about the role",
    "about us",
}


def extract_job_metadata(text: str) -> dict:
    """
    Extract basic job metadata from the original job description.

    The first non-empty line is treated as the job title.
    Company and location are extracted only when explicitly labelled.
    """

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    metadata = {
        "job_title": lines[0] if lines else None,
        "company_name": None,
        "location": None,
    }

    for line in lines:
        company_match = re.match(
            r"^Company\s*:\s*(.+)$", line, re.IGNORECASE
        )
        location_match = re.match(
            r"^Location\s*:\s*(.+)$", line, re.IGNORECASE
        )

        if company_match:
            metadata["company_name"] = company_match.group(1).strip()

        if location_match:
            metadata["location"] = location_match.group(1).strip()

    return metadata


def extract_responsibilities(text: str) -> list[str]:
    """
    Extract bullet points under the Responsibilities section.

    Stop when another recognized section heading begins.
    """

    responsibilities = []
    inside_section = False

    for line in text.splitlines():
        cleaned = line.strip()

        if not cleaned:
            continue

        heading = cleaned.rstrip(":").strip().lower()

        if heading in SECTION_HEADINGS:
            inside_section = heading == "responsibilities"
            continue

        if inside_section:
            item = re.sub(r"^[-*•]\s*", "", cleaned).strip()

            if item:
                responsibilities.append(item)

    return responsibilities


def remove_certification_section(text: str) -> str:
    """
    Remove the certification section before skill extraction.

    Certifications are extracted separately. Removing this section
    prevents a certification name from incorrectly making one of
    its technologies appear to be a required technical skill.
    """

    output = []
    inside_certification_section = False

    for line in text.splitlines():
        cleaned = line.strip()
        heading = cleaned.rstrip(":").strip().lower()

        if heading in SECTION_HEADINGS:
            if heading in {"certifications", "certification"}:
                inside_certification_section = True
                continue

            if inside_certification_section:
                inside_certification_section = False

        if not inside_certification_section:
            output.append(line)

    return "\n".join(output)


def analyze_job_description(text: object) -> JobAnalysisResult:
    """
    Run the complete job-description analysis pipeline.
    """

    # Stage 1: Validate and parse the original description.
    parsed_result = parse_job_description(text)

    if not parsed_result.success or parsed_result.job is None:
        return parsed_result

    original_text = parsed_result.job.description

    # Stage 2: Extract basic job metadata.
    metadata = extract_job_metadata(original_text)

    # Stage 3: Extract responsibilities.
    responsibilities = extract_responsibilities(original_text)

    # Stage 4: Exclude certification text from skill extraction.
    skill_analysis_text = remove_certification_section(original_text)

    required_skills, preferred_skills = extract_skill_requirements(
        skill_analysis_text
    )

    # Stage 5: Extract experience and education requirements.
    experience_requirements, education_requirements = (
        extract_experience_and_education(original_text)
    )

    # Stage 6: Extract certifications and languages separately.
    certifications, languages = (
        extract_certification_and_language_requirements(original_text)
    )

    # Stage 7: Assemble the structured job description.
    job_data = parsed_result.job.model_dump()

    job_data.update({
        **metadata,
        "responsibilities": responsibilities,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "experience_requirements": experience_requirements,
        "education_requirements": education_requirements,
        "certifications": certifications,
        "languages": languages,
    })

    # Stage 8: Validate the final structure using Pydantic.
    validated_job = JobDescription.model_validate(job_data)

    return JobAnalysisResult(
        success=True,
        job=validated_job,
        warnings=parsed_result.warnings,
        errors=parsed_result.errors,
        analysis_version=parsed_result.analysis_version,
    )
