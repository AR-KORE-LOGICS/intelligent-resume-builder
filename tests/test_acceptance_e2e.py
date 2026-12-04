import io
import json
import fitz
from docx import Document

from app import create_app
from document_engine import export_resume_docx, export_resume_pdf, render_resume_html
from document_engine.template_catalog import TEMPLATE_CATEGORIES, TEMPLATES


def _client_for(tmp_path, name="e2e.db"):
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / name}",
        "UPLOAD_FOLDER": tmp_path / "uploads",
        "GENERATED_FOLDER": tmp_path / "generated",
    })
    return app.test_client()


def test_scenario_a_fresher_workflow(tmp_path):
    """Scenario A: Fresher profile -> education/skills/projects -> fresher template -> JD ATS -> PDF/DOCX."""
    c = _client_for(tmp_path, "scen_a.db")
    assert c.put("/api/profile", json={
        "full_name": "Priya Nair",
        "headline": "Computer Science Graduate",
        "email": "priya.nair@example.com",
        "phone": "+1 555-301-1122",
        "location": "San Jose, CA",
    }).status_code == 200

    resume_payload = {
        "title": "Priya Nair Fresher Resume",
        "template_slug": "fresher-launchpad",
        "personal_info": {
            "full_name": "Priya Nair",
            "headline": "Computer Science Graduate",
            "email": "priya.nair@example.com",
            "phone": "+1 555-301-1122",
            "location": "San Jose, CA",
        },
        "sections": [
            {"section_type": "education", "title": "Education", "is_visible": True,
             "content": [{"degree": "B.Tech Computer Science", "institution": "State University", "dates": "2021-2025", "gpa": "3.9"}]},
            {"section_type": "technical_skills", "title": "Technical Skills", "is_visible": True,
             "content": ["Python", "Flask", "SQL", "Git", "HTML5", "CSS3"]},
            {"section_type": "projects", "title": "Projects", "is_visible": True,
             "content": [{"title": "Campus Event Portal", "organization": "Python, Flask, SQLite", "dates": "2024",
                          "description": "Built a student event registration portal with SQLite."}]},
        ],
    }
    res = c.post("/api/resumes", json=resume_payload)
    assert res.status_code == 201
    rid = res.get_json()["id"]

    jd = "Hiring Entry-Level Software Engineer. Required: Python, Flask, SQL, Git. Preferred: Docker."
    match_res = c.post("/api/intelligence/match", json={"resume": res.get_json(), "job_description": jd})
    assert match_res.status_code == 200
    mdata = match_res.get_json()
    assert mdata["match"]["compatibility_percentage"] > 20
    assert "python" in mdata["match"]["matching_skills"]
    assert "docker" in mdata["match"]["missing_keywords"]

    pdf_r = c.get(f"/api/resumes/{rid}/export/pdf")
    docx_r = c.get(f"/api/resumes/{rid}/export/docx")
    assert pdf_r.status_code == 200 and pdf_r.data.startswith(b"%PDF-")
    assert docx_r.status_code == 200 and len(docx_r.data) > 2000


def test_scenario_b_experienced_upload_redesign_customize(tmp_path):
    """Scenario B: Upload DOCX -> redesign template -> reorder sections -> customize -> verify original untouched."""
    c = _client_for(tmp_path, "scen_b.db")
    d = Document()
    d.add_paragraph("Marcus Vance")
    d.add_paragraph("marcus.vance@example.com | +1 555-777-8899")
    d.add_paragraph("Professional Summary")
    d.add_paragraph("Senior Systems Architect with 8 years of experience in Python, AWS, and Docker.")
    d.add_paragraph("Technical Skills")
    d.add_paragraph("Python, AWS, Docker, Kubernetes, PostgreSQL")
    d.add_paragraph("Work Experience")
    d.add_paragraph("Principal Engineer at CloudGrid")
    d.add_paragraph("• Architected microservices on AWS and Kubernetes.")
    buf = io.BytesIO()
    d.save(buf)
    buf.seek(0)

    up = c.post("/api/resumes/upload", data={"file": (buf, "marcus.docx")}, content_type="multipart/form-data")
    assert up.status_code == 201
    orig = up.get_json()["resume"]
    orig_id = orig["id"]

    # Redesign with another template & reorder sections
    orig["template_slug"] = "senior-impact"
    orig["sections"].reverse()
    upd = c.put(f"/api/resumes/{orig_id}", json=orig)
    assert upd.status_code == 200
    orig_snapshot_before_cust = upd.get_json()

    # Customize for a specific job
    cust = c.post("/api/intelligence/customize", json={
        "resume_id": orig_id,
        "job_title": "Cloud Architect",
        "company_name": "Nimbus",
        "job_description": "Seeking Cloud Architect with AWS, Kubernetes, Docker, and Python.",
    })
    assert cust.status_code == 201
    cust_resume = cust.get_json()["saved_resume"]
    assert cust_resume["id"] != orig_id
    assert cust_resume["parent_resume_id"] == orig_id

    # Verify original untouched
    orig_after = c.get(f"/api/resumes/{orig_id}").get_json()
    assert orig_after["title"] == orig_snapshot_before_cust["title"]
    assert orig_after["is_customized"] is False


def test_scenario_c_multiple_job_applications(tmp_path):
    """Scenario C: 1 original resume -> 5 separate customized versions -> all independent."""
    c = _client_for(tmp_path, "scen_c.db")
    orig = c.post("/api/resumes", json={
        "title": "Master Engineering Resume",
        "personal_info": {"full_name": "Elena Rostova", "email": "elena@example.com"},
        "sections": [
            {"section_type": "technical_skills", "title": "Skills", "is_visible": True,
             "content": ["Python", "Flask", "React", "SQL", "Docker", "AWS", "scikit-learn"]},
            {"section_type": "experience", "title": "Experience", "is_visible": True,
             "content": [
                 {"title": "Full Stack Engineer", "organization": "WebCo", "dates": "2022-2024", "description": "Built React and Flask apps."},
                 {"title": "Data Engineer", "organization": "DataCo", "dates": "2020-2022", "description": "Built Python and scikit-learn ETL pipelines."},
             ]},
        ],
    }).get_json()
    orig_id = orig["id"]

    jobs = [
        ("Backend Engineer", "Alpha", "Python, Flask, SQL, Docker"),
        ("Frontend Engineer", "Beta", "React, JavaScript, HTML5, CSS3"),
        ("Data Scientist", "Gamma", "Python, scikit-learn, SQL"),
        ("Cloud Engineer", "Delta", "AWS, Docker, Python"),
        ("Full Stack Dev", "Epsilon", "React, Python, Flask, SQL"),
    ]
    cust_ids = []
    for title, comp, jd in jobs:
        r = c.post("/api/intelligence/customize", json={
            "resume_id": orig_id,
            "job_title": title,
            "company_name": comp,
            "job_description": jd,
        })
        assert r.status_code == 201
        cust_ids.append(r.get_json()["saved_resume"]["id"])

    assert len(set(cust_ids)) == 5
    all_res = c.get("/api/resumes").get_json()
    assert len(all_res) == 6  # 1 original + 5 customized


def test_scenario_d_cover_letter_workflow(tmp_path):
    """Scenario D: Existing resume -> generate cover letter -> edit -> change template -> PDF/DOCX."""
    c = _client_for(tmp_path, "scen_d.db")
    rid = c.post("/api/resumes", json={
        "title": "Base Resume",
        "personal_info": {"full_name": "Liam Chen", "email": "liam@example.com"},
        "sections": [{"section_type": "technical_skills", "title": "Skills", "is_visible": True, "content": ["Python", "SQL"]}],
    }).get_json()["id"]

    gen = c.post("/api/cover-letters/generate", json={
        "resume_id": rid,
        "job_title": "Data Analyst",
        "company_name": "InsightCorp",
        "job_description": "Python and SQL required.",
        "template_slug": "technical",
    }).get_json()

    created = c.post("/api/cover-letters", json={
        "title": "InsightCorp CL",
        "resume_id": rid,
        "template_slug": "technical",
        "job_title": "Data Analyst",
        "company_name": "InsightCorp",
        "sender_info": gen["sender_info"],
        "paragraphs": gen["paragraphs"],
    }).get_json()
    cid = created["id"]

    # Edit content & change template
    created["template_slug"] = "corporate"
    created["paragraphs"][0] = "Edited opening paragraph for InsightCorp."
    assert c.put(f"/api/cover-letters/{cid}", json=created).status_code == 200
    assert c.get(f"/api/cover-letters/{cid}/export/pdf").data.startswith(b"%PDF-")
    assert len(c.get(f"/api/cover-letters/{cid}/export/docx").data) > 2000


def test_scenario_e_management_backup_restore(tmp_path):
    """Scenario E: Duplicate -> rename -> restore older version -> delete -> export backup -> restore backup."""
    c = _client_for(tmp_path, "scen_e.db")
    r1 = c.post("/api/resumes", json={"title": "V1 Title", "personal_info": {"full_name": "Noah"}}).get_json()
    rid = r1["id"]
    ver = c.post(f"/api/resumes/{rid}/versions", json={"label": "Clean V1"}).get_json()

    dup = c.post(f"/api/resumes/{rid}/duplicate").get_json()
    c.post(f"/api/resumes/{dup['id']}/rename", json={"title": "Temp Copy"})
    c.delete(f"/api/resumes/{dup['id']}")

    c.put(f"/api/resumes/{rid}", json={"title": "V2 Modified"})
    restored = c.post(f"/api/resumes/{rid}/versions/{ver['id']}/restore").get_json()
    assert restored["title"] == "V1 Title"

    bak = c.get("/api/backup/export").get_json()
    imp = c.post("/api/backup/import", json=bak)
    assert imp.status_code == 201
    assert len(c.get("/api/resumes").get_json()) == 2


def test_template_sampling_all_50_categories_and_12_layouts():
    """Verify representative templates across all 50 categories and all 12 layout families."""
    seen_cats = set()
    seen_layouts = set()
    samples = []
    for t in TEMPLATES:
        if t["category"] not in seen_cats or t["layout_type"] not in seen_layouts:
            seen_cats.add(t["category"])
            seen_layouts.add(t["layout_type"])
            samples.append(t)

    assert len(seen_cats) == 50
    assert len(seen_layouts) == 12

    sample_doc = {
        "title": "Sampling Resume",
        "personal_info": {"full_name": "Samir Patel", "headline": "Specialist", "email": "samir@example.com"},
        "sections": [
            {"section_type": "summary", "title": "Summary", "is_visible": True, "content": "Experienced specialist."},
            {"section_type": "experience", "title": "Experience", "is_visible": True,
             "content": [{"title": "Lead", "organization": "Org", "dates": "2020-2024", "description": "Delivered key projects."}]},
            {"section_type": "technical_skills", "title": "Skills", "is_visible": True, "content": ["Python", "SQL", "Leadership"]},
            {"section_type": "education", "title": "Education", "is_visible": True,
             "content": [{"degree": "B.S.", "institution": "University", "dates": "2019"}]},
        ],
    }

    for t in samples:
        s = dict(sample_doc, template_slug=t["slug"], style_settings={
            "font_family": t["default_font"],
            "primary_color": t["default_primary_color"],
            "accent_color": t["default_accent_color"],
        })
        html = render_resume_html(s)
        pdf = export_resume_pdf(s)
        docx = export_resume_docx(s)
        assert "Samir Patel" in html
        doc = fitz.open(stream=pdf, filetype="pdf")
        assert "Samir Patel" in doc[0].get_text("text")
        doc.close()
        d = Document(io.BytesIO(docx))
        assert "Samir Patel" in "\n".join(p.text for p in d.paragraphs)
