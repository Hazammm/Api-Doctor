# APIDoctor

> **Automated Program Repair for Dependency-Induced Breakages using LLM-Guided AST Transformation**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg)](https://reactjs.org/)
[![LibCST](https://img.shields.io/badge/LibCST-1.3+-orange.svg)](https://github.com/Instagram/LibCST)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Project Overview

When software libraries update and introduce breaking API changes (such as deprecated methods, renamed functions, or altered parameter signatures), downstream applications often fail silently until tests or production deployment pipelines break. Traditional dependency update managers only flag or upgrade version identifiers in configuration files; they do not adapt application source code to comply with updated API specifications.

**APIDoctor** is an end-to-end system that monitors Python project dependencies, identifies breaking API changes using Concrete Syntax Tree (CST) analysis, synthesizes precision source code repairs via Large Language Models (LLMs), and submits fully validated GitHub Pull Requests.

---

## Key Capabilities

- **Multi-Format Dependency Scanning**: Parses `requirements.txt`, `pyproject.toml`, `setup.cfg`, `setup.py`, and `Pipfile` to extract direct dependency specifiers.
- **Breaking Change Detection**: Queries package metadata and structured changelogs to detect breaking updates.
- **AST-Guided Analysis**: Utilizes `libcst` to track module imports and aliases (e.g., `import pandas as pd`), inspect AST nodes, and locate exact source code ranges affected by breaking APIs while preserving original code formatting and comments.
- **LLM Patch Generation**: Formulates targeted patches using Anthropic's Claude API with syntax validation, diff minimality verification, and automated retry mechanisms.
- **Automated Pull Requests**: Manages Git branch creation, applies validated patches, and opens documented Pull Requests on target GitHub repositories.
- **Web Dashboard**: Modern single-page application built with React and Vite for real-time pipeline monitoring and evaluation tracking.

---

## System Architecture

```text
+-----------------------------------------------------------------------------------------+
|                                    APIDoctor System                                     |
|                                                                                         |
|   +--------------------+    +--------------------+    +-----------------------------+   |
|   |      Module 1      |--->|      Module 2      |--->|          Module 3           |   |
|   | Dependency Scanner |    | Changelog Monitor  |    |    AST Analyzer (LibCST)   |   |
|   +--------------------+    +--------------------+    +--------------+--------------+   |
|                                                                      |                  |
|                                                                      v                  |
|                                                       +-----------------------------+   |
|                                                       |          Module 4           |   |
|                                                       | LLM Patch Generator (Claude)|   |
|                                                       +--------------+--------------+   |
|                                                                      |                  |
|                                                                      v                  |
|                                                       +-----------------------------+   |
|                                                       |          Module 5           |   |
|                                                       |     GitHub PR Automator     |   |
|                                                       +--------------+--------------+   |
|                                                                      |                  |
|   +------------------------------------------------------------------+--------------+   |
|   |                          Web Dashboard (React + Vite)            |              |   |
|   |  +-----------------+       +-----------------+       +-----------v----------+   |   |
|   |  |  Scan Manager   |       |  Results Viewer |       |  PR Tracker          |   |   |
|   |  +-----------------+       +-----------------+       +----------------------+   |   |
|   +---------------------------------------------------------------------------------+   |
|                                                                                         |
|   +---------------------------------------------------------------------------------+   |
|   |                              Data & Storage Layer                               |   |
|   |          SQLite Database (SQLAlchemy 2.0)  *  Curated Benchmark Dataset           |   |
|   +---------------------------------------------------------------------------------+   |
+-----------------------------------------------------------------------------------------+
```

---

## Technical Stack

| Category | Component | Description |
|---|---|---|
| **Language** | Python 3.11+ | Core system development |
| **AST Parser** | `libcst` 1.3+ | Format-preserving concrete syntax tree parsing |
| **LLM Provider** | Anthropic Claude API | `claude-3-5-sonnet-20241022` model integration |
| **Backend Framework** | FastAPI + Uvicorn | Asynchronous RESTful API framework |
| **ORM & Database** | SQLAlchemy 2.0 + SQLite | Asynchronous relational data modeling and storage |
| **Integrations** | PyGithub & PyPI REST API | Repository management and package registry queries |
| **Frontend Framework** | React 18 + Vite | User dashboard single-page application |
| **Styling & Icons** | Vanilla CSS + Lucide React | Developer interface styling and typography |

---

## Directory Structure

```text
apidoctor/
├── backend/
│   ├── api/
│   │   └── routes.py              # REST API endpoints
│   ├── models/                    # SQLAlchemy database models
│   │   ├── scan.py
│   │   ├── dependency.py
│   │   ├── breaking_change.py
│   │   ├── patch.py
│   │   └── pull_request.py
│   ├── modules/                   # System core modules
│   │   ├── dependency_scanner.py  # Module 1: Dependency parser
│   │   ├── changelog_monitor.py   # Module 2: Breaking change detector
│   │   ├── ast_analyzer.py        # Module 3: AST analyzer
│   │   ├── patch_generator.py     # Module 4: LLM patch generator
│   │   ├── pr_automator.py        # Module 5: GitHub PR generator
│   │   ├── evaluation.py          # Benchmark evaluation runner
│   │   └── pipeline.py            # Pipeline orchestrator
│   ├── config.py                  # Environment configuration
│   ├── database.py                # Database connection configuration
│   ├── main.py                    # FastAPI application entry point
│   └── requirements.txt           # Python backend dependencies
├── frontend/
│   ├── src/
│   │   ├── components/            # Reusable UI components
│   │   ├── pages/                 # Application views
│   │   ├── App.jsx                # Application root & routing
│   │   └── index.css              # Global style specifications
│   ├── package.json               # Frontend configuration & dependencies
│   └── vite.config.js             # Vite build configuration
├── dataset/
│   └── breaking_changes.json      # Evaluation dataset of 26 breaking changes
├── scripts/
│   ├── run_evaluation.py          # Script for running model evaluations
│   └── generate_presentation.py   # Script for generating preview assets
├── tests/                         # Automated test suite
│   ├── test_ast_analyzer.py
│   ├── test_dependency_scanner.py
│   ├── test_patch_generator.py
│   └── test_api_routes.py
├── .env.example                   # Environment configuration template
└── README.md                      # Project documentation
```

---

## Setup and Installation

### Prerequisites

- **Python**: Version `3.11` or higher
- **Node.js**: Version `18` or higher
- **API Credentials**:
  - Anthropic API Key (`CLAUDE_API_KEY`)
  - GitHub Personal Access Token (`GITHUB_TOKEN` with repository read/write scopes)

---

### Environment Configuration

1. Create a `.env` file from the provided `.env.example`:

   ```bash
   cp .env.example .env
   ```

2. Configure environment variables in `.env`:

   ```env
   APP_ENV=development
   APP_PORT=8000
   GITHUB_TOKEN=your_github_personal_access_token
   CLAUDE_API_KEY=your_anthropic_api_key
   CLAUDE_MODEL=claude-3-5-sonnet-20241022
   DATABASE_URL=sqlite:///./apidoctor.db
   FRONTEND_URL=http://localhost:5173
   ```

---

### Backend Service Setup

1. Initialize a Python virtual environment:

   ```bash
   python -m venv .venv
   ```

2. Activate the virtual environment:

   - **Windows (PowerShell)**:
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - **Linux / macOS**:
     ```bash
     source .venv/bin/activate
     ```

3. Install required Python packages:

   ```bash
   pip install -r backend/requirements.txt
   ```

4. Start the FastAPI development server:

   ```bash
   uvicorn backend.main:app --reload --port 8000
   ```

   The backend service operates at `http://localhost:8000`. Interactive API documentation is accessible at `http://localhost:8000/docs`.

---

### Frontend Dashboard Setup

1. Navigate to the `frontend` directory:

   ```bash
   cd frontend
   ```

2. Install Node packages:

   ```bash
   npm install
   ```

3. Launch the development server:

   ```bash
   npm run dev
   ```

   The dashboard interface operates at `http://localhost:5173`.

---

## Testing and Benchmark Evaluation

### Unit Test Execution

Run the backend unit test suite using `pytest`:

```bash
pytest tests/
```

### Benchmark Evaluation Suite

APIDoctor includes a dataset of **26 breaking change scenarios** across standard Python packages (`pandas`, `numpy`, `flask`, `requests`, `sqlalchemy`, `pydantic`, `django`, `pillow`, etc.).

Execute the benchmark evaluation runner:

```bash
python scripts/run_evaluation.py
```

Results are logged directly to [`evaluation_results.md`](file:///c:/Users/Hazam/Desktop/jeo/evaluation_results.md).

---

## Benchmark Results

Evaluation metrics obtained across the 26 benchmark test cases:

| Metric | Measured Value |
|---|---|
| **Total Evaluation Benchmark Entries** | `26` |
| **Detection Precision** | `100.0%` |
| **Detection Recall** | `42.3%` |
| **F1-Score** | `59.5%` |
| **Patch Syntax Validity Rate** | `42.3%` |
| **Average Confidence Score** | `41.5%` |

---

## License

This project is licensed under the MIT License. Refer to `LICENSE` for details.
