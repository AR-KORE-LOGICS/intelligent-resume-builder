from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    FrameBreak,
    HRFlowable,
    KeepTogether,
    NextPageTemplate,
    PageTemplate,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

from document_engine.template_catalog import get_template_meta

SIDEBAR_SECTION_TYPES = {
    "technical_skills",
    "soft_skills",
    "education",
    "certifications",
    "languages",
    "awards",
}


def _hex_to_color(hex_str: str, fallback: str = "#1e3a5f"):
    try:
        return colors.HexColor(hex_str or fallback)
    except Exception:
        return colors.HexColor(fallback)


def _rl_font(font_family: str) -> tuple[str, str]:
    low = (font_family or "").lower()
    if any(k in low for k in ("georgia", "times", "serif", "palatino")):
        return ("Times-Roman", "Times-Bold")
    if any(k in low for k in ("consolas", "courier", "mono")):
        return ("Courier", "Courier-Bold")
    return ("Helvetica", "Helvetica-Bold")


def _build_section_flowables(
    sec: dict,
    heading_style: ParagraphStyle,
    body_style: ParagraphStyle,
    bold_style: ParagraphStyle,
    bullet_style: ParagraphStyle,
    rule_color=None,
) -> list:
    items_flow = [Paragraph(escape(sec.get("title", "")), heading_style)]
    if rule_color is not None:
        items_flow.append(HRFlowable(width="100%", thickness=0.9, color=rule_color, spaceBefore=1, spaceAfter=4))

    stype = sec.get("section_type", "")
    content = sec.get("content")

    if stype == "summary":
        txt = content if isinstance(content, str) else " ".join(str(x) for x in (content or []))
        items_flow.append(Paragraph(escape(txt), body_style))
        items_flow.append(Spacer(1, 6))
        return [KeepTogether(items_flow)]

    if stype in ("technical_skills", "soft_skills", "languages"):
        if isinstance(content, str):
            vals = [content]
        elif isinstance(content, list):
            vals = [
                (x.get("name") or x.get("title") or "") if isinstance(x, dict) else str(x)
                for x in content
            ]
        else:
            vals = [str(content or "")]
        joined = ", ".join(v.strip() for v in vals if v and str(v).strip())
        if joined:
            items_flow.append(Paragraph(escape(joined), body_style))
        items_flow.append(Spacer(1, 6))
        return [KeepTogether(items_flow)]

    if isinstance(content, list):
        for entry in content:
            entry_flow = []
            if isinstance(entry, str):
                entry_flow.append(Paragraph(escape(entry), body_style))
            elif isinstance(entry, dict):
                if stype == "education":
                    deg = entry.get("degree") or entry.get("title") or ""
                    inst = entry.get("institution") or entry.get("organization") or ""
                    dates = entry.get("dates") or ""
                    gpa = entry.get("gpa") or ""
                    header_line = f"<b>{escape(deg)}</b>"
                    if dates:
                        header_line += f"  <font color='#64748b'>({escape(dates)})</font>"
                    entry_flow.append(Paragraph(header_line, body_style))
                    sub = " | ".join(x for x in [inst, f"GPA: {gpa}" if gpa else ""] if x)
                    if sub:
                        entry_flow.append(Paragraph(escape(sub), body_style))
                elif stype in ("certifications", "achievements", "awards", "publications", "additional"):
                    title = entry.get("title") or entry.get("name") or ""
                    details = entry.get("details") or entry.get("issuer") or entry.get("date") or ""
                    line = f"<b>{escape(title)}</b>" + (f" — {escape(details)}" if details else "")
                    entry_flow.append(Paragraph(line, body_style))
                else:
                    title = entry.get("title") or entry.get("role") or entry.get("name") or ""
                    org = entry.get("organization") or entry.get("company") or entry.get("tech_stack") or ""
                    dates = entry.get("dates") or ""
                    line = f"<b>{escape(title)}</b>"
                    if org:
                        line += f" | {escape(org)}"
                    if dates:
                        line += f"  <font color='#64748b'>({escape(dates)})</font>"
                    entry_flow.append(Paragraph(line, bold_style))
                    desc = entry.get("description") or ""
                    bullets = (
                        [str(b).strip() for b in desc if str(b).strip()]
                        if isinstance(desc, list)
                        else [l.lstrip("•-* ").strip() for l in str(desc).splitlines() if l.strip()]
                    )
                    for b in bullets:
                        entry_flow.append(Paragraph(f"&bull; {escape(b)}", bullet_style))
            entry_flow.append(Spacer(1, 4))
            items_flow.append(KeepTogether(entry_flow))

    items_flow.append(Spacer(1, 4))
    return items_flow


def export_resume_pdf(resume_data: dict, output_path: str | None = None) -> bytes:
    """Generate an A4 PDF from structured resume data (supports single-column and multi-page sidebar layouts)."""
    buf = BytesIO()
    tpl = get_template_meta(resume_data.get("template_slug", "professional-clean"))
    cfg = tpl["config"]
    style = resume_data.get("style_settings") or {}

    font_reg, font_bold = _rl_font(style.get("font_family") or tpl["default_font"])
    font_size = float(style.get("font_size") or 10.0)
    primary = _hex_to_color(style.get("primary_color") or tpl["default_primary_color"])
    accent = _hex_to_color(style.get("accent_color") or tpl["default_accent_color"])
    margin_mm = {"compact": 12, "normal": 16, "wide": 21}.get(style.get("margin", "normal"), 16)
    m = margin_mm * mm

    base = getSampleStyleSheet()
    name_style = ParagraphStyle(
        "ResName", parent=base["Normal"], fontName=font_bold, fontSize=font_size + 8,
        leading=font_size + 11, textColor=primary, spaceAfter=2,
    )
    headline_style = ParagraphStyle(
        "ResHeadline", parent=base["Normal"], fontName=font_bold, fontSize=font_size + 1,
        leading=font_size + 4, textColor=accent, spaceAfter=3,
    )
    contact_style = ParagraphStyle(
        "ResContact", parent=base["Normal"], fontName=font_reg, fontSize=font_size - 1,
        leading=font_size + 2, textColor=colors.HexColor("#475569"), spaceAfter=6,
    )
    heading_style = ParagraphStyle(
        "ResSecHead", parent=base["Normal"], fontName=font_bold, fontSize=font_size + 1,
        leading=font_size + 4, textColor=primary, spaceBefore=4, spaceAfter=2,
    )
    body_style = ParagraphStyle(
        "ResBody", parent=base["Normal"], fontName=font_reg, fontSize=font_size,
        leading=font_size * 1.35, textColor=colors.HexColor("#1e293b"),
    )
    bold_style = ParagraphStyle(
        "ResItemHead", parent=body_style, fontName=font_reg, spaceAfter=1,
    )
    bullet_style = ParagraphStyle(
        "ResBullet", parent=body_style, leftIndent=12, firstLineIndent=-8, spaceAfter=1,
    )

    pi = resume_data.get("personal_info") or {}
    header_flow = [Paragraph(escape(pi.get("full_name") or "Your Name"), name_style)]
    if pi.get("headline"):
        header_flow.append(Paragraph(escape(pi["headline"]), headline_style))
    contacts = [pi.get(k) for k in ("email", "phone", "location", "linkedin", "github", "portfolio") if pi.get(k)]
    if contacts:
        header_flow.append(Paragraph(" &bull; ".join(escape(c) for c in contacts), contact_style))
    header_flow.append(HRFlowable(width="100%", thickness=1.5, color=primary, spaceAfter=6))

    sections = [s for s in (resume_data.get("sections") or []) if s.get("is_visible", True)]
    sidebar_pos = cfg.get("sidebar")

    if sidebar_pos in ("left", "right") and len(sections) > 1:
        page_w, page_h = A4
        inner_w = page_w - 2 * m
        header_h = 34 * mm
        body_h = page_h - 2 * m - header_h
        sb_w = inner_w * 0.33
        gap = 5 * mm
        main_w = inner_w - sb_w - gap

        if sidebar_pos == "left":
            sb_x = m
            main_x = m + sb_w + gap
        else:
            main_x = m
            sb_x = m + main_w + gap

        sb_bg_hex = cfg.get("sidebar_bg", "#f8fafc")
        # For PDF, use a soft tinted sidebar background so dark primary text stays high-contrast
        is_dark_sb = sb_bg_hex.lower() in ("#1e3a5f", "#0f172a", "#1e293b", "#0f2942", "#115e59", "#134e4a", "#14532d", "#4c0519", "#1e1b4b", "#164e63", "#155e75", "#1f2937")
        pdf_sb_bg = "#f1f5f9" if is_dark_sb else sb_bg_hex

        def draw_sb_bg(canvas, doc_obj):
            canvas.saveState()
            canvas.setFillColor(_hex_to_color(pdf_sb_bg, "#f8fafc"))
            canvas.rect(sb_x - 2 * mm, m, sb_w + 4 * mm, body_h, stroke=0, fill=1)
            if is_dark_sb:
                canvas.setFillColor(primary)
                canvas.rect(sb_x - 2 * mm, m, 1.5 * mm, body_h, stroke=0, fill=1)
            canvas.restoreState()

        f_header = Frame(m, page_h - m - header_h, inner_w, header_h, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        f_sb = Frame(sb_x, m, sb_w, body_h, leftPadding=4, rightPadding=4, topPadding=4, bottomPadding=4)
        f_main = Frame(main_x, m, main_w, body_h, leftPadding=4, rightPadding=4, topPadding=4, bottomPadding=4)
        f_full = Frame(m, m, inner_w, page_h - 2 * m, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

        doc = BaseDocTemplate(
            output_path or buf,
            pagesize=A4,
            title=resume_data.get("title", "Resume"),
            pageTemplates=[
                PageTemplate(id="TwoCol", frames=[f_header, f_sb, f_main], onPage=draw_sb_bg),
                PageTemplate(id="FullPage", frames=[f_full]),
            ],
        )

        sb_secs = [s for s in sections if s.get("section_type") in SIDEBAR_SECTION_TYPES]
        main_secs = [s for s in sections if s.get("section_type") not in SIDEBAR_SECTION_TYPES]

        story = list(header_flow)
        story.append(FrameBreak())
        for s in sb_secs:
            story.extend(_build_section_flowables(s, heading_style, body_style, bold_style, bullet_style, accent))
        story.append(FrameBreak())
        story.append(NextPageTemplate("FullPage"))
        for s in main_secs:
            story.extend(_build_section_flowables(s, heading_style, body_style, bold_style, bullet_style, primary))

        doc.build(story)
    else:
        doc = SimpleDocTemplate(
            output_path or buf,
            pagesize=A4,
            leftMargin=m,
            rightMargin=m,
            topMargin=m,
            bottomMargin=m,
            title=resume_data.get("title", "Resume"),
        )
        story = list(header_flow)
        for s in sections:
            story.extend(_build_section_flowables(s, heading_style, body_style, bold_style, bullet_style, accent))
        doc.build(story)

    if output_path:
        with open(output_path, "rb") as f:
            return f.read()
    return buf.getvalue()


def export_cover_letter_pdf(cl_data: dict, output_path: str | None = None) -> bytes:
    """Generate an A4 PDF for a Cover Letter."""
    buf = BytesIO()
    style = cl_data.get("style_settings") or {}
    font_reg, font_bold = _rl_font(style.get("font_family") or "Georgia")
    font_size = float(style.get("font_size") or 11.0)
    primary = _hex_to_color(style.get("primary_color") or "#1e3a5f")

    doc = SimpleDocTemplate(
        output_path or buf,
        pagesize=A4,
        leftMargin=22 * mm,
        rightMargin=22 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title=cl_data.get("title", "Cover Letter"),
    )

    base = getSampleStyleSheet()
    name_style = ParagraphStyle(
        "CLName", parent=base["Normal"], fontName=font_bold, fontSize=font_size + 6,
        leading=font_size + 9, textColor=primary, spaceAfter=3,
    )
    meta_style = ParagraphStyle(
        "CLMeta", parent=base["Normal"], fontName=font_reg, fontSize=font_size - 1,
        leading=font_size + 3, textColor=colors.HexColor("#475569"), spaceAfter=10,
    )
    body_style = ParagraphStyle(
        "CLBody", parent=base["Normal"], fontName=font_reg, fontSize=font_size,
        leading=font_size * 1.5, textColor=colors.HexColor("#1e293b"), spaceAfter=10,
    )

    sender = cl_data.get("sender_info") or {}
    story = [Paragraph(escape(sender.get("full_name") or "Your Name"), name_style)]
    contacts = " &bull; ".join(
        escape(str(sender.get(k))) for k in ("email", "phone", "location") if sender.get(k)
    )
    if contacts:
        story.append(Paragraph(contacts, meta_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=primary, spaceAfter=14))

    story.append(Paragraph(date.today().strftime("%B %d, %Y"), meta_style))
    recipient = cl_data.get("recipient_name") or "Hiring Manager"
    rec_lines = [f"<b>{escape(recipient)}</b>"]
    if cl_data.get("recipient_title"):
        rec_lines.append(escape(cl_data["recipient_title"]))
    if cl_data.get("company_name"):
        rec_lines.append(escape(cl_data["company_name"]))
    story.append(Paragraph("<br/>".join(rec_lines), body_style))

    story.append(Paragraph(f"Dear {escape(recipient)},", body_style))
    for p in cl_data.get("paragraphs") or []:
        if str(p).strip():
            story.append(Paragraph(escape(str(p)), body_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph(f"Sincerely,<br/><br/><b>{escape(sender.get('full_name') or 'Your Name')}</b>", body_style))

    doc.build(story)
    if output_path:
        with open(output_path, "rb") as f:
            return f.read()
    return buf.getvalue()
