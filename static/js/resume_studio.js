// Shared Resume Studio Controller (powers Build Resume & Edit Resume)

const SECTION_CATALOG = [
  { type: "summary", title: "Professional Summary", kind: "text" },
  { type: "education", title: "Education", kind: "education" },
  { type: "technical_skills", title: "Technical Skills", kind: "tags" },
  { type: "soft_skills", title: "Soft Skills", kind: "tags" },
  { type: "experience", title: "Work Experience", kind: "entry" },
  { type: "internships", title: "Internships", kind: "entry" },
  { type: "projects", title: "Projects", kind: "entry" },
  { type: "certifications", title: "Certifications", kind: "simple" },
  { type: "achievements", title: "Achievements", kind: "simple" },
  { type: "awards", title: "Awards", kind: "simple" },
  { type: "languages", title: "Languages", kind: "tags" },
  { type: "publications", title: "Publications", kind: "simple" },
  { type: "volunteer", title: "Volunteer Experience", kind: "entry" },
  { type: "additional", title: "Additional Information", kind: "simple" },
];

class ResumeStudio {
  constructor(opts) {
    this.resumeId = opts.resumeId || null;
    this.templates = opts.templates || [];
    this.currentPage = 1;
    this.totalPages = 1;
    const initTpl = this.templates.find((t) => t.slug === (opts.initialTemplate || "professional-clean"));
    this.state = {
      id: this.resumeId,
      title: "Untitled Resume",
      template_slug: opts.initialTemplate || "professional-clean",
      target_job_title: "",
      target_company: "",
      target_job_description: "",
      personal_info: {
        full_name: opts.profile?.full_name || "",
        headline: opts.profile?.headline || "",
        email: opts.profile?.email || "",
        phone: opts.profile?.phone || "",
        location: opts.profile?.location || "",
        linkedin: opts.profile?.linkedin || "",
        github: opts.profile?.github || "",
        portfolio: opts.profile?.portfolio || "",
      },
      style_settings: {
        font_family: initTpl?.default_font || "Segoe UI",
        font_size: 10.5,
        primary_color: initTpl?.default_primary_color || "#1e3a5f",
        accent_color: initTpl?.default_accent_color || "#2563eb",
        margin: "normal",
        line_spacing: 1.35,
        alignment: "left",
      },
      sections: [
        { section_type: "summary", title: "Professional Summary", is_visible: true, content: opts.profile?.summary || "" },
        { section_type: "experience", title: "Work Experience", is_visible: true, content: [] },
        { section_type: "projects", title: "Projects", is_visible: true, content: [] },
        { section_type: "technical_skills", title: "Technical Skills", is_visible: true, content: [] },
        { section_type: "education", title: "Education", is_visible: true, content: [] },
      ],
    };
    this.zoom = 0.62;
    this.previewTimer = null;
    this.dragIndex = null;
  }

  async init() {
    if (this.resumeId) {
      await this.loadResume(this.resumeId);
    }
    this.bindStaticInputs();
    this.renderSections();
    this.bindPreviewScroll();
    this.schedulePreview();
  }

  bindPreviewScroll() {
    const viewport = document.getElementById("previewViewport") || document.querySelector(".preview-viewport");
    if (!viewport) return;
    viewport.addEventListener("scroll", () => {
      const a4ScaledH = 1122.5 * this.zoom;
      if (a4ScaledH <= 0) return;
      const pageIdx = Math.min(
        this.totalPages,
        Math.max(1, Math.floor((viewport.scrollTop + a4ScaledH * 0.35) / a4ScaledH) + 1)
      );
      if (pageIdx !== this.currentPage) {
        this.currentPage = pageIdx;
        const pageLbl = document.getElementById("pageLabel");
        if (pageLbl) pageLbl.textContent = `Page ${this.currentPage} / ${this.totalPages}`;
      }
    });
  }

  async loadResume(id) {
    const data = await apiJson(`/api/resumes/${id}`);
    this.resumeId = data.id;
    this.state = { ...this.state, ...data };
    this.syncStaticInputs();
    this.renderSections();
    this.schedulePreview();
    this.updateExportLinks();
  }

  syncStaticInputs() {
    const setVal = (id, val) => {
      const el = document.getElementById(id);
      if (el) el.value = val ?? "";
    };
    setVal("resTitle", this.state.title);
    setVal("piFullName", this.state.personal_info.full_name);
    setVal("piHeadline", this.state.personal_info.headline);
    setVal("piEmail", this.state.personal_info.email);
    setVal("piPhone", this.state.personal_info.phone);
    setVal("piLocation", this.state.personal_info.location);
    setVal("piLinkedin", this.state.personal_info.linkedin);
    setVal("piGithub", this.state.personal_info.github);
    setVal("piPortfolio", this.state.personal_info.portfolio);

    setVal("tplSelect", this.state.template_slug);
    setVal("stFont", this.state.style_settings.font_family);
    setVal("stFontSize", this.state.style_settings.font_size);
    setVal("stPrimaryColor", this.state.style_settings.primary_color);
    setVal("stAccentColor", this.state.style_settings.accent_color);
    setVal("stMargin", this.state.style_settings.margin);
    setVal("stLineSpacing", this.state.style_settings.line_spacing);
    setVal("stAlignment", this.state.style_settings.alignment);

    setVal("jdTitle", this.state.target_job_title);
    setVal("jdCompany", this.state.target_company);
    setVal("jdText", this.state.target_job_description);
  }

  bindStaticInputs() {
    this.syncStaticInputs();
    const bind = (id, cb) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.addEventListener("input", (e) => { cb(e.target.value); this.schedulePreview(); });
      el.addEventListener("change", (e) => { cb(e.target.value); this.schedulePreview(); });
    };

    bind("resTitle", (v) => (this.state.title = v));
    bind("piFullName", (v) => (this.state.personal_info.full_name = v));
    bind("piHeadline", (v) => (this.state.personal_info.headline = v));
    bind("piEmail", (v) => (this.state.personal_info.email = v));
    bind("piPhone", (v) => (this.state.personal_info.phone = v));
    bind("piLocation", (v) => (this.state.personal_info.location = v));
    bind("piLinkedin", (v) => (this.state.personal_info.linkedin = v));
    bind("piGithub", (v) => (this.state.personal_info.github = v));
    bind("piPortfolio", (v) => (this.state.personal_info.portfolio = v));

    bind("tplSelect", (v) => {
      this.state.template_slug = v;
      const tpl = this.templates.find((t) => t.slug === v);
      if (tpl) {
        this.state.style_settings.font_family = tpl.default_font || "Segoe UI";
        this.state.style_settings.primary_color = tpl.default_primary_color || "#1e3a5f";
        this.state.style_settings.accent_color = tpl.default_accent_color || "#2563eb";
        this.syncStaticInputs();
      }
    });
    bind("stFont", (v) => (this.state.style_settings.font_family = v));
    bind("stFontSize", (v) => (this.state.style_settings.font_size = parseFloat(v) || 10.5));
    bind("stPrimaryColor", (v) => (this.state.style_settings.primary_color = v));
    bind("stAccentColor", (v) => (this.state.style_settings.accent_color = v));
    bind("stMargin", (v) => (this.state.style_settings.margin = v));
    bind("stLineSpacing", (v) => (this.state.style_settings.line_spacing = parseFloat(v) || 1.35));
    bind("stAlignment", (v) => (this.state.style_settings.alignment = v));

    bind("jdTitle", (v) => (this.state.target_job_title = v));
    bind("jdCompany", (v) => (this.state.target_company = v));
    bind("jdText", (v) => (this.state.target_job_description = v));
  }

  addSection(sectionType) {
    const meta = SECTION_CATALOG.find((s) => s.type === sectionType) || {
      type: sectionType,
      title: sectionType.replace(/_/g, " "),
      kind: "simple",
    };
    const initialContent = meta.kind === "text" ? "" : [];
    this.state.sections.push({
      section_type: meta.type,
      title: meta.title,
      is_visible: true,
      content: initialContent,
    });
    this.renderSections();
    this.schedulePreview();
  }

  removeSection(idx) {
    this.state.sections.splice(idx, 1);
    this.renderSections();
    this.schedulePreview();
  }

  moveSection(idx, delta) {
    const target = idx + delta;
    if (target < 0 || target >= this.state.sections.length) return;
    const [item] = this.state.sections.splice(idx, 1);
    this.state.sections.splice(target, 0, item);
    this.renderSections();
    this.schedulePreview();
  }

  addEntry(secIdx) {
    const sec = this.state.sections[secIdx];
    if (!Array.isArray(sec.content)) sec.content = [];
    const kind = (SECTION_CATALOG.find((c) => c.type === sec.section_type) || {}).kind || "entry";
    if (kind === "education") {
      sec.content.push({ degree: "", institution: "", dates: "", gpa: "" });
    } else if (kind === "simple") {
      sec.content.push({ title: "", details: "" });
    } else {
      sec.content.push({ title: "", organization: "", dates: "", description: "" });
    }
    this.renderSections();
    this.schedulePreview();
  }

  removeEntry(secIdx, entryIdx) {
    this.state.sections[secIdx].content.splice(entryIdx, 1);
    this.renderSections();
    this.schedulePreview();
  }

  renderSections() {
    const container = document.getElementById("sectionsContainer");
    if (!container) return;
    container.innerHTML = "";

    this.state.sections.forEach((sec, secIdx) => {
      const card = document.createElement("div");
      card.className = "section-card";
      card.draggable = true;
      card.dataset.index = secIdx;

      card.addEventListener("dragstart", () => {
        this.dragIndex = secIdx;
        card.classList.add("dragging");
      });
      card.addEventListener("dragend", () => {
        card.classList.remove("dragging");
      });
      card.addEventListener("dragover", (e) => e.preventDefault());
      card.addEventListener("drop", (e) => {
        e.preventDefault();
        if (this.dragIndex === null || this.dragIndex === secIdx) return;
        const [moved] = this.state.sections.splice(this.dragIndex, 1);
        this.state.sections.splice(secIdx, 0, moved);
        this.dragIndex = null;
        this.renderSections();
        this.schedulePreview();
      });

      const kind = (SECTION_CATALOG.find((c) => c.type === sec.section_type) || {}).kind || "entry";
      let bodyHtml = "";

      if (kind === "text") {
        const val = typeof sec.content === "string" ? sec.content : "";
        bodyHtml = `
          <textarea class="form-control form-control-sm sec-text-input" rows="3"
            placeholder="Write a concise professional summary...">${escapeHtml(val)}</textarea>`;
      } else if (kind === "tags") {
        const arr = Array.isArray(sec.content) ? sec.content : [];
        const joined = arr.map((x) => (typeof x === "string" ? x : x.name || x.title || "")).filter(Boolean).join(", ");
        bodyHtml = `
          <input type="text" class="form-control form-control-sm sec-tags-input"
            value="${escapeHtml(joined)}" placeholder="Comma-separated items (e.g. Python, Flask, SQL)">`;
      } else {
        const items = Array.isArray(sec.content) ? sec.content : [];
        bodyHtml = items.map((item, entryIdx) => {
          if (kind === "education") {
            return `
              <div class="border rounded p-2 mb-2 bg-light-subtle">
                <div class="row g-2">
                  <div class="col-md-6"><input class="form-control form-control-sm" data-field="degree" data-entry="${entryIdx}" placeholder="Degree / Program" value="${escapeHtml(item.degree || "")}"></div>
                  <div class="col-md-6"><input class="form-control form-control-sm" data-field="institution" data-entry="${entryIdx}" placeholder="Institution" value="${escapeHtml(item.institution || "")}"></div>
                  <div class="col-md-5"><input class="form-control form-control-sm" data-field="dates" data-entry="${entryIdx}" placeholder="Dates (e.g. 2020 - 2024)" value="${escapeHtml(item.dates || "")}"></div>
                  <div class="col-md-5"><input class="form-control form-control-sm" data-field="gpa" data-entry="${entryIdx}" placeholder="GPA / Grade (optional)" value="${escapeHtml(item.gpa || "")}"></div>
                  <div class="col-md-2 text-end"><button type="button" class="btn btn-outline-danger btn-sm w-100" onclick="studio.removeEntry(${secIdx}, ${entryIdx})"><i class="bi bi-trash"></i></button></div>
                </div>
              </div>`;
          }
          if (kind === "simple") {
            return `
              <div class="border rounded p-2 mb-2 bg-light-subtle">
                <div class="row g-2">
                  <div class="col-md-5"><input class="form-control form-control-sm" data-field="title" data-entry="${entryIdx}" placeholder="Title / Name" value="${escapeHtml(item.title || "")}"></div>
                  <div class="col-md-5"><input class="form-control form-control-sm" data-field="details" data-entry="${entryIdx}" placeholder="Issuer / Year / Details" value="${escapeHtml(item.details || "")}"></div>
                  <div class="col-md-2 text-end"><button type="button" class="btn btn-outline-danger btn-sm w-100" onclick="studio.removeEntry(${secIdx}, ${entryIdx})"><i class="bi bi-trash"></i></button></div>
                </div>
              </div>`;
          }
          return `
            <div class="border rounded p-2 mb-2 bg-light-subtle">
              <div class="row g-2 mb-2">
                <div class="col-md-5"><input class="form-control form-control-sm" data-field="title" data-entry="${entryIdx}" placeholder="Role / Project Title" value="${escapeHtml(item.title || "")}"></div>
                <div class="col-md-4"><input class="form-control form-control-sm" data-field="organization" data-entry="${entryIdx}" placeholder="Company / Tech Stack" value="${escapeHtml(item.organization || "")}"></div>
                <div class="col-md-3"><input class="form-control form-control-sm" data-field="dates" data-entry="${entryIdx}" placeholder="Dates" value="${escapeHtml(item.dates || "")}"></div>
              </div>
              <div class="d-flex gap-2 align-items-start">
                <textarea class="form-control form-control-sm" rows="2" data-field="description" data-entry="${entryIdx}" placeholder="One bullet point per line...">${escapeHtml(item.description || "")}</textarea>
                <div class="d-flex flex-column gap-1">
                  <button type="button" class="btn btn-outline-primary btn-sm" title="Improve bullets with Writing Assistant" onclick="studio.improveEntryBullets(${secIdx}, ${entryIdx})"><i class="bi bi-magic"></i></button>
                  <button type="button" class="btn btn-outline-danger btn-sm" onclick="studio.removeEntry(${secIdx}, ${entryIdx})"><i class="bi bi-trash"></i></button>
                </div>
              </div>
            </div>`;
        }).join("") + `
          <button type="button" class="btn btn-outline-secondary btn-sm" onclick="studio.addEntry(${secIdx})">
            <i class="bi bi-plus-lg me-1"></i> Add Entry
          </button>`;
      }

      card.innerHTML = `
        <div class="p-2 px-3 border-bottom d-flex justify-content-between align-items-center bg-light">
          <div class="d-flex align-items-center gap-2 flex-grow-1">
            <span class="drag-handle" title="Drag to reorder"><i class="bi bi-grip-vertical"></i></span>
            <input type="text" class="form-control form-control-sm fw-semibold border-0 bg-transparent p-0 sec-title-input"
              value="${escapeHtml(sec.title)}" style="max-width: 240px;">
          </div>
          <div class="d-flex align-items-center gap-1">
            <button type="button" class="btn btn-sm btn-link text-secondary p-1" onclick="studio.moveSection(${secIdx}, -1)" title="Move Up"><i class="bi bi-arrow-up"></i></button>
            <button type="button" class="btn btn-sm btn-link text-secondary p-1" onclick="studio.moveSection(${secIdx}, 1)" title="Move Down"><i class="bi bi-arrow-down"></i></button>
            <button type="button" class="btn btn-sm btn-link text-danger p-1" onclick="studio.removeSection(${secIdx})" title="Remove Section"><i class="bi bi-x-lg"></i></button>
          </div>
        </div>
        <div class="p-3">${bodyHtml}</div>`;

      // Bind listeners
      card.querySelector(".sec-title-input").addEventListener("input", (e) => {
        sec.title = e.target.value;
        this.schedulePreview();
      });
      const txtEl = card.querySelector(".sec-text-input");
      if (txtEl) {
        txtEl.addEventListener("input", (e) => {
          sec.content = e.target.value;
          this.schedulePreview();
        });
      }
      const tagsEl = card.querySelector(".sec-tags-input");
      if (tagsEl) {
        tagsEl.addEventListener("input", (e) => {
          sec.content = e.target.value.split(",").map((s) => s.trim()).filter(Boolean);
          this.schedulePreview();
        });
      }
      card.querySelectorAll("[data-field]").forEach((inp) => {
        inp.addEventListener("input", (e) => {
          const idx = parseInt(e.target.dataset.entry, 10);
          const field = e.target.dataset.field;
          sec.content[idx][field] = e.target.value;
          this.schedulePreview();
        });
      });

      container.appendChild(card);
    });
  }

  schedulePreview() {
    clearTimeout(this.previewTimer);
    this.previewTimer = setTimeout(() => this.refreshPreview(), 180);
  }

  applyZoomDimensions() {
    const frame = document.getElementById("a4PreviewFrame");
    const wrapper = document.getElementById("a4ScaleWrapper");
    if (!frame) return;
    frame.style.transform = `scale(${this.zoom})`;
    if (wrapper) {
      const baseW = frame.offsetWidth || 794;
      const baseH = frame.scrollHeight || 1123;
      wrapper.style.width = `${Math.round(baseW * this.zoom)}px`;
      wrapper.style.height = `${Math.round(baseH * this.zoom)}px`;
    }
  }

  async refreshPreview() {
    const frame = document.getElementById("a4PreviewFrame");
    if (!frame) return;
    try {
      const data = await apiJson("/api/resumes/preview", {
        method: "POST",
        body: JSON.stringify(this.state),
      });
      frame.innerHTML = data.html;
      this.applyZoomDimensions();
      this.updatePageMetrics();
    } catch (err) {
      console.error(err);
    }
  }

  updatePageMetrics() {
    const frame = document.getElementById("a4PreviewFrame");
    const pageLbl = document.getElementById("pageLabel");
    if (!frame) return;
    // 297mm at 96dpi is ~1122.5px
    const a4HeightPx = 1122.5;
    this.totalPages = Math.max(1, Math.ceil(frame.scrollHeight / a4HeightPx));
    if (this.currentPage > this.totalPages) this.currentPage = this.totalPages;
    if (pageLbl) pageLbl.textContent = `Page ${this.currentPage} / ${this.totalPages}`;
  }

  goPage(delta) {
    const viewport = document.getElementById("previewViewport") || document.querySelector(".preview-viewport");
    this.currentPage = Math.min(this.totalPages, Math.max(1, this.currentPage + delta));
    const pageLbl = document.getElementById("pageLabel");
    if (pageLbl) pageLbl.textContent = `Page ${this.currentPage} / ${this.totalPages}`;
    if (viewport) {
      const pageStep = 1122.5 * this.zoom;
      viewport.scrollTo({ top: (this.currentPage - 1) * pageStep, behavior: "smooth" });
    }
  }

  setZoom(delta) {
    this.zoom = Math.min(1.25, Math.max(0.45, +(this.zoom + delta).toFixed(2)));
    const lbl = document.getElementById("zoomLabel");
    this.applyZoomDimensions();
    if (lbl) lbl.textContent = `${Math.round(this.zoom * 100)}%`;
  }

  async saveResume() {
    try {
      let saved;
      if (this.resumeId) {
        saved = await apiJson(`/api/resumes/${this.resumeId}`, {
          method: "PUT",
          body: JSON.stringify(this.state),
        });
      } else {
        saved = await apiJson("/api/resumes", {
          method: "POST",
          body: JSON.stringify(this.state),
        });
        this.resumeId = saved.id;
        this.state.id = saved.id;
      }
      this.updateExportLinks();
      showToast(`Saved "${saved.title}" (ATS Score: ${saved.ats_score ?? "—"}%)`, "success");
      return saved;
    } catch (err) {
      showToast(err.message, "danger");
      return null;
    }
  }

  async saveVersion() {
    if (!this.resumeId) {
      await this.saveResume();
    }
    if (!this.resumeId) return;
    const label = prompt("Enter a label for this version snapshot:", `Version ${new Date().toLocaleTimeString()}`);
    if (!label) return;
    try {
      const ver = await apiJson(`/api/resumes/${this.resumeId}/versions`, {
        method: "POST",
        body: JSON.stringify({ label }),
      });
      showToast(`Saved snapshot: ${ver.label}`, "success");
    } catch (err) {
      showToast(err.message, "danger");
    }
  }

  updateExportLinks() {
    const pdfBtn = document.getElementById("exportPdfBtn");
    const docxBtn = document.getElementById("exportDocxBtn");
    if (this.resumeId) {
      if (pdfBtn) pdfBtn.href = `/api/resumes/${this.resumeId}/export/pdf`;
      if (docxBtn) docxBtn.href = `/api/resumes/${this.resumeId}/export/docx`;
    }
  }

  async exportFormat(fmt) {
    const saved = await this.saveResume();
    if (!saved) return;
    window.location.href = `/api/resumes/${saved.id}/export/${fmt}`;
  }

  async runAtsAnalysis() {
    const box = document.getElementById("atsResultsBox");
    if (!box) return;
    box.innerHTML = `<div class="text-muted small">Analyzing resume...</div>`;
    try {
      const res = await apiJson("/api/intelligence/ats", {
        method: "POST",
        body: JSON.stringify({
          resume: this.state,
          job_description: this.state.target_job_description || "",
        }),
      });
      this.renderIntelligenceReport(box, res);
    } catch (err) {
      box.innerHTML = `<div class="alert alert-danger small">${escapeHtml(err.message)}</div>`;
    }
  }

  async runJobMatch() {
    const jd = this.state.target_job_description || "";
    const box = document.getElementById("atsResultsBox");
    if (!jd.trim()) {
      showToast("Please paste a target job description first.", "warning");
      return;
    }
    try {
      const res = await apiJson("/api/intelligence/match", {
        method: "POST",
        body: JSON.stringify({ resume: this.state, job_description: jd }),
      });
      this.renderIntelligenceReport(box, res);
    } catch (err) {
      showToast(err.message, "danger");
    }
  }

  async customizeForJob() {
    const jd = this.state.target_job_description || "";
    if (!jd.trim()) {
      showToast("Please enter a target job description first.", "warning");
      return;
    }
    await this.saveResume();
    try {
      const res = await apiJson("/api/intelligence/customize", {
        method: "POST",
        body: JSON.stringify({
          resume_id: this.resumeId,
          resume: this.state,
          job_title: this.state.target_job_title,
          company_name: this.state.target_company,
          job_description: jd,
        }),
      });
      showToast(`Created customized copy "${res.saved_resume.title}"! Original preserved.`, "success");
      const box = document.getElementById("atsResultsBox");
      if (box) {
        this.renderIntelligenceReport(box, {
          ats: res.ats_analysis,
          match: res.match_report,
          recommendations: res.recommendations,
          customizedId: res.saved_resume.id,
        });
      }
    } catch (err) {
      showToast(err.message, "danger");
    }
  }

  renderIntelligenceReport(container, data) {
    const ats = data.ats;
    const match = data.match;
    const recs = data.recommendations || [];
    const scoreColor = ats.overall_score >= 75 ? "success" : ats.overall_score >= 50 ? "warning" : "danger";

    const bdLabels = {
      required_sections: "Required Sections",
      job_keyword_matching: "Job Keyword Matching",
      skills_relevance: "Skills Relevance",
      experience_relevance: "Experience & Projects",
      formatting_readability: "Formatting & Readability",
      contact_completeness: "Contact Completeness",
    };

    const bdHtml = Object.entries(ats.breakdown).map(([k, v]) => {
      const pct = Math.round((v.score / v.max) * 100);
      return `
        <div class="mb-2">
          <div class="d-flex justify-content-between small">
            <span>${bdLabels[k] || k}</span>
            <span class="fw-semibold">${v.score} / ${v.max}</span>
          </div>
          <div class="progress" style="height: 6px;">
            <div class="progress-bar bg-primary" style="width: ${pct}%"></div>
          </div>
        </div>`;
    }).join("");

    const matchedHtml = (ats.matched_keywords || []).slice(0, 14).map((k) =>
      `<span class="badge bg-success-subtle text-success border border-success-subtle me-1 mb-1">${escapeHtml(k)}</span>`
    ).join("");

    const missingHtml = (ats.missing_keywords || []).slice(0, 14).map((k) =>
      `<span class="badge bg-danger-subtle text-danger border border-danger-subtle me-1 mb-1">${escapeHtml(k)}</span>`
    ).join("");

    const recsHtml = recs.map((r) => `
      <li class="list-group-item px-0 py-2">
        <div class="fw-semibold small">[${escapeHtml(r.category)}] ${escapeHtml(r.title)}</div>
        <div class="text-muted small">${escapeHtml(r.detail)}</div>
      </li>`).join("");

    container.innerHTML = `
      <div class="p-3 border rounded bg-light-subtle">
        <div class="row g-2 mb-3">
          <div class="col-6">
            <div class="p-2 bg-white border rounded h-100">
              <div class="text-muted small fw-semibold">Overall ATS Score</div>
              <div class="fs-3 fw-bold text-${scoreColor}">${ats.overall_score} / 100</div>
              <div class="text-muted" style="font-size:0.74rem;">Measures structure, formatting, skills &amp; keyword readiness.</div>
            </div>
          </div>
          <div class="col-6">
            <div class="p-2 bg-white border rounded h-100">
              <div class="text-muted small fw-semibold">Job Description Match</div>
              <div class="fs-3 fw-bold text-primary">${match ? `${match.compatibility_percentage}%` : "N/A"}</div>
              <div class="text-muted" style="font-size:0.74rem;">Measures keyword overlap &amp; TF-IDF similarity with this JD.</div>
            </div>
          </div>
        </div>
        ${data.customizedId ? `<div class="alert alert-success py-2 small">Customized copy saved! <a href="/resume/edit?id=${data.customizedId}" class="fw-bold">Open Customized Resume</a></div>` : ""}
        ${bdHtml}
        ${matchedHtml ? `<div class="mt-3"><div class="small fw-semibold">Matched Keywords</div><div class="text-muted mb-1" style="font-size:0.74rem;">Job terms found in your resume:</div>${matchedHtml}</div>` : ""}
        ${missingHtml ? `<div class="mt-2"><div class="small fw-semibold">Missing Keywords</div><div class="text-muted mb-1" style="font-size:0.74rem;">Job terms not currently detected in your resume:</div>${missingHtml}</div>` : ""}
        ${recsHtml ? `<div class="mt-3"><div class="small fw-semibold">Recommendations</div><ul class="list-group list-group-flush">${recsHtml}</ul></div>` : ""}
        <div class="text-muted mt-2" style="font-size: 0.75rem;">${escapeHtml(ats.disclaimer)}</div>
      </div>`;
  }

  async improveEntryBullets(secIdx, entryIdx) {
    const entry = this.state.sections[secIdx].content[entryIdx];
    if (!entry || !entry.description) {
      showToast("Enter some rough notes or bullet points first.", "warning");
      return;
    }
    const styleEl = document.getElementById("writingStyleSelect");
    const style = styleEl ? styleEl.value : "professional";
    try {
      const res = await apiJson("/api/intelligence/writing-assist", {
        method: "POST",
        body: JSON.stringify({ mode: "bullet", text: entry.description, style }),
      });
      entry.description = res.result;
      this.renderSections();
      this.schedulePreview();
      showToast("Bullet points refined using deterministic writing rules.", "success");
    } catch (err) {
      showToast(err.message, "danger");
    }
  }

  async generateSummaryAssist() {
    const style = document.getElementById("writingStyleSelect")?.value || "professional";
    const skillsSec = this.state.sections.find((s) => s.section_type === "technical_skills");
    const skills = Array.isArray(skillsSec?.content) ? skillsSec.content : [];
    try {
      const res = await apiJson("/api/intelligence/writing-assist", {
        method: "POST",
        body: JSON.stringify({
          mode: "summary",
          role: this.state.personal_info.headline || "Professional",
          skills,
          style,
        }),
      });
      let sumSec = this.state.sections.find((s) => s.section_type === "summary");
      if (!sumSec) {
        sumSec = { section_type: "summary", title: "Professional Summary", is_visible: true, content: "" };
        this.state.sections.unshift(sumSec);
      }
      sumSec.content = res.result;
      this.renderSections();
      this.schedulePreview();
      showToast("Professional summary drafted from your profile.", "success");
    } catch (err) {
      showToast(err.message, "danger");
    }
  }
}
