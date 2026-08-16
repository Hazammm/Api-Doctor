# APIDoctor — Application Flow

> **Document Version:** 1.0  
> **Last Updated:** August 2026

---

## 1. High-Level User Journey

```
┌──────────────────────────────────────────────────────────────────────────┐
│                         USER JOURNEY MAP                                 │
│                                                                          │
│   Landing Page ──▶ Dashboard ──▶ New Scan ──▶ Results ──▶ PR Created    │
│       │                │              │           │            │          │
│       ▼                ▼              ▼           ▼            ▼          │
│   Learn about      View past     Enter repo   Review       View PR      │
│   APIDoctor        scan history  URL & scan   findings     on GitHub    │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Page-by-Page Flow

### 2.1 Landing Page (`/`)

```
┌─────────────────────────────────────────────────────────────┐
│  NAVBAR:  [Logo] APIDoctor     Dashboard | Docs | GitHub    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│                    ◆ Hero Section ◆                         │
│                                                             │
│       "Your dependencies break. We fix them."               │
│                                                             │
│    Subtitle: APIDoctor monitors your Python projects for    │
│    breaking dependency changes, generates fixes with AI,    │
│    and opens pull requests — automatically.                 │
│                                                             │
│        [ Get Started ]    [ View Demo ]                     │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│               ◆ How It Works Section ◆                      │
│                                                             │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│   │ 1. SCAN  │  │ 2. DETECT│  │ 3. PATCH │  │ 4. PR    │  │
│   │ Parse    │  │ Find     │  │ Generate │  │ Open     │  │
│   │ deps     │  │ breaks   │  │ fixes    │  │ PR       │  │
│   └──────────┘  └──────────┘  └──────────┘  └──────────┘  │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│              ◆ Features Grid Section ◆                      │
│                                                             │
│   ┌────────────────────┐  ┌────────────────────┐           │
│   │ AST-Level Analysis │  │ LLM-Powered Fixes  │           │
│   │ Not regex, real    │  │ Claude generates    │           │
│   │ code understanding │  │ context-aware fixes │           │
│   └────────────────────┘  └────────────────────┘           │
│   ┌────────────────────┐  ┌────────────────────┐           │
│   │ Auto PRs           │  │ Confidence Scores  │           │
│   │ Branch, commit,    │  │ Know which fixes   │           │
│   │ PR — all automated │  │ are safe to merge  │           │
│   └────────────────────┘  └────────────────────┘           │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│              ◆ Quick Start Code Block ◆                     │
│                                                             │
│   $ pip install apidoctor                                   │
│   $ apidoctor scan https://github.com/user/repo             │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│  FOOTER: Built for FYP 2026 · GitHub · Docs                │
└─────────────────────────────────────────────────────────────┘
```

**User Actions:**
- Click "Get Started" → Navigate to `/dashboard`
- Click "View Demo" → Scroll to embedded demo video/GIF
- Scroll → Learn about features, how it works

---

### 2.2 Dashboard Page (`/dashboard`)

```
┌─────────────────────────────────────────────────────────────┐
│  NAVBAR:  [Logo] APIDoctor     Dashboard | Docs | GitHub    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   ◆ STATS BAR ◆                                            │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│   │ Total    │  │ Breaking │  │ Patches  │  │ PRs      │  │
│   │ Scans: 12│  │ Found: 8 │  │ Gen'd: 23│  │ Opened: 5│  │
│   └──────────┘  └──────────┘  └──────────┘  └──────────┘  │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   ◆ NEW SCAN ◆                                             │
│   ┌─────────────────────────────────────────────────────┐  │
│   │ 🔗 Enter GitHub repo URL                            │  │
│   │ ┌─────────────────────────────────┐  ┌───────────┐  │  │
│   │ │ https://github.com/user/repo   │  │  ▶ Scan   │  │  │
│   │ └─────────────────────────────────┘  └───────────┘  │  │
│   └─────────────────────────────────────────────────────┘  │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   ◆ RECENT SCANS ◆                       [ View All → ]    │
│   ┌─────────────────────────────────────────────────────┐  │
│   │ user/ml-pipeline     3 breaks   2 PRs   ● Complete  │  │
│   │ user/web-app         1 break    1 PR    ● Complete  │  │
│   │ user/data-tools      0 breaks   —       ● Clean ✓   │  │
│   │ user/api-service     Scanning...        ◌ Running   │  │
│   └─────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**User Actions:**
- Paste repo URL → Click "Scan" → Navigate to `/scans/{id}` (live view)
- Click a recent scan row → Navigate to `/scans/{id}`

---

### 2.3 Live Scan Page (`/scans/{id}`)

```
┌─────────────────────────────────────────────────────────────┐
│  NAVBAR:  [Logo] APIDoctor     Dashboard | Docs | GitHub    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   ◆ SCAN HEADER ◆                                          │
│   Repository: user/ml-pipeline                              │
│   Status: ● Running (Stage 3 of 5)                         │
│   Started: 2 minutes ago                                    │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   ◆ PIPELINE PROGRESS ◆ (real-time via WebSocket)          │
│                                                             │
│   ✅ Dependency Scanner     12 deps found        3s        │
│   ✅ Changelog Monitor      3 breaking changes   8s        │
│   ◌  AST Analyzer           Scanning files...   ...        │
│   ○  Patch Generator         Waiting                        │
│   ○  PR Automator            Waiting                        │
│                                                             │
│   ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░  60%                   │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   ◆ LIVE LOG ◆ (streams in real-time)                      │
│   ┌─────────────────────────────────────────────────────┐  │
│   │ [00:03] Parsed requirements.txt — 12 dependencies   │  │
│   │ [00:05] Checking pandas... current=1.5.3 latest=2.0 │  │
│   │ [00:06] ⚠ Breaking change: DataFrame.append removed │  │
│   │ [00:08] Checking requests... up to date ✓            │  │
│   │ [00:11] AST scan: processing src/data_processor.py   │  │
│   │ [00:12] Found: df.append() at line 47                │  │
│   │ [00:12] AST scan: processing src/pipeline.py         │  │
│   │ ▌                                                    │  │
│   └─────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Real-time Updates (WebSocket):**
- Pipeline stage transitions
- Log lines streaming in
- Progress bar advancing
- On completion → auto-transition to results view

---

### 2.4 Scan Results Page (`/scans/{id}/results`)

```
┌─────────────────────────────────────────────────────────────┐
│  NAVBAR:  [Logo] APIDoctor     Dashboard | Docs | GitHub    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   ◆ SCAN SUMMARY ◆                                        │
│   Repository: user/ml-pipeline     Status: ✅ Complete     │
│   Dependencies: 12  |  Breaking: 3  |  Locations: 7       │
│   Patches: 7 (6 valid, 1 needs review)                    │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   ◆ BREAKING CHANGES ◆                                     │
│                                                             │
│   ┌─────────────────────────────────────────────────────┐  │
│   │ ⚠ pandas 1.5.3 → 2.0.0                             │  │
│   │   DataFrame.append() removed                        │  │
│   │   Affected: 3 locations  |  Patches: 3/3 valid     │  │
│   │                                                     │  │
│   │   📁 src/data_processor.py:47                       │  │
│   │   ┌──────────────────────────────────────────┐      │  │
│   │   │ - result = df.append(new_row, ign...)    │      │  │
│   │   │ + result = pd.concat([df, ...])          │      │  │
│   │   └──────────────────────────────────────────┘      │  │
│   │   Confidence: ████████░░ 85%                        │  │
│   │                                                     │  │
│   │   📁 src/pipeline.py:112                            │  │
│   │   ┌──────────────────────────────────────────┐      │  │
│   │   │ - combined = df1.append(df2, ign...)     │      │  │
│   │   │ + combined = pd.concat([df1, df2], ...)  │      │  │
│   │   └──────────────────────────────────────────┘      │  │
│   │   Confidence: ████████░░ 90%                        │  │
│   └─────────────────────────────────────────────────────┘  │
│                                                             │
│   ┌─────────────────────────────────────────────────────┐  │
│   │ ⚠ requests 2.28.0 → 2.32.0                         │  │
│   │   ...                                               │  │
│   └─────────────────────────────────────────────────────┘  │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│           [ 🚀 Create Pull Request ]                        │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**User Actions:**
- Review each breaking change and its patches
- Expand/collapse each change card
- Click "Create Pull Request" → triggers Module 5 → shows PR link

---

### 2.5 PR Created View (`/scans/{id}/pr`)

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   ◆ PULL REQUEST CREATED ◆                                 │
│                                                             │
│   ✅ PR #42 opened on user/ml-pipeline                     │
│                                                             │
│   Branch: apidoctor/fix-pandas-2.0-breaking-changes        │
│   Files Changed: 3                                          │
│   Additions: 7  |  Deletions: 7                            │
│                                                             │
│        [ 🔗 View on GitHub ]    [ ← Back to Dashboard ]    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. Backend Pipeline Flow (Internal)

```
START
  │
  ▼
┌──────────────────────┐
│ 1. Receive scan      │ POST /api/scans {repo_url}
│    request           │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ 2. Clone repository  │ git clone → temp dir
│    to temp dir       │ OR GitHub API file fetch
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ 3. Module 1:         │ Parse requirements.txt,
│    Scan dependencies │ pyproject.toml, setup.py
└──────────┬───────────┘
           │ List of {name, version} tuples
           ▼
┌──────────────────────┐
│ 4. Module 2:         │ For each dep:
│    Check for updates │   - Hit PyPI API
│                      │   - Compare versions
│                      │   - Fetch changelog
└──────────┬───────────┘
           │ List of breaking changes
           ▼
     ┌─────┴─────┐
     │ Any       │
     │ breaks?   │
     └─────┬─────┘
      No   │  Yes
      │    │
      ▼    ▼
   DONE  ┌──────────────────────┐
         │ 5. Module 3:         │ For each breaking change:
         │    AST Analysis      │   - Parse all .py files
         │                      │   - Find affected locations
         └──────────┬───────────┘
                    │ List of affected code locations
                    ▼
              ┌─────┴─────┐
              │ Any       │
              │ affected? │
              └─────┬─────┘
               No   │  Yes
               │    │
               ▼    ▼
            DONE  ┌──────────────────────┐
                  │ 6. Module 4:         │ For each location:
                  │    Generate patches  │   - Build prompt
                  │                      │   - Call Claude API
                  │                      │   - Validate fix
                  └──────────┬───────────┘
                             │ List of patches + scores
                             ▼
                  ┌──────────────────────┐
                  │ 7. Store results     │ Save to database
                  │    in database       │
                  └──────────┬───────────┘
                             │
                             ▼
                       WAIT FOR USER
                    (User clicks "Create PR")
                             │
                             ▼
                  ┌──────────────────────┐
                  │ 8. Module 5:         │ - Create branch
                  │    Create PR         │ - Apply patches
                  │                      │ - Commit & push
                  │                      │ - Open PR
                  └──────────┬───────────┘
                             │
                             ▼
                           DONE
                  (PR URL returned to user)
```

---

## 4. Authentication Flow

```
┌──────────┐          ┌──────────────┐         ┌──────────┐
│  User    │          │  APIDoctor   │         │  GitHub   │
│  Browser │          │  Backend     │         │  API      │
└────┬─────┘          └──────┬───────┘         └────┬─────┘
     │                       │                      │
     │  1. Enter GitHub PAT  │                      │
     │──────────────────────▶│                      │
     │                       │                      │
     │                       │  2. Validate token   │
     │                       │─────────────────────▶│
     │                       │                      │
     │                       │  3. 200 OK (scopes)  │
     │                       │◀─────────────────────│
     │                       │                      │
     │  4. Token valid ✓     │                      │
     │◀──────────────────────│                      │
     │                       │                      │
     │  (Token stored in     │                      │
     │   localStorage +      │                      │
     │   sent as Bearer      │                      │
     │   header on API calls)│                      │
```

**Note:** For FYP scope, we use a simple GitHub Personal Access Token (PAT) approach — no OAuth flow needed.

---

## 5. Error Flow

```
┌──────────────────────────────────────────────────────────────┐
│                     ERROR HANDLING                            │
│                                                              │
│  Pipeline Error at any stage:                                │
│  ┌─────────┐                                                 │
│  │ Error   │──▶ Log to database with stage & error message   │
│  │ occurs  │──▶ WebSocket: emit scan:error event             │
│  └─────────┘──▶ Dashboard shows error state with retry btn   │
│                                                              │
│  LLM Patch Failure (per-location):                          │
│  ┌─────────┐                                                 │
│  │ Invalid │──▶ Retry up to 3 times                         │
│  │ patch   │──▶ If all fail → mark as "needs_human_review"  │
│  └─────────┘──▶ Continue with remaining locations            │
│                                                              │
│  GitHub API Error:                                          │
│  ┌─────────┐                                                 │
│  │ 401/403 │──▶ Show "Invalid/expired token" message        │
│  │ 404     │──▶ Show "Repository not found" message         │
│  │ 422     │──▶ Show "PR creation failed" with details      │
│  └─────────┘                                                 │
└──────────────────────────────────────────────────────────────┘
```

---

## 6. Data Flow Summary

```
GitHub Repo URL
     │
     ▼
[requirements.txt, pyproject.toml, ...]  ◀── Module 1
     │
     ▼
[{pandas: 1.5.3}, {requests: 2.28.0}]   ◀── Dependency list
     │
     ▼
PyPI API ──▶ [pandas 2.0.0 available]    ◀── Module 2
     │
     ▼
[{append removed, use concat}]            ◀── Breaking changes
     │
     ▼
.py files ──▶ libcst parse ──▶            ◀── Module 3
[{file: X, line: 47, code: "..."}]        ◀── Affected locations
     │
     ▼
Claude API ──▶ [{old→new code}]           ◀── Module 4
     │
     ▼
ast.parse() ──▶ pytest ──▶               ◀── Validation
[{patch, score: 0.85}]                    ◀── Validated patches
     │
     ▼
GitHub API ──▶ PR #42                     ◀── Module 5
```
