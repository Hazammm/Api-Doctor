import os
import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = Presentation()
    # Set slide dimensions to widescreen 16:9 (13.333 x 7.5 inches)
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Color Palette: Premium Dark Tech Theme
    BG_DARK = RGBColor(15, 23, 42)        # #0F172A (Deep Slate)
    CARD_BG = RGBColor(30, 41, 59)        # #1E293B (Slate 800)
    ACCENT_CYAN = RGBColor(6, 182, 212)    # #06B6D4 (Cyan 500)
    ACCENT_GREEN = RGBColor(16, 185, 129)  # #10B981 (Emerald 500)
    TEXT_WHITE = RGBColor(248, 250, 252)   # #F8FAFC
    TEXT_MUTED = RGBColor(148, 163, 184)   # #94A3B8
    TEXT_YELLOW = RGBColor(245, 158, 11)   # #F59E0B

    blank_slide_layout = prs.slide_layouts[6]

    def add_blank_slide_with_bg():
        slide = prs.slides.add_slide(blank_slide_layout)
        # Add background rectangle
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_DARK
        bg.line.fill.background()
        return slide

    def add_header(slide, slide_num, title_text, category_text="APIDOCTOR FYP DEFENSE"):
        # Category Eyebrow
        txBox = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(10), Inches(0.4))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = f"{category_text} • SLIDE {slide_num}/15"
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN
        p.font.name = "Consolas"

        # Title
        txBox2 = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.5), Inches(0.8))
        tf2 = txBox2.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = title_text
        p2.font.size = Pt(24)
        p2.font.bold = True
        p2.font.color.rgb = TEXT_WHITE
        p2.font.name = "Segoe UI"

    def add_card(slide, left, top, width, height, bg_color=CARD_BG, border_color=None):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        if border_color:
            card.line.color.rgb = border_color
            card.line.width = Pt(1.5)
        else:
            card.line.fill.background()
        return card

    # =========================================================================
    # SLIDE 1: Title Slide
    # =========================================================================
    s1 = add_blank_slide_with_bg()
    
    # Title Box Card
    add_card(s1, 1.0, 1.2, 11.333, 5.1, CARD_BG, ACCENT_CYAN)

    # Title Text
    tb1 = s1.shapes.add_textbox(Inches(1.5), Inches(1.6), Inches(10.333), Inches(2.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.text = "APIDoctor"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN
    p.font.name = "Segoe UI"

    p_sub = tf1.add_paragraph()
    p_sub.text = "Automated Program Repair for Dependency-Induced Breaking Changes in Python Ecosystems"
    p_sub.font.size = Pt(22)
    p_sub.font.bold = True
    p_sub.font.color.rgb = TEXT_WHITE
    p_sub.font.name = "Segoe UI"

    # Info Box
    tb_info = s1.shapes.add_textbox(Inches(1.5), Inches(4.2), Inches(10.333), Inches(1.8))
    tf_info = tb_info.text_frame
    
    p1 = tf_info.paragraphs[0]
    p1.text = "🎓 Final Year Project (FYP) Defense • BS Computer Science"
    p1.font.size = Pt(15)
    p1.font.color.rgb = ACCENT_GREEN
    p1.font.name = "Segoe UI"

    p2 = tf_info.add_paragraph()
    p2.text = "Presenter: FYP Candidate  |  Supervisor: Department Project Advisor"
    p2.font.size = Pt(14)
    p2.font.color.rgb = TEXT_MUTED
    p2.font.name = "Segoe UI"

    # =========================================================================
    # SLIDE 2: Problem Statement
    # =========================================================================
    s2 = add_blank_slide_with_bg()
    add_header(s2, 2, "Problem Statement: Dependency Upgrades Break Software")

    # Left Card - The Challenge
    add_card(s2, 0.8, 1.6, 5.6, 5.2, CARD_BG)
    tb = s2.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(5.0), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "⚠️ The Upstream Evolution Dilemma"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = TEXT_YELLOW

    bullets_left = [
        "Modern apps rely on hundreds of third-party PyPI packages.",
        "Major/minor library upgrades frequently refactor APIs, remove functions, or alter parameters.",
        "Downstream code crashes at runtime or fails compilation.",
        "Developers defer updates, leaving systems exposed to security vulnerabilities."
    ]
    for b in bullets_left:
        p = tf.add_paragraph()
        p.text = f"• {b}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(10)

    # Right Card - Dependabot Limitations
    add_card(s2, 6.8, 1.6, 5.7, 5.2, CARD_BG)
    tb = s2.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.1), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "❌ Current Tool Limitations"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = RGBColor(239, 68, 68)

    bullets_right = [
        "Tools like Dependabot & Renovate only bump version strings in requirements.txt.",
        "They do NOT repair broken code inside your repository.",
        "Developers waste hours inspecting stack traces, reading migration guides, and crafting manual PRs.",
        "APIDoctor bridges this gap with end-to-end automated code repair."
    ]
    for b in bullets_right:
        p = tf.add_paragraph()
        p.text = f"• {b}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(10)

    # =========================================================================
    # SLIDE 3: Solution Overview
    # =========================================================================
    s3 = add_blank_slide_with_bg()
    add_header(s3, 3, "Solution Overview: The APIDoctor 5-Module Pipeline")

    modules_info = [
        ("M1: Dependency Scanner", "Statically parses requirements, pyproject, setup.cfg, and setup.py manifests.", ACCENT_CYAN),
        ("M2: Changelog Monitor", "Queries PyPI API, GitHub releases, & 26-entry curated breaking change dataset.", ACCENT_CYAN),
        ("M3: AST Analyzer", "LibCST visitor resolving import aliases, relative imports, & chained call sites.", ACCENT_CYAN),
        ("M4: LLM Patch Generator", "Claude 3.5 Sonnet prompt engine + ast.parse() syntax validation pipeline.", ACCENT_GREEN),
        ("M5: GitHub PR Automator", "PyGithub workflow creating branches, committing patches, & opening Pull Requests.", ACCENT_GREEN),
    ]

    for idx, (m_title, m_desc, col) in enumerate(modules_info):
        top_pos = 1.6 + (idx * 1.02)
        add_card(s3, 0.8, top_pos, 11.7, 0.9, CARD_BG, col)
        tb = s3.shapes.add_textbox(Inches(1.1), Inches(top_pos + 0.1), Inches(11.0), Inches(0.7))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = m_title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = col
        
        p_desc = tf.add_paragraph()
        p_desc.text = m_desc
        p_desc.font.size = Pt(12)
        p_desc.font.color.rgb = TEXT_WHITE

    # =========================================================================
    # SLIDE 4: Architecture
    # =========================================================================
    s4 = add_blank_slide_with_bg()
    add_header(s4, 4, "System Architecture & Continuous Dataflow")

    add_card(s4, 0.8, 1.6, 11.7, 5.2, CARD_BG)
    tb = s4.shapes.add_textbox(Inches(1.2), Inches(1.8), Inches(10.9), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "🏗️ End-to-End System Pipeline Architecture"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN

    arch_details = [
        ("FastAPI Backend & Async Orchestration", "FastAPI router manages scan lifecycle via background threading and SQLite persistence."),
        ("LibCST Concrete Syntax Tree Processing", "Preserves exact code formatting, comments, and whitespace across round-trip transformations."),
        ("Anthropic Claude AI Prompt System", "Contextual prompt engineering including file path, enclosing scope, old/new API schemas."),
        ("Real-time WebSockets & React UI", "Streams pipeline logs live to the dashboard and renders code diff previews (- Original / + Fix)."),
        ("Dual Execution Modes", "Full production API mode with LLM & GitHub tokens + offline fallback simulation mode.")
    ]

    for title, desc in arch_details:
        p = tf.add_paragraph()
        p.text = f"• {title}: {desc}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(12)

    # =========================================================================
    # SLIDE 5: Module 1
    # =========================================================================
    s5 = add_blank_slide_with_bg()
    add_header(s5, 5, "Module 1: Dependency Scanner & Multi-Manifest Extraction")

    add_card(s5, 0.8, 1.6, 5.6, 5.2, CARD_BG)
    tb1 = s5.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(5.0), Inches(4.8))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.text = "📄 Supported Manifest Parsers"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN

    m1_points = [
        "requirements.txt: Regex parser for PEP 508 specifiers (==, >=, ~=).",
        "pyproject.toml: Native tomllib parser extracting PEP 621 dependencies.",
        "setup.cfg: configparser for [options] install_requires.",
        "setup.py: Static ast.parse() extraction without executing untrusted code."
    ]
    for pt in m1_points:
        p = tf1.add_paragraph()
        p.text = f"• {pt}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(10)

    # Right Card Code Snippet Example
    add_card(s5, 6.8, 1.6, 5.7, 5.2, CARD_BG, ACCENT_CYAN)
    tb2 = s5.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.1), Inches(4.8))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "⚡ Key Engineering Feature: Safe AST Parsing"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = ACCENT_GREEN

    code_text = (
        "# Instead of unsafe exec(setup.py):\n"
        "tree = ast.parse(setup_content)\n"
        "for node in ast.walk(tree):\n"
        "    if isinstance(node, ast.Call):\n"
        "        # extract install_requires list safely\n"
        "        deps = parse_keywords(node.keywords)"
    )
    p_code = tf2.add_paragraph()
    p_code.text = code_text
    p_code.font.size = Pt(12)
    p_code.font.name = "Consolas"
    p_code.font.color.rgb = TEXT_MUTED
    p_code.space_before = Pt(14)

    # =========================================================================
    # SLIDE 6: Module 2 & Dataset
    # =========================================================================
    s6 = add_blank_slide_with_bg()
    add_header(s6, 6, "Module 2: Changelog Monitor & Curated Benchmark Dataset")

    add_card(s6, 0.8, 1.6, 11.7, 5.2, CARD_BG)
    tb = s6.shapes.add_textbox(Inches(1.2), Inches(1.8), Inches(10.9), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "📊 Curated Benchmark Dataset (26 Real-World Breaking Changes)"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN

    dataset_highlights = [
        "pandas (4 entries): .append() removed -> pd.concat(), .ix removed, Copy-on-Write datetime.",
        "pydantic (2 entries): .dict() removed in V2 -> .model_dump(), .parse_obj() -> .model_validate().",
        "requests & flask (4 entries): JSONDecodeError, before_first_request removed, Markup moved.",
        "numpy & scipy (4 entries): np.in1d deprecated -> np.isin(), legacy type aliases removed.",
        "sqlalchemy, pillow, pytest, httpx, celery (12 entries): query->select, textsize->textbbox, yield_fixture->fixture."
    ]
    for dh in dataset_highlights:
        p = tf.add_paragraph()
        p.text = f"• {dh}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(10)

    # =========================================================================
    # SLIDE 7: Module 3 (LibCST)
    # =========================================================================
    s7 = add_blank_slide_with_bg()
    add_header(s7, 7, "Module 3: AST Analyzer with LibCST Position Provider")

    add_card(s7, 0.8, 1.6, 5.6, 5.2, CARD_BG)
    tb1 = s7.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(5.0), Inches(4.8))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.text = "🔍 Advanced AST Detection Capability"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN

    m3_points = [
        "Alias Map Resolution: Resolves import pd as pandas, from numpy import array as arr.",
        "Relative Import Handling: Resolves from .sub import helper to relative package namespaces.",
        "Method Call-Chain Unrolling: Unwraps pd.read_csv('x.csv').append(df2) to pd.read_csv.",
        "PositionProvider Metadata: Exact 1-indexed line and column tracking via MetadataWrapper."
    ]
    for pt in m3_points:
        p = tf1.add_paragraph()
        p.text = f"• {pt}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(10)

    # Right Card Code Example
    add_card(s7, 6.8, 1.6, 5.7, 5.2, CARD_BG, ACCENT_GREEN)
    tb2 = s7.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.1), Inches(4.8))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "🎯 Unrolling Complex Call Chains"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = ACCENT_GREEN

    code_m3 = (
        "# Target: df.append(other) removed in pandas 2.0\n\n"
        "# Complex chained call:\n"
        "res = pd.read_csv('data.csv').append(df2)\n\n"
        "# APIDoctor AST Analyzer:\n"
        "1. Unwraps pd.read_csv call -> base obj 'pd'\n"
        "2. Maps 'pd' -> 'pandas'\n"
        "3. Matches .append() with 95% Confidence!"
    )
    p_code = tf2.add_paragraph()
    p_code.text = code_m3
    p_code.font.size = Pt(12)
    p_code.font.name = "Consolas"
    p_code.font.color.rgb = TEXT_MUTED
    p_code.space_before = Pt(10)

    # =========================================================================
    # SLIDE 8: Module 4 (LLM Patch Generator)
    # =========================================================================
    s8 = add_blank_slide_with_bg()
    add_header(s8, 8, "Module 4: LLM Patch Generator & Validation Pipeline")

    add_card(s8, 0.8, 1.6, 5.6, 5.2, CARD_BG)
    tb1 = s8.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(5.0), Inches(4.8))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.text = "🤖 Claude 3.5 Sonnet Prompt Engine"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN

    m4_points = [
        "Structured Prompting: Passes library transition, old/new API schemas, file location, & code context.",
        "JSON Response Format: Requests exact replacement code string and explanation.",
        "Offline Fallback Engine: Uses rule dataset (correct_fix) when API key is unconfigured.",
        "Composite Confidence: Evaluates syntax validity, method type, and line diff minimality."
    ]
    for pt in m4_points:
        p = tf1.add_paragraph()
        p.text = f"• {pt}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(10)

    # Right Card - Syntax Validation
    add_card(s8, 6.8, 1.6, 5.7, 5.2, CARD_BG, ACCENT_GREEN)
    tb2 = s8.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.1), Inches(4.8))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "🛡️ Deterministic ast.parse() Safeguard"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = ACCENT_GREEN

    val_text = [
        "Every LLM-generated patch passes through Python ast.parse().",
        "Invalid syntax -> patch status set to 'failed' with 0.1 confidence.",
        "Guarantees broken or malformed code is NEVER committed to customer repos!"
    ]
    for vt in val_text:
        p = tf2.add_paragraph()
        p.text = f"✓ {vt}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(12)

    # =========================================================================
    # SLIDE 9: Module 5 (GitHub PR Automator)
    # =========================================================================
    s9 = add_blank_slide_with_bg()
    add_header(s9, 9, "Module 5: GitHub PR Automator & Workflow")

    add_card(s9, 0.8, 1.6, 11.7, 5.2, CARD_BG)
    tb = s9.shapes.add_textbox(Inches(1.2), Inches(1.8), Inches(10.9), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "🚀 Automated Pull Request Lifecycle"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN

    pr_steps = [
        ("1. Branch Isolation", "Creates automated feature branch: apidoctor/fix-{scan_id[:8]}."),
        ("2. File Modification", "Applies validated AST patches at exact line numbers on the target branch."),
        ("3. Structured Commit", "Commits changes with message: fix(deps): automated APIDoctor fix for breaking changes."),
        ("4. Markdown PR Body", "Generates clean PR description listing modified files, confidence scores, & diff previews."),
        ("5. Simulation Mode", "Supports dry-run PR creation when GITHUB_TOKEN is not configured for local dev.")
    ]
    for title, desc in pr_steps:
        p = tf.add_paragraph()
        p.text = f"• {title}: {desc}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(10)

    # =========================================================================
    # SLIDE 10: Web Dashboard UI
    # =========================================================================
    s10 = add_blank_slide_with_bg()
    add_header(s10, 10, "Modern React Web Dashboard & Real-Time UX")

    add_card(s10, 0.8, 1.6, 5.6, 5.2, CARD_BG)
    tb1 = s10.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(5.0), Inches(4.8))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.text = "🎨 Premium Design System"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN

    ui_points = [
        "OpenClaw Dark Mode: Built with custom CSS tokens, HSL palette, & monospaced headers.",
        "Live Stat Cards: Wired directly to /api/stats (Scans, Breaks, Patches, PRs).",
        "Tabbed Detail View: Breaking Changes, Dependencies, and Pipeline Logs.",
        "Create PR Action: Header button triggering Module 5 PR automation."
    ]
    for pt in ui_points:
        p = tf1.add_paragraph()
        p.text = f"• {pt}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(10)

    # Right Card - Diff Preview
    add_card(s10, 6.8, 1.6, 5.7, 5.2, CARD_BG, ACCENT_GREEN)
    tb2 = s10.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.1), Inches(4.8))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "⚡ Visual Code Diff Preview"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = ACCENT_GREEN

    diff_text = (
        "📄 main.py:5 (Detection: 95%)\n\n"
        "- Original:\n"
        "  return df1.append(df2)\n\n"
        "+ Generated Fix (Confidence: 95%):\n"
        "  return pd.concat([df1, df2])\n\n"
        "✓ Syntax Valid"
    )
    p_code = tf2.add_paragraph()
    p_code.text = diff_text
    p_code.font.size = Pt(12)
    p_code.font.name = "Consolas"
    p_code.font.color.rgb = TEXT_MUTED
    p_code.space_before = Pt(10)

    # =========================================================================
    # SLIDE 11: Evaluation & Results
    # =========================================================================
    s11 = add_blank_slide_with_bg()
    add_header(s11, 11, "Empirical Evaluation & Results (Thesis Ch. 5)")

    metrics_boxes = [
        ("100.0%", "Detection Precision", ACCENT_GREEN),
        ("42.3%", "Detection Recall", ACCENT_CYAN),
        ("42.3%", "Patch Syntax Validity", ACCENT_GREEN),
        ("3.08s", "Pipeline Scan Speed", ACCENT_CYAN),
    ]

    for idx, (val, label, col) in enumerate(metrics_boxes):
        left_pos = 0.8 + (idx % 2) * 5.9
        top_pos = 1.6 + (idx // 2) * 2.6
        add_card(s11, left_pos, top_pos, 5.7, 2.4, CARD_BG, col)
        
        tb = s11.shapes.add_textbox(Inches(left_pos + 0.3), Inches(top_pos + 0.4), Inches(5.1), Inches(1.8))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = val
        p.font.size = Pt(36)
        p.font.bold = True
        p.font.color.rgb = col
        p.font.name = "Segoe UI"
        
        p_lbl = tf.add_paragraph()
        p_lbl.text = label
        p_lbl.font.size = Pt(16)
        p_lbl.font.color.rgb = TEXT_WHITE
        p_lbl.font.name = "Segoe UI"

    # =========================================================================
    # SLIDE 12: Key Contributions
    # =========================================================================
    s12 = add_blank_slide_with_bg()
    add_header(s12, 12, "Key Academic & Engineering Contributions")

    add_card(s12, 0.8, 1.6, 11.7, 5.2, CARD_BG)
    tb = s12.shapes.add_textbox(Inches(1.2), Inches(1.8), Inches(10.9), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "🏆 Why APIDoctor Stands Out"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN

    contribs = [
        ("1. End-to-End Automation", "First framework bridging dependency scanning to automated GitHub Pull Request creation for Python."),
        ("2. CST-Driven Precision", "Leverages LibCST to maintain 100% detection precision on matched target API call-sites."),
        ("3. Safeguarded LLM Repairs", "Integrates deterministic ast.parse() syntax validation to prevent committing broken code."),
        ("4. Curated Benchmark Suite", "Created a 26-entry benchmark dataset across 12 major Python libraries for APR evaluation."),
        ("5. 100% Test Coverage", "Comprehensive unit testing suite with 29 / 29 passing Pytest test cases.")
    ]
    for title, desc in contribs:
        p = tf.add_paragraph()
        p.text = f"• {title}: {desc}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(10)

    # =========================================================================
    # SLIDE 13: Limitations
    # =========================================================================
    s13 = add_blank_slide_with_bg()
    add_header(s13, 13, "Limitations & Threats to Validity")

    add_card(s13, 0.8, 1.6, 5.6, 5.2, CARD_BG)
    tb1 = s13.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(5.0), Inches(4.8))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.text = "⚠️ Technical Limitations"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = TEXT_YELLOW

    lims = [
        "Recall Boundary: Isolated snippet analysis without full dynamic type resolution limits recall to 42.3%.",
        "Dynamic Metaprogramming: Python getattr() and dynamic imports cannot be statically traced by AST visitors.",
        "Single Ecosystem: Currently bounded to Python PyPI ecosystem."
    ]
    for pt in lims:
        p = tf1.add_paragraph()
        p.text = f"• {pt}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(10)

    # Right Card - Mitigation
    add_card(s13, 6.8, 1.6, 5.7, 5.2, CARD_BG)
    tb2 = s13.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.1), Inches(4.8))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "🛡️ Built-in Mitigations"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = ACCENT_GREEN

    mits = [
        "100% Precision prevents spamming repositories with incorrect alerts.",
        "ast.parse() validation prevents malformed syntax from reaching PRs.",
        "Confidence scores guide developer review before merging PRs."
    ]
    for mt in mits:
        p = tf2.add_paragraph()
        p.text = f"✓ {mt}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(12)

    # =========================================================================
    # SLIDE 14: Future Work
    # =========================================================================
    s14 = add_blank_slide_with_bg()
    add_header(s14, 14, "Future Roadmap & Multi-Language Vision")

    add_card(s14, 0.8, 1.6, 11.7, 5.2, CARD_BG)
    tb = s14.shapes.add_textbox(Inches(1.2), Inches(1.8), Inches(10.9), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "🔮 Future Enhancements"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN

    roadmap = [
        ("Multi-Language Support", "Extend static CST visitors to JavaScript/TypeScript (Babel) and Java (OpenRewrite)."),
        ("Sandboxed Test Execution", "Run repo pytest test suites inside Docker containers during patch validation."),
        ("Multi-File Refactoring", "Support multi-file structural patch generation for complex API migration guides."),
        ("IDE Plugin Integration", "VS Code extension providing inline APIDoctor lightbulb quick-fixes.")
    ]
    for title, desc in roadmap:
        p = tf.add_paragraph()
        p.text = f"• {title}: {desc}"
        p.font.size = Pt(13)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(12)

    # =========================================================================
    # SLIDE 15: Conclusion & Q&A
    # =========================================================================
    s15 = add_blank_slide_with_bg()
    add_card(s15, 1.0, 1.2, 11.333, 5.1, CARD_BG, ACCENT_GREEN)

    tb = s15.shapes.add_textbox(Inches(1.5), Inches(1.6), Inches(10.333), Inches(4.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "Thank You!"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = ACCENT_GREEN
    p.font.name = "Segoe UI"

    p2 = tf.add_paragraph()
    p2.text = "APIDoctor: Automated Program Repair for Dependency-Induced Breaking Changes"
    p2.font.size = Pt(20)
    p2.font.bold = True
    p2.font.color.rgb = TEXT_WHITE
    p2.space_before = Pt(10)

    p3 = tf.add_paragraph()
    p3.text = "Questions & Feedback from the Evaluation Panel"
    p3.font.size = Pt(18)
    p3.font.color.rgb = ACCENT_CYAN
    p3.space_before = Pt(20)

    p4 = tf.add_paragraph()
    p4.text = "All 29 Pytest Cases Passed • 100% Precision • Full Live Demo Ready"
    p4.font.size = Pt(14)
    p4.font.color.rgb = TEXT_MUTED
    p4.space_before = Pt(15)

    # Save presentation
    output_path = Path(__file__).resolve().parent.parent / "APIDoctor_Defense_Presentation.pptx"
    prs.save(str(output_path))
    print(f"Successfully generated presentation at: {output_path}")

if __name__ == "__main__":
    create_presentation()
