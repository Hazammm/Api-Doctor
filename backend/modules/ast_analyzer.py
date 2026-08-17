import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Set, Tuple

import libcst as cst
from libcst.metadata import MetadataWrapper, PositionProvider

logger = logging.getLogger(__name__)


# ────────────────────────────────────────────────────────────────
# Import Visitor — tracks every import and builds an alias map
# ────────────────────────────────────────────────────────────────

class ImportCollector(cst.CSTVisitor):
    """Walk a module and record all imports + aliases.

    After visiting, self.alias_map contains entries like:
        'pd'       → 'pandas'
        'DataFrame'→ 'pandas.DataFrame'
        'np'       → 'numpy'
    """

    def __init__(self):
        self.alias_map: Dict[str, str] = {}       # alias → fully qualified name
        self.direct_imports: Set[str] = set()      # 'import pandas'
        self.from_imports: Dict[str, str] = {}     # local name → module.name

    def visit_ImportFrom(self, node: cst.ImportFrom) -> None:
        """Handle `from X import Y [as Z]`, including relative imports."""
        if isinstance(node.names, cst.ImportStar):
            return

        relative_prefix = ""
        if node.relative:
            relative_prefix = "." * len(node.relative)

        module_name = ""
        if node.module:
            module_name = self._dotted_name(node.module)

        full_module = relative_prefix + module_name

        for alias in node.names:
            imported_name = alias.name.value if isinstance(alias.name, cst.Name) else ""
            local_name = imported_name
            if alias.asname and isinstance(alias.asname, cst.AsName):
                asname_node = alias.asname.name
                if isinstance(asname_node, cst.Name):
                    local_name = asname_node.value

            fqn = f"{full_module}.{imported_name}" if full_module else imported_name
            self.alias_map[local_name] = fqn
            self.from_imports[local_name] = fqn

    def visit_Import(self, node: cst.Import) -> None:
        """Handle `import X [as Y]`."""
        if isinstance(node.names, cst.ImportStar):
            return
        for alias in node.names:
            fqn = self._dotted_name(alias.name)
            local_name = fqn
            if alias.asname and isinstance(alias.asname, cst.AsName):
                asname_node = alias.asname.name
                if isinstance(asname_node, cst.Name):
                    local_name = asname_node.value

            self.alias_map[local_name] = fqn
            self.direct_imports.add(fqn)

    @staticmethod
    def _dotted_name(node) -> str:
        if isinstance(node, cst.Name):
            return node.value
        if isinstance(node, cst.Attribute):
            parts = []
            current = node
            while isinstance(current, cst.Attribute):
                parts.append(current.attr.value)
                current = current.value
            if isinstance(current, cst.Name):
                parts.append(current.value)
            return ".".join(reversed(parts))
        return ""


# ────────────────────────────────────────────────────────────────
# Usage Detector — finds call-sites matching broken APIs
# ────────────────────────────────────────────────────────────────

class UsageDetector(cst.CSTVisitor):
    """Detect usages of specific APIs in a parsed module.

    Given a list of breaking changes (with old_api patterns),
    this visitor finds matching call-sites and attribute accesses.
    """

    METADATA_DEPENDENCIES = (PositionProvider,)

    def __init__(
        self,
        alias_map: Dict[str, str],
        breaking_changes: List[Dict[str, Any]],
        source_lines: List[str],
        module: cst.Module,
    ):
        self.alias_map = alias_map
        self.breaking_changes = breaking_changes
        self.source_lines = source_lines
        self._module = module
        self.matches: List[Dict[str, Any]] = []

        # Pre-compute what we're looking for
        self._targets = self._build_targets()

        # Track current enclosing scope
        self._current_function: Optional[str] = None
        self._current_class: Optional[str] = None

    def _build_targets(self) -> List[Dict[str, Any]]:
        """Build search targets from breaking changes.

        For each breaking change, extract the method/function/attribute
        being called so we know what patterns to look for in the AST.
        """
        targets = []
        for bc in self.breaking_changes:
            old_api = bc.get("old_api", "")
            # Parse patterns like 'df.append(...)', 'DataFrame.ix[...]'
            # Extract the attribute/method name
            parts = old_api.replace("(", " ").replace("[", " ").replace(")", "").replace("]", "").split(".")
            if len(parts) >= 2:
                attr_name = parts[-1].split()[0].strip()
            elif len(parts) == 1:
                attr_name = parts[0].split("(")[0].split("[")[0].strip()
            else:
                continue

            # Determine the library this belongs to
            lib_name = bc.get("_library", "")

            targets.append({
                "attr_name": attr_name,
                "library": lib_name,
                "breaking_change": bc,
            })
        return targets

    def visit_ClassDef(self, node: cst.ClassDef) -> None:
        self._current_class = node.name.value

    def leave_ClassDef(self, node: cst.ClassDef) -> None:
        self._current_class = None

    def visit_FunctionDef(self, node: cst.FunctionDef) -> None:
        self._current_function = node.name.value

    def leave_FunctionDef(self, node: cst.FunctionDef) -> None:
        self._current_function = None

    def visit_Call(self, node: cst.Call) -> None:
        """Check if a function/method call matches a broken API."""
        self._check_node(node.func, node)

    def visit_Subscript(self, node: cst.Subscript) -> None:
        """Check subscript accesses like df.ix[...]."""
        self._check_node(node.value, node)

    def _check_node(self, access_node, full_node) -> None:
        """Check if a node matches any of our target patterns."""
        if isinstance(access_node, cst.Attribute):
            attr_name = access_node.attr.value
            obj_name = self._resolve_name(access_node.value)
        elif isinstance(access_node, cst.Name):
            attr_name = access_node.value
            obj_name = ""
        else:
            return

        for target in self._targets:
            if attr_name != target["attr_name"]:
                continue

            # Check if the object belongs to the target library
            confidence, method = self._compute_confidence(obj_name, target["library"])
            if confidence < 0.3:
                continue

            # Get position
            pos = self._get_position(full_node)
            if pos is None:
                continue

            line_num, col = pos
            context_before, context_after = self._get_context(line_num)

            self.matches.append({
                "breaking_change": target["breaking_change"],
                "file_path": "",  # Filled in by the caller
                "line_number": line_num,
                "column_number": col,
                "code_snippet": self.source_lines[line_num - 1].rstrip() if line_num <= len(self.source_lines) else "",
                "context_before": json.dumps(context_before),
                "context_after": json.dumps(context_after),
                "enclosing_function": self._current_function,
                "enclosing_class": self._current_class,
                "import_alias": obj_name if obj_name in self.alias_map else None,
                "detection_confidence": confidence,
                "detection_method": method,
            })

    def _resolve_name(self, node) -> str:
        """Resolve a node to its local name string, unwrapping call-chains and subscripts."""
        if isinstance(node, cst.Name):
            return node.value
        if isinstance(node, cst.Attribute):
            return f"{self._resolve_name(node.value)}.{node.attr.value}"
        if isinstance(node, cst.Call):
            return self._resolve_name(node.func)
        if isinstance(node, cst.Subscript):
            return self._resolve_name(node.value)
        return ""

    def _compute_confidence(self, obj_name: str, library: str) -> Tuple[float, str]:
        """Compute confidence that this usage belongs to the target library.

        Returns (confidence_score, detection_method).
        """
        if not library:
            return 0.5, "unknown_library"

        # Check direct alias match: e.g., obj_name='pd' or 'pd.read_csv' → alias_map['pd']='pandas'
        base_obj = obj_name.split(".")[0] if obj_name else ""
        resolved = self.alias_map.get(obj_name, "") or self.alias_map.get(base_obj, "")
        if resolved and (resolved.startswith(library) or resolved == library):
            return 0.95, "alias_match"

        # Check if the object name is the library name directly
        if obj_name.lower() == library.lower() or base_obj.lower() == library.lower():
            return 0.95, "direct_match"

        # Check common aliases
        common_aliases = {
            "pandas": ["pd"],
            "numpy": ["np"],
            "matplotlib.pyplot": ["plt"],
            "tensorflow": ["tf"],
        }
        if library in common_aliases and obj_name in common_aliases[library]:
            return 0.9, "common_alias_match"

        # If the object was imported from the library
        for alias, fqn in self.alias_map.items():
            if fqn.startswith(library) and obj_name.startswith(alias):
                return 0.85, "indirect_match"

        # Weak match — the attribute name matches but we can't confirm the library
        return 0.4, "name_only_match"

    def _get_position(self, node) -> Optional[Tuple[int, int]]:
        """Get (line, column) from a CST node's position via metadata."""
        # Use libcst's PositionProvider metadata (set via MetadataWrapper)
        try:
            pos = self.get_metadata(PositionProvider, node)
            return (pos.start.line, pos.start.column)
        except (KeyError, AttributeError):
            pass

        # Fallback: search for the code snippet in source lines
        try:
            node_code = self._node_to_code(node)
            if node_code:
                search_str = node_code[:30]
                for i, line in enumerate(self.source_lines):
                    if search_str in line:
                        return (i + 1, line.index(search_str))
        except (ValueError, Exception):
            pass
        return None

    def _node_to_code(self, node) -> str:
        """Convert a CST node back to source code using the original module."""
        try:
            return self._module.code_for_node(node)
        except Exception:
            return ""

    def _get_context(self, line_num: int, window: int = 5) -> Tuple[List[str], List[str]]:
        """Get surrounding context lines."""
        start = max(0, line_num - 1 - window)
        end = min(len(self.source_lines), line_num + window)
        before = [l.rstrip() for l in self.source_lines[start:line_num - 1]]
        after = [l.rstrip() for l in self.source_lines[line_num:end]]
        return before, after


# ────────────────────────────────────────────────────────────────
# AST Analyzer — main class that orchestrates the analysis
# ────────────────────────────────────────────────────────────────

class ASTAnalyzer:
    """Module 3: AST Analyzer.

    Given a repository directory and a list of breaking changes,
    scans all .py files for usages of broken APIs using libcst.
    """

    SKIP_DIRS = {
        ".git", ".venv", "venv", "__pycache__", "node_modules",
        ".tox", ".eggs", "dist", "build", ".mypy_cache",
    }

    def __init__(self):
        pass

    def find_python_files(self, repo_dir: str) -> List[Path]:
        """Recursively find all .py files, skipping common non-source dirs."""
        py_files = []
        root = Path(repo_dir)
        for path in root.rglob("*.py"):
            # Skip files in excluded directories
            if any(part in self.SKIP_DIRS for part in path.parts):
                continue
            py_files.append(path)
        return sorted(py_files)

    def analyze_file(
        self,
        file_path: Path,
        breaking_changes: List[Dict[str, Any]],
        repo_dir: str,
    ) -> List[Dict[str, Any]]:
        """Analyze a single Python file for usages of broken APIs.

        Returns a list of affected location dicts.
        """
        try:
            source = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as exc:
            logger.warning("Could not read %s: %s", file_path, exc)
            return []

        source_lines = source.splitlines()
        if not source_lines:
            return []

        # Parse with libcst
        try:
            tree = cst.parse_module(source)
        except cst.ParserSyntaxError as exc:
            logger.debug("Syntax error in %s: %s", file_path, exc)
            return []

        # Step 1: Collect imports
        import_collector = ImportCollector()
        tree.visit(import_collector)

        # Check if any import is relevant to our breaking changes
        relevant_libs = {bc.get("_library", "") for bc in breaking_changes}
        has_relevant_import = False
        for alias, fqn in import_collector.alias_map.items():
            for lib in relevant_libs:
                if lib and fqn.startswith(lib):
                    has_relevant_import = True
                    break
            if has_relevant_import:
                break

        if not has_relevant_import and relevant_libs - {""}:
            return []

        # Step 2: Detect usages (use MetadataWrapper for position tracking)
        try:
            wrapper = MetadataWrapper(tree)
            detector = UsageDetector(import_collector.alias_map, breaking_changes, source_lines, tree)
            wrapper.visit(detector)
        except Exception as exc:
            logger.debug("Metadata wrapper failed for %s: %s, falling back", file_path, exc)
            detector = UsageDetector(import_collector.alias_map, breaking_changes, source_lines, tree)
            tree.visit(detector)

        # Fill in file paths (relative to repo)
        rel_path = str(file_path.relative_to(repo_dir)).replace("\\", "/")
        for match in detector.matches:
            match["file_path"] = rel_path
            match["import_alias"] = match.get("import_alias")

        return detector.matches

    def analyze_repo(
        self,
        repo_dir: str,
        breaking_changes_by_dep: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Analyze an entire repository for broken API usages.

        Args:
            repo_dir: Path to the cloned repository.
            breaking_changes_by_dep: List of dependency dicts, each with
                a 'breaking_changes' list and 'name' field.

        Returns:
            Flat list of all affected location dicts.
        """
        # Flatten breaking changes and tag each with its library name
        all_breaking = []
        for dep in breaking_changes_by_dep:
            lib_name = dep["name"]
            for bc in dep.get("breaking_changes", []):
                tagged_bc = {**bc, "_library": lib_name}
                all_breaking.append(tagged_bc)

        if not all_breaking:
            logger.info("No breaking changes to look for — skipping AST analysis.")
            return []

        py_files = self.find_python_files(repo_dir)
        logger.info("Found %d Python files to analyze.", len(py_files))

        all_matches = []
        for py_file in py_files:
            matches = self.analyze_file(py_file, all_breaking, repo_dir)
            if matches:
                logger.info(
                    "  %s: %d match(es)",
                    py_file.relative_to(repo_dir),
                    len(matches),
                )
                all_matches.extend(matches)

        logger.info("Total affected locations found: %d", len(all_matches))
        return all_matches
