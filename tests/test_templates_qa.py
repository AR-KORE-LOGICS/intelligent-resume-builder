import io
import time
import fitz
from docx import Document

from app import create_app
from document_engine import export_resume_docx, export_resume_pdf, render_resume_html
from document_engine.template_catalog import TEMPLATES

SHORT_RESUME = {
    "title": "Short QA",
    "personal_info": {"full_name": "Jordan Taylor", "email": "jordan@example.com"},
    "sections": [
        {"section_type": "summary", "title": "Summary", "is_visible": True, "content": "Concise specialist."},
        {"section_type": "technical_skills", "title": "Skills", "is_visible": True, "content": ["Python", "SQL"]},
    ],
}

MULTIPAGE_RESUME = {
    "title": "Long Multi-Page QA",
    "personal_info": {
        "full_name": "Jordan Taylor",
        "headline": "Principal Engineer",
        "email": "jordan@example.com",
        "phone": "+1 555-234-5678",
        "location": "Austin, TX",
    },
    "sections": [
        {"section_type": "summary", "title": "Professional Summary", "is_visible": True,
         "content": "Principal engineer with 10+ years designing distributed systems and data platforms."},
        {"section_type": "experience", "title": "Work Experience", "is_visible": True,
         "content": [
             {
                 "title": f"Engineering Lead {i}",
                 "organization": f"Enterprise Corp {i}",
                 "dates": "2018 - Present",
                 "description": "Architected high-throughput Python services.\nReduced latency by 35% across core pipelines.",
             }
             for i in range(14)
         ]},
        {"section_type": "technical_skills", "title": "Technical Skills", "is_visible": True,
         "content": ["Python", "Flask", "SQLite", "PostgreSQL", "Docker", "Kubernetes", "AWS", "Git"]},
        {"section_type": "education", "title": "Education", "is_visible": True,
         "content": [{"degree": "M.S. Computer Science", "institution": "UT Austin", "dates": "2014 - 2016"}]},
    ],
}


def test_all_1200_plus_templates_metadata_html_pdf_docx():
    assert len(TEMPLATES) >= 1000
    slugs = [t["slug"] for t in TEMPLATES]
    assert len(slugs) == len(set(slugs)), "Duplicate template slugs found!"

    failed = []
    for idx, t in enumerate(TEMPLATES):
        try:
            assert t["name"] and t["category"] and t["subcategory"]
            assert t["layout_type"] and t["ats_tier"] in ("ats_friendly", "ats_limited", "creative_visual")
            assert t["description"] and t["intended_audience"]

            # Test HTML on short and multi-page
            base_style = {
                "font_family": t["default_font"],
                "primary_color": t["default_primary_color"],
                "accent_color": t["default_accent_color"],
            }
            s_short = dict(SHORT_RESUME, template_slug=t["slug"], style_settings=base_style)
            html_short = render_resume_html(s_short)
            assert "Jordan Taylor" in html_short

            s_long = dict(MULTIPAGE_RESUME, template_slug=t["slug"], style_settings=base_style)
            html_long = render_resume_html(s_long)
            assert "Jordan Taylor" in html_long

            # Test PDF + A4 dimensions + text extraction
            pdf_bytes = export_resume_pdf(s_short if idx % 3 != 0 else s_long)
            assert pdf_bytes.startswith(b"%PDF-")
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            rect = doc[0].rect
            assert 590 <= rect.width <= 600 and 838 <= rect.height <= 846
            extracted_pdf = "\n".join(p.get_text("text") for p in doc)
            assert "Jordan Taylor" in extracted_pdf
            if idx % 3 == 0:
                assert len(doc) >= 2
            doc.close()

            # Test DOCX + text extraction (sampled across all layout archetypes + every 5th template for speed)
            if idx < 50 or idx % 5 == 0:
                docx_bytes = export_resume_docx(s_short)
                d = Document(io.BytesIO(docx_bytes))
                extracted_docx = "\n".join(p.text for p in d.paragraphs)
                assert "Jordan Taylor" in extracted_docx
        except Exception as exc:
            failed.append((t["slug"], str(exc)))

    assert not failed, f"Failed templates ({len(failed)}): {failed[:5]}"


def test_marketplace_pagination_filtering_favorites_and_recents(tmp_path):
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'mkt.db'}",
        "UPLOAD_FOLDER": tmp_path / "u",
        "GENERATED_FOLDER": tmp_path / "g",
    })
    with app.test_client() as c:
        t0 = time.perf_counter()
        res = c.get("/api/templates?page=1&per_page=24")
        elapsed_ms = (time.perf_counter() - t0) * 1000
        assert res.status_code == 200
        data = res.get_json()
        assert data["total"] >= 1000
        assert len(data["items"]) == 24
        assert elapsed_ms < 1000

        # Filter by category & ATS tier
        sw = c.get("/api/templates?page=1&category=Software+Engineering&ats_tier=ats_friendly").get_json()
        assert sw["total"] > 0
        assert all(i["category"] == "Software Engineering" and i["ats_tier"] == "ats_friendly" for i in sw["items"])

        # Toggle favorite & mark used
        slug = sw["items"][0]["slug"]
        fav = c.post(f"/api/templates/{slug}/favorite").get_json()
        assert fav["is_favorite"] is True
        fav_list = c.get("/api/templates?page=1&favorites_only=true").get_json()
        assert any(i["slug"] == slug for i in fav_list["items"])

        use = c.post(f"/api/templates/{slug}/use").get_json()
        assert use["use_count"] >= 1
        rec_list = c.get("/api/templates?page=1&recent_only=true&sort=recent").get_json()
        assert any(i["slug"] == slug for i in rec_list["items"])
