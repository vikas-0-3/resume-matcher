import re

from constants import INVALID_NAME_WORDS, SECTION_HEADINGS, SKILL_HEADINGS


def is_valid_name(name):

    name = name.strip()

    if not name:
        return False


    if not re.fullmatch(
        r"[A-Za-z]+(?:[\s'-][A-Za-z]+)*",
        name
    ):
        return False

    if any(char.isdigit() for char in name):
        return False

    words = name.split()


    if len(words) < 2 or len(words) > 3:
        return False

    for word in words:

        if len(word) < 2:
            return False

        if len(word) > 20:
            return False

    for word in words:

        if word.lower() in INVALID_NAME_WORDS:
            return False

    if name.lower() in INVALID_NAME_WORDS:
        return False

    return True



def normalize_email_text(text):

    text = text.replace("[at]", "@")
    text = text.replace("(at)", "@")
    text = text.replace(" at ", "@")

    text = text.replace("[dot]", ".")
    text = text.replace("(dot)", ".")
    text = text.replace(" dot ", ".")

    return text


def normalize_heading(text):
   
    text = text.strip().lower()
    text = re.sub(r"[:\-|]+$", "", text)

    text = re.sub(r"\s+", " ", text)

    return text

def is_section_heading(line):

    normalized = normalize_heading(line)

    return normalized in SECTION_HEADINGS

def extract_skills_section(text):
    """
    Extract the text belonging to the skills section.
    """

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    skills_start = None

    for i, line in enumerate(lines):

        normalized = normalize_heading(line)

        if normalized in SKILL_HEADINGS:
            skills_start = i + 1
            break

    if skills_start is None:
        return None

    skills_lines = []

    for line in lines[skills_start:]:

        if is_section_heading(line):
            break

        skills_lines.append(line)

    return "\n".join(skills_lines)