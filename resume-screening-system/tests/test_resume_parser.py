from app.services.resume_parser import (
    extract_email,
    extract_phone,
    extract_name,
    extract_skills,
    extract_experience_years,
)

SAMPLE_RESUME = """John Smith
john.smith@example.com
+1-555-123-4567

Summary
Software engineer with 5 years of experience in Python, FastAPI, and SQL.
Worked with Docker and AWS in production environments.
"""


def test_extract_email():
    assert extract_email(SAMPLE_RESUME) == "john.smith@example.com"


def test_extract_phone():
    phone = extract_phone(SAMPLE_RESUME)
    assert phone is not None
    assert "555" in phone


def test_extract_name():
    assert extract_name(SAMPLE_RESUME) == "John Smith"


def test_extract_skills():
    skills = extract_skills(SAMPLE_RESUME)
    assert "python" in skills
    assert "fastapi" in skills
    assert "sql" in skills
    assert "docker" in skills
    assert "aws" in skills


def test_extract_experience_years():
    assert extract_experience_years(SAMPLE_RESUME) == 5.0


def test_extract_email_returns_none_when_missing():
    assert extract_email("No contact info here") is None


def test_extract_phone_handles_international_format():
    # Regression test: this exact format was previously being missed by the
    # phone regex, which caused the phone number to be mistaken for the name.
    resume = "+65 9144 0725\nGuru Prasad\nguru@example.com\n25 years of experience"
    assert extract_phone(resume) == "+65 9144 0725"


def test_extract_name_skips_unrecognized_phone_format():
    resume = "+65 9144 0725\nGuru Prasad\nguru@example.com\n25 years of experience"
    assert extract_name(resume) == "Guru Prasad"


def test_extract_name_skips_resume_header():
    resume = "RESUME\nJane Doe\njane@example.com"
    assert extract_name(resume) == "Jane Doe"
