import os
import re
from typing import Optional

from pypdf import PdfReader
import docx

from app.logger import get_logger

logger = get_logger(__name__)

# A small, extendable list of common tech skills used for keyword matching.
KNOWN_SKILLS = [
    "python", "java", "c++", "c#", "javascript", "typescript", "sql", "nosql",
    "fastapi", "flask", "django", "react", "node.js", "angular", "vue",
    "machine learning", "deep learning", "nlp", "computer vision",
    "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy",
    "docker", "kubernetes", "aws", "azure", "gcp", "git", "linux",
    "postgresql", "mysql", "mongodb", "redis", "chromadb", "airflow",
    "rest api", "microservices", "html", "css", "excel", "power bi", "tableau",
]

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_REGEX = re.compile(
    r"(?<!\d)(\+?\d{1,3}[\s.-]?)?(\(?\d{2,4}\)?[\s.-]?){2,5}\d{2,4}(?!\d)"
)
EXPERIENCE_REGEX = re.compile(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years|yrs)", re.IGNORECASE)


class ResumeParsingError(Exception):
    """Raised when a resume file cannot be read or parsed."""


def extract_text(file_path: str) -> str:
    """Extracts raw text from a .pdf, .docx, or .txt resume file."""
    ext = os.path.splitext(file_path)[1].lower()

    try:
        if ext == ".pdf":
            reader = PdfReader(file_path)
            return "\n".join(page.extract_text() or "" for page in reader.pages)

        if ext == ".docx":
            document = docx.Document(file_path)
            paragraph_text = [p.text for p in document.paragraphs]

            table_text = []
            for table in document.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            table_text.append(cell.text)

            return "\n".join(paragraph_text + table_text)

        if ext == ".txt":
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()

        raise ResumeParsingError(f"Unsupported file type: {ext}")

    except ResumeParsingError:
        raise
    except Exception as exc:
        logger.error(f"Failed to extract text from {file_path}: {exc}")
        raise ResumeParsingError(f"Could not read file '{os.path.basename(file_path)}'") from exc


def extract_email(text: str) -> Optional[str]:
    match = EMAIL_REGEX.search(text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    match = PHONE_REGEX.search(text)
    return match.group(0).strip() if match else None


NON_NAME_KEYWORDS = {
    "resume", "curriculum vitae", "cv", "contact", "contact information",
    "profile", "summary", "objective", "address", "personal details",
}


def extract_name(text: str) -> Optional[str]:
    """
    Heuristic: the candidate's name is usually the first non-empty line
    that isn't an email/phone/header line and is reasonably short.
    """
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if EMAIL_REGEX.search(line) or PHONE_REGEX.search(line):
            continue
        # Safety net: phone numbers in formats the regex above might still
        # miss are almost always digit-heavy — skip any line with 3+ digits,
        # since real names essentially never contain that many.
        if sum(ch.isdigit() for ch in line) >= 3:
            continue
        if line.lower().strip(":") in NON_NAME_KEYWORDS:
            continue
        if 2 <= len(line.split()) <= 5 and len(line) < 60:
            return line
    return None


def extract_skills(text: str) -> str:
    text_lower = text.lower()
    found = [skill for skill in KNOWN_SKILLS if skill in text_lower]
    return ", ".join(found)


def extract_experience_years(text: str) -> Optional[float]:
    match = EXPERIENCE_REGEX.search(text)
    return float(match.group(1)) if match else None


def parse_resume(file_path: str) -> dict:
    """
    Full parsing pipeline for one resume file.
    Returns a dict ready to be stored as a Candidate row.
    """
    text = extract_text(file_path)

    if not text.strip():
        raise ResumeParsingError("Resume file appears to be empty or unreadable")

    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text),
        "experience_years": extract_experience_years(text),
        "resume_text": text,
    }
