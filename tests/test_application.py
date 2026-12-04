import io
import json
from pathlib import Path

import fitz
import pytest
from docx import Document

from app import create_app
from database.db import db
from document_engine.template_catalog import TEMPLATES
from intelligence_engine import WritingAssistant


@pytest.fixture
def client(tmp_path):
    db_file = tmp_path / "test_app.db"
    upload_dir = tmp_path / "uploads"
    gen_dir = tmp_path / "generated"
    upload_dir.mkdir()
    gen_dir.mkdir()

    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_file}",
        "UPLOAD_FOLDER": upload_dir,
        "GENERATED_FOLDER": gen_dir,
    })
    with app.test_client() as c:
        yield c, app, tmp_path


def _sample_full_resume():
    return {
        "title": "Senior Python Resume — José García",
        "template_slug": "professional-clean",
        "personal_info": {
            "full_name": "José García",
            "headline": "Backend Software Engineer",
            "email": "jose.garcia@example.com",
            "phone": "+1 555-010-9999",
            "location": "Austin, TX",
            "linkedin": "linkedin.com/in/josegarcia",
            "github": "github.com/josegarcia",
            "portfolio": "josegarcia.dev",
        },
        "sections": [
            {"section_type": "summary", "title": "Professional Summary", "is_visible": True,
             "content": "Backend engineer with 5 years of experience building Flask, SQLite, and REST APIs."},
            {"section_type": "education", "title": "Education", "is_visible": True,
             "content": [{"degree": "B.S. Computer Science", "institution": "UT Austin", "dates": "2015-2019", "gpa": "3.8"}]},
            {"section_type": "technical_skills", "title": "Technical Skills", "is_visible": True,
             "content": ["Python", "Flask", "SQL", "Docker", "Git", "scikit-learn", "C++"]},
            {"section_type": "soft_skills", "title": "Soft Skills", "is_visible": True,
             "content": ["Leadership", "Communication", "Mentoring"]},
            {"section_type": "experience", "title": "Work Experience", "is_visible": True,
             "content": [
                 {"title": "Backend Engineer", "organization": "Acme Corp", "dates": "2021-Present",
                  "description": "Developed scalable Flask microservices.\nOptimized SQLite queries by 40%."},
                 {"title": "Junior Developer", "organization": "Beta Tech", "dates": "2019-2021",
                  "description": "Built internal reporting tools using Python & Excel."},
             ]},
            {"section_type": "internships", "title": "Internships", "is_visible": True,
             "content": [{"title": "SWE Intern", "organization": "CloudStart", "dates": "Summer 2018",
                          "description": "Automated unit tests with pytest."}]},
            {"section_type": "projects", "title": "Projects", "is_visible": True,
             "content": [{"title": "Offline ATS Matcher", "organization": "Python, TF-IDF", "dates": "2024",
                          "description": "Engineered a deterministic TF-IDF and RapidFuzz matching engine."}]},
            {"section_type": "certifications", "title": "Certifications", "is_visible": True,
             "content": [{"title": "AWS Certified Developer", "details": "2023"}]},
            {"section_type": "achievements", "title": "Achievements", "is_visible": True,
             "content": [{"title": "Hackathon Winner", "details": "1st Place 2022"}]},
            {"section_type": "awards", "title": "Awards", "is_visible": True,
             "content": [{"title": "Dean's List", "details": "2017-2019"}]},
            {"section_type": "languages", "title": "Languages", "is_visible": True,
             "content": ["English", "Spanish"]},
            {"section_type": "publications", "title": "Publications", "is_visible": True,
             "content": [{"title": "Deterministic NLP Pipelines", "details": "Local Tech Journal, 2023"}]},
            {"section_type": "volunteer", "title": "Volunteer Experience", "is_visible": True,
             "content": [{"title": "Code Mentor", "organization": "Youth Code", "dates": "2020-2022",
                          "description": "Mentored high school students in Python."}]},
            {"section_type": "additional", "title": "Additional Information", "is_visible": True,
             "content": [{"title": "Work Authorization", "details": "Authorized to work"}]},
        ],
    }


def test_pages_load_successfully(client):
    c, _, _ = client
    for path in ("/", "/resume/build", "/resume/edit", "/resume/templates", "/cover-letter", "/management", "/settings"):
        resp = c.get(path)
        assert resp.status_code == 200, f"Failed to load {path}"


def test_templates_count_and_all_render(client):
    c, _, _ = client
    assert len(TEMPLATES) >= 20
    resp = c.get("/api/templates")
    assert resp.status_code == 200
    tpls = resp.get_json()
    assert len(tpls) >= 20

    sample = _sample_full_resume()
    for t in tpls:
        sample["template_slug"] = t["slug"]
        prev = c.post("/api/resumes/preview", json=sample)
        assert prev.status_code == 200
        html = prev.get_json()["html"]
        assert "José García" in html


def test_resume_crud_duplicate_rename_versions_and_delete(client):
    c, _, _ = client
    # Create
    resp = c.post("/api/resumes", json=_sample_full_resume())
    assert resp.status_code == 201
    created = resp.get_json()
    rid = created["id"]
    assert len(created["sections"]) == 14
    assert created["ats_score"] is not None

    # Reopen
    got = c.get(f"/api/resumes/{rid}").get_json()
    assert got["title"] == "Senior Python Resume — José García"

    # Edit & rearrange sections
    got["sections"].reverse()
    upd = c.put(f"/api/resumes/{rid}", json=got)
    assert upd.status_code == 200
    assert upd.get_json()["sections"][0]["section_type"] == "additional"

    # Save version snapshot
    ver = c.post(f"/api/resumes/{rid}/versions", json={"label": "v1 Initial"})
    assert ver.status_code == 201
    vers = c.get(f"/api/resumes/{rid}/versions").get_json()
    assert len(vers) == 1

    # Duplicate
    dup = c.post(f"/api/resumes/{rid}/duplicate")
    assert dup.status_code == 201
    dup_id = dup.get_json()["id"]
    assert dup_id != rid

    # Rename
    ren = c.post(f"/api/resumes/{dup_id}/rename", json={"title": "Renamed Copy"})
    assert ren.status_code == 200
    assert ren.get_json()["title"] == "Renamed Copy"

    # Delete both
    assert c.delete(f"/api/resumes/{rid}").status_code == 200
    assert c.delete(f"/api/resumes/{dup_id}").status_code == 200
    assert c.get(f"/api/resumes/{rid}").status_code == 404


def test_ats_matching_and_customization_preserves_original(client):
    c, _, _ = client
    orig_resp = c.post("/api/resumes", json=_sample_full_resume())
    orig_id = orig_resp.get_json()["id"]
    orig_before = c.get(f"/api/resumes/{orig_id}").get_json()

    jd = (
        "We are seeking a Senior Python Backend Engineer with experience in Flask, SQL, "
        "Docker, REST API, and Kubernetes. Required: Python, Flask, SQL. Preferred: Kubernetes."
    )

    # ATS + Match
    match_resp = c.post("/api/intelligence/match", json={"resume": orig_before, "job_description": jd})
    assert match_resp.status_code == 200
    mdata = match_resp.get_json()
    assert mdata["match"]["compatibility_percentage"] > 0
    assert "python" in mdata["match"]["matching_skills"]
    assert "kubernetes" in mdata["match"]["missing_keywords"]
    assert 0 <= mdata["ats"]["overall_score"] <= 100

    # Customize for job
    cust_resp = c.post("/api/intelligence/customize", json={
        "resume_id": orig_id,
        "job_title": "Backend Engineer",
        "company_name": "TechCorp",
        "job_description": jd,
    })
    assert cust_resp.status_code == 201
    cdata = cust_resp.get_json()
    cust_id = cdata["saved_resume"]["id"]
    assert cust_id != orig_id
    assert cdata["saved_resume"]["is_customized"] is True
    assert cdata["saved_resume"]["parent_resume_id"] == orig_id

    # Verify original untouched
    orig_after = c.get(f"/api/resumes/{orig_id}").get_json()
    assert orig_after["title"] == orig_before["title"]
    assert orig_after["is_customized"] is False
    assert orig_after["target_company"] == ""


def test_writing_assistant_deterministic():
    wa = WritingAssistant()
    summary = wa.generate_summary(role="Data Analyst", years="3 years", skills=["Python", "SQL"], style="technical")
    assert "Data Analyst" in summary
    assert "Python" in summary
    improved = wa.improve_bullet("responsible for managing daily database backups", style="professional")
    assert not improved.lower().startswith("responsible for")
    assert improved.endswith(".")


def test_pdf_and_docx_export_and_multipage(client):
    c, _, tmp_path = client
    data = _sample_full_resume()
    # Add long text to test multi-page PDF & DOCX generation
    for i in range(15):
        data["sections"][4]["content"].append({
            "title": f"Senior Role {i}",
            "organization": f"Company {i}",
            "dates": "2020-2024",
            "description": "Designed and delivered reliable backend systems & APIs with <special> characters.",
        })
    rid = c.post("/api/resumes", json=data).get_json()["id"]

    pdf_resp = c.get(f"/api/resumes/{rid}/export/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.data.startswith(b"%PDF-")
    pdf_path = tmp_path / "exported.pdf"
    pdf_path.write_bytes(pdf_resp.data)
    doc = fitz.open(str(pdf_path))
    assert len(doc) >= 2
    doc.close()

    docx_resp = c.get(f"/api/resumes/{rid}/export/docx")
    assert docx_resp.status_code == 200
    docx_path = tmp_path / "exported.docx"
    docx_path.write_bytes(docx_resp.data)
    d = Document(str(docx_path))
    full_text = "\n".join(p.text for p in d.paragraphs)
    assert "José García" in full_text


def test_upload_docx_text_pdf_scanned_pdf_and_invalid(client):
    c, _, tmp_path = client

    # 1. Valid DOCX upload
    d = Document()
    d.add_paragraph("Jane Doe")
    d.add_paragraph("jane.doe@example.com | +1 555-123-4567")
    d.add_paragraph("Technical Skills")
    d.add_paragraph("Python, Flask, SQL")
    docx_buf = io.BytesIO()
    d.save(docx_buf)
    docx_buf.seek(0)
    up_docx = c.post("/api/resumes/upload", data={"file": (docx_buf, "resume.docx")}, content_type="multipart/form-data")
    assert up_docx.status_code == 201
    assert up_docx.get_json()["resume"]["personal_info"]["email"] == "jane.doe@example.com"

    # 2. Valid text PDF upload
    pdf_doc = fitz.open()
    page = pdf_doc.new_page()
    page.insert_text((72, 72), "John Smith\njohn.smith@example.com\nEducation\nB.S. Computer Science")
    pdf_bytes = pdf_doc.tobytes()
    pdf_doc.close()
    up_pdf = c.post("/api/resumes/upload", data={"file": (io.BytesIO(pdf_bytes), "resume.pdf")}, content_type="multipart/form-data")
    assert up_pdf.status_code == 201
    assert up_pdf.get_json()["resume"]["personal_info"]["email"] == "john.smith@example.com"

    # 3. Scanned / image-only PDF (empty text)
    scanned_doc = fitz.open()
    scanned_doc.new_page()
    scanned_bytes = scanned_doc.tobytes()
    scanned_doc.close()
    up_scan = c.post("/api/resumes/upload", data={"file": (io.BytesIO(scanned_bytes), "scanned.pdf")}, content_type="multipart/form-data")
    assert up_scan.status_code == 422
    assert up_scan.get_json()["is_scanned"] is True

    # 4. Invalid extension
    up_bad = c.post("/api/resumes/upload", data={"file": (io.BytesIO(b"hello"), "malware.exe")}, content_type="multipart/form-data")
    assert up_bad.status_code == 400


def test_cover_letter_generate_save_edit_and_export(client):
    c, _, _ = client
    rid = c.post("/api/resumes", json=_sample_full_resume()).get_json()["id"]

    gen = c.post("/api/cover-letters/generate", json={
        "resume_id": rid,
        "job_title": "Backend Engineer",
        "company_name": "Northstar",
        "job_description": "Looking for Python and Flask engineer.",
        "template_slug": "technical",
        "tone": "professional",
    })
    assert gen.status_code == 200
    paras = gen.get_json()["paragraphs"]
    assert len(paras) >= 3

    created = c.post("/api/cover-letters", json={
        "title": "Northstar Cover Letter",
        "resume_id": rid,
        "job_title": "Backend Engineer",
        "company_name": "Northstar",
        "sender_info": gen.get_json()["sender_info"],
        "paragraphs": paras,
    })
    assert created.status_code == 201
    cl_id = created.get_json()["id"]

    assert c.get(f"/api/cover-letters/{cl_id}/export/pdf").status_code == 200
    assert c.get(f"/api/cover-letters/{cl_id}/export/docx").status_code == 200
    assert c.delete(f"/api/cover-letters/{cl_id}").status_code == 200


def test_persistence_across_restart(tmp_path):
    db_file = tmp_path / "persist.db"
    app1 = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_file}",
        "UPLOAD_FOLDER": tmp_path / "u",
        "GENERATED_FOLDER": tmp_path / "g",
    })
    with app1.test_client() as c1:
        res = c1.post("/api/resumes", json={"title": "Persistent Resume", "personal_info": {"full_name": "Alice"}})
        assert res.status_code == 201

    # Simulate restart with new Flask app instance pointing to same SQLite DB
    app2 = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_file}",
        "UPLOAD_FOLDER": tmp_path / "u",
        "GENERATED_FOLDER": tmp_path / "g",
    })
    with app2.test_client() as c2:
        items = c2.get("/api/resumes").get_json()
        assert len(items) == 1
        assert items[0]["title"] == "Persistent Resume"


def test_empty_fields_edge_case(client):
    c, _, _ = client
    resp = c.post("/api/resumes", json={"title": "", "personal_info": {}, "sections": []})
    assert resp.status_code == 201
    rid = resp.get_json()["id"]
    assert c.get(f"/api/resumes/{rid}/export/pdf").status_code == 200
    assert c.get(f"/api/resumes/{rid}/export/docx").status_code == 200


def test_all_22_templates_export_pdf_and_docx_including_sidebars(client):
    c, _, _ = client
    from document_engine import export_resume_pdf, export_resume_docx, render_resume_html
    sample = _sample_full_resume()
    for t in TEMPLATES:
        s = dict(
            sample,
            template_slug=t["slug"],
            style_settings={
                "font_family": t["default_font"],
                "primary_color": t["default_primary_color"],
                "accent_color": t["default_accent_color"],
            },
        )
        html = render_resume_html(s)
        pdf_bytes = export_resume_pdf(s)
        docx_bytes = export_resume_docx(s)
        assert len(html) > 200
        assert pdf_bytes.startswith(b"%PDF-"), f"Invalid PDF for {t['slug']}"
        assert len(docx_bytes) > 2000, f"Invalid DOCX for {t['slug']}"


def test_intelligence_engine_20_diverse_jds():
    from intelligence_engine import KeywordExtractor, ResumeMatcher, ATSAnalyzer
    matcher = ResumeMatcher()
    ats = ATSAnalyzer()
    resume = _sample_full_resume()

    jds = [
        ("Python Backend", "Required: Python, Flask, SQL, Docker, REST API. Preferred: Kubernetes, Redis. 3+ years experience."),
        ("Frontend React", "Must have JavaScript, TypeScript, React, HTML5, CSS3, Tailwind. Nice to have: Next.js, GraphQL."),
        ("Data Scientist", "Required: Python, pandas, numpy, scikit-learn, machine learning, SQL. Preferred: PyTorch, NLP."),
        ("DevOps Engineer", "AWS, Terraform, Docker, Kubernetes, CI/CD, Linux, Bash, Jenkins."),
        ("Mobile Dev", "Swift, Kotlin, React Native, REST API, Git, Agile."),
        ("Cybersecurity", "Network security, authentication, OAuth, JWT, Linux, Python."),
        ("Cloud Architect", "GCP, AWS, Azure, microservices, distributed systems, system design, Terraform."),
        ("Product Manager", "Product management, Agile, Scrum, stakeholder management, Jira, SQL."),
        ("Business Analyst", "SQL, Excel, Tableau, Power BI, data analysis, stakeholder management."),
        ("Digital Marketing", "SEO, CRM, marketing, communication, presentation, Excel."),
        ("Financial Analyst", "Financial modeling, accounting, Excel, SQL, Power BI."),
        ("HR Specialist", "Communication, conflict resolution, attention to detail, CRM."),
        ("Sales Manager", "CRM, communication, presentation, leadership, stakeholder management."),
        ("QA Engineer", "Selenium, pytest, JUnit, unit testing, integration testing, TDD, Jira."),
        ("Mechanical Eng", "Operations, project management, analytical, communication."),
        ("Civil Eng", "Project management, supply chain, operations, leadership."),
        ("Academic Researcher", "PhD, research, Python, machine learning, technical writing."),
        ("UI/UX Designer", "Figma, UI/UX, responsive design, HTML5, CSS3, collaboration."),
        ("Supply Chain", "Supply chain, ERP, Excel, operations, data analysis."),
        ("Java Enterprise", "Java, Spring Boot, Hibernate, Oracle, microservices, Docker, Git."),
    ]

    backend_match = matcher.match(resume, jds[0][1])
    assert "python" in backend_match["jd_analysis"]["required_skills"]
    assert "kubernetes" in backend_match["jd_analysis"]["preferred_skills"]
    for noise in ("required", "preferred", "years", "experience"):
        assert noise not in backend_match["missing_keywords"]

    hr_match = matcher.match(resume, jds[11][1])
    assert backend_match["compatibility_percentage"] > hr_match["compatibility_percentage"]

    for _, jd in jds:
        m = matcher.match(resume, jd)
        a = ats.analyze(resume, jd)
        assert 0.0 <= m["compatibility_percentage"] <= 100.0
        assert 0.0 <= a["overall_score"] <= 100.0


def test_corrupted_uploads_and_version_restore_and_backup(client):
    c, _, _ = client
    # Corrupted PDF & DOCX
    bad_pdf = c.post("/api/resumes/upload", data={"file": (io.BytesIO(b"not a real pdf"), "bad.pdf")}, content_type="multipart/form-data")
    assert bad_pdf.status_code == 400
    bad_docx = c.post("/api/resumes/upload", data={"file": (io.BytesIO(b"not a real docx"), "bad.docx")}, content_type="multipart/form-data")
    assert bad_docx.status_code == 400

    # Version restore
    r = c.post("/api/resumes", json={"title": "Original Title", "personal_info": {"full_name": "Before"}}).get_json()
    rid = r["id"]
    ver = c.post(f"/api/resumes/{rid}/versions", json={"label": "Snapshot 1"}).get_json()
    c.put(f"/api/resumes/{rid}", json={"title": "Modified Title", "personal_info": {"full_name": "After"}})
    restored = c.post(f"/api/resumes/{rid}/versions/{ver['id']}/restore")
    assert restored.status_code == 200
    assert restored.get_json()["title"] == "Original Title"

    # Full JSON Backup
    bak = c.get("/api/backup/export")
    assert bak.status_code == 200
    bak_data = json.loads(bak.data.decode("utf-8"))
    assert "resumes" in bak_data and len(bak_data["resumes"]) >= 1

    # SQLite PRAGMA foreign_keys check
    fk_val = db.session.execute(db.text("PRAGMA foreign_keys")).scalar()
    assert fk_val == 1


def test_full_backup_export_and_validated_restore(client):
    c, _, _ = client
    # Create an original resume + version snapshot + customized copy + cover letter
    orig = c.post("/api/resumes", json=_sample_full_resume()).get_json()
    orig_id = orig["id"]
    ver = c.post(f"/api/resumes/{orig_id}/versions", json={"label": "Release v1"}).get_json()
    assert ver["version_number"] == 1

    cust = c.post("/api/intelligence/customize", json={
        "resume_id": orig_id,
        "job_title": "Backend Engineer",
        "company_name": "Acme",
        "job_description": "Python, Flask, SQL, Docker.",
    }).get_json()["saved_resume"]

    cl = c.post("/api/cover-letters", json={
        "title": "Acme CL",
        "resume_id": orig_id,
        "job_title": "Backend Engineer",
        "company_name": "Acme",
        "paragraphs": ["Hello Acme."],
    }).get_json()

    # Export full backup
    bak_resp = c.get("/api/backup/export")
    assert bak_resp.status_code == 200
    bak_json = json.loads(bak_resp.data.decode("utf-8"))
    assert len(bak_json["resumes"]) == 2
    assert len(bak_json["resumes"][0]["versions"]) == 1
    assert len(bak_json["cover_letters"]) == 1

    # Invalid backup rejected
    bad_imp = c.post("/api/backup/import", json={"unexpected": "schema"})
    assert bad_imp.status_code == 400

    # Non-destructive restore merges into existing DB without overwriting originals
    imp = c.post("/api/backup/import", json=bak_json)
    assert imp.status_code == 201
    imp_data = imp.get_json()
    assert imp_data["imported_resumes"] == 2
    assert imp_data["imported_cover_letters"] == 1

    all_resumes = c.get("/api/resumes").get_json()
    assert len(all_resumes) == 4  # 2 existing + 2 restored
    restored_cust = [r for r in all_resumes if r["is_customized"] and r["id"] != cust["id"]][0]
    assert restored_cust["parent_resume_id"] is not None
    assert restored_cust["parent_resume_id"] != orig_id  # remapped to newly restored parent

    # Restored resume also has its restored version snapshot
    restored_orig = c.get(f"/api/resumes/{restored_cust['parent_resume_id']}/versions").get_json()
    assert len(restored_orig) == 1
    assert restored_orig[0]["label"] == "Release v1"


def test_launcher_and_config_paths():
    import launcher
    from config import Config
    assert Config.BUNDLE_DIR.exists()
    assert (Config.BUNDLE_DIR / "nltk_data").exists()
    port = launcher._find_available_port(5100)
    assert isinstance(port, int) and port >= 5100


