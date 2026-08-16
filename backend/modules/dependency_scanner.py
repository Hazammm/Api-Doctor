import os
import re
import tomllib
from pathlib import Path
from typing import Dict, List, Any

class DependencyScanner:
    """Module 1: Dependency Scanner.
    Parses Python dependency configuration files (requirements.txt, pyproject.toml).
    """

    @staticmethod
    def parse_requirements_txt(content: str) -> List[Dict[str, Any]]:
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
                    "source_file": "requirements.txt",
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

        # Deduplicate dependencies by name (prefer requirements.txt)
        seen = set()
        deduped = []
        for dep in all_deps:
            if dep["name"] not in seen:
                seen.add(dep["name"])
                deduped.append(dep)

        return deduped
