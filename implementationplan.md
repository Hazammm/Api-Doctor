# APIDoctor — Implementation Plan

> **Document Version:** 1.0  
> **Last Updated:** August 2026  
> **Duration:** 2 Semesters (~8 months)  
> **Status:** Planning

---

## 1. Overview

This plan breaks the APIDoctor project into **2 semesters** (4 months each), **8 sprints** (1 month each), with clear deliverables, milestones, and dependencies.

---

## 2. Semester 1: Detection Engine (Months 1–4)

> **Goal:** Build the foundation — scan a repo, find dependencies, detect breaking changes, locate affected code.

### Sprint 1 (Month 1): Project Setup + Module 1 (Dependency Scanner)

**Week 1-2: Project Scaffolding**
- [ ] Initialize Python project with `pyproject.toml`
- [ ] Set up FastAPI backend skeleton (`main.py`, config, routing)
- [ ] Set up SQLite database + SQLAlchemy models
- [ ] Set up Alembic migrations
- [ ] Set up pytest test framework
- [ ] Set up React frontend with Vite (basic skeleton)
- [ ] Set up Docker + docker-compose for local dev
- [ ] Create `.env.example` with all required env vars
- [ ] Write README.md with setup instructions

**Week 3-4: Module 1 — Dependency Scanner**
- [ ] Implement `requirements.txt` parser
- [ ] Implement `pyproject.toml` parser (using `tomllib`)
- [ ] Implement `setup.cfg` parser
- [ ] Implement `setup.py` AST-based `install_requires` extractor
- [ ] Version specifier normalizer (handle `>=`, `~=`, `==`, unpinned)
- [ ] Git clone utility (clone repo to temp dir)
- [ ] Deduplication logic across multiple dependency files
- [ ] Unit tests for all parsers (min 10 test cases)
- [ ] Integration test: scan a real repo, verify output

**Deliverable:** CLI command `apidoctor scan-deps <repo_url>` → prints dependency list

---

### Sprint 2 (Month 2): Module 2 (Changelog Monitor) + Evaluation Dataset

**Week 1-2: Module 2 — Changelog Monitor**
- [ ] PyPI JSON API client (`GET /pypi/{package}/json`)
- [ ] Version comparison logic using `packaging.version`
- [ ] GitHub repo URL extractor from PyPI metadata
- [ ] Changelog file detector (find `CHANGELOG.md`, `CHANGES.rst`, GitHub Releases)
- [ ] Changelog parser — extract breaking change entries
- [ ] Keyword-based breaking change detector ("removed", "breaking", "deprecated")
- [ ] Structured breaking change output format
- [ ] Unit tests for PyPI client, version comparison, changelog parsing
- [ ] Integration test: check pandas 1.5 → 2.0 transition

**Week 3-4: Curated Evaluation Dataset**
- [ ] Research and document 20-30 real breaking changes from popular libraries:
  - pandas (5-7 changes: append, ix, sort, etc.)
  - requests (2-3 changes)
  - flask (3-4 changes)
  - django (3-4 changes)
  - numpy (3-4 changes)
  - sqlalchemy (2-3 changes)
- [ ] For each entry, document:
  - Library name, old version, new version
  - Change type and description
  - Old API signature
  - New API signature / replacement
  - Sample code using old API
  - Correct fix (ground truth)
  - Source URL (changelog/migration guide)
  - Difficulty level (easy/medium/hard)
- [ ] Store as `dataset/breaking_changes.json`
- [ ] Create sample test repos (one per library) with intentional old API usage
- [ ] Push test repos to GitHub for end-to-end testing

**Deliverable:** `apidoctor check-updates <repo_url>` → lists breaking changes. Dataset of 20+ entries.

---

### Sprint 3 (Month 3): Module 3 (AST Analyzer)

**Week 1: libcst Fundamentals**
- [ ] Learn libcst API (parse_module, CSTVisitor, matchers)
- [ ] Build prototype: find all `import pandas` statements in a file
- [ ] Build prototype: find all `.append()` calls in a file
- [ ] Understand import alias tracking (`import pandas as pd`)

**Week 2: Import Resolution Engine**
- [ ] Implement import visitor: track all import statements
- [ ] Build alias map: `{pd → pandas, DataFrame → pandas.DataFrame}`
- [ ] Handle `from X import Y`, `import X as Y`, `from X import *`
- [ ] Handle relative imports
- [ ] Unit tests for import resolution (15+ test cases)

**Week 3: Usage Detection Engine**
- [ ] Implement call-site visitor: find function/method calls matching broken API
- [ ] Match against import alias map to determine if call is relevant
- [ ] Handle chained calls (`pd.DataFrame().append()`)
- [ ] Handle attribute access (`df.append`)
- [ ] Context extraction: get N lines before/after, enclosing function/class
- [ ] Confidence scoring based on match type
- [ ] Unit tests for usage detection (20+ test cases)

**Week 4: Integration + Testing**
- [ ] Integrate import resolution + usage detection into single analyzer
- [ ] Test on curated dataset sample repos
- [ ] Measure detection precision and recall against ground truth
- [ ] Handle edge cases: multi-line calls, starred arguments, keyword arguments
- [ ] Performance test on a 500-file repo

**Deliverable:** `apidoctor analyze <repo_url>` → lists all affected code locations with confidence scores.

---

### Sprint 4 (Month 4): Integration + Semester 1 Report

**Week 1-2: End-to-End Pipeline (Modules 1-3)**
- [ ] Build pipeline orchestrator connecting Modules 1 → 2 → 3
- [ ] Implement pipeline state management (status tracking per stage)
- [ ] Implement pipeline logging (store log entries in database)
- [ ] FastAPI endpoints: `POST /api/scans`, `GET /api/scans/{id}`
- [ ] WebSocket endpoint for real-time log streaming
- [ ] Error handling and retry logic across pipeline

**Week 3: Basic Dashboard (Frontend)**
- [ ] Landing page (static, hero + features)
- [ ] Dashboard page: scan list + new scan input
- [ ] Scan detail page: pipeline progress + log viewer
- [ ] Results page: breaking changes + affected locations
- [ ] Connect frontend to backend API
- [ ] Apply OpenClaw-style design tokens and components

**Week 4: Semester 1 Report + Presentation**
- [ ] Write Semester 1 report covering:
  - Problem statement and motivation
  - Literature review (5 papers)
  - System architecture
  - Modules 1-3 implementation details
  - Preliminary results (detection precision/recall on dataset)
  - Semester 2 plan
- [ ] Prepare Semester 1 presentation slides
- [ ] Demo: scan a repo → show detected breaks + affected locations

**Deliverable:** Working Modules 1-3, basic dashboard, Semester 1 report, preliminary evaluation metrics.

---

## 3. Semester 2: AI + Automation + Evaluation (Months 5–8)

> **Goal:** Add LLM-powered patch generation, GitHub PR automation, polish dashboard, run full evaluation.

### Sprint 5 (Month 5): Module 4 (LLM Patch Generator)

**Week 1: Claude API Integration**
- [ ] Set up Anthropic Python SDK
- [ ] Build Claude client wrapper with retry logic and rate limiting
- [ ] Implement prompt template system (Jinja2 or f-strings)
- [ ] Test basic code generation: send a prompt, get a code response

**Week 2: Prompt Engineering**
- [ ] Design structured prompt template (system + context + instruction)
- [ ] Include: changelog entry, old/new API signatures, affected code + context
- [ ] Test prompt on 5 curated dataset entries, iterate on quality
- [ ] Experiment with few-shot examples in prompt
- [ ] Document final prompt template

**Week 3: Validation Pipeline**
- [ ] Implement syntax validation (`ast.parse()`)
- [ ] Implement diff minimality check (count changed vs total lines)
- [ ] Implement test execution (run `pytest` in sandboxed subprocess)
- [ ] Implement composite confidence scoring
- [ ] Implement retry logic (up to 3 retries on syntax failure)
- [ ] Unit tests for validation pipeline

**Week 4: Module 4 Integration**
- [ ] Connect Module 4 to pipeline orchestrator
- [ ] Store generated patches in database
- [ ] Update WebSocket events with patch generation progress
- [ ] Test on full curated dataset — record success rates
- [ ] Handle edge cases: no tests in repo, very large files, multi-line patches

**Deliverable:** LLM generates patches for all affected locations. Validation pipeline scores each patch.

---

### Sprint 6 (Month 6): Module 5 (GitHub PR Automator) + Full Pipeline

**Week 1-2: Module 5 — GitHub PR Automator**
- [ ] Implement `PyGithub` client wrapper
- [ ] Branch creation: `apidoctor/fix-{library}-{version}`
- [ ] File modification: read file from branch, apply patch at exact location
- [ ] Commit creation with structured message
- [ ] PR creation with formatted body (markdown template)
- [ ] Handle: fork vs direct branch (based on permissions)
- [ ] Error handling: auth failures, merge conflicts, rate limits
- [ ] Test on dummy repos (create 2-3 test repos specifically for this)

**Week 3-4: Full Pipeline Integration**
- [ ] Connect all 5 modules into complete pipeline
- [ ] End-to-end test: repo URL → PR opened on GitHub
- [ ] Pipeline error recovery: if one stage fails, save partial results
- [ ] Implement "Create PR" button flow in dashboard
- [ ] PR status page in dashboard (show PR URL, diff summary)
- [ ] Test on 5 different repos with known breaking changes

**Deliverable:** Full end-to-end pipeline working. Scan a repo → get a real PR on GitHub.

---

### Sprint 7 (Month 7): Dashboard Polish + Full Evaluation

**Week 1-2: Dashboard Polish**
- [ ] Implement full OpenClaw-style design:
  - Dark/light theme toggle with persistence
  - Monospaced section headers
  - Code blocks with copy buttons
  - Card hover effects and animations
  - Diff viewer with syntax highlighting
  - Progress bar with gradient fill
  - Responsive layout (mobile + tablet)
- [ ] Dashboard stat cards with real data
- [ ] Scan history with filtering and sorting
- [ ] PR link integration (open PR on GitHub from dashboard)
- [ ] Error states with retry buttons
- [ ] Loading skeletons for async data

**Week 3-4: Full Evaluation**
- [ ] Run full pipeline on entire curated dataset (20-30 entries)
- [ ] Record metrics for each entry:
  - Detection precision and recall
  - Patch syntax validity rate
  - Patch test-pass rate
  - Patch minimality score
  - Confidence score accuracy
  - Time to complete pipeline
- [ ] Run pipeline on 5 real open-source repos (not in dataset)
- [ ] Compare manual fix time vs APIDoctor fix time (3 classmates)
- [ ] Compile results into tables and charts
- [ ] Identify failure cases and document why they failed

**Deliverable:** Polished dashboard, complete evaluation results, performance benchmarks.

---

### Sprint 8 (Month 8): Thesis + Defense Preparation

**Week 1-2: Final Report / Thesis**
- [ ] Write final report covering:
  - Chapter 1: Introduction + Problem Statement
  - Chapter 2: Literature Review (5-8 papers)
  - Chapter 3: System Design + Architecture
  - Chapter 4: Implementation (all 5 modules + dashboard)
  - Chapter 5: Evaluation + Results
  - Chapter 6: Discussion (limitations, threats to validity)
  - Chapter 7: Conclusion + Future Work
  - References
  - Appendices (dataset, sample prompts, sample PRs)
- [ ] Proofread and format according to department guidelines
- [ ] Get supervisor review and iterate

**Week 3: Defense Preparation**
- [ ] Prepare slide deck (15 slides, see design.md for structure)
- [ ] Prepare live demo script (3-5 minutes)
- [ ] Prepare backup demo (pre-recorded or pre-scanned results)
- [ ] Prepare answers for anticipated panel questions
- [ ] Practice presentation 3+ times

**Week 4: Buffer + Final Fixes**
- [ ] Address any supervisor feedback
- [ ] Fix any remaining bugs
- [ ] Final round of testing
- [ ] Submit final report
- [ ] Defense day

**Deliverable:** Final thesis, defense presentation, live demo, deployed system.

---

## 4. Milestone Summary

| # | Milestone | Target Date | Key Deliverable |
|---|-----------|-------------|-----------------|
| M1 | Project Setup Complete | End of Month 1 Week 2 | Running dev environment |
| M2 | Module 1 Complete | End of Month 1 | Dependency scanner with tests |
| M3 | Module 2 + Dataset Complete | End of Month 2 | Changelog monitor + 20 curated entries |
| M4 | Module 3 Complete | End of Month 3 | AST analyzer with precision/recall metrics |
| M5 | Semester 1 Demo | End of Month 4 | Modules 1-3 integrated, basic dashboard, report |
| M6 | Module 4 Complete | End of Month 5 | LLM patch generation with validation |
| M7 | Module 5 + Full Pipeline | End of Month 6 | End-to-end: repo URL → GitHub PR |
| M8 | Dashboard + Evaluation | End of Month 7 | Polished UI, complete evaluation |
| M9 | Thesis Submitted | End of Month 8 Week 2 | Final report |
| M10 | Defense | End of Month 8 | Presentation + live demo |

---

## 5. Risk Register

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| LLM patches are frequently incorrect | High | Medium | Build robust validation; report success rate honestly; add human-review fallback |
| AST analysis can't handle complex patterns | Medium | Medium | Start with simple patterns; document unsupported cases; keep scope to common patterns |
| Claude API costs exceed budget | Medium | Low | Use caching; batch similar prompts; use cheaper model for simple patches |
| GitHub API rate limiting | Low | Medium | Implement caching; use conditional requests; batch operations |
| Curated dataset too small for meaningful evaluation | Medium | Low | Start collecting early (Sprint 2); target 25+ entries minimum |
| Scope creep into multi-language support | High | Medium | Hard scope boundary: Python only. Document as future work |
| Test repos get deleted/changed | Low | Low | Fork test repos; keep local copies |
| Frontend takes too long to polish | Medium | Medium | Use component library if needed; prioritize function over aesthetics early |

---

## 6. Dependencies & Prerequisites

| Dependency | When Needed | How to Get |
|-----------|-------------|------------|
| GitHub Personal Access Token | Sprint 1 | Create at github.com/settings/tokens |
| Anthropic API Key | Sprint 5 | Sign up at console.anthropic.com |
| Python 3.11+ | Sprint 1 | Install from python.org |
| Node.js 18+ | Sprint 4 | Install from nodejs.org |
| Docker | Sprint 1 | Install Docker Desktop |
| Test GitHub repos | Sprint 2 | Create dummy repos with old API usage |

---

## 7. Definition of Done (per Sprint)

A sprint is complete when:
- [ ] All listed tasks are implemented
- [ ] Unit tests written and passing (>80% coverage for new code)
- [ ] Code is linted with ruff (no errors)
- [ ] Changes are committed with descriptive messages
- [ ] Sprint demo is prepared (can show working feature)
- [ ] Any blockers for next sprint are documented
