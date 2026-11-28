
"""
ResumeIQ - WORK EXPERIENCE EXTRACTOR

Purpose:
Extract structured employment information from resume text.

Extracts:
- Job title
- Company
- Location
- Employment dates
- Current employment status
- Responsibilities
- Achievements
- Technologies

Important:
This is a rule-based extraction component.
It does not invent missing employment information.
"""

import re

from resume_analysis.schemas import Experience


# ==========================================================
# SECTION 1: REGULAR EXPRESSIONS
# ==========================================================

# Matches common resume date formats:
# Jan 2023 - Present
# January 2023 - December 2024
# 01/2023 - 12/2024
# 2023 - 2024

DATE_PATTERN = re.compile(
    r"""
    (?P<start>
        (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)
        [a-z]*\.?\s+\d{4}
        |
        \d{1,2}/\d{4}
        |
        \d{4}
    )
    \s*
    [-–—]
    \s*
    (?P<end>
        Present
        |
        Current
        |
        Now
        |
        (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)
        [a-z]*\.?\s+\d{4}
        |
        \d{1,2}/\d{4}
        |
        \d{4}
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)


# Common technology names.
# This is deliberately a limited dictionary.
TECHNOLOGY_NAMES = [
    "Python",
    "Java",
    "JavaScript",
    "SQL",
    "PostgreSQL",
    "MySQL",
    "MongoDB",
    "AWS",
    "Azure",
    "Docker",
    "Kubernetes",
    "Power BI",
    "Pandas",
    "NumPy",
    "TensorFlow",
    "PyTorch",
    "Scikit-learn",
    "Spring Boot",
    "Git",
    "GitHub",
    "Excel",
    "Tableau",
    "Apache Spark",
]


# ==========================================================
# SECTION 2: TEXT CLEANING
# ==========================================================

def clean_line(line: str) -> str:
    """
    Remove bullet symbols and unnecessary whitespace.
    """

    line = line.strip()

    line = re.sub(
        r"^[\s•●▪◦*-]+",
        "",
        line,
    )

    return line.strip()


def clean_resume_lines(text: str) -> list[str]:
    """
    Convert resume text into cleaned individual lines.
    """

    if not isinstance(text, str):
        raise TypeError("Resume text must be a string.")

    lines = []

    for line in text.splitlines():

        cleaned = clean_line(line)

        if cleaned:
            lines.append(cleaned)

    return lines


# ==========================================================
# SECTION 3: DATE EXTRACTION
# ==========================================================

def extract_employment_dates(
    text: str,
) -> tuple[str | None, str | None, bool | None]:
    """
    Extract start date, end date and current status.

    Returns:
        (start_date, end_date, is_current)
    """

    match = DATE_PATTERN.search(text)

    if not match:
        return None, None, None

    start_date = match.group("start").strip()
    end_date = match.group("end").strip()

    is_current = (
        end_date.lower()
        in {"present", "current", "now"}
    )

    return start_date, end_date, is_current


# ==========================================================
# SECTION 4: TECHNOLOGY EXTRACTION
# ==========================================================

def extract_experience_technologies(
    text: str,
) -> list[str]:
    """
    Identify known technologies mentioned in an
    employment record.

    This is dictionary-based extraction, not a complete
    understanding of technical context.
    """

    found = []

    for technology in TECHNOLOGY_NAMES:

        pattern = re.compile(
            r"(?<!\w)"
            + re.escape(technology)
            + r"(?!\w)",
            re.IGNORECASE,
        )

        if pattern.search(text):

            found.append(technology)

    return found


# ==========================================================
# SECTION 5: ACHIEVEMENT DETECTION
# ==========================================================

def is_achievement(line: str) -> bool:
    """
    Identify lines that appear to describe measurable
    achievements.

    Examples:
    - Increased revenue by 20%.
    - Reduced processing time by 30%.
    - Managed a team of 5 developers.

    This is a heuristic, not proof of impact.
    """

    achievement_patterns = [
        r"\d+\s*%",
        r"\b(increased|improved|reduced|decreased|"
        r"generated|saved|achieved|delivered|"
        r"automated|optimized)\b",
        r"\b\d+\s*(users|customers|clients|"
        r"employees|projects|applications)\b",
        r"\b(by|from|to)\s+\d+",
    ]

    return any(
        re.search(
            pattern,
            line,
            re.IGNORECASE,
        )
        for pattern in achievement_patterns
    )


# ==========================================================
# SECTION 6: HEADER EXTRACTION
# ==========================================================

def extract_header_fields(
    header: str,
) -> tuple[str | None, str | None, str | None]:
    """
    Extract job title, company and location from a
    header containing pipe or comma separators.

    Example:
        Software Engineer | ABC Technologies | Paris

    The first field is treated as the title, the second
    as the company, and the third as the location.

    If the format is unclear, fields remain None.
    """

    parts = [
        part.strip()
        for part in re.split(r"\s*[|]\s*", header)
        if part.strip()
    ]

    job_title = parts[0] if len(parts) >= 2 else None
    company = parts[1] if len(parts) >= 2 else None
    location = parts[2] if len(parts) >= 3 else None

    return job_title, company, location


# ==========================================================
# SECTION 7: EMPLOYMENT RECORD EXTRACTION
# ==========================================================

def extract_experiences(text: str) -> list[Experience]:
    """
    Extract employment records from resume text.

    Expected layout:

    Software Engineer | ABC Technologies | Paris
    Jan 2023 - Present
    Developed backend applications using Python.
    Reduced processing time by 30%.

    Each date-bearing line starts a new employment record.
    The preceding line is used as its header when available.
    """

    lines = clean_resume_lines(text)

    if not lines:
        return []

    # Identify lines containing employment date ranges.
    date_indexes = [
        index
        for index, line in enumerate(lines)
        if DATE_PATTERN.search(line)
    ]

    experiences = []

    for position, date_index in enumerate(date_indexes):

        # Find the next employment record boundary.
        next_date_index = (
            date_indexes[position + 1]
            if position + 1 < len(date_indexes)
            else len(lines)
        )

        # Use the preceding line as the header if the
        # date appears on its own line.
        if (
            date_index > 0
            and not DATE_PATTERN.search(lines[date_index - 1])
        ):
            header_index = date_index - 1
            header = lines[header_index]

            body_start = date_index + 1

        else:
            header_index = date_index
            header = DATE_PATTERN.sub(
                "",
                lines[date_index],
            ).strip(" |,-")

            body_start = date_index + 1

        # Extract the employment record body.
        body_lines = lines[body_start:next_date_index]

        # Prevent the next record's header from becoming
        # part of the current record's responsibilities.
        if (
            position + 1 < len(date_indexes)
            and body_lines
        ):
            next_header_index = date_indexes[position + 1] - 1

            if next_header_index >= body_start:
                body_lines = lines[
                    body_start:next_header_index
                ]

        job_title, company, location = (
            extract_header_fields(header)
        )

        start_date, end_date, is_current = (
            extract_employment_dates(lines[date_index])
        )

        responsibilities = []
        achievements = []

        for line in body_lines:

            if is_achievement(line):
                achievements.append(line)

            else:
                responsibilities.append(line)

        record_text = " ".join(
            [header, lines[date_index], *body_lines]
        )

        technologies = extract_experience_technologies(
            record_text
        )

        experience = Experience(
            job_title=job_title,
            company=company,
            location=location,
            start_date=start_date,
            end_date=end_date,
            is_current=is_current,
            responsibilities=responsibilities,
            achievements=achievements,
            technologies=technologies,
            evidence=record_text,
        )

        experiences.append(experience)

    return experiences
