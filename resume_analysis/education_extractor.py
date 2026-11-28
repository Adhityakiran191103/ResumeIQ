
"""
ResumeIQ - EDUCATION AND CERTIFICATION EXTRACTOR

Purpose:
Extract academic qualifications and professional
certifications from resume text.

Education fields:
- Degree
- Institution
- Field of study
- Location
- Start date
- End date
- Grade

Certification fields:
- Certification name
- Issuing organization
- Issue date
- Expiration date
- Credential ID
- Credential URL

This is a conservative rule-based extractor.
It preserves evidence and avoids inventing missing details.
"""

import re

from resume_analysis.schemas import Education, Certification


# ==========================================================
# SECTION 1: SECTION HEADING DETECTION
# ==========================================================

EDUCATION_HEADINGS = {
    "education",
    "academic background",
    "educational background",
    "academic qualifications",
    "qualifications",
}

CERTIFICATION_HEADINGS = {
    "certifications",
    "certificates",
    "professional certifications",
    "licenses and certifications",
    "licenses",
}

OTHER_SECTION_HEADINGS = {
    "experience",
    "work experience",
    "professional experience",
    "employment history",
    "skills",
    "technical skills",
    "projects",
    "personal projects",
    "achievements",
    "languages",
    "interests",
    "summary",
    "professional summary",
}


# ==========================================================
# SECTION 2: PATTERNS
# ==========================================================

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
        Present|Current|Now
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

GRADE_PATTERN = re.compile(
    r"""
    (?:
        CGPA|GPA|Grade|Percentage|Score|Marks
    )
    \s*[:\-]?\s*
    (?P<grade>
        \d+(?:\.\d+)?\s*%?
        |
        \d+(?:\.\d+)?\s*/\s*\d+(?:\.\d+)?
        |
        [A-F][+-]?
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)

CREDENTIAL_ID_PATTERN = re.compile(
    r"\b(?:credential|certificate|certification)"
    r"\s*(?:ID|number|no\.?)\s*[:#-]?\s*"
    r"([A-Z0-9-]{4,})",
    re.IGNORECASE,
)

URL_PATTERN = re.compile(
    r"https?://[^\s,;]+",
    re.IGNORECASE,
)


# ==========================================================
# SECTION 3: DEGREE RECOGNITION
# ==========================================================

DEGREE_PATTERNS = [
    r"\bBachelor(?:'s)?\b",
    r"\bMaster(?:'s)?\b",
    r"\bPh\.?\s?D\.?\b",
    r"\bB\.?\s?Tech\b",
    r"\bM\.?\s?Tech\b",
    r"\bB\.?\s?Sc\b",
    r"\bM\.?\s?Sc\b",
    r"\bB\.?\s?C\.?\s?A\.?\b",
    r"\bM\.?\s?C\.?\s?A\.?\b",
    r"\bB\.?\s?E\.?\b",
    r"\bM\.?\s?E\.?\b",
    r"\bMBA\b",
    r"\bAssociate(?:'s)?\s+Degree\b",
    r"\bDiploma\b",
]

DEGREE_PATTERN = re.compile(
    "|".join(DEGREE_PATTERNS),
    re.IGNORECASE,
)


# ==========================================================
# SECTION 4: TEXT HELPERS
# ==========================================================

def clean_lines(text: str) -> list[str]:
    """
    Convert input text into cleaned, non-empty lines.
    """

    if not isinstance(text, str):
        raise TypeError("Resume text must be a string.")

    result = []

    for line in text.splitlines():

        line = line.strip()

        line = re.sub(
            r"^[\s•●▪◦*-]+",
            "",
            line,
        )

        if line:
            result.append(line)

    return result


def normalize_heading(line: str) -> str:
    """
    Normalize a possible section heading.
    """

    return re.sub(
        r"[:\s]+$",
        "",
        line.strip().lower(),
    )


def extract_sections(
    lines: list[str],
) -> dict[str, list[str]]:
    """
    Identify Education and Certification sections.

    Stops collecting a section when another known
    resume section heading is encountered.
    """

    sections = {
        "education": [],
        "certifications": [],
    }

    current_section = None

    all_headings = (
        EDUCATION_HEADINGS
        | CERTIFICATION_HEADINGS
        | OTHER_SECTION_HEADINGS
    )

    for line in lines:

        heading = normalize_heading(line)

        if heading in EDUCATION_HEADINGS:
            current_section = "education"
            continue

        if heading in CERTIFICATION_HEADINGS:
            current_section = "certifications"
            continue

        if heading in all_headings:
            current_section = None
            continue

        if current_section:
            sections[current_section].append(line)

    return sections


# ==========================================================
# SECTION 5: EDUCATION FIELD EXTRACTION
# ==========================================================

def is_degree_line(line: str) -> bool:
    """
    Determine whether a line appears to contain
    an academic degree.
    """

    return bool(DEGREE_PATTERN.search(line))


def extract_degree(line: str) -> str | None:
    """
    Extract the degree phrase from a line.

    The complete line is retained as the degree when
    a recognized degree pattern is present. This avoids
    accidentally removing the specialization.
    """

    if is_degree_line(line):
        return line.strip()

    return None


def extract_field_of_study(
    degree: str | None,
) -> str | None:
    """
    Extract a specialization following common
    degree connectors.

    Examples:
        MSc in Data Science
        Bachelor of Science in Computer Science

    Returns None if the specialization is unclear.
    """

    if not degree:
        return None

    patterns = [
        r"\bin\s+(.+)$",
        r"\bof\s+(.+)$",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            degree,
            re.IGNORECASE,
        )

        if match:
            return match.group(1).strip(" ,.-")

    return None


def extract_grade(text: str) -> str | None:
    """
    Extract GPA, CGPA, percentage or grade.
    """

    match = GRADE_PATTERN.search(text)

    if match:
        return match.group("grade").strip()

    return None


def extract_education_dates(
    text: str,
) -> tuple[str | None, str | None]:
    """
    Extract a date range from education evidence.
    """

    match = DATE_PATTERN.search(text)

    if not match:
        return None, None

    return (
        match.group("start").strip(),
        match.group("end").strip(),
    )


def extract_education_records(
    text: str,
) -> list[Education]:
    """
    Extract academic qualifications from a resume.

    Expected example:

    Education
    Master of Science in Data Science
    EURECOM, France
    2024 - 2026

    Bachelor of Computer Applications (BCA)
    ABC College, India
    2021 - 2024
    CGPA: 8.5

    Records are started by recognizable degree lines.
    """

    lines = clean_lines(text)

    sections = extract_sections(lines)

    education_lines = sections["education"]

    records = []

    degree_indexes = [
        index
        for index, line in enumerate(education_lines)
        if is_degree_line(line)
    ]

    for position, degree_index in enumerate(degree_indexes):

        next_degree_index = (
            degree_indexes[position + 1]
            if position + 1 < len(degree_indexes)
            else len(education_lines)
        )

        degree = extract_degree(
            education_lines[degree_index]
        )

        evidence_lines = education_lines[
            degree_index:next_degree_index
        ]

        evidence = " ".join(evidence_lines)

        # Look for institution information in the
        # lines following the degree.
        institution = None
        location = None

        for line in evidence_lines[1:]:

            if DATE_PATTERN.search(line):
                continue

            if GRADE_PATTERN.search(line):
                continue

            if URL_PATTERN.search(line):
                continue

            if not institution:
                institution = line

                # Only split a location when a comma
                # clearly separates it from the institution.
                if "," in line:
                    institution_part, location_part = (
                        line.rsplit(",", 1)
                    )

                    institution = institution_part.strip()
                    location = location_part.strip()

                break

        start_date, end_date = extract_education_dates(
            evidence
        )

        records.append(
            Education(
                degree=degree,
                institution=institution,
                field_of_study=extract_field_of_study(
                    degree
                ),
                location=location,
                start_date=start_date,
                end_date=end_date,
                grade=extract_grade(evidence),
                evidence=evidence,
            )
        )

    return records


# ==========================================================
# SECTION 6: CERTIFICATION EXTRACTION
# ==========================================================

def extract_certification_dates(
    text: str,
) -> tuple[str | None, str | None]:
    """
    Extract issue and expiration dates.

    Dates are assigned only when explicitly labelled.
    """

    issue_date = None
    expiration_date = None

    issue_match = re.search(
        r"\b(?:issued|issue date|obtained)\s*[:\-]?\s*"
        r"([A-Za-z]+\s+\d{4}|\d{1,2}/\d{4}|\d{4})",
        text,
        re.IGNORECASE,
    )

    expiration_match = re.search(
        r"\b(?:expires|expiration date|valid until)\s*"
        r"[:\-]?\s*"
        r"([A-Za-z]+\s+\d{4}|\d{1,2}/\d{4}|\d{4})",
        text,
        re.IGNORECASE,
    )

    if issue_match:
        issue_date = issue_match.group(1).strip()

    if expiration_match:
        expiration_date = (
            expiration_match.group(1).strip()
        )

    return issue_date, expiration_date


def extract_credential_id(
    text: str,
) -> str | None:
    """
    Extract an explicitly labelled credential ID.
    """

    match = CREDENTIAL_ID_PATTERN.search(text)

    if match:
        return match.group(1).strip()

    return None


def extract_credential_url(
    text: str,
) -> str | None:
    """
    Extract a URL from certification evidence.

    Returns the first URL found.
    """

    match = URL_PATTERN.search(text)

    if not match:
        return None

    return match.group(0).rstrip(").,;")


def extract_certifications(
    text: str,
) -> list[Certification]:
    """
    Extract certification records.

    Each non-empty line in the certification section
    is treated as a separate certification candidate.

    Example:

    Certifications
    AWS Certified Cloud Practitioner
    Issued: March 2025
    Credential ID: ABCD1234
    """

    lines = clean_lines(text)

    sections = extract_sections(lines)

    certification_lines = sections["certifications"]

    certifications = []

    # Split certification entries at likely title lines.
    # Metadata lines are attached to the preceding title.
    entries = []

    for line in certification_lines:

        is_metadata = bool(
            re.search(
                r"\b(issued|issue date|obtained|expires|"
                r"expiration|valid until|credential ID|"
                r"certificate ID)\b",
                line,
                re.IGNORECASE,
            )
            or URL_PATTERN.search(line)
        )

        if is_metadata and entries:
            entries[-1].append(line)

        else:
            entries.append([line])

    for entry_lines in entries:

        evidence = " ".join(entry_lines)

        certification_name = entry_lines[0].strip()

        # Ignore entries that are only metadata.
        if re.match(
            r"^(issued|issue date|obtained|expires|"
            r"expiration|valid until|credential ID|"
            r"certificate ID)\b",
            certification_name,
            re.IGNORECASE,
        ):
            continue

        issue_date, expiration_date = (
            extract_certification_dates(evidence)
        )

        certifications.append(
            Certification(
                certification_name=certification_name,
                issuing_organization=None,
                issue_date=issue_date,
                expiration_date=expiration_date,
                credential_id=extract_credential_id(
                    evidence
                ),
                credential_url=extract_credential_url(
                    evidence
                ),
                evidence=evidence,
            )
        )

    return certifications


# ==========================================================
# SECTION 7: UNIFIED EXTRACTION
# ==========================================================

def extract_education_and_certifications(
    text: str,
) -> tuple[list[Education], list[Certification]]:
    """
    Run both education and certification extraction.

    Returns:
        (education_records, certification_records)
    """

    education = extract_education_records(text)

    certifications = extract_certifications(text)

    return education, certifications
