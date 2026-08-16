# APIDoctor — Progress Tracker

> **Last Updated:** August 2026  
> **Status:** Not Started  
> **Overall Progress:** 0%

---

## Semester 1: Detection Engine

### Sprint 1 — Project Setup + Dependency Scanner (Month 1)
**Status:** ⬜ Not Started | **Progress:** 0%

#### Project Scaffolding
- [ ] Initialize Python project with `pyproject.toml`
- [ ] Set up FastAPI backend skeleton
- [ ] Set up SQLite + SQLAlchemy models
- [ ] Set up Alembic migrations
- [ ] Set up pytest test framework
- [ ] Set up React + Vite frontend skeleton
- [ ] Set up Docker + docker-compose
- [ ] Create `.env.example`
- [ ] Write README.md

#### Module 1 — Dependency Scanner
- [ ] `requirements.txt` parser
- [ ] `pyproject.toml` parser
- [ ] `setup.cfg` parser
- [ ] `setup.py` AST extractor
- [ ] Version specifier normalizer
- [ ] Git clone utility
- [ ] Deduplication logic
- [ ] Unit tests (10+ cases)
- [ ] Integration test on real repo

**Sprint 1 Notes:**
> _Add notes, blockers, and learnings here as you work._

---

### Sprint 2 — Changelog Monitor + Dataset (Month 2)
**Status:** ⬜ Not Started | **Progress:** 0%

#### Module 2 — Changelog Monitor
- [ ] PyPI JSON API client
- [ ] Version comparison logic
- [ ] GitHub repo URL extractor from PyPI
- [ ] Changelog file detector
- [ ] Changelog parser
- [ ] Breaking change keyword detector
- [ ] Structured output format
- [ ] Unit tests
- [ ] Integration test (pandas 1.5 → 2.0)

#### Evaluation Dataset
- [ ] Research pandas breaking changes (5-7 entries)
- [ ] Research requests breaking changes (2-3 entries)
- [ ] Research flask breaking changes (3-4 entries)
- [ ] Research django breaking changes (3-4 entries)
- [ ] Research numpy breaking changes (3-4 entries)
- [ ] Research sqlalchemy breaking changes (2-3 entries)
- [ ] Compile into `breaking_changes.json`
- [ ] Create sample test repos on GitHub
- [ ] Verify ground truth fixes

**Sprint 2 Notes:**
> _Add notes, blockers, and learnings here as you work._

---

### Sprint 3 — AST Analyzer (Month 3)
**Status:** ⬜ Not Started | **Progress:** 0%

#### libcst Learning
- [ ] Study libcst documentation + examples
- [ ] Prototype: find imports in a file
- [ ] Prototype: find method calls in a file

#### Import Resolution Engine
- [ ] Import visitor (track all imports)
- [ ] Alias map builder
- [ ] Handle all import styles
- [ ] Handle relative imports
- [ ] Unit tests (15+ cases)

#### Usage Detection Engine
- [ ] Call-site visitor
- [ ] Alias map matching
- [ ] Chained call support
- [ ] Context extraction (before/after lines)
- [ ] Confidence scoring
- [ ] Unit tests (20+ cases)

#### Integration
- [ ] Full analyzer on dataset repos
- [ ] Measure precision & recall
- [ ] Performance test (500-file repo)
- [ ] Edge case handling

**Sprint 3 Notes:**
> _Add notes, blockers, and learnings here as you work._

---

### Sprint 4 — Integration + Semester 1 Report (Month 4)
**Status:** ⬜ Not Started | **Progress:** 0%

#### Pipeline Integration
- [ ] Pipeline orchestrator (Modules 1→2→3)
- [ ] State management
- [ ] Pipeline logging
- [ ] REST API endpoints
- [ ] WebSocket for real-time updates
- [ ] Error handling

#### Basic Dashboard
- [ ] Landing page
- [ ] Dashboard page (scan list + input)
- [ ] Scan detail page (progress + logs)
- [ ] Results page (breaks + locations)
- [ ] API connection
- [ ] OpenClaw-style design

#### Semester 1 Report
- [ ] Problem statement + motivation
- [ ] Literature review (5 papers)
- [ ] System architecture description
- [ ] Module 1-3 implementation details
- [ ] Preliminary results
- [ ] Semester 2 plan
- [ ] Presentation slides
- [ ] Demo preparation

**Sprint 4 Notes:**
> _Add notes, blockers, and learnings here as you work._

---

## Semester 2: AI + Automation + Evaluation

### Sprint 5 — LLM Patch Generator (Month 5)
**Status:** ⬜ Not Started | **Progress:** 0%

#### Claude API Integration
- [ ] Anthropic SDK setup
- [ ] Client wrapper with retry/rate-limit
- [ ] Prompt template system
- [ ] Basic generation test

#### Prompt Engineering
- [ ] Design structured prompt template
- [ ] Test on 5 dataset entries
- [ ] Iterate on prompt quality
- [ ] Few-shot experiments
- [ ] Document final template

#### Validation Pipeline
- [ ] Syntax validation (`ast.parse`)
- [ ] Diff minimality checker
- [ ] Test execution (sandboxed `pytest`)
- [ ] Composite confidence scoring
- [ ] Retry logic (3 retries)
- [ ] Unit tests

#### Integration
- [ ] Connect to pipeline orchestrator
- [ ] Store patches in database
- [ ] WebSocket progress events
- [ ] Test on full dataset

**Sprint 5 Notes:**
> _Add notes, blockers, and learnings here as you work._

---

### Sprint 6 — GitHub PR Automator + Full Pipeline (Month 6)
**Status:** ⬜ Not Started | **Progress:** 0%

#### Module 5 — PR Automator
- [ ] PyGithub client wrapper
- [ ] Branch creation
- [ ] File modification + patch application
- [ ] Commit with structured message
- [ ] PR creation with formatted body
- [ ] Fork vs direct branch logic
- [ ] Error handling
- [ ] Test on dummy repos

#### Full Pipeline Integration
- [ ] Connect all 5 modules
- [ ] End-to-end test (repo → PR)
- [ ] Pipeline error recovery
- [ ] "Create PR" button in dashboard
- [ ] PR status page
- [ ] Test on 5 repos

**Sprint 6 Notes:**
> _Add notes, blockers, and learnings here as you work._

---

### Sprint 7 — Dashboard Polish + Evaluation (Month 7)
**Status:** ⬜ Not Started | **Progress:** 0%

#### Dashboard Polish
- [ ] Dark/light theme toggle
- [ ] Monospaced section headers
- [ ] Code blocks with copy buttons
- [ ] Card hover effects + animations
- [ ] Diff viewer with highlighting
- [ ] Progress bar with gradient
- [ ] Responsive layout (mobile + tablet)
- [ ] Stat cards with real data
- [ ] Scan history filtering/sorting
- [ ] Error states + retry buttons
- [ ] Loading skeletons

#### Full Evaluation
- [ ] Run pipeline on full dataset (20-30 entries)
- [ ] Record all metrics per entry
- [ ] Run on 5 real open-source repos
- [ ] Manual fix time comparison (3 classmates)
- [ ] Compile results tables + charts
- [ ] Document failure cases
- [ ] Analyze and interpret results

**Sprint 7 Notes:**
> _Add notes, blockers, and learnings here as you work._

---

### Sprint 8 — Thesis + Defense (Month 8)
**Status:** ⬜ Not Started | **Progress:** 0%

#### Final Report / Thesis
- [ ] Chapter 1: Introduction
- [ ] Chapter 2: Literature Review
- [ ] Chapter 3: System Design
- [ ] Chapter 4: Implementation
- [ ] Chapter 5: Evaluation + Results
- [ ] Chapter 6: Discussion
- [ ] Chapter 7: Conclusion + Future Work
- [ ] References
- [ ] Appendices
- [ ] Proofread + format
- [ ] Supervisor review
- [ ] Final revisions

#### Defense Preparation
- [ ] Slide deck (15 slides)
- [ ] Live demo script
- [ ] Backup demo (pre-recorded)
- [ ] Panel Q&A preparation
- [ ] Practice (3+ times)

#### Final
- [ ] Submit final report
- [ ] Defense day 🎓

**Sprint 8 Notes:**
> _Add notes, blockers, and learnings here as you work._

---

## Evaluation Metrics Tracker

_Fill in as you run evaluations in Sprint 7._

### Detection Metrics (Module 3)

| Dataset Entry | Library | Change | True Pos | False Pos | False Neg | Precision | Recall |
|--------------|---------|--------|----------|-----------|-----------|-----------|--------|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
| ... | | | | | | | |
| **TOTAL** | | | | | | **—** | **—** |

### Patch Metrics (Module 4)

| Dataset Entry | Library | Syntax Valid | Tests Pass | Minimal Diff | Confidence | Status |
|--------------|---------|-------------|------------|-------------|------------|--------|
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| ... | | | | | | |
| **TOTAL** | | **—/—** | **—/—** | **—/—** | **avg: —** | |

### Time Comparison

| Repo | APIDoctor Time | Manual Fix Time | Speedup |
|------|---------------|----------------|---------|
| | | | |
| | | | |
| | | | |

---

## Blockers Log

| Date | Blocker | Impact | Resolution | Status |
|------|---------|--------|------------|--------|
| | | | | |

---

## Weekly Check-in Log

| Week | What I Did | What's Next | Blockers |
|------|-----------|-------------|----------|
| W1 | | | |
| W2 | | | |
| W3 | | | |
| W4 | | | |
| ... | | | |
