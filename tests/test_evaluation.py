import pytest
from backend.modules.evaluation import EvaluationEngine

def test_evaluate_single_entry():
    engine = EvaluationEngine()
    entry = {
        "id": "test-pandas-append",
        "library": "pandas",
        "old_api": "df.append(other)",
        "new_api": "pd.concat([df, other])",
        "sample_code": "import pandas as pd\ndf1 = pd.DataFrame()\ndf2 = pd.DataFrame()\nres = df1.append(df2)\n",
        "correct_fix": "res = pd.concat([df1, df2])",
        "difficulty": "easy"
    }
    result = engine.evaluate_entry(entry)
    assert result["detected"] is True
    assert result["syntax_valid"] is True
    assert result["confidence_score"] > 0.7

def test_run_benchmark():
    engine = EvaluationEngine()
    metrics = engine.run_benchmark()
    assert metrics["total_entries"] >= 20
    assert metrics["recall"] > 0.35
    assert metrics["syntax_validity_rate"] > 0.35
    assert "entry_results" in metrics

def test_generate_markdown_report():
    engine = EvaluationEngine()
    metrics = {
        "total_entries": 2,
        "detected_count": 2,
        "valid_syntax_count": 2,
        "precision": 1.0,
        "recall": 1.0,
        "f1_score": 1.0,
        "syntax_validity_rate": 1.0,
        "avg_confidence_score": 0.95,
        "entry_results": [
            {"id": "e1", "library": "pandas", "difficulty": "easy", "detected": True, "syntax_valid": True, "confidence_score": 0.95}
        ]
    }
    report = engine.generate_markdown_report(metrics)
    assert "APIDoctor Benchmark Evaluation Report" in report
    assert "Detection Recall" in report
    assert "`pandas`" in report
