from datetime import datetime, timezone
import json
from database.db import db


def utcnow():
    return datetime.now(timezone.utc)


class UserProfile(db.Model):
    __tablename__ = "user_profiles"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(160), default="")
    headline = db.Column(db.String(200), default="")
    email = db.Column(db.String(160), default="")
    phone = db.Column(db.String(60), default="")
    location = db.Column(db.String(160), default="")
    linkedin = db.Column(db.String(240), default="")
    github = db.Column(db.String(240), default="")
    portfolio = db.Column(db.String(240), default="")
    summary = db.Column(db.Text, default="")
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name or "",
            "headline": self.headline or "",
            "email": self.email or "",
            "phone": self.phone or "",
            "location": self.location or "",
            "linkedin": self.linkedin or "",
            "github": self.github or "",
            "portfolio": self.portfolio or "",
            "summary": self.summary or "",
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Template(db.Model):
    __tablename__ = "templates"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
    name = db.Column(db.String(140), nullable=False)
    category = db.Column(db.String(80), nullable=False, index=True)
    subcategory = db.Column(db.String(100), default="")
    career_level = db.Column(db.String(60), default="All Levels", index=True)
    ats_tier = db.Column(db.String(30), default="ats_friendly", index=True)
    intended_audience = db.Column(db.String(200), default="")
    description = db.Column(db.Text, default="")
    layout_type = db.Column(db.String(60), default="single-column", index=True)
    default_font = db.Column(db.String(80), default="Inter")
    default_primary_color = db.Column(db.String(20), default="#1e3a5f")
    default_accent_color = db.Column(db.String(20), default="#2563eb")
    is_ats_friendly = db.Column(db.Boolean, default=True, index=True)
    is_favorite = db.Column(db.Boolean, default=False, index=True)
    use_count = db.Column(db.Integer, default=0)
    last_used_at = db.Column(db.DateTime, nullable=True)
    config_json = db.Column(db.Text, default="{}")

    def get_config(self):
        try:
            return json.loads(self.config_json or "{}")
        except json.JSONDecodeError:
            return {}

    def to_dict(self):
        return {
            "id": self.id,
            "slug": self.slug,
            "name": self.name,
            "category": self.category,
            "subcategory": self.subcategory or "",
            "career_level": self.career_level or "All Levels",
            "ats_tier": self.ats_tier or ("ats_friendly" if self.is_ats_friendly else "creative_visual"),
            "intended_audience": self.intended_audience or "",
            "description": self.description,
            "layout_type": self.layout_type,
            "default_font": self.default_font,
            "default_primary_color": self.default_primary_color,
            "default_accent_color": self.default_accent_color,
            "is_ats_friendly": self.is_ats_friendly,
            "is_favorite": bool(self.is_favorite),
            "use_count": self.use_count or 0,
            "last_used_at": self.last_used_at.isoformat() if self.last_used_at else None,
            "config": self.get_config(),
        }


class Resume(db.Model):
    __tablename__ = "resumes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, default="Untitled Resume")
    is_customized = db.Column(db.Boolean, default=False, index=True)
    parent_resume_id = db.Column(
        db.Integer, db.ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True
    )
    target_job_title = db.Column(db.String(160), default="")
    target_company = db.Column(db.String(160), default="")
    target_job_description = db.Column(db.Text, default="")
    template_slug = db.Column(db.String(80), default="classic-executive")
    personal_info_json = db.Column(db.Text, default="{}")
    style_settings_json = db.Column(db.Text, default="{}")
    ats_score = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)

    sections = db.relationship(
        "ResumeSection",
        backref="resume",
        cascade="all, delete-orphan",
        order_by="ResumeSection.sort_order",
        lazy="select",
    )
    versions = db.relationship(
        "ResumeVersion",
        backref="resume",
        cascade="all, delete-orphan",
        order_by="ResumeVersion.version_number.desc()",
        lazy="select",
    )
    cover_letters = db.relationship(
        "CoverLetter",
        backref="resume",
        passive_deletes=True,
        lazy="select",
    )
    customized_copies = db.relationship(
        "Resume",
        backref=db.backref("parent_resume", remote_side=[id]),
        lazy="select",
    )

    def get_personal_info(self):
        try:
            return json.loads(self.personal_info_json or "{}")
        except json.JSONDecodeError:
            return {}

    def set_personal_info(self, data: dict):
        self.personal_info_json = json.dumps(data or {}, ensure_ascii=False)

    def get_style_settings(self):
        defaults = {
            "font_family": "Segoe UI",
            "font_size": 10.5,
            "primary_color": "#1e3a5f",
            "accent_color": "#2563eb",
            "margin": "normal",
            "line_spacing": 1.35,
            "alignment": "left",
        }
        try:
            stored = json.loads(self.style_settings_json or "{}")
            defaults.update(stored)
        except json.JSONDecodeError:
            pass
        return defaults

    def set_style_settings(self, data: dict):
        self.style_settings_json = json.dumps(data or {}, ensure_ascii=False)

    def to_dict(self, include_sections=True):
        data = {
            "id": self.id,
            "title": self.title,
            "is_customized": self.is_customized,
            "parent_resume_id": self.parent_resume_id,
            "target_job_title": self.target_job_title or "",
            "target_company": self.target_company or "",
            "target_job_description": self.target_job_description or "",
            "template_slug": self.template_slug or "classic-executive",
            "personal_info": self.get_personal_info(),
            "style_settings": self.get_style_settings(),
            "ats_score": self.ats_score,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_sections:
            data["sections"] = [s.to_dict() for s in sorted(self.sections, key=lambda x: x.sort_order)]
        return data


class ResumeSection(db.Model):
    __tablename__ = "resume_sections"

    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(
        db.Integer, db.ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    section_type = db.Column(db.String(60), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    sort_order = db.Column(db.Integer, default=0, nullable=False)
    is_visible = db.Column(db.Boolean, default=True)
    content_json = db.Column(db.Text, default="[]")

    def get_content(self):
        try:
            return json.loads(self.content_json or "[]")
        except json.JSONDecodeError:
            return []

    def set_content(self, content):
        self.content_json = json.dumps(content if content is not None else [], ensure_ascii=False)

    def to_dict(self):
        return {
            "id": self.id,
            "resume_id": self.resume_id,
            "section_type": self.section_type,
            "title": self.title,
            "sort_order": self.sort_order,
            "is_visible": self.is_visible,
            "content": self.get_content(),
        }


class ResumeVersion(db.Model):
    __tablename__ = "resume_versions"

    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(
        db.Integer, db.ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    version_number = db.Column(db.Integer, nullable=False, default=1)
    label = db.Column(db.String(160), default="Saved Version")
    target_job_title = db.Column(db.String(160), default="")
    target_company = db.Column(db.String(160), default="")
    snapshot_json = db.Column(db.Text, nullable=False)
    ats_score = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    def get_snapshot(self):
        try:
            return json.loads(self.snapshot_json or "{}")
        except json.JSONDecodeError:
            return {}

    def to_dict(self):
        return {
            "id": self.id,
            "resume_id": self.resume_id,
            "version_number": self.version_number,
            "label": self.label,
            "target_job_title": self.target_job_title or "",
            "target_company": self.target_company or "",
            "ats_score": self.ats_score,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class CoverLetter(db.Model):
    __tablename__ = "cover_letters"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, default="Untitled Cover Letter")
    resume_id = db.Column(
        db.Integer, db.ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True
    )
    template_slug = db.Column(db.String(80), default="professional")
    tone = db.Column(db.String(60), default="professional")
    job_title = db.Column(db.String(160), default="")
    company_name = db.Column(db.String(160), default="")
    job_description = db.Column(db.Text, default="")
    recipient_name = db.Column(db.String(160), default="Hiring Manager")
    recipient_title = db.Column(db.String(160), default="")
    sender_info_json = db.Column(db.Text, default="{}")
    paragraphs_json = db.Column(db.Text, default="[]")
    style_settings_json = db.Column(db.Text, default="{}")
    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)

    def get_sender_info(self):
        try:
            return json.loads(self.sender_info_json or "{}")
        except json.JSONDecodeError:
            return {}

    def set_sender_info(self, data: dict):
        self.sender_info_json = json.dumps(data or {}, ensure_ascii=False)

    def get_paragraphs(self):
        try:
            return json.loads(self.paragraphs_json or "[]")
        except json.JSONDecodeError:
            return []

    def set_paragraphs(self, paragraphs: list):
        self.paragraphs_json = json.dumps(paragraphs or [], ensure_ascii=False)

    def get_style_settings(self):
        defaults = {
            "font_family": "Georgia",
            "font_size": 11,
            "primary_color": "#1e3a5f",
            "accent_color": "#2563eb",
        }
        try:
            defaults.update(json.loads(self.style_settings_json or "{}"))
        except json.JSONDecodeError:
            pass
        return defaults

    def set_style_settings(self, data: dict):
        self.style_settings_json = json.dumps(data or {}, ensure_ascii=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "resume_id": self.resume_id,
            "template_slug": self.template_slug,
            "tone": self.tone,
            "job_title": self.job_title or "",
            "company_name": self.company_name or "",
            "job_description": self.job_description or "",
            "recipient_name": self.recipient_name or "Hiring Manager",
            "recipient_title": self.recipient_title or "",
            "sender_info": self.get_sender_info(),
            "paragraphs": self.get_paragraphs(),
            "style_settings": self.get_style_settings(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class DocumentHistory(db.Model):
    __tablename__ = "document_history"

    id = db.Column(db.Integer, primary_key=True)
    document_type = db.Column(db.String(60), nullable=False)  # resume, cover_letter, upload
    document_id = db.Column(db.Integer, nullable=True)
    action = db.Column(db.String(60), nullable=False)  # created, updated, uploaded, customized, duplicated, deleted
    filename = db.Column(db.String(260), default="")
    file_path = db.Column(db.String(500), default="")
    file_size = db.Column(db.Integer, default=0)
    details = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "document_type": self.document_type,
            "document_id": self.document_id,
            "action": self.action,
            "filename": self.filename,
            "file_size": self.file_size,
            "details": self.details,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class DownloadHistory(db.Model):
    __tablename__ = "download_history"

    id = db.Column(db.Integer, primary_key=True)
    document_type = db.Column(db.String(60), nullable=False)  # resume, cover_letter
    document_id = db.Column(db.Integer, nullable=True)
    document_title = db.Column(db.String(200), default="")
    file_format = db.Column(db.String(20), nullable=False)  # pdf, docx
    template_slug = db.Column(db.String(80), default="")
    file_path = db.Column(db.String(500), default="")
    created_at = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "document_type": self.document_type,
            "document_id": self.document_id,
            "document_title": self.document_title,
            "file_format": self.file_format,
            "template_slug": self.template_slug,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
