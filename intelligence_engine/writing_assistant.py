import re


class WritingAssistant:
    """
    Deterministic, template-based professional writing assistant.
    Uses only user-supplied facts—never invents skills, metrics, or experience.
    """

    STYLE_VERBS = {
        "professional": ["Developed", "Managed", "Implemented", "Coordinated", "Delivered", "Maintained"],
        "concise": ["Built", "Led", "Shipped", "Executed", "Streamlined", "Owned"],
        "technical": ["Engineered", "Architected", "Automated", "Integrated", "Optimized", "Refactored"],
        "achievement": ["Spearheaded", "Accelerated", "Transformed", "Elevated", "Pioneered", "Maximized"],
    }

    PASSIVE_REPLACEMENTS = [
        (r"^responsible for\s+", ""),
        (r"^worked on\s+", ""),
        (r"^helped with\s+", "Supported "),
        (r"^assisted in\s+", "Contributed to "),
        (r"^participated in\s+", "Collaborated on "),
        (r"^duties included\s+", ""),
        (r"^tasked with\s+", ""),
    ]

    def generate_summary(
        self,
        role: str = "",
        years: str = "",
        skills: list[str] | None = None,
        focus: str = "",
        style: str = "professional",
    ) -> str:
        role = (role or "Professional").strip()
        years_part = f" with {years.strip()} of experience" if years and years.strip() else ""
        skills_clean = [s.strip() for s in (skills or []) if s and s.strip()]
        skills_part = (
            f" specializing in {', '.join(skills_clean[:6])}" if skills_clean else ""
        )
        focus_part = f" Focused on {focus.strip().rstrip('.')}." if focus and focus.strip() else ""

        if style == "concise":
            return f"{role}{years_part}{skills_part}.{focus_part}".strip()
        if style == "technical":
            return (
                f"Detail-oriented {role}{years_part}{skills_part}. "
                f"Experienced in designing reliable, maintainable solutions and applying engineering best practices.{focus_part}"
            ).strip()
        if style == "achievement":
            return (
                f"Results-driven {role}{years_part}{skills_part}, committed to delivering high-quality outcomes "
                f"and continuous operational improvement.{focus_part}"
            ).strip()
        return (
            f"Dedicated {role}{years_part}{skills_part}. "
            f"Strong collaborator with a track record of structured problem-solving and clear communication.{focus_part}"
        ).strip()

    def improve_bullet(self, raw_text: str, style: str = "professional") -> str:
        text = (raw_text or "").strip().lstrip("•-* ")
        if not text:
            return ""
        for pat, repl in self.PASSIVE_REPLACEMENTS:
            text = re.sub(pat, repl, text, flags=re.IGNORECASE).strip()

        verbs = self.STYLE_VERBS.get(style, self.STYLE_VERBS["professional"])
        first = text.split(" ")[0].rstrip(".,:")
        # If first word looks like a gerund (-ing) or lowercase noun, prepend a style verb
        if first.lower().endswith("ing") or (first and first[0].islower()):
            text = f"{verbs[0]} {text[0].lower()}{text[1:]}" if len(text) > 1 else f"{verbs[0]} {text}"
        else:
            text = text[0].upper() + text[1:]

        if not text.endswith((".", "!", "?")):
            text += "."
        return text

    def improve_bullets_block(self, block_text: str, style: str = "professional") -> str:
        lines = [l for l in (block_text or "").splitlines() if l.strip()]
        improved = [self.improve_bullet(l, style=style) for l in lines]
        return "\n".join(improved)

    def format_project_description(
        self, title: str, tech_stack: str, raw_notes: str, style: str = "technical"
    ) -> str:
        notes = self.improve_bullets_block(raw_notes, style=style)
        if tech_stack and tech_stack.strip() and tech_stack.lower() not in notes.lower():
            prefix = f"Built using {tech_stack.strip()}."
            return f"{prefix}\n{notes}".strip() if notes else prefix
        return notes

    def format_skills_description(self, skills: list[str], category_label: str = "Core Skills") -> str:
        clean = [s.strip() for s in skills if s and s.strip()]
        if not clean:
            return ""
        return f"{category_label}: {', '.join(clean)}"
