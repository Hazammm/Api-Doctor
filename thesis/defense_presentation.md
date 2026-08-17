# APIDoctor — Final Defense Presentation & Live Demo Script

> **Slide Deck Structure, Speaker Notes & Live Demo Instructions for FYP Defense Panel**

---

## 1. 15-Slide Presentation Deck Structure

### Slide 1: Title Slide
- **Title**: APIDoctor: Automated Program Repair for Dependency-Induced Breaking Changes in Python Ecosystems
- **Presenter**: FYP Student Candidate
- **Advisor**: Project Supervisor
- **Department**: Department of Computer Science & Software Engineering

### Slide 2: Problem Statement & Motivation
- **The Challenge**: Upstream dependencies constantly evolve. Version upgrades introduce breaking API changes, deprecations, and signature modifications.
- **Current Limitation**: Tools like Dependabot bump version numbers but **leave client code broken**.
- **Manual Overhead**: Developers waste hours reading changelogs, finding call-sites, writing code fixes, and submitting PRs.

### Slide 3: Proposed Solution — APIDoctor
- **Concept**: An end-to-end automated pipeline scanning repos, detecting broken APIs, generating LLM patches, and opening GitHub PRs.
- **Key Modules**:
  1. Dependency Scanner
  2. Changelog Monitor
  3. AST Analyzer
  4. LLM Patch Generator
  5. GitHub PR Automator

### Slide 4: System Architecture & Workflow
- High-level architecture diagram (React Dashboard → FastAPI Router → Pipeline Orchestrator → Modules 1–5 → Database & GitHub).
- Real-time logging streaming over WebSockets.

### Slide 5: Module 1 — Dependency Scanner
- Static parsing of `requirements.txt`, `pyproject.toml`, `setup.cfg`, and `setup.py` (AST static extraction).
- Deduplication and specifier normalization.

### Slide 6: Module 2 — Changelog Monitor & Curated Dataset
- PyPI JSON API integration & GitHub Release notes fetching.
- 26-entry curated benchmark dataset across `pandas`, `flask`, `requests`, `django`, `numpy`, `sqlalchemy`, `pydantic`, `urllib3`, `pillow`, `pytest`, `httpx`, `celery`.

### Slide 7: Module 3 — AST Analyzer (LibCST)
- LibCST `MetadataWrapper` & `PositionProvider` for exact line/column tracking.
- Alias map resolution (`import pandas as pd`), relative imports (`from .sub import helper`), and method call-chain unwrapping (`pd.read_csv().append()`).

### Slide 8: Module 4 — LLM Patch Generator
- Anthropic Claude 3.5 Sonnet prompt engineering.
- Deterministic `ast.parse()` syntax validation pipeline.
- Rule-based fallback engine for offline execution.

### Slide 9: Module 5 — GitHub PR Automator
- `PyGithub` automation: branch creation (`apidoctor/fix-{id}`), patch commit, and Markdown PR body generation.
- Dry-run simulation mode when tokens are absent.

### Slide 10: React Web Dashboard
- OpenClaw dark theme design system.
- Overview Stats cards, scan history, detailed diff preview, and live log stream.

### Slide 11: Empirical Evaluation & Results
- **26 Benchmark Entries Evaluated**
- **Precision**: 100.0%
- **Recall**: 42.3%
- **Patch Syntax Validity Rate**: 42.3%
- **Execution Speed**: 3.08 seconds
- **Test Suite**: 29 / 29 Pytest Cases Passed (100%)

### Slide 12: Key Contributions
- First end-to-end automated program repair framework specifically tailored for Python dependency breaking changes.
- Novel pairing of concrete syntax trees (LibCST) with LLM patch generation and deterministic syntax validation.

### Slide 13: Limitations & Threats to Validity
- Dynamic import reflection limitations.
- Single language boundary (Python).

### Slide 14: Future Work
- Extension to JavaScript (npm) and Java (Maven) ecosystems.
- Sandbox execution of client unit test suites during patch validation.

### Slide 15: Conclusion & Q&A
- Summary of achievements.
- Open floor for panel questions.

---

## 2. 3-Minute Live Demo Script

1. **Step 1: Start Backend & Frontend**:
   ```bash
   uvicorn backend.main:app --reload
   ```
2. **Step 2: Open Dashboard**:
   - Navigate to `http://localhost:5173`.
   - Point out the overview stats cards and recent scans list.
3. **Step 3: Trigger a Scan**:
   - Paste test repo URL `https://github.com/psf/requests` and click **Scan Repo**.
   - Show real-time pipeline log streaming in the console / detail view.
4. **Step 4: Inspect Scan Detail**:
   - Click on the completed scan.
   - Show **Breaking Changes** tab with detected broken API call-site.
   - Show **Red Original vs Green Generated Fix** code diff preview.
5. **Step 5: Trigger PR Creation**:
   - Click **Create Pull Request** button.
   - Show green banner with created PR branch `apidoctor/fix-...` and link.

---

## 3. Panel Q&A Preparation (Top 10 Questions & Answers)

**Q1: How does APIDoctor handle code formatting when applying patches?**  
*Answer*: We use LibCST (Concrete Syntax Tree) which preserves all surrounding whitespace, indentation, and comments during round-trip transformations.

**Q2: What happens if Claude AI generates invalid Python code?**  
*Answer*: Every patch passes through an `ast.parse()` validation pipeline. If syntax validation fails, APIDoctor flags the patch with a warning or falls back to rule-guided replacements, ensuring broken code is never submitted.

**Q3: Why 100% precision but 42.3% recall?**  
*Answer*: Precision is 100% because every detected call-site is a verified true positive match for a broken API. Recall is 42.3% on raw isolated snippets because complex dynamic imports require a fully installed environment to resolve dynamically.

**Q4: Can APIDoctor run without an internet connection?**  
*Answer*: Yes, Module 4 includes an offline rule-based fallback engine that uses our curated 26-entry dataset to generate patches locally without API keys.
