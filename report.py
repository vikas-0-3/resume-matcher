# report.py

import html


def generate_report(candidates, job_description, output_file="report.html"):
    """
    Generate a polished HTML report from the ranked candidates.
    """

    candidate_cards = []

    for index, candidate in enumerate(candidates, start=1):
        name = html.escape(candidate.get("name") or "Unknown Candidate")
        email = html.escape(candidate.get("email") or "Not available")
        phone = html.escape(candidate.get("phone") or "Not available")
        rating = float(candidate.get("rating") or 0)
        skill_score = float(candidate.get("skill_score") or 0)
        text_similarity = float(candidate.get("text_similarity") or 0)
        reason = html.escape(candidate.get("reason") or "No reason available.")
        file_name = html.escape(candidate.get("file_name") or "Unknown file")

        matched_skills = candidate.get("matched_skills") or []

        skill_badges = "".join(
            f'<span class="skill">{html.escape(str(skill))}</span>'
            for skill in matched_skills
        )

        if rating >= 8:
            rating_class = "excellent"
            rating_label = "Excellent Match"
        elif rating >= 6:
            rating_class = "good"
            rating_label = "Good Match"
        else:
            rating_class = "moderate"
            rating_label = "Moderate Match"

        candidate_cards.append(f"""
        <article class="candidate-card">
            <div class="rank">#{index}</div>

            <div class="candidate-main">
                <div class="candidate-header">
                    <div>
                        <h2>{name}</h2>
                        <div class="file-name">📄 {file_name}</div>
                    </div>

                    <div class="rating-box {rating_class}">
                        <div class="rating">{rating:.1f}<span>/10</span></div>
                        <div class="rating-label">{rating_label}</div>
                    </div>
                </div>

                <div class="contact-row">
                    <span>✉ {email}</span>
                    <span>☎ {phone}</span>
                </div>

                <div class="section">
                    <div class="section-title">Match Overview</div>

                    <div class="metrics">
                        <div class="metric">
                            <div class="metric-top">
                                <span>Skill Match</span>
                                <strong>{skill_score:.0f}%</strong>
                            </div>
                            <div class="progress">
                                <div style="width:{min(skill_score, 100):.0f}%"></div>
                            </div>
                        </div>

                        <div class="metric">
                            <div class="metric-top">
                                <span>Profile Similarity</span>
                                <strong>{text_similarity:.0f}%</strong>
                            </div>
                            <div class="progress">
                                <div style="width:{min(text_similarity, 100):.0f}%"></div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="section">
                    <div class="section-title">Matched Skills</div>
                    <div class="skills">
                        {skill_badges if skill_badges else '<span class="muted">No matched skills detected</span>'}
                    </div>
                </div>

                <div class="section reason-section">
                    <div class="section-title">Why this candidate?</div>
                    <p>{reason}</p>
                </div>
            </div>
        </article>
        """)

    candidates_html = "\n".join(candidate_cards)

    safe_jd = html.escape(job_description.strip())

    total = len(candidates)

    avg_rating = (
        sum(float(c.get("rating") or 0) for c in candidates) / total
        if total else 0
    )

    top_rating = (
        max(float(c.get("rating") or 0) for c in candidates)
        if candidates else 0
    )

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Resume Matcher — Candidate Report</title>

<style>
    * {{
        box-sizing: border-box;
    }}

    body {{
        margin: 0;
        font-family: Inter, ui-sans-serif, system-ui, -apple-system,
                     BlinkMacSystemFont, "Segoe UI", sans-serif;
        background: #f4f7fb;
        color: #172033;
    }}

    .container {{
        width: min(1180px, calc(100% - 40px));
        margin: 0 auto;
    }}

    .hero {{
        background: linear-gradient(135deg, #101827 0%, #1c2942 100%);
        color: white;
        padding: 42px 0 34px;
    }}

    .hero-content {{
        display: flex;
        justify-content: space-between;
        gap: 30px;
        align-items: flex-end;
    }}

    .eyebrow {{
        color: #8fb7ff;
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 1.6px;
        text-transform: uppercase;
        margin-bottom: 10px;
    }}

    h1 {{
        margin: 0;
        font-size: clamp(30px, 5vw, 46px);
        letter-spacing: -1.5px;
    }}

    .subtitle {{
        margin: 12px 0 0;
        color: #b9c5d8;
        max-width: 700px;
        line-height: 1.6;
    }}

    .summary-stats {{
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
    }}

    .stat {{
        min-width: 120px;
        background: rgba(255,255,255,.08);
        border: 1px solid rgba(255,255,255,.12);
        border-radius: 16px;
        padding: 16px;
    }}

    .stat-value {{
        font-size: 26px;
        font-weight: 800;
    }}

    .stat-label {{
        color: #aebbd0;
        font-size: 12px;
        margin-top: 3px;
    }}

    .content {{
        padding: 28px 0 60px;
    }}

    .jd-card {{
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 20px;
        padding: 24px;
        box-shadow: 0 10px 35px rgba(15, 23, 42, .05);
        margin-bottom: 24px;
    }}

    .section-title {{
        font-size: 13px;
        font-weight: 800;
        letter-spacing: .7px;
        text-transform: uppercase;
        color: #667085;
        margin-bottom: 12px;
    }}

    .jd {{
        margin: 0;
        white-space: pre-wrap;
        color: #344054;
        line-height: 1.65;
        max-height: 190px;
        overflow-y: auto;
    }}

    .results-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin: 28px 0 14px;
    }}

    .results-header h2 {{
        margin: 0;
        font-size: 22px;
    }}

    .candidate-card {{
        position: relative;
        display: flex;
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 22px;
        margin-bottom: 18px;
        overflow: hidden;
        box-shadow: 0 8px 30px rgba(15, 23, 42, .05);
        transition: transform .18s ease, box-shadow .18s ease;
    }}

    .candidate-card:hover {{
        transform: translateY(-2px);
        box-shadow: 0 14px 40px rgba(15, 23, 42, .09);
    }}

    .rank {{
        width: 70px;
        flex: 0 0 70px;
        display: flex;
        justify-content: center;
        align-items: flex-start;
        padding-top: 28px;
        background: #f8fafc;
        color: #475467;
        font-size: 20px;
        font-weight: 900;
        border-right: 1px solid #e9eef5;
    }}

    .candidate-main {{
        width: 100%;
        padding: 24px 26px 26px;
    }}

    .candidate-header {{
        display: flex;
        justify-content: space-between;
        gap: 20px;
        align-items: flex-start;
    }}

    .candidate-header h2 {{
        margin: 0 0 5px;
        font-size: 24px;
        letter-spacing: -.5px;
    }}

    .file-name {{
        color: #667085;
        font-size: 13px;
    }}

    .rating-box {{
        min-width: 130px;
        text-align: center;
        border-radius: 16px;
        padding: 11px 14px;
    }}

    .rating-box.excellent {{
        background: #ecfdf3;
        color: #027a48;
    }}

    .rating-box.good {{
        background: #eff8ff;
        color: #175cd3;
    }}

    .rating-box.moderate {{
        background: #fffaeb;
        color: #b54708;
    }}

    .rating {{
        font-size: 29px;
        font-weight: 900;
        line-height: 1;
    }}

    .rating span {{
        font-size: 13px;
        font-weight: 600;
        opacity: .7;
    }}

    .rating-label {{
        margin-top: 5px;
        font-size: 11px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: .5px;
    }}

    .contact-row {{
        display: flex;
        flex-wrap: wrap;
        gap: 18px;
        margin-top: 16px;
        color: #475467;
        font-size: 14px;
    }}

    .section {{
        margin-top: 22px;
    }}

    .metrics {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 18px;
    }}

    .metric {{
        background: #f8fafc;
        border-radius: 14px;
        padding: 14px;
    }}

    .metric-top {{
        display: flex;
        justify-content: space-between;
        font-size: 13px;
        color: #475467;
        margin-bottom: 9px;
    }}

    .metric-top strong {{
        color: #172033;
    }}

    .progress {{
        height: 8px;
        background: #e7edf4;
        border-radius: 999px;
        overflow: hidden;
    }}

    .progress div {{
        height: 100%;
        background: #3767e8;
        border-radius: inherit;
    }}

    .skills {{
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
    }}

    .skill {{
        background: #eef4ff;
        color: #3157b7;
        border: 1px solid #dbe7ff;
        padding: 7px 11px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 750;
    }}

    .reason-section {{
        background: #f8fafc;
        border-radius: 15px;
        padding: 16px;
    }}

    .reason-section p {{
        margin: 0;
        color: #344054;
        line-height: 1.6;
        font-size: 14px;
    }}

    .muted {{
        color: #98a2b3;
        font-size: 13px;
    }}

    .footer {{
        color: #98a2b3;
        font-size: 12px;
        text-align: center;
        padding: 18px 0 30px;
    }}

    @media (max-width: 760px) {{
        .container {{
            width: min(100% - 24px, 1180px);
        }}

        .hero-content {{
            flex-direction: column;
            align-items: flex-start;
        }}

        .candidate-card {{
            flex-direction: column;
        }}

        .rank {{
            width: 100%;
            height: 42px;
            padding: 0;
            align-items: center;
            justify-content: flex-start;
            padding-left: 20px;
            border-right: 0;
            border-bottom: 1px solid #e9eef5;
        }}

        .candidate-header {{
            flex-direction: column;
        }}

        .rating-box {{
            width: 100%;
        }}

        .metrics {{
            grid-template-columns: 1fr;
        }}
    }}

    @media print {{
        body {{
            background: white;
        }}

        .hero {{
            background: #101827;
            -webkit-print-color-adjust: exact;
            print-color-adjust: exact;
        }}

        .candidate-card {{
            break-inside: avoid;
            box-shadow: none;
        }}

        .jd-card {{
            box-shadow: none;
        }}
    }}
</style>
</head>

<body>

<header class="hero">
    <div class="container hero-content">
        <div>
            <div class="eyebrow">AI Resume Matcher</div>
            <h1>Top Candidate Report</h1>
            <p class="subtitle">
                Ranked candidates based on skills and profile similarity
                against the supplied job description.
            </p>
        </div>

        <div class="summary-stats">
            <div class="stat">
                <div class="stat-value">{total}</div>
                <div class="stat-label">Candidates shown</div>
            </div>

            <div class="stat">
                <div class="stat-value">{top_rating:.1f}</div>
                <div class="stat-label">Top rating</div>
            </div>

            <div class="stat">
                <div class="stat-value">{avg_rating:.1f}</div>
                <div class="stat-label">Average rating</div>
            </div>
        </div>
    </div>
</header>

<main class="content">
    <div class="container">

        <section class="jd-card">
            <div class="section-title">Job Description</div>
            <p class="jd">{safe_jd}</p>
        </section>

        <div class="results-header">
            <h2>Top {total} Candidates</h2>
        </div>

        {candidates_html}

        <div class="footer">
            Generated by Resume Matcher
        </div>
    </div>
</main>

</body>
</html>
"""

    with open(output_file, "w", encoding="utf-8") as file:
        file.write(html_content)

    print(f"Report generated: {output_file}")
