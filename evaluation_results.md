# APIDoctor Benchmark Evaluation Report

## Executive Summary

- **Total Evaluation Benchmark Entries**: `26`
- **Detection Precision**: `100.0%`
- **Detection Recall**: `42.3%`
- **F1-Score**: `59.5%`
- **Patch Syntax Validity Rate**: `42.3%`
- **Average Confidence Score**: `41.5%`

## Detailed Entry Breakdown

| ID | Library | Difficulty | Detected | Syntax Valid | Confidence |
|---|---|---|---|---|---|
| `pandas-2.0-append-removed` | `pandas` | medium | PASS | PASS | 95% |
| `pandas-2.0-ix-removed` | `pandas` | easy | PASS | PASS | 100% |
| `pandas-2.0-inplace-setting-copy` | `pandas` | medium | FAIL | FAIL | 0% |
| `pandas-2.0-datetime-utc` | `pandas` | easy | PASS | PASS | 100% |
| `requests-2.28-json-decode-error` | `requests` | medium | FAIL | FAIL | 0% |
| `flask-2.0-before-first-request-removed` | `flask` | medium | FAIL | FAIL | 0% |
| `flask-2.0-jsonify-auto` | `flask` | hard | FAIL | FAIL | 0% |
| `flask-3.0-escape-moved` | `flask` | easy | FAIL | FAIL | 0% |
| `numpy-2.0-type-aliases-removed` | `numpy` | easy | FAIL | FAIL | 0% |
| `numpy-1.25-in1d-deprecated` | `numpy` | easy | PASS | PASS | 100% |
| `numpy-2.0-string-promotion` | `numpy` | medium | FAIL | FAIL | 0% |
| `django-4.0-default-auto-field` | `django` | easy | FAIL | FAIL | 0% |
| `django-4.0-url-to-re-path` | `django` | easy | FAIL | FAIL | 0% |
| `django-4.1-force-text-removed` | `django` | easy | FAIL | FAIL | 0% |
| `sqlalchemy-2.0-query-removed` | `sqlalchemy` | hard | PASS | PASS | 95% |
| `sqlalchemy-2.0-declarative-base` | `sqlalchemy` | medium | FAIL | FAIL | 0% |
| `click-8.0-command-group` | `click` | easy | PASS | PASS | 95% |
| `scikit-learn-1.2-set-output` | `scikit-learn` | medium | PASS | PASS | 95% |
| `pydantic-2.0-dict-removed` | `pydantic` | easy | PASS | PASS | 100% |
| `pydantic-2.0-parse-obj` | `pydantic` | easy | PASS | PASS | 100% |
| `urllib3-2.0-strict-removed` | `urllib3` | easy | FAIL | FAIL | 0% |
| `pytest-7.0-yield-fixture` | `pytest` | easy | FAIL | FAIL | 0% |
| `pillow-10.0-textsize-removed` | `pillow` | medium | PASS | PASS | 100% |
| `jinja2-3.1-markup-removed` | `jinja2` | easy | FAIL | FAIL | 0% |
| `httpx-0.20-post-json` | `httpx` | easy | PASS | PASS | 100% |
| `celery-5.0-task-kwargs` | `celery` | easy | FAIL | FAIL | 0% |
