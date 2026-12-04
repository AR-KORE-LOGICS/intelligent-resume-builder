import copy
import re
from intelligence_engine.text_processor import TextProcessor
from intelligence_engine.keyword_extractor import KeywordExtractor
from intelligence_engine.resume_matcher import ResumeMatcher
from intelligence_engine.ats_analyzer import ATSAnalyzer
from intelligence_engine.recommendation_engine import RecommendationEngine


class CustomizationEngine:
    """
    Creates a customized copy of a resume for a target job description.
    Never modifies the original resume and never fabricates user facts.
    """

    def __init__(self):
        self.processor = TextProcessor()
        self.extractor = KeywordExtractor(self.processor)
        self.matcher = ResumeMatcher(self.processor, self.extractor)
        self.ats = ATSAnalyzer()
        self.recommender = RecommendationEngine()

    def customize_resume(
        self,
        original_resume: dict,
        job_title: str,
        company_name: str,
        job_description: str,
    ) -> dict:
        """
        Return a customized resume dict plus before/after ATS evaluation and match report.
        The original_resume dict is deep-copied and never mutated.
        """
        customized = copy.deepcopy(original_resume)
        customized["is_customized"] = True
        customized["parent_resume_id"] = original_resume.get("id")
        customized["target_job_title"] = job_title.strip()
        customized["target_company"] = company_name.strip()
        customized["target_job_description"] = job_description.strip()

        base_title = original_resume.get("title") or "Resume"
        suffix = f" - {job_title.strip()}" if job_title.strip() else ""
        if company_name.strip():
            suffix += f" ({company_name.strip()})"
        customized["title"] = f"{base_title}{suffix}"

        jd_info = self.extractor.extract_from_job_description(job_description)
        target_keywords = [k.lower() for k in jd_info.get("all_keywords", [])]

        # Reorder items inside sections by relevance to target_keywords
        for sec in customized.get("sections", []):
            stype = sec.get("section_type")
            content = sec.get("content")
            if not isinstance(content, list):
                continue

            if stype in ("experience", "internships", "projects"):
                sec["content"] = self._prioritize_entries(content, target_keywords)
            elif stype in ("technical_skills", "soft_skills"):
                sec["content"] = self._prioritize_skills(content, target_keywords)

        # Re-evaluate customized resume
        ats_after = self.ats.analyze(customized, job_description)
        match_after = self.matcher.match(customized, job_description)
        recommendations = self.recommender.generate(customized, ats_after, match_after)

        customized["ats_score"] = ats_after["overall_score"]

        return {
            "customized_resume": customized,
            "ats_analysis": ats_after,
            "match_report": match_after,
            "recommendations": recommendations,
        }

    def _prioritize_entries(self, entries: list, target_keywords: list[str]) -> list:
        if not target_keywords or len(entries) <= 1:
            return entries

        def relevance(item):
            if not isinstance(item, dict):
                return 0
            blob = " ".join(str(v) for v in item.values() if v).lower()
            return sum(
                1 for kw in target_keywords
                if re.search(r"(?<![a-z0-9])" + re.escape(kw) + r"(?![a-z0-9])", blob)
            )

        return sorted(entries, key=relevance, reverse=True)

    def _prioritize_skills(self, entries: list, target_keywords: list[str]) -> list:
        if not target_keywords or not entries:
            return entries

        # Handle list of strings or list of dicts
        if all(isinstance(x, str) for x in entries):
            return sorted(
                entries,
                key=lambda s: any(kw in s.lower() or s.lower() in kw for kw in target_keywords),
                reverse=True,
            )
        return entries
