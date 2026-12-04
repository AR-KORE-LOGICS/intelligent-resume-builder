from html import escape
from document_engine.template_catalog import get_template_meta

SIDEBAR_SECTION_TYPES = {
    "technical_skills",
    "soft_skills",
    "education",
    "certifications",
    "languages",
    "awards",
}


def _esc(val) -> str:
    return escape(str(val or ""))


def _initials(name: str) -> str:
    parts = [p[0].upper() for p in (name or "").split() if p]
    return "".join(parts[:2]) or "RB"


def _render_skills_html(content, skill_display: str, accent: str, light_text: bool = False) -> str:
    if isinstance(content, str):
        items = [s.strip() for s in content.split(",") if s.strip()]
    elif isinstance(content, list):
        items = []
        for x in content:
            if isinstance(x, str) and x.strip():
                items.append(x.strip())
            elif isinstance(x, dict):
                lbl = x.get("name") or x.get("title") or x.get("items") or ""
                if isinstance(lbl, list):
                    items.extend(str(v) for v in lbl if v)
                elif lbl:
                    items.append(str(lbl))
    else:
        items = []

    if not items:
        return ""

    if skill_display in ("pills", "pills-light", "pills-mono"):
        if light_text or skill_display == "pills-light":
            bg = "rgba(255,255,255,0.16)"
            fg = "#ffffff"
            border = "1px solid rgba(255,255,255,0.28)"
        elif skill_display == "pills-mono":
            bg = "#f1f5f9"
            fg = "#0f172a"
            border = f"1px solid {accent}"
        else:
            bg = f"{accent}18"
            fg = accent
            border = f"1px solid {accent}44"
        font_extra = "font-family: Consolas, monospace; font-size: 0.88em;" if skill_display == "pills-mono" else ""
        tags = "".join(
            f'<span style="display:inline-block;padding:2px 8px;margin:2px 4px 2px 0;border-radius:4px;'
            f'background:{bg};color:{fg};border:{border};font-size:0.88em;{font_extra}">{_esc(i)}</span>'
            for i in items
        )
        return f'<div style="display:flex;flex-wrap:wrap;gap:2px;">{tags}</div>'

    if skill_display == "grid-2col":
        lis = "".join(f'<li style="margin-bottom:2px;">{_esc(i)}</li>' for i in items)
        return f'<ul style="columns:2;-webkit-columns:2;margin:0;padding-left:16px;">{lis}</ul>'

    if skill_display == "inline-dot":
        return f'<p style="margin:0;">{" &bull; ".join(_esc(i) for i in items)}</p>'

    if skill_display == "categorized-list":
        lis = "".join(f'<li style="margin-bottom:2px;">{_esc(i)}</li>' for i in items)
        return f'<ul style="margin:0;padding-left:16px;">{lis}</ul>'

    return f'<p style="margin:0;">{", ".join(_esc(i) for i in items)}</p>'


def _render_section_body(sec: dict, cfg: dict, accent: str, light_text: bool = False) -> str:
    stype = sec.get("section_type", "")
    content = sec.get("content")

    if stype == "summary":
        text = content if isinstance(content, str) else " ".join(str(x) for x in (content or []))
        return f'<p style="margin:0;">{_esc(text)}</p>'

    if stype in ("technical_skills", "soft_skills", "languages"):
        return _render_skills_html(content, cfg.get("skill_display", "inline-comma"), accent, light_text)

    if not isinstance(content, list):
        return f'<p style="margin:0;">{_esc(content)}</p>'

    html_parts = []
    is_timeline = cfg.get("timeline", False) and stype in ("experience", "internships", "education")

    for item in content:
        if isinstance(item, str):
            html_parts.append(f'<p style="margin:0 0 4px 0;">{_esc(item)}</p>')
            continue
        if not isinstance(item, dict):
            continue

        if stype == "education":
            degree = item.get("degree") or item.get("title") or ""
            inst = item.get("institution") or item.get("organization") or ""
            dates = item.get("dates") or ""
            gpa = item.get("gpa") or ""
            meta = " | ".join(x for x in [inst, f"GPA: {gpa}" if gpa else ""] if x)
            block = (
                f'<div style="margin-bottom:7px;">'
                f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;">'
                f'<strong>{_esc(degree)}</strong>'
                f'<span style="font-size:0.88em;opacity:0.8;white-space:nowrap;">{_esc(dates)}</span>'
                f'</div>'
                f'{f"<div style=\"font-size:0.93em;opacity:0.9;\">{_esc(meta)}</div>" if meta else ""}'
                f'</div>'
            )
            html_parts.append(block)
            continue

        if stype in ("certifications", "achievements", "awards", "publications", "additional"):
            title = item.get("title") or item.get("name") or ""
            details = item.get("details") or item.get("issuer") or item.get("date") or ""
            line = f"<strong>{_esc(title)}</strong>"
            if details:
                line += f" &mdash; <span>{_esc(details)}</span>"
            html_parts.append(f'<div style="margin-bottom:4px;">{line}</div>')
            continue

        # Experience, internships, projects, volunteer
        title = item.get("title") or item.get("role") or item.get("name") or ""
        org = item.get("organization") or item.get("company") or item.get("tech_stack") or ""
        dates = item.get("dates") or ""
        desc = item.get("description") or ""
        bullets = (
            [str(b).strip() for b in desc if str(b).strip()]
            if isinstance(desc, list)
            else [l.lstrip("•-* ").strip() for l in str(desc).splitlines() if l.strip()]
        )

        bullet_html = ""
        if bullets:
            bstyle = cfg.get("bullet_style", "disc")
            if bstyle == "square":
                lis = "".join(f'<li style="margin-bottom:2px;list-style-type:square;">{_esc(b)}</li>' for b in bullets)
                bullet_html = f'<ul style="margin:3px 0 0 0;padding-left:17px;">{lis}</ul>'
            elif bstyle == "dash":
                lis = "".join(f'<li style="margin-bottom:2px;list-style-type:none;">&ndash; {_esc(b)}</li>' for b in bullets)
                bullet_html = f'<ul style="margin:3px 0 0 0;padding-left:8px;">{lis}</ul>'
            elif bstyle == "arrow":
                lis = "".join(f'<li style="margin-bottom:2px;list-style-type:none;"><span style="color:{accent};">&rsaquo;</span> {_esc(b)}</li>' for b in bullets)
                bullet_html = f'<ul style="margin:3px 0 0 0;padding-left:8px;">{lis}</ul>'
            else:
                lis = "".join(f'<li style="margin-bottom:2px;">{_esc(b)}</li>' for b in bullets)
                bullet_html = f'<ul style="margin:3px 0 0 0;padding-left:17px;">{lis}</ul>'

        timeline_wrap_start = (
            f'<div style="border-left:2px solid {accent};padding-left:10px;margin-left:4px;margin-bottom:9px;position:relative;">'
            f'<span style="position:absolute;left:-5px;top:5px;width:8px;height:8px;border-radius:50%;background:{accent};"></span>'
            if is_timeline
            else '<div style="margin-bottom:9px;">'
        )
        html_parts.append(
            f'{timeline_wrap_start}'
            f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;">'
            f'<div><strong>{_esc(title)}</strong>'
            f'{f" <span style=\"opacity:0.85;\">| {_esc(org)}</span>" if org else ""}</div>'
            f'<span style="font-size:0.88em;opacity:0.78;white-space:nowrap;">{_esc(dates)}</span>'
            f'</div>'
            f'{bullet_html}'
            f'</div>'
        )

    return "".join(html_parts)


def _render_section_heading(title: str, cfg: dict, primary: str, accent: str, light_text: bool = False) -> str:
    style = cfg.get("section_style", "underline-uppercase")
    fg = "#ffffff" if light_text else primary
    rule_color = "rgba(255,255,255,0.35)" if light_text else accent

    if style == "shaded-bar":
        bg = "rgba(255,255,255,0.14)" if light_text else f"{primary}12"
        return (
            f'<h3 style="margin:0 0 6px 0;padding:3px 8px;background:{bg};color:{fg};'
            f'font-size:0.95em;font-weight:700;text-transform:uppercase;letter-spacing:0.6px;'
            f'border-left:3px solid {rule_color};">{_esc(title)}</h3>'
        )
    if style == "left-bar":
        return (
            f'<h3 style="margin:0 0 6px 0;padding-left:8px;border-left:3px solid {rule_color};'
            f'color:{fg};font-size:0.98em;font-weight:700;text-transform:uppercase;letter-spacing:0.5px;">'
            f'{_esc(title)}</h3>'
        )
    if style == "pill-badge":
        return (
            f'<div style="margin:0 0 6px 0;"><span style="display:inline-block;padding:2px 10px;'
            f'border-radius:999px;background:{accent}1a;color:{primary};font-size:0.88em;font-weight:700;'
            f'text-transform:uppercase;letter-spacing:0.5px;">{_esc(title)}</span></div>'
        )
    if style == "mono-tag":
        return (
            f'<h3 style="margin:0 0 6px 0;color:{fg};font-family:Consolas,monospace;font-size:0.95em;'
            f'font-weight:700;border-bottom:1px dashed {rule_color};padding-bottom:2px;">'
            f'// {_esc(title.upper())}</h3>'
        )
    if style == "hairline":
        return (
            f'<h3 style="margin:0 0 6px 0;color:{fg};font-size:0.92em;font-weight:600;'
            f'text-transform:uppercase;letter-spacing:1.2px;border-bottom:1px solid #d1d5db;padding-bottom:3px;">'
            f'{_esc(title)}</h3>'
        )
    if style == "dot-accent":
        return (
            f'<h3 style="margin:0 0 6px 0;color:{fg};font-size:0.98em;font-weight:700;'
            f'text-transform:uppercase;letter-spacing:0.6px;display:flex;align-items:center;gap:6px;">'
            f'<span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:{rule_color};"></span>'
            f'{_esc(title)}</h3>'
        )
    if style in ("classic-rule", "full-rule", "small-caps-rule"):
        return (
            f'<h3 style="margin:0 0 6px 0;color:{fg};font-size:1em;font-weight:700;'
            f'text-transform:uppercase;letter-spacing:0.7px;border-bottom:1.5px solid {fg};padding-bottom:2px;">'
            f'{_esc(title)}</h3>'
        )
    # Default: underline-uppercase / accent-underline / underline-bold
    return (
        f'<h3 style="margin:0 0 6px 0;color:{fg};font-size:0.96em;font-weight:700;'
        f'text-transform:uppercase;letter-spacing:0.6px;border-bottom:2px solid {rule_color};padding-bottom:3px;">'
        f'{_esc(title)}</h3>'
    )


def _render_header(pi: dict, cfg: dict, primary: str, accent: str) -> str:
    name = _esc(pi.get("full_name") or "Your Name")
    headline = _esc(pi.get("headline") or "")
    contacts = [
        pi.get("email"),
        pi.get("phone"),
        pi.get("location"),
        pi.get("linkedin"),
        pi.get("github"),
        pi.get("portfolio"),
    ]
    contact_str = " &bull; ".join(_esc(c) for c in contacts if c)
    hstyle = cfg.get("header_style", "left-border-rule")

    if hstyle == "navy-banner":
        return (
            f'<div style="background:{primary};color:#ffffff;padding:18px 24px;margin:-18px -22px 14px -22px;">'
            f'<div style="font-size:1.85em;font-weight:700;letter-spacing:0.4px;">{name}</div>'
            f'{f"<div style=\"font-size:1.02em;opacity:0.9;margin-top:2px;\">{headline}</div>" if headline else ""}'
            f'{f"<div style=\"font-size:0.86em;opacity:0.85;margin-top:6px;\">{contact_str}</div>" if contact_str else ""}'
            f'</div>'
        )
    if hstyle == "tinted-box":
        return (
            f'<div style="background:{accent}12;border:1px solid {accent}33;border-radius:8px;padding:14px 18px;margin-bottom:14px;">'
            f'<div style="font-size:1.8em;font-weight:700;color:{primary};">{name}</div>'
            f'{f"<div style=\"font-size:1em;color:{accent};font-weight:600;margin-top:2px;\">{headline}</div>" if headline else ""}'
            f'{f"<div style=\"font-size:0.86em;color:#475569;margin-top:6px;\">{contact_str}</div>" if contact_str else ""}'
            f'</div>'
        )
    if hstyle in ("minimal-centered", "centered-academic", "double-rule-centered", "editorial-serif"):
        border = f"3px double {primary}" if hstyle == "double-rule-centered" else f"1px solid {primary}"
        return (
            f'<div style="text-align:center;padding-bottom:10px;margin-bottom:12px;border-bottom:{border};">'
            f'<div style="font-size:1.85em;font-weight:700;color:{primary};letter-spacing:0.5px;">{name}</div>'
            f'{f"<div style=\"font-size:1em;color:#475569;margin-top:2px;\">{headline}</div>" if headline else ""}'
            f'{f"<div style=\"font-size:0.86em;color:#475569;margin-top:5px;\">{contact_str}</div>" if contact_str else ""}'
            f'</div>'
        )
    if hstyle in ("asymmetric-split", "compact-split"):
        return (
            f'<div style="display:flex;justify-content:space-between;align-items:flex-end;gap:12px;'
            f'padding-bottom:10px;margin-bottom:12px;border-bottom:2px solid {accent};">'
            f'<div><div style="font-size:1.85em;font-weight:700;color:{primary};">{name}</div>'
            f'{f"<div style=\"font-size:1em;color:{accent};font-weight:600;\">{headline}</div>" if headline else ""}</div>'
            f'<div style="text-align:right;font-size:0.84em;color:#475569;">'
            f'{"<br>".join(_esc(c) for c in contacts if c)}</div>'
            f'</div>'
        )
    if hstyle == "left-accent-stripe":
        return (
            f'<div style="border-left:5px solid {accent};padding-left:12px;margin-bottom:14px;">'
            f'<div style="font-size:1.85em;font-weight:700;color:{primary};">{name}</div>'
            f'{f"<div style=\"font-size:1em;color:{accent};font-weight:600;\">{headline}</div>" if headline else ""}'
            f'{f"<div style=\"font-size:0.86em;color:#475569;margin-top:4px;\">{contact_str}</div>" if contact_str else ""}'
            f'</div>'
        )

    # Default left-border-rule / corporate-bar / tech-inline
    return (
        f'<div style="padding-bottom:10px;margin-bottom:12px;border-bottom:2px solid {primary};">'
        f'<div style="font-size:1.85em;font-weight:700;color:{primary};">{name}</div>'
        f'{f"<div style=\"font-size:1em;color:{accent};font-weight:600;margin-top:2px;\">{headline}</div>" if headline else ""}'
        f'{f"<div style=\"font-size:0.86em;color:#475569;margin-top:5px;\">{contact_str}</div>" if contact_str else ""}'
        f'</div>'
    )


def render_resume_html(resume_data: dict) -> str:
    """Render a complete A4-styled HTML fragment for live preview and thumbnailing."""
    slug = resume_data.get("template_slug", "professional-clean")
    tpl = get_template_meta(slug)
    cfg = tpl["config"]

    style = resume_data.get("style_settings") or {}
    font = style.get("font_family") or tpl["default_font"]
    font_size = float(style.get("font_size") or 10.5)
    primary = style.get("primary_color") or tpl["default_primary_color"]
    accent = style.get("accent_color") or tpl["default_accent_color"]
    line_spacing = float(style.get("line_spacing") or 1.35)
    alignment = style.get("alignment") or "left"
    margin_map = {"compact": "11mm 13mm", "normal": "16mm 18mm", "wide": "20mm 22mm"}
    margin_key = style.get("margin") or cfg.get("margin_default", "normal")
    padding = margin_map.get(margin_key, "16mm 18mm")
    if cfg.get("compact_density"):
        font_size = max(9.0, font_size - 0.5)
        line_spacing = min(line_spacing, 1.25)

    pi = resume_data.get("personal_info") or {}
    sections = [
        s for s in (resume_data.get("sections") or [])
        if s.get("is_visible", True)
    ]

    sidebar_pos = cfg.get("sidebar")

    # Left or Right Sidebar Layout
    if sidebar_pos in ("left", "right"):
        sb_bg = cfg.get("sidebar_bg", primary)
        sb_fg = cfg.get("sidebar_text", "#ffffff")
        light_sb = sb_fg.lower() in ("#ffffff", "#f8fafc", "white")
        sb_width = cfg.get("sidebar_width", "32%")

        sb_sections = [s for s in sections if s.get("section_type") in SIDEBAR_SECTION_TYPES]
        main_sections = [s for s in sections if s.get("section_type") not in SIDEBAR_SECTION_TYPES]

        contacts_list = [
            ("Email", pi.get("email")),
            ("Phone", pi.get("phone")),
            ("Location", pi.get("location")),
            ("LinkedIn", pi.get("linkedin")),
            ("GitHub", pi.get("github")),
            ("Portfolio", pi.get("portfolio")),
        ]
        contact_block = "".join(
            f'<div style="margin-bottom:4px;font-size:0.86em;word-break:break-word;">'
            f'<strong>{_esc(lbl)}:</strong> {_esc(val)}</div>'
            for lbl, val in contacts_list if val
        )

        monogram = ""
        if cfg.get("header_style") == "monogram-sidebar":
            monogram = (
                f'<div style="width:52px;height:52px;border-radius:50%;background:{accent};color:#fff;'
                f'display:flex;align-items:center;justify-content:center;font-weight:700;font-size:1.2em;'
                f'margin-bottom:10px;">{_initials(pi.get("full_name", ""))}</div>'
            )

        sb_header = ""
        main_header = ""
        if cfg.get("header_style") in ("sidebar-integrated", "monogram-sidebar"):
            hl_html = (
                f'<div style="font-size:0.95em;opacity:0.88;margin:3px 0 10px 0;">{_esc(pi.get("headline"))}</div>'
                if pi.get("headline")
                else '<div style="margin-bottom:10px;"></div>'
            )
            sb_header = (
                f'{monogram}'
                f'<div style="font-size:1.45em;font-weight:700;line-height:1.2;">{_esc(pi.get("full_name") or "Your Name")}</div>'
                f'{hl_html}'
                f'<div style="margin-bottom:14px;">{contact_block}</div>'
            )
        else:
            main_header = _render_header(pi, cfg, primary, accent)

        sb_html = "".join(
            f'<div style="margin-bottom:12px;">'
            f'{_render_section_heading(s.get("title", ""), cfg, primary, accent, light_text=light_sb)}'
            f'{_render_section_body(s, cfg, accent, light_text=light_sb)}'
            f'</div>'
            for s in sb_sections
        )
        main_html = "".join(
            f'<div style="margin-bottom:12px;">'
            f'{_render_section_heading(s.get("title", ""), cfg, primary, accent, light_text=False)}'
            f'{_render_section_body(s, cfg, accent, light_text=False)}'
            f'</div>'
            for s in main_sections
        )

        sidebar_col = (
            f'<div style="width:{sb_width};background:{sb_bg};color:{sb_fg};padding:16px 14px;'
            f'box-sizing:border-box;">{sb_header}{sb_html}</div>'
        )
        main_col = (
            f'<div style="flex:1;padding:16px 18px;box-sizing:border-box;">{main_html}</div>'
        )
        cols = f"{sidebar_col}{main_col}" if sidebar_pos == "left" else f"{main_col}{sidebar_col}"

        return (
            f'<div class="resume-sheet" style="font-family:\'{_esc(font)}\',Arial,sans-serif;'
            f'font-size:{font_size}pt;line-height:{line_spacing};color:#1e293b;text-align:{alignment};'
            f'background:#ffffff;">'
            f'{f"<div style=\"padding:16px 18px 0 18px;\">{main_header}</div>" if main_header else ""}'
            f'<div style="display:flex;align-items:stretch;min-height:265mm;">{cols}</div>'
            f'</div>'
        )

    # Swiss Gutter Grid Layout
    if sidebar_pos == "gutter":
        gw = cfg.get("gutter_width", "22%")
        s_style = cfg.get("section_style", "left-gutter-label")
        header_html = _render_header(pi, cfg, primary, accent)
        rows_list = []
        for s in sections:
            lbl = _esc(s.get("title", ""))
            if s_style == "left-gutter-pill":
                lbl_html = f'<span style="display:inline-block;padding:2px 8px;border-radius:4px;background:{accent}18;color:{primary};">{lbl}</span>'
            elif s_style == "left-gutter-accent":
                lbl_html = f'<span style="border-left:3px solid {accent};padding-left:6px;display:inline-block;">{lbl}</span>'
            else:
                lbl_html = lbl
            border_top = f"2px solid {primary}" if s_style == "left-gutter-rule" else "1px solid #e2e8f0"
            rows_list.append(
                f'<div style="display:flex;gap:14px;margin-bottom:12px;border-top:{border_top};padding-top:8px;">'
                f'<div style="width:{gw};font-weight:700;font-size:0.9em;color:{primary};text-transform:uppercase;">'
                f'{lbl_html}</div>'
                f'<div style="flex:1;">{_render_section_body(s, cfg, accent)}</div>'
                f'</div>'
            )
        rows = "".join(rows_list)
        return (
            f'<div class="resume-sheet" style="font-family:\'{_esc(font)}\',Arial,sans-serif;'
            f'font-size:{font_size}pt;line-height:{line_spacing};color:#1e293b;text-align:{alignment};'
            f'background:#ffffff;padding:{padding};box-sizing:border-box;">'
            f'{header_html}{rows}</div>'
        )

    # Single-column or Two-column-bottom
    header_html = _render_header(pi, cfg, primary, accent)
    if sidebar_pos == "bottom-grid":
        top_secs = [s for s in sections if s.get("section_type") not in SIDEBAR_SECTION_TYPES]
        bot_secs = [s for s in sections if s.get("section_type") in SIDEBAR_SECTION_TYPES]
        top_html = "".join(
            f'<div style="margin-bottom:12px;">'
            f'{_render_section_heading(s.get("title", ""), cfg, primary, accent)}'
            f'{_render_section_body(s, cfg, accent)}</div>'
            for s in top_secs
        )
        bot_html = (
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:8px;">'
            + "".join(
                f'<div>{_render_section_heading(s.get("title", ""), cfg, primary, accent)}'
                f'{_render_section_body(s, cfg, accent)}</div>'
                for s in bot_secs
            )
            + "</div>"
        )
        body_html = top_html + bot_html
    else:
        card_wrap_start = (
            '<div style="border:1px solid #e2e8f0;border-radius:8px;padding:10px 12px;margin-bottom:10px;background:#fafcff;">'
            if cfg.get("card_sections")
            else '<div style="margin-bottom:12px;">'
        )
        body_html = "".join(
            f'{card_wrap_start}'
            f'{_render_section_heading(s.get("title", ""), cfg, primary, accent)}'
            f'{_render_section_body(s, cfg, accent)}</div>'
            for s in sections
        )

    return (
        f'<div class="resume-sheet" style="font-family:\'{_esc(font)}\',Arial,sans-serif;'
        f'font-size:{font_size}pt;line-height:{line_spacing};color:#1e293b;text-align:{alignment};'
        f'background:#ffffff;padding:{padding};box-sizing:border-box;">'
        f'{header_html}{body_html}</div>'
    )
