
"""
PDF resume generation engine.

Creates a clean, single-column, ATS-friendly PDF using ReportLab.
Only accepted improvements are applied to the original resume content.
"""

from pathlib import Path
from typing import Optional
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle,
)
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
    KeepTogether,
)

from resume_analysis.schemas import CandidateProfile
from ai_engine.improvement.schemas import (
    ContentImprovement,
    ImprovementStatus,
)


def build_accepted_improvements(
    improvements: Optional[list[ContentImprovement]] = None,
) -> dict[str, str]:
    """
    Build a mapping of original text to accepted improved text.

    Suggested or rejected changes are deliberately ignored.
    """
    accepted = {}

    for improvement in improvements or []:
        if improvement.status == ImprovementStatus.ACCEPTED:
            accepted[improvement.original_text.casefold()] = (
                improvement.improved_text
            )

    return accepted


def get_resume_text(
    original_text: Optional[str],
    accepted_improvements: dict[str, str],
) -> str:
    """Return accepted improved text or preserve the original text."""
    if not original_text:
        return ""

    return accepted_improvements.get(
        original_text.casefold(),
        original_text,
    )


def safe_paragraph_text(value: Optional[str]) -> str:
    """Escape special XML characters before passing text to ReportLab."""
    if not value:
        return ""

    return escape(str(value)).replace("\n", "<br/>")


def create_styles() -> dict:
    """Create consistent typography and formatting styles."""

    styles = getSampleStyleSheet()

    return {
        "name": ParagraphStyle(
            "ResumeName",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=19,
            leading=23,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#17365D"),
            spaceAfter=5,
        ),
        "contact": ParagraphStyle(
            "ResumeContact",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=12,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#444444"),
            spaceAfter=12,
        ),
        "section": ParagraphStyle(
            "ResumeSection",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=colors.HexColor("#17365D"),
            spaceBefore=10,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "ResumeBody",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            alignment=TA_LEFT,
            spaceAfter=3,
        ),
        "bullet": ParagraphStyle(
            "ResumeBullet",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=8.8,
            leading=11.5,
            leftIndent=12,
            firstLineIndent=-8,
            spaceAfter=2,
        ),
        "subheading": ParagraphStyle(
            "ResumeSubheading",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=12,
            spaceBefore=4,
            spaceAfter=2,
        ),
    }


def add_section(story: list, title: str, styles: dict) -> None:
    """Add a section heading and separator."""
    story.append(Paragraph(
        safe_paragraph_text(title.upper()),
        styles["section"],
    ))

    story.append(
        HRFlowable(
            width="100%",
            thickness=0.6,
            color=colors.HexColor("#B7C9D6"),
            spaceAfter=5,
        )
    )


def add_bullet(story: list, text: str, styles: dict) -> None:
    """Add one escaped bullet point."""
    if text and text.strip():
        story.append(
            Paragraph(
                f"&bull; {safe_paragraph_text(text)}",
                styles["bullet"],
            )
        )


def add_contact(story: list, profile: CandidateProfile, styles: dict) -> None:
    """Add candidate name and available contact details."""

    contact = profile.contact

    if contact.full_name:
        story.append(
            Paragraph(
                safe_paragraph_text(contact.full_name),
                styles["name"],
            )
        )

    details = [
        contact.email,
        contact.phone,
        contact.location,
        contact.linkedin_url,
        contact.github_url,
        contact.portfolio_url,
    ]

    details = [item for item in details if item]

    if details:
        story.append(
            Paragraph(
                " | ".join(safe_paragraph_text(item) for item in details),
                styles["contact"],
            )
        )


def add_summary(story: list, profile: CandidateProfile, styles: dict) -> None:
    """Add professional summary."""
    if profile.professional_summary:
        add_section(story, "Professional Summary", styles)

        story.append(
            Paragraph(
                safe_paragraph_text(profile.professional_summary),
                styles["body"],
            )
        )


def add_skills(story: list, profile: CandidateProfile, styles: dict) -> None:
    """Group skills by their existing categories."""

    if not profile.skills:
        return

    add_section(story, "Technical Skills", styles)

    grouped = {}

    for skill in profile.skills:
        category = skill.category.value.replace("_", " ").title()
        grouped.setdefault(category, []).append(skill.normalized_name)

    for category, skills in grouped.items():
        text = ", ".join(skills)

        story.append(
            Paragraph(
                f"<b>{safe_paragraph_text(category)}:</b> "
                f"{safe_paragraph_text(text)}",
                styles["body"],
            )
        )


def add_experience(
    story: list,
    profile: CandidateProfile,
    accepted: dict[str, str],
    styles: dict,
) -> None:
    """Add work experience and approved bullet improvements."""

    if not profile.experience:
        return

    add_section(story, "Professional Experience", styles)

    for experience in profile.experience:
        heading = " - ".join(
            item for item in [
                experience.job_title,
                experience.company,
            ] if item
        )

        if heading:
            story.append(
                Paragraph(
                    f"<b>{safe_paragraph_text(heading)}</b>",
                    styles["subheading"],
                )
            )

        dates = " - ".join(
            item for item in [
                experience.start_date,
                "Present" if experience.is_current else experience.end_date,
            ] if item
        )

        if dates:
            story.append(
                Paragraph(safe_paragraph_text(dates), styles["body"])
            )

        if experience.location:
            story.append(
                Paragraph(
                    safe_paragraph_text(experience.location),
                    styles["body"],
                )
            )

        for responsibility in experience.responsibilities:
            text = get_resume_text(responsibility, accepted)
            add_bullet(story, text, styles)

        for achievement in experience.achievements:
            text = get_resume_text(achievement, accepted)
            add_bullet(story, text, styles)

        if experience.technologies:
            story.append(
                Paragraph(
                    f"<b>Technologies:</b> "
                    f"{safe_paragraph_text(', '.join(experience.technologies))}",
                    styles["body"],
                )
            )


def add_projects(
    story: list,
    profile: CandidateProfile,
    accepted: dict[str, str],
    styles: dict,
) -> None:
    """Add project information."""

    if not profile.projects:
        return

    add_section(story, "Projects", styles)

    for project in profile.projects:
        if project.project_name:
            story.append(
                Paragraph(
                    f"<b>{safe_paragraph_text(project.project_name)}</b>",
                    styles["subheading"],
                )
            )

        if project.description:
            story.append(
                Paragraph(
                    safe_paragraph_text(project.description),
                    styles["body"],
                )
            )

        for responsibility in project.responsibilities:
            text = get_resume_text(responsibility, accepted)
            add_bullet(story, text, styles)

        for outcome in project.outcomes:
            text = get_resume_text(outcome, accepted)
            add_bullet(story, text, styles)

        if project.technologies:
            story.append(
                Paragraph(
                    f"<b>Technologies:</b> "
                    f"{safe_paragraph_text(', '.join(project.technologies))}",
                    styles["body"],
                )
            )

        if project.project_url:
            story.append(
                Paragraph(
                    safe_paragraph_text(project.project_url),
                    styles["body"],
                )
            )


def add_education(story: list, profile: CandidateProfile, styles: dict) -> None:
    """Add education records."""

    if not profile.education:
        return

    add_section(story, "Education", styles)

    for education in profile.education:
        heading = " - ".join(
            item for item in [
                education.degree,
                education.institution,
            ] if item
        )

        if heading:
            story.append(
                Paragraph(
                    f"<b>{safe_paragraph_text(heading)}</b>",
                    styles["body"],
                )
            )

        details = [
            education.field_of_study,
            education.location,
            education.start_date,
            education.end_date,
            education.grade,
        ]

        details = [item for item in details if item]

        if details:
            story.append(
                Paragraph(
                    safe_paragraph_text(" | ".join(details)),
                    styles["body"],
                )
            )


def add_certifications(
    story: list,
    profile: CandidateProfile,
    styles: dict,
) -> None:
    """Add certifications."""

    if not profile.certifications:
        return

    add_section(story, "Certifications", styles)

    for certification in profile.certifications:
        text = certification.certification_name

        if certification.issuing_organization:
            text += f" - {certification.issuing_organization}"

        add_bullet(story, text, styles)


def add_additional_sections(
    story: list,
    profile: CandidateProfile,
    accepted: dict[str, str],
    styles: dict,
) -> None:
    """Add languages and general achievements."""

    if profile.languages:
        add_section(story, "Languages", styles)

        story.append(
            Paragraph(
                safe_paragraph_text(", ".join(profile.languages)),
                styles["body"],
            )
        )

    if profile.achievements:
        add_section(story, "Achievements", styles)

        for achievement in profile.achievements:
            text = get_resume_text(achievement, accepted)
            add_bullet(story, text, styles)


def generate_pdf_resume(
    profile: CandidateProfile,
    output_path: str | Path,
    improvements: Optional[list[ContentImprovement]] = None,
) -> Path:
    """
    Generate an ATS-friendly PDF resume.

    Args:
        profile: Structured candidate resume profile.
        output_path: Destination PDF file path.
        improvements: Optional improvement suggestions.
                      Only ACCEPTED improvements are applied.

    Returns:
        Path to the generated PDF.
    """

    if not isinstance(profile, CandidateProfile):
        raise TypeError("profile must be a CandidateProfile instance.")

    output_path = Path(output_path)

    if output_path.suffix.lower() != ".pdf":
        raise ValueError("Output file must have a .pdf extension.")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    accepted = build_accepted_improvements(improvements)
    styles = create_styles()

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
        title="Professional Resume",
        author=profile.contact.full_name or "ResumeIQ",
    )

    story = []

    add_contact(story, profile, styles)
    add_summary(story, profile, styles)
    add_skills(story, profile, styles)
    add_experience(story, profile, accepted, styles)
    add_projects(story, profile, accepted, styles)
    add_education(story, profile, styles)
    add_certifications(story, profile, styles)
    add_additional_sections(story, profile, accepted, styles)

    if not story:
        raise ValueError("Cannot generate a PDF from an empty resume profile.")

    document.build(story)

    return output_path
