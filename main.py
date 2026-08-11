import json
from pathlib import Path
from extractor import extract_resume_details
from matcher import find_top_candidates
from report import generate_report


RESUME_FOLDER = "Assets"
OUTPUT_FILE = "resumes.json"


def process_resumes():

    resume_folder = Path(RESUME_FOLDER)

    results = []

    supported_extensions = {".pdf", ".docx"}

    for file_path in resume_folder.iterdir():

        # Skip unsupported files
        if file_path.suffix.lower() not in supported_extensions:
            continue

        print(f"Processing: {file_path.name}")

        try:
            details = extract_resume_details(file_path)

            details["file_name"] = file_path.name

            results.append(details)

        except Exception as e:

            print(f"Error processing {file_path.name}: {e}")


    # Save everything to JSON
    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print()
    print(f"Processed {len(results)} resumes.")
    print(f"Saved data to: {OUTPUT_FILE}")


# if __name__ == "__main__":
#     process_resumes()



if __name__ == "__main__":

    process_resumes()

    job_description = """
    We are looking for a Full Stack Developer
    with 4+ years of experience.

    The candidate should have strong experience
    with React, Node.js, JavaScript, TypeScript,
    MongoDB and AWS.

    Experience building REST APIs and enterprise
    web applications is required.
    """

    top_candidates = find_top_candidates(
        job_description,
        top_n=10
    )

    generate_report(
        top_candidates,
        job_description,
        "report.html"
    )