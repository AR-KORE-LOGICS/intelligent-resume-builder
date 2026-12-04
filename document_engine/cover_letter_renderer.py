from datetime import date
from html import escape
from intelligence_engine.resume_matcher import ResumeMatcher

COVER_LETTER_TEMPLATES = [
    {
        "slug": "fresher",
        "name": "Fresher Application",
        "description": "Highlights academic foundation, projects, and eagerness to contribute.",
    },
    {
        "slug": "internship",
        "name": "Internship Application",
        "description": "Tailored for students and recent graduates seeking hands-on industry experience.",
    },
    {
        "slug": "experienced",
        "name": "Experienced Professional",
        "description": "Emphasizes proven track record, leadership, and domain expertise.",
    },
    {
        "slug": "technical",
        "name": "Technical Position",
        "description": "Focuses on engineering stack, system design, and technical problem-solving.",
    },
    {
        "slug": "corporate",
        "name": "Corporate Position",
        "description": "Formal business tone suited for enterprise, consulting, and corporate roles.",
    },
    {
        "slug": "academic",
        "name": "Academic Position",
        "description": "Scholarly tone highlighting research, publications, and academic background.",
    },
    {
        "slug": "general",
        "name": "General Application",
        "description": "Versatile, well-balanced cover letter structure for any role.",
    },
]


def generate_cover_letter_draft(
    resume_data: dict | None,
    job_title: str,
    company_name: str,
    job_description: str = "",
    template_slug: str = "general",
    tone: str = "professional",
    motivation: str = "",
    recipient_name: str = "Hiring Manager",
) -> list[str]:
    """
    Deterministically generate structured cover letter paragraphs using only
    user-provided resume facts and job details. Never fabricates experience.
    """
    job_title = (job_title or "the open position").strip()
    company_name = (company_name or "your organization").strip()
    pi = (resume_data or {}).get("personal_info") or {}
    headline = pi.get("headline") or ""

    matched_skills = []
    relevant_exp = []
    relevant_proj = []

    if resume_data:
        matcher = ResumeMatcher()
        if job_description and job_description.strip():
            m = matcher.match(resume_data, job_description)
            matched_skills = m.get("matching_skills", [])[:6]
            relevant_exp = m.get("relevant_experience", [])[:2]
            relevant_proj = m.get("relevant_projects", [])[:2]
        else:
            matched_skills = matcher.extractor.extract_resume_skills(resume_data)[:6]
            for s in resume_data.get("sections", []):
                if s.get("section_type") in ("experience", "internships") and not relevant_exp:
                    for item in (s.get("content") or [])[:2]:
                        if isinstance(item, dict):
                            relevant_exp.append({
                                "title": item.get("title") or item.get("role") or "",
                                "subtitle": item.get("company") or item.get("organization") or "",
                            })
                if s.get("section_type") == "projects" and not relevant_proj:
                    for item in (s.get("content") or [])[:2]:
                        if isinstance(item, dict):
                            relevant_proj.append({
                                "title": item.get("title") or item.get("name") or "",
                                "subtitle": item.get("tech_stack") or "",
                            })

    # Opening paragraph
    if tone == "concise":
        p1 = f"I am writing to apply for the {job_title} position at {company_name}."
    elif tone == "enthusiastic":
        p1 = (
            f"I am excited to submit my application for the {job_title} role at {company_name}. "
            f"With my background{f' as a {headline}' if headline else ''}, I am eager to bring my skills and dedication to your team."
        )
    else:
        p1 = (
            f"Please accept this letter as an application for the {job_title} position at {company_name}. "
            f"My background{f' in {headline}' if headline else ''} aligns closely with the responsibilities of this role."
        )

    # Body paragraph 1: Experience / Projects / Education
    body_parts = []
    if template_slug in ("fresher", "internship") and relevant_proj:
        proj_names = ", ".join(p["title"] for p in relevant_proj if p.get("title"))
        if proj_names:
            body_parts.append(
                f"Through my academic and hands-on work—including {proj_names}—I have developed practical experience "
                f"in applying structured problem-solving to real deliverables."
            )
    elif relevant_exp:
        exp_desc = "; ".join(
            f"{e['title']} at {e['subtitle']}" if e.get("subtitle") else e["title"]
            for e in relevant_exp if e.get("title")
        )
        if exp_desc:
            body_parts.append(
                f"In my previous roles ({exp_desc}), I contributed to delivering reliable outcomes, "
                f"collaborating across teams, and maintaining high standards of execution."
            )

    if matched_skills:
        skills_str = ", ".join(matched_skills)
        body_parts.append(
            f"My core competencies include {skills_str}, which directly support the technical and operational needs of the {job_title} role."
        )

    if not body_parts:
        body_parts.append(
            f"I bring a strong foundation of relevant skills, adaptability, and a commitment to delivering "
            f"dependable work in support of {company_name}'s objectives."
        )

    p2 = " ".join(body_parts)

    # Motivation / Alignment paragraph
    if motivation and motivation.strip():
        p3 = motivation.strip()
    elif template_slug == "academic":
        p3 = (
            f"I am particularly drawn to {company_name} for its commitment to rigorous inquiry and excellence. "
            f"I look forward to contributing to your ongoing initiatives and collaborating with your team."
        )
    else:
        p3 = (
            f"I admire {company_name}'s focus on quality and innovation, and I welcome the opportunity "
            f"to contribute my skills to your team's continued success."
        )

    # Closing paragraph
    p4 = (
        f"Thank you for your time and consideration. I would welcome the opportunity to discuss how my "
        f"background and skills can add value to {company_name}."
    )

    return [p1, p2, p3, p4]


def render_cover_letter_html(cl_data: dict) -> str:
    sender = cl_data.get("sender_info") or {}
    style = cl_data.get("style_settings") or {}
    font = style.get("font_family") or "Georgia"
    font_size = float(style.get("font_size") or 11)
    primary = style.get("primary_color") or "#1e3a5f"
    accent = style.get("accent_color") or "#2563eb"

    name = escape(sender.get("full_name") or "Your Name")
    contacts = " &bull; ".join(
        escape(str(sender.get(k))) for k in ("email", "phone", "location") if sender.get(k)
    )
    recipient = escape(cl_data.get("recipient_name") or "Hiring Manager")
    recipient_title = escape(cl_data.get("recipient_title") or "")
    company = escape(cl_data.get("company_name") or "")
    today_str = date.today().strftime("%B %d, %Y")

    paragraphs = cl_data.get("paragraphs") or []
    para_html = "".join(
        f'<p style="margin:0 0 12px 0;line-height:1.55;">{escape(str(p))}</p>'
        for p in paragraphs if str(p).strip()
    )

    return (
        f'<div class="resume-sheet" style="font-family:\'{escape(font)}\',Georgia,serif;'
        f'font-size:{font_size}pt;color:#1e293b;background:#ffffff;padding:20mm 22mm;box-sizing:border-box;">'
        f'<div style="border-bottom:2px solid {primary};padding-bottom:10px;margin-bottom:18px;">'
        f'<div style="font-size:1.65em;font-weight:700;color:{primary};">{name}</div>'
        f'{f"<div style=\"font-size:0.9em;color:#475569;margin-top:3px;\">{contacts}</div>" if contacts else ""}'
        f'</div>'
        f'<div style="font-size:0.95em;color:#475569;margin-bottom:14px;">{today_str}</div>'
        f'<div style="margin-bottom:16px;">'
        f'<strong>{recipient}</strong>'
        f'{f"<br>{recipient_title}" if recipient_title else ""}'
        f'{f"<br>{company}" if company else ""}'
        f'</div>'
        f'<p style="margin:0 0 12px 0;">Dear {recipient},</p>'
        f'{para_html}'
        f'<div style="margin-top:20px;">Sincerely,<br><br><strong style="color:{accent};">{name}</strong></div>'
        f'</div>'
    )
