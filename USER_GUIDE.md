# Intelligent Resume Builder v1.0.0 — User Guide

## 1. Overview
**Intelligent Resume Builder** is a 100% offline, local Windows application for creating, editing, analyzing, customizing, and managing resumes and cover letters. No internet connection, API keys, or external AI services are required.

---

## 2. Installation & Startup
1. **Packaged Windows Executable**:
   - Open `dist\IntelligentResumeBuilder\` and double-click **`IntelligentResumeBuilder.exe`**.
   - Your default browser will open automatically at `http://127.0.0.1:5000`.
2. **From Source (Python Virtual Environment)**:
   - Double-click **`start_app.bat`** (or run `.\venv\Scripts\python.exe launcher.py`).
3. **Clean Shutdown**:
   - Click **Settings → Shut Down Application** in the web interface, or press `Ctrl+C` in the console window.

---

## 3. Core Modules

### A. Build Resume
- Fill in **Personal & Contact Information**, then add, edit, reorder (drag-and-drop or up/down arrows), or remove any of the **14+ supported resume sections** (Summary, Education, Technical Skills, Soft Skills, Work Experience, Internships, Projects, Certifications, Achievements, Awards, Languages, Publications, Volunteer, Additional Information).
- Use the **Writing Assistant** (`Draft Summary` or the wand icon on bullet entries) to refine phrasing deterministically in Professional, Concise, Technical, or Achievement styles.
- Use **Job Target & ATS** to paste a job description, inspect your 0–100 ATS score and matched/missing keywords, and click **Create Customized Copy** to generate a job-targeted version without altering your original resume.

### B. Edit & Redesign Resume
- Upload existing **PDF** (text-based) or **DOCX** resumes to convert them into editable sections. (Scanned/image-only PDFs are detected and clearly flagged so you can enter details manually.)
- Switch templates, customize fonts, sizes, primary/accent colors, margins, and line spacing with a **Live A4 Preview** (zoom + page navigation).
- Export directly to **PDF** and **DOCX**.

### C. Template Marketplace (1,262 Templates)
- Browse **1,262 templates** across **50 categories** and **12 layout families**.
- Filter by Category, Subcategory, Layout Type, ATS Tier (`ATS-Friendly`, `ATS w/ Limitations`, `Creative / Visual`), Career Level, Favorites, or Recently Used.
- Click **Preview** for a full-size A4 preview or **Use** to start building.

### D. Cover Letter Studio
- Link any saved resume, enter the target job title, company, and job description, choose one of 7 templates and 4 tones, and click **Generate Structured Draft**.
- Edit paragraphs freely, preview live, save, and export to **PDF** or **DOCX**.

### E. Resume Management
- Search, sort, filter (`Original` vs. `Targeted`), duplicate, rename, view/restore **Version Snapshots**, delete with confirmation, and track **Download History**.

---

## 4. Backup & Recovery Guide
- **Where Data Lives**:
  - When running the packaged `.exe`: `%LOCALAPPDATA%\IntelligentResumeBuilder\`
  - When running from source: `instance\application.db`, `uploads\`, and `generated_documents\`
- **Create a Backup**: Go to **Settings → Download Full JSON Backup**. This exports your profile, all resumes, all version snapshots, and all cover letters into a single `.json` file.
- **Restore a Backup**: Go to **Settings → Restore from JSON Backup**, choose your `.json` file, and click **Restore**. Existing resumes and cover letters are preserved (non-destructive merge), and all parent/child/version relationships are automatically remapped.
