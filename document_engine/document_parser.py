import re
from pathlib import Path
import fitz  # PyMuPDF
from docx import Document

SECTION_HEADING_MAP = {
    "summary": "summary",
    "professional summary": "summary",
    "profile": "summary",
    "objective": "summary",
    "about me": "summary",
    "education": "education",
    "academic background": "education",
    "qualifications": "education",
    "technical skills": "technical_skills",
    "skills": "technical_skills",
    "core competencies": "technical_skills",
    "technologies": "technical_skills",
    "soft skills": "soft_skills",
    "interpersonal skills": "soft_skills",
    "projects": "projects",
    "key projects": "projects",
    "academic projects": "projects",
    "internships": "internships",
    "internship": "internships",
    "experience": "experience",
    "work experience": "experience",
    "professional experience": "experience",
    "employment history": "experience",
    "certifications": "certifications",
    "certificates": "certifications",
    "licenses": "certifications",
    "achievements": "achievements",
    "accomplishments": "achievements",
    "awards": "awards",
    "honors": "awards",
    "languages": "languages",
    "publications": "publications",
    "research": "publications",
    "volunteer": "volunteer",
    "volunteer experience": "volunteer",
    "volunteering": "volunteer",
    "additional information": "additional",
    "interests": "additional",
}

DEFAULT_SECTION_TITLES = {
    "summary": "Professional Summary",
    "education": "Education",
    "technical_skills": "Technical Skills",
    "soft_skills": "Soft Skills",
    "projects": "Projects",
    "internships": "Internships",
    "experience": "Work Experience",
    "certifications": "Certifications",
    "achievements": "Achievements",
    "awards": "Awards",
    "languages": "Languages",
    "publications": "Publications",
    "volunteer": "Volunteer Experience",
    "additional": "Additional Information",
}


class DocumentParser:
    """Parses uploaded PDF and DOCX resumes into a structured resume dictionary."""

    def parse_file(self, file_path: str | Path) -> dict:
        path = Path(file_path)
        ext = path.suffix.lower()
        if ext == ".pdf":
            return self._parse_pdf(path)
        if ext == ".docx":
            return self._parse_docx(path)
        raise ValueError(f"Unsupported file format: {ext}. Please upload a PDF or DOCX file.")

    def _parse_pdf(self, path: Path) -> dict:
        doc = fitz.open(str(path))
        pages_text = []
        for page in doc:
            pages_text.append(page.get_text("text"))
        page_count = len(doc)
        doc.close()

        raw_text = "\n".join(pages_text).strip()
        if len(re.sub(r"\s+", "", raw_text)) < 30:
            return {
                "success": False,
                "is_scanned": True,
                "page_count": page_count,
                "raw_text": raw_text,
                "error": (
                    "This PDF appears to be scanned or image-based (no selectable text was found). "
                    "Please enter your resume details manually or upload a text-based PDF/DOCX file."
                ),
            }

        structured = self._structure_text(raw_text, path.stem)
        structured["success"] = True
        structured["is_scanned"] = False
        structured["page_count"] = page_count
        structured["raw_text"] = raw_text
        return structured

    def _parse_docx(self, path: Path) -> dict:
        doc = Document(str(path))
        lines = []
        for para in doc.paragraphs:
            if para.text.strip():
                lines.append(para.text.strip())
        for table in doc.tables:
            for row in table.rows:
                row_cells = [c.text.strip() for c in row.cells if c.text.strip()]
                if row_cells:
                    lines.append(" | ".join(dict.fromkeys(row_cells)))

        raw_text = "\n".join(lines).strip()
        if not raw_text:
            return {
                "success": False,
                "is_scanned": False,
                "error": "No readable text was found in this DOCX file. You can enter your details manually.",
            }

        structured = self._structure_text(raw_text, path.stem)
        structured["success"] = True
        structured["is_scanned"] = False
        structured["raw_text"] = raw_text
        return structured

    def _structure_text(self, raw_text: str, fallback_title: str) -> dict:
        lines = [l.strip() for l in raw_text.splitlines() if l.strip()]

        # Extract contact info from top lines + full text
        email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", raw_text)
        phone_match = re.search(r"(?:\+?\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}", raw_text)
        linkedin_match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[\w-]+", raw_text, re.I)
        github_match = re.search(r"(?:https?://)?(?:www\.)?github\.com/[\w-]+", raw_text, re.I)

        full_name = ""
        headline = ""
        header_end_idx = 0
        for idx, line in enumerate(lines[:6]):
            clean_low = line.lower().strip(":- ")
            if clean_low in SECTION_HEADING_MAP:
                header_end_idx = idx
                break
            if not full_name and not re.search(r"[@\d]|linkedin|github|http", line, re.I) and len(line.split()) <= 5:
                full_name = line
            elif full_name and not headline and not re.search(r"[@]|http", line, re.I) and len(line.split()) <= 10:
                if not re.search(r"\d{3}", line):
                    headline = line
            header_end_idx = idx + 1

        personal_info = {
            "full_name": full_name,
            "headline": headline,
            "email": email_match.group(0) if email_match else "",
            "phone": phone_match.group(0) if phone_match else "",
            "location": "",
            "linkedin": linkedin_match.group(0) if linkedin_match else "",
            "github": github_match.group(0) if github_match else "",
            "portfolio": "",
        }

        # Group remaining lines into sections
        sections_buckets: dict[str, list[str]] = {}
        current_type = None

        for line in lines[header_end_idx:]:
            normalized_heading = re.sub(r"[:\-_|]+$", "", line).strip().lower()
            if normalized_heading in SECTION_HEADING_MAP and len(line.split()) <= 5:
                current_type = SECTION_HEADING_MAP[normalized_heading]
                sections_buckets.setdefault(current_type, [])
            else:
                if current_type is None:
                    current_type = "summary"
                    sections_buckets.setdefault(current_type, [])
                sections_buckets[current_type].append(line)

        sections = []
        order = 0
        for sec_type, sec_lines in sections_buckets.items():
            if not sec_lines:
                continue
            content = self._convert_lines_to_section_content(sec_type, sec_lines)
            sections.append({
                "section_type": sec_type,
                "title": DEFAULT_SECTION_TITLES.get(sec_type, sec_type.replace("_", " ").title()),
                "sort_order": order,
                "is_visible": True,
                "content": content,
            })
            order += 1

        return {
            "title": f"{full_name} - Imported Resume" if full_name else f"{fallback_title} (Imported)",
            "personal_info": personal_info,
            "sections": sections,
        }

    def _convert_lines_to_section_content(self, sec_type: str, lines: list[str]):
        if sec_type == "summary":
            return " ".join(lines)

        if sec_type in ("technical_skills", "soft_skills", "languages"):
            joined = ", ".join(lines)
            items = [s.strip("•-* ") for s in re.split(r"[,;|•]", joined) if s.strip("•-* ")]
            return items

        if sec_type in ("certifications", "achievements", "awards", "publications", "additional"):
            return [{"title": l.lstrip("•-* "), "details": ""} for l in lines if l.strip()]

        if sec_type == "education":
            entries = []
            for l in lines:
                clean = l.lstrip("•-* ").strip()
                if not entries or re.search(r"\b(?:bachelor|master|b\.?tech|b\.?s|m\.?s|ph\.?d|university|college|institute|school)\b", clean, re.I):
                    entries.append({
                        "degree": clean,
                        "institution": "",
                        "dates": "",
                        "gpa": "",
                    })
                else:
                    if not entries[-1]["institution"]:
                        entries[-1]["institution"] = clean
                    else:
                        entries[-1]["dates"] = (entries[-1]["dates"] + " " + clean).strip()
            return entries

        # Experience, internships, projects, volunteer
        entries = []
        current = None
        for l in lines:
            is_bullet = l.startswith(("•", "-", "*", "–"))
            clean = l.lstrip("•-*– ").strip()
            if not is_bullet and (current is None or len(clean.split()) <= 10):
                if current:
                    entries.append(current)
                current = {
                    "title": clean,
                    "organization": "",
                    "dates": "",
                    "description": "",
                }
            else:
                if current is None:
                    current = {"title": "Details", "organization": "", "dates": "", "description": ""}
                current["description"] = (
                    (current["description"] + "\n" + clean).strip()
                    if current["description"]
                    else clean
                )
        if current:
            entries.append(current)
        return entries
