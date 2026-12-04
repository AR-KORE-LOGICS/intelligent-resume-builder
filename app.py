import json
import os
import re
from pathlib import Path
from uuid import uuid4

from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.utils import secure_filename

from config import Config
from database import init_database
from database.db import db
from database.models import (
    CoverLetter,
    DocumentHistory,
    DownloadHistory,
    Resume,
    ResumeSection,
    ResumeVersion,
    Template,
    UserProfile,
)
from document_engine import (
    COVER_LETTER_TEMPLATES,
    DocumentParser,
    export_cover_letter_docx,
    export_cover_letter_pdf,
    export_resume_docx,
    export_resume_pdf,
    generate_cover_letter_draft,
    render_cover_letter_html,
    render_resume_html,
)
from document_engine.template_catalog import TEMPLATE_CATEGORIES, get_template_meta
from intelligence_engine import (
    ATSAnalyzer,
    CustomizationEngine,
    KeywordExtractor,
    RecommendationEngine,
    ResumeMatcher,
    WritingAssistant,
)


def create_app(test_config=None):
    app = Flask(
        __name__,
        template_folder=str(Config.BUNDLE_DIR / "templates"),
        static_folder=str(Config.BUNDLE_DIR / "static"),
    )
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    Config.init_app(app)
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["GENERATED_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    init_database(app)

    parser = DocumentParser()
    ats_analyzer = ATSAnalyzer()
    matcher = ResumeMatcher()
    recommender = RecommendationEngine()
    writing_assistant = WritingAssistant()
    customizer = CustomizationEngine()
    extractor = KeywordExtractor()

    # ------------------------------------------------------------------
    # Helper functions
    # ------------------------------------------------------------------
    def _allowed_file(filename: str) -> bool:
        return "." in filename and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]

    def _safe_slug(text: str) -> str:
        return re.sub(r"[^a-zA-Z0-9_-]+", "_", (text or "document")).strip("_") or "document"

    def _save_resume_from_payload(resume: Resume, payload: dict):
        resume.title = (payload.get("title") or resume.title or "Untitled Resume").strip()[:200]
        resume.template_slug = payload.get("template_slug") or resume.template_slug or "professional-clean"
        resume.target_job_title = (payload.get("target_job_title") or "").strip()[:160]
        resume.target_company = (payload.get("target_company") or "").strip()[:160]
        resume.target_job_description = payload.get("target_job_description") or ""
        if "is_customized" in payload:
            resume.is_customized = bool(payload["is_customized"])
        if "parent_resume_id" in payload:
            resume.parent_resume_id = payload["parent_resume_id"]

        if "personal_info" in payload:
            resume.set_personal_info(payload["personal_info"])
        if "style_settings" in payload:
            resume.set_style_settings(payload["style_settings"])

        if "sections" in payload and isinstance(payload["sections"], list):
            ResumeSection.query.filter_by(resume_id=resume.id).delete()
            for idx, sec in enumerate(payload["sections"]):
                rs = ResumeSection(
                    resume_id=resume.id,
                    section_type=sec.get("section_type", "additional"),
                    title=(sec.get("title") or "Section").strip()[:120],
                    sort_order=idx,
                    is_visible=bool(sec.get("is_visible", True)),
                )
                rs.set_content(sec.get("content", []))
                db.session.add(rs)

        db.session.flush()
        # Update ATS score automatically
        ats = ats_analyzer.analyze(resume.to_dict(), resume.target_job_description or "")
        resume.ats_score = ats["overall_score"]

    # ------------------------------------------------------------------
    # Page Routes
    # ------------------------------------------------------------------
    @app.route("/")
    def home():
        recent_resumes = Resume.query.order_by(Resume.updated_at.desc()).limit(4).all()
        recent_cls = CoverLetter.query.order_by(CoverLetter.updated_at.desc()).limit(4).all()
        stats = {
            "total_resumes": Resume.query.count(),
            "customized_resumes": Resume.query.filter_by(is_customized=True).count(),
            "total_cover_letters": CoverLetter.query.count(),
            "total_downloads": DownloadHistory.query.count(),
            "template_count": Template.query.count(),
        }
        return render_template(
            "home.html",
            active_page="home",
            recent_resumes=recent_resumes,
            recent_cls=recent_cls,
            stats=stats,
        )

    @app.route("/resume/build")
    def build_resume_page():
        resume_id = request.args.get("id", type=int)
        template_slug = request.args.get("template", "professional-clean")
        profile = UserProfile.query.first()
        # Load featured/favorite/recent + requested template so page stays fast
        featured = Template.query.filter(
            (Template.is_favorite == True) | (Template.use_count > 0) | (Template.slug == template_slug)
        ).limit(40).all()
        base_batch = Template.query.order_by(Template.id).limit(30).all()
        seen = set()
        templates = []
        for t in featured + base_batch:
            if t.slug not in seen:
                seen.add(t.slug)
                templates.append(t.to_dict())
        return render_template(
            "resume/build.html",
            active_page="build_resume",
            resume_id=resume_id,
            initial_template=template_slug,
            profile=profile.to_dict() if profile else {},
            templates=templates,
            total_template_count=Template.query.count(),
            categories=TEMPLATE_CATEGORIES,
        )

    @app.route("/resume/edit")
    def edit_resume_page():
        resume_id = request.args.get("id", type=int)
        resumes = Resume.query.order_by(Resume.updated_at.desc()).all()
        featured = Template.query.filter(
            (Template.is_favorite == True) | (Template.use_count > 0)
        ).limit(30).all()
        base_batch = Template.query.order_by(Template.id).limit(30).all()
        seen = set()
        templates = []
        for t in featured + base_batch:
            if t.slug not in seen:
                seen.add(t.slug)
                templates.append(t.to_dict())
        return render_template(
            "resume/edit.html",
            active_page="edit_resume",
            resume_id=resume_id,
            templates=templates,
            total_template_count=Template.query.count(),
            categories=TEMPLATE_CATEGORIES,
            resumes=[r.to_dict(include_sections=False) for r in resumes],
        )

    @app.route("/resume/templates")
    def templates_gallery_page():
        total_count = Template.query.count()
        subcats = [
            r[0] for r in db.session.query(Template.subcategory).distinct().order_by(Template.subcategory).all() if r[0]
        ]
        layouts = [
            r[0] for r in db.session.query(Template.layout_type).distinct().order_by(Template.layout_type).all() if r[0]
        ]
        levels = [
            r[0] for r in db.session.query(Template.career_level).distinct().order_by(Template.career_level).all() if r[0]
        ]
        return render_template(
            "resume/templates.html",
            active_page="templates",
            total_count=total_count,
            categories=TEMPLATE_CATEGORIES,
            subcategories=subcats,
            layouts=layouts,
            career_levels=levels,
        )

    @app.route("/cover-letter")
    def cover_letter_page():
        cl_id = request.args.get("id", type=int)
        resumes = Resume.query.order_by(Resume.updated_at.desc()).all()
        profile = UserProfile.query.first()
        return render_template(
            "cover_letter/editor.html",
            active_page="cover_letter",
            cl_id=cl_id,
            resumes=[r.to_dict(include_sections=False) for r in resumes],
            cl_templates=COVER_LETTER_TEMPLATES,
            profile=profile.to_dict() if profile else {},
        )

    @app.route("/management")
    def management_page():
        return render_template("management/index.html", active_page="management")

    @app.route("/settings")
    def settings_page():
        profile = UserProfile.query.first()
        return render_template(
            "settings.html",
            active_page="settings",
            profile=profile.to_dict() if profile else {},
        )

    # ------------------------------------------------------------------
    # API: Resumes CRUD & Versioning
    # ------------------------------------------------------------------
    @app.route("/api/resumes", methods=["GET"])
    def api_list_resumes():
        q = (request.args.get("q") or "").strip().lower()
        filter_type = request.args.get("filter", "all")
        sort_by = request.args.get("sort", "updated_desc")

        query = Resume.query
        if filter_type == "original":
            query = query.filter_by(is_customized=False)
        elif filter_type == "customized":
            query = query.filter_by(is_customized=True)

        if sort_by == "title_asc":
            query = query.order_by(Resume.title.asc())
        elif sort_by == "ats_desc":
            query = query.order_by(Resume.ats_score.desc().nullslast())
        elif sort_by == "created_desc":
            query = query.order_by(Resume.created_at.desc())
        else:
            query = query.order_by(Resume.updated_at.desc())

        items = query.all()
        if q:
            items = [
                r for r in items
                if q in (r.title or "").lower()
                or q in (r.target_company or "").lower()
                or q in (r.target_job_title or "").lower()
            ]
        return jsonify([r.to_dict(include_sections=False) for r in items])

    @app.route("/api/resumes", methods=["POST"])
    def api_create_resume():
        payload = request.get_json(silent=True) or {}
        resume = Resume(title=payload.get("title") or "Untitled Resume")
        db.session.add(resume)
        db.session.flush()
        _save_resume_from_payload(resume, payload)
        db.session.add(
            DocumentHistory(
                document_type="resume",
                document_id=resume.id,
                action="created",
                details=f"Created resume '{resume.title}'",
            )
        )
        db.session.commit()
        return jsonify(resume.to_dict()), 201

    @app.route("/api/resumes/<int:resume_id>", methods=["GET"])
    def api_get_resume(resume_id):
        resume = db.get_or_404(Resume, resume_id)
        return jsonify(resume.to_dict())

    @app.route("/api/resumes/<int:resume_id>", methods=["PUT"])
    def api_update_resume(resume_id):
        resume = db.get_or_404(Resume, resume_id)
        payload = request.get_json(silent=True) or {}
        _save_resume_from_payload(resume, payload)
        db.session.add(
            DocumentHistory(
                document_type="resume",
                document_id=resume.id,
                action="updated",
                details=f"Updated resume '{resume.title}'",
            )
        )
        db.session.commit()
        return jsonify(resume.to_dict())

    @app.route("/api/resumes/<int:resume_id>", methods=["DELETE"])
    def api_delete_resume(resume_id):
        resume = db.get_or_404(Resume, resume_id)
        title = resume.title
        db.session.delete(resume)
        db.session.add(
            DocumentHistory(
                document_type="resume",
                document_id=resume_id,
                action="deleted",
                details=f"Deleted resume '{title}'",
            )
        )
        db.session.commit()
        return jsonify({"deleted": True, "id": resume_id})

    @app.route("/api/resumes/<int:resume_id>/duplicate", methods=["POST"])
    def api_duplicate_resume(resume_id):
        orig = db.get_or_404(Resume, resume_id)
        orig_dict = orig.to_dict()
        copy_res = Resume(
            title=f"{orig.title} (Copy)",
            is_customized=orig.is_customized,
            parent_resume_id=orig.parent_resume_id,
            target_job_title=orig.target_job_title,
            target_company=orig.target_company,
            target_job_description=orig.target_job_description,
            template_slug=orig.template_slug,
            personal_info_json=orig.personal_info_json,
            style_settings_json=orig.style_settings_json,
            ats_score=orig.ats_score,
        )
        db.session.add(copy_res)
        db.session.flush()
        for idx, sec in enumerate(orig_dict.get("sections", [])):
            rs = ResumeSection(
                resume_id=copy_res.id,
                section_type=sec["section_type"],
                title=sec["title"],
                sort_order=idx,
                is_visible=sec.get("is_visible", True),
            )
            rs.set_content(sec.get("content", []))
            db.session.add(rs)
        db.session.add(
            DocumentHistory(
                document_type="resume",
                document_id=copy_res.id,
                action="duplicated",
                details=f"Duplicated from '{orig.title}'",
            )
        )
        db.session.commit()
        return jsonify(copy_res.to_dict()), 201

    @app.route("/api/resumes/<int:resume_id>/rename", methods=["POST"])
    def api_rename_resume(resume_id):
        resume = db.get_or_404(Resume, resume_id)
        payload = request.get_json(silent=True) or {}
        new_title = (payload.get("title") or "").strip()
        if not new_title:
            return jsonify({"error": "Title cannot be empty."}), 400
        resume.title = new_title[:200]
        db.session.commit()
        return jsonify(resume.to_dict(include_sections=False))

    @app.route("/api/resumes/<int:resume_id>/versions", methods=["GET"])
    def api_list_versions(resume_id):
        db.get_or_404(Resume, resume_id)
        versions = ResumeVersion.query.filter_by(resume_id=resume_id).order_by(
            ResumeVersion.version_number.desc()
        ).all()
        return jsonify([v.to_dict() for v in versions])

    @app.route("/api/resumes/<int:resume_id>/versions", methods=["POST"])
    def api_create_version(resume_id):
        resume = db.get_or_404(Resume, resume_id)
        payload = request.get_json(silent=True) or {}
        latest = ResumeVersion.query.filter_by(resume_id=resume_id).order_by(
            ResumeVersion.version_number.desc()
        ).first()
        next_num = (latest.version_number + 1) if latest else 1
        ver = ResumeVersion(
            resume_id=resume.id,
            version_number=next_num,
            label=(payload.get("label") or f"Version {next_num}").strip()[:160],
            target_job_title=resume.target_job_title,
            target_company=resume.target_company,
            snapshot_json=json.dumps(resume.to_dict(), ensure_ascii=False),
            ats_score=resume.ats_score,
        )
        db.session.add(ver)
        db.session.commit()
        return jsonify(ver.to_dict()), 201

    @app.route("/api/resumes/<int:resume_id>/versions/<int:version_id>/restore", methods=["POST"])
    def api_restore_version(resume_id, version_id):
        resume = db.get_or_404(Resume, resume_id)
        ver = db.get_or_404(ResumeVersion, version_id)
        if ver.resume_id != resume.id:
            return jsonify({"error": "Version does not belong to this resume."}), 400
        snap = ver.get_snapshot()
        _save_resume_from_payload(resume, snap)
        db.session.add(
            DocumentHistory(
                document_type="resume",
                document_id=resume.id,
                action="restored",
                details=f"Restored version {ver.version_number} ({ver.label})",
            )
        )
        db.session.commit()
        return jsonify(resume.to_dict())

    # ------------------------------------------------------------------
    # API: Live Preview, Upload & Export
    # ------------------------------------------------------------------
    @app.route("/api/resumes/preview", methods=["POST"])
    def api_preview_resume():
        payload = request.get_json(silent=True) or {}
        html = render_resume_html(payload)
        return jsonify({"html": html})

    @app.route("/api/resumes/upload", methods=["POST"])
    def api_upload_resume():
        if "file" not in request.files:
            return jsonify({"error": "No file part provided."}), 400
        file = request.files["file"]
        if not file or not file.filename:
            return jsonify({"error": "No file selected."}), 400
        if not _allowed_file(file.filename):
            return jsonify({"error": "Unsupported file type. Please upload a PDF or DOCX file."}), 400

        safe_name = secure_filename(file.filename)
        unique_name = f"{uuid4().hex[:10]}_{safe_name}"
        dest = Path(app.config["UPLOAD_FOLDER"]) / unique_name
        file.save(str(dest))

        try:
            parsed = parser.parse_file(dest)
        except Exception as exc:
            return jsonify({"error": f"Failed to parse file: {exc}"}), 400

        db.session.add(
            DocumentHistory(
                document_type="upload",
                action="uploaded",
                filename=safe_name,
                file_path=str(dest),
                file_size=dest.stat().st_size,
                details="Scanned PDF detected" if parsed.get("is_scanned") else "Parsed successfully",
            )
        )
        db.session.commit()

        if not parsed.get("success"):
            return jsonify(parsed), 422

        # Optionally auto-save as an editable resume
        resume = Resume(title=parsed.get("title") or "Imported Resume")
        db.session.add(resume)
        db.session.flush()
        _save_resume_from_payload(resume, parsed)
        db.session.commit()
        return jsonify({"parsed": parsed, "resume": resume.to_dict()}), 201

    @app.route("/api/resumes/<int:resume_id>/export/<fmt>", methods=["GET"])
    def api_export_resume(resume_id, fmt):
        resume = db.get_or_404(Resume, resume_id)
        fmt = fmt.lower()
        if fmt not in ("pdf", "docx"):
            return jsonify({"error": "Format must be 'pdf' or 'docx'."}), 400

        data = resume.to_dict()
        fname = f"{_safe_slug(resume.title)}.{fmt}"
        out_path = Path(app.config["GENERATED_FOLDER"]) / f"{uuid4().hex[:8]}_{fname}"

        if fmt == "pdf":
            export_resume_pdf(data, str(out_path))
            mime = "application/pdf"
        else:
            export_resume_docx(data, str(out_path))
            mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

        db.session.add(
            DownloadHistory(
                document_type="resume",
                document_id=resume.id,
                document_title=resume.title,
                file_format=fmt,
                template_slug=resume.template_slug,
                file_path=str(out_path),
            )
        )
        db.session.commit()
        return send_file(str(out_path), mimetype=mime, as_attachment=True, download_name=fname)

    # ------------------------------------------------------------------
    # API: Intelligence Engine
    # ------------------------------------------------------------------
    @app.route("/api/intelligence/ats", methods=["POST"])
    def api_intelligence_ats():
        payload = request.get_json(silent=True) or {}
        resume_data = payload.get("resume") or {}
        jd = payload.get("job_description") or resume_data.get("target_job_description") or ""
        ats = ats_analyzer.analyze(resume_data, jd)
        match_res = matcher.match(resume_data, jd) if jd.strip() else None
        recs = recommender.generate(resume_data, ats, match_res)
        return jsonify({"ats": ats, "match": match_res, "recommendations": recs})

    @app.route("/api/intelligence/match", methods=["POST"])
    def api_intelligence_match():
        payload = request.get_json(silent=True) or {}
        resume_data = payload.get("resume") or {}
        jd = payload.get("job_description") or ""
        if not jd.strip():
            return jsonify({"error": "Please enter a job description to analyze."}), 400
        match_res = matcher.match(resume_data, jd)
        ats = ats_analyzer.analyze(resume_data, jd)
        recs = recommender.generate(resume_data, ats, match_res)
        return jsonify({"match": match_res, "ats": ats, "recommendations": recs})

    @app.route("/api/intelligence/writing-assist", methods=["POST"])
    def api_writing_assist():
        payload = request.get_json(silent=True) or {}
        mode = payload.get("mode", "bullet")
        style = payload.get("style", "professional")
        if mode == "summary":
            out = writing_assistant.generate_summary(
                role=payload.get("role", ""),
                years=payload.get("years", ""),
                skills=payload.get("skills", []),
                focus=payload.get("focus", ""),
                style=style,
            )
        elif mode == "project":
            out = writing_assistant.format_project_description(
                title=payload.get("title", ""),
                tech_stack=payload.get("tech_stack", ""),
                raw_notes=payload.get("text", ""),
                style=style,
            )
        else:
            out = writing_assistant.improve_bullets_block(payload.get("text", ""), style=style)
        return jsonify({"result": out})

    @app.route("/api/intelligence/customize", methods=["POST"])
    def api_customize_resume():
        payload = request.get_json(silent=True) or {}
        resume_id = payload.get("resume_id")
        job_title = payload.get("job_title") or ""
        company_name = payload.get("company_name") or ""
        job_description = payload.get("job_description") or ""

        if not job_description.strip():
            return jsonify({"error": "Job description is required to customize a resume."}), 400

        if resume_id:
            orig = db.get_or_404(Resume, int(resume_id))
            orig_data = orig.to_dict()
        else:
            orig_data = payload.get("resume") or {}

        result = customizer.customize_resume(orig_data, job_title, company_name, job_description)
        cust_data = result["customized_resume"]

        # Persist as a separate customized Resume record, leaving original untouched
        new_resume = Resume(title=cust_data["title"])
        db.session.add(new_resume)
        db.session.flush()
        _save_resume_from_payload(new_resume, cust_data)
        db.session.add(
            DocumentHistory(
                document_type="resume",
                document_id=new_resume.id,
                action="customized",
                details=f"Customized for {job_title} at {company_name}".strip(),
            )
        )
        db.session.commit()

        result["saved_resume"] = new_resume.to_dict()
        return jsonify(result), 201

    # ------------------------------------------------------------------
    # API: Templates (Search, Filter, Pagination, Favorites, Recents)
    # ------------------------------------------------------------------
    _thumbnail_cache: dict[str, str] = {}

    @app.route("/api/templates", methods=["GET"])
    def api_list_templates():
        cat = request.args.get("category")
        subcat = request.args.get("subcategory")
        layout = request.args.get("layout")
        ats_tier = request.args.get("ats_tier")
        career_level = request.args.get("career_level")
        q = (request.args.get("q") or "").strip().lower()
        ats_only = request.args.get("ats_only") == "true"
        favorites_only = request.args.get("favorites_only") == "true"
        recent_only = request.args.get("recent_only") == "true"
        sort_by = request.args.get("sort", "recommended")
        page = request.args.get("page", type=int)
        per_page = min(60, max(1, request.args.get("per_page", default=24, type=int)))

        query = Template.query
        if cat and cat != "All":
            query = query.filter_by(category=cat)
        if subcat and subcat != "All":
            query = query.filter_by(subcategory=subcat)
        if layout and layout != "All":
            query = query.filter_by(layout_type=layout)
        if ats_tier and ats_tier != "All":
            query = query.filter_by(ats_tier=ats_tier)
        if career_level and career_level != "All":
            query = query.filter_by(career_level=career_level)
        if ats_only:
            query = query.filter_by(is_ats_friendly=True)
        if favorites_only:
            query = query.filter_by(is_favorite=True)
        if recent_only:
            query = query.filter(Template.last_used_at.isnot(None))

        if sort_by == "alpha_asc":
            query = query.order_by(Template.name.asc())
        elif sort_by == "ats_first":
            query = query.order_by(Template.is_ats_friendly.desc(), Template.name.asc())
        elif sort_by == "recent":
            query = query.order_by(Template.last_used_at.desc().nullslast(), Template.id.asc())
        else:
            query = query.order_by(Template.is_favorite.desc(), Template.id.asc())

        items = query.all()
        if q:
            items = [
                t for t in items
                if q in t.name.lower()
                or q in t.description.lower()
                or q in t.category.lower()
                or q in (t.subcategory or "").lower()
                or q in (t.career_level or "").lower()
                or q in (t.layout_type or "").lower()
            ]

        if page is None:
            return jsonify([t.to_dict() for t in items])

        total = len(items)
        total_pages = max(1, (total + per_page - 1) // per_page)
        page = min(max(1, page), total_pages)
        start = (page - 1) * per_page
        slice_items = items[start : start + per_page]
        return jsonify({
            "items": [t.to_dict() for t in slice_items],
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
        })

    @app.route("/api/templates/<slug>/favorite", methods=["POST"])
    def api_toggle_favorite_template(slug):
        tpl = Template.query.filter_by(slug=slug).first_or_404()
        tpl.is_favorite = not bool(tpl.is_favorite)
        db.session.commit()
        return jsonify({"slug": tpl.slug, "is_favorite": tpl.is_favorite})

    @app.route("/api/templates/<slug>/use", methods=["POST"])
    def api_mark_template_used(slug):
        from datetime import datetime, timezone
        tpl = Template.query.filter_by(slug=slug).first_or_404()
        tpl.use_count = (tpl.use_count or 0) + 1
        tpl.last_used_at = datetime.now(timezone.utc)
        db.session.commit()
        return jsonify({"slug": tpl.slug, "use_count": tpl.use_count})

    @app.route("/api/templates/<slug>/thumbnail", methods=["GET"])
    def api_template_thumbnail(slug):
        if slug in _thumbnail_cache:
            return jsonify({"html": _thumbnail_cache[slug]})
        meta = get_template_meta(slug)
        sample_resume = {
            "template_slug": meta["slug"],
            "personal_info": {
                "full_name": "Alex Morgan",
                "headline": f"{meta.get('category', 'Software')} Specialist",
                "email": "alex.morgan@example.com",
                "phone": "+1 (555) 234-5678",
                "location": "Austin, TX",
                "linkedin": "linkedin.com/in/alexmorgan",
            },
            "style_settings": {
                "font_family": meta["default_font"],
                "font_size": 9.5,
                "primary_color": meta["default_primary_color"],
                "accent_color": meta["default_accent_color"],
                "margin": "compact",
                "line_spacing": 1.3,
            },
            "sections": [
                {
                    "section_type": "summary",
                    "title": "Professional Summary",
                    "is_visible": True,
                    "content": "Results-oriented specialist with 5+ years delivering measurable outcomes and cross-functional initiatives.",
                },
                {
                    "section_type": "experience",
                    "title": "Work Experience",
                    "is_visible": True,
                    "content": [
                        {
                            "title": "Senior Specialist",
                            "organization": "Northstar Systems",
                            "dates": "2022 - Present",
                            "description": "Led core projects and cross-team delivery.\nImproved process efficiency by 30%.",
                        },
                        {
                            "title": "Associate Specialist",
                            "organization": "Apex Corp",
                            "dates": "2020 - 2022",
                            "description": "Executed operational workflows and reporting.",
                        },
                    ],
                },
                {
                    "section_type": "technical_skills",
                    "title": "Core Skills",
                    "is_visible": True,
                    "content": ["Strategy", "Analysis", "Project Delivery", "Communication", "Systems", "Leadership"],
                },
                {
                    "section_type": "education",
                    "title": "Education",
                    "is_visible": True,
                    "content": [
                        {
                            "degree": "B.S. / B.A. Honours",
                            "institution": "State University",
                            "dates": "2016 - 2020",
                        }
                    ],
                },
            ],
        }
        rendered = render_resume_html(sample_resume)
        if len(_thumbnail_cache) < 500:
            _thumbnail_cache[slug] = rendered
        return jsonify({"html": rendered})

    # ------------------------------------------------------------------
    # API: Cover Letters
    # ------------------------------------------------------------------
    @app.route("/api/cover-letters", methods=["GET"])
    def api_list_cover_letters():
        q = (request.args.get("q") or "").strip().lower()
        items = CoverLetter.query.order_by(CoverLetter.updated_at.desc()).all()
        if q:
            items = [
                c for c in items
                if q in (c.title or "").lower()
                or q in (c.company_name or "").lower()
                or q in (c.job_title or "").lower()
            ]
        return jsonify([c.to_dict() for c in items])

    @app.route("/api/cover-letters", methods=["POST"])
    def api_create_cover_letter():
        payload = request.get_json(silent=True) or {}
        cl = CoverLetter(
            title=(payload.get("title") or "Untitled Cover Letter").strip()[:200],
            resume_id=payload.get("resume_id") or None,
            template_slug=payload.get("template_slug") or "general",
            tone=payload.get("tone") or "professional",
            job_title=(payload.get("job_title") or "").strip()[:160],
            company_name=(payload.get("company_name") or "").strip()[:160],
            job_description=payload.get("job_description") or "",
            recipient_name=(payload.get("recipient_name") or "Hiring Manager").strip()[:160],
            recipient_title=(payload.get("recipient_title") or "").strip()[:160],
        )
        cl.set_sender_info(payload.get("sender_info") or {})
        cl.set_paragraphs(payload.get("paragraphs") or [])
        cl.set_style_settings(payload.get("style_settings") or {})
        db.session.add(cl)
        db.session.flush()
        db.session.add(
            DocumentHistory(
                document_type="cover_letter",
                document_id=cl.id,
                action="created",
                details=f"Created cover letter '{cl.title}'",
            )
        )
        db.session.commit()
        return jsonify(cl.to_dict()), 201

    @app.route("/api/cover-letters/<int:cl_id>", methods=["GET"])
    def api_get_cover_letter(cl_id):
        cl = db.get_or_404(CoverLetter, cl_id)
        return jsonify(cl.to_dict())

    @app.route("/api/cover-letters/<int:cl_id>", methods=["PUT"])
    def api_update_cover_letter(cl_id):
        cl = db.get_or_404(CoverLetter, cl_id)
        payload = request.get_json(silent=True) or {}
        cl.title = (payload.get("title") or cl.title).strip()[:200]
        cl.resume_id = payload.get("resume_id")
        cl.template_slug = payload.get("template_slug") or cl.template_slug
        cl.tone = payload.get("tone") or cl.tone
        cl.job_title = (payload.get("job_title") or "").strip()[:160]
        cl.company_name = (payload.get("company_name") or "").strip()[:160]
        cl.job_description = payload.get("job_description") or ""
        cl.recipient_name = (payload.get("recipient_name") or "Hiring Manager").strip()[:160]
        cl.recipient_title = (payload.get("recipient_title") or "").strip()[:160]
        if "sender_info" in payload:
            cl.set_sender_info(payload["sender_info"])
        if "paragraphs" in payload:
            cl.set_paragraphs(payload["paragraphs"])
        if "style_settings" in payload:
            cl.set_style_settings(payload["style_settings"])
        db.session.commit()
        return jsonify(cl.to_dict())

    @app.route("/api/cover-letters/<int:cl_id>", methods=["DELETE"])
    def api_delete_cover_letter(cl_id):
        cl = db.get_or_404(CoverLetter, cl_id)
        db.session.delete(cl)
        db.session.commit()
        return jsonify({"deleted": True, "id": cl_id})

    @app.route("/api/cover-letters/generate", methods=["POST"])
    def api_generate_cover_letter():
        payload = request.get_json(silent=True) or {}
        resume_id = payload.get("resume_id")
        resume_data = None
        if resume_id:
            res = db.session.get(Resume, int(resume_id))
            if res:
                resume_data = res.to_dict()
        paragraphs = generate_cover_letter_draft(
            resume_data=resume_data,
            job_title=payload.get("job_title", ""),
            company_name=payload.get("company_name", ""),
            job_description=payload.get("job_description", ""),
            template_slug=payload.get("template_slug", "general"),
            tone=payload.get("tone", "professional"),
            motivation=payload.get("motivation", ""),
            recipient_name=payload.get("recipient_name", "Hiring Manager"),
        )
        sender_info = (resume_data or {}).get("personal_info") or {}
        return jsonify({"paragraphs": paragraphs, "sender_info": sender_info})

    @app.route("/api/cover-letters/preview", methods=["POST"])
    def api_preview_cover_letter():
        payload = request.get_json(silent=True) or {}
        return jsonify({"html": render_cover_letter_html(payload)})

    @app.route("/api/cover-letters/<int:cl_id>/export/<fmt>", methods=["GET"])
    def api_export_cover_letter(cl_id, fmt):
        cl = db.get_or_404(CoverLetter, cl_id)
        fmt = fmt.lower()
        if fmt not in ("pdf", "docx"):
            return jsonify({"error": "Format must be 'pdf' or 'docx'."}), 400
        fname = f"{_safe_slug(cl.title)}.{fmt}"
        out_path = Path(app.config["GENERATED_FOLDER"]) / f"{uuid4().hex[:8]}_{fname}"
        data = cl.to_dict()

        if fmt == "pdf":
            export_cover_letter_pdf(data, str(out_path))
            mime = "application/pdf"
        else:
            export_cover_letter_docx(data, str(out_path))
            mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

        db.session.add(
            DownloadHistory(
                document_type="cover_letter",
                document_id=cl.id,
                document_title=cl.title,
                file_format=fmt,
                template_slug=cl.template_slug,
                file_path=str(out_path),
            )
        )
        db.session.commit()
        return send_file(str(out_path), mimetype=mime, as_attachment=True, download_name=fname)

    # ------------------------------------------------------------------
    # API: Profile & History
    # ------------------------------------------------------------------
    @app.route("/api/profile", methods=["GET", "PUT"])
    def api_profile():
        profile = UserProfile.query.first()
        if not profile:
            profile = UserProfile()
            db.session.add(profile)
            db.session.commit()
        if request.method == "PUT":
            payload = request.get_json(silent=True) or {}
            for field in ("full_name", "headline", "email", "phone", "location", "linkedin", "github", "portfolio", "summary"):
                if field in payload:
                    setattr(profile, field, (payload[field] or "").strip())
            db.session.commit()
        return jsonify(profile.to_dict())

    @app.route("/api/history/downloads", methods=["GET"])
    def api_download_history():
        items = DownloadHistory.query.order_by(DownloadHistory.created_at.desc()).limit(50).all()
        return jsonify([d.to_dict() for d in items])

    @app.route("/api/backup/export", methods=["GET"])
    def api_backup_export():
        profile = UserProfile.query.first()
        resumes_out = []
        for r in Resume.query.order_by(Resume.id).all():
            rd = r.to_dict()
            rd["versions"] = [
                {
                    "version_number": v.version_number,
                    "label": v.label,
                    "target_job_title": v.target_job_title,
                    "target_company": v.target_company,
                    "snapshot_json": v.snapshot_json,
                    "ats_score": v.ats_score,
                }
                for v in ResumeVersion.query.filter_by(resume_id=r.id)
                .order_by(ResumeVersion.version_number.asc())
                .all()
            ]
            resumes_out.append(rd)

        backup = {
            "backup_version": "1.0",
            "profile": profile.to_dict() if profile else {},
            "resumes": resumes_out,
            "cover_letters": [c.to_dict() for c in CoverLetter.query.order_by(CoverLetter.id).all()],
        }
        return app.response_class(
            response=json.dumps(backup, indent=2, ensure_ascii=False),
            status=200,
            mimetype="application/json",
            headers={"Content-Disposition": "attachment; filename=resume_builder_backup.json"},
        )

    @app.route("/api/backup/import", methods=["POST"])
    def api_backup_import():
        if "file" in request.files:
            raw = request.files["file"].read()
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception:
                return jsonify({"error": "Invalid JSON backup file."}), 400
            overwrite_profile = request.form.get("overwrite_profile") == "true"
        else:
            data = request.get_json(silent=True)
            if not isinstance(data, dict):
                return jsonify({"error": "Invalid JSON backup payload."}), 400
            overwrite_profile = bool(data.get("overwrite_profile", False))

        if not isinstance(data, dict) or ("resumes" not in data and "cover_letters" not in data and "profile" not in data):
            return jsonify({"error": "Unrecognized backup format."}), 400
        if "resumes" in data and not isinstance(data["resumes"], list):
            return jsonify({"error": "Invalid 'resumes' list in backup."}), 400
        if "cover_letters" in data and not isinstance(data["cover_letters"], list):
            return jsonify({"error": "Invalid 'cover_letters' list in backup."}), 400

        # 1. Restore profile safely (fill empty fields unless overwrite_profile=True)
        prof_data = data.get("profile")
        if isinstance(prof_data, dict):
            profile = UserProfile.query.first()
            if not profile:
                profile = UserProfile()
                db.session.add(profile)
            for field in ("full_name", "headline", "email", "phone", "location", "linkedin", "github", "portfolio", "summary"):
                val = prof_data.get(field)
                if isinstance(val, str) and val.strip():
                    if overwrite_profile or not getattr(profile, field, ""):
                        setattr(profile, field, val.strip())

        # 2. Import resumes non-destructively & remap IDs (originals first, then customized)
        old_to_new_resume_id: dict[int, int] = {}
        resumes_in = data.get("resumes") or []
        ordered_resumes = sorted(resumes_in, key=lambda x: bool(x.get("is_customized", False)))
        imported_resumes = 0

        for r_item in ordered_resumes:
            if not isinstance(r_item, dict):
                continue
            old_id = r_item.get("id")
            old_parent_id = r_item.get("parent_resume_id")
            mapped_parent = old_to_new_resume_id.get(old_parent_id) if old_parent_id else None

            new_res = Resume(title=(str(r_item.get("title") or "Restored Resume"))[:200])
            db.session.add(new_res)
            db.session.flush()

            payload_copy = dict(r_item)
            payload_copy["parent_resume_id"] = mapped_parent
            _save_resume_from_payload(new_res, payload_copy)

            if isinstance(old_id, int):
                old_to_new_resume_id[old_id] = new_res.id

            # Restore version snapshots
            for v_item in (r_item.get("versions") or []):
                if not isinstance(v_item, dict):
                    continue
                snap_raw = v_item.get("snapshot_json") or "{}"
                if isinstance(snap_raw, dict):
                    snap_raw = json.dumps(snap_raw, ensure_ascii=False)
                ver = ResumeVersion(
                    resume_id=new_res.id,
                    version_number=int(v_item.get("version_number") or 1),
                    label=str(v_item.get("label") or "Restored Version")[:160],
                    target_job_title=str(v_item.get("target_job_title") or "")[:160],
                    target_company=str(v_item.get("target_company") or "")[:160],
                    snapshot_json=str(snap_raw),
                    ats_score=v_item.get("ats_score"),
                )
                db.session.add(ver)
            imported_resumes += 1

        # 3. Import cover letters & remap resume_id
        imported_cls = 0
        for c_item in (data.get("cover_letters") or []):
            if not isinstance(c_item, dict):
                continue
            old_rid = c_item.get("resume_id")
            mapped_rid = old_to_new_resume_id.get(old_rid) if isinstance(old_rid, int) else None
            cl = CoverLetter(
                title=str(c_item.get("title") or "Restored Cover Letter")[:200],
                resume_id=mapped_rid,
                template_slug=str(c_item.get("template_slug") or "general")[:80],
                tone=str(c_item.get("tone") or "professional")[:60],
                job_title=str(c_item.get("job_title") or "")[:160],
                company_name=str(c_item.get("company_name") or "")[:160],
                job_description=str(c_item.get("job_description") or ""),
                recipient_name=str(c_item.get("recipient_name") or "Hiring Manager")[:160],
                recipient_title=str(c_item.get("recipient_title") or "")[:160],
            )
            cl.set_sender_info(c_item.get("sender_info") if isinstance(c_item.get("sender_info"), dict) else {})
            cl.set_paragraphs(c_item.get("paragraphs") if isinstance(c_item.get("paragraphs"), list) else [])
            cl.set_style_settings(c_item.get("style_settings") if isinstance(c_item.get("style_settings"), dict) else {})
            db.session.add(cl)
            imported_cls += 1

        db.session.commit()
        return jsonify({
            "restored": True,
            "imported_resumes": imported_resumes,
            "imported_cover_letters": imported_cls,
        }), 201

    @app.route("/api/system/shutdown", methods=["POST"])
    def api_system_shutdown():
        import threading
        def _stop():
            import time
            time.sleep(0.4)
            os._exit(0)
        threading.Thread(target=_stop, daemon=True).start()
        return jsonify({"shutting_down": True})

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=False)
