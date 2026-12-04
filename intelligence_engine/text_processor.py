import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize

# Ensure fallback stopwords if NLTK corpus is unavailable in any edge environment
FALLBACK_STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "as", "is", "was", "are", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "must", "can", "this", "that", "these",
    "those", "i", "you", "he", "she", "it", "we", "they", "my", "your", "our",
    "their", "what", "which", "who", "whom", "when", "where", "why", "how",
    "all", "each", "every", "both", "few", "more", "most", "other", "some",
    "such", "no", "nor", "not", "only", "own", "same", "so", "than", "too",
    "very", "just", "also", "about", "into", "through", "during", "before",
    "after", "above", "below", "between", "under", "again", "further", "then",
    "once", "here", "there", "any", "if", "because", "while", "until",
}

TECH_ALIASES = {
    "c++": "cpp",
    "c#": "csharp",
    ".net": "dotnet",
    "node.js": "nodejs",
    "react.js": "react",
    "vue.js": "vue",
    "next.js": "nextjs",
    "express.js": "express",
    "ci/cd": "cicd",
    "asp.net": "aspnet",
}


class TextProcessor:
    """Deterministic text normalization, tokenization, and term extraction."""

    def __init__(self):
        try:
            self.stop_words = set(stopwords.words("english"))
        except LookupError:
            self.stop_words = FALLBACK_STOPWORDS

    def normalize(self, text: str) -> str:
        if not text:
            return ""
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def normalize_for_matching(self, text: str) -> str:
        if not text:
            return ""
        lowered = text.lower()
        for src, dst in TECH_ALIASES.items():
            lowered = lowered.replace(src, f" {dst} ")
        # Keep alphanumeric, +, #, ., /, - inside words
        cleaned = re.sub(r"[^a-z0-9\s\+\#\.\-_/]", " ", lowered)
        cleaned = re.sub(r"\s+", " ", cleaned)
        return cleaned.strip()

    def tokenize_sentences(self, text: str) -> list[str]:
        if not text:
            return []
        try:
            return [s.strip() for s in sent_tokenize(text) if s.strip()]
        except LookupError:
            return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]

    def tokenize_words(self, text: str, remove_stopwords: bool = True) -> list[str]:
        norm = self.normalize_for_matching(text)
        tokens = re.findall(r"[a-z0-9][a-z0-9\+\#\.\-_]*", norm)
        if remove_stopwords:
            tokens = [t for t in tokens if t not in self.stop_words and len(t) > 1]
        return tokens

    def extract_ngrams(self, tokens: list[str], n: int = 2) -> list[str]:
        if len(tokens) < n:
            return []
        return [" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]

    def resume_to_plain_text(self, resume_data: dict) -> str:
        parts = []
        pi = resume_data.get("personal_info") or {}
        for k in ("full_name", "headline", "email", "phone", "location", "linkedin", "github", "portfolio"):
            val = pi.get(k)
            if val:
                parts.append(str(val))

        for sec in resume_data.get("sections", []):
            if sec.get("is_visible") is False:
                continue
            parts.append(sec.get("title", ""))
            content = sec.get("content")
            if isinstance(content, str):
                parts.append(content)
            elif isinstance(content, list):
                for item in content:
                    if isinstance(item, str):
                        parts.append(item)
                    elif isinstance(item, dict):
                        for v in item.values():
                            if isinstance(v, list):
                                parts.extend(str(x) for x in v if x)
                            elif v:
                                parts.append(str(v))
            elif isinstance(content, dict):
                for v in content.values():
                    if v:
                        parts.append(str(v))
        return self.normalize("\n".join(parts))
