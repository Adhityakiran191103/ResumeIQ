
"""
ResumeIQ - CONTACT EXTRACTION TESTS

File: tests/test_contact_extractor.py
"""

from resume_analysis.contact_extractor import (
    extract_email,
    extract_phone,
    extract_name,
    extract_location,
    extract_urls,
    extract_social_links,
    extract_contact_information,
)


# ----------------------------------------------------------
# TEST 1: Extract a valid email
# ----------------------------------------------------------

def test_extract_email():

    text = "Contact: adhitya@example.com"

    assert extract_email(text) == "adhitya@example.com"


# ----------------------------------------------------------
# TEST 2: Normalize email case
# ----------------------------------------------------------

def test_extract_email_lowercase():

    text = "ADHITYA@EXAMPLE.COM"

    assert extract_email(text) == "adhitya@example.com"


# ----------------------------------------------------------
# TEST 3: Missing email
# ----------------------------------------------------------

def test_missing_email():

    assert extract_email("No email provided") is None


# ----------------------------------------------------------
# TEST 4: Extract French international phone
# ----------------------------------------------------------

def test_extract_french_phone():

    text = "Phone: +33 6 12 34 56 78"

    assert extract_phone(text) == "+33612345678"


# ----------------------------------------------------------
# TEST 5: Extract Indian international phone
# ----------------------------------------------------------

def test_extract_indian_phone():

    text = "Phone: +91 98765 43210"

    assert extract_phone(text) == "+919876543210"


# ----------------------------------------------------------
# TEST 6: Extract national phone with region
# ----------------------------------------------------------

def test_extract_phone_with_default_region():

    text = "Phone: 06 12 34 56 78"

    assert extract_phone(
        text,
        default_region="FR",
    ) == "+33612345678"


# ----------------------------------------------------------
# TEST 7: Missing phone
# ----------------------------------------------------------

def test_missing_phone():

    assert extract_phone("No phone provided") is None


# ----------------------------------------------------------
# TEST 8: Explicit candidate name
# ----------------------------------------------------------

def test_extract_labelled_name():

    text = "Full Name: Adhitya Kiran"

    assert extract_name(text) == "Adhitya Kiran"


# ----------------------------------------------------------
# TEST 9: Name from first resume line
# ----------------------------------------------------------

def test_extract_name_from_first_line():

    text = """
    Adhitya Kiran
    Data Engineer
    Email: adhitya@example.com
    """

    assert extract_name(text) == "Adhitya Kiran"


# ----------------------------------------------------------
# TEST 10: Avoid treating resume heading as name
# ----------------------------------------------------------

def test_skip_resume_heading():

    text = """
    Resume
    Adhitya Kiran
    Email: adhitya@example.com
    """

    assert extract_name(text) == "Adhitya Kiran"


# ----------------------------------------------------------
# TEST 11: Extract labelled location
# ----------------------------------------------------------

def test_extract_location():

    text = "Location: Paris, France"

    assert extract_location(text) == "Paris, France"


# ----------------------------------------------------------
# TEST 12: Missing location
# ----------------------------------------------------------

def test_missing_location():

    assert extract_location("No location") is None


# ----------------------------------------------------------
# TEST 13: Extract website URLs
# ----------------------------------------------------------

def test_extract_urls():

    text = """
    LinkedIn: linkedin.com/in/example
    GitHub: https://github.com/example
    """

    urls = extract_urls(text)

    assert "https://linkedin.com/in/example" in urls
    assert "https://github.com/example" in urls


# ----------------------------------------------------------
# TEST 14: Extract social links
# ----------------------------------------------------------

def test_extract_social_links():

    text = """
    LinkedIn: linkedin.com/in/example
    GitHub: github.com/example
    Portfolio: example.dev
    """

    result = extract_social_links(text)

    assert result["linkedin_url"] == (
        "https://linkedin.com/in/example"
    )

    assert result["github_url"] == (
        "https://github.com/example"
    )

    assert result["portfolio_url"] == (
        "https://example.dev"
    )


# ----------------------------------------------------------
# TEST 15: Complete contact extraction
# ----------------------------------------------------------

def test_complete_contact_extraction():

    text = """
    Adhitya Kiran
    Data Engineer

    Email: adhitya@example.com
    Phone: +33 6 12 34 56 78
    Location: Paris, France

    LinkedIn: linkedin.com/in/example
    GitHub: github.com/example
    Portfolio: example.dev
    """

    contact = extract_contact_information(text)

    assert contact.full_name == "Adhitya Kiran"
    assert contact.email == "adhitya@example.com"
    assert contact.phone == "+33612345678"
    assert contact.location == "Paris, France"

    assert contact.linkedin_url is not None
    assert contact.github_url is not None
    assert contact.portfolio_url is not None


# ----------------------------------------------------------
# TEST 16: Empty input
# ----------------------------------------------------------

def test_empty_input():

    contact = extract_contact_information("")

    assert contact.full_name is None
    assert contact.email is None
    assert contact.phone is None
    assert contact.location is None


# ----------------------------------------------------------
# TEST 17: Non-string input
# ----------------------------------------------------------

def test_non_string_input():

    contact = extract_contact_information(None)

    assert contact.full_name is None
    assert contact.email is None


# ----------------------------------------------------------
# TEST 18: Duplicate URLs are removed
# ----------------------------------------------------------

def test_duplicate_urls():

    text = """
    https://github.com/example
    https://github.com/example
    """

    urls = extract_urls(text)

    assert len(urls) == 1
