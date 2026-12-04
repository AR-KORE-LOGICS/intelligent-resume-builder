"""
Scalable, data-driven catalog of 1,200+ professional resume templates.
Preserves all 22 original templates and expands across 50+ categories and
12+ distinct layout families with full ATS tiering and design tokens.
"""

TEMPLATE_CATEGORIES = [
    "Minimalist",
    "Modern",
    "Professional",
    "Corporate",
    "Executive",
    "Creative",
    "Academic",
    "Technical",
    "Software Engineering",
    "Data Science",
    "Artificial Intelligence",
    "Cybersecurity",
    "Information Technology",
    "Web Development",
    "Mobile Development",
    "DevOps and Cloud",
    "UI/UX Design",
    "Graphic Design",
    "Product Management",
    "Project Management",
    "Business Analysis",
    "Finance and Accounting",
    "Banking",
    "Marketing",
    "Digital Marketing",
    "Sales",
    "Human Resources",
    "Operations",
    "Mechanical Engineering",
    "Civil Engineering",
    "Electrical Engineering",
    "Electronics Engineering",
    "Healthcare",
    "Medical",
    "Pharmaceutical",
    "Education",
    "Research",
    "Legal",
    "Architecture",
    "Construction",
    "Hospitality",
    "Customer Service",
    "Supply Chain",
    "Logistics",
    "Government",
    "Fresher",
    "Internship",
    "Experienced Professional",
    "Career Change",
    "International Applications",
]

# 12 Distinct Structural Layout Archetypes
LAYOUT_ARCHETYPES = [
    {
        "layout_type": "single-column",
        "label": "Chronological Single-Column",
        "columns": 1,
        "sidebar": None,
        "timeline": False,
        "ats_tier": "ats_friendly",
        "header_styles": ["left-border-rule", "minimal-centered", "compact-split", "left-accent-stripe"],
        "section_styles": ["underline-uppercase", "full-rule", "classic-rule", "hairline"],
        "skill_displays": ["inline-comma", "inline-dot", "categorized-list", "grid-2col"],
    },
    {
        "layout_type": "timeline-vertical",
        "label": "Vertical Timeline",
        "columns": 1,
        "sidebar": None,
        "timeline": True,
        "ats_tier": "ats_friendly",
        "header_styles": ["left-accent-stripe", "corporate-bar", "asymmetric-split"],
        "section_styles": ["left-bar", "dot-accent", "accent-underline"],
        "skill_displays": ["pills", "inline-dot", "grid-2col"],
    },
    {
        "layout_type": "compact-dense",
        "label": "Compact High-Density",
        "columns": 1,
        "sidebar": None,
        "timeline": False,
        "ats_tier": "ats_friendly",
        "header_styles": ["compact-split", "tech-inline", "left-border-rule"],
        "section_styles": ["full-rule", "shaded-bar", "underline-uppercase"],
        "skill_displays": ["categorized-list", "grid-2col", "inline-comma"],
    },
    {
        "layout_type": "editorial-wide",
        "label": "Editorial Whitespace",
        "columns": 1,
        "sidebar": None,
        "timeline": False,
        "ats_tier": "ats_friendly",
        "header_styles": ["editorial-serif", "minimal-centered", "double-rule-centered"],
        "section_styles": ["hairline", "small-caps-rule", "classic-rule"],
        "skill_displays": ["inline-dot", "inline-comma"],
    },
    {
        "layout_type": "academic-cv",
        "label": "Academic Scholarly CV",
        "columns": 1,
        "sidebar": None,
        "timeline": False,
        "ats_tier": "ats_friendly",
        "header_styles": ["centered-academic", "compact-split", "double-rule-centered"],
        "section_styles": ["classic-rule", "underline-uppercase", "full-rule"],
        "skill_displays": ["categorized-list", "inline-comma"],
    },
    {
        "layout_type": "technical-matrix",
        "label": "Technical Matrix",
        "columns": 1,
        "sidebar": None,
        "timeline": False,
        "ats_tier": "ats_friendly",
        "header_styles": ["tech-inline", "tinted-box", "left-accent-stripe"],
        "section_styles": ["mono-tag", "shaded-bar", "left-bar"],
        "skill_displays": ["pills-mono", "grid-2col", "pills"],
    },
    {
        "layout_type": "card-sections",
        "label": "Framed Section Cards",
        "columns": 1,
        "sidebar": None,
        "timeline": False,
        "ats_tier": "ats_limited",
        "header_styles": ["tinted-box", "navy-banner", "asymmetric-split"],
        "section_styles": ["pill-badge", "shaded-bar", "left-bar"],
        "skill_displays": ["pills", "grid-2col"],
    },
    {
        "layout_type": "gutter-grid",
        "label": "Swiss Gutter Grid",
        "columns": 2,
        "sidebar": "gutter",
        "gutter_widths": ["20%", "24%", "28%"],
        "timeline": False,
        "ats_tier": "ats_limited",
        "header_styles": ["swiss-top", "compact-split", "left-border-rule", "minimal-centered"],
        "section_styles": ["left-gutter-label", "left-gutter-accent", "left-gutter-pill", "left-gutter-rule"],
        "skill_displays": ["inline-comma", "inline-dot", "pills", "categorized-list"],
    },
    {
        "layout_type": "two-column-bottom",
        "label": "Two-Column Lower Grid",
        "columns": 2,
        "sidebar": "bottom-grid",
        "timeline": False,
        "ats_tier": "ats_limited",
        "header_styles": ["tinted-box", "corporate-bar", "navy-banner", "asymmetric-split"],
        "section_styles": ["pill-badge", "shaded-bar", "accent-underline", "full-rule"],
        "skill_displays": ["pills", "categorized-list", "grid-2col"],
    },
    {
        "layout_type": "left-sidebar",
        "label": "Left Sidebar Split",
        "columns": 2,
        "sidebar": "left",
        "sidebar_widths": ["28%", "32%", "35%"],
        "timeline": False,
        "ats_tier": "creative_visual",
        "header_styles": ["sidebar-integrated", "monogram-sidebar", "top-bar-accent"],
        "section_styles": ["accent-underline", "left-bar", "shaded-bar", "hairline"],
        "skill_displays": ["pills-light", "categorized-list", "inline-dot"],
    },
    {
        "layout_type": "right-sidebar",
        "label": "Right Sidebar Split",
        "columns": 2,
        "sidebar": "right",
        "sidebar_widths": ["28%", "32%", "35%"],
        "timeline": False,
        "ats_tier": "creative_visual",
        "header_styles": ["full-width-clean", "navy-banner", "tinted-box", "left-accent-stripe"],
        "section_styles": ["underline-bold", "shaded-bar", "left-bar", "dot-accent"],
        "skill_displays": ["pills", "categorized-list", "grid-2col"],
    },
    {
        "layout_type": "asymmetric-split",
        "label": "Asymmetric Split",
        "columns": 2,
        "sidebar": "left",
        "sidebar_widths": ["34%", "36%", "38%"],
        "timeline": True,
        "ats_tier": "creative_visual",
        "header_styles": ["monogram-sidebar", "sidebar-integrated", "asymmetric-split"],
        "section_styles": ["dot-accent", "left-bar", "accent-underline", "shaded-bar"],
        "skill_displays": ["pills-light", "inline-dot", "categorized-list"],
    },
]

PALETTES = [
    ("Navy Classic", "#1e3a5f", "#2563eb", "#1e3a5f", "#ffffff"),
    ("Slate Cobalt", "#1e293b", "#0284c7", "#0f172a", "#ffffff"),
    ("Midnight Blue", "#0f2942", "#3b82f6", "#0f2942", "#f8fafc"),
    ("Monochrome Ink", "#111827", "#4b5563", "#1f2937", "#ffffff"),
    ("Deep Teal", "#134e4a", "#0d9488", "#115e59", "#ffffff"),
    ("Forest Emerald", "#14532d", "#16a34a", "#14532d", "#ffffff"),
    ("Burgundy Executive", "#4c0519", "#be123c", "#4c0519", "#ffffff"),
    ("Indigo Royal", "#1e1b4b", "#4f46e5", "#1e1b4b", "#ffffff"),
    ("Steel Neutral", "#334155", "#64748b", "#f1f5f9", "#0f172a"),
    ("Soft Ice Blue", "#1e3a8a", "#2563eb", "#eff6ff", "#1e293b"),
    ("Warm Charcoal", "#27272a", "#52525b", "#f4f4f5", "#18181b"),
    ("Ocean Cyan", "#164e63", "#0891b2", "#155e75", "#ffffff"),
]

FONTS_TECH = ["Segoe UI", "Calibri", "Helvetica", "Consolas"]
FONTS_CLASSIC = ["Georgia", "Times New Roman", "Calibri", "Segoe UI"]
FONTS_DESIGN = ["Segoe UI", "Helvetica", "Calibri", "Georgia"]
FONTS_GENERAL = ["Segoe UI", "Calibri", "Helvetica", "Georgia"]

TECH_CATS = {
    "Technical", "Software Engineering", "Data Science", "Artificial Intelligence",
    "Cybersecurity", "Information Technology", "Web Development", "Mobile Development", "DevOps and Cloud",
}
CLASSIC_CATS = {"Academic", "Legal", "Research", "Executive", "Government"}
DESIGN_CATS = {"Creative", "UI/UX Design", "Graphic Design", "Architecture"}
BULLET_STYLES = ["disc", "square", "dash", "arrow"]
DIVIDER_WEIGHTS = ["1px", "1.5px", "2px", "double"]

# Category expansion plan matching the 10-group target (>= 1,160 new + 22 base = 1,222 templates)
CATEGORY_PLAN = [
    # Group 1: Professional & Corporate (155)
    ("Professional", "General Professional", "All Levels", 45),
    ("Corporate", "Enterprise & Consulting", "Mid-Senior", 45),
    ("Legal", "Law & Compliance", "Mid-Senior", 35),
    ("Government", "Public Sector & Policy", "All Levels", 30),
    # Group 2: Modern & Minimalist (155)
    ("Modern", "Contemporary Clean", "All Levels", 75),
    ("Minimalist", "Typographic Minimal", "All Levels", 80),
    # Group 3: Technical & IT (210)
    ("Technical", "General Engineering", "Mid-Senior", 30),
    ("Software Engineering", "Backend & Systems", "Mid-Senior", 35),
    ("Data Science", "Analytics & ML", "Mid-Senior", 25),
    ("Artificial Intelligence", "ML & LLM Engineering", "Mid-Senior", 20),
    ("Cybersecurity", "Security & Risk", "Mid-Senior", 25),
    ("Information Technology", "IT Systems & Support", "All Levels", 25),
    ("Web Development", "Frontend & Full-Stack", "All Levels", 25),
    ("Mobile Development", "iOS & Android", "Mid-Level", 15),
    ("DevOps and Cloud", "Cloud & Infrastructure", "Senior", 20),
    # Group 4: Creative & Design (105)
    ("Creative", "Editorial & Studio", "All Levels", 35),
    ("UI/UX Design", "Product & Interaction Design", "Mid-Senior", 30),
    ("Graphic Design", "Visual & Brand Design", "All Levels", 20),
    ("Architecture", "Architectural Design", "Mid-Senior", 20),
    # Group 5: Engineering & Science (125)
    ("Mechanical Engineering", "Design & Manufacturing", "Mid-Senior", 25),
    ("Civil Engineering", "Structural & Infrastructure", "Mid-Senior", 25),
    ("Electrical Engineering", "Power & Controls", "Mid-Senior", 25),
    ("Electronics Engineering", "Embedded & VLSI", "Mid-Senior", 20),
    ("Construction", "Site & Project Engineering", "Mid-Senior", 15),
    ("Research", "Scientific & Lab R&D", "Academic/Mid", 15),
    # Group 6: Business & Finance (120)
    ("Product Management", "Product Strategy", "Mid-Senior", 15),
    ("Project Management", "PMO & Delivery", "Mid-Senior", 15),
    ("Business Analysis", "Strategy & BI", "Mid-Level", 12),
    ("Finance and Accounting", "FP&A & Audit", "Mid-Senior", 18),
    ("Banking", "Investment & Retail Banking", "Mid-Senior", 12),
    ("Marketing", "Brand & Growth", "All Levels", 12),
    ("Digital Marketing", "Performance & SEO", "All Levels", 10),
    ("Sales", "B2B & Enterprise Sales", "All Levels", 10),
    ("Human Resources", "Talent & People Ops", "All Levels", 8),
    ("Operations", "Business Operations", "Mid-Senior", 8),
    # Group 7: Academic & Education (85)
    ("Academic", "Faculty & Postdoctoral CV", "Academic", 45),
    ("Education", "Teaching & Administration", "All Levels", 40),
    # Group 8: Healthcare & Medical (65)
    ("Healthcare", "Clinical & Allied Health", "All Levels", 25),
    ("Medical", "Physicians & Nursing", "Mid-Senior", 20),
    ("Pharmaceutical", "Pharma & Clinical Trials", "Mid-Senior", 20),
    # Group 9: Fresher & Internship (105)
    ("Fresher", "Graduate Entry-Level", "Fresher", 45),
    ("Internship", "Student & Co-op", "Fresher", 30),
    ("Hospitality", "Hotel & Event Management", "Entry-Mid", 15),
    ("Customer Service", "Client Support & Success", "Entry-Mid", 15),
    # Group 10: Executive & Specialized (105)
    ("Executive", "C-Suite & VP Leadership", "Executive", 35),
    ("Experienced Professional", "Senior Individual Contributor", "Senior", 25),
    ("Supply Chain", "Procurement & Planning", "Mid-Senior", 15),
    ("Logistics", "Distribution & Fleet", "Mid-Senior", 10),
    ("Career Change", "Functional & Transferable", "All Levels", 10),
    ("International Applications", "Global CV Format", "All Levels", 10),
]

STYLE_PREFIXES = [
    "Apex", "Meridian", "Vanguard", "Summit", "Vertex", "Horizon", "Sterling", "Clarity",
    "Atlas", "Beacon", "Pinnacle", "Harbor", "Crest", "Prime", "Nexus", "Vector",
    "Cascade", "Prism", "Solstice", "Monarch", "Origin", "Core", "Elevate", "Civic",
    "Bridge", "Anchor", "Focus", "Pulse", "Linear", "Canvas", "Bespoke", "Signature",
    "Granite", "Cobalt", "Ivory", "Nordic", "Metro", "Studio", "Scholastic", "Frontier",
]

# Original 22 templates preserved with exact slugs
BASE_TEMPLATES = [
    {
        "slug": "professional-clean",
        "name": "Professional Clean",
        "category": "Professional",
        "subcategory": "General Professional",
        "career_level": "All Levels",
        "ats_tier": "ats_friendly",
        "intended_audience": "All professionals seeking maximum ATS readability.",
        "description": "ATS-gold-standard single-column layout with crisp section dividers and balanced spacing.",
        "layout_type": "single-column",
        "default_font": "Segoe UI",
        "default_primary_color": "#1e3a5f",
        "default_accent_color": "#2563eb",
        "is_ats_friendly": True,
        "config": {"header_style": "left-border-rule", "section_style": "underline-uppercase", "columns": 1, "sidebar": None, "timeline": False, "skill_display": "inline-comma"},
    },
    {
        "slug": "consulting-brief",
        "name": "Consulting Brief",
        "category": "Professional",
        "subcategory": "Enterprise & Consulting",
        "career_level": "Mid-Senior",
        "ats_tier": "ats_friendly",
        "intended_audience": "Management consultants and analysts.",
        "description": "Management-consulting style high-density single column with crisp horizontal rules.",
        "layout_type": "compact-dense",
        "default_font": "Calibri",
        "default_primary_color": "#0f172a",
        "default_accent_color": "#1d4ed8",
        "is_ats_friendly": True,
        "config": {"header_style": "compact-split", "section_style": "full-rule", "columns": 1, "sidebar": None, "timeline": False, "skill_display": "categorized-list"},
    },
    {
        "slug": "modern-slate",
        "name": "Modern Slate",
        "category": "Modern",
        "subcategory": "Contemporary Clean",
        "career_level": "All Levels",
        "ats_tier": "ats_friendly",
        "intended_audience": "Modern corporate and tech professionals.",
        "description": "Contemporary header with left accent stripe and clean timeline experience.",
        "layout_type": "timeline-vertical",
        "default_font": "Segoe UI",
        "default_primary_color": "#1e293b",
        "default_accent_color": "#0284c7",
        "is_ats_friendly": True,
        "config": {"header_style": "left-accent-stripe", "section_style": "left-bar", "columns": 1, "sidebar": None, "timeline": True, "skill_display": "pills"},
    },
    {
        "slug": "metro-sidebar",
        "name": "Metro Sidebar",
        "category": "Modern",
        "subcategory": "Contemporary Clean",
        "career_level": "All Levels",
        "ats_tier": "creative_visual",
        "intended_audience": "Professionals preferring a dark sidebar visual layout.",
        "description": "32% dark-navy left sidebar for contact & skills paired with a spacious white main column.",
        "layout_type": "left-sidebar",
        "default_font": "Segoe UI",
        "default_primary_color": "#1e3a5f",
        "default_accent_color": "#38bdf8",
        "is_ats_friendly": False,
        "config": {"header_style": "sidebar-integrated", "section_style": "accent-underline", "columns": 2, "sidebar": "left", "sidebar_width": "32%", "sidebar_bg": "#1e3a5f", "sidebar_text": "#ffffff", "timeline": False, "skill_display": "pills-light"},
    },
    {
        "slug": "modern-dual-tone",
        "name": "Modern Dual Tone",
        "category": "Modern",
        "subcategory": "Contemporary Clean",
        "career_level": "All Levels",
        "ats_tier": "ats_limited",
        "intended_audience": "Professionals wanting a modern header box with a 2-column lower grid.",
        "description": "Soft tinted rounded header box with a two-column lower grid for skills and credentials.",
        "layout_type": "two-column-bottom",
        "default_font": "Segoe UI",
        "default_primary_color": "#1e3a8a",
        "default_accent_color": "#3b82f6",
        "is_ats_friendly": True,
        "config": {"header_style": "tinted-box", "section_style": "pill-badge", "columns": 2, "sidebar": "bottom-grid", "timeline": False, "skill_display": "pills"},
    },
    {
        "slug": "minimal-mono",
        "name": "Minimal Monochrome",
        "category": "Minimalist",
        "subcategory": "Typographic Minimal",
        "career_level": "All Levels",
        "ats_tier": "ats_friendly",
        "intended_audience": "Minimalists and traditional applicants.",
        "description": "Pure black-and-white typographic layout with generous whitespace and hairline rules.",
        "layout_type": "single-column",
        "default_font": "Helvetica",
        "default_primary_color": "#111827",
        "default_accent_color": "#4b5563",
        "is_ats_friendly": True,
        "config": {"header_style": "minimal-centered", "section_style": "hairline", "columns": 1, "sidebar": None, "timeline": False, "skill_display": "inline-dot"},
    },
    {
        "slug": "swiss-grid",
        "name": "Swiss Grid",
        "category": "Minimalist",
        "subcategory": "Typographic Minimal",
        "career_level": "All Levels",
        "ats_tier": "ats_limited",
        "intended_audience": "Design-minded engineers and architects.",
        "description": "Classic Swiss design with a 22% left label gutter and 78% structured content column.",
        "layout_type": "gutter-grid",
        "default_font": "Segoe UI",
        "default_primary_color": "#0f172a",
        "default_accent_color": "#2563eb",
        "is_ats_friendly": True,
        "config": {"header_style": "swiss-top", "section_style": "left-gutter-label", "columns": 2, "sidebar": "gutter", "gutter_width": "22%", "timeline": False, "skill_display": "inline-comma"},
    },
    {
        "slug": "minimal-serif",
        "name": "Minimal Editorial Serif",
        "category": "Minimalist",
        "subcategory": "Typographic Minimal",
        "career_level": "All Levels",
        "ats_tier": "ats_friendly",
        "intended_audience": "Writers, editors, legal, and academic applicants.",
        "description": "Refined editorial serif typography with subtle muted accents and airy line spacing.",
        "layout_type": "editorial-wide",
        "default_font": "Georgia",
        "default_primary_color": "#1f2937",
        "default_accent_color": "#6b7280",
        "is_ats_friendly": True,
        "config": {"header_style": "editorial-serif", "section_style": "small-caps-rule", "columns": 1, "sidebar": None, "timeline": False, "skill_display": "inline-comma"},
    },
    {
        "slug": "corporate-blue",
        "name": "Corporate Blue",
        "category": "Corporate",
        "subcategory": "Enterprise & Consulting",
        "career_level": "Mid-Senior",
        "ats_tier": "ats_friendly",
        "intended_audience": "Corporate managers, analysts, and finance professionals.",
        "description": "Structured corporate layout with shaded section header bars and clear contact strip.",
        "layout_type": "single-column",
        "default_font": "Calibri",
        "default_primary_color": "#1e3a5f",
        "default_accent_color": "#1d4ed8",
        "is_ats_friendly": True,
        "config": {"header_style": "corporate-bar", "section_style": "shaded-bar", "columns": 1, "sidebar": None, "timeline": False, "skill_display": "grid-2col"},
    },
    {
        "slug": "enterprise-right",
        "name": "Enterprise Right Sidebar",
        "category": "Corporate",
        "subcategory": "Enterprise & Consulting",
        "career_level": "Mid-Senior",
        "ats_tier": "creative_visual",
        "intended_audience": "Corporate and business leaders.",
        "description": "Main experience column on the left with a subtle light-slate right sidebar for skills & education.",
        "layout_type": "right-sidebar",
        "default_font": "Segoe UI",
        "default_primary_color": "#0f2942",
        "default_accent_color": "#2563eb",
        "is_ats_friendly": False,
        "config": {"header_style": "full-width-clean", "section_style": "underline-bold", "columns": 2, "sidebar": "right", "sidebar_width": "32%", "sidebar_bg": "#f1f5f9", "sidebar_text": "#0f172a", "timeline": False, "skill_display": "pills"},
    },
    {
        "slug": "creative-atelier",
        "name": "Creative Atelier",
        "category": "Creative",
        "subcategory": "Editorial & Studio",
        "career_level": "All Levels",
        "ats_tier": "ats_friendly",
        "intended_audience": "Designers and creative technologists.",
        "description": "Bold asymmetric split header with accent block, pill tags, and timeline markers.",
        "layout_type": "timeline-vertical",
        "default_font": "Segoe UI",
        "default_primary_color": "#0f172a",
        "default_accent_color": "#0d9488",
        "is_ats_friendly": True,
        "config": {"header_style": "asymmetric-split", "section_style": "dot-accent", "columns": 1, "sidebar": None, "timeline": True, "skill_display": "pills"},
    },
    {
        "slug": "studio-coral",
        "name": "Studio Sidebar",
        "category": "Creative",
        "subcategory": "Editorial & Studio",
        "career_level": "All Levels",
        "ats_tier": "creative_visual",
        "intended_audience": "Creative directors, UI/UX designers, and marketers.",
        "description": "Teal-slate left sidebar with initials monogram badge and structured content cards.",
        "layout_type": "left-sidebar",
        "default_font": "Segoe UI",
        "default_primary_color": "#134e4a",
        "default_accent_color": "#14b8a6",
        "is_ats_friendly": False,
        "config": {"header_style": "monogram-sidebar", "section_style": "left-bar", "columns": 2, "sidebar": "left", "sidebar_width": "33%", "sidebar_bg": "#115e59", "sidebar_text": "#ffffff", "timeline": False, "skill_display": "pills-light"},
    },
    {
        "slug": "academic-cv",
        "name": "Academic CV",
        "category": "Academic",
        "subcategory": "Faculty & Postdoctoral CV",
        "career_level": "Academic",
        "ats_tier": "ats_friendly",
        "intended_audience": "Professors, researchers, and PhD candidates.",
        "description": "Traditional scholarly CV in Georgia serif prioritizing education, publications, and research.",
        "layout_type": "academic-cv",
        "default_font": "Georgia",
        "default_primary_color": "#1e293b",
        "default_accent_color": "#334155",
        "is_ats_friendly": True,
        "config": {"header_style": "centered-academic", "section_style": "classic-rule", "columns": 1, "sidebar": None, "timeline": False, "skill_display": "inline-comma"},
    },
    {
        "slug": "research-fellow",
        "name": "Research Fellow",
        "category": "Academic",
        "subcategory": "Faculty & Postdoctoral CV",
        "career_level": "Academic",
        "ats_tier": "ats_friendly",
        "intended_audience": "Research fellows and grant applicants.",
        "description": "Clean academic layout with two-column contact header and structured publication entries.",
        "layout_type": "academic-cv",
        "default_font": "Times New Roman",
        "default_primary_color": "#1e3a5f",
        "default_accent_color": "#2563eb",
        "is_ats_friendly": True,
        "config": {"header_style": "compact-split", "section_style": "underline-uppercase", "columns": 1, "sidebar": None, "timeline": False, "skill_display": "categorized-list"},
    },
    {
        "slug": "tech-stack",
        "name": "Tech Stack Matrix",
        "category": "Technical",
        "subcategory": "General Engineering",
        "career_level": "Mid-Senior",
        "ats_tier": "ats_friendly",
        "intended_audience": "Software and systems engineers.",
        "description": "Engineering-focused layout with technical skills matrix, project highlights, and GitHub links.",
        "layout_type": "technical-matrix",
        "default_font": "Segoe UI",
        "default_primary_color": "#0f172a",
        "default_accent_color": "#2563eb",
        "is_ats_friendly": True,
        "config": {"header_style": "tech-inline", "section_style": "mono-tag", "columns": 1, "sidebar": None, "timeline": False, "skill_display": "pills-mono"},
    },
    {
        "slug": "dev-terminal",
        "name": "Developer Sidebar",
        "category": "Technical",
        "subcategory": "General Engineering",
        "career_level": "Mid-Senior",
        "ats_tier": "creative_visual",
        "intended_audience": "Full-stack and DevOps engineers.",
        "description": "Dark-slate technical sidebar for stack, tools, and certifications with project-centric main pane.",
        "layout_type": "left-sidebar",
        "default_font": "Consolas",
        "default_primary_color": "#0f172a",
        "default_accent_color": "#3b82f6",
        "is_ats_friendly": False,
        "config": {"header_style": "sidebar-integrated", "section_style": "left-bar", "columns": 2, "sidebar": "left", "sidebar_width": "30%", "sidebar_bg": "#0f172a", "sidebar_text": "#f8fafc", "timeline": False, "skill_display": "pills-light"},
    },
    {
        "slug": "fresher-launchpad",
        "name": "Fresher Launchpad",
        "category": "Fresher",
        "subcategory": "Graduate Entry-Level",
        "career_level": "Fresher",
        "ats_tier": "ats_friendly",
        "intended_audience": "Recent graduates and entry-level job seekers.",
        "description": "Graduate-friendly layout spotlighting education, academic projects, internships, and core skills.",
        "layout_type": "single-column",
        "default_font": "Segoe UI",
        "default_primary_color": "#1d4ed8",
        "default_accent_color": "#0ea5e9",
        "is_ats_friendly": True,
        "config": {"header_style": "tinted-box", "section_style": "accent-underline", "columns": 1, "sidebar": None, "timeline": False, "skill_display": "pills"},
    },
    {
        "slug": "campus-bright",
        "name": "Campus Two-Column",
        "category": "Fresher",
        "subcategory": "Graduate Entry-Level",
        "career_level": "Fresher",
        "ats_tier": "creative_visual",
        "intended_audience": "University students and campus recruits.",
        "description": "Balanced two-column graduate resume pairing education & skills on the right with projects & internships on the left.",
        "layout_type": "right-sidebar",
        "default_font": "Segoe UI",
        "default_primary_color": "#1e3a5f",
        "default_accent_color": "#2563eb",
        "is_ats_friendly": False,
        "config": {"header_style": "full-width-clean", "section_style": "shaded-bar", "columns": 2, "sidebar": "right", "sidebar_width": "35%", "sidebar_bg": "#eff6ff", "sidebar_text": "#1e293b", "timeline": False, "skill_display": "pills"},
    },
    {
        "slug": "senior-impact",
        "name": "Senior Impact",
        "category": "Experienced Professional",
        "subcategory": "Senior Individual Contributor",
        "career_level": "Senior",
        "ats_tier": "ats_friendly",
        "intended_audience": "Experienced professionals with 5+ years of impact.",
        "description": "Achievement-driven layout with bold role headers and structured single-column hierarchy.",
        "layout_type": "single-column",
        "default_font": "Calibri",
        "default_primary_color": "#1e293b",
        "default_accent_color": "#1d4ed8",
        "is_ats_friendly": True,
        "config": {"header_style": "left-border-rule", "section_style": "full-rule", "columns": 1, "sidebar": None, "timeline": False, "skill_display": "grid-2col"},
    },
    {
        "slug": "career-timeline",
        "name": "Career Timeline",
        "category": "Experienced Professional",
        "subcategory": "Senior Individual Contributor",
        "career_level": "Senior",
        "ats_tier": "ats_friendly",
        "intended_audience": "Experienced professionals showcasing steady progression.",
        "description": "Visual vertical timeline connecting career progression, promotions, and milestones.",
        "layout_type": "timeline-vertical",
        "default_font": "Segoe UI",
        "default_primary_color": "#1e3a5f",
        "default_accent_color": "#2563eb",
        "is_ats_friendly": True,
        "config": {"header_style": "corporate-bar", "section_style": "left-bar", "columns": 1, "sidebar": None, "timeline": True, "skill_display": "pills"},
    },
    {
        "slug": "classic-executive",
        "name": "Classic Executive",
        "category": "Executive",
        "subcategory": "C-Suite & VP Leadership",
        "career_level": "Executive",
        "ats_tier": "ats_friendly",
        "intended_audience": "Directors, VPs, and C-suite executives.",
        "description": "Authoritative centered header with double-line rule and refined executive hierarchy.",
        "layout_type": "single-column",
        "default_font": "Georgia",
        "default_primary_color": "#0f172a",
        "default_accent_color": "#1e3a5f",
        "is_ats_friendly": True,
        "config": {"header_style": "double-rule-centered", "section_style": "classic-rule", "columns": 1, "sidebar": None, "timeline": False, "skill_display": "inline-dot"},
    },
    {
        "slug": "boardroom-navy",
        "name": "Boardroom Navy",
        "category": "Executive",
        "subcategory": "C-Suite & VP Leadership",
        "career_level": "Executive",
        "ats_tier": "creative_visual",
        "intended_audience": "Board members and senior executives.",
        "description": "Full-width deep navy header banner with a refined two-column executive summary and skills layout.",
        "layout_type": "right-sidebar",
        "default_font": "Segoe UI",
        "default_primary_color": "#0f2942",
        "default_accent_color": "#2563eb",
        "is_ats_friendly": False,
        "config": {"header_style": "navy-banner", "section_style": "underline-bold", "columns": 2, "sidebar": "right", "sidebar_width": "30%", "sidebar_bg": "#f8fafc", "sidebar_text": "#0f172a", "timeline": False, "skill_display": "categorized-list"},
    },
]


def _slugify(text: str) -> str:
    return "".join(c if c.isalnum() else "-" for c in text.lower()).strip("-")


def _generate_expanded_templates() -> list[dict]:
    """Deterministically generate 1,200+ structurally diverse templates across all 50 categories."""
    templates = list(BASE_TEMPLATES)
    used_slugs = {t["slug"] for t in templates}

    global_idx = 0
    for cat, subcat, career_level, count in CATEGORY_PLAN:
        cat_slug = _slugify(cat)
        if cat in TECH_CATS:
            font_pool = FONTS_TECH
        elif cat in CLASSIC_CATS:
            font_pool = FONTS_CLASSIC
        elif cat in DESIGN_CATS:
            font_pool = FONTS_DESIGN
        else:
            font_pool = FONTS_GENERAL

        for i in range(count):
            arch = LAYOUT_ARCHETYPES[(global_idx + i) % len(LAYOUT_ARCHETYPES)]
            pal = PALETTES[(global_idx * 5 + i * 3) % len(PALETTES)]
            font = font_pool[(global_idx + i * 3) % len(font_pool)]

            h_style = arch["header_styles"][(i * 3 + global_idx) % len(arch["header_styles"])]
            s_style = arch["section_styles"][(i * 5 + global_idx // 2) % len(arch["section_styles"])]
            sk_disp = arch["skill_displays"][(i * 7 + global_idx) % len(arch["skill_displays"])]
            bullet_style = BULLET_STYLES[(global_idx + i * 3) % len(BULLET_STYLES)]
            divider_weight = DIVIDER_WEIGHTS[(global_idx * 3 + i) % len(DIVIDER_WEIGHTS)]
            margin_pref = ("compact", "normal", "wide")[(global_idx + i) % 3]

            prefix = STYLE_PREFIXES[(global_idx + i) % len(STYLE_PREFIXES)]
            pal_name, pri, acc, sb_bg, sb_fg = pal

            slug = f"{cat_slug}-{_slugify(prefix)}-{i + 1:02d}"
            while slug in used_slugs:
                slug += "-v"
            used_slugs.add(slug)

            name = f"{prefix} {cat} {i + 1:02d}"
            ats_tier = arch["ats_tier"]
            is_ats = ats_tier == "ats_friendly"

            cfg = {
                "header_style": h_style,
                "section_style": s_style,
                "columns": arch["columns"],
                "sidebar": arch["sidebar"],
                "timeline": arch["timeline"],
                "skill_display": sk_disp,
                "bullet_style": bullet_style,
                "divider_weight": divider_weight,
                "margin_default": margin_pref,
                "card_sections": arch["layout_type"] == "card-sections",
                "compact_density": arch["layout_type"] == "compact-dense",
            }
            if arch.get("sidebar_widths"):
                cfg["sidebar_width"] = arch["sidebar_widths"][(global_idx + i) % len(arch["sidebar_widths"])]
                cfg["sidebar_bg"] = sb_bg
                cfg["sidebar_text"] = sb_fg
            elif arch.get("sidebar_width"):
                cfg["sidebar_width"] = arch["sidebar_width"]
                cfg["sidebar_bg"] = sb_bg
                cfg["sidebar_text"] = sb_fg
            if arch.get("gutter_widths"):
                cfg["gutter_width"] = arch["gutter_widths"][(global_idx + i) % len(arch["gutter_widths"])]
            elif arch.get("gutter_width"):
                cfg["gutter_width"] = arch["gutter_width"]

            desc = (
                f"{arch['label']} design tailored for {cat} ({subcat}) roles. "
                f"Features {pal_name.lower()} accents, {font} typography, and {sk_disp.replace('-', ' ')} skills."
            )

            templates.append({
                "slug": slug,
                "name": name,
                "category": cat,
                "subcategory": subcat,
                "career_level": career_level,
                "ats_tier": ats_tier,
                "intended_audience": f"{career_level} candidates in {cat} ({subcat}).",
                "description": desc,
                "layout_type": arch["layout_type"],
                "default_font": font,
                "default_primary_color": pri,
                "default_accent_color": acc,
                "is_ats_friendly": is_ats,
                "config": cfg,
            })
            global_idx += 1

    return templates


TEMPLATES = _generate_expanded_templates()
TEMPLATE_MAP = {t["slug"]: t for t in TEMPLATES}


def get_template_meta(slug: str) -> dict:
    return TEMPLATE_MAP.get(slug, TEMPLATE_MAP["professional-clean"])
