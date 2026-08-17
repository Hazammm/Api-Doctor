import pytest
from backend.modules.dependency_scanner import DependencyScanner

def test_parse_requirements_txt():
    scanner = DependencyScanner()
    content = "pandas==1.5.3\nrequests>=2.28.0\n# a comment\n-e .\n"
    deps = scanner.parse_requirements_txt(content)
    assert len(deps) == 2
    assert deps[0]["name"] == "pandas"
    assert deps[0]["pinned_version"] == "1.5.3"
    assert deps[1]["name"] == "requests"
    assert deps[1]["specifier"] == ">=2.28.0"

def test_parse_pyproject_toml():
    scanner = DependencyScanner()
    content = '[project]\ndependencies = ["flask==2.3.0", "numpy>=1.24.0"]\n'
    deps = scanner.parse_pyproject_toml(content)
    assert len(deps) == 2
    assert deps[0]["name"] == "flask"
    assert deps[0]["pinned_version"] == "2.3.0"
    assert deps[1]["name"] == "numpy"

def test_parse_setup_cfg():
    scanner = DependencyScanner()
    content = '[options]\ninstall_requires =\n    django>=4.0.0\n    scikit-learn\n'
    deps = scanner.parse_setup_cfg(content)
    assert len(deps) == 2
    assert deps[0]["name"] == "django"
    assert deps[1]["name"] == "scikit-learn"

def test_parse_setup_py():
    scanner = DependencyScanner()
    content = 'from setuptools import setup\nsetup(name="pkg", install_requires=["sqlalchemy==1.4.0", "click"])\n'
    deps = scanner.parse_setup_py(content)
    assert len(deps) == 2
    assert deps[0]["name"] == "sqlalchemy"
    assert deps[0]["pinned_version"] == "1.4.0"
    assert deps[1]["name"] == "click"

def test_scan_directory(sample_repo_dir):
    scanner = DependencyScanner()
    deps = scanner.scan_directory(sample_repo_dir)
    dep_names = [d["name"] for d in deps]
    assert "pandas" in dep_names
    assert "requests" in dep_names
    assert "flask" in dep_names
    assert "django" in dep_names
    assert "sqlalchemy" in dep_names
