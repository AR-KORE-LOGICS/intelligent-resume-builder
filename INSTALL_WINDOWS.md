# Windows Installation & Launch Guide — Intelligent Resume Builder

## 1. Quick Start (From Source / Python Environment)
1. Double-click **`start_app.bat`** (or run `.\venv\Scripts\python.exe launcher.py` in PowerShell).
2. Your default web browser will open automatically at `http://127.0.0.1:5000`.
3. To close the application cleanly:
   - Click **Settings → Shut Down Application** in the web interface, **or**
   - Press `Ctrl+C` in the console window.

## 2. Standalone Windows Executable (PyInstaller)
1. Run **`build_windows.bat`** to bundle Python, Waitress, Bootstrap 5 assets, and local NLTK datasets into `dist\IntelligentResumeBuilder\`.
2. Double-click `dist\IntelligentResumeBuilder\IntelligentResumeBuilder.exe` (or create a Desktop shortcut to it).
3. **Persistent Data Location**: When running the packaged `.exe`, your SQLite database, uploads, and exported documents are stored safely in:
   `%LOCALAPPDATA%\IntelligentResumeBuilder\`
   (outside temporary extraction folders, so your data persists across launches and updates).

## 3. Backup & Recovery
- Open **Settings → Download Full JSON Backup** to save a complete `.json` backup of your profile, resumes, version snapshots, and cover letters.
- Use **Settings → Restore from JSON Backup** to import a backup without overwriting existing records.

## 4. Offline & Local-Only Guarantee
- The server listens **only on `127.0.0.1`** (your local machine) and requires **no internet connection, API keys, or external AI services**.
