# APIDoctor — Database Schema

> **Document Version:** 1.0  
> **Last Updated:** August 2026  
> **Database:** SQLite (dev) / PostgreSQL (production)  
> **ORM:** SQLAlchemy 2.x

---

## 1. Entity Relationship Diagram

```
┌──────────────┐       ┌──────────────────┐       ┌──────────────────┐
│    Scan      │       │   Dependency     │       │ BreakingChange   │
├──────────────┤       ├──────────────────┤       ├──────────────────┤
│ id (PK)      │──┐    │ id (PK)          │──┐    │ id (PK)          │
│ repo_url     │  │    │ scan_id (FK)     │  │    │ dependency_id(FK)│
│ repo_name    │  │    │ name             │  │    │ change_type      │
│ status       │  │    │ pinned_version   │  │    │ description      │
│ started_at   │  │    │ latest_version   │  │    │ old_api          │
│ completed_at │  │    │ source_file      │  │    │ new_api          │
│ total_deps   │  │    │ has_update       │  │    │ severity         │
│ total_breaks │  ├───▶│ has_breaking     │  ├───▶│ changelog_url    │
│ total_patches│  │    │ created_at       │  │    │ created_at       │
│ error_message│  │    └──────────────────┘  │    └──────────────────┘
│ created_at   │  │                          │              │
└──────────────┘  │                          │              │
                  │                          │              ▼
                  │                          │    ┌──────────────────┐
                  │                          │    │ AffectedLocation │
                  │                          │    ├──────────────────┤
                  │                          │    │ id (PK)          │
                  │                          │    │ breaking_change  │
                  │                          │    │   _id (FK)       │
                  │                          │    │ file_path        │
                  │                          │    │ line_number      │
                  │                          │    │ column_number    │
                  │                          │    │ code_snippet     │
                  │                          │    │ context_before   │
                  │                          │    │ context_after    │
                  │                          │    │ import_alias     │
                  │                          │    │ detection_conf   │
                  │                          │    │ created_at       │
                  │                          │    └────────┬─────────┘
                  │                          │             │
                  │                          │             ▼
                  │                          │    ┌──────────────────┐
                  │                          │    │     Patch        │
                  │                          │    ├──────────────────┤
                  │                          │    │ id (PK)          │
                  │                          │    │ location_id (FK) │
                  │                          │    │ original_code    │
                  │                          │    │ patched_code     │
                  │                          │    │ explanation      │
                  │                          │    │ syntax_valid     │
                  │                          │    │ tests_pass       │
                  │                          │    │ minimal_diff     │
                  │                          │    │ confidence_score │
                  │                          │    │ status           │
                  │                          │    │ retry_count      │
                  │                          │    │ created_at       │
                  │                          │    └──────────────────┘
                  │
                  │    ┌──────────────────┐
                  │    │  PullRequest     │
                  │    ├──────────────────┤
                  └───▶│ id (PK)          │
                       │ scan_id (FK)     │
                       │ pr_number        │
                       │ pr_url           │
                       │ branch_name      │
                       │ commit_sha       │
                       │ files_changed    │
                       │ additions        │
                       │ deletions        │
                       │ status           │
                       │ created_at       │
                       └──────────────────┘

                       ┌──────────────────┐
                       │   PipelineLog    │
                       ├──────────────────┤
                       │ id (PK)          │
                       │ scan_id (FK)     │
                       │ stage            │
                       │ level            │
                       │ message          │
                       │ timestamp        │
                       └──────────────────┘
```

---

## 2. Table Definitions

### 2.1 `scans`

The root entity. One scan = one repository being analyzed.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PK, default uuid4 | Unique scan identifier |
| `repo_url` | VARCHAR(500) | NOT NULL | Full GitHub URL |
| `repo_name` | VARCHAR(200) | NOT NULL | `owner/repo` format |
| `repo_default_branch` | VARCHAR(100) | DEFAULT 'main' | Default branch name |
| `github_token_hash` | VARCHAR(64) | NULLABLE | SHA-256 hash of token (for validation, NOT the token itself) |
| `status` | ENUM | NOT NULL, DEFAULT 'pending' | `pending`, `scanning`, `analyzing`, `patching`, `complete`, `error` |
| `current_stage` | VARCHAR(50) | NULLABLE | Current pipeline stage name |
| `total_deps` | INTEGER | DEFAULT 0 | Number of dependencies found |
| `total_breaking` | INTEGER | DEFAULT 0 | Number of breaking changes detected |
| `total_locations` | INTEGER | DEFAULT 0 | Number of affected code locations |
| `total_patches` | INTEGER | DEFAULT 0 | Number of patches generated |
| `total_valid_patches` | INTEGER | DEFAULT 0 | Patches that pass validation |
| `error_message` | TEXT | NULLABLE | Error details if status='error' |
| `started_at` | TIMESTAMP | NULLABLE | Pipeline start time |
| `completed_at` | TIMESTAMP | NULLABLE | Pipeline completion time |
| `duration_seconds` | FLOAT | NULLABLE | Total execution time |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW | Record creation time |
| `updated_at` | TIMESTAMP | NOT NULL, ON UPDATE NOW | Last update time |

**Indexes:**
- `idx_scans_status` on `status`
- `idx_scans_repo_name` on `repo_name`
- `idx_scans_created_at` on `created_at DESC`

---

### 2.2 `dependencies`

Dependencies found in the target repository.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PK | Unique dependency record |
| `scan_id` | UUID | FK → scans.id, NOT NULL | Parent scan |
| `name` | VARCHAR(200) | NOT NULL | Package name (e.g., `pandas`) |
| `pinned_version` | VARCHAR(50) | NULLABLE | Version in requirements (e.g., `1.5.3`) |
| `version_specifier` | VARCHAR(100) | NULLABLE | Full specifier (e.g., `>=1.5,<2.0`) |
| `latest_version` | VARCHAR(50) | NULLABLE | Latest version on PyPI |
| `source_file` | VARCHAR(300) | NOT NULL | File where dependency was found |
| `source_line` | INTEGER | NULLABLE | Line number in source file |
| `has_update` | BOOLEAN | DEFAULT false | Is there a newer version? |
| `has_breaking_change` | BOOLEAN | DEFAULT false | Does the update contain breaking changes? |
| `pypi_url` | VARCHAR(500) | NULLABLE | PyPI package URL |
| `repo_url` | VARCHAR(500) | NULLABLE | Package's source repo URL |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW | Record creation time |

**Indexes:**
- `idx_deps_scan_id` on `scan_id`
- `idx_deps_name` on `name`
- `idx_deps_breaking` on `scan_id, has_breaking_change`

---

### 2.3 `breaking_changes`

Specific breaking changes found for a dependency.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PK | Unique breaking change record |
| `dependency_id` | UUID | FK → dependencies.id, NOT NULL | Parent dependency |
| `change_type` | ENUM | NOT NULL | `function_removed`, `function_renamed`, `signature_changed`, `class_removed`, `parameter_removed`, `parameter_renamed`, `behavior_changed`, `module_moved` |
| `description` | TEXT | NOT NULL | Human-readable description |
| `old_api` | TEXT | NOT NULL | Old API signature/usage |
| `new_api` | TEXT | NULLABLE | New replacement API (null if simply removed) |
| `old_version` | VARCHAR(50) | NOT NULL | Version where old API existed |
| `new_version` | VARCHAR(50) | NOT NULL | Version where change was introduced |
| `severity` | ENUM | DEFAULT 'breaking' | `breaking`, `deprecation`, `behavioral` |
| `changelog_url` | VARCHAR(500) | NULLABLE | Link to changelog entry |
| `changelog_excerpt` | TEXT | NULLABLE | Relevant excerpt from changelog |
| `migration_guide_url` | VARCHAR(500) | NULLABLE | Link to migration docs |
| `is_from_dataset` | BOOLEAN | DEFAULT false | Whether from curated dataset vs auto-detected |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW | Record creation time |

**Indexes:**
- `idx_bc_dependency_id` on `dependency_id`
- `idx_bc_change_type` on `change_type`

---

### 2.4 `affected_locations`

Specific code locations in the target repo that use a broken API.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PK | Unique location record |
| `breaking_change_id` | UUID | FK → breaking_changes.id, NOT NULL | Parent breaking change |
| `file_path` | VARCHAR(500) | NOT NULL | Relative file path in repo |
| `line_number` | INTEGER | NOT NULL | Starting line number |
| `column_number` | INTEGER | NULLABLE | Starting column |
| `end_line` | INTEGER | NULLABLE | Ending line number |
| `end_column` | INTEGER | NULLABLE | Ending column |
| `code_snippet` | TEXT | NOT NULL | The affected code line(s) |
| `context_before` | TEXT | NULLABLE | 5 lines before (JSON array) |
| `context_after` | TEXT | NULLABLE | 5 lines after (JSON array) |
| `enclosing_function` | VARCHAR(200) | NULLABLE | Name of enclosing function/method |
| `enclosing_class` | VARCHAR(200) | NULLABLE | Name of enclosing class |
| `import_alias` | VARCHAR(100) | NULLABLE | Local import alias (e.g., `pd`) |
| `detection_confidence` | FLOAT | NOT NULL, CHECK 0-1 | How confident the AST match is |
| `detection_method` | VARCHAR(50) | NOT NULL | `direct_match`, `alias_match`, `indirect_match` |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW | Record creation time |

**Indexes:**
- `idx_al_breaking_change_id` on `breaking_change_id`
- `idx_al_file_path` on `file_path`
- `idx_al_confidence` on `detection_confidence DESC`

---

### 2.5 `patches`

LLM-generated patches for each affected location.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PK | Unique patch record |
| `location_id` | UUID | FK → affected_locations.id, NOT NULL | Parent location |
| `original_code` | TEXT | NOT NULL | Original code that was patched |
| `patched_code` | TEXT | NOT NULL | LLM-generated replacement code |
| `unified_diff` | TEXT | NULLABLE | Unified diff format of the change |
| `explanation` | TEXT | NULLABLE | LLM's explanation of what it changed |
| `llm_model` | VARCHAR(100) | NOT NULL | Model used (e.g., `claude-3.5-sonnet`) |
| `llm_prompt` | TEXT | NULLABLE | Full prompt sent to LLM |
| `llm_response_raw` | TEXT | NULLABLE | Raw LLM response |
| `syntax_valid` | BOOLEAN | DEFAULT false | Does patched code parse? |
| `tests_pass` | BOOLEAN | NULLABLE | Do tests pass with this patch? |
| `tests_run` | BOOLEAN | DEFAULT false | Were tests actually executed? |
| `minimal_diff` | BOOLEAN | DEFAULT false | Is the diff minimal? |
| `lines_changed` | INTEGER | NULLABLE | Number of lines modified |
| `confidence_score` | FLOAT | CHECK 0-1 | Composite confidence score |
| `status` | ENUM | NOT NULL, DEFAULT 'generated' | `generated`, `validated`, `applied`, `failed`, `needs_review` |
| `retry_count` | INTEGER | DEFAULT 0 | Number of generation retries |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW | Record creation time |

**Indexes:**
- `idx_patches_location_id` on `location_id`
- `idx_patches_status` on `status`
- `idx_patches_confidence` on `confidence_score DESC`

---

### 2.6 `pull_requests`

GitHub PRs created by the system.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PK | Unique PR record |
| `scan_id` | UUID | FK → scans.id, NOT NULL, UNIQUE | Parent scan (1:1) |
| `pr_number` | INTEGER | NOT NULL | GitHub PR number |
| `pr_url` | VARCHAR(500) | NOT NULL | Full PR URL |
| `pr_api_url` | VARCHAR(500) | NULLABLE | GitHub API URL for the PR |
| `branch_name` | VARCHAR(200) | NOT NULL | Branch created |
| `base_branch` | VARCHAR(200) | NOT NULL | Target branch (usually `main`) |
| `commit_sha` | VARCHAR(64) | NOT NULL | HEAD commit SHA |
| `title` | VARCHAR(500) | NOT NULL | PR title |
| `body` | TEXT | NOT NULL | PR body (markdown) |
| `files_changed` | INTEGER | NOT NULL | Number of files modified |
| `additions` | INTEGER | NOT NULL | Lines added |
| `deletions` | INTEGER | NOT NULL | Lines removed |
| `patches_applied` | INTEGER | NOT NULL | Number of patches applied |
| `patches_skipped` | INTEGER | DEFAULT 0 | Patches skipped (low confidence) |
| `status` | ENUM | NOT NULL, DEFAULT 'open' | `open`, `merged`, `closed`, `error` |
| `github_status` | VARCHAR(50) | NULLABLE | GitHub PR state sync |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW | Record creation time |

**Indexes:**
- `idx_pr_scan_id` on `scan_id` (UNIQUE)
- `idx_pr_status` on `status`

---

### 2.7 `pipeline_logs`

Real-time log entries for each scan (displayed in live view).

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | BIGINT | PK, AUTO_INCREMENT | Log sequence ID |
| `scan_id` | UUID | FK → scans.id, NOT NULL | Parent scan |
| `stage` | VARCHAR(50) | NOT NULL | Pipeline stage name |
| `level` | ENUM | NOT NULL, DEFAULT 'info' | `debug`, `info`, `warning`, `error` |
| `message` | TEXT | NOT NULL | Log message |
| `metadata` | JSON | NULLABLE | Additional structured data |
| `timestamp` | TIMESTAMP(6) | NOT NULL, DEFAULT NOW | Microsecond precision |

**Indexes:**
- `idx_logs_scan_id_ts` on `scan_id, timestamp`
- `idx_logs_stage` on `stage`

---

### 2.8 `evaluation_dataset` (Curated Ground Truth)

The curated dataset of known breaking changes for evaluation.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PK | Unique entry |
| `library` | VARCHAR(200) | NOT NULL | Package name |
| `old_version` | VARCHAR(50) | NOT NULL | Version before break |
| `new_version` | VARCHAR(50) | NOT NULL | Version with break |
| `change_type` | VARCHAR(50) | NOT NULL | Type of change |
| `description` | TEXT | NOT NULL | What changed |
| `old_api` | TEXT | NOT NULL | Old API usage |
| `new_api` | TEXT | NOT NULL | Correct replacement |
| `sample_code` | TEXT | NOT NULL | Example code using old API |
| `correct_fix` | TEXT | NOT NULL | Ground truth fix |
| `source_url` | VARCHAR(500) | NULLABLE | Where this was documented |
| `difficulty` | ENUM | DEFAULT 'medium' | `easy`, `medium`, `hard` |

---

## 3. Relationships Summary

```
Scan (1) ──────────── (N) Dependency
Scan (1) ──────────── (1) PullRequest
Scan (1) ──────────── (N) PipelineLog

Dependency (1) ────── (N) BreakingChange
BreakingChange (1) ── (N) AffectedLocation
AffectedLocation (1)─ (N) Patch  (multiple retries possible)
```

---

## 4. Enums

```python
class ScanStatus(str, Enum):
    PENDING    = "pending"
    SCANNING   = "scanning"    # Module 1 running
    MONITORING = "monitoring"  # Module 2 running
    ANALYZING  = "analyzing"   # Module 3 running
    PATCHING   = "patching"    # Module 4 running
    COMPLETE   = "complete"
    ERROR      = "error"

class ChangeType(str, Enum):
    FUNCTION_REMOVED    = "function_removed"
    FUNCTION_RENAMED    = "function_renamed"
    SIGNATURE_CHANGED   = "signature_changed"
    CLASS_REMOVED       = "class_removed"
    PARAMETER_REMOVED   = "parameter_removed"
    PARAMETER_RENAMED   = "parameter_renamed"
    BEHAVIOR_CHANGED    = "behavior_changed"
    MODULE_MOVED        = "module_moved"

class Severity(str, Enum):
    BREAKING    = "breaking"
    DEPRECATION = "deprecation"
    BEHAVIORAL  = "behavioral"

class PatchStatus(str, Enum):
    GENERATED    = "generated"
    VALIDATED    = "validated"
    APPLIED      = "applied"
    FAILED       = "failed"
    NEEDS_REVIEW = "needs_review"

class PRStatus(str, Enum):
    OPEN   = "open"
    MERGED = "merged"
    CLOSED = "closed"
    ERROR  = "error"

class LogLevel(str, Enum):
    DEBUG   = "debug"
    INFO    = "info"
    WARNING = "warning"
    ERROR   = "error"

class Difficulty(str, Enum):
    EASY   = "easy"
    MEDIUM = "medium"
    HARD   = "hard"
```

---

## 5. Migration Strategy

Using Alembic for database migrations:

```
alembic/
├── env.py
├── script.py.mako
└── versions/
    ├── 001_initial_schema.py
    ├── 002_add_evaluation_dataset.py
    └── 003_add_pipeline_logs.py
```

### Initial migration commands:
```bash
# Initialize Alembic
alembic init alembic

# Generate migration from models
alembic revision --autogenerate -m "initial schema"

# Apply migration
alembic upgrade head

# Seed evaluation dataset
python scripts/seed_dataset.py
```

---

## 6. Sample Queries

### Get scan with all breaking changes and patches
```sql
SELECT s.repo_name, s.status,
       bc.description, bc.old_api, bc.new_api,
       al.file_path, al.line_number,
       p.patched_code, p.confidence_score
FROM scans s
JOIN dependencies d ON d.scan_id = s.id
JOIN breaking_changes bc ON bc.dependency_id = d.id
JOIN affected_locations al ON al.breaking_change_id = bc.id
LEFT JOIN patches p ON p.location_id = al.id
WHERE s.id = :scan_id
ORDER BY d.name, al.file_path, al.line_number;
```

### Dashboard stats
```sql
SELECT
  COUNT(*) as total_scans,
  SUM(total_breaking) as total_breaks,
  SUM(total_valid_patches) as total_patches,
  (SELECT COUNT(*) FROM pull_requests WHERE status = 'open') as total_prs
FROM scans
WHERE status = 'complete';
```

### Evaluation metrics
```sql
SELECT
  COUNT(CASE WHEN p.syntax_valid THEN 1 END) as syntax_valid_count,
  COUNT(CASE WHEN p.tests_pass THEN 1 END) as tests_pass_count,
  AVG(p.confidence_score) as avg_confidence,
  COUNT(*) as total_patches
FROM patches p
JOIN affected_locations al ON p.location_id = al.id
JOIN breaking_changes bc ON al.breaking_change_id = bc.id
WHERE bc.is_from_dataset = true;
```
