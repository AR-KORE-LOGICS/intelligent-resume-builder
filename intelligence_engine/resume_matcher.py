import re
from rapidfuzz import fuzz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from intelligence_engine.text_processor import TextProcessor
from intelligence_engine.keyword_extractor import KeywordExtractor


class ResumeMatcher:
    """Matches a resume against a job description using TF-IDF, cosine similarity, exact & fuzzy matching."""

    def __init__(
        self,
        processor: TextProcessor | None = None,
        extractor: KeywordExtractor | None = None,
    ):
        self.processor = processor or TextProcessor()
        self.extractor = extractor or KeywordExtractor(self.processor)

    def match(self, resume_data: dict, job_description: str) -> dict:
        resume_text = self.processor.resume_to_plain_text(resume_data)
        jd_info = self.extractor.extract_from_job_description(job_description)
        resume_skills = self.extractor.extract_resume_skills(resume_data)

        if not job_description or not job_description.strip():
            return {
                "compatibility_percentage": 0.0,
                "tfidf_similarity": 0.0,
                "keyword_match_rate": 0.0,
                "matching_skills": resume_skills,
                "missing_keywords": [],
                "relevant_projects": [],
                "relevant_experience": [],
                "jd_analysis": jd_info,
            }

        # 1. TF-IDF + Cosine Similarity
        tfidf_score = self._compute_tfidf_similarity(resume_text, job_description)

        # 2. Exact + Fuzzy Keyword Matching
        target_keywords = jd_info["all_keywords"]
        resume_lower = resume_text.lower()
        matched_keywords = []
        missing_keywords = []

        for kw in target_keywords:
            if self._is_keyword_present(kw, resume_lower, resume_skills):
                matched_keywords.append(kw)
            else:
                missing_keywords.append(kw)

        kw_rate = (len(matched_keywords) / len(target_keywords) * 100.0) if target_keywords else 0.0

        # 3. Rank relevant projects and work experience
        relevant_projects = self._rank_items_against_jd(
            resume_data, "projects", target_keywords, job_description
        )
        relevant_experience = self._rank_items_against_jd(
            resume_data, ("experience", "internships"), target_keywords, job_description
        )

        # Combined compatibility percentage (60% keyword match, 40% TF-IDF cosine)
        compatibility = round(min(100.0, (0.60 * kw_rate) + (0.40 * tfidf_score)), 1)

        return {
            "compatibility_percentage": compatibility,
            "tfidf_similarity": round(tfidf_score, 1),
            "keyword_match_rate": round(kw_rate, 1),
            "matching_skills": matched_keywords,
            "missing_keywords": missing_keywords,
            "relevant_projects": relevant_projects,
            "relevant_experience": relevant_experience,
            "jd_analysis": jd_info,
        }

    def _compute_tfidf_similarity(self, text_a: str, text_b: str) -> float:
        norm_a = self.processor.normalize_for_matching(text_a)
        norm_b = self.processor.normalize_for_matching(text_b)
        if not norm_a or not norm_b:
            return 0.0
        try:
            vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
            matrix = vec.fit_transform([norm_a, norm_b])
            sim = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
            return float(sim * 100.0)
        except ValueError:
            return 0.0

    def _is_keyword_present(self, kw: str, resume_lower: str, resume_skills: list[str]) -> bool:
        pat = r"(?<![a-z0-9])" + re.escape(kw.lower()) + r"s?(?![a-z0-9])"
        if re.search(pat, resume_lower):
            return True
        for sk in resume_skills:
            if fuzz.token_sort_ratio(kw.lower(), sk.lower()) >= 88:
                return True
        return False

    def _rank_items_against_jd(
        self,
        resume_data: dict,
        section_types: str | tuple[str, ...],
        keywords: list[str],
        jd_text: str,
    ) -> list[dict]:
        if isinstance(section_types, str):
            section_types = (section_types,)
        ranked = []
        for sec in resume_data.get("sections", []):
            if sec.get("section_type") not in section_types:
                continue
            for idx, item in enumerate(sec.get("content") or []):
                if not isinstance(item, dict):
                    continue
                item_text = " ".join(
                    str(v) for v in item.values() if v and not isinstance(v, bool)
                ).lower()
                matched = [
                    kw for kw in keywords
                    if re.search(r"(?<![a-z0-9])" + re.escape(kw.lower()) + r"(?![a-z0-9])", item_text)
                ]
                sim = self._compute_tfidf_similarity(item_text, jd_text)
                score = round(len(matched) * 15 + sim * 0.5, 1)
                title = item.get("title") or item.get("role") or item.get("name") or f"Entry {idx + 1}"
                subtitle = item.get("company") or item.get("organization") or item.get("tech_stack") or ""
                ranked.append({
                    "title": title,
                    "subtitle": subtitle,
                    "matched_keywords": matched,
                    "relevance_score": score,
                    "section_type": sec.get("section_type"),
                    "index": idx,
                })
        ranked.sort(key=lambda x: x["relevance_score"], reverse=True)
        return ranked
