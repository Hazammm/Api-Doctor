# APIDoctor — Development Rules & Conventions

> **Document Version:** 1.0  
> **Last Updated:** August 2026  
> **Purpose:** Enforce consistency, quality, and maintainability across the entire codebase.

---

## 1. General Principles

1. **Single Language Scope** — Python only. Do not implement support for JavaScript, TypeScript, Java, or any other language. Document multi-language as "Future Work" in the thesis.

2. **Direct Dependencies Only** — Only analyze top-level dependencies listed in the project's dependency files. Do not traverse transitive dependencies (dependency of a dependency).

3. **Honest Reporting** — Never claim 100% accuracy. Always report success rates, acknowledge limitations, and flag uncertain patches for human review.

4. **Defensive Coding** — Every external API call (PyPI, GitHub, Claude) must have error handling, timeouts, and retries. Never assume an API will succeed.

5. **Demo-First Development** — Every feature you build should be demoable within 60 seconds. If it can't be shown, it's invisible during your defense.

---

## 2. Python Backend Rules

### 2.1 Code Style

```python
# Use ruff for linting and formatting
# Config in pyproject.toml:
[tool.ruff]
target-version = "py311"
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W", "UP", "B", "SIM", "RUF"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

- **Line length:** 100 characters max
- **Quotes:** Double quotes (`"`) for strings
- **Imports:** Sorted by ruff (isort-compatible), grouped: stdlib → third-party → local
- **Type hints:** Required for all function signatures
- **Docstrings:** Required for all public functions, classes, and modules (Google style)

### 2.2 Naming Conventions

| Element | Convention | Example |
|---------|-----------|---------|
| Files/modules | `snake_case` | `dependency_scanner.py` |
| Classes | `PascalCase` | `DependencyScanner` |
| Functions/methods | `snake_case` | `scan_dependencies()` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_RETRY_COUNT` |
| Private | Prefix `_` | `_parse_requirements()` |
| Environment vars | `UPPER_SNAKE_CASE` | `CLAUDE_API_KEY` |
| Database tables | `snake_case` plural | `breaking_changes` |
| Database columns | `snake_case` | `pinned_version` |
| API endpoints | `/api/kebab-case` | `/api/scans/{id}/results` |

### 2.3 File Organization

```python
# Every module file should follow this structure:

"""Module docstring explaining purpose."""

# Standard library imports
import os
from pathlib import Path

# Third-party imports
from fastapi import APIRouter
from sqlalchemy.orm import Session

# Local imports
from apidoctor.config import settings
from apidoctor.models.scan import Scan

# Constants
MAX_RETRIES = 3
TIMEOUT_SECONDS = 30

# Type aliases (if any)
DependencyList = list[dict[str, str]]


# Classes and functions below
class DependencyScanner:
    """Scans a repository for Python dependencies."""

    def __init__(self, repo_path: Path) -> None:
        ...
```

### 2.4 Error Handling

```python
# DO: Use specific custom exceptions
class ScanError(Exception):
    """Base exception for scan operations."""
    pass

class RepoNotFoundError(ScanError):
    """Raised when the GitHub repo doesn't exist."""
    pass

class NoDependencyFilesError(ScanError):
    """Raised when no dependency files are found."""
    pass

# DO: Catch specific exceptions
try:
    response = httpx.get(pypi_url, timeout=10)
    response.raise_for_status()
except httpx.TimeoutException:
    logger.warning(f"PyPI timeout for {package}")
    raise
except httpx.HTTPStatusError as e:
    logger.error(f"PyPI error for {package}: {e.response.status_code}")
    raise

# DON'T: Catch bare exceptions
try:
    do_something()
except:  # ← NEVER DO THIS
    pass
```

### 2.5 Logging

```python
import logging

# Use module-level loggers
logger = logging.getLogger(__name__)

# Log levels:
# DEBUG   — Internal details (AST nodes traversed, prompt contents)
# INFO    — Normal operations (scan started, dependency found)
# WARNING — Recoverable issues (retry attempt, low confidence patch)
# ERROR   — Failures (API error, invalid patch)

# Always include context in log messages
logger.info(f"Scanning {repo_url} — found {len(deps)} dependencies")
logger.warning(f"Patch for {file_path}:{line} failed syntax check, retrying (attempt {retry})")
logger.error(f"Claude API error for {file_path}:{line}: {error}", exc_info=True)
```

### 2.6 API Design Rules

```python
# Use Pydantic models for request/response
from pydantic import BaseModel, HttpUrl

class ScanRequest(BaseModel):
    repo_url: HttpUrl
    github_token: str | None = None

class ScanResponse(BaseModel):
    id: str
    repo_url: str
    status: str
    created_at: str

# Use proper HTTP status codes
# 200 — Success
# 201 — Created (new scan started)
# 400 — Bad request (invalid URL)
# 404 — Not found (scan doesn't exist)
# 422 — Validation error (Pydantic)
# 500 — Internal server error

# Use consistent response format
{
    "data": { ... },
    "error": null,
    "meta": { "timestamp": "...", "version": "1.0" }
}
```

---

## 3. Frontend Rules

### 3.1 Component Structure

```
src/
├── components/           # Reusable UI components
│   ├── Topbar.jsx
│   ├── CodeBlock.jsx
│   ├── DiffViewer.jsx
│   ├── ProgressPipeline.jsx
│   ├── ScanCard.jsx
│   ├── StatCard.jsx
│   ├── SectionHeader.jsx
│   └── ThemeToggle.jsx
├── pages/                # Page-level components
│   ├── Landing.jsx
│   ├── Dashboard.jsx
│   ├── ScanDetail.jsx
│   └── ScanResults.jsx
├── hooks/                # Custom React hooks
│   ├── useScan.js
│   ├── useWebSocket.js
│   └── useTheme.js
├── services/             # API client functions
│   └── api.js
├── App.jsx               # Router + layout
└── index.css             # Global styles + design tokens
```

### 3.2 Component Rules

```jsx
// DO: Functional components with hooks
function ScanCard({ scan, onClick }) {
    return (
        <div className="scan-card" onClick={() => onClick(scan.id)}>
            <span className="scan-card-repo">{scan.repo_name}</span>
            <span className="scan-card-status">{scan.status}</span>
        </div>
    );
}

// DO: Destructure props
// DO: Use semantic HTML elements
// DO: Add unique IDs for testing

// DON'T: Use class components
// DON'T: Use inline styles (use CSS classes)
// DON'T: Use index as key in lists
```

### 3.3 CSS Rules

```css
/* Follow the design token system from design.md */
/* ALWAYS use CSS custom properties, never hardcoded colors */

/* DO: */
.scan-card {
    background: var(--ad-bg-surface);
    border: 1px solid var(--ad-border-subtle);
    color: var(--ad-text-primary);
}

/* DON'T: */
.scan-card {
    background: #111114;   /* ← hardcoded, breaks theme switching */
    border: 1px solid #1e1e24;
    color: white;
}

/* BEM-lite naming convention */
.component {}
.component-element {}
.component--modifier {}

/* Example: */
.scan-card {}
.scan-card-repo {}
.scan-card-status {}
.scan-card--running {}
.scan-card--complete {}
```

### 3.4 State Management

```javascript
// Use React hooks for local state
// Use context for theme + auth
// NO Redux — project isn't complex enough to warrant it

// API calls: use custom hooks
function useScan(scanId) {
    const [scan, setScan] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        api.getScan(scanId)
            .then(setScan)
            .catch(setError)
            .finally(() => setLoading(false));
    }, [scanId]);

    return { scan, loading, error };
}
```

---

## 4. Testing Rules

### 4.1 Test Structure

```
tests/
├── unit/
│   ├── test_dependency_scanner.py
│   ├── test_changelog_monitor.py
│   ├── test_ast_analyzer.py
│   ├── test_patch_generator.py
│   └── test_pr_automator.py
├── integration/
│   ├── test_pipeline.py
│   └── test_api.py
├── fixtures/
│   ├── sample_requirements.txt
│   ├── sample_pyproject.toml
│   ├── sample_python_files/
│   └── sample_changelogs/
└── conftest.py
```

### 4.2 Test Naming

```python
# Pattern: test_<what>_<condition>_<expected>

def test_parse_requirements_valid_file_returns_dependencies():
    ...

def test_parse_requirements_empty_file_returns_empty_list():
    ...

def test_parse_requirements_malformed_line_skips_with_warning():
    ...

def test_ast_analyzer_finds_append_call_on_dataframe():
    ...

def test_patch_generator_retries_on_syntax_error():
    ...
```

### 4.3 Test Coverage

- **Minimum:** 80% coverage for all modules
- **Required:** 100% coverage for parsers (Module 1) and AST analyzer (Module 3) — these are deterministic
- **Exempted:** Claude API calls (mock these), GitHub API calls (mock these)
- Run coverage: `pytest --cov=apidoctor --cov-report=html`

### 4.4 Mocking Rules

```python
# ALWAYS mock external APIs in tests
from unittest.mock import patch, MagicMock

@patch("apidoctor.services.pypi_client.httpx.get")
def test_check_version_returns_latest(mock_get):
    mock_get.return_value = MagicMock(
        status_code=200,
        json=lambda: {"info": {"version": "2.0.0"}}
    )
    result = check_latest_version("pandas")
    assert result == "2.0.0"

# NEVER call real APIs in unit tests
# Integration tests may use real APIs but must be marked:
@pytest.mark.integration
def test_real_pypi_api():
    ...
```

---

## 5. Git Rules

### 5.1 Branching

```
main              ← stable, deployable
├── dev           ← integration branch
│   ├── feat/module-1-scanner
│   ├── feat/module-2-monitor
│   ├── feat/module-3-ast
│   ├── feat/module-4-llm
│   ├── feat/module-5-pr
│   ├── feat/dashboard-landing
│   ├── feat/dashboard-scan
│   └── fix/ast-alias-resolution
```

### 5.2 Commit Messages

```
# Format: <type>: <description>

feat: add requirements.txt parser
feat: implement PyPI version comparison
fix: handle unpinned dependencies in requirements.txt
test: add unit tests for changelog parser
docs: update README with setup instructions
refactor: extract import resolver into separate class
chore: update dependencies
style: apply ruff formatting
```

### 5.3 PR Rules (for your own workflow)

- Each sprint = one feature branch → one merge into `dev`
- At end of semester → merge `dev` into `main`
- Write meaningful PR descriptions (good practice for your defense)

---

## 6. Environment & Secrets

### 6.1 Environment Variables

```env
# .env (NEVER commit this file)

# GitHub
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Anthropic (Claude)
CLAUDE_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
CLAUDE_MODEL=claude-3-5-sonnet-20241022

# Database
DATABASE_URL=sqlite:///./apidoctor.db

# App
APP_ENV=development
APP_PORT=8000
LOG_LEVEL=INFO

# Frontend
VITE_API_URL=http://localhost:8000
```

### 6.2 Security Rules

- **NEVER** commit `.env` files — add to `.gitignore`
- **NEVER** log API keys or tokens
- **NEVER** store GitHub tokens in the database in plain text — hash them
- **NEVER** hardcode secrets in source code
- **ALWAYS** use `os.environ.get()` or Pydantic settings
- **ALWAYS** rotate tokens if accidentally exposed

---

## 7. Documentation Rules

### 7.1 Code Documentation

```python
def analyze_file(file_path: Path, breaking_change: BreakingChange) -> list[AffectedLocation]:
    """Analyze a Python file for usages of a broken API.

    Parses the file using libcst and searches for call sites that match
    the broken API pattern described in the breaking change.

    Args:
        file_path: Path to the Python file to analyze.
        breaking_change: The breaking change to search for.

    Returns:
        List of affected locations found in the file, with confidence scores.

    Raises:
        FileNotFoundError: If the file doesn't exist.
        SyntaxError: If the file contains invalid Python syntax.

    Example:
        >>> change = BreakingChange(old_api="DataFrame.append", ...)
        >>> locations = analyze_file(Path("src/main.py"), change)
        >>> len(locations)
        3
    """
```

### 7.2 README Standards

The project README must include:
- [ ] Project title and one-line description
- [ ] Architecture diagram (or link to techspec.md)
- [ ] Prerequisites (Python 3.11+, Node.js 18+, etc.)
- [ ] Installation steps (copy-paste ready)
- [ ] Quick start / usage example
- [ ] Environment variables table
- [ ] Running tests
- [ ] Contributing guidelines (even if just for you)
- [ ] License

---

## 8. Performance Rules

1. **AST parsing:** Cache parsed CST trees — don't re-parse the same file
2. **PyPI API:** Cache version lookups (TTL: 1 hour) — avoid redundant calls
3. **Claude API:** Never send the same prompt twice — cache results
4. **Git clone:** Use shallow clone (`--depth 1`) — saves time and bandwidth
5. **File scanning:** Skip non-Python files, `__pycache__`, `.venv`, `node_modules`
6. **Database:** Use indexes on all columns used in WHERE/ORDER BY clauses
7. **Frontend:** Use React.memo for expensive components, lazy-load pages

---

## 9. Evaluation Rules

1. **Report ALL metrics** — even bad ones. Panels respect honesty.
2. **Use the curated dataset as ground truth** — not arbitrary repos
3. **Separate detection evaluation from patch evaluation** — they measure different things
4. **Document failure cases** — explain WHY a patch failed, not just that it did
5. **Time comparisons must be fair** — use the same breaking changes for manual vs automated
6. **State your threat to validity** — "we only tested on N libraries, results may not generalize"

---

## 10. Defense Rules

1. **Keep the demo under 5 minutes** — panels get impatient
2. **Have a backup demo** — pre-recorded or pre-scanned, in case the live one fails
3. **Answer "I don't know" honestly** — but follow with "what I would investigate is..."
4. **Know your limitations section cold** — panels love asking about what you can't do
5. **Cite your papers by author and year** — shows you actually read them
6. **Don't apologize for scope** — "We intentionally scoped to Python to ensure depth over breadth" is confident, not defensive
