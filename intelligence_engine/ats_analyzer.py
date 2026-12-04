import re
from intelligence_engine.text_processor import TextProcessor
from intelligence_engine.keyword_extractor import KeywordExtractor
from intelligence_engine.resume_matcher import ResumeMatcher
from document_engine.template_catalog import get_template_meta

STANDARD_HEADINGS = {
    "summary", "professional summary", "profile", "objective",
    "education", "academic background",
    "skills", "technical skills", "soft skills", "core competencies",
    "experience", "work experience", "employment history", "professional experience",
    "internships", "projects", "key projects", "certifications",
    "achievements", "awards", "languages", "publications", "volunteer experience",
}

ACTION_VERBS = {
    "achieved", "architected", "automated", "built", "collaborated", "configured",
    "created", "delivered", "designed", "developed", "engineered", "enhanced",
    "established", "executed", "expanded", "implemented", "improved", "increased",
    "integrated", "launched", "led", "managed", "migrated", "optimized",
    "orchestrated", "reduced", "refactored", "resolved", "scaled", "spearheaded",
    "streamlined", "tested", "trained", "troubleshot", "validated",
}


class ATSAnalyzer:
    """
    Transparent, deterministic 100-point ATS compatibility analyzer.

    Scoring breakdown (100 points total):
      1. Required sections: 20 pts
      2. Job keyword matching: 25 pts
      3. Skills relevance: 20 pts
      4. Experience & project relevance: 15 pts
      5. Formatting & readability: 15 pts
      6. Contact information & completeness: 5 pts
    """

    def __init__(self):
        self.processor = TextProcessor()
        self.extractor = KeywordExtractor(self.processor)
        self.matcher = ResumeMatcher(self.processor, self.extractor)

    def analyze(self, resume_data: dict, job_description: str = "") -> dict:
        sections = resume_data.get("sections") or []
        pi = resume_data.get("personal_info") or {}
        plain_text = self.processor.resume_to_plain_text(resume_data)
        words = plain_text.split()
        word_count = len(words)

        deductions = []
        formatting_issues = []
        missing_sections = []

        # --- 1. Required Sections (20 pts) ---
        visible_types = {
            s.get("section_type") for s in sections if s.get("is_visible", True) and self._has_content(s)
        }
        sec_score = 0.0
        checks = [
            ("summary", "Professional Summary", 4.0),
            ("education", "Education", 4.0),
            (("technical_skills", "soft_skills"), "Skills", 4.0),
            (("experience", "internships"), "Work Experience or Internships", 5.0),
            ("projects", "Projects", 3.0),
        ]
        for key, label, pts in checks:
            present = (
                any(k in visible_types for k in key)
                if isinstance(key, tuple)
                else key in visible_types
            )
            if present:
                sec_score += pts
            else:
                missing_sections.append(label)
                deductions.append(f"Missing {label} section (-{pts:.0f} pts).")

        # --- 2. Job Keyword Matching (25 pts) ---
        match_result = self.matcher.match(resume_data, job_description)
        if job_description and job_description.strip():
            kw_rate = match_result["keyword_match_rate"]
            kw_score = round((kw_rate / 100.0) * 25.0, 1)
            if kw_rate < 60:
                deductions.append(
                    f"Job description keyword match is {kw_rate:.0f}% (-{25.0 - kw_score:.1f} pts)."
                )
        else:
            # Without a JD, score based on presence of recognizable domain/technical skills & action verbs
            resume_skills = self.extractor.extract_resume_skills(resume_data)
            verb_hits = sum(1 for v in ACTION_VERBS if re.search(rf"\b{v}\b", plain_text.lower()))
            kw_score = min(25.0, round(len(resume_skills) * 1.4 + verb_hits * 1.2, 1))
            if kw_score < 20:
                deductions.append(
                    "Add more industry-standard skills and action verbs, or provide a target job description for exact matching."
                )

        # --- 3. Skills Relevance (20 pts) ---
        resume_skills = self.extractor.extract_resume_skills(resume_data)
        if job_description and job_description.strip():
            req_skills = match_result["jd_analysis"]["required_skills"]
            if req_skills:
                matched_req = [
                    s for s in req_skills if s in match_result["matching_skills"]
                ]
                skills_score = round((len(matched_req) / len(req_skills)) * 20.0, 1)
                if len(matched_req) < len(req_skills):
                    deductions.append(
                        f"Matched {len(matched_req)} of {len(req_skills)} required job skills (-{20.0 - skills_score:.1f} pts)."
                    )
            else:
                skills_score = min(20.0, round(len(resume_skills) * 2.0, 1))
        else:
            skills_score = min(20.0, round(len(resume_skills) * 2.0, 1))
            if len(resume_skills) < 8:
                deductions.append(
                    f"Only {len(resume_skills)} recognizable skills detected; aim for 8+ relevant skills (-{20.0 - skills_score:.1f} pts)."
                )

        # --- 4. Experience & Project Relevance (15 pts) ---
        bullets = self._extract_bullets(sections)
        exp_score = 0.0
        if bullets:
            action_bullets = sum(
                1 for b in bullets if b.strip().split(" ")[0].lower().rstrip("s.,:") in ACTION_VERBS
            )
            quantified_bullets = sum(1 for b in bullets if re.search(r"\b\d+%|\$\d+|\b\d+\+?\b", b))
            ratio_action = action_bullets / len(bullets)
            exp_score += min(7.0, round(ratio_action * 7.0 + 2.0, 1))
            exp_score += min(4.0, round((quantified_bullets / max(1, len(bullets))) * 8.0, 1))
            if job_description and job_description.strip():
                sim = match_result["tfidf_similarity"]
                exp_score += min(4.0, round((sim / 100.0) * 6.0, 1))
            else:
                exp_score += 4.0 if len(bullets) >= 4 else round(len(bullets), 1)
            exp_score = min(15.0, round(exp_score, 1))
            if action_bullets < len(bullets) * 0.5:
                deductions.append("Fewer than half of your bullet points start with strong action verbs.")
        else:
            deductions.append("No experience or project bullet points found (-15 pts).")

        # --- 5. Formatting & Readability (15 pts) ---
        fmt_score = 15.0
        tpl_meta = get_template_meta(resume_data.get("template_slug", "professional-clean"))
        if not tpl_meta.get("is_ats_friendly", True):
            fmt_score -= 2.0
            formatting_issues.append(
                f"Template '{tpl_meta['name']}' uses a multi-column sidebar layout; some legacy ATS parsers prefer single-column layouts."
            )
            deductions.append("Multi-column sidebar template may reduce legacy ATS parsing accuracy (-2 pts).")

        non_std_headings = []
        for s in sections:
            t_low = (s.get("title") or "").strip().lower()
            if t_low and t_low not in STANDARD_HEADINGS and s.get("section_type") != "additional":
                non_std_headings.append(s.get("title"))
        if non_std_headings:
            penalty = min(3.0, float(len(non_std_headings)))
            fmt_score -= penalty
            formatting_issues.append(
                f"Non-standard section heading(s): {', '.join(non_std_headings)}. Consider standard ATS headings."
            )
            deductions.append(f"Non-standard section headings detected (-{penalty:.0f} pts).")

        if word_count < 120:
            fmt_score -= 4.0
            formatting_issues.append(f"Resume is very short ({word_count} words). Aim for 300-750 words.")
            deductions.append("Resume content is too brief (-4 pts).")
        elif word_count > 1200:
            fmt_score -= 2.0
            formatting_issues.append(f"Resume is lengthy ({word_count} words). Consider tightening to 1-2 pages.")
            deductions.append("Resume exceeds ideal 1-2 page length (-2 pts).")

        if bullets:
            avg_len = sum(len(b.split()) for b in bullets) / len(bullets)
            if avg_len > 35:
                fmt_score -= 2.0
                formatting_issues.append("Some bullet points are overly long (>35 words average). Keep bullets concise.")
                deductions.append("Long bullet points reduce readability (-2 pts).")
        fmt_score = max(0.0, round(fmt_score, 1))

        # --- 6. Contact Info & Completeness (5 pts) ---
        contact_score = 0.0
        if pi.get("full_name"):
            contact_score += 1.0
        else:
            deductions.append("Missing full name (-1 pt).")
        if pi.get("email"):
            contact_score += 1.5
        else:
            deductions.append("Missing email address (-1.5 pts).")
        if pi.get("phone"):
            contact_score += 1.0
        else:
            deductions.append("Missing phone number (-1 pt).")
        if pi.get("location"):
            contact_score += 0.75
        if pi.get("linkedin") or pi.get("github") or pi.get("portfolio"):
            contact_score += 0.75
        contact_score = round(min(5.0, contact_score), 1)

        total_score = round(
            min(100.0, sec_score + kw_score + skills_score + exp_score + fmt_score + contact_score),
            1,
        )

        return {
            "overall_score": total_score,
            "job_match_percentage": match_result["compatibility_percentage"],
            "word_count": word_count,
            "breakdown": {
                "required_sections": {"score": sec_score, "max": 20},
                "job_keyword_matching": {"score": kw_score, "max": 25},
                "skills_relevance": {"score": skills_score, "max": 20},
                "experience_relevance": {"score": exp_score, "max": 15},
                "formatting_readability": {"score": fmt_score, "max": 15},
                "contact_completeness": {"score": contact_score, "max": 5},
            },
            "matched_keywords": match_result["matching_skills"],
            "missing_keywords": match_result["missing_keywords"],
            "missing_sections": missing_sections,
            "formatting_issues": formatting_issues,
            "deductions": deductions,
            "disclaimer": (
                "This score is generated by a local rule-based heuristic evaluating structure, "
                "keywords, and readability. It does not guarantee acceptance by any external ATS platform."
            ),
        }

    def _has_content(self, section: dict) -> bool:
        c = section.get("content")
        if isinstance(c, str):
            return bool(c.strip())
        if isinstance(c, list):
            return any(bool(item) for item in c)
        if isinstance(c, dict):
            return any(bool(v) for v in c.values())
        return False

    def _extract_bullets(self, sections: list[dict]) -> list[str]:
        bullets = []
        for s in sections:
            if s.get("section_type") in ("experience", "internships", "projects", "volunteer"):
                for item in s.get("content") or []:
                    if not isinstance(item, dict):
                        continue
                    desc = item.get("description") or item.get("bullets") or ""
                    if isinstance(desc, list):
                        bullets.extend(str(x).strip() for x in desc if str(x).strip())
                    elif isinstance(desc, str):
                        for line in desc.splitlines():
                            clean = line.lstrip("•-* ").strip()
                            if clean:
                                bullets.append(clean)
        return bullets
