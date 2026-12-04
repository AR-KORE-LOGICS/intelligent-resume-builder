import re
from intelligence_engine.ats_analyzer import ACTION_VERBS

WEAK_PHRASES = (
    "responsible for",
    "worked on",
    "helped with",
    "assisted in",
    "duties included",
    "tasked with",
    "was part of",
    "participated in",
)


class RecommendationEngine:
    """Generates explainable, non-fabricating resume improvement recommendations."""

    def generate(self, resume_data: dict, ats_result: dict, match_result: dict | None = None) -> list[dict]:
        recs = []

        # 1. Missing sections
        for sec in ats_result.get("missing_sections", []):
            recs.append({
                "category": "Structure",
                "priority": "high",
                "title": f"Add {sec} section",
                "detail": f"Your resume is missing a '{sec}' section, which most recruiters and ATS parsers expect.",
            })

        # 2. Missing keywords (never invent)
        missing_kw = ats_result.get("missing_keywords") or (
            match_result.get("missing_keywords", []) if match_result else []
        )
        if missing_kw:
            top_missing = ", ".join(missing_kw[:10])
            recs.append({
                "category": "Keywords",
                "priority": "high",
                "title": "Incorporate relevant keywords you genuinely possess",
                "detail": (
                    f"The target job description emphasizes: {top_missing}. "
                    "Add any of these skills or terms that accurately reflect your real experience."
                ),
            })

        # 3. Weak / vague bullet points
        weak_bullets = self._find_weak_bullets(resume_data)
        if weak_bullets:
            sample = weak_bullets[0]
            recs.append({
                "category": "Writing Quality",
                "priority": "medium",
                "title": "Strengthen passive or vague bullet points",
                "detail": (
                    f"Found {len(weak_bullets)} bullet point(s) starting with passive phrasing "
                    f"(e.g., \"{sample[:80]}...\"). Replace phrases like 'responsible for' or 'worked on' "
                    "with strong action verbs such as Developed, Engineered, Led, or Implemented."
                ),
            })

        # 4. Measurable achievements reminder
        if not self._has_quantified_results(resume_data):
            recs.append({
                "category": "Impact",
                "priority": "medium",
                "title": "Include measurable outcomes where actual figures exist",
                "detail": (
                    "Adding real, verifiable metrics (such as team size, project scale, or percentage improvements "
                    "you actually achieved) helps demonstrate impact. Only include figures you can substantiate."
                ),
            })

        # 5. Summary check
        summary_sec = next(
            (s for s in resume_data.get("sections", []) if s.get("section_type") == "summary"),
            None,
        )
        if summary_sec:
            content = summary_sec.get("content")
            text = content if isinstance(content, str) else " ".join(str(x) for x in (content or []))
            if len(text.split()) < 20:
                recs.append({
                    "category": "Summary",
                    "priority": "medium",
                    "title": "Expand your Professional Summary",
                    "detail": "Aim for 2-4 concise sentences highlighting your core role, technical strengths, and career focus.",
                })

        # 6. Reordering relevant projects/experience
        if match_result:
            rel_exp = match_result.get("relevant_experience") or []
            if len(rel_exp) > 1 and rel_exp[0].get("index", 0) > 0:
                recs.append({
                    "category": "Targeting",
                    "priority": "medium",
                    "title": "Prioritize your most relevant experience",
                    "detail": (
                        f"'{rel_exp[0]['title']}' has the strongest keyword overlap with this job description. "
                        "Consider placing it prominently or using 'Customize for Job' to reorder automatically."
                    ),
                })

        # 7. Formatting issues
        for issue in ats_result.get("formatting_issues", []):
            recs.append({
                "category": "Formatting",
                "priority": "low",
                "title": "Review formatting for ATS compatibility",
                "detail": issue,
            })

        return recs

    def _find_weak_bullets(self, resume_data: dict) -> list[str]:
        weak = []
        for s in resume_data.get("sections", []):
            if s.get("section_type") in ("experience", "internships", "projects"):
                for item in s.get("content") or []:
                    if not isinstance(item, dict):
                        continue
                    desc = item.get("description") or ""
                    lines = desc if isinstance(desc, list) else str(desc).splitlines()
                    for line in lines:
                        clean = line.lstrip("•-* ").strip()
                        if not clean:
                            continue
                        low = clean.lower()
                        first_word = low.split(" ")[0].rstrip("s.,:")
                        if any(low.startswith(p) for p in WEAK_PHRASES) or (
                            first_word not in ACTION_VERBS and len(clean.split()) > 4
                        ):
                            weak.append(clean)
        return weak

    def _has_quantified_results(self, resume_data: dict) -> bool:
        for s in resume_data.get("sections", []):
            if s.get("section_type") in ("experience", "internships", "projects", "achievements"):
                blob = str(s.get("content") or "")
                if re.search(r"\b\d+%|\$\d+|\b\d+\s+(?:users|clients|projects|engineers|members)\b", blob, re.I):
                    return True
        return False
