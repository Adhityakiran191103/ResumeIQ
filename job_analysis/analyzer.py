
"""
Unified Job Analysis Engine
---------------------------
Combines the existing job-description analysis modules
into one validated JobAnalysisResult.
"""

from job_analysis.schemas import (
    JobAnalysisResult,
    JobDescription,
)

from job_analysis.job_description_parser import (
    parse_job_description,
)

from job_analysis.requirement_extractor import (
    extract_skill_requirements,
)

from job_analysis.experience_education_extractor import (
    extract_experience_and_education,
)

from job_analysis.certification_language_extractor import (
    extract_certification_and_language_requirements,
)


def analyze_job_description(text: object) -> JobAnalysisResult:
    """
    Run the complete job-description analysis pipeline.

    Pipeline:
        1. Validate and parse the original description.
        2. Extract required and preferred skills.
        3. Extract experience and education requirements.
        4. Extract certifications and languages.
        5. Assemble and validate the final JobDescription.

    Returns:
        JobAnalysisResult containing the structured job analysis.
    """

    # Stage 1: Use the existing parser.
    parsed_result = parse_job_description(text)

    # Preserve parser failures instead of running later stages.
    if not parsed_result.success or parsed_result.job is None:
        return parsed_result

    # Stage 2: Extract required and preferred skills.
    required_skills, preferred_skills = extract_skill_requirements(
        parsed_result.job.description
    )

    # Stage 3: Extract experience and education requirements.
    experience_requirements, education_requirements = (
        extract_experience_and_education(
            parsed_result.job.description
        )
    )

    # Stage 4: Extract certifications and languages.
    certifications, languages = (
        extract_certification_and_language_requirements(
            parsed_result.job.description
        )
    )

    # Stage 5: Rebuild the job object using validated Pydantic data.
    job_data = parsed_result.job.model_dump()

    job_data.update({
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "experience_requirements": experience_requirements,
        "education_requirements": education_requirements,
        "certifications": certifications,
        "languages": languages,
    })

    validated_job = JobDescription.model_validate(job_data)

    # Stage 6: Return one unified result.
    return JobAnalysisResult(
        success=True,
        job=validated_job,
        warnings=parsed_result.warnings,
        errors=parsed_result.errors,
        analysis_version=parsed_result.analysis_version,
    )

