import pytest
import libcst as cst
from libcst.metadata import MetadataWrapper
from backend.modules.ast_analyzer import ImportCollector, UsageDetector, ASTAnalyzer

def test_import_collector_direct_and_from():
    code = (
        "import pandas as pd\n"
        "from numpy import array as arr\n"
        "from .relative import my_func\n"
    )
    tree = cst.parse_module(code)
    collector = ImportCollector()
    tree.visit(collector)
    assert collector.alias_map.get("pd") == "pandas"
    assert collector.alias_map.get("arr") == "numpy.array"
    assert collector.alias_map.get("my_func") == ".relative.my_func"

def test_usage_detector_direct_call():
    code = (
        "import pandas as pd\n"
        "def process():\n"
        "    df1 = pd.DataFrame()\n"
        "    df2 = pd.DataFrame()\n"
        "    return df1.append(df2)\n"
    )
    tree = cst.parse_module(code)
    collector = ImportCollector()
    tree.visit(collector)

    bc = [{"_library": "pandas", "old_api": "df.append(other)", "description": "append removed"}]
    detector = UsageDetector(collector.alias_map, bc, code.splitlines(), tree)
    wrapper = MetadataWrapper(tree)
    wrapper.visit(detector)

    assert len(detector.matches) == 1
    match = detector.matches[0]
    assert match["line_number"] == 5
    assert match["enclosing_function"] == "process"

def test_usage_detector_chained_call():
    code = (
        "import pandas as pd\n"
        "def load_and_append():\n"
        "    df2 = pd.DataFrame()\n"
        "    return pd.read_csv('data.csv').append(df2)\n"
    )
    tree = cst.parse_module(code)
    collector = ImportCollector()
    tree.visit(collector)

    bc = [{"_library": "pandas", "old_api": "df.append(other)", "description": "append removed"}]
    detector = UsageDetector(collector.alias_map, bc, code.splitlines(), tree)
    wrapper = MetadataWrapper(tree)
    wrapper.visit(detector)

    assert len(detector.matches) == 1
    match = detector.matches[0]
    assert match["line_number"] == 4
    assert match["detection_confidence"] == 0.95

def test_ast_analyzer_repo(sample_repo_dir):
    analyzer = ASTAnalyzer()
    enriched_deps = [{
        "name": "pandas",
        "has_breaking_change": True,
        "breaking_changes": [{
            "old_api": "df.append(other)",
            "description": "append removed",
            "old_version": "1.5.3",
            "new_version": "2.0.0"
        }]
    }]
    matches = analyzer.analyze_repo(sample_repo_dir, enriched_deps)
    assert len(matches) >= 1
    assert matches[0]["file_path"] == "main.py"
    assert matches[0]["line_number"] == 6
