from datetime import date
from io import BytesIO
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

from document_engine.template_catalog import get_template_meta


def _rgb(hex_str: str, fallback: str = "#1e3a5f") -> RGBColor:
    h = (hex_str or fallback).lstrip("#")
    if len(h) != 6:
        h = fallback.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _add_bottom_border(paragraph, hex_color: str = "1e3a5f"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), hex_color.lstrip("#"))
    pBdr.append(bottom)
    pPr.append(pBdr)


def export_resume_docx(resume_data: dict, output_path: str | None = None) -> bytes:
    """Generate an A4 DOCX resume from structured resume data."""
    doc = Document()
    tpl = get_template_meta(resume_data.get("template_slug", "professional-clean"))
    style = resume_data.get("style_settings") or {}

    font_name = style.get("font_family") or tpl["default_font"] or "Calibri"
    font_size = float(style.get("font_size") or 10.5)
    primary_hex = style.get("primary_color") or tpl["default_primary_color"]
    accent_hex = style.get("accent_color") or tpl["default_accent_color"]
    primary_rgb = _rgb(primary_hex)
    accent_rgb = _rgb(accent_hex)

    margin_mm = {"compact": 12, "normal": 16, "wide": 21}.get(style.get("margin", "normal"), 16)
    for section in doc.sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(margin_mm)
        section.bottom_margin = Mm(margin_mm)
        section.left_margin = Mm(margin_mm)
        section.right_margin = Mm(margin_mm)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = font_name
    normal_style.font.size = Pt(font_size)

    pi = resume_data.get("personal_info") or {}

    # Header
    p_name = doc.add_paragraph()
    p_name.paragraph_format.space_after = Pt(2)
    r_name = p_name.add_run(pi.get("full_name") or "Your Name")
    r_name.bold = True
    r_name.font.size = Pt(font_size + 8)
    r_name.font.color.rgb = primary_rgb

    if pi.get("headline"):
        p_head = doc.add_paragraph()
        p_head.paragraph_format.space_after = Pt(2)
        r_head = p_head.add_run(pi["headline"])
        r_head.bold = True
        r_head.font.size = Pt(font_size + 1)
        r_head.font.color.rgb = accent_rgb

    contacts = [pi.get(k) for k in ("email", "phone", "location", "linkedin", "github", "portfolio") if pi.get(k)]
    if contacts:
        p_c = doc.add_paragraph()
        p_c.paragraph_format.space_after = Pt(6)
        r_c = p_c.add_run(" • ".join(contacts))
        r_c.font.size = Pt(max(8.5, font_size - 1))
        r_c.font.color.rgb = RGBColor(71, 85, 105)
        _add_bottom_border(p_c, primary_hex)
    else:
        _add_bottom_border(p_name, primary_hex)

    # Sections
    for sec in resume_data.get("sections") or []:
        if not sec.get("is_visible", True):
            continue
        p_sec = doc.add_paragraph()
        p_sec.paragraph_format.space_before = Pt(8)
        p_sec.paragraph_format.space_after = Pt(4)
        p_sec.paragraph_format.keep_with_next = True
        r_sec = p_sec.add_run((sec.get("title") or "").upper())
        r_sec.bold = True
        r_sec.font.size = Pt(font_size + 1)
        r_sec.font.color.rgb = primary_rgb
        _add_bottom_border(p_sec, accent_hex)

        stype = sec.get("section_type", "")
        content = sec.get("content")

        if stype == "summary":
            txt = content if isinstance(content, str) else " ".join(str(x) for x in (content or []))
            p = doc.add_paragraph(txt)
            p.paragraph_format.space_after = Pt(4)
            continue

        if stype in ("technical_skills", "soft_skills", "languages"):
            if isinstance(content, str):
                vals = [content]
            elif isinstance(content, list):
                vals = [(x.get("name") or x.get("title") or "") if isinstance(x, dict) else str(x) for x in content]
            else:
                vals = []
            joined = ", ".join(v.strip() for v in vals if v and str(v).strip())
            if joined:
                p = doc.add_paragraph(joined)
                p.paragraph_format.space_after = Pt(4)
            continue

        if isinstance(content, list):
            for entry in content:
                if isinstance(entry, str):
                    doc.add_paragraph(entry)
                    continue
                if not isinstance(entry, dict):
                    continue

                if stype == "education":
                    p = doc.add_paragraph()
                    p.paragraph_format.space_after = Pt(3)
                    r = p.add_run(entry.get("degree") or entry.get("title") or "")
                    r.bold = True
                    if entry.get("dates"):
                        p.add_run(f" ({entry['dates']})")
                    sub = " | ".join(
                        x for x in [entry.get("institution") or "", f"GPA: {entry['gpa']}" if entry.get("gpa") else ""] if x
                    )
                    if sub:
                        p2 = doc.add_paragraph(sub)
                        p2.paragraph_format.space_after = Pt(3)
                elif stype in ("certifications", "achievements", "awards", "publications", "additional"):
                    p = doc.add_paragraph()
                    p.paragraph_format.space_after = Pt(2)
                    r = p.add_run(entry.get("title") or entry.get("name") or "")
                    r.bold = True
                    det = entry.get("details") or entry.get("issuer") or entry.get("date") or ""
                    if det:
                        p.add_run(f" — {det}")
                else:
                    p = doc.add_paragraph()
                    p.paragraph_format.space_after = Pt(2)
                    p.paragraph_format.keep_with_next = True
                    r = p.add_run(entry.get("title") or entry.get("role") or entry.get("name") or "")
                    r.bold = True
                    org = entry.get("organization") or entry.get("company") or entry.get("tech_stack") or ""
                    if org:
                        p.add_run(f" | {org}")
                    if entry.get("dates"):
                        p.add_run(f" ({entry['dates']})")

                    desc = entry.get("description") or ""
                    bullets = (
                        [str(b).strip() for b in desc if str(b).strip()]
                        if isinstance(desc, list)
                        else [l.lstrip("•-* ").strip() for l in str(desc).splitlines() if l.strip()]
                    )
                    for b in bullets:
                        bp = doc.add_paragraph(b, style="List Bullet")
                        bp.paragraph_format.space_after = Pt(1)

    if output_path:
        doc.save(output_path)
        with open(output_path, "rb") as f:
            return f.read()
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


def export_cover_letter_docx(cl_data: dict, output_path: str | None = None) -> bytes:
    """Generate an A4 DOCX Cover Letter."""
    doc = Document()
    style = cl_data.get("style_settings") or {}
    font_name = style.get("font_family") or "Georgia"
    font_size = float(style.get("font_size") or 11.0)
    primary_hex = style.get("primary_color") or "#1e3a5f"
    primary_rgb = _rgb(primary_hex)

    for section in doc.sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(20)
        section.bottom_margin = Mm(20)
        section.left_margin = Mm(22)
        section.right_margin = Mm(22)

    doc.styles["Normal"].font.name = font_name
    doc.styles["Normal"].font.size = Pt(font_size)

    sender = cl_data.get("sender_info") or {}
    p_name = doc.add_paragraph()
    r = p_name.add_run(sender.get("full_name") or "Your Name")
    r.bold = True
    r.font.size = Pt(font_size + 6)
    r.font.color.rgb = primary_rgb

    contacts = " • ".join(str(sender.get(k)) for k in ("email", "phone", "location") if sender.get(k))
    if contacts:
        p_c = doc.add_paragraph(contacts)
        _add_bottom_border(p_c, primary_hex)
    else:
        _add_bottom_border(p_name, primary_hex)

    doc.add_paragraph(date.today().strftime("%B %d, %Y"))

    recipient = cl_data.get("recipient_name") or "Hiring Manager"
    p_rec = doc.add_paragraph()
    r_rec = p_rec.add_run(recipient)
    r_rec.bold = True
    if cl_data.get("recipient_title"):
        p_rec.add_run(f"\n{cl_data['recipient_title']}")
    if cl_data.get("company_name"):
        p_rec.add_run(f"\n{cl_data['company_name']}")

    doc.add_paragraph(f"Dear {recipient},")
    for para_text in cl_data.get("paragraphs") or []:
        if str(para_text).strip():
            doc.add_paragraph(str(para_text))

    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.space_before = Pt(12)
    p_sig.add_run("Sincerely,\n\n")
    r_sig = p_sig.add_run(sender.get("full_name") or "Your Name")
    r_sig.bold = True

    if output_path:
        doc.save(output_path)
        with open(output_path, "rb") as f:
            return f.read()
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()
