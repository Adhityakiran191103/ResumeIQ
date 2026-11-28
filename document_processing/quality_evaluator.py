
"""
ResumeIQ - EXTRACTION QUALITY EVALUATION ENGINE

File: document_processing/quality_evaluator.py

PURPOSE:
Evaluate the quality of extracted resume content.

IMPORTANT:
This score evaluates extraction quality only.
It is NOT the ATS resume score.

No paid API or external AI service is required.
"""

from pydantic import BaseModel, Field

from document_processing.schemas import ExtractedDocument

from document_processing.section_detector import (
    SectionType,
    detect_resume_sections,
)


# ----------------------------------------------------------
# SECTION 1: Define the evaluation result
# ----------------------------------------------------------

class ExtractionQualityResult(BaseModel):

    score: float = Field(ge=0, le=100)

    quality_label: str

    word_count: int = Field(ge=0)

    character_count: int = Field(ge=0)

    block_count: int = Field(ge=0)

    section_count: int = Field(ge=0)

    detected_sections: list[str]

    missing_sections: list[str]

    warnings: list[str]


# ----------------------------------------------------------
# SECTION 2: Define scoring weights
# ----------------------------------------------------------

# These are transparent engineering heuristics.
# They are not weights learned from a benchmark dataset.

WEIGHTS = {
    "text_extraction": 30,
    "content_volume": 15,
    "document_structure": 15,
    "section_detection": 25,
    "required_sections": 15,
}


# ----------------------------------------------------------
# SECTION 3: Evaluate extracted document quality
# ----------------------------------------------------------

def evaluate_extraction_quality(
    document: ExtractedDocument,
) -> ExtractionQualityResult:

    """
    Evaluate how successfully a resume was extracted.

    Returns a transparent quality score from 0 to 100.
    """

    text = document.full_text.strip()

    # ------------------------------------------------------
    # STEP 1: Calculate basic document metrics
    # ------------------------------------------------------

    word_count = len(text.split())

    character_count = len(text)

    block_count = len(document.blocks)

    # ------------------------------------------------------
    # STEP 2: Detect resume sections
    # ------------------------------------------------------

    section_result = detect_resume_sections(document)

    detected_types = {
        section.section_type
        for section in section_result.sections
    }

    detected_sections = sorted(
        section_type.value
        for section_type in detected_types
    )

    # ------------------------------------------------------
    # STEP 3: Identify important missing sections
    # ------------------------------------------------------

    required_sections = {
        SectionType.SKILLS,
        SectionType.EXPERIENCE,
        SectionType.EDUCATION,
    }

    missing_sections = sorted(
        section.value
        for section in required_sections
        if section not in detected_types
    )

    # ------------------------------------------------------
    # STEP 4: Calculate individual quality components
    # ------------------------------------------------------

    score = 0.0

    # A. Successful text extraction.
    if document.extraction_success and text:
        score += WEIGHTS["text_extraction"]

    # B. Content volume.
    # A resume with at least 100 words receives full points.
    # This is a heuristic, not a universal resume requirement.
    if word_count >= 100:
        score += WEIGHTS["content_volume"]

    elif word_count > 0:
        score += (
            WEIGHTS["content_volume"]
            * min(word_count / 100, 1)
        )

    # C. Structural information.
    if block_count >= 5:
        score += WEIGHTS["document_structure"]

    elif block_count > 0:
        score += (
            WEIGHTS["document_structure"]
            * min(block_count / 5, 1)
        )

    # D. Section detection coverage.
    # Eight distinct supported categories is the maximum
    # used for this heuristic.
    section_coverage = min(
        len(detected_types) / 8,
        1,
    )

    score += (
        WEIGHTS["section_detection"]
        * section_coverage
    )

    # E. Required section coverage.
    required_coverage = (
        len(required_sections - set(missing_sections))
        / len(required_sections)
    )

    score += (
        WEIGHTS["required_sections"]
        * required_coverage
    )

    score = round(score, 2)

    # ------------------------------------------------------
    # STEP 5: Assign a quality label
    # ------------------------------------------------------

    if score >= 85:
        quality_label = "Excellent"

    elif score >= 70:
        quality_label = "Good"

    elif score >= 50:
        quality_label = "Fair"

    else:
        quality_label = "Poor"

    # ------------------------------------------------------
    # STEP 6: Collect quality warnings
    # ------------------------------------------------------

    warnings = list(document.warnings)

    warnings.extend(section_result.warnings)

    if word_count < 100:
        warnings.append(
            "Extracted content is relatively short. "
            "Check whether the document was extracted completely."
        )

    if not document.extraction_success:
        warnings.append(
            "The extractor did not identify meaningful text."
        )

    # Remove duplicate warnings while preserving order.
    warnings = list(dict.fromkeys(warnings))

    # ------------------------------------------------------
    # STEP 7: Return the evaluation result
    # ------------------------------------------------------

    return ExtractionQualityResult(
        score=score,
        quality_label=quality_label,
        word_count=word_count,
        character_count=character_count,
        block_count=block_count,
        section_count=len(section_result.sections),
        detected_sections=detected_sections,
        missing_sections=missing_sections,
        warnings=warnings,
    )
