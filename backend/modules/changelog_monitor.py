import json
import os
import re
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from packaging.version import Version, InvalidVersion
import httpx

logger = logging.getLogger(__name__)

# Resolve project root (two levels up from this file: modules/ → backend/ → project root)
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
_DEFAULT_DATASET_PATH = str(_PROJECT_ROOT / "dataset" / "breaking_changes.json")

# Known breaking changes dataset — loaded once and used for matching
_DATASET_CACHE: Optional[List[Dict]] = None


def _load_dataset(dataset_path: str = _DEFAULT_DATASET_PATH) -> List[Dict]:
    """Load the curated breaking changes dataset."""
    global _DATASET_CACHE
    if _DATASET_CACHE is not None:
        return _DATASET_CACHE
    try:
        with open(dataset_path, "r", encoding="utf-8") as f:
            _DATASET_CACHE = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        _DATASET_CACHE = []
    return _DATASET_CACHE


class ChangelogMonitor:
    """Module 2: Changelog Monitor.

    For each dependency, checks PyPI for updates and identifies
    breaking changes by cross-referencing the curated dataset
    and parsing changelog keywords.
    """

    PYPI_BASE = "https://pypi.org/pypi"
    BREAKING_KEYWORDS = [
        "removed", "breaking", "backward incompatible", "backwards incompatible",
        "deprecated and removed", "no longer supported", "has been removed",
        "was removed", "dropped support", "renamed to", "replaced by",
        "signature changed", "parameter removed", "moved to", "use .* instead",
    ]
    BREAKING_RE = re.compile(
        "|".join(BREAKING_KEYWORDS), re.IGNORECASE
    )

    def __init__(self, dataset_path: str = _DEFAULT_DATASET_PATH):
        self.dataset = _load_dataset(dataset_path)
        self._client = httpx.Client(timeout=15.0, follow_redirects=True)

    def close(self):
        self._client.close()

    # ── PyPI queries ───────────────────────────────────────────────

    def get_pypi_info(self, package_name: str) -> Optional[Dict[str, Any]]:
        """Fetch package metadata from the PyPI JSON API."""
        url = f"{self.PYPI_BASE}/{package_name}/json"
        try:
            resp = self._client.get(url)
            if resp.status_code == 200:
                return resp.json()
            logger.warning("PyPI returned %s for %s", resp.status_code, package_name)
        except httpx.HTTPError as exc:
            logger.error("PyPI request failed for %s: %s", package_name, exc)
        return None

    def get_latest_version(self, pypi_data: Dict) -> Optional[str]:
        """Extract the latest stable version string from PyPI data."""
        return pypi_data.get("info", {}).get("version")

    def get_repo_url(self, pypi_data: Dict) -> Optional[str]:
        """Try to extract the source repository URL from PyPI metadata."""
        info = pypi_data.get("info", {})
        urls = info.get("project_urls") or {}
        for key in ("Source", "Repository", "Homepage", "Source Code", "GitHub"):
            if key in urls and "github.com" in urls[key]:
                return urls[key]
        home = info.get("home_page", "")
        if home and "github.com" in home:
            return home
        return None

    # ── Version comparison ─────────────────────────────────────────

    @staticmethod
    def has_major_or_minor_bump(pinned: str, latest: str) -> bool:
        """Return True if there is a major or minor version bump."""
        try:
            v_old = Version(pinned)
            v_new = Version(latest)
            return v_new > v_old and (v_new.major > v_old.major or v_new.minor > v_old.minor)
        except InvalidVersion:
            return False

    @staticmethod
    def is_newer(pinned: str, latest: str) -> bool:
        """Return True if latest is strictly newer than pinned."""
        try:
            return Version(latest) > Version(pinned)
        except InvalidVersion:
            return False

    # ── Breaking-change detection ──────────────────────────────────

    def match_dataset(self, package_name: str, pinned_version: str, latest_version: str) -> List[Dict[str, Any]]:
        """Find matching breaking changes from the curated dataset.

        A dataset entry matches if:
          - library name matches
          - the old_version is >= pinned_version
          - the new_version is <= latest_version
        This captures all breaking changes in the upgrade window.
        """
        matches = []
        for entry in self.dataset:
            if entry["library"].lower() != package_name.lower():
                continue
            try:
                entry_old = Version(entry["old_version"])
                entry_new = Version(entry["new_version"])
                v_pinned = Version(pinned_version)
                v_latest = Version(latest_version)
            except InvalidVersion:
                continue

            # The breaking change window [entry_old→entry_new] must overlap
            # with the upgrade window [pinned→latest].
            if entry_new > v_pinned and entry_old < v_latest:
                matches.append({
                    "change_type": entry.get("change_type", "unknown"),
                    "description": entry["description"],
                    "old_api": entry["old_api"],
                    "new_api": entry.get("new_api", ""),
                    "old_version": entry["old_version"],
                    "new_version": entry["new_version"],
                    "severity": "breaking",
                    "changelog_url": entry.get("source_url", ""),
                    "is_from_dataset": True,
                    "sample_code": entry.get("sample_code", ""),
                    "correct_fix": entry.get("correct_fix", ""),
                })
        return matches

    def fetch_github_changelog(self, repo_url: str) -> str:
        """Attempt to fetch release notes or CHANGELOG content from GitHub."""
        if not repo_url or "github.com" not in repo_url:
            return ""
        
        # Parse owner and repo name
        match = re.search(r"github\.com/([^/]+)/([^/.]+)", repo_url)
        if not match:
            return ""
        owner, repo = match.group(1), match.group(2)

        # 1. Try GitHub Releases API
        releases_url = f"https://api.github.com/repos/{owner}/{repo}/releases"
        try:
            resp = self._client.get(releases_url, headers={"User-Agent": "APIDoctor"})
            if resp.status_code == 200:
                releases_data = resp.json()
                body_parts = []
                for rel in releases_data:
                    tag = rel.get("tag_name", "")
                    body = rel.get("body", "")
                    if body:
                        body_parts.append(f"Release {tag}:\n{body}")
                if body_parts:
                    return "\n\n".join(body_parts)
        except Exception:
            pass

        # 2. Fallback: try raw CHANGELOG.md / CHANGES.rst
        for branch in ["main", "master"]:
            for filename in ["CHANGELOG.md", "CHANGES.md", "CHANGELOG.rst", "CHANGES.rst"]:
                raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{filename}"
                try:
                    resp = self._client.get(raw_url)
                    if resp.status_code == 200 and resp.text:
                        return resp.text
                except Exception:
                    pass
        return ""

    def detect_from_changelog(self, pypi_data: Dict, pinned_version: str) -> List[Dict[str, Any]]:
        """Parse PyPI release notes and GitHub changelogs for breaking-change keywords.

        This is a heuristic fallback when the curated dataset has no match.
        """
        latest = self.get_latest_version(pypi_data)
        if not latest:
            return []

        detected = []

        # Try fetching real GitHub changelog/releases first
        repo_url = self.get_repo_url(pypi_data)
        changelog_text = self.fetch_github_changelog(repo_url) if repo_url else ""

        if changelog_text:
            lines = changelog_text.splitlines()
            matched_lines = []
            for line in lines:
                if self.BREAKING_RE.search(line):
                    matched_lines.append(line.strip())
            if matched_lines:
                desc = "Keywords matched in changelog:\n" + "\n".join(matched_lines[:5])
                detected.append({
                    "change_type": "behavior_changed",
                    "description": desc,
                    "old_api": "unknown",
                    "new_api": "unknown",
                    "old_version": pinned_version,
                    "new_version": latest,
                    "severity": "breaking",
                    "changelog_url": repo_url or pypi_data.get("info", {}).get("package_url", ""),
                    "is_from_dataset": False,
                })
                return detected

        # Fallback: scan global PyPI package description for keywords
        description = pypi_data.get("info", {}).get("description", "")
        if description and self.BREAKING_RE.search(description):
            detected.append({
                "change_type": "unknown",
                "description": "Possible breaking changes detected in package description (keywords matched).",
                "old_api": "unknown",
                "new_api": "unknown",
                "old_version": pinned_version,
                "new_version": latest,
                "severity": "breaking",
                "changelog_url": pypi_data.get("info", {}).get("package_url", ""),
                "is_from_dataset": False,
            })

        return detected

    # ── Main entry point ───────────────────────────────────────────

    def check_dependency(self, dep: Dict[str, Any]) -> Dict[str, Any]:
        """Check a single dependency for updates and breaking changes.

        Args:
            dep: Dict with at minimum 'name' and 'pinned_version'.

        Returns:
            Enriched dict with latest_version, has_update, has_breaking_change,
            and a list of breaking_changes.
        """
        name = dep["name"]
        pinned = dep.get("pinned_version", "")
        result = {
            **dep,
            "latest_version": None,
            "has_update": False,
            "has_breaking_change": False,
            "pypi_url": f"https://pypi.org/project/{name}/",
            "repo_url": None,
            "breaking_changes": [],
        }

        if not pinned:
            logger.info("No pinned version for %s — skipping update check", name)
            return result

        pypi_data = self.get_pypi_info(name)
        if not pypi_data:
            return result

        latest = self.get_latest_version(pypi_data)
        if not latest:
            return result

        result["latest_version"] = latest
        result["repo_url"] = self.get_repo_url(pypi_data)
        result["has_update"] = self.is_newer(pinned, latest)

        if not result["has_update"]:
            return result

        # 1. Match against curated dataset (high confidence)
        dataset_matches = self.match_dataset(name, pinned, latest)

        # 2. Heuristic detection from changelog keywords (low confidence)
        changelog_matches = self.detect_from_changelog(pypi_data, pinned) if not dataset_matches else []

        all_breaks = dataset_matches + changelog_matches
        result["breaking_changes"] = all_breaks
        result["has_breaking_change"] = len(all_breaks) > 0

        return result

    def check_all(self, dependencies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check all dependencies and return enriched results."""
        results = []
        for dep in dependencies:
            logger.info("Checking %s...", dep["name"])
            result = self.check_dependency(dep)
            results.append(result)
        return results
