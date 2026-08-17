import os
import re
import ast
import configparser
import tomllib
from pathlib import Path
from typing import Dict, List, Any

class DependencyScanner:
    """Module 1: Dependency Scanner.
    Parses Python dependency configuration files (requirements.txt, pyproject.toml, setup.cfg, setup.py).
    """

    @staticmethod
    def parse_requirements_txt(content: str, filename: str = "requirements.txt") -> List[Dict[str, Any]]:
        """Parse a requirements.txt file content line-by-line."""
        dependencies = []
        lines = content.splitlines()
        for idx, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith("#") or line.startswith("-"):
                continue

            # Basic PEP 508 parsing (package==version, package>=version, etc.)
            match = re.match(r"^([a-zA-Z0-9_\-\.]+)\s*([<>=!~^]+.*)?$", line)
            if match:
                pkg_name = match.group(1).lower()
                specifier = match.group(2).strip() if match.group(2) else ""
                pinned_version = re.sub(r"^[=~>]+", "", specifier).strip() if specifier else ""

                dependencies.append({
                    "name": pkg_name,
                    "pinned_version": pinned_version,
                    "specifier": specifier,
                    "source_file": filename,
                    "line_number": idx
                })
        return dependencies

    @staticmethod
    def parse_pyproject_toml(content: str) -> List[Dict[str, Any]]:
        """Parse a pyproject.toml file content using standard tomllib."""
        dependencies = []
        try:
            data = tomllib.loads(content)
            # PEP 621 dependencies
            deps = data.get("project", {}).get("dependencies", [])
            for idx, dep in enumerate(deps, 1):
                match = re.match(r"^([a-zA-Z0-9_\-\.]+)\s*([<>=!~^]+.*)?$", dep)
                if match:
                    pkg_name = match.group(1).lower()
                    specifier = match.group(2).strip() if match.group(2) else ""
                    pinned_version = re.sub(r"^[=~>]+", "", specifier).strip() if specifier else ""
                    dependencies.append({
                        "name": pkg_name,
                        "pinned_version": pinned_version,
                        "specifier": specifier,
                        "source_file": "pyproject.toml",
                        "line_number": idx
                    })
        except Exception:
            pass
        return dependencies

    @staticmethod
    def parse_setup_cfg(content: str) -> List[Dict[str, Any]]:
        """Parse a setup.cfg file for install_requires in [options]."""
        dependencies = []
        try:
            config = configparser.ConfigParser()
            config.read_string(content)
            if config.has_option("options", "install_requires"):
                req_lines = config.get("options", "install_requires").strip().splitlines()
                for idx, line in enumerate(req_lines, 1):
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    match = re.match(r"^([a-zA-Z0-9_\-\.]+)\s*([<>=!~^]+.*)?$", line)
                    if match:
                        pkg_name = match.group(1).lower()
                        specifier = match.group(2).strip() if match.group(2) else ""
                        pinned_version = re.sub(r"^[=~>]+", "", specifier).strip() if specifier else ""
                        dependencies.append({
                            "name": pkg_name,
                            "pinned_version": pinned_version,
                            "specifier": specifier,
                            "source_file": "setup.cfg",
                            "line_number": idx
                        })
        except Exception:
            pass
        return dependencies

    @staticmethod
    def parse_setup_py(content: str) -> List[Dict[str, Any]]:
        """Parse setup.py using AST to statically extract install_requires list."""
        dependencies = []
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    # Check for setup(...) call
                    for keyword in node.keywords:
                        if keyword.arg == "install_requires":
                            if isinstance(keyword.value, ast.List):
                                for idx, elt in enumerate(keyword.value.elts, 1):
                                    if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                                        match = re.match(r"^([a-zA-Z0-9_\-\.]+)\s*([<>=!~^]+.*)?$", elt.value.strip())
                                        if match:
                                            pkg_name = match.group(1).lower()
                                            specifier = match.group(2).strip() if match.group(2) else ""
                                            pinned_version = re.sub(r"^[=~>]+", "", specifier).strip() if specifier else ""
                                            dependencies.append({
                                                "name": pkg_name,
                                                "pinned_version": pinned_version,
                                                "specifier": specifier,
                                                "source_file": "setup.py",
                                                "line_number": getattr(elt, "lineno", idx)
                                            })
        except Exception:
            pass
        return dependencies

    def scan_directory(self, target_dir: str) -> List[Dict[str, Any]]:
        """Scan a repository directory for dependency files."""
        dir_path = Path(target_dir)
        all_deps = []

        req_file = dir_path / "requirements.txt"
        if req_file.exists():
            all_deps.extend(self.parse_requirements_txt(req_file.read_text(encoding="utf-8", errors="ignore")))

        toml_file = dir_path / "pyproject.toml"
        if toml_file.exists():
            all_deps.extend(self.parse_pyproject_toml(toml_file.read_text(encoding="utf-8", errors="ignore")))

        cfg_file = dir_path / "setup.cfg"
        if cfg_file.exists():
            all_deps.extend(self.parse_setup_cfg(cfg_file.read_text(encoding="utf-8", errors="ignore")))

        setup_file = dir_path / "setup.py"
        if setup_file.exists():
            all_deps.extend(self.parse_setup_py(setup_file.read_text(encoding="utf-8", errors="ignore")))

        # Deduplicate dependencies by name (prefer requirements.txt > pyproject.toml > setup.cfg > setup.py)
        seen = set()
        deduped = []
        for dep in all_deps:
            if dep["name"] not in seen:
                seen.add(dep["name"])
                deduped.append(dep)

        return deduped

