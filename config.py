import os
import sys
from pathlib import Path
import nltk


def get_bundle_dir() -> Path:
    """Return directory containing bundled code, templates, static assets, and nltk_data."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def get_data_dir() -> Path:
    """
    Return persistent directory for user data (SQLite DB, uploads, generated docs).
    When packaged with PyInstaller, store in %LOCALAPPDATA%\\IntelligentResumeBuilder
    so data persists outside temporary _MEIPASS extraction directories.
    """
    if getattr(sys, "frozen", False):
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home())
        return base / "IntelligentResumeBuilder"
    return Path(__file__).resolve().parent


BUNDLE_DIR = get_bundle_dir()
DATA_DIR = get_data_dir()

# Ensure bundled local NLTK data is prioritized
LOCAL_NLTK_DIR = BUNDLE_DIR / "nltk_data"
if LOCAL_NLTK_DIR.exists() and str(LOCAL_NLTK_DIR) not in nltk.data.path:
    nltk.data.path.insert(0, str(LOCAL_NLTK_DIR))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "intelligent-resume-builder-local-secret-key")
    BUNDLE_DIR = BUNDLE_DIR
    DATA_DIR = DATA_DIR
    INSTANCE_DIR = DATA_DIR / "instance"
    UPLOAD_FOLDER = DATA_DIR / "uploads"
    GENERATED_FOLDER = DATA_DIR / "generated_documents"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{INSTANCE_DIR / 'application.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB upload limit
    ALLOWED_EXTENSIONS = {"pdf", "docx"}

    @staticmethod
    def init_app(app):
        Config.INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
        Config.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        Config.GENERATED_FOLDER.mkdir(parents=True, exist_ok=True)
