
"""
ResumeIQ - WORK EXPERIENCE EXTRACTOR

Extracts structured employment information from resume text.

Supported layouts:

1. Pipe-separated:
   Software Engineer | ABC Technologies | Paris
   Jan 2023 - Present

2. Company/location followed by inline dates:
   UNIQ Technologies, Chennai, India November 2024 – December 2024
   AI Intern

The extractor uses deterministic rules and does not invent
missing employment information.
"""

import re

from resume_analysis.schemas import Experience


# ==========================================================
# SECTION 1: DATE PATTERNS
# ==========================================================

MONTH_PATTERN = (
    r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
    r"[a-z]*\.?"
)

DATE_VALUE_PATTERN = (
    rf"(?:{MONTH_PATTERN}\s+\d{{4}}|\d{{1,2}}/\d{{4}}|\d{{4}})"
)

DATE_PATTERN = re.compile(
    rf"""
    (?P<start>{DATE_VALUE_PATTERN})
    \s*[-\u2013\u2014]\s*
    (?P<end>
        Present|Current|Now|{DATE_VALUE_PATTERN}
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)


# ==========================================================
# SECTION 2: TECHNOLOGY DICTIONARY
# ==========================================================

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
    "Matplotlib",
    "Seaborn",
    "Keras",
    "FAISS",
    "Linux",
]


# ==========================================================
# SECTION 3: TEXT CLEANING
# ==========================================================

def clean_line(line: str) -> str:
    """Remove common bullet symbols and surrounding whitespace."""

    line = line.strip()

    line = re.sub(
        r"^[\s\u2022\u25cf\u25aa\u25e6\u25ab\u00b7â€¢â—â–ªâ—¦*-]+",
        "",
        line,
    )

    return line.strip()


def clean_resume_lines(text: str) -> list[str]:
    """Convert resume text into cleaned individual lines."""

    if not isinstance(text, str):
        raise TypeError("Resume text must be a string.")

    return [
        cleaned
        for line in text.splitlines()
        if (cleaned := clean_line(line))
    ]


# ==========================================================
# SECTION 4: DATE EXTRACTION
# ==========================================================

def extract_employment_dates(
    text: str,
) -> tuple[str | None, str | None, bool | None]:
    """Extract employment start date, end date and current status."""

    match = DATE_PATTERN.search(text)

    if not match:
        return None, None, None

    start_date = match.group("start").strip()
    end_date = match.group("end").strip()

    is_current = end_date.lower() in {
        "present",
        "current",
        "now",
    }

    return start_date, end_date, is_current


# ==========================================================
# SECTION 5: TECHNOLOGY EXTRACTION
# ==========================================================

def extract_experience_technologies(text: str) -> list[str]:
    """Identify known technologies mentioned in employment text."""

    found = []

    for technology in TECHNOLOGY_NAMES:
        pattern = re.compile(
            r"(?<!\w)" + re.escape(technology) + r"(?!\w)",
            re.IGNORECASE,
        )

        if pattern.search(text):
            found.append(technology)

    return found


# ==========================================================
# SECTION 6: ACHIEVEMENT DETECTION
# ==========================================================

def is_achievement(line: str) -> bool:
    """Identify likely measurable or impact-oriented achievements."""

    achievement_patterns = [
        r"\d+\s*%",
        (
            r"\b(increased|improved|reduced|decreased|"
            r"generated|saved|achieved|delivered|"
            r"automated|optimized)\b"
        ),
        (
            r"\b\d+\s*(users|customers|clients|"
            r"employees|projects|applications|members)\b"
        ),
        r"\b(by|from|to)\s+\d+",
    ]

    return any(
        re.search(pattern, line, re.IGNORECASE)
        for pattern in achievement_patterns
    )


# ==========================================================
# SECTION 7: HEADER EXTRACTION
# ==========================================================

def extract_header_fields(
    header: str,
) -> tuple[str | None, str | None, str | None]:
    """
    Extract title, company and location from a pipe-separated header.

    Example:
        Software Engineer | ABC Technologies | Paris
    """

    parts = [
        part.strip()
        for part in re.split(r"\s*\|\s*", header)
        if part.strip()
    ]

    job_title = parts[0] if len(parts) >= 2 else None
    company = parts[1] if len(parts) >= 2 else None
    location = parts[2] if len(parts) >= 3 else None

    return job_title, company, location


def extract_company_location(header: str) -> tuple[str | None, str | None]:
    """
    Extract company and location from comma-separated text.

    Example:
        UNIQ Technologies, Chennai, India

    The first field is treated as the company.
    Remaining fields are treated as the location.
    """

    parts = [
        part.strip()
        for part in header.split(",")
        if part.strip()
    ]

    if not parts:
        return None, None

    company = parts[0]
    location = ", ".join(parts[1:]) if len(parts) > 1 else None

    return company, location


# ==========================================================
# SECTION 8: EXPERIENCE RECORD EXTRACTION
# ==========================================================

def extract_experiences(text: str) -> list[Experience]:
    """
    Extract employment records from the EXPERIENCE section only.

    Supports both standalone date lines and dates appearing
    on the same line as company/location information.
    """

    lines = clean_resume_lines(text)

    if not lines:
        return []

    experience_headings = {
        "EXPERIENCE",
        "WORK EXPERIENCE",
        "PROFESSIONAL EXPERIENCE",
        "EMPLOYMENT HISTORY",
        "WORK HISTORY",
        "CAREER EXPERIENCE",
        "INTERNSHIP EXPERIENCE",
    }

    other_section_headings = {
        "EDUCATION",
        "EDUCATIONAL BACKGROUND",
        "ACADEMIC BACKGROUND",
        "ACADEMIC QUALIFICATIONS",
        "QUALIFICATIONS",
        "SKILLS",
        "TECHNICAL SKILLS",
        "CORE SKILLS",
        "PROJECTS",
        "PERSONAL PROJECTS",
        "CERTIFICATIONS",
        "CERTIFICATES",
        "PROFESSIONAL CERTIFICATIONS",
        "LICENSES",
        "LICENSES AND CERTIFICATIONS",
        "ACHIEVEMENTS",
        "AWARDS",
        "PUBLICATIONS",
        "LANGUAGES",
        "INTERESTS",
        "SUMMARY",
        "PROFESSIONAL SUMMARY",
        "PROFILE",
        "REFERENCES",
    }

    def normalize_heading(line: str) -> str:
        return re.sub(r"[:\s]+$", "", line.strip()).upper()

    normalized_lines = [
        normalize_heading(line)
        for line in lines
    ]

    # Locate the beginning of the experience section.
    experience_start = next(
        (
            index
            for index, heading in enumerate(normalized_lines)
            if heading in experience_headings
        ),
        None,
    )

    if experience_start is not None:

        # Stop at the next recognized section.
        section_end = next(
            (
                index
                for index in range(experience_start + 1, len(lines))
                if (
                    normalized_lines[index] in other_section_headings
                    or normalized_lines[index] in experience_headings
                )
            ),
            len(lines),
        )

        search_start = experience_start + 1

    else:

        # Avoid extracting education dates as employment dates
        # when the resume has no explicit experience heading.
        education_headings = {
            "EDUCATION",
            "EDUCATIONAL BACKGROUND",
            "ACADEMIC BACKGROUND",
            "ACADEMIC QUALIFICATIONS",
            "QUALIFICATIONS",
        }

        if any(
            heading in education_headings
            for heading in normalized_lines
        ):
            return []

        # Backward-compatible fallback for resumes without
        # recognizable section headings.
        search_start = 0
        section_end = len(lines)

    # Find dates only inside the experience section.
    date_indexes = [
        index
        for index in range(search_start, section_end)
        if DATE_PATTERN.search(lines[index])
    ]

    experiences = []

    for position, date_index in enumerate(date_indexes):

        date_line = lines[date_index]
        date_match = DATE_PATTERN.search(date_line)

        if date_match is None:
            continue

        # Determine where the next experience record begins.
        next_date_index = (
            date_indexes[position + 1]
            if position + 1 < len(date_indexes)
            else section_end
        )

        # CASE A:
        # Company and dates appear on the same line.
        if date_match.start() > 0:

            header = date_line[:date_match.start()].strip()
            job_title = None

            company, location = extract_company_location(header)

            body_start = date_index + 1

            # In this layout, the job title follows the date.
            if body_start < next_date_index:

                possible_title = lines[body_start]

                if (
                    not DATE_PATTERN.search(possible_title)
                    and len(possible_title) <= 120
                    and not possible_title.endswith(".")
                    and "|" not in possible_title
                ):
                    job_title = possible_title
                    body_start += 1

        # CASE B:
        # Header and date are on separate lines.
        else:

            header = (
                lines[date_index - 1]
                if date_index > search_start
                else ""
            )

            job_title, company, location = extract_header_fields(
                header
            )

            body_start = date_index + 1

        # Extract responsibilities and achievements.
        body_lines = lines[body_start:next_date_index]

        responsibilities = []
        achievements = []

        for line in body_lines:

            if is_achievement(line):
                achievements.append(line)

            else:
                responsibilities.append(line)

        # Extract dates and technologies.
        start_date, end_date, is_current = (
            extract_employment_dates(date_line)
        )

        record_text = " ".join(
            [
                header,
                date_line,
                *(
                    [job_title]
                    if job_title
                    else []
                ),
                *body_lines,
            ]
        )

        technologies = extract_experience_technologies(
            record_text
        )

        # Build validated Experience model.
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
