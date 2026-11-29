
import pytest

from frontend.components.job_description import (
    validate_job_description,
    MIN_DESCRIPTION_LENGTH,
    MAX_DESCRIPTION_LENGTH,
)


def test_valid_job_description():
    description = (
        "We are looking for a Python developer "
        "with experience in SQL and data engineering."
    )

    valid, message = validate_job_description(description)

    assert valid is True
    assert message == ""


def test_empty_job_description():
    valid, message = validate_job_description("")

    assert valid is False
    assert "enter a job description" in message.lower()


def test_whitespace_job_description():
    valid, message = validate_job_description("     ")

    assert valid is False


def test_short_job_description():
    valid, message = validate_job_description("Python developer")

    assert valid is False
    assert str(MIN_DESCRIPTION_LENGTH) in message


def test_maximum_length_exceeded():
    description = "A" * (MAX_DESCRIPTION_LENGTH + 1)

    valid, message = validate_job_description(description)

    assert valid is False
    assert "exceed" in message.lower()


def test_description_at_minimum_length():
    description = "A" * MIN_DESCRIPTION_LENGTH

    valid, message = validate_job_description(description)

    assert valid is True


def test_description_at_maximum_length():
    description = "A" * MAX_DESCRIPTION_LENGTH

    valid, message = validate_job_description(description)

    assert valid is True


def test_non_string_description():
    valid, message = validate_job_description(None)

    assert valid is False
    assert "text" in message.lower()
