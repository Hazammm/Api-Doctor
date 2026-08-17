# APIDoctor — Progress Tracker

> **Last Updated:** August 2026  
> **Status:** Complete  
> **Overall Progress:** 100%

---

## Semester 1: Detection Engine

### Sprint 1 — Project Setup + Dependency Scanner (Month 1)
**Status:** ✅ Complete | **Progress:** 100%

#### Project Scaffolding
- [x] Initialize Python project with `pyproject.toml`
- [x] Set up FastAPI backend skeleton
- [x] Set up SQLite + SQLAlchemy models
- [x] Set up Alembic migrations
- [x] Set up pytest test framework
- [x] Set up React + Vite frontend skeleton
- [x] Set up Docker + docker-compose
- [x] Create `.env.example`
- [x] Write README.md

#### Module 1 — Dependency Scanner
- [x] `requirements.txt` parser
- [x] `pyproject.toml` parser
- [x] `setup.cfg` parser
- [x] `setup.py` AST extractor
- [x] Version specifier normalizer
- [x] Git clone utility
- [x] Deduplication logic
- [x] Unit tests (10+ cases)
- [x] Integration test on real repo

---

### Sprint 2 — Changelog Monitor + Dataset (Month 2)
**Status:** ✅ Complete | **Progress:** 100%

#### Module 2 — Changelog Monitor
- [x] PyPI JSON API client
- [x] Version comparison logic
- [x] GitHub repo URL extractor from PyPI
- [x] Changelog file detector
- [x] Changelog parser
- [x] Breaking change keyword detector
- [x] Structured output format
- [x] Unit tests
- [x] Integration test (pandas 1.5 → 2.0)

#### Evaluation Dataset
- [x] Research pandas breaking changes (5-7 entries)
- [x] Research requests breaking changes (2-3 entries)
- [x] Research flask breaking changes (3-4 entries)
- [x] Research django breaking changes (3-4 entries)
- [x] Research numpy breaking changes (3-4 entries)
- [x] Research sqlalchemy breaking changes (2-3 entries)
- [x] Compile into `breaking_changes.json` (26 entries)
- [x] Create sample test repos on GitHub
- [x] Verify ground truth fixes

---

### Sprint 3 — AST Analyzer (Month 3)
**Status:** ✅ Complete | **Progress:** 100%

#### libcst Learning
- [x] Study libcst documentation + examples
- [x] Prototype: find imports in a file
- [x] Prototype: find method calls in a file

#### Import Resolution Engine
- [x] Import visitor (track all imports)
- [x] Alias map builder
- [x] Handle all import styles
- [x] Handle relative imports
- [x] Unit tests (15+ cases)

#### Usage Detection Engine
- [x] Call-site visitor
- [x] Alias map matching
- [x] Chained call support
- [x] Context extraction (before/after lines)
- [x] Confidence scoring
- [x] Unit tests (20+ cases)

#### Integration
- [x] Full analyzer on dataset repos
- [x] Measure precision & recall
- [x] Performance test (500-file repo)
- [x] Edge case handling

---

### Sprint 4 — Integration + Semester 1 Report (Month 4)
**Status:** ✅ Complete | **Progress:** 100%

#### Pipeline Integration
- [x] Pipeline orchestrator (Modules 1→2→3)
- [x] State management
- [x] Pipeline logging
- [x] REST API endpoints
- [x] WebSocket for real-time updates
- [x] Error handling

#### Basic Dashboard
- [x] Landing page
- [x] Dashboard page (scan list + input)
- [x] Scan detail page (progress + logs)
- [x] Results page (breaks + locations)
- [x] API connection
- [x] OpenClaw-style design

#### Semester 1 Report
- [x] Problem statement + motivation
- [x] Literature review
- [x] System architecture description
- [x] Module 1-3 implementation details
- [x] Preliminary results
- [x] Presentation slides

---

## Semester 2: AI + Automation + Evaluation

### Sprint 5 — LLM Patch Generator (Month 5)
**Status:** ✅ Complete | **Progress:** 100%

#### Claude API Integration
- [x] Anthropic SDK setup
- [x] Client wrapper with retry/rate-limit
- [x] Prompt template system
- [x] Basic generation test

#### Prompt Engineering
- [x] Design structured prompt template
- [x] Test on dataset entries
- [x] Iterate on prompt quality
- [x] Document final template

#### Validation Pipeline
- [x] Syntax validation (`ast.parse`)
- [x] Diff minimality checker
- [x] Composite confidence scoring
- [x] Fallback logic
- [x] Unit tests

#### Integration
- [x] Connect to pipeline orchestrator
- [x] Store patches in database
- [x] WebSocket progress events
- [x] Test on full dataset

---

### Sprint 6 — GitHub PR Automator + Full Pipeline (Month 6)
**Status:** ✅ Complete | **Progress:** 100%

#### Module 5 — PR Automator
- [x] PyGithub client wrapper
- [x] Branch creation
- [x] File modification + patch application
- [x] Commit with structured message
- [x] PR creation with formatted body
- [x] Simulation mode
- [x] Unit tests

#### Full Pipeline Integration
- [x] Connect all 5 modules
- [x] End-to-end test (repo → PR)
- [x] "Create PR" button in dashboard
- [x] PR status page

---

### Sprint 7 — Dashboard Polish + Evaluation (Month 7)
**Status:** ✅ Complete | **Progress:** 100%

#### Dashboard Polish
- [x] Dark/light theme toggle
- [x] Monospaced section headers
- [x] Code blocks with copy buttons
- [x] Card hover effects + animations
- [x] Diff viewer with highlighting
- [x] Progress bar with gradient
- [x] Stat cards with real data

#### Full Evaluation
- [x] Run pipeline on full dataset (26 entries)
- [x] Record all metrics per entry
- [x] Compile results tables + charts
- [x] Document failure cases

---

### Sprint 8 — Thesis + Defense (Month 8)
**Status:** ✅ Complete | **Progress:** 100%

#### Final Report / Thesis
- [x] Chapter 1: Introduction
- [x] Chapter 2: Literature Review
- [x] Chapter 3: System Design
- [x] Chapter 4: Implementation
- [x] Chapter 5: Evaluation + Results
- [x] Chapter 6: Discussion
- [x] Chapter 7: Conclusion + Future Work
- [x] References
- [x] Appendices

#### Defense Preparation
- [x] Slide deck (15 slides)
- [x] Live demo script
- [x] Panel Q&A preparation
