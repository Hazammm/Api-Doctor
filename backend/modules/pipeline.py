import os
import shutil
import tempfile
import logging
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sqlalchemy.orm import Session

from backend.models.scan import Scan
from backend.models.dependency import Dependency
from backend.models.breaking_change import BreakingChange
from backend.models.affected_location import AffectedLocation
from backend.models.patch import Patch
from backend.models.pipeline_log import PipelineLog
from backend.modules.dependency_scanner import DependencyScanner
from backend.modules.changelog_monitor import ChangelogMonitor
from backend.modules.ast_analyzer import ASTAnalyzer
from backend.modules.patch_generator import PatchGenerator

logger = logging.getLogger(__name__)


class PipelineOrchestrator:
    """Orchestrates the full scan pipeline: Modules 1 → 2 → 3 → 4.

    Each stage updates the Scan record and emits PipelineLog entries.
    Designed to run as a background task.
    """

    def __init__(self, db: Session, scan_id: str):
        self.db = db
        self.scan_id = scan_id
        self.scan: Optional[Scan] = None
        self.clone_dir: Optional[str] = None

    # ── Logging helpers ────────────────────────────────────────────

    def _log(self, stage: str, message: str, level: str = "info", metadata: dict = None):
        """Write a pipeline log entry to the database."""
        entry = PipelineLog(
            scan_id=self.scan_id,
            stage=stage,
            level=level,
            message=message,
            metadata_json=metadata,
        )
        self.db.add(entry)
        self.db.commit()
        getattr(logger, level, logger.info)("[%s] %s", stage, message)

    def _update_status(self, status: str, stage: str = None):
        """Update the scan status and current_stage."""
        self.scan.status = status
        if stage:
            self.scan.current_stage = stage
        self.db.commit()

    # ── Git clone ──────────────────────────────────────────────────

    def _clone_repo(self, repo_url: str) -> str:
        """Clone a GitHub repo to a temp directory. Returns the path."""
        clone_dir = tempfile.mkdtemp(prefix="apidoctor_")
        self._log("clone", f"Cloning {repo_url} into temp directory...")

        # Build a clean HTTPS clone URL
        clean_url = repo_url.rstrip("/")
        if not clean_url.endswith(".git"):
            clean_url += ".git"

        try:
            subprocess.run(
                ["git", "clone", "--depth", "1", clean_url, clone_dir],
                check=True,
                capture_output=True,
                text=True,
                timeout=120,
            )
            self._log("clone", f"Clone successful. Files in {clone_dir}")
        except subprocess.CalledProcessError as exc:
            self._log("clone", f"Git clone failed: {exc.stderr}", level="error")
            raise RuntimeError(f"Failed to clone repository: {exc.stderr}")
        except FileNotFoundError:
            self._log("clone", "Git is not installed or not on PATH", level="error")
            raise RuntimeError("Git is not installed")

        return clone_dir

    # ── Cleanup ────────────────────────────────────────────────────

    def _cleanup(self):
        """Remove the cloned repo temp directory."""
        if self.clone_dir and os.path.exists(self.clone_dir):
            try:
                shutil.rmtree(self.clone_dir, ignore_errors=True)
                self._log("cleanup", "Temp directory cleaned up.")
            except Exception:
                pass

    # ── Pipeline stages ────────────────────────────────────────────

    def _run_module_1(self, repo_dir: str):
        """Stage 1: Dependency Scanner."""
        self._update_status("scanning", "dependency_scanner")
        self._log("dependency_scanner", "Starting dependency scan...")

        scanner = DependencyScanner()
        deps = scanner.scan_directory(repo_dir)

        self._log("dependency_scanner", f"Found {len(deps)} dependencies.")

        # Persist to database
        for dep_data in deps:
            dep = Dependency(
                scan_id=self.scan_id,
                name=dep_data["name"],
                pinned_version=dep_data.get("pinned_version", ""),
                version_specifier=dep_data.get("specifier", ""),
                source_file=dep_data.get("source_file", "unknown"),
                source_line=dep_data.get("line_number"),
            )
            self.db.add(dep)

        self.scan.total_deps = len(deps)
        self.db.commit()

        self._log("dependency_scanner", f"Stage complete. {len(deps)} dependencies stored.")
        return deps

    def _run_module_2(self, deps):
        """Stage 2: Changelog Monitor."""
        self._update_status("monitoring", "changelog_monitor")
        self._log("changelog_monitor", "Checking PyPI for updates and breaking changes...")

        monitor = ChangelogMonitor()
        try:
            enriched = monitor.check_all(deps)
        finally:
            monitor.close()

        total_breaking = 0
        deps_from_db = self.db.query(Dependency).filter(Dependency.scan_id == self.scan_id).all()
        dep_by_name = {d.name: d for d in deps_from_db}

        for dep_data in enriched:
            db_dep = dep_by_name.get(dep_data["name"])
            if not db_dep:
                continue

            db_dep.latest_version = dep_data.get("latest_version")
            db_dep.has_update = dep_data.get("has_update", False)
            db_dep.has_breaking_change = dep_data.get("has_breaking_change", False)
            db_dep.pypi_url = dep_data.get("pypi_url")
            db_dep.repo_url = dep_data.get("repo_url")

            for bc_data in dep_data.get("breaking_changes", []):
                bc = BreakingChange(
                    dependency_id=db_dep.id,
                    change_type=bc_data.get("change_type", "unknown"),
                    description=bc_data.get("description", ""),
                    old_api=bc_data.get("old_api", ""),
                    new_api=bc_data.get("new_api"),
                    old_version=bc_data.get("old_version", ""),
                    new_version=bc_data.get("new_version", ""),
                    severity=bc_data.get("severity", "breaking"),
                    changelog_url=bc_data.get("changelog_url"),
                    changelog_excerpt=bc_data.get("changelog_excerpt"),
                    is_from_dataset=bc_data.get("is_from_dataset", False),
                )
                self.db.add(bc)
                total_breaking += 1

            if dep_data.get("has_update"):
                self._log(
                    "changelog_monitor",
                    f"  {dep_data['name']}: {dep_data.get('pinned_version','')} → {dep_data.get('latest_version','')} "
                    f"({'⚠ ' + str(len(dep_data.get('breaking_changes',[]))) + ' breaking' if dep_data.get('has_breaking_change') else '✓ no breaking changes'})",
                )

        self.scan.total_breaking = total_breaking
        self.db.commit()

        self._log("changelog_monitor", f"Stage complete. {total_breaking} breaking change(s) found.")
        return enriched

    def _run_module_3(self, repo_dir: str, enriched_deps):
        """Stage 3: AST Analyzer."""
        self._update_status("analyzing", "ast_analyzer")
        self._log("ast_analyzer", "Scanning Python files for affected code locations...")

        # Only pass deps that have breaking changes
        deps_with_breaks = [d for d in enriched_deps if d.get("has_breaking_change")]

        if not deps_with_breaks:
            self._log("ast_analyzer", "No breaking changes to analyze. Skipping.")
            return []

        analyzer = ASTAnalyzer()
        matches = analyzer.analyze_repo(repo_dir, deps_with_breaks)

        # Persist affected locations
        # We need to map breaking_change data back to DB BreakingChange IDs
        bc_records = self.db.query(BreakingChange).join(Dependency).filter(
            Dependency.scan_id == self.scan_id
        ).all()

        # Build a lookup: (old_api, description) → BreakingChange.id
        bc_lookup = {}
        for bc in bc_records:
            key = (bc.old_api, bc.description)
            bc_lookup[key] = bc.id

        total_locations = 0
        for match in matches:
            bc_data = match.get("breaking_change", {})
            key = (bc_data.get("old_api", ""), bc_data.get("description", ""))
            bc_id = bc_lookup.get(key)

            if not bc_id:
                # Try partial match
                for bk, bid in bc_lookup.items():
                    if bk[0] == bc_data.get("old_api", ""):
                        bc_id = bid
                        break

            if not bc_id:
                logger.warning("Could not find DB record for breaking change: %s", key)
                continue

            loc = AffectedLocation(
                breaking_change_id=bc_id,
                file_path=match["file_path"],
                line_number=match["line_number"],
                column_number=match.get("column_number"),
                code_snippet=match.get("code_snippet", ""),
                context_before=match.get("context_before"),
                context_after=match.get("context_after"),
                enclosing_function=match.get("enclosing_function"),
                enclosing_class=match.get("enclosing_class"),
                import_alias=match.get("import_alias"),
                detection_confidence=match.get("detection_confidence", 0.5),
                detection_method=match.get("detection_method", "unknown"),
            )
            self.db.add(loc)
            total_locations += 1

        self.scan.total_locations = total_locations
        self.db.commit()

        self._log("ast_analyzer", f"Stage complete. {total_locations} affected location(s) found.")
        return matches

    def _run_module_4(self):
        """Stage 4: Patch Generator."""
        self._update_status("patching", "patch_generator")
        self._log("patch_generator", "Generating code patches for affected locations...")

        generator = PatchGenerator()
        locations = self.db.query(AffectedLocation).join(BreakingChange).join(Dependency).filter(
            Dependency.scan_id == self.scan_id
        ).all()

        if not locations:
            self._log("patch_generator", "No affected locations to patch. Skipping.")
            return []

        total_patches = 0
        total_valid = 0

        for loc in locations:
            bc = self.db.query(BreakingChange).filter(BreakingChange.id == loc.breaking_change_id).first()
            if not bc:
                continue

            location_data = {
                "file_path": loc.file_path,
                "line_number": loc.line_number,
                "code_snippet": loc.code_snippet,
                "enclosing_function": loc.enclosing_function,
            }

            bc_data = {
                "old_api": bc.old_api,
                "new_api": bc.new_api,
                "description": bc.description,
                "old_version": bc.old_version,
                "new_version": bc.new_version,
            }

            patch_result = generator.generate_patch(location_data, bc_data)

            patch_rec = Patch(
                location_id=loc.id,
                original_code=patch_result["original_code"],
                patched_code=patch_result["patched_code"],
                explanation=patch_result["explanation"],
                confidence_score=patch_result["confidence_score"],
                syntax_valid=patch_result["syntax_valid"],
                status=patch_result["status"],
            )
            self.db.add(patch_rec)
            total_patches += 1
            if patch_result["syntax_valid"]:
                total_valid += 1

        self.scan.total_patches = total_patches
        self.scan.total_valid_patches = total_valid
        self.db.commit()

        self._log("patch_generator", f"Stage complete. {total_patches} patch(es) generated ({total_valid} valid syntax).")

    # ── Main run ───────────────────────────────────────────────────

    def run(self):
        """Execute the full pipeline: clone → Module 1 → 2 → 3 → 4."""
        self.scan = self.db.query(Scan).filter(Scan.id == self.scan_id).first()
        if not self.scan:
            logger.error("Scan %s not found", self.scan_id)
            return

        self.scan.started_at = datetime.now(timezone.utc)
        self.db.commit()

        try:
            # Clone the repository
            self.clone_dir = self._clone_repo(self.scan.repo_url)

            # Stage 1: Dependency Scanner
            deps = self._run_module_1(self.clone_dir)

            # Stage 2: Changelog Monitor
            enriched = self._run_module_2(deps)

            # Stage 3: AST Analyzer
            matches = self._run_module_3(self.clone_dir, enriched)

            # Stage 4: Patch Generator
            self._run_module_4()

            # Mark as complete
            self.scan.status = "complete"
            self.scan.current_stage = None
            self.scan.completed_at = datetime.now(timezone.utc)
            if self.scan.started_at:
                start_dt = self.scan.started_at.replace(tzinfo=None) if hasattr(self.scan.started_at, 'replace') and self.scan.started_at.tzinfo else self.scan.started_at
                end_dt = self.scan.completed_at.replace(tzinfo=None) if hasattr(self.scan.completed_at, 'replace') and self.scan.completed_at.tzinfo else self.scan.completed_at
                delta = end_dt - start_dt
                self.scan.duration_seconds = delta.total_seconds()

            self.db.commit()
            self._log("pipeline", "Pipeline complete! ✓")

        except Exception as exc:
            self.scan.status = "error"
            self.scan.error_message = str(exc)
            self.scan.completed_at = datetime.now(timezone.utc)
            self.db.commit()
            self._log("pipeline", f"Pipeline failed: {exc}", level="error")
            logger.exception("Pipeline error for scan %s", self.scan_id)

        finally:
            self._cleanup()

