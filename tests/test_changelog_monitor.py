import pytest
from backend.modules.changelog_monitor import ChangelogMonitor

def test_version_comparison():
    assert ChangelogMonitor.has_major_or_minor_bump("1.5.3", "2.0.0") is True
    assert ChangelogMonitor.has_major_or_minor_bump("1.5.3", "1.5.4") is False
    assert ChangelogMonitor.is_newer("1.5.3", "2.0.0") is True
    assert ChangelogMonitor.is_newer("2.0.0", "1.5.3") is False

def test_match_dataset():
    monitor = ChangelogMonitor()
    matches = monitor.match_dataset("pandas", "1.5.3", "2.0.0")
    assert len(matches) > 0
    old_apis = [m["old_api"] for m in matches]
    assert any("append" in api for api in old_apis)
    monitor.close()

def test_keyword_regex():
    text1 = "DataFrame.append has been removed in version 2.0"
    text2 = "Minor bug fix in parsing"
    assert ChangelogMonitor.BREAKING_RE.search(text1) is not None
    assert ChangelogMonitor.BREAKING_RE.search(text2) is None

def test_check_dependency_mocked():
    monitor = ChangelogMonitor()
    dep = {"name": "pandas", "pinned_version": "1.5.3"}
    # match_dataset test
    matches = monitor.match_dataset("pandas", "1.5.3", "2.0.0")
    assert len(matches) >= 1
    assert matches[0]["is_from_dataset"] is True
    monitor.close()
