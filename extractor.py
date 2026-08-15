import re
from pathlib import Path
from pypdf import PdfReader
from docx import Document
import spacy

from constants import SKILLS, SUMMARY_HEADINGS
from helper import extract_skills_section, is_section_heading, is_valid_name, normalize_email_text, normalize_heading

nlp = spacy.load("en_core_web_sm")

def extract_pdf(file_path):
    """Extract text from a PDF file."""

    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


def extract_docx(file_path):
    """Extract text from a DOCX file."""

    document = Document(file_path)

    text = []

    # Extract normal paragraphs
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text.append(paragraph.text)

    # Extract tables as well
    for table in document.tables:
        for row in table.rows:
            row_text = []

            for cell in row.cells:
                if cell.text.strip():
                    row_text.append(cell.text.strip())

            if row_text:
                text.append(" | ".join(row_text))

    return "\n".join(text)


def extract_text(file_path):
    """Extract text based on file extension."""

    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        return extract_pdf(file_path)

    elif extension == ".docx":
        return extract_docx(file_path)

    else:
        raise ValueError(f"Unsupported file type: {extension}")


def extract_email(text):

    text = normalize_email_text(text)

    pattern = r"""
        \b
        [A-Za-z0-9._%+-]+
        @
        [A-Za-z0-9.-]+
        \.
        [A-Za-z]{2,}
        \b
    """

    matches = re.findall(
        pattern,
        text,
        re.VERBOSE
    )

    if matches:
        return matches[0]

    return None


def extract_phone(text):

    phone_labels = [
        "phone",
        "mobile",
        "contact",
        "telephone",
        "tel",
        "mob"
    ]

    # First look near phone-related words

    for label in phone_labels:

        pattern = rf"""
            {label}
            [\s:.-]*
            (
                \+?\d[\d\s().-]{{8,}}
            )
        """

        match = re.search(
            pattern,
            text,
            re.IGNORECASE | re.VERBOSE
        )

        if match:

            number = match.group(1)

            digits = re.sub(
                r"\D",
                "",
                number
            )

            if len(digits) >= 10:

                return number.strip()

    # Fallback: search entire document

    patterns = [
        r"\+91[\s-]?[6-9]\d{4}[\s-]?\d{5}",
        r"\b[6-9]\d{4}[\s-]\d{5}\b",
        r"\b[6-9]\d{9}\b"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text
        )

        if match:
            return match.group(0)

    return None


def extract_name(text):

    text_to_process = text[:1000]

    doc = nlp(text_to_process)

    for entity in doc.ents:

        # Only PERSON entities
        if entity.label_ != "PERSON":
            continue

        name = entity.text.strip()

        # Validate the detected name
        if is_valid_name(name):
            return name

    return None


def extract_summary(text):
    """
    Extract profile/professional summary from resume.
    """

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    summary_start = None

    # Find summary heading
    for i, line in enumerate(lines):

        normalized = normalize_heading(line)

        if normalized in SUMMARY_HEADINGS:
            summary_start = i + 1
            break

    if summary_start is None:
        return None

    summary_lines = []

    # Read until next section heading
    for line in lines[summary_start:]:

        if is_section_heading(line):
            break

        summary_lines.append(line)

    summary = " ".join(summary_lines)

    return summary.strip() if summary else None


def extract_skills(text):

    skills_text = extract_skills_section(text)

    if not skills_text:
        return []

    text_lower = skills_text.lower()

    found_skills = []

    for skill in SKILLS:

        pattern = r"\b" + re.escape(skill) + r"\b"

        if re.search(pattern, text_lower):
            found_skills.append(skill)

    return sorted(set(found_skills))

def extract_resume_details(file_path):
    """Extract all available resume details."""

    text = extract_text(file_path)

    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "summary": extract_summary(text),
        "skills": extract_skills(text),
        # "raw_text": text
    }