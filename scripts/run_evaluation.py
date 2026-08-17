import sys
import json
from pathlib import Path

# Add project root to sys.path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from backend.modules.evaluation import EvaluationEngine

def main():
    print("=" * 60)
    print("      APIDoctor — Automated Evaluation Suite (Thesis Ch. 5)")
    print("=" * 60)
    
    engine = EvaluationEngine()
    print(f"Running benchmark across {len(engine.dataset)} curated entries...\n")
    
    metrics = engine.run_benchmark()
    report_md = engine.generate_markdown_report(metrics)
    
    # Save evaluation report artifact
    report_path = project_root / "evaluation_results.md"
    report_path.write_text(report_md, encoding="utf-8")
    
    print(report_md)
    print(f"\nSaved evaluation report to: {report_path}")

if __name__ == "__main__":
    main()
