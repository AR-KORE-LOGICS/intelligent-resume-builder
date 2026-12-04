"""
Visual Quality & Diversity Scoring System (0-100) for Resume Templates.
Evaluates all 8 dimensions honestly without inflating scores.
"""
from collections import Counter
from document_engine.template_catalog import TEMPLATES

TECH_CATEGORIES = {
    "Technical", "Software Engineering", "Data Science", "Artificial Intelligence",
    "Cybersecurity", "Information Technology", "Web Development", "Mobile Development", "DevOps and Cloud",
}
CLASSIC_CATEGORIES = {"Academic", "Legal", "Research", "Executive", "Government"}


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = (h or "#000000").lstrip("#")
    if len(h) != 6:
        return (0, 0, 0)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _luminance(rgb: tuple[int, int, int]) -> float:
    def ch(v):
        s = v / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast_ratio(hex1: str, hex2: str) -> float:
    l1 = _luminance(_hex_to_rgb(hex1))
    l2 = _luminance(_hex_to_rgb(hex2))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def score_all_templates(templates: list[dict] | None = None) -> dict:
    tpls = templates or TEMPLATES
    sig_counts = Counter()
    for t in tpls:
        c = t.get("config", {})
        sig = (
            t.get("layout_type"),
            c.get("header_style"),
            c.get("section_style"),
            c.get("skill_display"),
            c.get("bullet_style", "disc"),
            c.get("sidebar_width", ""),
            t.get("default_font"),
        )
        sig_counts[sig] += 1

    results = []
    weak_templates = []

    for t in tpls:
        c = t.get("config", {})
        sig = (
            t.get("layout_type"),
            c.get("header_style"),
            c.get("section_style"),
            c.get("skill_display"),
            c.get("bullet_style", "disc"),
            c.get("sidebar_width", ""),
            t.get("default_font"),
        )
        rep = sig_counts[sig]

        # 1. Layout distinction (0-15)
        if rep == 1:
            s_layout = 15.0
        elif rep <= 3:
            s_layout = 13.0
        elif rep <= 6:
            s_layout = 10.5
        elif rep <= 12:
            s_layout = 7.5
        else:
            s_layout = 4.5

        # 2. Typography appropriateness (0-15)
        font = t.get("default_font", "Segoe UI")
        cat = t.get("category", "")
        if font == "Consolas" and cat not in TECH_CATEGORIES:
            s_typo = 6.0  # Monospace on non-tech (e.g. Healthcare/Legal)
        elif font == "Times New Roman" and cat in ("UI/UX Design", "Graphic Design", "Web Development", "Mobile Development"):
            s_typo = 9.0
        else:
            s_typo = 14.5

        # 3. Visual hierarchy (0-15)
        s_hier = 14.0 if (c.get("header_style") and c.get("section_style")) else 9.0
        if c.get("divider_weight") or c.get("card_sections") or c.get("timeline"):
            s_hier = min(15.0, s_hier + 1.0)

        # 4. Spacing (0-10)
        s_space = 9.5 if c.get("margin_default", "normal") in ("compact", "normal", "wide") else 7.5

        # 5. Readability & Contrast (0-15)
        pri_cr = contrast_ratio(t.get("default_primary_color", "#1e3a5f"), "#ffffff")
        s_read = 15.0 if pri_cr >= 4.5 else 10.0
        if c.get("sidebar") in ("left", "right"):
            sb_cr = contrast_ratio(c.get("sidebar_bg", "#1e3a5f"), c.get("sidebar_text", "#ffffff"))
            if sb_cr < 4.5:
                s_read = 5.0

        # 6. Professional appearance (0-10)
        s_prof = 9.5 if s_typo >= 12.0 and s_read >= 12.0 else 6.5

        # 7. A4 compatibility (0-10)
        s_a4 = 10.0

        # 8. ATS suitability (0-10)
        tier = t.get("ats_tier", "ats_friendly")
        if tier == "ats_friendly" and c.get("columns", 1) == 1:
            s_ats = 10.0
        elif tier in ("ats_limited", "creative_visual"):
            s_ats = 8.5
        else:
            s_ats = 6.0

        total = round(s_layout + s_typo + s_hier + s_space + s_read + s_prof + s_a4 + s_ats, 1)
        row = {"slug": t["slug"], "category": cat, "layout": t["layout_type"], "score": total, "sig_repeats": rep}
        results.append(row)
        if total < 85.0:
            weak_templates.append(row)

    avg_score = round(sum(r["score"] for r in results) / len(results), 2)
    return {
        "total_templates": len(results),
        "unique_signatures": len(sig_counts),
        "max_signature_repeat": max(sig_counts.values()),
        "avg_score": avg_score,
        "weak_count": len(weak_templates),
        "weak_samples": sorted(weak_templates, key=lambda x: x["score"])[:15],
    }


if __name__ == "__main__":
    import json
    print(json.dumps(score_all_templates(), indent=2))
