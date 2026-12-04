import json
from sqlalchemy import text
from database.db import db
from database.models import Template, UserProfile
from document_engine.template_catalog import TEMPLATES


def init_database(app):
    """Create tables, safely upgrade existing SQLite schema, and seed templates & user profile."""
    with app.app_context():
        db.create_all()
        _upgrade_template_columns()
        seed_templates()
        ensure_user_profile()


def _upgrade_template_columns():
    """Safely add new Template columns to existing SQLite databases without losing data."""
    cols = {
        row[1]
        for row in db.session.execute(text("PRAGMA table_info(templates)")).fetchall()
    }
    alter_stmts = [
        ("subcategory", "ALTER TABLE templates ADD COLUMN subcategory VARCHAR(100) DEFAULT ''"),
        ("career_level", "ALTER TABLE templates ADD COLUMN career_level VARCHAR(60) DEFAULT 'All Levels'"),
        ("ats_tier", "ALTER TABLE templates ADD COLUMN ats_tier VARCHAR(30) DEFAULT 'ats_friendly'"),
        ("intended_audience", "ALTER TABLE templates ADD COLUMN intended_audience VARCHAR(200) DEFAULT ''"),
        ("is_favorite", "ALTER TABLE templates ADD COLUMN is_favorite BOOLEAN DEFAULT 0"),
        ("use_count", "ALTER TABLE templates ADD COLUMN use_count INTEGER DEFAULT 0"),
        ("last_used_at", "ALTER TABLE templates ADD COLUMN last_used_at DATETIME"),
    ]
    for col_name, stmt in alter_stmts:
        if col_name not in cols:
            db.session.execute(text(stmt))
    db.session.commit()


def seed_templates():
    """Fast bulk sync of all 1,200+ templates into SQLite, preserving user favorites & recents."""
    existing = {t.slug: t for t in Template.query.all()}
    new_objects = []
    for item in TEMPLATES:
        tpl = existing.get(item["slug"])
        cfg_str = json.dumps(item["config"])
        if not tpl:
            new_objects.append(
                Template(
                    slug=item["slug"],
                    name=item["name"],
                    category=item["category"],
                    subcategory=item.get("subcategory", ""),
                    career_level=item.get("career_level", "All Levels"),
                    ats_tier=item.get("ats_tier", "ats_friendly"),
                    intended_audience=item.get("intended_audience", ""),
                    description=item["description"],
                    layout_type=item["layout_type"],
                    default_font=item["default_font"],
                    default_primary_color=item["default_primary_color"],
                    default_accent_color=item["default_accent_color"],
                    is_ats_friendly=item["is_ats_friendly"],
                    config_json=cfg_str,
                )
            )
        else:
            tpl.name = item["name"]
            tpl.category = item["category"]
            tpl.subcategory = item.get("subcategory", "")
            tpl.career_level = item.get("career_level", "All Levels")
            tpl.ats_tier = item.get("ats_tier", "ats_friendly")
            tpl.intended_audience = item.get("intended_audience", "")
            tpl.description = item["description"]
            tpl.layout_type = item["layout_type"]
            tpl.default_font = item["default_font"]
            tpl.default_primary_color = item["default_primary_color"]
            tpl.default_accent_color = item["default_accent_color"]
            tpl.is_ats_friendly = item["is_ats_friendly"]
            tpl.config_json = cfg_str

    if new_objects:
        db.session.bulk_save_objects(new_objects)
    db.session.commit()


def ensure_user_profile():
    """Ensure a single local user profile row exists."""
    if not UserProfile.query.first():
        profile = UserProfile(full_name="", headline="", email="")
        db.session.add(profile)
        db.session.commit()
