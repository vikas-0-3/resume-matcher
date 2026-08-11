import json
import re

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from extractor import SKILLS


RESUME_JSON = "resumes.json"


def load_resumes():
    """
    Load all candidate data from resumes.json.
    """

    with open(
        RESUME_JSON,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def extract_jd_skills(job_description):
    """
    Find known skills from the job description.
    """

    jd_lower = job_description.lower()

    found_skills = []

    for skill in SKILLS:

        pattern = r"\b" + re.escape(skill.lower()) + r"\b"

        if re.search(pattern, jd_lower):
            found_skills.append(skill)

    return sorted(set(found_skills))


def calculate_skill_score(
    candidate_skills,
    required_skills
):
    """
    Calculate skill match percentage.
    """

    if not required_skills:
        return 0

    candidate_skills = {
        skill.lower()
        for skill in candidate_skills
    }

    required_skills = {
        skill.lower()
        for skill in required_skills
    }

    matched = candidate_skills.intersection(
        required_skills
    )

    score = (
        len(matched) /
        len(required_skills)
    )

    return score, matched


def calculate_text_similarity(
    job_description,
    candidate_text
):
    """
    Calculate TF-IDF cosine similarity
    between JD and candidate text.
    """

    if not candidate_text.strip():
        return 0

    documents = [
        job_description,
        candidate_text
    ]

    vectorizer = TfidfVectorizer(
        stop_words="english"
    )

    try:

        vectors = vectorizer.fit_transform(
            documents
        )

        similarity = cosine_similarity(
            vectors[0:1],
            vectors[1:2]
        )[0][0]

        return similarity

    except ValueError:
        return 0


def create_reason(
    matched_skills,
    required_skills,
    skill_score,
    summary_score
):
    """
    Generate a human-readable reason
    for the candidate's ranking.
    """

    reasons = []

    # Skills
    if matched_skills:

        skills = ", ".join(
            sorted(matched_skills)
        )

        reasons.append(
            f"Matched skills: {skills}"
        )

    # Skill percentage
    if required_skills:

        percentage = round(
            skill_score * 100
        )

        reasons.append(
            f"Skill match: {percentage}%"
        )

    # Summary similarity
    summary_percentage = round(
        summary_score * 100
    )

    if summary_percentage >= 50:

        reasons.append(
            f"Strong profile similarity ({summary_percentage}%)"
        )

    elif summary_percentage >= 25:

        reasons.append(
            f"Moderate profile similarity ({summary_percentage}%)"
        )

    return ". ".join(reasons)


def calculate_candidate_score(
    job_description,
    candidate,
    required_skills
):
    """
    Calculate the overall candidate score.
    """

    candidate_skills = candidate.get(
        "skills",
        []
    )

    # -----------------------------------
    # Skill score
    # -----------------------------------

    skill_score, matched_skills = (
        calculate_skill_score(
            candidate_skills,
            required_skills
        )
    )

    # -----------------------------------
    # Candidate text
    # -----------------------------------

    summary = candidate.get(
        "summary",
        ""
    ) or ""

    raw_text = candidate.get(
        "raw_text",
        ""
    ) or ""

    # Use summary + resume text
    candidate_text = (
        summary + "\n" + raw_text
    )

    # -----------------------------------
    # Text similarity
    # -----------------------------------

    text_score = calculate_text_similarity(
        job_description,
        candidate_text
    )

    # -----------------------------------
    # Final score
    #
    # Skills      = 50%
    # Text        = 50%
    # -----------------------------------

    final_score = (
        skill_score * 0.50 +
        text_score * 0.50
    )

    # Convert to 0-10
    rating = round(
        final_score * 10,
        2
    )

    reason = create_reason(
        matched_skills,
        required_skills,
        skill_score,
        text_score
    )

    return {
        "name": candidate.get(
            "name"
        ),

        "email": candidate.get(
            "email"
        ),

        "phone": candidate.get(
            "phone"
        ),

        "rating": rating,

        "skill_score": round(
            skill_score * 100,
            2
        ),

        "text_similarity": round(
            text_score * 100,
            2
        ),

        "matched_skills": sorted(
            matched_skills
        ),

        "reason": reason,

        "file_name": candidate.get(
            "file_name"
        )
    }


def find_top_candidates(
    job_description,
    top_n=10
):
    """
    Find top candidates for a job description.
    """

    resumes = load_resumes()

    # Extract skills from JD
    required_skills = extract_jd_skills(
        job_description
    )

    print()
    print("Job skills detected:")
    print(required_skills)

    results = []

    for candidate in resumes:

        result = calculate_candidate_score(
            job_description,
            candidate,
            required_skills
        )

        results.append(result)

    # Highest rating first
    results.sort(
        key=lambda x: x["rating"],
        reverse=True
    )

    return results[:top_n]


