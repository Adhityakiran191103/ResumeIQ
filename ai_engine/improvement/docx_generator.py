
"""
DOCX Resume Generator
---------------------
Generates professional, ATS-friendly Word resumes
from structured CandidateProfile data.

Design principles:
1. Use a clean, single-column document layout.
2. Preserve candidate-provided information.
3. Apply only explicitly accepted improvements.
4. Never invent skills, qualifications or achievements.
5. Avoid unnecessary tables, graphics and text boxes.
"""

from pathlib import Path
from typing import Optional

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

from resume_analysis.schemas import CandidateProfile

from ai_engine.improvement.schemas import (
    ContentImprovement,
    ImprovementStatus,
)


# =========================================================
# 1. DOCUMENT CONFIGURATION
# =========================================================

FONT_NAME = "Arial"
FONT_SIZE = 10
HEADING_COLOR = RGBColor(31, 78, 121)


def configure_document(document: Document) -> None:
    """Configure page margins and default document typography."""

    section = document.sections[0]

    section.top_margin = Inches(0.55)
    section.bottom_margin = Inches(0.55)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)

    normal_style = document.styles["Normal"]

    normal_style.font.name = FONT_NAME
    normal_style.font.size = Pt(FONT_SIZE)
    normal_style.font.color.rgb = RGBColor(40, 40, 40)

    normal_style.paragraph_format.space_after = Pt(3)


# =========================================================
# 2. APPROVED IMPROVEMENT LOOKUP
# =========================================================

def build_accepted_improvements(
    improvements: Optional[list[ContentImprovement]] = None,
) -> dict[str, str]:
    """
    Build a mapping of original text to accepted improved text.

    Suggested and rejected improvements are never applied.
    """

    accepted = {}

    if not improvements:
        return accepted

    for improvement in improvements:

        if improvement.status != ImprovementStatus.ACCEPTED:
            continue

        original = improvement.original_text.strip()
        improved = improvement.improved_text.strip()

        if original and improved:
            accepted[original.casefold()] = improved

    return accepted


def get_resume_text(
    original_text: Optional[str],
    accepted_improvements: dict[str, str],
) -> Optional[str]:
    """Return accepted improved text or preserve original text."""

    if not original_text:
        return None

    normalized = original_text.strip()

    return accepted_improvements.get(
        normalized.casefold(),
        normalized,
    )


# =========================================================
# 3. TEXT FORMATTING HELPERS
# =========================================================

def add_section_heading(
    document: Document,
    heading: str,
) -> None:
    """Add a consistently formatted resume section heading."""

    paragraph = document.add_paragraph()

    paragraph.paragraph_format.space_before = Pt(9)
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.keep_with_next = True

    run = paragraph.add_run(heading.upper())

    run.bold = True
    run.font.name = FONT_NAME
    run.font.size = Pt(11)
    run.font.color.rgb = HEADING_COLOR


def add_bullet(
    document: Document,
    text: Optional[str],
    accepted_improvements: dict[str, str],
) -> None:
    """Add a bullet while preserving original evidence."""

    if not text or not text.strip():
        return

    final_text = get_resume_text(
        text,
        accepted_improvements,
    )

    paragraph = document.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.keep_together = True

    paragraph.add_run(final_text)


def add_labeled_text(
    document: Document,
    label: str,
    value: Optional[str],
) -> None:
    """Add a bold label followed by normal text."""

    if not value or not value.strip():
        return

    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(3)

    label_run = paragraph.add_run(f"{label}: ")
    label_run.bold = True

    paragraph.add_run(value.strip())


# =========================================================
# 4. CONTACT INFORMATION
# =========================================================

def add_contact_information(
    document: Document,
    profile: CandidateProfile,
) -> None:
    """Add the candidate's name and contact information."""

    contact = profile.contact

    if contact.full_name:

        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(3)

        run = paragraph.add_run(contact.full_name.upper())

        run.bold = True
        run.font.name = FONT_NAME
        run.font.size = Pt(20)
        run.font.color.rgb = HEADING_COLOR

    contact_items = [
        contact.email,
        contact.phone,
        contact.location,
        contact.linkedin_url,
        contact.github_url,
        contact.portfolio_url,
    ]

    available_items = [
        item.strip()
        for item in contact_items
        if item and item.strip()
    ]

    if available_items:

        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(7)

        paragraph.add_run(" | ".join(available_items))


# =========================================================
# 5. PROFESSIONAL SUMMARY
# =========================================================

def add_professional_summary(
    document: Document,
    profile: CandidateProfile,
    accepted_improvements: dict[str, str],
) -> None:
    """Add the candidate's professional summary."""

    summary = get_resume_text(
        profile.professional_summary,
        accepted_improvements,
    )

    if not summary:
        return

    add_section_heading(document, "Professional Summary")

    paragraph = document.add_paragraph(summary)
    paragraph.paragraph_format.space_after = Pt(4)


# =========================================================
# 6. SKILLS SECTION
# =========================================================

def add_skills(
    document: Document,
    profile: CandidateProfile,
) -> None:
    """Add technical and professional skills."""

    if not profile.skills:
        return

    add_section_heading(document, "Technical Skills")

    categories = {}

    for skill in profile.skills:

        category = skill.category.value.replace("_", " ").title()

        if category not in categories:
            categories[category] = []

        name = skill.normalized_name.strip()

        if name and name not in categories[category]:
            categories[category].append(name)

    for category, skills in categories.items():

        if skills:
            add_labeled_text(
                document,
                category,
                ", ".join(skills),
            )


# =========================================================
# 7. WORK EXPERIENCE
# =========================================================

def add_experience(
    document: Document,
    profile: CandidateProfile,
    accepted_improvements: dict[str, str],
) -> None:
    """Add professional experience and responsibilities."""

    if not profile.experience:
        return

    add_section_heading(document, "Professional Experience")

    for experience in profile.experience:

        heading_parts = [
            experience.job_title,
            experience.company,
        ]

        heading = " | ".join(
            part.strip()
            for part in heading_parts
            if part and part.strip()
        )

        if heading:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.keep_with_next = True

            run = paragraph.add_run(heading)
            run.bold = True

        details = [
            experience.location,
        ]

        if experience.start_date or experience.end_date:

            date_text = " - ".join(
                part
                for part in [
                    experience.start_date,
                    (
                        "Present"
                        if experience.is_current
                        else experience.end_date
                    ),
                ]
                if part
            )

            details.append(date_text)

        detail_text = " | ".join(
            item.strip()
            for item in details
            if item and item.strip()
        )

        if detail_text:
            paragraph = document.add_paragraph(detail_text)
            paragraph.paragraph_format.space_after = Pt(2)

        for responsibility in experience.responsibilities:
            add_bullet(
                document,
                responsibility,
                accepted_improvements,
            )

        for achievement in experience.achievements:
            add_bullet(
                document,
                achievement,
                accepted_improvements,
            )


# =========================================================
# 8. PROJECTS
# =========================================================

def add_projects(
    document: Document,
    profile: CandidateProfile,
    accepted_improvements: dict[str, str],
) -> None:
    """Add projects, technologies and project outcomes."""

    if not profile.projects:
        return

    add_section_heading(document, "Projects")

    for project in profile.projects:

        if project.project_name:

            paragraph = document.add_paragraph()
            paragraph.paragraph_format.keep_with_next = True

            run = paragraph.add_run(project.project_name)
            run.bold = True

        if project.description:

            paragraph = document.add_paragraph(
                get_resume_text(
                    project.description,
                    accepted_improvements,
                )
            )

        if project.technologies:

            technologies = ", ".join(
                dict.fromkeys(
                    item.strip()
                    for item in project.technologies
                    if item and item.strip()
                )
            )

            add_labeled_text(
                document,
                "Technologies",
                technologies,
            )

        for responsibility in project.responsibilities:
            add_bullet(
                document,
                responsibility,
                accepted_improvements,
            )

        for outcome in project.outcomes:
            add_bullet(
                document,
                outcome,
                accepted_improvements,
            )

        if project.project_url:
            add_labeled_text(
                document,
                "Project URL",
                project.project_url,
            )


# =========================================================
# 9. EDUCATION
# =========================================================

def add_education(
    document: Document,
    profile: CandidateProfile,
) -> None:
    """Add academic qualifications."""

    if not profile.education:
        return

    add_section_heading(document, "Education")

    for education in profile.education:

        heading_parts = [
            education.degree,
            education.field_of_study,
        ]

        heading = " - ".join(
            item.strip()
            for item in heading_parts
            if item and item.strip()
        )

        if heading:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.keep_with_next = True

            run = paragraph.add_run(heading)
            run.bold = True

        details = [
            education.institution,
            education.location,
        ]

        if education.start_date or education.end_date:
            details.append(
                " - ".join(
                    item
                    for item in [
                        education.start_date,
                        education.end_date,
                    ]
                    if item
                )
            )

        detail_text = " | ".join(
            item.strip()
            for item in details
            if item and item.strip()
        )

        if detail_text:
            document.add_paragraph(detail_text)

        if education.grade:
            add_labeled_text(
                document,
                "Grade",
                education.grade,
            )


# =========================================================
# 10. CERTIFICATIONS
# =========================================================

def add_certifications(
    document: Document,
    profile: CandidateProfile,
) -> None:
    """Add professional certifications."""

    if not profile.certifications:
        return

    add_section_heading(document, "Certifications")

    for certification in profile.certifications:

        paragraph = document.add_paragraph()

        run = paragraph.add_run(
            certification.certification_name
        )
        run.bold = True

        if certification.issuing_organization:
            paragraph.add_run(
                f" - {certification.issuing_organization}"
            )

        if certification.issue_date:
            paragraph.add_run(
                f" ({certification.issue_date})"
            )

        if certification.credential_url:
            add_labeled_text(
                document,
                "Credential URL",
                certification.credential_url,
            )


# =========================================================
# 11. LANGUAGES AND ACHIEVEMENTS
# =========================================================

def add_languages(
    document: Document,
    profile: CandidateProfile,
) -> None:
    """Add language information."""

    if not profile.languages:
        return

    add_section_heading(document, "Languages")

    add_labeled_text(
        document,
        "Languages",
        ", ".join(
            dict.fromkeys(
                language.strip()
                for language in profile.languages
                if language and language.strip()
            )
        ),
    )


def add_general_achievements(
    document: Document,
    profile: CandidateProfile,
    accepted_improvements: dict[str, str],
) -> None:
    """Add achievements not already attached to experience."""

    if not profile.achievements:
        return

    add_section_heading(document, "Additional Achievements")

    for achievement in profile.achievements:
        add_bullet(
            document,
            achievement,
            accepted_improvements,
        )


# =========================================================
# 12. MAIN DOCX GENERATION PIPELINE
# =========================================================

def generate_docx_resume(
    profile: CandidateProfile,
    output_path: str | Path,
    improvements: Optional[list[ContentImprovement]] = None,
) -> Path:
    """
    Generate a complete Word resume.

    Args:
        profile:
            Structured candidate profile.

        output_path:
            Destination path for the DOCX document.

        improvements:
            Optional improvement suggestions.
            Only ACCEPTED suggestions are applied.

    Returns:
        Path to the generated DOCX file.
    """

    if not isinstance(profile, CandidateProfile):
        raise TypeError(
            "profile must be a CandidateProfile instance."
        )

    if not isinstance(output_path, (str, Path)):
        raise TypeError(
            "output_path must be a string or Path."
        )

    output_path = Path(output_path)

    if output_path.suffix.lower() != ".docx":
        raise ValueError(
            "Output file must have a .docx extension."
        )

    if improvements is not None:

        if not isinstance(improvements, list):
            raise TypeError(
                "improvements must be a list or None."
            )

        if not all(
            isinstance(item, ContentImprovement)
            for item in improvements
        ):
            raise TypeError(
                "Every improvement must be a ContentImprovement."
            )

    # Prepare accepted improvements.
    accepted_improvements = build_accepted_improvements(
        improvements
    )

    # Initialize the Word document.
    document = Document()

    configure_document(document)

    # Generate each resume section.
    add_contact_information(document, profile)

    add_professional_summary(
        document,
        profile,
        accepted_improvements,
    )

    add_skills(document, profile)

    add_experience(
        document,
        profile,
        accepted_improvements,
    )

    add_projects(
        document,
        profile,
        accepted_improvements,
    )

    add_education(document, profile)

    add_certifications(document, profile)

    add_languages(document, profile)

    add_general_achievements(
        document,
        profile,
        accepted_improvements,
    )

    # Ensure the output directory exists.
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Save the Word document.
    document.save(output_path)

    return output_path
