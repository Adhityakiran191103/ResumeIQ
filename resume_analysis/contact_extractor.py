
"""
ResumeIQ - CONTACT INFORMATION EXTRACTION ENGINE

File: resume_analysis/contact_extractor.py

PURPOSE:
Extract candidate contact information from normalized
resume text.

FIELDS:
- Full name
- Email
- Phone number
- Location
- LinkedIn
- GitHub
- Portfolio

DESIGN:
Uses deterministic local extraction techniques.
No paid API or external AI service is required.
"""

# ==========================================================
# SECTION 1: IMPORTS
# ==========================================================

import re

from urllib.parse import urlparse

import phonenumbers

from resume_analysis.schemas import ContactInformation


# ==========================================================
# SECTION 2: REGULAR EXPRESSIONS
# ==========================================================

# Email pattern: identifies common email address formats.
EMAIL_PATTERN = re.compile(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    re.IGNORECASE,
)

# URL pattern: identifies website and social profile links.
URL_PATTERN = re.compile(
    r"(?:(?:https?://)?(?:www\.)?)"
    r"(?:linkedin\.com|github\.com|"
    r"[\w-]+\.[a-z]{2,})"
    r"(?:/[^\s<>()]*)?",
    re.IGNORECASE,
)

# Explicit location labels.
LOCATION_PATTERN = re.compile(
    r"^\s*(?:location|based in|address|city)\s*[:\-]\s*(.+)$",
    re.IGNORECASE | re.MULTILINE,
)

# Explicit name labels.
NAME_PATTERN = re.compile(
    r"^\s*(?:name|candidate name|full name)\s*[:\-]\s*(.+)$",
    re.IGNORECASE | re.MULTILINE,
)


# ==========================================================
# SECTION 3: BASIC TEXT CLEANING
# ==========================================================

def clean_contact_text(text: str) -> str:
    """
    Remove null characters and normalize line endings.

    We preserve line breaks because the position of
    contact information can help identify the candidate.
    """

    if not isinstance(text, str):
        return ""

    text = text.replace("\x00", "")
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    return text.strip()


# ==========================================================
# SECTION 4: EMAIL EXTRACTION
# ==========================================================

def extract_email(text: str) -> str | None:
    """
    Extract the first email address found in the resume.
    """

    matches = EMAIL_PATTERN.findall(text)

    if not matches:
        return None

    # Normalize the email to lowercase.
    return matches[0].strip().lower()


# ==========================================================
# SECTION 5: PHONE NUMBER EXTRACTION
# ==========================================================

def extract_phone(
    text: str,
    default_region: str | None = None,
) -> str | None:
    """
    Extract a valid international phone number.

    default_region:
        Optional ISO country code, such as 'FR' or 'IN'.

    Without a region, national-format numbers are not
    reliably interpretable. International +country-code
    numbers can still be detected.
    """

    try:

        for match in phonenumbers.PhoneNumberMatcher(
            text,
            default_region,
        ):

            phone_number = match.number

            if phonenumbers.is_valid_number(phone_number):

                return phonenumbers.format_number(
                    phone_number,
                    phonenumbers.PhoneNumberFormat.E164,
                )

    except phonenumbers.NumberParseException:
        return None

    return None


# ==========================================================
# SECTION 6: NAME EXTRACTION
# ==========================================================

def extract_name(text: str) -> str | None:
    """
    Detect a candidate name.

    Strategy:
    1. Prefer explicitly labelled names.
    2. Otherwise inspect the first few non-empty lines.
    3. Reject common resume headings and contact details.

    This is a conservative heuristic, not a guarantee
    of correct identity recognition.
    """

    labelled_match = NAME_PATTERN.search(text)

    if labelled_match:

        name = labelled_match.group(1).strip()

        if name:
            return name

    excluded_headings = {
        "resume",
        "curriculum vitae",
        "cv",
        "professional summary",
        "summary",
        "contact",
        "contact information",
        "work experience",
        "experience",
        "education",
        "skills",
    }

    for line in text.splitlines()[:8]:

        candidate = line.strip()

        if not candidate:
            continue

        if candidate.lower() in excluded_headings:
            continue

        # Do not treat email addresses as names.
        if EMAIL_PATTERN.search(candidate):
            continue

        # Do not treat URLs as names.
        if URL_PATTERN.search(candidate):
            continue

        # Do not treat phone numbers as names.
        if any(char.isdigit() for char in candidate):
            continue

        # A basic length check to avoid long paragraphs.
        if len(candidate) > 70:
            continue

        # Reject lines containing common section labels.
        if ":" in candidate:
            continue

        return candidate

    return None


# ==========================================================
# SECTION 7: LOCATION EXTRACTION
# ==========================================================

def extract_location(text: str) -> str | None:
    """
    Extract a location when it is explicitly labelled.

    We avoid guessing a location from arbitrary resume text.
    """

    match = LOCATION_PATTERN.search(text)

    if not match:
        return None

    location = match.group(1).strip()

    return location or None


# ==========================================================
# SECTION 8: URL EXTRACTION
# ==========================================================

def normalize_url(url: str) -> str:
    """
    Standardize a detected URL.

    Adds HTTPS when a scheme is missing.
    """

    url = url.strip().rstrip(".,;")

    if not url.lower().startswith(("http://", "https://")):
        url = "https://" + url

    return url


def extract_urls(text: str) -> list[str]:
    """
    Extract unique URLs while preserving their order.
    """

    matches = URL_PATTERN.findall(text)

    unique_urls = []
    seen = set()

    for match in matches:

        normalized = normalize_url(match)

        if normalized not in seen:

            seen.add(normalized)
            unique_urls.append(normalized)

    return unique_urls


# ==========================================================
# SECTION 9: CLASSIFY SOCIAL AND PORTFOLIO URLS
# ==========================================================

def extract_social_links(
    text: str,
) -> dict[str, str | None]:
    """
    Identify LinkedIn, GitHub and portfolio links.

    Portfolio is assigned only to a non-social website.
    """

    urls = extract_urls(text)

    linkedin_url = None
    github_url = None
    portfolio_url = None

    for url in urls:

        hostname = urlparse(url).hostname or ""
        hostname = hostname.lower().removeprefix("www.")

        if hostname == "linkedin.com":

            linkedin_url = linkedin_url or url

        elif hostname == "github.com":

            github_url = github_url or url

        elif not portfolio_url:

            portfolio_url = url

    return {
        "linkedin_url": linkedin_url,
        "github_url": github_url,
        "portfolio_url": portfolio_url,
    }


# ==========================================================
# SECTION 10: COMPLETE CONTACT EXTRACTION
# ==========================================================

def extract_contact_information(
    text: str,
    default_region: str | None = None,
) -> ContactInformation:
    """
    Extract all supported contact fields.

    Returns:
        A validated ContactInformation Pydantic model.

    Missing information is represented as None.
    """

    # Step 1: Clean the input text.
    cleaned_text = clean_contact_text(text)

    # Step 2: Extract social and portfolio links.
    social_links = extract_social_links(cleaned_text)

    # Step 3: Build the structured contact model.
    return ContactInformation(

        full_name=extract_name(cleaned_text),

        email=extract_email(cleaned_text),

        phone=extract_phone(
            cleaned_text,
            default_region=default_region,
        ),

        location=extract_location(cleaned_text),

        linkedin_url=social_links["linkedin_url"],

        github_url=social_links["github_url"],

        portfolio_url=social_links["portfolio_url"],
    )
