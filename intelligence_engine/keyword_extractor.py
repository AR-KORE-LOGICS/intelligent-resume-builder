import re
from collections import Counter
from intelligence_engine.text_processor import TextProcessor

SKILL_TAXONOMY = {
    "programming_languages": [
        "python", "java", "javascript", "typescript", "c", "c++", "c#", "go", "golang",
        "rust", "ruby", "php", "swift", "kotlin", "scala", "r", "matlab", "sql",
        "bash", "powershell", "perl", "dart", "html", "html5", "css", "css3",
    ],
    "frameworks_libraries": [
        "flask", "django", "fastapi", "react", "angular", "vue", "nextjs", "nodejs",
        "express", "spring", "spring boot", "dotnet", "asp.net", "bootstrap",
        "tailwind", "jquery", "pandas", "numpy", "scikit-learn", "tensorflow",
        "pytorch", "keras", "opencv", "nltk", "spacy", "sqlalchemy", "hibernate",
        "graphql", "rest api", "restful", "pytest", "junit", "selenium",
    ],
    "databases_cloud": [
        "sqlite", "postgresql", "postgres", "mysql", "mongodb", "redis", "oracle",
        "sql server", "dynamodb", "elasticsearch", "firebase", "aws", "azure",
        "gcp", "google cloud", "ec2", "s3", "lambda", "heroku", "digitalocean",
    ],
    "tools_devops": [
        "git", "github", "gitlab", "bitbucket", "docker", "kubernetes", "jenkins",
        "ci/cd", "github actions", "terraform", "ansible", "linux", "unix",
        "jira", "confluence", "postman", "swagger", "figma", "excel", "tableau",
        "power bi", "vs code", "webpack", "vite", "nginx", "apache",
    ],
    "soft_skills": [
        "communication", "leadership", "teamwork", "collaboration", "problem solving",
        "critical thinking", "time management", "adaptability", "mentoring",
        "project management", "agile", "scrum", "stakeholder management",
        "presentation", "analytical", "attention to detail", "conflict resolution",
    ],
    "domain_terms": [
        "microservices", "distributed systems", "object oriented programming", "oop",
        "data structures", "algorithms", "machine learning", "deep learning",
        "natural language processing", "nlp", "data analysis", "data engineering",
        "etl", "unit testing", "integration testing", "tdd", "security",
        "authentication", "oauth", "jwt", "responsive design", "ui/ux",
        "software architecture", "system design", "performance optimization",
        "financial modeling", "accounting", "marketing", "seo", "crm", "erp",
        "supply chain", "operations", "research", "technical writing",
    ],
}

DEGREE_PATTERNS = [
    r"\b(?:bachelor(?:'s)?|b\.?s\.?|b\.?tech|b\.?e\.?|b\.?a\.?)\b",
    r"\b(?:master(?:'s)?|m\.?s\.?|m\.?tech|m\.?e\.?|mba|m\.?a\.?)\b",
    r"\b(?:ph\.?d\.?|doctorate)\b",
    r"\b(?:associate(?:'s)?\s+degree|diploma)\b",
]

JD_NOISE_WORDS = {
    "required", "requirements", "requirement", "preferred", "qualifications",
    "qualification", "responsibilities", "responsibility", "experience", "years",
    "year", "degree", "bachelor", "bachelors", "master", "masters", "must",
    "nice", "bonus", "plus", "desirable", "seeking", "looking", "candidate",
    "candidates", "applicant", "applicants", "role", "position", "team", "teams",
    "ability", "skills", "skill", "knowledge", "strong", "excellent", "good",
    "great", "work", "working", "using", "including", "related", "field",
    "equivalent", "minimum", "proven", "understand", "understanding", "familiarity",
    "proficiency", "proficient", "solid", "hands", "etc", "join", "help",
    "support", "build", "create", "ideal", "company", "organization",
}


class KeywordExtractor:
    """Extracts and categorizes keywords, skills, and requirements from text."""

    def __init__(self, processor: TextProcessor | None = None):
        self.processor = processor or TextProcessor()
        self._flat_skills = {}
        for cat, items in SKILL_TAXONOMY.items():
            for item in items:
                self._flat_skills[item.lower()] = cat

    def extract_from_job_description(self, jd_text: str) -> dict:
        if not jd_text or not jd_text.strip():
            return {
                "all_keywords": [],
                "categorized": {k: [] for k in SKILL_TAXONOMY},
                "required_skills": [],
                "preferred_skills": [],
                "experience_requirements": [],
                "educational_requirements": [],
                "frequent_terms": [],
            }

        lowered = jd_text.lower()
        found_skills = []
        categorized = {k: [] for k in SKILL_TAXONOMY}

        for skill, cat in self._flat_skills.items():
            pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
            if re.search(pattern, lowered):
                found_skills.append(skill)
                categorized[cat].append(skill)

        # Extract frequent unigrams and bigrams (cleaned of trailing punctuation & normalized)
        raw_tokens = self.processor.tokenize_words(jd_text, remove_stopwords=True)
        tokens = []
        for tok in raw_tokens:
            clean = tok.strip(".,;:!?()[]{}\"'")
            if not clean:
                continue
            # Normalize simple plural nouns (e.g. databases -> database) without mangling tech terms
            if (
                len(clean) > 4
                and clean.endswith("s")
                and not clean.endswith(("ss", "us", "is", "js", "ops", "ics", "es"))
                and clean not in self._flat_skills
            ):
                singular = clean[:-1]
                if singular not in JD_NOISE_WORDS:
                    clean = singular
            elif clean.endswith("es") and len(clean) > 5 and clean[:-1] == "database":
                clean = "database"
            tokens.append(clean)

        unigram_counts = Counter(tokens)
        bigrams = self.processor.extract_ngrams(tokens, 2)
        bigram_counts = Counter(bigrams)

        frequent_terms = []
        for term, cnt in bigram_counts.most_common(12):
            parts = term.split()
            if any(p in JD_NOISE_WORDS for p in parts):
                continue
            if cnt >= 2 or term in self._flat_skills:
                frequent_terms.append(term)
        for term, cnt in unigram_counts.most_common(20):
            if (
                len(term) > 2
                and term not in JD_NOISE_WORDS
                and not term.isdigit()
                and not term.endswith("+")
                and term not in frequent_terms
            ):
                frequent_terms.append(term)

        # Split required vs preferred cues
        required_skills, preferred_skills = self._classify_required_vs_preferred(
            jd_text, found_skills
        )

        # Experience requirements
        exp_reqs = re.findall(
            r"\b\d+\+?\s*(?:-\s*\d+\s*)?years?\s+(?:of\s+)?(?:experience|exp)?\b",
            lowered,
        )
        exp_reqs = list(dict.fromkeys(e.strip() for e in exp_reqs))

        # Educational requirements
        edu_reqs = []
        for pat in DEGREE_PATTERNS:
            for m in re.findall(pat, lowered):
                if m not in edu_reqs:
                    edu_reqs.append(m)

        all_keywords = list(dict.fromkeys(found_skills + frequent_terms[:15]))

        return {
            "all_keywords": all_keywords,
            "categorized": categorized,
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "experience_requirements": exp_reqs,
            "educational_requirements": edu_reqs,
            "frequent_terms": frequent_terms[:15],
        }

    def _classify_required_vs_preferred(
        self, jd_text: str, found_skills: list[str]
    ) -> tuple[list[str], list[str]]:
        # Split on newlines AND sentence boundaries so single-line JDs work properly
        segments = [
            seg.strip()
            for seg in re.split(r"\n+|(?<=[.!?])\s+", jd_text)
            if seg.strip()
        ]
        req_text = []
        pref_text = []
        mode = "required"

        for seg in segments:
            l_low = seg.lower()
            if any(k in l_low for k in ("preferred", "nice to have", "bonus", "plus:", "desirable")):
                mode = "preferred"
            elif any(k in l_low for k in ("required", "requirements", "must have", "qualifications", "responsibilities")):
                mode = "required"

            if mode == "preferred":
                pref_text.append(l_low)
            else:
                req_text.append(l_low)

        req_blob = "\n".join(req_text)
        pref_blob = "\n".join(pref_text)

        required = []
        preferred = []
        for skill in found_skills:
            pat = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
            if re.search(pat, req_blob):
                required.append(skill)
            elif re.search(pat, pref_blob):
                preferred.append(skill)
            else:
                required.append(skill)
        return required, preferred

    def extract_resume_skills(self, resume_data: dict) -> list[str]:
        """Extract explicit skills + detected taxonomy terms from resume text."""
        explicit = []
        for sec in resume_data.get("sections", []):
            if sec.get("section_type") in ("technical_skills", "soft_skills"):
                content = sec.get("content") or []
                for item in content:
                    if isinstance(item, str):
                        explicit.extend([s.strip().lower() for s in re.split(r"[,|;]", item) if s.strip()])
                    elif isinstance(item, dict):
                        val = item.get("items") or item.get("name") or item.get("skills") or ""
                        if isinstance(val, list):
                            explicit.extend(str(v).strip().lower() for v in val if v)
                        elif isinstance(val, str):
                            explicit.extend([s.strip().lower() for s in re.split(r"[,|;]", val) if s.strip()])

        plain = self.processor.resume_to_plain_text(resume_data).lower()
        detected = []
        for skill in self._flat_skills:
            pat = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
            if re.search(pat, plain):
                detected.append(skill)

        return list(dict.fromkeys(explicit + detected))
