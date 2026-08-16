# APIDoctor — Technical Specification

> **Document Version:** 1.0  
> **Last Updated:** August 2026  
> **Author:** FYP Team  
> **Status:** Draft

---

## 1. Project Overview

### 1.1 Title
**Automated Program Repair for Dependency-Induced Breakages using LLM-Guided AST Transformation**

### 1.2 Working Name
**APIDoctor**

### 1.3 One-Line Summary
A tool that monitors Python dependency updates, detects breaking API changes via AST analysis, generates LLM-powered code patches, and opens GitHub Pull Requests — automatically.

### 1.4 Problem Statement
When a Python library releases a breaking change (renamed function, changed signature, deprecated endpoint), developers only discover it when their CI pipeline fails or tests break — often days or weeks later. No existing tool proactively detects the breakage **and** fixes the affected code.

### 1.5 Scope
- **In Scope:** Python ecosystem only. Direct dependencies only. Public GitHub repositories.
- **Out of Scope:** Multi-language support, transitive dependencies, private/enterprise repos, monorepo support.

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                          APIDoctor System                            │
│                                                                      │
│   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐             │
│   │  Module 1    │───▶│  Module 2    │───▶│  Module 3    │            │
│   │  Dependency  │    │  Changelog   │    │  AST         │            │
│   │  Scanner     │    │  Monitor     │    │  Analyzer    │            │
│   └─────────────┘    └─────────────┘    └──────┬──────┘             │
│                                                  │                    │
│                                                  ▼                    │
│                                          ┌─────────────┐             │
│                                          │  Module 4    │             │
│                                          │  LLM Patch   │             │
│                                          │  Generator   │             │
│                                          └──────┬──────┘             │
│                                                  │                    │
│                                                  ▼                    │
│                                          ┌─────────────┐             │
│                                          │  Module 5    │             │
│                                          │  GitHub PR   │             │
│                                          │  Automator   │             │
│                                          └──────┬──────┘             │
│                                                  │                    │
│   ┌──────────────────────────────────────────────┼──────────────┐    │
│   │                  Web Dashboard               │              │    │
│   │  ┌──────────┐  ┌──────────┐  ┌──────────┐   │              │    │
│   │  │ Scan     │  │ Results  │  │ PR       │◀──┘              │    │
│   │  │ Manager  │  │ Viewer   │  │ Tracker  │                  │    │
│   │  └──────────┘  └──────────┘  └──────────┘                  │    │
│   └─────────────────────────────────────────────────────────────┘    │
│                                                                      │
│   ┌─────────────────────────────────────────────────────────────┐    │
│   │                    Data Layer                                │    │
│   │  SQLite Database  ·  File System Cache  ·  Job Queue        │    │
│   └─────────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────────┘
```

### 2.2 Component Interaction Flow

```
User → Dashboard → FastAPI Backend → Pipeline Orchestrator
                                        ├── Module 1 (Dep Scanner)
                                        ├── Module 2 (Changelog Monitor)
                                        ├── Module 3 (AST Analyzer)
                                        ├── Module 4 (LLM Patch Gen)
                                        └── Module 5 (GitHub PR)
```

---

## 3. Technology Stack

| Layer | Technology | Version | Justification |
|-------|-----------|---------|---------------|
| **Language** | Python | 3.11+ | Analyzing Python code with Python; `tomllib` built-in |
| **AST Parsing** | libcst | 1.x | Preserves formatting, enables clean diffs |
| **LLM** | Claude API (Anthropic) | claude-3.5-sonnet | Strong code generation, structured prompts |
| **GitHub** | PyGithub + REST API | 2.x | Industry standard, PR automation |
| **Package Registry** | PyPI JSON API | v2 | Free, no auth, real-time version info |
| **Backend** | FastAPI | 0.100+ | Async, auto-docs, modern Python |
| **Frontend** | React 18 + Vite | 18.x / 5.x | Component-based, fast HMR |
| **Database** | SQLite | 3.x | Zero-config, sufficient for FYP scale |
| **ORM** | SQLAlchemy | 2.x | Async support, migration-friendly |
| **Task Queue** | Celery + Redis (or in-process) | 5.x | Background pipeline execution |
| **Testing** | pytest + pytest-cov | 7.x | Standard Python testing |
| **Linting** | ruff | Latest | Fast Python linter |
| **Containerization** | Docker + docker-compose | Latest | Reproducible environments |

---

## 4. Module Specifications

### 4.1 Module 1 — Dependency Scanner

**Purpose:** Extract the dependency list and pinned versions from a target GitHub repository.

**Inputs:**
- GitHub repository URL (e.g., `https://github.com/user/repo`)
- OR local filesystem path

**Outputs:**
```json
{
  "repo": "https://github.com/user/repo",
  "scanned_at": "2026-08-17T00:00:00Z",
  "dependencies": [
    {
      "name": "pandas",
      "pinned_version": "1.5.3",
      "specifier": "==1.5.3",
      "source_file": "requirements.txt",
      "line_number": 3
    }
  ]
}
```

**Supported Dependency Files:**
| File | Parser | Priority |
|------|--------|----------|
| `requirements.txt` | Line-by-line regex | 1 |
| `pyproject.toml` | `tomllib` | 2 |
| `setup.cfg` | `configparser` | 3 |
| `setup.py` | AST extraction of `install_requires` | 4 |
| `Pipfile` | TOML | 5 |

**Key Logic:**
1. Clone repo to temp directory (or use GitHub API to fetch specific files)
2. Detect which dependency files exist
3. Parse each, extract package name + version specifier
4. Normalize version specifiers (handle `>=`, `~=`, `==`, unpinned)
5. Deduplicate across files (prefer most specific pin)

**Error Handling:**
- Repo not found → `RepoNotFoundError`
- No dependency files found → `NoDependencyFilesError`
- Malformed specifier → Log warning, skip package

---

### 4.2 Module 2 — Changelog Monitor

**Purpose:** For each dependency, check if a newer version exists with breaking changes.

**Inputs:**
- List of dependencies from Module 1

**Outputs:**
```json
{
  "breaking_changes": [
    {
      "library": "pandas",
      "current_version": "1.5.3",
      "latest_version": "2.0.0",
      "change_type": "function_removed",
      "change_description": "DataFrame.append() removed in 2.0. Use pd.concat() instead.",
      "old_api": "DataFrame.append(other, ignore_index=False)",
      "new_api": "pd.concat([df, other], ignore_index=False)",
      "changelog_url": "https://pandas.pydata.org/docs/whatsnew/v2.0.0.html",
      "severity": "breaking"
    }
  ]
}
```

**Data Sources (in priority order):**
1. **Curated Dataset** — 20-30 manually verified breaking changes (ground truth)
2. **PyPI JSON API** — `GET https://pypi.org/pypi/{package}/json` → compare versions
3. **GitHub Releases** — Parse release notes for "breaking", "removed", "deprecated"
4. **CHANGELOG.md / CHANGES.rst** — Parse structured changelog files

**Version Comparison Logic:**
- Use `packaging.version.Version` for PEP 440 comparison
- Flag major version bumps (1.x → 2.x) as high-probability breaking
- Flag minor bumps with "breaking" keywords in changelog

---

### 4.3 Module 3 — AST Analyzer (Core Technical Contribution)

**Purpose:** Find every usage of a broken API in the target repository's source code.

**Inputs:**
- Breaking change descriptor (from Module 2)
- Repository source files (`.py` files)

**Outputs:**
```json
{
  "affected_locations": [
    {
      "file": "src/data_processor.py",
      "line": 47,
      "column": 8,
      "end_line": 47,
      "end_column": 52,
      "code_snippet": "result = df.append(new_row, ignore_index=True)",
      "context_before": ["def process(df, new_row):", "    # Add new data"],
      "context_after": ["    return result", ""],
      "import_alias": "pd",
      "confidence": 0.95
    }
  ]
}
```

**AST Analysis Pipeline:**

```
Step 1: Import Resolution
  └── Find all import statements for the target library
  └── Track aliases (import pandas as pd → alias = "pd")
  └── Track specific imports (from pandas import DataFrame)

Step 2: Usage Detection
  └── Walk CST looking for Call nodes
  └── Match function/method name against broken API
  └── Resolve receiver type via import tracking
  └── Record exact position (line, column, span)

Step 3: Context Extraction
  └── Extract N lines before/after for LLM context
  └── Extract enclosing function/class for scope
  └── Extract all variable assignments in scope

Step 4: Confidence Scoring
  └── Direct match (pd.DataFrame().append()) → 0.95
  └── Alias match (df.append() where df is DataFrame) → 0.80
  └── Indirect/uncertain match → 0.60
```

**Using libcst (not ast):**
- `libcst.parse_module()` → preserves whitespace, comments, formatting
- Custom `CSTVisitor` subclass for each pattern type
- `MatcherDecorator` for declarative pattern matching

---

### 4.4 Module 4 — LLM Patch Generator

**Purpose:** Generate corrected code for each affected location using Claude API.

**Inputs:**
- Breaking change description + old/new API signatures
- Affected code snippet + surrounding context
- Import context

**Outputs:**
```json
{
  "patch": {
    "file": "src/data_processor.py",
    "original_code": "result = df.append(new_row, ignore_index=True)",
    "patched_code": "result = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)",
    "confidence_score": 0.85,
    "validation": {
      "syntax_valid": true,
      "tests_pass": true,
      "minimal_diff": true
    },
    "explanation": "Replaced deprecated DataFrame.append() with pd.concat() as per pandas 2.0 migration guide."
  }
}
```

**Prompt Template Structure:**
```
SYSTEM: You are a senior Python developer. Your task is to update code
that uses a deprecated/removed API to use the new replacement API.

CONTEXT:
- Library: {library_name}
- Breaking Change: {change_description}
- Old API: {old_api_signature}
- New API: {new_api_signature}

CODE TO FIX:
File: {file_path}, Line {line_number}
```python
{surrounding_context}
```

INSTRUCTIONS:
1. Only modify the lines that use the deprecated API
2. Preserve all variable names, logic flow, and formatting
3. Ensure the replacement is functionally equivalent
4. Return ONLY the corrected code block
```

**Validation Pipeline:**
1. **Syntax Check** — `ast.parse(patched_code)` must succeed
2. **Diff Minimality** — Compare changed lines vs total lines (target < 20% change)
3. **Test Execution** — Run `pytest` on patched repo (if tests exist)
4. **Confidence Score** — Weighted composite:
   - Syntax valid: +0.25
   - Tests pass: +0.35
   - Minimal diff: +0.20
   - LLM self-confidence: +0.20

**Retry Logic:**
- If syntax check fails → retry with "Fix the syntax error in your previous response"
- Max 3 retries per location
- If all retries fail → mark as "needs_human_review"

---

### 4.5 Module 5 — GitHub PR Automator

**Purpose:** Create a pull request with all patches applied, with full documentation.

**Inputs:**
- All validated patches from Module 4
- Repository access token

**Outputs:**
- GitHub Pull Request URL
- Branch name
- Commit SHA

**PR Workflow:**
```
1. Fork repo (or create branch if write access)
2. Create branch: apidoctor/fix-{library}-{version}-breaking-changes
3. For each patch:
   a. Read file from branch
   b. Apply patch at exact line/column
   c. Stage file
4. Create commit with structured message
5. Push branch
6. Open PR with detailed body
```

**PR Body Template:**
```markdown
## 🔧 APIDoctor: Automated Breaking Change Fix

### Summary
This PR updates {N} code locations affected by breaking changes
in `{library}` v{new_version}.

### Breaking Change
{change_description}

### Changes Made
| File | Line | Change | Confidence |
|------|------|--------|------------|
| {file} | {line} | {summary} | {score}% |

### Validation
- ✅ All patches are syntactically valid
- ✅ {X}/{N} patches pass existing test suite
- ⚠️ {Y} patches flagged for manual review

### References
- [Changelog]({changelog_url})
- [Migration Guide]({migration_url})

---
*Generated by APIDoctor v1.0*
```

---

## 5. API Specification (Backend)

### 5.1 REST Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/scans` | Start a new scan |
| `GET` | `/api/scans` | List all scans |
| `GET` | `/api/scans/{id}` | Get scan details |
| `GET` | `/api/scans/{id}/results` | Get breaking changes found |
| `GET` | `/api/scans/{id}/patches` | Get generated patches |
| `GET` | `/api/scans/{id}/pr` | Get PR details |
| `POST` | `/api/scans/{id}/pr` | Trigger PR creation |
| `GET` | `/api/health` | Health check |

### 5.2 WebSocket Events

| Event | Direction | Description |
|-------|-----------|-------------|
| `scan:progress` | Server → Client | Pipeline stage progress updates |
| `scan:complete` | Server → Client | Scan finished |
| `scan:error` | Server → Client | Scan error |

---

## 6. Non-Functional Requirements

### 6.1 Performance Targets

| Metric | Target |
|--------|--------|
| Dependency scan | < 5 seconds for repos with < 500 files |
| AST analysis | < 30 seconds for repos with < 500 `.py` files |
| Patch generation | < 10 seconds per location (Claude API bound) |
| Full pipeline (end-to-end) | < 5 minutes for a typical repo |
| Dashboard page load | < 2 seconds |

### 6.2 Security

- GitHub tokens stored as environment variables, never in code
- Claude API key stored as environment variable
- No user data persisted beyond scan results
- All API calls over HTTPS
- Rate limiting on all endpoints (10 req/min for scans)

### 6.3 Error Handling Strategy

| Error Class | Handling |
|------------|----------|
| Network errors (PyPI, GitHub) | Exponential backoff, 3 retries |
| AST parse errors (malformed Python) | Skip file, log warning |
| LLM errors (rate limit, timeout) | Queue retry, backoff |
| Git errors (clone, push) | Surface to user via dashboard |

---

## 7. Directory Structure

```
apidoctor/
├── backend/
│   ├── main.py                    # FastAPI app entry
│   ├── config.py                  # Environment & settings
│   ├── models/                    # SQLAlchemy models
│   │   ├── scan.py
│   │   ├── dependency.py
│   │   ├── breaking_change.py
│   │   └── patch.py
│   ├── modules/
│   │   ├── dependency_scanner.py  # Module 1
│   │   ├── changelog_monitor.py   # Module 2
│   │   ├── ast_analyzer.py        # Module 3
│   │   ├── patch_generator.py     # Module 4
│   │   └── pr_automator.py        # Module 5
│   ├── pipeline/
│   │   └── orchestrator.py        # Pipeline coordinator
│   ├── api/
│   │   ├── routes.py              # REST endpoints
│   │   └── websocket.py           # Real-time events
│   ├── services/
│   │   ├── pypi_client.py
│   │   ├── github_client.py
│   │   └── claude_client.py
│   └── tests/
│       ├── test_scanner.py
│       ├── test_monitor.py
│       ├── test_analyzer.py
│       ├── test_generator.py
│       └── test_automator.py
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   ├── components/
│   │   ├── pages/
│   │   └── hooks/
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── dataset/
│   └── breaking_changes.json      # Curated evaluation dataset
├── docker-compose.yml
├── pyproject.toml
├── README.md
└── .env.example
```

---

## 8. External Dependencies & API Limits

| Service | Rate Limit | Auth Required | Cost |
|---------|-----------|---------------|------|
| PyPI JSON API | ~100 req/min | No | Free |
| GitHub REST API | 5,000 req/hr (authenticated) | Yes (PAT) | Free |
| Claude API | Varies by plan | Yes (API key) | ~$3/1M input tokens |
| GitHub Cloning | No hard limit | Optional | Free |

---

## 9. Deployment

### 9.1 Development
```bash
# Backend
cd backend && pip install -e ".[dev]" && uvicorn main:app --reload

# Frontend
cd frontend && npm install && npm run dev
```

### 9.2 Production (Demo)
```bash
docker-compose up --build
# Serves: frontend on :3000, backend on :8000
```

---

## 10. Acceptance Criteria

| # | Criterion | Measurement |
|---|-----------|-------------|
| AC-1 | System correctly parses ≥3 dependency file formats | Unit tests pass |
| AC-2 | System detects ≥80% of breaking changes in curated dataset | Recall ≥ 0.80 |
| AC-3 | System finds ≥85% of affected code locations | AST detection recall ≥ 0.85 |
| AC-4 | ≥70% of generated patches are syntactically valid | Syntax validation pass rate |
| AC-5 | ≥50% of generated patches pass existing test suites | Test-verified correctness |
| AC-6 | System successfully opens a PR on a test repository | E2E integration test |
| AC-7 | Dashboard shows real-time pipeline progress | Manual verification |
| AC-8 | Full pipeline completes in < 5 minutes for a 500-file repo | Performance benchmark |
