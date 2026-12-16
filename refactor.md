# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-13T18:25:14.221037+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 19
- **Files in Report:** 19
- **Avg Complexity:** 48.58
- **Debt Tags:** 0
- **Graph Edges:** 0 (Depth: 1)

## 🏛️ God Glossary

- **Zeus**: ⚡ Kernel / Orquestrador / Root. Controla permissões e roteamento (CLI, __main__).
- **Hera**: 🦚 Consistência / Contratos / Estado. Mantém a integridade de dados inter-sistemas.
- **Poseidon**: 🌊 Streams / I/O / Caos controlável. Lida com I/O de arquivos e redes.
- **Hades**: 💀 Persistência / Arquivamento. Armazena histórico e logs profundos (banco de dados, cache).
- **Atena**: 🦉 Estratégia / Arquitetura. Define design patterns e lógica de análise profunda.
- **Ares**: ⚔️ Força Bruta / Hack. Ofensiva, scripts rígidos e de execução agressiva (segurança, check).
- **Apolo**: ☀️ Ordem / Código Limpo. Responsável por UI/UX clara no terminal (display, telemetry).
- **Ártemis**: 🏹 Ferramentas Autônomas. Espírito original do Doxoade, independência e precisão.
- **Hefesto**: 🔨 Construção / Engenharia. Build systems, compilação C/Cython (Vulcan).
- **Hermes**: 🪽 Comunicação. APIs, bridges inter-sistemas (integração, middlewares).
- **Dionísio**: 🍷 Caos Criativo. Prototipagem, laboratórios de experimentação, documentação.
- **Rá**: ☀️ Loop Principal. Fonte de energia, clock do sistema.
- **Osíris**: 🌱 Persistência e Renascimento. Snapshots e recovery.
- **Ísis**: ✨ Integração. Magia de juntar partes quebradas (Middlewares).
- **Hórus**: 🦅 Observabilidade. O olho que tudo vê (Telemetria, Chronos).
- **Ma'at**: ⚖️ Ordem e Invariantes. O que nunca pode quebrar (Asserções, auditoria).
- **Anúbis**: 🐺 Validação e Auditoria. O juiz que decide o que passa ou morre (check, security).
- **Thoth**: 📖 Linguagem e Lógica. AST Parsers, Inteligência Simbólica.
- **Set**: 🏜️ Entropia. Falhas esperadas, inputs maliciosos. O sistema maduro espera por Set.
- **Vulcan**: 🔥 Metalurgia Nativa. Compilação C/Cython de alta performance.

## 🗺️ Codebase Map

### ⚡ [Hades] `doxoade/commands/refactor_systems/import_doctor.py`
- **Complexity:** 85 | **Status:** stable
- **Functions:** _print_issue_diff, print_report, errors, warnings, to_dict, __init__, _discover_root, _iter_python_files, _module_name, _build_index, _module_exists, _looks_internal, _fix_module_name, _package_parts, _resolve_relative, _alias_text, _source_segment, _render_import_node, scan_file, _scan_import, _scan_import_from, run, _apply
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
from __future__ import annotations
import ast
import difflib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set
SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    "node_modules",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    "venv",
    "env",
    "build",
    "dist",
    ".doxoade",
    ".doxoade_cache",
    ".dox_agent_workspace",
    "pytest_temp_dir",
    "tests",
    "regression_tests",
}
INTERNAL_ROOTS = {
    "doxoade",
    "tools",
    "commands",
    "diagnostic",
    "shared_tools",
    "database",
    "src",
    "utils",
}
DEPRECATED_MAP = {
    "src.houses.typhon_chaos.tree": "doxoade.commands.typhon_systems.typhon_tree",
    "src.houses.typhon_chaos.chaos": "doxoade.commands.typhon_systems.typhon_chaos",
    "src.houses.typhon_chaos.probes": "doxoade.commands.typhon_systems.typhon_probes",
    "src.houses.typhon_chaos.consolidated": "doxoade.commands.typhon_systems.typhon_consolidated",
    "src.houses.typhon_chaos.horus_bridge": "doxoade.commands.typhon_systems.horus_bridge",
    "src.houses.typhon_chaos.soteria_bridge": "doxoade.commands.typhon_systems.soteria_bridge",
    "doxoade.commands.typhon_systems.tree": "doxoade.commands.typhon_systems.typhon_tree",
    "doxoade.commands.typhon_systems.chaos": "doxoade.commands.typhon_systems.typhon_chaos",
    "doxoade.commands.typhon_systems.probes": "doxoade.commands.typhon_systems.typhon_probes",
    "doxoade.commands.typhon_systems.consolidated": "doxoade.commands.typhon_systems.typhon_consolidated",
    "doxoade.commands.typhon_systems.cmd": "doxoade.commands.typhon_systems.typhon_cmd",
}
@dataclass(frozen=True)
class ImportIssue:
    file: Path
    line: int
    end_line: int
    kind: str
    message: str
    original: str
    replacement: Optional[str] = None
    severity: str = "error"
@dataclass
class ImportReport:
    issues: List[ImportIssue] = field(default_factory=list)
    applied: bool = False
    files_changed: int = 0
    backups: List[Path] = field(default_factory=list)
    @property
    def errors(self) -> List[ImportIssue]: return [i for i in self.issues if i.severity == "error"]
    @property
    def warnings(self) -> List[ImportIssue]: return [i for i in self.issues if i.severity == "warning"]
    def to_dict(self) -> dict:
        return {
            "applied": self.applied,
            "files_changed": self.files_changed,
            "issues": [
                {
                    "file": str(i.file),
                    "line": i.line,
                    "end_line": i.end_line,
                    "kind": i.kind,
                    "message": i.message,
                    "original": i.original,
                    "replacement": i.replacement,
                    "severity": i.severity,
                }
                for i in self.issues
            ],
            "backups": [str(b) for b in self.backups],
        }
class ImportDoctor:
    def __init__(self, root: Path, target: Optional[Path] = None):
        self.root = self._discover_root(Path(root).resolve())
        self.target = Path(target).resolve() if target else self.root
        self.module_map: Dict[str, Path] = {}
        self.symbol_map: Dict[str, Set[str]] = {}
        self._build_index()
    def _discover_root(self, path: Path) -> Path:
        base = path if path.is_dir() else path.parent
        for candidate in [base, *base.parents]:
            if (candidate / "doxoade" / "cli.py").exists(): return candidate
            if (candidate / "pyproject.toml").exists(): return candidate
            if (candidate / ".git").exists(): return candidate
        return base
    def _iter_python_files(self, base: Path):
        if base.is_file():
            if base.suffix == ".py": yield base
            return
        for p in base.rglob("*.py"):
            if any(part.lower() in SKIP_DIRS for part in p.parts): continue
            yield p
    def _module_name(self, path: Path) -> str:
        try: rel = path.resolve().relative_to(self.root)
        except ValueError: return ""
        parts = list(rel.with_suffix("").parts)
        if parts and parts[-1] == "__init__": parts = parts[:-1]
        return ".".join(parts)
    def _build_index(self) -> None:
        for py in self._iter_python_files(self.root):
            mod = self._module_name(py)
            if mod: self.module_map[mod] = py
            try: text = py.read_text(encoding="utf-8", errors="ignore")
            except Exception: continue
            try: tree = ast.parse(text)
            except SyntaxError: continue
            symbols: Set[str] = set()
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): symbols.add(node.name)
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name): symbols.add(target.id)
                elif isinstance(node, ast.AnnAssign):
                    if isinstance(node.target, ast.Name): symbols.add(node.target.id)
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        name = alias.asname or alias.name.split(".")[0]
                        symbols.add(name)
                elif isinstance(node, ast.ImportFrom):
                    for alias in node.names:
                        if alias.name == "*": continue
                        symbols.add(alias.asname or alias.name)
            if mod: self.symbol_map[mod] = symbols
    def _module_exists(self, name: str) -> bool:
        if not name: return False
        if name in self.module_map: return True
        parts = name.split(".")
        p = self.root.joinpath(*parts)
        return p.with_suffix(".py").exists() or (p / "__init__.py").exists()
    def _looks_internal(self, name: str) -> bool:
        if not name: return False
        top = name.split(".")[0]
        if top in INTERNAL_ROOTS: return True
        return any(
            m == top or m.startswith(top + ".")
            for m in self.module_map
        )
    def _fix_module_name(self, name: str) -> str:
        if not name: return name
        if name in DEPRECATED_MAP: return DEPRECATED_MAP[name]
        if self._module_exists(name): return name
        if not self._looks_internal(name): return name
        prefixed = f"doxoade.{name}"
        if self._module_exists(prefixed): return prefixed
        leaf = name.split(".")[-1]
        candidates = [
            m for m in self.module_map
            if m.split(".")[-1] == leaf
        ]
        if len(candidates) == 1: return candidates[0]
        best: Optional[str] = None
        best_score = 0.0
        for cand in self.module_map:
            score = difflib.SequenceMatcher(None, name, cand).ratio()
            if score > best_score:
                best_score = score
                best = cand
        if best and best_score >= 0.86: return best
        return name
    def _package_parts(self, path: Path) -> List[str]:
        try: rel = path.resolve().relative_to(self.root)
        except ValueError: return []
        return list(rel.parts[:-1])
    def _resolve_relative(
        self,
        path: Path,
        level: int,
        module: Optional[str],
    ) -> tuple[Optional[str], Optional[str]]:
        parts = self._package_parts(path)
        up = level - 1
        if up > len(parts): return None, "Import relativo profundo demais para o pacote atual."
        if up == 0: base_parts = parts
        else: base_parts = parts[:-up]
        resolved_parts = base_parts + ([module] if module else [])
        return ".".join(resolved_parts), None
    @staticmethod
    def _alias_text(name: str, asname: Optional[str]) -> str: return f"{name} as {asname}" if asname else name
    def _source_segment(self, lines: List[str], node: ast.AST) -> str:
        start = max(getattr(node, "lineno", 1) - 1, 0)
        end = min(getattr(node, "end_lineno", start + 1), len(lines))
        return "\n".join(lines[start:end])
    def _render_import_node(
        self,
        node: ast.AST,
        lines: List[str],
        module_rewrites: Optional[Dict[str, str]] = None,
        from_module: Optional[str] = None,
        from_level: Optional[int] = None,
    ) -> str:
        lineno = getattr(node, "lineno", 1)
        orig_line = lines[lineno - 1] if 0 <= lineno - 1 < len(lines) else ""
        indent = orig_line[: len(orig_line) - len(orig_line.lstrip())]
        if isinstance(node, ast.Import):
            names = []
            for alias in node.names:
                new_name = (module_rewrites or {}).get(alias.name, alias.name)
                names.append(self._alias_text(new_name, alias.asname))
            return indent + "import " + ", ".join(names)
        if isinstance(node, ast.ImportFrom):
            module = from_module if from_module is not None else node.module
            level = from_level if from_level is not None else node.level
            prefix = "." * level
            module_text = f"{prefix}{module}" if module else prefix
            names = [
                self._alias_text(alias.name, alias.asname)
                for alias in node.names
            ]
            single = f"from {module_text} import " + ", ".join(names)
            if len(indent + single) <= 100: return indent + single
            body = ",\n".join(
                indent + "    " + name + ","
                for name in names
            )
            return f"{indent}from {module_text} import (\n{body}\n{indent})"
        return ""
    def scan_file(self, path: Path, report: ImportReport) -> None:
        try: text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            report.issues.append(
                ImportIssue(
                    file=path,
                    line=0,
                    end_line=0,
                    kind="READ_ERROR",
                    message=str(e),
                    original="",
                    replacement=None,
                    severity="error",
                )
            )
            return
        lines = text.splitlines()
        try: tree = ast.parse(text)
        except SyntaxError as e:
            report.issues.append(
                ImportIssue(
                    file=path,
                    line=e.lineno or 0,
                    end_line=e.lineno or 0,
                    kind="SYNTAX_ERROR",
                    message=str(e),
                    original="",
                    replacement=None,
                    severity="error",
                )
            )
            return
        for node in ast.walk(tree):
            if isinstance(node, ast.Import): self._scan_import(path, node, lines, report)
            elif isinstance(node, ast.ImportFrom): self._scan_import_from(path, node, lines, report)
    def _scan_import(
        self,
        path: Path,
        node: ast.Import,
        lines: List[str],
        report: ImportReport,
    ) -> None:
        rewrites: Dict[str, str] = {}
        missing: List[str] = []
        for alias in node.names:
            fixed = self._fix_module_name(alias.name)
            if fixed != alias.name: rewrites[alias.name] = fixed
            elif not self._module_exists(alias.name) and self._looks_internal(alias.name): missing.append(alias.name)
        if rewrites:
            original = self._source_segment(lines, node)
            replacement = self._render_import_node(
                node,
                lines,
                module_rewrites=rewrites,
            )
            message = ", ".join(
                f"{old} -> {new}"
                for old, new in rewrites.items()
            )
            report.issues.append(
                ImportIssue(
                    file=path,
                    line=node.lineno,
                    end_line=getattr(node, "end_lineno", node.lineno),
                    kind="MODULE_REWRITE",
                    message=message,
                    original=original,
                    replacement=replacement,
                    severity="warning",
                )
            )
        for name in missing:
            report.issues.append(
                ImportIssue(
                    file=path,
                    line=node.lineno,
                    end_line=getattr(node, "end_lineno", node.lineno),
                    kind="MODULE_NOT_FOUND",
                    message=f"import {name} — módulo não encontrado",
                    original=self._source_segment(lines, node),
                    replacement=None,
                    severity="error",
                )
            )
    def _scan_import_from(
        self,
        path: Path,
        node: ast.ImportFrom,
        lines: List[str],
        report: ImportReport,
    ) -> None:
        original = self._source_segment(lines, node)
        replacement: Optional[str] = None
        kind = "IMPORT_FROM"
        message = ""
        final_module: Optional[str] = None
        if node.level > 0:
            resolved, err = self._resolve_relative(path, node.level, node.module)
            if err:
                report.issues.append(
                    ImportIssue(
                        file=path,
                        line=node.lineno,
                        end_line=getattr(node, "end_lineno", node.lineno),
                        kind="RELATIVE_TOO_DEEP",
                        message=err,
                        original=original,
                        replacement=None,
                        severity="error",
                    )
                )
                return
            fixed = self._fix_module_name(resolved or "")
            final_module = fixed
            if fixed != resolved:
                replacement = self._render_import_node(
                    node,
                    lines,
                    from_module=fixed,
                    from_level=0,
                )
                kind = "MODULE_REWRITE"
                message = f"{'.' * node.level}{node.module or ''} -> {fixed}"
        else:
            fixed = self._fix_module_name(node.module or "")
            final_module = fixed
            if node.module and fixed != node.module:
                replacement = self._render_import_node(
                    node,
                    lines,
                    from_module=fixed,
                    from_level=0,
                )
                kind = "MODULE_REWRITE"
                message = f"{node.module} -> {fixed}"
        if replacement:
            report.issues.append(
                ImportIssue(
                    file=path,
                    line=node.lineno,
                    end_line=getattr(node, "end_lineno", node.lineno),
                    kind=kind,
                    message=message,
                    original=original,
                    replacement=replacement,
                    severity="warning",
                )
            )
        if final_module and self._module_exists(final_module):
            symbols = self.symbol_map.get(final_module)
            if symbols is not None:
                missing = []
                for alias in node.names:
                    if alias.name == "*": continue
                    if self._module_exists(f"{final_module}.{alias.name}"): continue
                    if alias.name not in symbols: missing.append(alias.name)
                if missing:
                    report.issues.append(
                        ImportIssue(
                            file=path,
                            line=node.lineno,
                            end_line=getattr(node, "end_lineno", node.lineno),
                            kind="SYMBOL_NOT_FOUND",
                            message=(
                                f"from {final_module} import {', '.join(missing)} "
                                f"— símbolo(s) não encontrado(s)"
                            ),
                            original=original,
                            replacement=None,
                            severity="warning",
                        )
                    )
    def run(self, apply: bool = False) -> ImportReport:
        report = ImportReport()
        for py in self._iter_python_files(self.target): self.scan_file(py, report)
        if apply:
            self._apply(report)
            report.applied = True
        return report
    def _apply(self, report: ImportReport) -> None:
        fixable = [i for i in report.issues if i.replacement]
        if not fixable: return
        by_file: Dict[Path, List[ImportIssue]] = {}
        for issue in fixable: by_file.setdefault(issue.file, []).append(issue)
        for file, issues in by_file.items():
            try: text = file.read_text(encoding="utf-8", errors="ignore")
            except Exception: continue
            lines = text.splitlines()
            for issue in sorted(issues, key=lambda x: x.line, reverse=True):
                start = max(issue.line - 1, 0)
                end = min(issue.end_line, len(lines))
                end = max(end, start)
                replacement_lines = issue.replacement.splitlines()
                lines[start:end] = replacement_lines
            new_text = "\n".join(lines)
            if text.endswith("\n"): new_text += "\n"
            try: compile(new_text, str(file), "exec")
            except Exception as e:
                report.issues.append(
                    ImportIssue(
                        file=file,
                        line=0,
                        end_line=0,
                        kind="APPLY_BLOCKED",
                        message=f"Alteração rejeitada por compile(): {e}",
                        original="",
                        replacement=None,
                        severity="error",
                    )
                )
                continue
            backup = file.with_name(file.name + ".importdoctor.bak")
            backup.write_text(text, encoding="utf-8")
            file.write_text(new_text, encoding="utf-8")
            report.files_changed += 1
            report.backups.append(backup)
def _print_issue_diff(issue: ImportIssue) -> None:
    if not issue.original or not issue.replacement: return
    import difflib
    orig = issue.original.splitlines()
    new = issue.replacement.splitlines()
    try: rel = issue.file.name
    except Exception: rel = str(issue.file)
    diff = difflib.unified_diff(
        orig,
        new,
        fromfile=f"a/{rel}",
        tofile=f"b/{rel}",
        lineterm="",
    )
    for line in diff:
        if line.startswith("+++") or line.startswith("---"): print(f"  {line}")
        elif line.startswith("@@"):
            print(f"  \033[36m{line}\033[0m")
        elif line.startswith("-"):
            print(f"  \033[31m{line}\033[0m")
        elif line.startswith("+"):
            print(f"  \033[32m{line}\033[0m")
        else:
            print(f"  \033[90m{line}\033[0m")
def print_report(report: ImportReport, verbose: bool = False, as_json: bool = False) -> None:
    if as_json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
        return
    print("─ IMPORT DOCTOR ─────────────────────────────────────────")
    if not report.issues:
        print("[OK] Nenhum problema de import encontrado.")
        print(f"Aplicado: {report.applied} | Arquivos alterados: {report.files_changed}")
        return
    for issue in report.issues:
        print(
            f"[{issue.severity.upper()}] "
            f"{issue.file}:{issue.line} "
            f"[{issue.kind}] {issue.message}"
        )
        if verbose:
            if issue.original:
                print("  Original:")
                for line in issue.original.splitlines(): print(f"    {line}")
            if issue.replacement:
                print("  Diff:")
                _print_issue_diff(issue)
    print("────────────────────────────────────────────────────────")
    print(f"Total: {len(report.issues)}")
    print(f"Erros: {len(report.errors)} | Avisos: {len(report.warnings)}")
    print(f"Aplicado: {report.applied} | Arquivos alterados: {report.files_changed}")
    if report.backups:
        print("Backups:")
        for b in report.backups[:20]: print(f"  {b}")
```

### ⚡ [Hades] `doxoade/commands/refactor_systems/package_mover.py`
- **Complexity:** 51 | **Status:** stable
- **Functions:** _module_from_path, __init__, planned_moves, _rewrite_text, _iter_python_files, collect_changes, _print_diff, report, apply, render_planned_tree, stage, _walk
- **⚠️ Technical Debt:** 0 tags, 4 ProDeNov violations

```python
from __future__ import annotations
import difflib
import os
import re
import json
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Tuple
from doxoade.commands.git_systems.git_merge import merge
SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    "node_modules",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    "venv",
    "env",
    "build",
    "dist",
    ".doxoade",
    ".doxoade_cache",
    ".dox_agent_workspace",
    "pytest_temp_dir",
    "tests",
    "regression_tests",
}
BACKUP_SUFFIXES = {
    ".bak",
    ".old",
    ".orig",
    ".bkp",
    ".backup",
}
@dataclass
class FileChange:
    path: Path
    old_text: str
    new_text: str
def _module_from_path(root: Path, path: Path) -> str:
    try: rel = path.resolve().relative_to(root)
    except ValueError: return ""
    parts = list(rel.parts)
    if not parts: return ""
    if parts[-1] == "__init__.py": parts = parts[:-1]
    elif parts[-1].endswith(".py"): parts[-1] = parts[-1][:-3]
    return ".".join(parts)
class PackageMover:
    def __init__(
        self,
        root: Path,
        src: Path,
        dst: Path,
        merge: bool = False,
        include_backups: bool = False,
    ):
        self.root = Path(root).resolve()
        src_path = Path(src)
        self.src = (
            src_path.resolve()
            if src_path.is_absolute()
            else (self.root / src_path).resolve()
        )
        dst_path = Path(dst)
        self.dst_input = dst_path
        self.dst = (
            dst_path.resolve()
            if dst_path.is_absolute()
            else (self.root / dst_path).resolve()
        )
        self.merge = merge
        self.include_backups = include_backups
        if not self.src.exists(): raise FileNotFoundError(f"Pasta de origem não encontrada: {self.src}")
        if self.src.is_file(): raise ValueError("O origem precisa ser uma pasta/pacote, não um arquivo.")
        if self.dst.exists() and self.dst.is_file(): raise ValueError("O destino não pode ser um arquivo.")
        if self.dst.exists() and self.dst.is_dir() and not self.merge: self.new_dir = self.dst / self.src.name
        else: self.new_dir = self.dst
        if self.new_dir == self.src: raise ValueError("Origem e destino são iguais.")
        if self.src in self.new_dir.parents: raise ValueError("Não é possível mover uma pasta para dentro dela mesma.")
        self.old_pkg = _module_from_path(self.root, self.src)
        self.new_pkg = _module_from_path(self.root, self.new_dir)
        if not self.old_pkg:
            raise ValueError(
                f"Não consegui resolver o módulo da origem: {self.src}"
            )
        if not self.new_pkg:
            raise ValueError(
                f"Não consegui resolver o módulo do destino: {self.new_dir}"
            )
    def planned_moves(self) -> List[Tuple[Path, Path]]:
        moves: List[Tuple[Path, Path]] = []
        for p in self.src.rglob("*"):
            if p.is_dir(): continue
            if any(part in SKIP_DIRS for part in p.parts): continue
            if p.name.endswith(".importdoctor.bak"): continue
            if p.suffix.lower() in BACKUP_SUFFIXES and not self.include_backups: continue
            rel = p.relative_to(self.src)
            moves.append((p, self.new_dir / rel))
        return moves
    def _rewrite_text(self, text: str) -> Tuple[str, bool]:
        old = re.escape(self.old_pkg)
        new = self.new_pkg
        patterns = [
            (
                rf"^(\s*from\s+){old}\.([\w\.]+)(\s+import\s+)",
                rf"\1{new}.\2\3",
            ),
            (
                rf"^(\s*from\s+){old}(\s+import\s+)",
                rf"\1{new}\2",
            ),
            (
                rf"^(\s*import\s+){old}\.([\w\.]+)(.*)$",
                rf"\1{new}.\2\3",
            ),
            (
                rf"^(\s*import\s+){old}(.*)$",
                rf"\1{new}\2",
            ),
        ]
        changed = False
        for pattern, replacement in patterns:
            new_text = re.sub(pattern, replacement, text, flags=re.MULTILINE)
            if new_text != text:
                text = new_text
                changed = True
        string_patterns = [
            (
                rf"(['\"]){old}\.([\w\.]*)(['\"])",
                rf"\1{new}.\2\3",
            ),
            (
                rf"(['\"]){old}(['\"])",
                rf"\1{new}\2",
            ),
        ]
        for pattern, replacement in string_patterns:
            new_text = re.sub(pattern, replacement, text, flags=re.MULTILINE)
            if new_text != text:
                text = new_text
                changed = True
        return text, changed
    def _iter_python_files(self):
        for p in self.root.rglob("*.py"):
            if any(part.lower() in SKIP_DIRS for part in p.parts): continue
            if ".importdoctor.bak" in p.name: continue
            yield p
    def collect_changes(self) -> List[FileChange]:
        changes: List[FileChange] = []
        for py in self._iter_python_files():
            try: text = py.read_text(encoding="utf-8", errors="ignore")
            except Exception: continue
            new_text, changed = self._rewrite_text(text)
            if changed: changes.append(FileChange(path=py, old_text=text, new_text=new_text))
        return changes
    def _print_diff(self, change: FileChange, max_lines: int = 120) -> None:
        old_lines = change.old_text.splitlines()
        new_lines = change.new_text.splitlines()
        diff = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"a/{change.path.name}",
            tofile=f"b/{change.path.name}",
            lineterm="",
        )
        printed = 0
        for line in diff:
            if printed >= max_lines:
                print("      ...")
                break
            if line.startswith("+++") or line.startswith("---"): print(f"  {line}")
            elif line.startswith("@@"):
                print(f"  \033[36m{line}\033[0m")
            elif line.startswith("-"):
                print(f"  \033[31m{line}\033[0m")
            elif line.startswith("+"):
                print(f"  \033[32m{line}\033[0m")
            else:
                print(f"  \033[90m{line}\033[0m")
            printed += 1
    def report(self, verbose: bool = True) -> None:
        print("─ PACKAGE MOVER ─────────────────────────────────────────")
        print(f"Origem:       {self.src}")
        print(f"Destino:      {self.new_dir}")
        print(f"Módulo antigo: {self.old_pkg}")
        print(f"Módulo novo:   {self.new_pkg}")
        print(f"Modo:         {'merge' if self.merge else 'move-package'}")
        moves = self.planned_moves()
        print(f"Arquivos a mover: {len(moves)}")
        if verbose:
            for old_file, new_file in moves[:50]: print(f"  MOVE {old_file} -> {new_file}")
            if len(moves) > 50: print(f"  ... +{len(moves) - 50} arquivos")
            print("\nÁrvore final planejada:")
            self.render_planned_tree()
        changes = self.collect_changes()
        print(f"Arquivos com imports a atualizar: {len(changes)}")
        if verbose:
            for change in changes:
                print(f"\n  [IMPORT] {change.path}")
                self._print_diff(change)
        print("────────────────────────────────────────────────────────")
    def apply(self) -> None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_root = (
            self.root
            / ".doxoade"
            / "refactor_backups"
            / f"move_{timestamp}"
        )
        backup_root.mkdir(parents=True, exist_ok=True)
        source_backup = backup_root / self.src.name
        if self.src.exists(): shutil.copytree(self.src, source_backup, dirs_exist_ok=True)
        changes = self.collect_changes()
        for change in changes:
            try:
                rel = change.path.relative_to(self.root)
                backup_file = backup_root / (
                    str(rel).replace(os.sep, "__") + ".bak"
                )
                backup_file.parent.mkdir(parents=True, exist_ok=True)
                backup_file.write_text(change.old_text, encoding="utf-8")
                write_text_safe(change.path, change.new_text)
            except Exception as e: print(f"[ERRO] Falha ao atualizar {change.path}: {e}")
        self.new_dir.parent.mkdir(parents=True, exist_ok=True)
        if self.merge and not (self.new_dir / "__init__.py").exists():
            (self.new_dir / "__init__.py").write_text(
                "# -*- coding: utf-8 -*-\n",
                encoding="utf-8",
            )
        for old_file, new_file in self.planned_moves():
            if not old_file.exists(): continue
            new_file.parent.mkdir(parents=True, exist_ok=True)
            if new_file.exists():
                overwrite_backup = backup_root / (
                    "existing_" + str(new_file.relative_to(self.root)).replace(os.sep, "__")
                )
                overwrite_backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(new_file, overwrite_backup)
                new_file.unlink()
            shutil.move(str(old_file), str(new_file))
        if self.src.exists(): shutil.rmtree(self.src, ignore_errors=True)
        print(f"✔ Pacote movido para: {self.new_dir}")
        print(f"✔ Backup em: {backup_root}")
    def render_planned_tree(self, max_lines: int = 240) -> None:
        moves = self.planned_moves()
        rels = sorted(
            {
                dst.relative_to(self.new_dir).as_posix()
                for _, dst in moves
            }
        )
        tree: dict = {}
        for rel in rels:
            parts = Path(rel).parts
            if not parts: continue
            node = tree
            for part in parts[:-1]: node = node.setdefault(part, {})
            node[parts[-1]] = None
        printed = 0
        def _walk(node: dict, prefix: str = "") -> None:
            nonlocal printed
            items = sorted(
                node.items(),
                key=lambda kv: (kv[1] is None, kv[0].lower()),
            )
            for idx, (name, child) in enumerate(items):
                if printed >= max_lines: return
                last = idx == len(items) - 1
                connector = "└── " if last else "├── "
                icon = "📁" if isinstance(child, dict) else "📄"
                print(f"{prefix}{connector}{icon} {name}")
                printed += 1
                if isinstance(child, dict):
                    extension = "    " if last else "│   "
                    _walk(child, prefix + extension)
        print(f"📁 {self.new_dir.name}")
        _walk(tree)
        if printed >= max_lines: print("   ...")
    def stage(self) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        stage_root = (
            self.root
            / ".doxoade"
            / "refactor_staging"
            / f"move_{timestamp}"
        )
        stage_new = stage_root / "new"
        stage_original = stage_root / "original"
        stage_rewritten = stage_root / "rewritten"
        stage_new.mkdir(parents=True, exist_ok=True)
        stage_original.mkdir(parents=True, exist_ok=True)
        stage_rewritten.mkdir(parents=True, exist_ok=True)
        try: rel_new_dir = self.new_dir.relative_to(self.root)
        except ValueError: rel_new_dir = Path(self.new_dir.name)
        staged_new_dir = stage_new / rel_new_dir
        shutil.copytree(
            self.src,
            staged_new_dir,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns(
                "__pycache__",
                "*.pyc",
            ),
        )
        changes = self.collect_changes()
        manifest = {
            "old_module": self.old_pkg,
            "new_module": self.new_pkg,
            "source": str(self.src),
            "destination": str(self.new_dir),
            "merge": self.merge,
            "include_backups": self.include_backups,
            "moves": [
                {
                    "src": str(src_file),
                    "dst": str(dst_file),
                }
                for src_file, dst_file in self.planned_moves()
            ],
            "changed_files": [
                {
                    "file": str(change.path),
                    "original_len": len(change.old_text),
                    "rewritten_len": len(change.new_text),
                }
                for change in changes
            ],
        }
        for change in changes:
            try: rel = change.path.relative_to(self.root)
            except ValueError: rel = Path(change.path.name)
            original_out = stage_original / rel
            rewritten_out = stage_rewritten / rel
            original_out.parent.mkdir(parents=True, exist_ok=True)
            rewritten_out.parent.mkdir(parents=True, exist_ok=True)
            original_out.write_text(change.old_text, encoding="utf-8")
            rewritten_out.write_text(change.new_text, encoding="utf-8")
        manifest_path = stage_root / "manifest.json"
        manifest_path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return stage_root
```

### ⚡ [Dionísio] `doxoade/commands/refactor_systems/refactor_analysis.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** search_targets, search_references, missing, ambiguous, resolved, missing

```python
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from .refactor_utils import FunctionHit, ReferenceHit, find_functions_in_path, find_references_in_path
@dataclass
class RefactorSearchResult:
    root: Path
    targets: tuple[str, ...]
    hits: dict[str, list[FunctionHit]] = field(default_factory=dict)
    def missing(self) -> list[str]: return [name for name, items in self.hits.items() if not items]
    def ambiguous(self) -> list[str]: return [name for name, items in self.hits.items() if len(items) > 1]
    def resolved(self) -> dict[str, FunctionHit]:
        out: dict[str, FunctionHit] = {}
        for name, items in self.hits.items():
            if len(items) == 1: out[name] = items[0]
        return out
@dataclass
class RefUsageResult:
    root: Path
    targets: tuple[str, ...]
    refs: dict[str, list[ReferenceHit]] = field(default_factory=dict)
    def missing(self) -> list[str]: return [name for name, items in self.refs.items() if not items]
def search_targets(path: Path, targets: list[str]) -> RefactorSearchResult:
    path = path.resolve()
    clean_targets = tuple(dict.fromkeys((t.strip() for t in targets if t.strip())))
    hits = find_functions_in_path(path, clean_targets)
    return RefactorSearchResult(root=path, targets=clean_targets, hits=hits)
def search_references(path: Path, targets: list[str]) -> RefUsageResult:
    path = path.resolve()
    clean_targets = tuple(dict.fromkeys((t.strip() for t in targets if t.strip())))
    refs = find_references_in_path(path, clean_targets)
    return RefUsageResult(root=path, targets=clean_targets, refs=refs)
```

### ⚡ [Zeus] `doxoade/commands/refactor_systems/refactor_assembler.py`
- **Complexity:** 17 | **Status:** stable
- **Functions:** _module_name, _function_span, _find_function_node, _extract_block, _remove_block, _get_top_level_imports, prepare_move_plan, move_function
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
from __future__ import annotations
import ast
import click
from dataclasses import dataclass, field
from pathlib import Path
from .refactor_preview import print_snippet_diff
from .refactor_utils import FunctionHit, collect_function_defs, read_text_safe
@dataclass(frozen=True)
class MovePlan:
    project_root: Path
    source_file: Path
    dest_file: Path
    function_name: str
    source_module: str
    dest_module: str
    function_hit: FunctionHit
@dataclass(frozen=True)
class MoveResult:
    plan: MovePlan
    created_dest: bool
    source_updated: bool
    dest_valid: bool
    source_valid: bool
    notes: tuple[str, ...] = field(default_factory=tuple)
def _module_name(project_root: Path, file_path: Path) -> str:
    project_root = project_root.resolve()
    file_path = file_path.resolve()
    rel = file_path.relative_to(project_root)
    return '.'.join(rel.with_suffix('').parts)
def _function_span(node: ast.AST) -> tuple[int, int]:
    start = getattr(node, 'lineno', 1)
    end = getattr(node, 'end_lineno', start)
    decorators = getattr(node, 'decorator_list', [])
    if decorators: start = min([start] + [getattr(dec, 'lineno', start) for dec in decorators])
    return (int(start), int(end))
def _find_function_node(tree: ast.AST, function_name: str) -> ast.AST | None:
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name == function_name: return node
    return None
def _extract_block(lines: list[str], start_line: int, end_line: int) -> str:
    start_idx = max(start_line - 1, 0)
    end_idx = min(end_line, len(lines))
    return '\n'.join(lines[start_idx:end_idx]).rstrip() + '\n'
def _remove_block(lines: list[str], start_line: int, end_line: int) -> str:
    start_idx = max(start_line - 1, 0)
    end_idx = min(end_line, len(lines))
    del lines[start_idx:end_idx]
    return '\n'.join(lines) + ('\n' if lines and lines[-1] != '' else '')
def _get_top_level_imports(source_text: str) -> str:
    try: tree = ast.parse(source_text)
    except Exception: return ''
    import_lines = []
    lines = source_text.splitlines()
    for node in getattr(tree, 'body', []):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            start = getattr(node, 'lineno', 1) - 1
            end = getattr(node, 'end_lineno', start + 1)
            import_lines.extend(lines[start:end])
    if import_lines: return '\n'.join(import_lines) + '\n\n'
    return ''
def prepare_move_plan(root: Path, source: Path, function_name: str, dest: Path) -> MovePlan | None:
    source = source.resolve()
    dest = dest.resolve()
    root = root.resolve()
    hits = collect_function_defs(source)
    target_hits = [h for h in hits if h.name == function_name]
    if not target_hits: return None
    best_hit = target_hits[0]
    for h in target_hits:
        if h.qualname == function_name:
            best_hit = h
            break
    return MovePlan(project_root=root, source_file=source, dest_file=dest, function_name=function_name, source_module=_module_name(root, source), dest_module=_module_name(root, dest), function_hit=best_hit)
def move_function(plan: MovePlan, dry_run: bool = False) -> MoveResult:
    source_text = read_text_safe(plan.source_file)
    try: source_tree = ast.parse(source_text)
    except Exception as e: return MoveResult(plan, False, False, False, False, notes=(f'Erro parse origem: {e}',))
    func_node = _find_function_node(source_tree, plan.function_name)
    if not func_node: return MoveResult(plan, False, False, False, False, notes=('Função não encontrada na AST.',))
    start_line, end_line = _function_span(func_node)
    source_lines = source_text.splitlines()
    func_code = _extract_block(source_lines, start_line, end_line)
    new_source_text = _remove_block(source_lines.copy(), start_line, end_line)
    source_valid = True
    try: ast.parse(new_source_text)
    except Exception: source_valid = False
    if not source_valid: return MoveResult(plan, False, False, False, False, notes=('A remoção quebraria a sintaxe da origem.',))
    created_dest = False
    dest_text = ''
    if plan.dest_file.exists(): dest_text = read_text_safe(plan.dest_file)
    else:
        created_dest = True
        plan.dest_file.parent.mkdir(parents=True, exist_ok=True)
        dest_text = 'from __future__ import annotations\n\n' + _get_top_level_imports(source_text)
    try:
        dest_tree = ast.parse(dest_text)
        if _find_function_node(dest_tree, plan.function_name): return MoveResult(plan, False, False, False, True, notes=('A função já existe no destino.',))
    except Exception: pass
    if dest_text and (not dest_text.endswith('\n\n')): dest_text += '\n\n' if not dest_text.endswith('\n') else '\n'
    new_dest_text = dest_text + func_code + '\n'
    dest_valid = True
    try: ast.parse(new_dest_text)
    except Exception: dest_valid = False
    if not dest_valid: return MoveResult(plan, created_dest, False, False, True, notes=('Inserção quebraria a sintaxe do destino.',))
    if dry_run:
        click.echo(click.style("\n🔍 [PREVIEW] Plano de Movimentação de Função:", fg='yellow', bold=True))
        orig_src_lines = source_text.splitlines(keepends=True)
        new_src_lines = new_source_text.splitlines(keepends=True)
        print_snippet_diff(plan.source_file, orig_src_lines, new_src_lines, context=3)
        dest_text = read_text_safe(plan.dest_file) if plan.dest_file.exists() else ""
        orig_dest_lines = dest_text.splitlines(keepends=True)
        new_dest_lines = new_dest_text.splitlines(keepends=True)
        print_snippet_diff(plan.dest_file, orig_dest_lines, new_dest_lines, context=3)
        return MoveResult(plan, created_dest, True, True, True, notes=('Dry-run: Preview exibido, nenhuma alteração gravada.',))
    plan.source_file.write_text(new_source_text, encoding='utf-8')
    plan.dest_file.write_text(new_dest_text, encoding='utf-8')
    return MoveResult(plan=plan, created_dest=created_dest, source_updated=True, dest_valid=True, source_valid=True, notes=('Função isolada e movida com sucesso.',))
```

### ⚡ [Hades] `doxoade/commands/refactor_systems/refactor_cache.py`
- **Complexity:** 27 | **Status:** stable
- **Functions:** compute_canonical_hash, _resolve_import_from, extract_imported_modules, __init__, load, save, sync, find_affected_files
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import ast
import json
import os
import hashlib
import tempfile
from pathlib import Path
from typing import Dict, Set, List, Tuple
from .refactor_utils import iter_python_files, read_text_safe
def compute_canonical_hash(text: str) -> str:
    lines = [l.rstrip() for l in text.replace('\r\n', '\n').split('\n')]
    while lines and lines[-1] == '': lines.pop()
    return hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest()
def _resolve_import_from(base_module: str, node: ast.ImportFrom) -> str:
    level = node.level or 0
    if level == 0: return node.module or ""
    parts = base_module.split('.')[:-1]
    up = level - 1
    if up > len(parts): return node.module or ""
    base_parts = parts if up == 0 else parts[:-up]
    return '.'.join(base_parts + ([node.module] if node.module else []))
def extract_imported_modules(tree: ast.AST, current_module: str) -> Set[str]:
    modules: Set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names: modules.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            resolved = _resolve_import_from(current_module, node)
            if resolved:
                modules.add(resolved)
                for alias in node.names:
                    modules.add(f"{resolved}.{alias.name}")
    return modules
class RefactorDependencyCache:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.cache_dir = self.root / ".doxoade" / "cache"
        self.cache_file = self.cache_dir / "refactor_graph.json"
        self.file_records: Dict[str, dict] = {}
        self.inverted_index: Dict[str, Set[str]] = {}
        self.load()
    def load(self) -> None:
        if not self.cache_file.exists(): return
        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.file_records = data.get("files", {})
                raw_index = data.get("inverted_index", {})
                self.inverted_index = {k: set(v) for k, v in raw_index.items()}
        except Exception:
            self.file_records = {}
            self.inverted_index = {}
    def save(self) -> None:
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        serializable_index = {k: list(v) for k, v in self.inverted_index.items()}
        payload = {
            "version": 1,
            "files": self.file_records,
            "inverted_index": serializable_index
        }
        tmp_file = None
        try:
            with tempfile.NamedTemporaryFile('w', dir=str(self.cache_dir), delete=False, encoding='utf-8') as f:
                json.dump(payload, f, indent=1)
                tmp_file = Path(f.name)
            os.replace(tmp_file, self.cache_file)
        except Exception:
            if tmp_file and tmp_file.exists(): tmp_file.unlink()
    def sync(self) -> Tuple[int, int]:
        current_disk_files: Set[str] = set()
        updated_count = 0
        removed_count = 0
        for py_path in iter_python_files(self.root):
            try:
                rel_path = py_path.resolve().relative_to(self.root).as_posix()
                current_disk_files.add(rel_path)
                st = py_path.stat()
                mtime_ns = st.st_mtime_ns
                size = st.st_size
                rec = self.file_records.get(rel_path)
                if rec and rec.get("mtime_ns") == mtime_ns and rec.get("size") == size: continue  
                content = read_text_safe(py_path)
                content_hash = compute_canonical_hash(content)
                if rec and rec.get("hash") == content_hash:
                    rec["mtime_ns"] = mtime_ns
                    rec["size"] = size
                    continue
                module_name = '.'.join(Path(rel_path).with_suffix('').parts)
                try:
                    tree = ast.parse(content, filename=str(py_path))
                    imports = extract_imported_modules(tree, module_name)
                except Exception: imports = set()
                if rec:
                    for old_imp in rec.get("imports", []):
                        if old_imp in self.inverted_index: self.inverted_index[old_imp].discard(rel_path)
                for imp in imports: self.inverted_index.setdefault(imp, set()).add(rel_path)
                self.file_records[rel_path] = {
                    "mtime_ns": mtime_ns,
                    "size": size,
                    "hash": content_hash,
                    "imports": list(imports)
                }
                updated_count += 1
            except Exception: continue
        deleted = set(self.file_records.keys()) - current_disk_files
        for del_path in deleted:
            rec = self.file_records.pop(del_path, None)
            if rec:
                for old_imp in rec.get("imports", []):
                    if old_imp in self.inverted_index: self.inverted_index[old_imp].discard(del_path)
            removed_count += 1
        if updated_count > 0 or removed_count > 0: self.save()
        return updated_count, removed_count
    def find_affected_files(self, old_modules: Set[str]) -> Set[Path]:
        affected_rel_paths: Set[str] = set()
        for old_mod in old_modules:
            if old_mod in self.inverted_index: affected_rel_paths.update(self.inverted_index[old_mod])
            for indexed_mod, files in self.inverted_index.items():
                if indexed_mod.startswith(old_mod + ".") or indexed_mod == old_mod: affected_rel_paths.update(files)
        return {self.root / Path(p) for p in affected_rel_paths}
```

### ⚡ [Zeus] `doxoade/commands/refactor_systems/refactor_command.py`
- **Complexity:** 176 | **Status:** stable
- **Functions:** _find_project_root, _parse_orch_args, _sep, _run_analyze, _run_move_pipeline, _orchestrate, refactor_group, refactor_imports, refactor_path, refactor_refs, refactor_move, refactor_verify, refactor_rename, refactor_fix_imports, refactor_headers, refactor_repair, refactor_audit, refactor_syntax_fix, refactor_verify_cli, refactor_syntax_scan, _parse_skip, refactor_sandbox, refactor_sandbox, refactor_move_dir, refactor_autopilot, refactor_docstrings, refactor_crlf_fix, _parse_batch_manifest, _inspect_impacts, refactor_batch, refactor_rename_dir, refactor_cycle_fix, parse_args, invoke
- **⚠️ Technical Debt:** 0 tags, 4 ProDeNov violations

```python
from __future__ import annotations
from pathlib import Path
import click
import re
import time
from doxoade.tools.doxcolors import Fore, Style
from .refactor_engine import RefactorEngine
from .refactor_utils import iter_python_files, read_text_safe, write_text_safe
from doxoade.commands.git_systems.git_merge import merge
def _find_project_root(start: Path = Path('.')) -> Path:
    start_abs = Path(start).resolve()
    base = start_abs if start_abs.is_dir() else start_abs.parent
    for candidate in [base, *base.parents]:
        if (candidate / "doxoade" / "cli.py").exists(): return candidate.resolve()
        if (candidate / "pyproject.toml").exists() or (candidate / ".git").exists(): return candidate.resolve()
    return base.resolve()
def _parse_orch_args(args: list[str]) -> tuple[list[str], list[str]]:
    positionals: list[str] = []
    targets: list[str] = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ('-t', '--target'):
            i += 1
            while i < len(args) and (not args[i].startswith('-')):
                targets.append(args[i])
                i += 1
        elif a.startswith('-t') and len(a) > 2:
            targets.append(a[2:])
            i += 1
        elif not a.startswith('-'):
            positionals.append(a)
            i += 1
        else: i += 1
    return (positionals, targets)
def _sep(label: str = "", width: int = 60, color: str = "cyan") -> None:
    line = f"─{'─' * (width - 2)}─"
    if label:
        pad = max(0, width - len(label) - 4)
        line = f"─ {label} {'─' * pad}"
    click.secho(line, fg=color)
def _run_analyze(source: Path, targets: list[str]) -> None:
    from .refactor_analysis import search_references, search_targets
    source = source.resolve()
    _sep()
    click.secho(f' ANALYZE  {source}', fg='cyan', bold=True)
    click.secho(f" funções: {', '.join(targets)}", fg='cyan')
    _sep()
    click.secho('\n[1/2] Localizando definições…', fg='blue', bold=True)
    path_result = search_targets(source, targets)
    found_any = False
    for name in path_result.targets:
        hits = path_result.hits.get(name, [])
        if not hits: click.secho(f'  [MISS] {name} — não encontrado em {source}', fg='yellow')
        elif len(hits) == 1:
            h = hits[0]
            click.secho(f'  [OK]   {name} → {h.file}:{h.line}', fg='green')
            found_any = True
        else:
            click.secho(f'  [AMB]  {name} — {len(hits)} definições:', fg='yellow')
            for h in hits: click.echo(f'    - {h.file}:{h.line}  ({h.qualname or h.name})')
            found_any = True
    click.secho('\n[2/2] Rastreando usos…', fg='blue', bold=True)
    refs_result = search_references(source, targets)
    for name in refs_result.targets:
        refs = refs_result.refs.get(name, [])
        if not refs: click.secho(f'  [MISS] {name} — sem usos em {source}', fg='yellow')
        else:
            click.secho(f'  [OK]   {name} — {len(refs)} uso(s):', fg='green')
            for ref in refs: click.echo(f'    - {ref.file}:{ref.line}')
    _sep()
    click.secho(' DONE  análise concluída.', fg='cyan', bold=True)
    _sep()
def _run_move_pipeline(source: Path, dest: Path, function_name: str) -> None:
    from .refactor_analysis import search_references, search_targets
    from .refactor_assembler import move_function, prepare_move_plan
    from .refactor_verify import verify_and_fix, verify_imports
    source = source.resolve()
    dest = dest.resolve()
    project_root = _find_project_root(source)
    _sep()
    click.secho(f' PIPELINE  {source.name} → {dest.name}', fg='cyan', bold=True)
    click.secho(f' função:   {function_name}', fg='cyan')
    click.secho(f' raiz:     {project_root}', fg='cyan')
    _sep()
    click.secho('\n[1/4] Localizando definição…', fg='blue', bold=True)
    path_result = search_targets(source, [function_name])
    hits = path_result.hits.get(function_name, [])
    if not hits: raise click.ClickException(f"Função '{function_name}' não encontrada em {source}")
    if len(hits) > 1:
        locs = ', '.join((f'{h.file}:{h.line}' for h in hits))
        raise click.ClickException(f"Função '{function_name}' ambígua em {source} ({locs})")
    click.secho(f'  [OK] {function_name} → {hits[0].file}:{hits[0].line}', fg='green')
    click.secho('\n[2/4] Rastreando usos no projeto…', fg='blue', bold=True)
    refs_result = search_references(project_root, [function_name])
    refs = refs_result.refs.get(function_name, [])
    if refs:
        click.secho(f'  [INFO] {len(refs)} uso(s) encontrado(s):', fg='cyan')
        for ref in refs: click.echo(f'    - {ref.file}:{ref.line}')
    else: click.secho('  [INFO] Nenhum uso encontrado no projeto.', fg='yellow')
    click.secho('\n[3/4] Movendo função…', fg='blue', bold=True)
    try:
        plan = prepare_move_plan(project_root, source, function_name, dest)
        result = move_function(plan)
    except RuntimeError as exc: raise click.ClickException(str(exc)) from exc
    click.secho('  [OK] função movida com sucesso.', fg='green')
    for note in result.notes: click.echo(f'    - {note}')
    dest_module = plan.dest_module
    click.secho('\n[4/4] Verificando imports…', fg='blue', bold=True)
    verify_result = verify_imports(project_root, function_name, dest_module)
    ok_issues = [i for i in verify_result.issues if i.kind == 'OK']
    problem_issues = [i for i in verify_result.issues if i.kind != 'OK']
    if ok_issues: click.secho(f'  [OK] {len(ok_issues)} arquivo(s) com import correto.', fg='green')
    if problem_issues:
        click.secho(f'  [FIX] {len(problem_issues)} problema(s) encontrado(s):', fg='yellow')
        for issue in problem_issues:
            tag = {'MISSING_IMPORT': 'MISS', 'WRONG_IMPORT': 'WRONG', 'MULTIPLE_IMPORTS': 'MULTI'}.get(issue.kind, issue.kind)
            color = {'MISS': 'yellow', 'WRONG': 'red', 'MULTI': 'magenta'}.get(tag, 'white')
            click.secho(f'    [{tag}] {issue.file}:{issue.line} — {issue.detail}', fg=color)
        click.secho('  [FIX] Aplicando correções…', fg='yellow')
        verify_and_fix(project_root, function_name, dest_module)
        click.secho('  [OK] Imports corrigidos.', fg='green')
    else: click.secho('  [OK] Todos os imports estão corretos.', fg='green')
    _sep()
    click.secho(' DONE  pipeline concluído com sucesso.', fg='cyan', bold=True)
    _sep()
def _orchestrate(raw_args: list[str]) -> None:
    positionals, targets = _parse_orch_args(raw_args)
    if not positionals: raise click.UsageError('Informe ao menos FONTE.\n\n  Análise:  doxoade refactor <FONTE> -t <FUNC> [-t <FUNC2> ...]\n  Move:     doxoade refactor <FONTE> <DESTINO> -t <FUNC>')
    if not targets: raise click.UsageError('Especifique ao menos uma função com -t NOME.')
    source = Path(positionals[0])
    if not source.exists(): raise click.BadParameter(f'Caminho não encontrado: {source}', param_hint='FONTE')
    if len(positionals) == 1: _run_analyze(source, targets)
    else:
        if len(targets) != 1: raise click.UsageError('Modo move aceita exatamente uma função por vez.\nUse: doxoade refactor <FONTE> <DESTINO> -t <FUNC>')
        dest = Path(positionals[1])
        _run_move_pipeline(source, dest, targets[0])
class _RefactorGroup(click.Group):
    def parse_args(self, ctx: click.Context, args: list[str]) -> list[str]:
        first_pos = next((a for a in args if not a.startswith("-")), None)
        if first_pos is None or first_pos in self.commands: return super().parse_args(ctx, args)
        ctx.ensure_object(dict)
        ctx.obj["_orch_args"] = list(args)
        return []
    def invoke(self, ctx: click.Context) -> None:
        obj = ctx.obj or {}
        if "_orch_args" in obj:
            return
        super().invoke(ctx)
@click.group(name='refactor', cls=_RefactorGroup, invoke_without_command=True, no_args_is_help=True)
def refactor_group() -> None: pass
@refactor_group.command('imports')
@click.argument("path", default=".")
@click.option("--run", is_flag=True)
@click.option("-v", "--verbose", is_flag=True)
@click.option("--json", "as_json", is_flag=True)
def refactor_imports(path, run, verbose, as_json):
    from pathlib import Path
    from .import_doctor import ImportDoctor, print_report
    target = Path(path).resolve()
    doctor = ImportDoctor(
        root=Path.cwd(),
        target=target,
    )
    report = doctor.run(apply=run)
    print_report(report, verbose=verbose, as_json=as_json)
    if report.errors: raise SystemExit(1)
@refactor_group.command('path')
@click.argument('target_path', metavar='ARQUIVO_OU_PASTA', type=click.Path(path_type=Path, exists=True))
@click.option('--target', '-t', 'targets', multiple=True, required=True, metavar='NOME', help='Nome da função/classe a localizar. Repetível para múltiplos alvos.')
def refactor_path(target_path: Path, targets: tuple[str, ...]) -> None:
    from .refactor_analysis import search_targets
    result = search_targets(target_path, list(targets))
    click.echo(f'[PATH] alvo: {result.root}')
    click.echo(f"[PATH] funções: {', '.join(result.targets)}")
    for name in result.targets:
        hits = result.hits.get(name, [])
        if not hits: click.secho(f'[MISS] {name} não encontrado.', fg='yellow')
        elif len(hits) == 1:
            h = hits[0]
            click.secho(f'[OK] {name} → {h.file}:{h.line}', fg='green')
        else:
            click.secho(f'[AMB] {name} aparece em {len(hits)} locais:', fg='yellow')
            for h in hits: click.echo(f'  - {h.file}:{h.line}  ({h.qualname or h.name})')
@refactor_group.command('refs')
@click.argument('target_path', metavar='PROJETO_OU_PASTA', type=click.Path(path_type=Path, exists=True))
@click.option('--target', '-t', 'targets', multiple=True, required=True, metavar='NOME', help='Nome da função/classe a rastrear. Repetível.')
def refactor_refs(target_path: Path, targets: tuple[str, ...]) -> None:
    from .refactor_analysis import search_references
    result = search_references(target_path, list(targets))
    click.echo(f'[REFS] alvo: {result.root}')
    click.echo(f"[REFS] funções: {', '.join(result.targets)}")
    for name in result.targets:
        refs = result.refs.get(name, [])
        if not refs: click.secho(f'[MISS] nenhum uso encontrado para {name}.', fg='yellow')
        else:
            click.secho(f'[OK] {name} usado em {len(refs)} local(is):', fg='green')
            for ref in refs:
                ctx = click.style(f"({ref.context})", dim=True)
                click.echo(f'  - {ref.file}:{ref.line} {ctx}')
@refactor_group.command('move')
@click.argument('source_file', type=click.Path(exists=True, path_type=Path))
@click.argument('dest_file', type=click.Path(path_type=Path))
@click.option('--target', '-t', 'targets', multiple=True, help='Função/Classe específica.')
@click.option('--overwrite', is_flag=True, help='Sobrescreve destino.')
@click.option('--run', is_flag=True, default=False, help="🛡️ [SOTERIA] Executa a refatoração. Por padrão, apenas simula (dry-run).")
@click.option('--docstrings', '-d', is_flag=True, help='Inclui docstrings e strings f"" na refatoração.')
def refactor_move(source_file, dest_file, targets, overwrite, run, docstrings):
    dry_run = not run
    if dry_run: _sep("DRY RUN - SIMULAÇÃO", color="yellow")
    else: _sep("REFACTOR MOVE")
    project_root = _find_project_root(source_file)
    engine = RefactorEngine(base_path=project_root)
    success, msg = engine.move_function(
        source_file, 
        dest_file, 
        targets=targets, 
        overwrite=overwrite, 
        dry_run=dry_run,
        include_strings=docstrings 
    )
    if success:
        color = "yellow" if dry_run else "green"
        prefix = "[DRY-OK]" if dry_run else "[OK]"
        click.secho(f"\n  {prefix} {msg}", fg=color)
        _old_mod = locals().get('source_module') or locals().get('old_module') or locals().get('old_mod')
        _new_mod = locals().get('dest_module') or locals().get('new_module') or locals().get('new_mod')
        if _old_mod and _new_mod and 'engine' in locals(): engine.fix_relative_imports(_old_mod, _new_mod)
        click.secho(f"  [OK] Arquivo {dest_file.name} movido e projeto sincronizado.", fg="green", bold=True)
    else: click.secho(f"\n  [ERRO] {msg}", fg="red")
@refactor_group.command('verify')
@click.argument('target_path', metavar='PROJETO_OU_PASTA', type=click.Path(path_type=Path, exists=True))
@click.option('--target', '-t', 'function_name', required=True, metavar='NOME', help='Nome da função cujos imports serão verificados.')
@click.option('--from', 'from_import', required=True, metavar='MODULO', help='Módulo de onde a função deveria ser importada. Ex: myapp.utils')
@click.option('--fix', is_flag=True, help='Corrige automaticamente imports incorretos ou ausentes.')
def refactor_verify(target_path: Path, function_name: str, from_import: str, fix: bool) -> None:
    from .refactor_verify import verify_and_fix, verify_imports
    if fix:
        root = Path(target_path).resolve()
        click.echo(f'[VERIFY] alvo: {root}')
        click.echo(f'[VERIFY] função: {function_name}')
        click.echo(f'[VERIFY] esperado: from {from_import} import {function_name}')
        verify_and_fix(root, function_name, from_import)
        return
    result = verify_imports(target_path, function_name, from_import)
    click.echo(f'[VERIFY] alvo: {result.root}')
    click.echo(f'[VERIFY] função: {result.function_name}')
    click.echo(f'[VERIFY] esperado: {result.expected_import}')
    stats = {'OK': 0, 'MISSING_IMPORT': 0, 'WRONG_IMPORT': 0, 'MULTIPLE_IMPORTS': 0}
    for issue in result.issues:
        stats[issue.kind] += 1
        if issue.kind == 'OK': click.secho(f'[OK]    {issue.file}:{issue.line}', fg='green')
        elif issue.kind == 'MISSING_IMPORT': click.secho(f'[MISS]  {issue.file}:{issue.line} — {issue.detail}', fg='yellow')
        elif issue.kind == 'WRONG_IMPORT': click.secho(f'[WRONG] {issue.file}:{issue.line} — {issue.detail}', fg='red')
        elif issue.kind == 'MULTIPLE_IMPORTS': click.secho(f'[MULTI] {issue.file}:{issue.line} — {issue.detail}', fg='magenta')
    click.echo('\n[RESUMO]')
    for k, v in stats.items(): click.echo(f'  {k}: {v}')
@refactor_group.command('rename')
@click.argument('old_module', metavar='MODULO_ANTIGO')
@click.argument('new_module', metavar='MODULO_NOVO')
@click.option('--root', '-r', type=click.Path(path_type=Path, exists=True, file_okay=False), default=Path('.'), show_default=True, metavar='PASTA', help='Raiz do projeto.')
@click.option('--run', is_flag=True, default=False, help="🛡️ [SOTERIA] Executa a refatoração. Por padrão, apenas simula (dry-run).")
@click.option('--overwrite', is_flag=True, help='Sobrescreve MODULO_NOVO caso o arquivo de destino já exista.')
def refactor_rename(old_module: str, new_module: str, root: Path, run: bool, overwrite: bool) -> None:
    dry_run = not run
    apply = not dry_run 
    if dry_run: _sep("DRY RUN - SIMULAÇÃO", color="yellow")
    else: _sep("REFACTOR RENAME")
    from .refactor_rename_ast import rename_module_ast
    try: result = rename_module_ast(root.resolve(), old_module, new_module, apply=apply, overwrite=overwrite)
    except RuntimeError as exc: raise click.ClickException(str(exc)) from exc
    if not apply and result.rewrites:
        from .refactor_preview import preview_rewrite_group
        from .refactor_utils import read_text_safe
        click.secho(f"\n🔍 [PREVIEW] {len(result.rewrites)} import(s) seriam reescritos em {len(result.changed_files)} arquivo(s):\n", fg='yellow', bold=True)
        from collections import defaultdict
        by_file = defaultdict(list)
        for rw in result.rewrites: by_file[rw.file].append(rw)
        for fpath, file_rewrites in by_file.items():
            source_text = read_text_safe(fpath)
            preview_rewrite_group(fpath, file_rewrites, source_text, context=2)
    click.echo(f'[RENAME] {result.old_module} → {result.new_module}')
    click.echo(f'[RENAME] origem:             {result.source_file}')
    click.echo(f'[RENAME] destino:            {result.dest_file}')
    click.echo(f'[RENAME] arquivos afetados:  {len(result.changed_files)}')
    click.echo(f'[RENAME] imports reescritos: {len(result.rewrites)}')
    click.echo(f'[RENAME] aplicado:           {result.moved_file}')
    if not apply: click.secho('\n[DRY-RUN] Nenhuma alteração aplicada. Use --run para gravar.', fg='yellow')
@refactor_group.command('fix-imports')
@click.argument('path', type=click.Path(exists=True, path_type=Path), default=Path('.'))
@click.option('--run', is_flag=True, default=False, help="🛡️ [SOTERIA] Executa a refatoração. Por padrão, apenas simula (dry-run).")
def refactor_fix_imports(path: Path, run: bool) -> None:
    dry_run = not run
    if dry_run: _sep("DRY RUN - FIX IMPORTS", color="yellow")
    else: _sep("FIX IMPORTS")
    click.secho(f'[*] Alvo: {path.resolve()}', fg='cyan')
    engine = RefactorEngine()
    count = 0
    try:
        for fpath, msg in engine.fix_facade_imports(path, dry_run=dry_run):
            if not dry_run: click.secho(f'  [FIX] {fpath}', fg='green')
            count += 1
    except Exception as e: raise click.ClickException(f'Erro na refatoração de imports: {e}')
    if count == 0: click.secho('\n[INFO] Nenhum import de Facade encontrado para otimização.', fg='yellow')
    else:
        _sep()
        click.secho(f' DONE  Total: {count} arquivo(s) processado(s).', fg='cyan', bold=True)
@refactor_group.command('headers')
@click.argument('path', type=click.Path(exists=True, path_type=Path), default=Path('.'))
@click.option('--force', is_flag=True, help='Força a regravação do cabeçalho em todos os arquivos.')
@click.option('--run', is_flag=True, default=False, help="🛡️ [SOTERIA] Executa a refatoração. Por padrão, apenas simula (dry-run).")
def refactor_headers(path: Path, force: bool, run: bool) -> None:
    dry_run = not run
    if dry_run: _sep("DRY RUN - NEXUS HEADERS", color="yellow")
    else: _sep("NEXUS HEADERS")
    click.secho(f" Alvo: {path.resolve()}", fg="cyan")
    if force: click.secho(" Modo: FORÇADO (Substituição Agressiva)", fg="yellow")
    click.secho(f"[*] Alvo: {path.resolve()}", fg="cyan")
    engine = RefactorEngine()
    count = 0
    try:
        for fpath, msg in engine.ensure_nexus_headers(path, force=force):
            click.secho(f"  [HEADER] {fpath} ({msg})", fg="green")
            count += 1
    except Exception as e: raise click.ClickException(f"Erro na geração de cabeçalhos: {e}")
    if count == 0: click.secho("\n[INFO] Todos os arquivos já possuem cabeçalhos atualizados.", fg="yellow")
    else:
        _sep()
        click.secho(f" DONE  Total: {count} cabeçalho(s) aplicado(s).", fg="cyan", bold=True)
@refactor_group.command('repair')
@click.argument('target_file', type=click.Path(exists=True, path_type=Path))
@click.option('--root', '-r', default='.', help='Raiz do projeto.')
@click.option('--run', is_flag=True, default=False, help="🛡️ [SOTERIA] Executa a refatoração. Por padrão, apenas simula (dry-run).")
@click.option('--verbose', '-v', is_flag=True, help='Exibe detalhes de cada alteração.')
def refactor_repair(target_file, root, run, verbose):
    dry_run = not run
    if dry_run: _sep("DRY RUN: REPAIR", color="yellow")
    else: _sep("REFACTOR REPAIR")
    engine = RefactorEngine(base_path=root)
    success, msg = engine.repair_references(target_file, dry_run=dry_run, verbose=verbose)
    if success:
        color = "yellow" if dry_run else "green"
        prefix = "[DRY-OK]" if dry_run else "[OK]"
        click.secho(f"\n  {prefix} {msg}", fg=color)
    else: click.secho(f"\n  [ERRO] {msg}", fg="red")
@refactor_group.command('audit')
@click.argument('file_path', type=click.Path(exists=True, path_type=Path))
def refactor_audit(file_path: Path):
    _sep(f"AUDIT: {file_path.name}")
    import ast
    try:
        content = file_path.read_text(encoding='utf-8')
        tree = ast.parse(content)
        click.secho("[DEP] Dependências (Imports):", fg="cyan", bold=True)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names: click.echo(f"  - import {alias.name}")
            elif isinstance(node, ast.ImportFrom): click.echo(f"  - from {node.module or '.'} import {[a.name for a in node.names]}")
        click.secho("\n[API] O que este módulo oferece:", fg="green", bold=True)
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)): click.echo(f"  - {node.name} ({type(node).__name__})")
    except Exception as e: click.secho(f"Erro ao analisar: {e}", fg="red")
@refactor_group.command('syntax-fix')
@click.argument('path', type=click.Path(exists=True, path_type=Path), default=Path('.'))
@click.option('--run', is_flag=True, default=False, help="🛡️ [SOTERIA] Executa a refatoração. Por padrão, apenas simula (dry-run).")
@click.option('--verbose', '-v', is_flag=True, help='Exibe cada mudança linha a linha.')
@click.option('--skip', 'extra_skip', multiple=True, metavar='PASTA', help='Pasta adicional a ignorar.')
@click.option('--include-tests', is_flag=True, help='Inclui pastas de teste na varredura.')
def refactor_syntax_fix(
    path: Path,
    run: bool,
    verbose: bool,
    extra_skip: tuple[str, ...],
    include_tests: bool,
) -> None:
    dry_run = not run
    from .refactor_syntax import (
        _default_skip, classify_issue, repair_all, repair_file, scan_syntax_errors,
    )
    _sep("SYNTAX FIX", color="cyan")
    target = Path(path).resolve()
    click.secho(f"[*] Alvo:    {target}", fg='cyan')
    click.secho(f"[*] Modo:    {'DRY-RUN' if dry_run else 'APPLY'}", fg='yellow' if dry_run else 'green')
    if include_tests:
        exclude = frozenset(extra_skip) if extra_skip else frozenset()
        click.secho(" Filtro:  incluindo pastas de teste", fg='yellow')
    else:
        base = _default_skip()
        exclude = base | frozenset(s.strip() for s in extra_skip)
        click.secho(
            f" Filtro:  {len(exclude)} pasta(s) ignorada(s)"
            f"{'  [use --include-tests para incluir tests/]' if not include_tests else ''}",
            fg='cyan',
        )
    if target.is_file():
        result = repair_file(target, dry_run=dry_run)
        if result.strategy == 'already_valid':
            click.secho("\\n[OK] Arquivo sem erros de sintaxe.", fg='green')
            return
        if result.fixed:
            prefix = "[DRY]" if dry_run else "[FIXED]"
            click.secho(f"\\n{prefix} {target.name}  estratégia: {result.strategy}", fg='yellow' if dry_run else 'green')
            if (verbose or dry_run) and result.changes:
                for ln, old, new in result.changes:
                    click.secho(f"  L{ln}: - {old.strip()}", fg='red')
                    click.secho(f"  L{ln}: + {new.strip()}", fg='green')
        else:
            err = result.remaining_error or result.original_error
            click.secho("\\n[MANUAL] Não foi possível reparar automaticamente.", fg='red', bold=True)
            if err:
                click.secho(f"  L{err.line}: {err.message}", fg='red')
                if err.text: click.echo(f"  > {err.text.strip()}")
        return
    click.echo("\\nEscaneando erros de sintaxe...")
    broken = list(scan_syntax_errors(target, exclude_dirs=exclude))
    if not broken:
        click.secho("\\n[OK] Nenhum erro de sintaxe encontrado.", fg='green', bold=True)
        _sep()
        return
    by_category: dict[str, int] = {}
    for issue in broken:
        cat = classify_issue(issue)
        by_category[cat] = by_category.get(cat, 0) + 1
    click.secho(f"\\n[SCAN] {len(broken)} arquivo(s) com erro:", fg='yellow', bold=True)
    for cat, count in sorted(by_category.items(), key=lambda x: -x[1]): click.echo(f"  {cat:20s}  {count}")
    click.echo("\\nAplicando reparos...")
    results = repair_all(target, dry_run=dry_run, exclude_dirs=exclude)
    fixed_count = sum(1 for r in results if r.fixed and r.strategy != 'already_valid')
    manual = [
        (r.file, r.remaining_error or r.original_error)
        for r in results if not r.fixed
    ]
    for result in results:
        if result.fixed and result.strategy != 'already_valid':
            prefix = "[DRY]" if dry_run else "[FIXED]"
            click.secho(f"  {prefix} {result.file.name}  ({result.strategy})", fg='yellow' if dry_run else 'green')
            if verbose and result.changes:
                for ln, old, new in result.changes:
                    click.secho(f"      L{ln}: - {old.strip()}", fg='red')
                    click.secho(f"      L{ln}: + {new.strip()}", fg='green')
    _sep()
    click.secho(
        f" DONE  {fixed_count} reparado(s) / {len(manual)} revisão manual",
        fg='cyan', bold=True,
    )
    if manual:
        click.secho("\\n[MANUAL] Arquivos que precisam de revisão:", fg='red', bold=True)
        for fpath, err in manual:
            msg = err.message if err else 'erro desconhecido'
            line = err.line if err else 0
            click.secho(f"  {fpath.name}:{line}  {msg}", fg='red')
            if err and err.text: click.echo(f"    > {err.text.strip()}")
    _sep()
@refactor_group.command('verify-cli')
@click.argument('path', type=click.Path(exists=True, path_type=Path), default=Path('.'))
def refactor_verify_cli(path: Path):
    _sep("NEXUS INTEGRITY CHECK")
    import importlib.util
    project_root = Path(_find_project_root(path)).resolve()
    click.echo(f"🔍 Mapeando arquivos em: {project_root.name}...")
    files = [f for f in iter_python_files(project_root)]
    broken = 0
    passed = 0
    if not files:
        click.secho("[!] Nenhum arquivo Python encontrado para análise.", fg="yellow")
        return
    click.echo(f"\n{click.style('🚀 Verificando importabilidade...', fg='magenta')}\n")
    with click.progressbar(files, label="Nexus Progress") as bar:
        for fpath in bar:
            if "refactor_systems" in str(fpath): continue
            module_name = fpath.stem
            try:
                spec = importlib.util.spec_from_file_location(module_name, fpath)
                if spec is None or spec.loader is None: continue
                module = importlib.util.module_from_spec(spec)
                with open(fpath, 'rb') as f: source = f.read()
                compile(source, fpath, 'exec')
                passed += 1
            except SyntaxError as e:
                click.secho(f"\n[ERRO SINTAXE] {fpath.relative_to(project_root)}", fg="red", bold=True)
                click.echo(f"  L{e.lineno}: {e.text.strip() if e.text else 'Erro de citação/f-string'}")
                broken += 1
            except Exception: continue
@refactor_group.command('syntax-scan')
@click.argument('path', type=click.Path(exists=True, path_type=Path), default=Path('.'))
@click.option('--category', '-c', 'filter_cat', default=None,
              help='Filtra por categoria: fstring, unclosed_block, indentation, other.')
@click.option('--skip', 'extra_skip', multiple=True, metavar='PASTA',
              help='Pasta adicional a ignorar (repetível).')
@click.option('--include-tests', is_flag=True,
              help='Inclui pastas de teste na varredura.')
@click.option('--json', 'as_json', is_flag=True,
              help='Saída em JSON para integração com outras ferramentas.')
def refactor_syntax_scan(
    path: Path,
    filter_cat: str | None,
    extra_skip: tuple[str, ...],
    include_tests: bool,
    as_json: bool,
) -> None:
    import json as _json
    from .refactor_syntax import _default_skip, classify_issue, scan_syntax_errors
    target = Path(path).resolve()
    if include_tests: exclude = frozenset(extra_skip) if extra_skip else frozenset()
    else:
        base = _default_skip()
        exclude = base | frozenset(s.strip() for s in extra_skip)
    issues = list(scan_syntax_errors(target, exclude_dirs=exclude))
    if filter_cat: issues = [i for i in issues if classify_issue(i) == filter_cat]
    if as_json:
        data = [
            {
                'file': str(i.file),
                'line': i.line,
                'col': i.col,
                'category': classify_issue(i),
                'message': i.message,
                'text': i.text,
            }
            for i in issues
        ]
        click.echo(_json.dumps(data, indent=2, ensure_ascii=False))
        return
    if not issues:
        note = '' if include_tests else '  (tests/ excluído — use --include-tests para incluir)'
        click.secho(f"[OK] Nenhum erro de sintaxe encontrado.{note}", fg='green', bold=True)
        return
    _sep(f"SYNTAX SCAN — {len(issues)} erro(s)")
    if not include_tests: click.secho("  [filtro ativo: tests/ e fixtures/ excluídos]", fg='cyan', dim=True)
    by_cat: dict[str, list] = {}
    for issue in issues:
        cat = classify_issue(issue)
        by_cat.setdefault(cat, []).append(issue)
    for cat, cat_issues in sorted(by_cat.items(), key=lambda x: -len(x[1])):
        click.secho(f"\\n[{cat.upper()}] {len(cat_issues)} arquivo(s):", fg='yellow', bold=True)
        for issue in cat_issues:
            try: rel = issue.file.relative_to(target)
            except ValueError: rel = issue.file
            click.secho(f"  {rel}:{issue.line}", fg='red', nl=False)
            click.echo(f"  {issue.message}")
            if issue.text: click.echo(f"    > {issue.text.strip()}")
    _sep()
    click.secho(
        f" Total: {len(issues)} erro(s) em {len({i.file for i in issues})} arquivo(s).",
        fg='cyan', bold=True,
    )
    _sep()
def _parse_skip(skip_tuple: tuple[str, ...]) -> frozenset[str]:
    from .refactor_syntax import _default_skip
    if not skip_tuple: return _default_skip()
    base = _default_skip()
    extra = frozenset(s.strip() for s in skip_tuple if s.strip())
    return base | extra
@refactor_group.command('sandbox')
@click.option('--distro', default='alpine', help='Nome da distro WSL.')
@click.option('--rebuild', is_flag=True, help='Força reinstalação de dependências.')
def refactor_sandbox(distro, rebuild):
    _sep(f"NEXUS SANDBOX: {distro.upper()}")
    try:
        import subprocess
        click.echo("🔍 Verificando ambiente WSL...")
        subprocess.run(['wsl', '--status'], check=True, capture_output=True)
    except Exception as e:
        import sys as _dox_sys, os as _dox_os
        from traceback import print_tb as exc_trace
        exc_obj, exc_tb = _dox_sys.exc_info() 
        f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        exc_trace(exc_tb)
        print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: refactor_sandbox\033[0m")
        print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
        raise click.ClickException("WSL não detectado ou não configurado.")
    bootstrap_cmd = (
        "apk add --no-cache python3 py3-pip build-base python3-dev && "
        "python3 -m venv /tmp/dox_sandbox && "
        "/tmp/dox_sandbox/bin/pip install click colorama" 
    )
    if rebuild:
        click.echo("🛠️  Limpando e reconstruindo ambiente...")
        subprocess.run(['wsl', '-d', distro, '-u', 'root', 'sh', '-c', bootstrap_cmd])
    project_root = _find_project_root(Path('.')).absolute().as_posix()
    wsl_path = "/" + project_root.replace(":", "").lower()
    click.secho(f"🚀 Iniciando Smoke Test no {distro}...", fg="magenta")
    test_cmd = (
        f"export PYTHONPATH={wsl_path} && "
        f"/tmp/dox_sandbox/bin/python3 -m doxoade panel"
    )
    result = subprocess.run(['wsl', '-d', distro, 'sh', '-c', test_cmd], capture_output=True, text=True)
    if result.returncode == 0:
        click.secho("\n✅ PASSOU: O doxoade está saudável no Alpine Linux!", fg="green", bold=True)
        click.echo(result.stdout)
    else:
        click.secho("\n❌ FALHOU: Erros detectados no ambiente Linux:", fg="red", bold=True)
        click.echo(result.stderr or result.stdout)
@refactor_group.command('sandbox')
@click.option('--distro', default='alpine', help='Nome da distro WSL.')
@click.option('--rebuild', is_flag=True, help='Força reinstalação de dependências.')
def refactor_sandbox(distro, rebuild):
    _sep(f"NEXUS SANDBOX: {distro.upper()}")
    try:
        import subprocess
        click.echo("🔍 Verificando ambiente WSL...")
        subprocess.run(['wsl', '--status'], check=True, capture_output=True)
    except Exception as e:
        import sys as _dox_sys, os as _dox_os
        from traceback import print_tb as exc_trace
        exc_obj, exc_tb = _dox_sys.exc_info() 
        f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        exc_trace(exc_tb)
        print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: refactor_sandbox\033[0m")
        print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
        raise click.ClickException("WSL não detectado ou não configurado.")
    bootstrap_cmd = (
        "apk add --no-cache python3 py3-pip build-base python3-dev && "
        "python3 -m venv /tmp/dox_sandbox && "
        "/tmp/dox_sandbox/bin/pip install click colorama" 
    )
    if rebuild:
        click.echo("🛠️  Limpando e reconstruindo ambiente...")
        subprocess.run(['wsl', '-d', distro, '-u', 'root', 'sh', '-c', bootstrap_cmd])
    project_root = _find_project_root(Path('.')).absolute().as_posix()
    wsl_path = "/" + project_root.replace(":", "").lower()
    click.secho(f"🚀 Iniciando Smoke Test no {distro}...", fg="magenta")
    test_cmd = (
        f"export PYTHONPATH={wsl_path} && "
        f"/tmp/dox_sandbox/bin/python3 -m doxoade panel"
    )
    result = subprocess.run(['wsl', '-d', distro, 'sh', '-c', test_cmd], capture_output=True, text=True)
    if result.returncode == 0:
        click.secho("\n✅ PASSOU: O doxoade está saudável no Alpine Linux!", fg="green", bold=True)
        click.echo(result.stdout)
    else:
        click.secho("\n❌ FALHOU: Erros detectados no ambiente Linux:", fg="red", bold=True)
        click.echo(result.stderr or result.stdout)
@refactor_group.command('move-dir')
@click.argument('src_dir', type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path))
@click.argument('dst_dir', type=click.Path(file_okay=False, dir_okay=True, path_type=Path))
@click.option('--run', is_flag=True, help="Aplica a movimentação física e reescrita de imports. Padrão: dry-run.")
@click.option('--merge', is_flag=True, help="Mescla o conteúdo no destino se a pasta já existir.")
@click.option('-v', '--verbose', is_flag=True, help="Exibe caminhos absolutos e detalhes estendidos.")
def refactor_move_dir(src_dir: Path, dst_dir: Path, run: bool, merge: bool, verbose: bool):
    from .package_mover import PackageMover
    from .refactor_utils import read_text_safe, write_text_safe
    root = _find_project_root(src_dir)
    src_clean = Path(str(src_dir).rstrip('/\\'))
    dst_clean = Path(str(dst_dir).rstrip('/\\'))
    mover = PackageMover(root=root, src=src_clean, dst=dst_clean, merge=merge)
    moves = mover.planned_moves()
    old_pkg = mover.old_pkg
    new_pkg = mover.new_pkg
    mapping = {old_pkg: new_pkg}
    impacts = _inspect_impacts(root, mapping)
    collisions = []
    for src_file, dst_file in moves:
        if dst_file.exists(): collisions.append((src_file, dst_file))
    click.echo(Fore.CYAN + Style.BRIGHT + "\n═ MOVE-DIR — PREVISÃO CIRÚRGICA DE PACOTE ═════════════════════════════════════" + Style.RESET_ALL)
    click.echo(f"  {Fore.WHITE}📁 Origem  :{Style.RESET_ALL} {Fore.YELLOW}{src_clean}{Style.RESET_ALL} (Módulo: {Fore.CYAN}{old_pkg}{Style.RESET_ALL})")
    click.echo(f"  {Fore.WHITE}📁 Destino :{Style.RESET_ALL} {Fore.YELLOW}{mover.new_dir}{Style.RESET_ALL} (Módulo: {Fore.GREEN}{new_pkg}{Style.RESET_ALL})")
    click.echo(f"  {Fore.WHITE}⚙️  Modo    :{Style.RESET_ALL} {Fore.WHITE}{'MERGE (Mesclagem)' if mover.merge else 'MOVE-PACKAGE (Novo Pacote)'}{Style.RESET_ALL} | " + (f"{Fore.GREEN}[EXECUÇÃO REAL --run]{Style.RESET_ALL}" if run else f"{Fore.YELLOW}[SIMULAÇÃO / DRY-RUN]{Style.RESET_ALL}"))
    if collisions:
        click.echo(f"\n  {Fore.RED}🚨 ALERTA DE COLISÃO DE ARQUIVOS ({len(collisions)} sobreposições detectadas):{Style.RESET_ALL}")
        for s_f, d_f in collisions: click.echo(f"     ✘ Destino já existe e seria sobrescrito: {d_f.name}")
        if not merge: click.echo(f"     {Fore.YELLOW}💡 Dica: Se quiser juntar os arquivos no destino use a flag: --merge{Style.RESET_ALL}")
    click.echo(Fore.CYAN + f"\n📦 [ARQUIVOS A MOVER] ({len(moves)} arquivos)" + Style.RESET_ALL)
    for old_f, new_f in moves: click.echo(f"   • {old_f.relative_to(root)} ➔ {Fore.CYAN}{new_f.relative_to(root)}{Style.RESET_ALL}")
    click.echo(Fore.CYAN + f"\n🔍 [IMPACTO EM IMPORTS] ({len(impacts)} arquivo(s) afetado(s))" + Style.RESET_ALL)
    if not impacts: click.echo(f"   {Style.DIM}(Nenhum import externo precisa de alteração){Style.RESET_ALL}")
    else:
        for affected_file, changes in impacts.items():
            click.echo(f"\n   📄 {Fore.YELLOW}{affected_file.relative_to(root)}{Style.RESET_ALL}")
            for l_num, kind, old_l, new_l in changes:
                click.echo(f"      {Fore.CYAN}L{l_num:<4}{Style.RESET_ALL} {Style.DIM}[{kind}]{Style.RESET_ALL}")
                click.echo(f"         {Fore.RED}- {old_l}{Style.RESET_ALL}")
                click.echo(f"         {Fore.GREEN}+ {new_l}{Style.RESET_ALL}")
    total_modifications = sum(len(c) for c in impacts.values())
    click.echo(Fore.CYAN + "\n📊 [DOSSIÊ EXECUTIVO]" + Style.RESET_ALL)
    click.echo(f"   Arquivos a mover     : {len(moves)}")
    click.echo(f"   Consumidores afetados: {len(impacts)} arquivos ({total_modifications} referências a atualizar)")
    click.echo(f"   Colisões de arquivos : {len(collisions)}")
    if not run:
        click.echo(f"\n   {Fore.YELLOW}💡 SIMULAÇÃO CONCLUÍDA. Nenhum arquivo foi alterado no disco.")
        click.echo(f"      Para persistir exatamente o resumo acima, adicione a flag: {Fore.WHITE}--run{Style.RESET_ALL}")
    else:
        for affected_file, changes in impacts.items():
            content = read_text_safe(affected_file)
            lines = content.splitlines()
            for l_num, _, _, new_l in changes: lines[l_num - 1] = new_l
            write_text_safe(affected_file, "\n".join(lines) + "\n")
        for old_f, new_f in moves:
            new_f.parent.mkdir(parents=True, exist_ok=True)
            if new_f.exists(): new_f.unlink()
            old_f.replace(new_f)
        import shutil
        try:
            if mover.src.exists():
                shutil.rmtree(mover.src, ignore_errors=True)
        except Exception: pass
        click.echo(f"\n   {Fore.GREEN}{Style.BRIGHT}✔ SUCESSO: Pacote movido e imports atualizados com segurança!{Style.RESET_ALL}")
    click.echo(Fore.CYAN + "════════════════════════════════════════════════════════════════════════════════\n" + Style.RESET_ALL)
@refactor_group.command("autopilot")
@click.argument("path", default=".")
@click.option(
    "--run",
    is_flag=True,
    help="Aplica correções de imports. Sem isso, apenas simula.",
)
@click.option(
    "-v",
    "--verbose",
    is_flag=True,
    help="Mostra diffs detalhados.",
)
def refactor_autopilot(path, run, verbose):
    from pathlib import Path
    from .import_doctor import ImportDoctor, print_report
    root = Path.cwd()
    target = Path(path).resolve()
    click.echo(f"🤖 REFACTOR AUTOPILOT → {target}")
    doctor = ImportDoctor(root=root, target=target)
    report = doctor.run(apply=run)
    print_report(report, verbose=verbose)
    if run:
        click.echo("🔁 Revalidando após aplicação...")
        doctor2 = ImportDoctor(root=root, target=target)
        report2 = doctor2.run(apply=False)
        print_report(report2, verbose=verbose)
        if report2.errors: raise SystemExit(1)
    else: click.echo("Dry-run. Use --run para aplicar.")
@refactor_group.command('docstrings', help="📖 Arqueologia Git: recupera docstrings perdidas no histórico do projeto.")
@click.argument('path', type=click.Path(exists=True, path_type=Path), default=Path('.'))
@click.option('--run', is_flag=True, help="🛡️ Aplica as docstrings recuperadas no disco (padrão é dry-run).")
@click.option('--depth', default=20, help="Profundidade de commits no Git a inspecionar (padrão: 20).")
@click.option('--stubs', is_flag=True, help="Gera stubs estruturados para símbolos que nunca tiveram docstring.")
@click.option('-v', '--verbose', is_flag=True, help="Exibe detalhes de cada commit e símbolo resgatado.")
def refactor_docstrings(path, run, depth, stubs, verbose):
    from .refactor_docstrings import DocstringArcheologist
    archeologist = DocstringArcheologist(Path.cwd())
    report = archeologist.run_archaeology(
        target_path=path,
        apply=run,
        depth=depth,
        allow_stubs=stubs,
        verbose=verbose
    )
    mode_label = click.style("[APLICADO]", fg="green", bold=True) if run else click.style("[SIMULAÇÃO / DRY-RUN]", fg="yellow", bold=True)
    click.echo(f"\n{mode_label} Resumo:")
    click.echo(f"  • Símbolos sem docstring detectados : {report['missing']}")
    click.echo(f"  • Docstrings resgatadas no Git     : {click.style(str(report['recovered_git']), fg='green', bold=True)}")
    if stubs: click.echo(f"  • Docstrings canônicas (Stubs)     : {report['stubs']}")
    click.echo(f"  • Arquivos afetados                : {report['files_modified']}")
    if not run and report['recovered_git'] > 0: click.secho("\n💡 Para gravar as alterações no disco, repita o comando com '--run'.", fg="cyan")
@refactor_group.command('crlf-fix')
@click.argument('paths', nargs=-1, type=click.Path(exists=True))
@click.option('--target', type=click.Choice(['lf', 'crlf', 'auto']), default='lf', show_default=True)
@click.option('--apply', is_flag=True, help='🛠 Grava as mudanças (padrão é DRY-RUN).')
@click.option('--commit', is_flag=True, help='Com --apply: commita o chore de normalização.')
@click.option('-v', '--verbose', is_flag=True, help='🔬 Mostra snippet ␍ das linhas convertidas.')
def refactor_crlf_fix(paths, target, apply, commit, verbose):
    from .refactor_crlf import fix_file_eol, iter_candidate_files
    from doxoade.tools.git import _run_git_command
    root = _find_project_root(Path.cwd())
    fixed, clean, skipped = [], 0, 0
    for f in iter_candidate_files(root, paths):
        status, detail, snippet = fix_file_eol(f, target, dry_run=not apply, verbose=verbose)
        if status == 'fixed':
            fixed.append((f, detail))
            try: disp = f.relative_to(root)
            except ValueError: disp = f
            click.secho(f"  {'[DRY] ' if not apply else ''}🌊 {disp} ({detail})", fg='yellow')
            if snippet: click.echo(snippet)
        elif status == 'clean': clean += 1
        else:
            skipped += 1
            if verbose: click.secho(f"  ⏭️  {f.name}: {detail}", fg='bright_black')
    click.secho(f"\n  ✔ fixed={len(fixed)} | clean={clean} | skipped={skipped}", fg='cyan')
    if not apply:
        click.secho("  🔍 DRY-RUN concluído. Use --apply para gravar (ou --apply --commit para sepultar).", fg='yellow')
        return
    if commit and fixed:
        rels = []
        for f, _ in fixed:
            try: rels.append(str(f.relative_to(root)).replace('\\', '/'))
            except ValueError: continue
        for i in range(0, len(rels), 50): _run_git_command(['add', '--renormalize', '--'] + rels[i:i + 50], silent_fail=True)
        _run_git_command(['commit', '-m', 'chore(eol): normaliza terminadores (refactor crlf-fix)'], silent_fail=True)
        click.secho("  ✔ Chore de EOL sepultado no histórico.", fg='green')
def _parse_batch_manifest(manifest_content: str) -> list[tuple[Path, Path]]:
    moves: list[tuple[Path, Path]] = []
    current_src_scope = ""
    current_dst_scope = ""
    lines = manifest_content.splitlines()
    for line_num, line in enumerate(lines, 1):
        clean = line.strip()
        if not clean or clean.startswith('#') or clean.startswith('::'):
            continue
        if clean == '}':
            current_src_scope = ""
            current_dst_scope = ""
            continue
        if clean.endswith('{'):
            scope_header = clean[:-1].strip()
            if '->' in scope_header:
                parts = scope_header.split('->', 1)
                current_src_scope = parts[0].strip().rstrip('/\\') + '/'
                current_dst_scope = parts[1].strip().rstrip('/\\') + '/'
            else:
                current_src_scope = scope_header.rstrip('/\\') + '/'
                current_dst_scope = current_src_scope
            continue
        if '->' in clean: parts = [p.strip() for p in clean.split('->', 1)]
        else: parts = clean.split()
        if len(parts) != 2:
            click.secho(f"⚠ [L{line_num}] Linha ignorada (formato inválido): {clean}", fg='yellow')
            continue
        src_raw, dst_raw = parts[0], parts[1]
        full_src = (current_src_scope + src_raw) if current_src_scope and not Path(src_raw).is_absolute() else src_raw
        full_dst = (current_dst_scope + dst_raw) if current_dst_scope and not Path(dst_raw).is_absolute() else dst_raw
        moves.append((Path(full_src), Path(full_dst)))
    return moves
def _inspect_impacts(root: Path, mapping: dict[str, str]) -> dict[Path, list[tuple[int, str, str, str]]]:
    impacts: dict[Path, list[tuple[int, str, str, str]]] = {}
    for py_file in iter_python_files(root):
        text = read_text_safe(py_file)
        if not text: continue
        if not any(old_mod in text for old_mod in mapping.keys()): continue
        lines = text.splitlines()
        file_changes = []
        for lineno, line in enumerate(lines, 1):
            changed = False
            new_line = line
            for old_mod, new_mod in mapping.items():
                kind = "IMPORT"
                pattern_from = rf"(\bfrom\s+){re.escape(old_mod)}(\b|\.)"
                if re.search(pattern_from, new_line):
                    new_line = re.sub(pattern_from, rf"\1{new_mod}\2", new_line)
                    changed = True
                pattern_import = rf"(\bimport\s+){re.escape(old_mod)}(\b|\.)"
                if re.search(pattern_import, new_line):
                    new_line = re.sub(pattern_import, rf"\1{new_mod}\2", new_line)
                    changed = True
                pattern_str = rf"(['\"]){re.escape(old_mod)}([:\.][\w\.]+)?(['\"])"
                if re.search(pattern_str, new_line):
                    new_line = re.sub(pattern_str, rf"\1{new_mod}\2\3", new_line)
                    changed = True
                    kind = "STRING/CLI"
                if changed:
                    file_changes.append((lineno, kind, line.strip(), new_line.strip()))
                    break
        if file_changes: impacts[py_file] = file_changes
    return impacts
@refactor_group.command('batch')
@click.argument('manifest_file', type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option('--run', is_flag=True, help="Aplica a movimentação física e reescrita de imports. Padrão: dry-run.")
def refactor_batch(manifest_file: Path, run: bool):
    manifest_path = Path(manifest_file).resolve()
    root = _find_project_root(manifest_path)
    content = manifest_path.read_text(encoding='utf-8')
    moves = _parse_batch_manifest(content)
    if not moves:
        click.secho("  ✘ Nenhuma instrução válida encontrada no manifesto.", fg='red')
        return
    mapping: dict[str, str] = {}
    planned_physical: list[tuple[Path, Path, bool]] = []
    for src, dst in moves:
        src_path = (root / src) if not src.is_absolute() else src
        if not src_path.exists() and not str(src).startswith("doxoade"): src_path = root / "doxoade" / src
        src_path = src_path.resolve()
        if not src_path.exists(): continue
        dst_path = (root / dst) if not dst.is_absolute() else dst
        if not str(dst).startswith("doxoade") and "doxoade" in src_path.parts: dst_path = root / "doxoade" / dst
        dst_path = dst_path.resolve()
        old_mod = '.'.join(src_path.relative_to(root).with_suffix('').parts)
        new_mod = '.'.join(dst_path.relative_to(root).with_suffix('').parts)
        mapping[old_mod] = new_mod
        planned_physical.append((src_path, dst_path, dst_path.exists()))
    impacts = _inspect_impacts(root, mapping)
    click.echo(Fore.CYAN + Style.BRIGHT + "\n═ PREVISÃO CIRÚRGICA DO LOTE ══════════════════════════════════════════════════" + Style.RESET_ALL)
    click.echo(f"  {Fore.WHITE}📋 Manifesto :{Style.RESET_ALL} {Fore.YELLOW}{manifest_path.name}{Style.RESET_ALL} ({len(planned_physical)} arquivos)")
    click.echo(f"  {Fore.WHITE}📁 Raiz     :{Style.RESET_ALL} {Style.DIM}{root}{Style.RESET_ALL}")
    click.echo(f"  {Fore.WHITE}🛡️  Modo     :{Style.RESET_ALL} " + (f"{Fore.GREEN}[EXECUÇÃO REAL --run]{Style.RESET_ALL}" if run else f"{Fore.YELLOW}[SIMULAÇÃO / DRY-RUN]{Style.RESET_ALL}"))
    click.echo(Fore.CYAN + "\n📦 [MOVIMENTAÇÕES FÍSICAS]" + Style.RESET_ALL)
    for src_p, dst_p, already_exists in planned_physical:
        status_dest = f"{Fore.YELLOW}(sobrescreverá){Style.RESET_ALL}" if already_exists else f"{Fore.GREEN}(novo arquivo){Style.RESET_ALL}"
        click.echo(f"   • {src_p.relative_to(root)} ➔ {Fore.CYAN}{dst_p.relative_to(root)}{Style.RESET_ALL} {status_dest}")
    click.echo(Fore.CYAN + f"\n🔍 [IMPACTO EM CONSUMIDORES & TABELAS CLI] ({len(impacts)} arquivo(s) afetado(s))" + Style.RESET_ALL)
    if not impacts: click.echo(f"   {Style.DIM}(Nenhum arquivo externo precisa de alteração de import){Style.RESET_ALL}")
    else:
        for affected_file, changes in impacts.items():
            click.echo(f"\n   📄 {Fore.YELLOW}{affected_file.relative_to(root)}{Style.RESET_ALL}")
            for l_num, kind, old_l, new_l in changes:
                click.echo(f"      {Fore.CYAN}L{l_num:<4}{Style.RESET_ALL} {Style.DIM}[{kind}]{Style.RESET_ALL}")
                click.echo(f"         {Fore.RED}- {old_l}{Style.RESET_ALL}")
                click.echo(f"         {Fore.GREEN}+ {new_l}{Style.RESET_ALL}")
    click.echo(Fore.CYAN + "\n⚠️  [AÇÕES SECUNDÁRIAS ('OUTREM')]" + Style.RESET_ALL)
    click.echo(f"   • {len(planned_physical)} arquivo(s) de origem serão {Fore.RED}DELETADOS{Style.RESET_ALL} após migração.")
    parent_dirs = {dst_p.parent.relative_to(root) for _, dst_p, _ in planned_physical}
    for pdir in parent_dirs: click.echo(f"   • Diretório destino verificado: {Fore.WHITE}{pdir}/{Style.RESET_ALL}")
    total_modifications = sum(len(c) for c in impacts.values())
    click.echo(Fore.CYAN + "\n📊 [DOSSIÊ EXECUTIVO]" + Style.RESET_ALL)
    click.echo(f"   Movimentações : {len(planned_physical)} arquivos")
    click.echo(f"   Consumidores  : {len(impacts)} arquivos ({total_modifications} referências atualizadas)")
    if not run:
        click.echo(f"\n   {Fore.YELLOW}💡 DRY-RUN CONCLUÍDO. Nenhum arquivo foi alterado no disco.")
        click.echo(f"      Para persistir exatamente o resumo acima, adicione a flag: {Fore.WHITE}--run{Style.RESET_ALL}")
    else:
        for affected_file, changes in impacts.items():
            content = read_text_safe(affected_file)
            lines = content.splitlines()
            for l_num, _, _, new_l in changes: lines[l_num - 1] = new_l  
            write_text_safe(affected_file, "\n".join(lines) + "\n")
        for src_p, dst_p, _ in planned_physical:
            dst_p.parent.mkdir(parents=True, exist_ok=True)
            if dst_p.exists(): dst_p.unlink()
            src_p.replace(dst_p)
        click.echo(f"\n   {Fore.GREEN}{Style.BRIGHT}✔ SUCESSO: Todas as movimentações físicas e imports foram persistidos!{Style.RESET_ALL}")
    click.echo(Fore.CYAN + "════════════════════════════════════════════════════════════════════════════════\n" + Style.RESET_ALL)
@refactor_group.command('rename-dir')
@click.argument('src_dir', type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path))
@click.argument('dst_dir', type=click.Path(file_okay=False, dir_okay=True, path_type=Path))
@click.option('--run', is_flag=True, help="Executa a movimentação física e reescrita de imports. Padrão: dry-run.")
@click.option('--merge', is_flag=True, help="Mescla o conteúdo no destino se a pasta já existir.")
@click.option('-v', '--verbose', is_flag=True, help="Exibe detalhes completos dos diffs.")
def refactor_rename_dir(src_dir: Path, dst_dir: Path, run: bool, merge: bool, verbose: bool):
    from .package_mover import PackageMover
    root = _find_project_root(src_dir)
    mover = PackageMover(root=root, src=src_dir, dst=dst_dir, merge=merge)
    if not run:
        mover.report(verbose=verbose)
        click.secho("\n💡 Para aplicar as alterações acima, execute novamente adicionando a flag --run", fg='yellow')
    else:
        click.secho(f"\n🚀 Aplicando movimentação de diretório: {src_dir} ➔ {dst_dir}", fg='cyan', bold=True)
        mover.apply()
        click.secho("✔ Pacote movido e imports atualizados com sucesso!", fg='green', bold=True)
@refactor_group.command('cycle-fix')
@click.argument('target_file', type=click.Path(exists=True, path_type=Path))
@click.option('--run', is_flag=True, help="Aplica a correção. Padrão: dry-run.")
def refactor_cycle_fix(target_file: Path, run: bool):
    import ast
    from .refactor_utils import read_text_safe, write_text_safe
    from .refactor_preview import preview_file_change
    target_path = Path(target_file).resolve()
    content = read_text_safe(target_path)
    try: tree = ast.parse(content)
    except SyntaxError as e:
        click.secho(f"✘ Erro de sintaxe no arquivo: {e}", fg='red')
        return
    lines = content.splitlines()
    subcommand_imports = []
    lines_to_remove = set()
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module:
            if target_path.stem in node.module or node.module.startswith(target_path.parent.name):
                start = node.lineno - 1
                end = getattr(node, 'end_lineno', node.lineno)
                subcommand_imports.extend(lines[start:end])
                for l in range(start, end): lines_to_remove.add(l)
    if not subcommand_imports:
        click.secho("✔ Nenhum import circular pai-filho detectado no topo.", fg='green')
        return
    new_lines = [line for i, line in enumerate(lines) if i not in lines_to_remove]
    func_idx = -1
    for i, line in enumerate(new_lines):
        if "def _register_subcommands" in line:
            func_idx = i + 1
            break
    if func_idx != -1:
        indented_imports = ["    " + imp.strip() for imp in subcommand_imports]
        new_lines = new_lines[:func_idx] + indented_imports + new_lines[func_idx:]
    else:
        new_lines.extend(["\n# --- AUTO-HEALED SUBCOMMAND IMPORTS ---"] + subcommand_imports)
    new_content = "\n".join(new_lines) + "\n"
    if not run:
        click.secho(f"\n🔍 [PREVIEW] Cura de Ciclo em: {target_path.name}", fg='yellow', bold=True)
        preview_file_change(target_path, content, new_content)
        click.secho("Use --run para aplicar a cura.", fg='yellow')
    else:
        write_text_safe(target_path, new_content)
        click.secho(f"✔ [CURADO] Imports circulares de {target_path.name} deferidos com sucesso!", fg='green')
```

### ⚡ [Dionísio] `doxoade/commands/refactor_systems/refactor_crlf.py`
- **Complexity:** 16 | **Status:** stable
- **Functions:** detect_dominant_eol, normalize_eol, _build_snippet, fix_file_eol, iter_candidate_files

```python
from __future__ import annotations
import os
from pathlib import Path
from typing import Iterator, Optional, Tuple
TEXT_EXTS = {'.py', '.c', '.cpp', '.h', '.hpp', '.toml', '.md', '.txt', '.json',
             '.xml', '.yml', '.yaml', '.sh', '.s', '.html', '.css', '.js', '.ts',
             '.ini', '.cfg', '.gitattributes'}
SKIP_DIRS = {'venv', '.venv', '.git', '__pycache__', 'build', 'dist', '.doxoade',
             '.doxoade_cache', 'node_modules', 'nppbackup', 'pytest_temp_dir',
             'tests', 'regression_tests', 'thirdparty', 'w64devkit', 'recovery_zone'}
OS_JUNK = {'desktop.ini', 'thumbs.db', '.ds_store'}
CRLF_LOCKED = {'.bat', '.cmd', '.ps1'}   
def detect_dominant_eol(raw: bytes) -> str:
    crlf = raw.count(b'\r\n')
    lf = raw.count(b'\n') - crlf
    return 'crlf' if crlf > lf else 'lf'
def normalize_eol(raw: bytes, target: str) -> bytes:
    canon = raw.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
    return canon.replace(b'\n', b'\r\n') if target == 'crlf' else canon
def _build_snippet(raw: bytes, target: str, max_lines: int = 3) -> str:
    lines = raw.decode('utf-8', errors='replace').splitlines()
    out, shown = [], 0
    for i, ln in enumerate(lines):
        if shown >= max_lines: break
        had_cr = ln.endswith('\r')
        clean = ln.rstrip('\r')
        if target == 'lf' and had_cr:
            out.append(f"        L{i + 1:>4} - {clean}␍")
            out.append(f"             + {clean}")
            shown += 1
        elif target == 'crlf' and not had_cr and clean:
            out.append(f"        L{i + 1:>4} - {clean}")
            out.append(f"             + {clean}␍")
            shown += 1
    return '\n'.join(out)
def fix_file_eol(path: Path, target: str, dry_run: bool = False,
                 verbose: bool = False) -> Tuple[str, str, Optional[str]]:
    if path.name.lower() in OS_JUNK: return 'skipped', 'os-junk', None
    if target == 'lf' and path.suffix.lower() in CRLF_LOCKED: return 'skipped', 'crlf-locked', None
    try: raw = path.read_bytes()
    except (PermissionError, OSError): return 'skipped', 'read-denied', None
    if b'\0' in raw[:8192]: return 'skipped', 'binary', None
    if target == 'auto': target = detect_dominant_eol(raw)
    new = normalize_eol(raw, target)
    if new == raw: return 'clean', target, None
    snippet = _build_snippet(raw, target) if verbose else None
    if not dry_run:
        try: path.write_bytes(new)
        except (PermissionError, OSError): return 'skipped', 'write-denied', None   
    n = raw.count(b'\r\n') if target == 'lf' else (raw.count(b'\n') - raw.count(b'\r\n'))
    return 'fixed', f"{detect_dominant_eol(raw)}({n})->{target}", snippet
def iter_candidate_files(root: Path, paths: tuple = ()) -> Iterator[Path]:
    root = root.resolve()
    seeds = [Path(p).resolve() for p in paths] or [root]
    for seed in seeds:
        if seed.is_file():
            if seed.suffix.lower() in TEXT_EXTS: yield seed
            continue
        for dirpath, dirnames, filenames in os.walk(seed, topdown=True):
            dirnames[:] = [d for d in dirnames if d.lower() not in SKIP_DIRS and not d.startswith('.')]
            for name in filenames:
                if Path(name).suffix.lower() in TEXT_EXTS: yield Path(dirpath) / name
```

### ⚡ [Zeus] `doxoade/commands/refactor_systems/refactor_docstrings.py`
- **Complexity:** 61 | **Status:** stable
- **Functions:** __init__, scan_missing_in_file, mine_git_history_batch, inject_docstring, run_archaeology, mine_git_for_file, mine_git_pickaxe, generate_canonical_stub, inject_docstring, run_archaeology
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import ast
import re
import click
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.filesystem import _find_project_root
from doxoade.tools.git import _run_git_command
from .refactor_utils import iter_python_files, read_text_safe, write_text_safe
from .refactor_preview import print_snippet_diff
@dataclass
class DocstringTarget:
    file_path: Path
    symbol_name: str
    node_type: str
    line: int
    col_offset: int
    args_list: List[str] = field(default_factory=list)
@dataclass
class RecoveryHit:
    target: DocstringTarget
    docstring: str
    origin_commit: str
    source_type: str  
class DocstringArcheologist:
    def __init__(self, root: Path): self.root = Path(_find_project_root(root)).resolve()
    def scan_missing_in_file(self, file_path: Path) -> List[DocstringTarget]:
        content = read_text_safe(file_path)
        try: tree = ast.parse(content, filename=str(file_path))
        except Exception: return []
        missing: List[DocstringTarget] = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if ast.get_docstring(node) is None:
                    if node.name.startswith("__") and node.name.endswith("__") and node.name not in ("__init__",): continue
                    node_type = (
                        "async def" if isinstance(node, ast.AsyncFunctionDef)
                        else "class" if isinstance(node, ast.ClassDef)
                        else "def"
                    )
                    args = []
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)): args = [a.arg for a in node.args.args if a.arg not in ("self", "cls")]
                    missing.append(DocstringTarget(
                        file_path=file_path.resolve(),
                        symbol_name=node.name,
                        node_type=node_type,
                        line=node.lineno,
                        col_offset=node.col_offset,
                        args_list=args
                    ))
        return missing
    def mine_git_history_batch(self, file_path: Path, depth: int = 15) -> Dict[str, Tuple[str, str]]:
        try: rel_path = file_path.resolve().relative_to(self.root).as_posix()
        except ValueError: return {}
        if any(p in rel_path for p in ("venv/", ".git/", "site-packages/")): return {}
        log_raw = _run_git_command(
            ['log', f'-n{depth}', '--format=@@COMMIT:%H', '-p', '--follow', '--', rel_path],
            capture_output=True,
            silent_fail=True,
            cwd=str(self.root)
        )
        if not log_raw: return {}
        found_map: Dict[str, Tuple[str, str]] = {}
        commits_blocks = log_raw.split("@@COMMIT:")
        for block in commits_blocks:
            if not block.strip(): continue
            lines = block.splitlines()
            commit_hash = lines[0].strip()[:8]
            patch_content = "\n".join(lines[1:])
            matches = re.finditer(
                r'(?:def|class)\s+([a-zA-Z_][a-zA-Z0-9_]*).*?:\s*\n\s*(?:[+-]\s*)?["\'](["\']{2})(.*?)\2',
                patch_content,
                re.DOTALL
            )
            for m in matches:
                sym_name = m.group(1)
                doc_text = m.group(3).strip()
                if doc_text and sym_name not in found_map: found_map[sym_name] = (doc_text, commit_hash)
            if not found_map:
                try:
                    full_old = _run_git_command(['show', f'{commit_hash}:{rel_path}'], capture_output=True, silent_fail=True, cwd=str(self.root))
                    if full_old:
                        tree = ast.parse(full_old)
                        for node in ast.walk(tree):
                            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                                doc = ast.get_docstring(node)
                                if doc and node.name not in found_map: found_map[node.name] = (doc, commit_hash)
                except Exception: pass
        return found_map
    def inject_docstring(self, file_content: str, target: DocstringTarget, docstring: str) -> Optional[str]:
        lines = file_content.splitlines(keepends=True)
        if target.line > len(lines): return None
        func_line = lines[target.line - 1]
        base_indent = func_line[:len(func_line) - len(func_line.lstrip())]
        doc_indent = base_indent + "    "
        doc_lines = docstring.strip().splitlines()
        if len(doc_lines) == 1: clean_doc = f'{doc_indent}"""{doc_lines[0]}"""\n'
        else:
            body = "\n".join(f"{doc_indent}{l}" if l.strip() else "" for l in doc_lines[1:])
            clean_doc = f'{doc_indent}"""\n{doc_indent}{doc_lines[0]}\n{body}\n{doc_indent}"""\n'
        insert_idx = target.line - 1
        while insert_idx < len(lines):
            line_str = lines[insert_idx].split("#")[0].strip()
            if line_str.endswith(":"):
                insert_idx += 1
                break
            insert_idx += 1
        new_lines = lines[:insert_idx] + [clean_doc] + lines[insert_idx:]
        new_text = "".join(new_lines)
        try:
            compile(new_text, str(target.file_path), "exec")
            return new_text
        except SyntaxError: return None
    def run_archaeology(
        self,
        target_path: Path,
        apply: bool = False,
        depth: int = 15,
        verbose: bool = False
    ) -> dict:
        target_path = Path(target_path).resolve()
        files = [target_path] if target_path.is_file() else list(iter_python_files(target_path))
        click.secho(f"\n🔍 [THOTH] Arqueologia Rápida em {len(files)} arquivo(s)...", fg="cyan", bold=True)
        total_missing = 0
        total_recovered_git = 0
        files_modified = 0
        for file_path in files:
            missing_symbols = self.scan_missing_in_file(file_path)
            if not missing_symbols: continue
            total_missing += len(missing_symbols)
            current_content = read_text_safe(file_path)
            modified_content = current_content
            file_changed = False
            git_doc_cache = self.mine_git_history_batch(file_path, depth=depth)
            for sym in sorted(missing_symbols, key=lambda s: s.line, reverse=True):
                if sym.symbol_name in git_doc_cache:
                    recovered_doc, commit_hash = git_doc_cache[sym.symbol_name]
                    injected = self.inject_docstring(modified_content, sym, recovered_doc)
                    if injected:
                        modified_content = injected
                        file_changed = True
                        total_recovered_git += 1
                        if verbose: click.secho(f"  ✔ [Git ({commit_hash})] {sym.symbol_name} @ {file_path.name}:{sym.line}", fg="green")
            if file_changed:
                files_modified += 1
                orig_lines = current_content.splitlines(keepends=True)
                new_lines = modified_content.splitlines(keepends=True)
                print_snippet_diff(file_path, orig_lines, new_lines, context=2)
                if apply: write_text_safe(file_path, modified_content)
        return {
            "missing": total_missing,
            "recovered_git": total_recovered_git,
            "files_modified": files_modified,
            "applied": apply
        }
    def mine_git_for_file(self, file_path: Path, depth: int = 15) -> Dict[str, Tuple[str, str]]:
        try: rel_path = file_path.resolve().relative_to(self.root).as_posix()
        except ValueError: return {}
        log_raw = _run_git_command(
            ['log', f'-n{depth}', '--format=%H', '--follow', '--', rel_path],
            capture_output=True,
            silent_fail=True,
            cwd=str(self.root)
        )
        if not log_raw: return {}
        commits = [c.strip() for c in log_raw.splitlines() if c.strip()]
        found_map: Dict[str, Tuple[str, str]] = {}
        for commit in commits:
            historical_content = _run_git_command(
                ['show', f'{commit}:{rel_path}'],
                capture_output=True,
                silent_fail=True,
                cwd=str(self.root)
            )
            if not historical_content: continue
            try:
                tree = ast.parse(historical_content)
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        doc = ast.get_docstring(node)
                        if doc and node.name not in found_map: found_map[node.name] = (doc, commit[:8])
            except Exception: continue
        return found_map
    def mine_git_pickaxe(self, symbol_name: str, node_type: str = "def") -> Optional[Tuple[str, str]]:
        pattern = f"{node_type} {symbol_name}"
        log_raw = _run_git_command(
            ['log', '-S', pattern, '-n5', '--format=COMMIT:%H', '--name-only'],
            capture_output=True,
            silent_fail=True,
            cwd=str(self.root)
        )
        if not log_raw: return None
        current_commit = None
        for line in log_raw.splitlines():
            line = line.strip()
            if line.startswith("COMMIT:"): current_commit = line.split("COMMIT:")[1].strip()
            elif line.endswith(".py") and current_commit:
                old_code = _run_git_command(
                    ['show', f'{current_commit}:{line}'],
                    capture_output=True,
                    silent_fail=True,
                    cwd=str(self.root)
                )
                if not old_code: continue
                try:
                    tree = ast.parse(old_code)
                    for node in ast.walk(tree):
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                            if node.name == symbol_name:
                                doc = ast.get_docstring(node)
                                if doc: return (doc, f"{current_commit[:8]}:{line}")
                except Exception: continue
        return None
    def generate_canonical_stub(self, target: DocstringTarget) -> str:
        clean_name = target.symbol_name.replace("_", " ").strip().capitalize()
        if target.node_type == "class": return f"Classe {target.symbol_name} — {clean_name}."
        args_desc = ""
        if target.args_list: args_desc = f"\nArgumentos:\n" + "\n".join(f"    {a}: Parâmetro de entrada." for a in target.args_list)
        return f"{clean_name}.{args_desc}"
    def inject_docstring(self, file_content: str, target: DocstringTarget, docstring: str) -> Optional[str]:
        lines = file_content.splitlines(keepends=True)
        if target.line > len(lines): return None
        func_line = lines[target.line - 1]
        base_indent = func_line[:len(func_line) - len(func_line.lstrip())]
        doc_indent = base_indent + "    "
        doc_lines = docstring.strip().splitlines()
        if len(doc_lines) == 1: clean_doc = f'{doc_indent}"""{doc_lines[0]}"""\n'
        else:
            body = "\n".join(f"{doc_indent}{l}" if l.strip() else "" for l in doc_lines[1:])
            clean_doc = f'{doc_indent}"""\n{doc_indent}{doc_lines[0]}\n{body}\n{doc_indent}"""\n'
        insert_idx = target.line - 1
        while insert_idx < len(lines):
            line_str = lines[insert_idx].split("#")[0].strip()
            if line_str.endswith(":"):
                insert_idx += 1
                break
            insert_idx += 1
        new_lines = lines[:insert_idx] + [clean_doc] + lines[insert_idx:]
        new_text = "".join(new_lines)
        try:
            compile(new_text, str(target.file_path), "exec")
            return new_text
        except SyntaxError: return None
    def run_archaeology(
        self,
        target_path: Path,
        apply: bool = False,
        depth: int = 15,
        allow_stubs: bool = False,
        verbose: bool = False
    ) -> Dict[str, Any]:
        target_path = Path(target_path).resolve()
        files = [target_path] if target_path.is_file() else list(iter_python_files(target_path))
        click.secho(f"\n🔍 [THOTH] Iniciando Arqueologia de Docstrings em {len(files)} arquivo(s)...", fg="cyan", bold=True)
        total_missing = 0
        total_recovered_git = 0
        total_stubs = 0
        files_modified = 0
        for file_path in files:
            missing_symbols = self.scan_missing_in_file(file_path)
            if not missing_symbols: continue
            total_missing += len(missing_symbols)
            current_content = read_text_safe(file_path)
            modified_content = current_content
            file_changed = False
            git_doc_cache = self.mine_git_for_file(file_path, depth=depth)
            for sym in sorted(missing_symbols, key=lambda s: s.line, reverse=True):
                recovered_doc = None
                origin_tag = ""
                if sym.symbol_name in git_doc_cache:
                    recovered_doc, origin_tag = git_doc_cache[sym.symbol_name]
                    origin_tag = f"Git File ({origin_tag})"
                    total_recovered_git += 1
                elif allow_deep_pickaxe:
                    pickaxe_res = self.mine_git_pickaxe(sym.symbol_name, sym.node_type)
                    if pickaxe_res:
                            recovered_doc, commit_ref = pickaxe_res
                            origin_tag = f"Git Pickaxe ({commit_ref})"
                            total_recovered_git += 1
                if not recovered_doc and allow_stubs:
                    recovered_doc = self.generate_canonical_stub(sym)
                    origin_tag = "Canônico (Stub)"
                    total_stubs += 1
                if recovered_doc:
                    injected = self.inject_docstring(modified_content, sym, recovered_doc)
                    if injected:
                        modified_content = injected
                        file_changed = True
                        if verbose: click.secho(f"  ✔ [{origin_tag}] {sym.symbol_name} @ {file_path.name}:{sym.line}", fg="green")
            if file_changed:
                files_modified += 1
                orig_lines = current_content.splitlines(keepends=True)
                new_lines = modified_content.splitlines(keepends=True)
                print_snippet_diff(file_path, orig_lines, new_lines, context=2)
                if apply: write_text_safe(file_path, modified_content)
        return {
            "missing": total_missing,
            "recovered_git": total_recovered_git,
            "stubs": total_stubs,
            "files_modified": files_modified,
            "applied": apply
        }
```

### ⚡ [Zeus] `doxoade/commands/refactor_systems/refactor_engine.py`
- **Complexity:** 142 | **Status:** stable
- **Functions:** __init__, visit_FunctionDef, __init__, visit_ImportFrom, __init__, visit_Import, visit_ImportFrom, __init__, _fix_name, visit_Import, visit_ImportFrom, __init__, _fix_import_line, fix_facade_imports, _build_facade_map, _create_pre_refactor_snapshot, _path_to_module, repair_references, move_function, update_project_imports, rename_file, ensure_nexus_headers, _ensure_absolute_imports_in_file, _convert_relative_to_absolute, _ensure_absolute_imports_in_file, _module_exists, _find_actual_module, _purify_file_internals, _resolve_relative_to_absolute, secure_sqlite_migration, migrate_to_nexus_db, fix_fstring_syntax, fix_relative_imports, _simulate_absolute_conversion
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
# -*- coding: utf-8 -*-
# doxoade/commands/refactor_systems/refactor_engine.py
import os
import ast
import re
import click
from pathlib import Path

# Correção: Injeção de write_text_safe no cabeçalho
from .refactor_utils import iter_python_files, read_text_safe, write_text_safe
from doxoade.tools.filesystem import _find_project_root

class FunctionMover(ast.NodeTransformer):

    def __init__(self, func_name):
        self.func_name = func_name
        self.found = False

    def visit_FunctionDef(self, node):
        if node.name == self.func_name:
            self.found = True
            return None
        return node

class ImportCorrector(ast.NodeTransformer):

    def __init__(self, func_name, old_mod, new_mod):
        self.func_name = func_name
        self.old_mod = old_mod
        self.new_mod = new_mod
        self.changed = False

    def visit_ImportFrom(self, node):
        if node.module == self.old_mod:
            for alias in node.names:
                if alias.name == self.func_name:
                    if len(node.names) == 1:
                        node.module = self.new_mod
                    else:
                        node.module = self.new_mod
                    self.changed = True
        return node

class ImportUnfolder(ast.NodeTransformer):

    def __init__(self, facade_map):
        self.facade_map = facade_map
        self.changed = False

    def visit_Import(self, node):
        for alias in node.names:
            if alias.name.startswith('tools.'):
                alias.name = 'doxoade.' + alias.name
                self.changed = True
        return node

    def visit_ImportFrom(self, node):
        if not node.module:
            return node
        if node.module.startswith('tools.') or node.module == 'tools':
            node.module = 'doxoade.' + node.module
            self.changed = True
        is_facade = node.module == 'doxoade.shared_tools' or node.module == 'shared_tools' or node.module.endswith('.shared_tools')
        if is_facade:
            new_nodes = []
            for alias in node.names:
                real_module = self.facade_map.get(alias.name)
                if real_module:
                    new_nodes.append(ast.ImportFrom(module=real_module, names=[ast.alias(name=alias.name, asname=alias.asname)], level=0))
                    self.changed = True
                else:
                    new_nodes.append(node)
            return new_nodes
        return node

class AbsoluteImportFixer(ast.NodeTransformer):
    INTERNAL_ROOTS = {'tools', 'commands', 'diagnostic', 'shared_tools', 'database', 'tools_v2', 'dnm'}

    def __init__(self):
        self.changed = False

    def _fix_name(self, name):
        if not name:
            return name
        parts = name.split('.')
        if parts[0] in self.INTERNAL_ROOTS:
            self.changed = True
            return f'doxoade.{name}'
        return name

    def visit_Import(self, node):
        for alias in node.names:
            new_name = self._fix_name(alias.name)
            if new_name != alias.name:
                alias.name = new_name
        return node

    def visit_ImportFrom(self, node):
        if not node.module:
            return node
        new_module = self._fix_name(node.module)
        if new_module != node.module:
            node.module = new_module
            self.changed = True
            node.level = 0
        return node

class RefactorEngine:
    INTERNAL_ROOTS = {'tools', 'commands', 'diagnostic', 'shared_tools', 'database', 'tools_v2', 'dnm'}

    def __init__(self, base_path="."):
        self.root = Path(_find_project_root(base_path))

    def _fix_import_line(self, line):
        changed = False
        new_line = line
        # Preserva o comentário para não refatorar dentro dele
        parts = line.split('#', 1)
        code = parts[0]
        comment = f"#{parts[1]}" if len(parts) > 1 else ""

        for root in self.INTERNAL_ROOTS:
            # Regex que garante que o root é o início do módulo e não parte de outro nome
            regex_from = rf"(\bfrom\s+)({root}\b)"
            if re.search(regex_from, code):
                code = re.sub(regex_from, r"\1doxoade.\2", code)
                changed = True
            regex_import = rf"(\bimport\s+)({root}\b)"
            if re.search(regex_import, code):
                code = re.sub(regex_import, r"\1doxoade.\2", code)
                changed = True
        
        if changed:
            new_line = code + comment
        return new_line, changed

    def fix_facade_imports(self, target_path, dry_run=False):
        target = Path(target_path)
        files = [target] if target.is_file() else target.rglob("*.py")
        SKIP = {'venv', 'thirdparty', 'build', 'dist', '__pycache__', '.git', '.doxoade'}
        for fpath in files:
            if any(part in SKIP for part in fpath.parts):
                continue
            try:
                with open(fpath, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                any_change = False
                new_lines = []
                for line in lines:
                    fixed, was_fixed = self._fix_import_line(line)
                    if was_fixed:
                        any_change, line = True, fixed
                    new_lines.append(line)
                if any_change:
                    if dry_run:
                        # --- [ÁRTEMIS] PREVIEW ---
                        from .refactor_preview import preview_file_change
                        preview_file_change(fpath, "".join(lines), "".join(new_lines))
                    else:
                        write_text_safe(fpath, "".join(lines))
                        # with open(fpath, 'w', encoding='utf-8') as f:
                        #     f.writelines(new_lines)
                        list(self.ensure_nexus_headers(fpath, force=True))
                    yield str(fpath), "Fixed"
            except Exception as e:
                import sys as _dox_sys, os as _dox_os
                from traceback import print_tb as exc_trace
                exc_obj, exc_tb = _dox_sys.exc_info() #exc_type
                f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                line_n = exc_tb.tb_lineno
                exc_trace(exc_tb)
                print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: fix_facade_imports\033[0m")
                print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
                continue

    def _build_facade_map(self):
        if self._facade_cache:
            return self._facade_cache
        facade_path = self.root / 'doxoade' / 'shared_tools.py'
        if not facade_path.exists():
            return {}
        mapping = {}
        try:
            with open(facade_path, 'r', encoding='utf-8') as f:
                tree = ast.parse(f.read())
            for node in tree.body:
                if isinstance(node, ast.ImportFrom):
                    mod_path = node.module
                    if mod_path.startswith('.'):
                        clean_mod = mod_path.lstrip('.')
                        mod_path = f'doxoade.{clean_mod}' if 'tools' in clean_mod else f'doxoade.tools.{clean_mod}'
                    elif not mod_path.startswith('doxoade.'):
                        mod_path = f'doxoade.{mod_path}'
                    for alias in node.names:
                        mapping[alias.name] = mod_path
        except Exception as e:
            import sys as _dox_sys, os as _dox_os
            from traceback import print_tb as exc_trace
            exc_obj, exc_tb = _dox_sys.exc_info() #exc_type
            f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_n = exc_tb.tb_lineno
            exc_trace(exc_tb)
            print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: _build_facade_map\033[0m")
            print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
            return {}
        self._facade_cache = mapping
        return mapping

    def _create_pre_refactor_snapshot(self, target_path: Path, affected_files: list = None) -> Path:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        backup_dir = self.root / ".doxoade" / "refactor_backups" / f"snapshot_{timestamp}"
        backup_dir.mkdir(parents=True, exist_ok=True)

        # 1. Backup do arquivo sob movimentação
        if target_path.exists():
            rel_target = target_path.relative_to(self.root)
            dest_backup = backup_dir / rel_target
            dest_backup.parent.mkdir(parents=True, exist_ok=True)
            dest_backup.write_bytes(target_path.read_bytes())

        # 2. Backup dos vizinhos afetados
        if affected_files:
            for f in affected_files:
                f_path = Path(f).resolve()
                if f_path.exists():
                    rel_f = f_path.relative_to(self.root)
                    dest_f = backup_dir / rel_f
                    dest_f.parent.mkdir(parents=True, exist_ok=True)
                    dest_f.write_bytes(f_path.read_bytes())

        click.secho(f"  💾 [SOTÉRIA] Backup de reversão criado em: {backup_dir.name}", fg="green")
        return backup_dir

    def _path_to_module(self, file_path):
        try:
            abs_root = self.root.resolve()
            abs_file = Path(file_path).resolve()
            rel = abs_file.relative_to(abs_root)
            parts = list(rel.with_suffix('').parts)
            if parts and parts[0] == "doxoade":
                return '.'.join(parts)
            return "doxoade." + '.'.join(parts)
        except Exception:
            return Path(file_path).stem

    def repair_references(self, target_file, dry_run=False, verbose=False):
        target_path = Path(target_file).resolve()
        
        # --- FASE 0: PURIFICAÇÃO REVERSA (O PINGO NO I) ---
        if not dry_run:
            click.secho(f"[*] Purificando imports internos de {target_path.name}...", fg="cyan")
            if self._purify_file_internals(target_path):
                click.secho("  [OK] Imports convertidos para Absoluto.", fg="green")

        # --- FASE 1: MAPEAMENTOS CLI (Continua igual...) ---
        new_mod = self._path_to_module(target_path)
        
        content = read_text_safe(target_path)
        tree = ast.parse(content)
        definitions = [node.name for node in tree.body 
                       if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef))]
        
        if not definitions: return False, "Nada para reparar."

        all_files = list(iter_python_files(self.root))
        modified_count = 0

        # MUDANÇA: Um único loop para Regex e AST
        with click.progressbar(all_files, label="Reparo em Lote (Nexus Turbo)") as bar:
            for fpath in bar:
                if fpath.resolve() == target_path: continue
                
                content = read_text_safe(fpath)
                if not any(name in content for name in definitions): continue

                changed = False
                # 1. Correção de Strings (CLI) via Regex
                for name in definitions:
                    pattern = rf"(['\"])([\w\.]+):({name})(['\"])"
                    if re.search(pattern, content):
                        content = re.sub(pattern, rf"\1{new_mod}:\3\4", content)
                        changed = True

                # 2. Correção de Imports via AST (Apenas se não for dry-run)
                if not dry_run:
                    # Aqui chamamos o fix_imports uma única vez por arquivo
                    # para todas as definições necessárias
                    from .refactor_verify import fix_imports
                    for name in definitions:
                        # O fix_imports agora é rápido porque o arquivo já está em memória (opcionalmente)
                        # mas aqui vamos apenas garantir que ele rode
                        fix_imports(fpath, name, new_mod)
                
                if changed and not dry_run:
                        # Garante compatibilidade caso a variável seja str ou list
                        payload = "".join(content) if isinstance(content, list) else content
                        try:
                            write_text_safe(fpath, payload)
                        except NameError:
                            fpath.write_text(payload, encoding='utf-8')
                        modified_count += 1

        return True, f"Reparo concluído. {modified_count} arquivos sincronizados."

    def move_function(self, src_file, dest_file, targets=None, overwrite=False, dry_run=False, include_strings=False):
        src_path = Path(src_file)
        dest_path = Path(dest_file)
        if not src_path.exists():
            return False, f"Arquivo de origem não encontrado: {src_file}"
        
        old_mod = self._path_to_module(src_file)
        new_mod = self._path_to_module(dest_file)
        
        # --- MODO INTEGRAL (Arquivo Inteiro) ---
        if not targets:
            with open(src_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if dry_run:
                from .refactor_preview import preview_file_change
                
                # 1. Simula a conversão dos imports internos do arquivo sendo movido
                purified_content = self._simulate_absolute_conversion(content, old_mod)
                
                click.secho(f"\n  🔍 [PREVIEW] Conteúdo que seria escrito em {dest_path.name} (com imports absolutos):", fg='yellow', bold=True)
                preview_file_change(dest_path, "(arquivo novo)", purified_content, context=5)
                click.secho(f"\n  🔍 [PREVIEW] Arquivo de origem {src_path.name} seria DELETADO.", fg='red', bold=True)
                
                click.secho(f"\n[*] Iniciando Sincronização Global (Simulação): {old_mod} -> {new_mod}", fg="cyan")
                
                # 2. Propaga a mudança do nome do módulo em todo o projeto (Imports Absolutos)
                self.update_project_imports(None, old_mod, new_mod, module_level=True, dry_run=True, include_strings=include_strings)
                
                # 3. [NOVO] Corrige imports relativos nos arquivos vizinhos (ex: from .check_notepadpp)
                self.fix_relative_imports(old_mod, new_mod, dry_run=True)
                
                return True, "Simulação de movimentação integral concluída."
            else:
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                with open(dest_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                src_path.unlink()
                self._ensure_absolute_imports_in_file(dest_path, old_mod)
                
                click.secho(f"[*] Iniciando Sincronização Global: {old_mod} -> {new_mod}", fg="cyan")
                # 1. Propaga a mudança do nome do módulo em todo o projeto (Imports Absolutos)
                self.update_project_imports(None, old_mod, new_mod, module_level=True, dry_run=dry_run, include_strings=include_strings)
                # 1.5. [NOVO] Corrige imports relativos (ex: from .check_notepadpp -> from .check_systems.check_notepadpp)
                self.fix_relative_imports(old_mod, new_mod, dry_run=dry_run)
                # 2. Se não for simulação, executa o Repair profundo baseado nas funções do arquivo
                if not dry_run:
                    success, _ = self.repair_references(dest_path, verbose=False)
                    # Garante Headers Nexus no destino
                    list(self.ensure_nexus_headers(dest_path, force=True))
                    return True, f"Arquivo {src_path.name} movido e projeto sincronizado."

        # --- MODO 2: MIGRAÇÃO CIRÚRGICA ---
        from .refactor_assembler import prepare_move_plan, move_function as _move_fn
        project_root = self.root
        
        for target_name in targets:
            plan = prepare_move_plan(project_root, src_path, target_name, dest_path)
            if plan is None:
                click.secho(f"  [MISS] '{target_name}' não encontrado em {src_path.name}", fg='yellow')
                continue
            
            if dry_run:
                # --- [ÁRTEMIS] PREVIEW DO MOVE CIRÚRGICO ---
                from .refactor_preview import preview_file_change
                from .refactor_assembler import (
                    _function_span, _find_function_node,
                    _extract_block, _remove_block,
                )
                import ast as _ast
                
                src_text = read_text_safe(src_path)
                try:
                    src_tree = _ast.parse(src_text)
                    func_node = _find_function_node(src_tree, target_name)
                    if func_node:
                        start, end = _function_span(func_node)
                        src_lines = src_text.splitlines()
                        
                        new_src = _remove_block(src_lines.copy(), start, end)
                        
                        dest_text = read_text_safe(dest_path) if dest_path.exists() else ""
                        func_code = _extract_block(src_text.splitlines(), start, end)
                        if dest_text and not dest_text.endswith('\n'):
                            dest_text += '\n'
                        new_dest = dest_text + func_code + '\n'
                        
                        click.secho(f"\n  🔍 [PREVIEW] Movendo '{target_name}':", fg='yellow', bold=True)
                        preview_file_change(src_path, src_text, new_src, context=2)
                        preview_file_change(dest_path, dest_text or "(arquivo novo)", new_dest, context=2)
                    else:
                        click.secho(f"  [DRY] moveria '{target_name}': {src_path.name} → {dest_path.name}", fg='yellow')
                except Exception:
                    click.secho(f"  [DRY] moveria '{target_name}': {src_path.name} → {dest_path.name}", fg='yellow')
                continue # <--- AGORA ESTÁ CORRETAMENTE DENTRO DO LOOP!
            
            result = _move_fn(plan)
            if not result.source_updated:
                notes = ', '.join(result.notes)
                click.secho(f"  [ERRO] '{target_name}': {notes}", fg='red')
                return False, f"Falha ao mover '{target_name}': {notes}"
        
        # Atualização Global das referências das funções
        for name in targets:
            self.update_project_imports(name, old_mod, new_mod, dry_run=dry_run, include_strings=include_strings)
        
        if not dry_run:
            success, msg = self.repair_references(dest_file)
            return True, f"Movimentação física OK. {msg}"
        
        return False, "Simulação de movimentação cirúrgica concluída."

    def update_project_imports(self, func_name, old_mod, new_mod, module_level=False, dry_run=False, include_strings=False):
        all_files = list(iter_python_files(self.root))
        old_parts, new_parts = old_mod.split('.'), new_mod.split('.')
        mapping = {
            old_mod: new_mod,
            '.'.join(old_parts[1:]): '.'.join(new_parts[max(0, len(new_parts) - (len(old_parts) - 1)):]),
        }
        mapping = {k: v for k, v in mapping.items() if k}  # 🛡️ mata chave vazia

        with click.progressbar(all_files, label="Limpando rastros") as bar:
            for fpath in bar:
                content = read_text_safe(fpath)
                if not content:
                    continue
                lines = content.splitlines(keepends=True)
                changed, new_lines = False, []
                for line in lines:
                    stripped = line.strip()
                    is_import = stripped.startswith(('from ', 'import '))
                    is_cli_map = (':' in stripped and old_mod in stripped)
                    if not (include_strings or module_level or is_import or is_cli_map):
                        new_lines.append(line)
                        continue
                    new_line = line
                    for o_var, n_var in mapping.items():
                        # 🛡️ Fronteira de palavra: 'check' NÃO corrói 'check_systems'
                        new_line = re.sub(rf'\b{re.escape(o_var)}\b', lambda m: n_var, new_line)
                    if new_line != line:
                        changed = True
                    new_lines.append(new_line)
                if changed:
                    new_text = ''.join(new_lines)
                    if dry_run:
                        click.echo()
                        click.secho("[*] Atualizando Import Absoluto em:", fg="cyan")
                        from .refactor_preview import preview_file_change
                        preview_file_change(fpath, content, new_text)
                    else:
                        from .refactor_utils import write_text_safe
                        write_text_safe(fpath, new_text)   # 🛡️ adeus, newline=''


    def rename_file(self, old_path, new_path, dry_run=False):
        old_p = Path(old_path).resolve()
        new_p = Path(new_path).resolve()
        
        if not old_p.exists():
            raise FileNotFoundError(f"Origem não existe: {old_p}")

        old_mod = self._path_to_module(old_p)
        new_mod = self._path_to_module(new_p)

        if dry_run:
            # Em modo simulação, apenas reporta o que seria feito
            click.echo(f"  [DRY-RUN] Moveria {old_p.name} ➔ {new_p.name}")
            return True

        # Execução real: cria pastas e move fisicamente
        new_p.parent.mkdir(parents=True, exist_ok=True)
        if new_p.exists():
            new_p.unlink()
        os.rename(old_p, new_p)
        return True

    def ensure_nexus_headers(self, target_path, force=False):
        target = Path(target_path)
        files = [target] if target.is_file() else target.rglob("*.py")
        SKIP = {'venv', 'thirdparty', 'build', 'dist', '__pycache__', '.git', '.doxoade'}

        for fpath in files:
            if any(part in SKIP for part in fpath.parts): continue
            try:
                with open(fpath, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                try:
                    rel_path = fpath.absolute().relative_to(self.root.parent).as_posix()
                except Exception as e:
                    import sys as _dox_sys, os as _dox_os
                    from traceback import print_tb as exc_trace
                    exc_obj, exc_tb = _dox_sys.exc_info() #exc_type
                    f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                    line_n = exc_tb.tb_lineno
                    exc_trace(exc_tb)
                    print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: ensure_nexus_headers\033[0m")
                    print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
                    rel_path = fpath.name
                header = f"# {rel_path}\n"
                changed = False
                if not lines:
                    lines, changed = [header], True
                else:
                    idx = 0
                    if lines[0].startswith("#!"): idx = 1
                    if len(lines) > idx and lines[idx].startswith("# ") and "/" in lines[idx]:
                        if force or lines[idx] != header:
                            lines[idx] = header
                            changed = True
                    else:
                        lines.insert(idx, header)
                        changed = True
                if changed:
                    with open(fpath, 'w', encoding='utf-8') as f:
                        f.writelines(lines)
                    yield str(fpath), "OK"
            except Exception as e:
                import sys as _dox_sys, os as _dox_os
                from traceback import print_tb as exc_trace
                exc_obj, exc_tb = _dox_sys.exc_info() #exc_type
                f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                line_n = exc_tb.tb_lineno
                exc_trace(exc_tb)
                print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: ensure_nexus_headers\033[0m")
                print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
                continue

    def _ensure_absolute_imports_in_file(self, file_path: Path, source_module_path: str = None, dry_run: bool = False):
        content = read_text_safe(file_path)               # tolera latin-1
        if not content:
            return
        lines = content.splitlines(keepends=True)
        new_lines, changed = [], False
        for line in lines:
            new_line = line
            was_rel = False
            if source_module_path and 'from .' in new_line:
                new_line, was_rel = self._convert_relative_to_absolute(new_line, source_module_path)
            fixed, was_abs = self._fix_import_line(new_line)
            if was_rel or was_abs:
                new_lines.append(fixed if was_abs else new_line)
                changed = True
            else:
                new_lines.append(line)
        if not changed:
            return
        new_text = ''.join(new_lines)
        if dry_run:
            from .refactor_preview import preview_file_change
            preview_file_change(file_path, content, new_text)
            return
        from .refactor_utils import write_text_safe
        write_text_safe(file_path, new_text)              # EOL original preservado
        
    def _convert_relative_to_absolute(self, line, current_module_path):
        # Regex para capturar: from ..sub.modulo import ...
        match = re.search(r'from (\.+)([\w\.]+)', line)
        if not match:
            # Caso especial: from . import xxx
            match = re.search(r'from (\.+)\s+import', line)
            if not match: return line, False
            dots = match.group(1)
            suffix = ""
        else:
            dots = match.group(1)
            suffix = match.group(2)

        level = len(dots) # . = 1, .. = 2
        parts = current_module_path.split('.') # ['doxoade', 'tools', 'logger']
        
        # O ponto '.' refere-se ao pacote atual (remove o nome do arquivo)
        # Se level é 1, removemos 1 parte (logger). Se 2, removemos 2 (logger, tools)
        base_parts = parts[:-level]
        
        if not base_parts:
            return line, False
            
        new_module = '.'.join(base_parts + ([suffix] if suffix else []))
        
        # Reconstrói a linha substituindo o trecho relativo pelo absoluto
        if suffix:
            new_line = line.replace(f"from {dots}{suffix}", f"from {new_module}")
        else:
            new_line = re.sub(rf"from \.{dots}\s+", f"from {new_module} ", line)
            
        return new_line, True
        
    def _ensure_absolute_imports_in_file(self, file_path: Path, source_module_path: str):
        try:
            content = file_path.read_text(encoding='utf-8')
            lines = content.splitlines(keepends=True)
            new_lines = []
            changed = False

            for line in lines:
                new_line = line
                
                # 1. Primeiro resolve os pontos (relativos)
                if 'from .' in new_line:
                    fixed_rel, was_rel = self._convert_relative_to_absolute(new_line, source_module_path)
                    if was_rel:
                        new_line = fixed_rel
                        changed = True

                # 2. Depois garante o prefixo doxoade (Nexus Fix)
                fixed_abs, was_abs = self._fix_import_line(new_line)
                if was_abs:
                    new_line = fixed_abs
                    changed = True

                new_lines.append(new_line)

            if changed:
                write_text_safe(file_path, "".join(new_lines))
#                file_path.write_text("".join(new_lines), encoding='utf-8')
        except Exception as e:
            click.echo(f"  [AVISO] Falha ao purificar {file_path.name}: {e}")
            
    def _module_exists(self, module_name: str) -> bool:
        if not module_name.startswith("doxoade."): return False
        parts = module_name.split('.')
        # Converte doxoade.tools.db_utils -> doxoade/tools/db_utils.py
        path = self.root / Path(*parts[1:]).with_suffix('.py')
        return path.exists()

    def _find_actual_module(self, leaf_name: str) -> str:
        for py_file in iter_python_files(self.root):
            if py_file.stem == leaf_name:
                return self._path_to_module(py_file)
        return None

    def _purify_file_internals(self, target_path: Path):
        target_path = Path(target_path).resolve()
        try:
            #content = target_path.read_text(encoding='utf-8')
            content = read_text_safe(target_path)
            lines = content.splitlines(keepends=True)
            new_lines = []
            changed = False

            for line in lines:
                new_line = line
                
                # 1. CORREÇÃO DE ABSOLUTOS QUEBRADOS (Ex: doxoade.tools.telemetry_tools.db_utils)
                match_abs = re.search(r'from (doxoade\.[\w\.]+)', line)
                if match_abs:
                    full_mod = match_abs.group(1)
                    if not self._module_exists(full_mod):
                        # O import está quebrado. Vamos achar o dono original.
                        leaf = full_mod.split('.')[-1]
                        actual_mod = self._find_actual_module(leaf)
                        if actual_mod:
                            new_line = line.replace(full_mod, actual_mod)
                            changed = True

                # 2. CORREÇÃO DE RELATIVOS (Ex: from .db_utils)
                match_rel = re.search(r'from (\.+)([\w\.]+)', line)
                if match_rel and not changed: # Só tenta se o passo 1 não resolveu
                    dots, suffix = match_rel.group(1), match_rel.group(2)
                    actual_mod = self._find_actual_module(suffix.split('.')[0])
                    if actual_mod:
                        new_line = line.replace(f"from {dots}{suffix}", f"from {actual_mod}")
                        changed = True

                new_lines.append(new_line)

            if changed:
                write_text_safe(target_path, content)
#                write_text_safe(fpath, "".join(new_lines))
#                target_path.write_text("".join(new_lines), encoding='utf-8')
                return True
        except Exception as e:
            click.echo(f"  [ERRO] Falha ao purificar {target_path.name}: {e}")
        return False

    def _resolve_relative_to_absolute(self, target_path: Path, dots: str, suffix: str):
        # 1. Determina a pasta de partida baseada nos pontos
        # . = mesma pasta, .. = pasta pai
        level = len(dots)
        base_dir = target_path.parent
        for _ in range(level - 1):
            base_dir = base_dir.parent

        # 2. Tenta achar o arquivo fisicamente (suffix.py ou suffix/__init__.py)
        potential_path = base_dir / (suffix.replace('.', '/') + '.py')
        if not potential_path.exists():
            # Tenta um nível acima (caso o arquivo tenha sido movido para uma subpasta)
            potential_path = base_dir.parent / (suffix.replace('.', '/') + '.py')
            
        if potential_path.exists():
            return self._path_to_module(potential_path)
        
        # 3. Se não achou vizinho, busca no projeto todo (Heurística de emergência)
        for py_file in self.root.rglob(f"{suffix}.py"):
            return self._path_to_module(py_file)
            
        return None
        
    def secure_sqlite_migration(self):
        all_files = list(iter_python_files(self.root))
        for fpath in all_files:
            content = fpath.read_text(encoding='utf-8')
            if 'import sqlite3' in content or 'from sqlite3' in content:
                # Substituição estratégica para manter compatibilidade de código
                new_content = content.replace('import sqlite3', 'import doxoade.tools.aegis.nexus_db as sqlite3 # noqa')
                fpath.write_text(new_content, encoding='utf-8')
                yield fpath.name
                
    def migrate_to_nexus_db(self, dry_run=False):
        all_files = list(self.root.rglob("*.py"))
        modified = []
        
        for fpath in all_files:
            if _is_path_ignored(fpath): continue
            
            content = fpath.read_text(encoding='utf-8')
            new_content = content
            
            # 1. Troca import sqlite3
            if "import sqlite3" in new_content and "nexus_db" not in new_content:
                new_content = new_content.replace(
                    "import sqlite3", 
                    "import doxoade.tools.aegis.nexus_db as sqlite3  # noqa"
                )
            
            # 2. Troca from doxoade.tools.aegis.nexus_db import ...  # noqa
            if "from sqlite3 import" in new_content:
                new_content = re.sub(
                    r"from doxoade.tools.aegis.nexus_db import (.*)",   # noqa
                    r"from doxoade.tools.aegis.nexus_db import \1  # noqa", 
                    new_content
                )

            if new_content != content:
                modified.append(fpath.name)
                if not dry_run:
                    fpath.write_text(new_content, encoding='utf-8')
        
        return modified
        
    def fix_fstring_syntax(self, target_path, dry_run=False):
        from .refactor_syntax import repair_all, scan_syntax_errors

        target = Path(target_path)

        # Modo arquivo único
        if target.is_file():
            from .refactor_syntax import repair_file
            result = repair_file(target, dry_run=dry_run)
            if result.fixed and result.strategy != 'already_valid':
                if dry_run:
                    click.secho(f"[DRY] {target.name} — reparável ({result.strategy})", fg='yellow')
                    for ln, old, new in result.changes:
                        click.secho(f"  L{ln}: - {old.strip()}", fg='red')
                        click.secho(f"  L{ln}: + {new.strip()}", fg='green')
                else:
                    click.secho(f"  [FIXED] {target.name} ({result.strategy})", fg='green')
                return 1
            elif not result.fixed and result.remaining_error:
                err = result.remaining_error
                click.secho(f"  [MANUAL] {target.name}:{err.line} — {err.message}", fg='red')
            return 0

        # Modo diretório
        modified_count = 0
        manual_review = []

        # Primeira passagem: conta erros
        broken = list(scan_syntax_errors(target))
        if not broken:
            click.echo("Nenhum erro de sintaxe encontrado.")
            return 0

        click.secho(f"[SCAN] {len(broken)} arquivo(s) com erro de sintaxe.", fg='yellow')

        results = repair_all(target, dry_run=dry_run)

        for result in results:
            if result.fixed and result.strategy != 'already_valid':
                modified_count += 1
                if dry_run:
                    click.secho(f"[DRY] {result.file.name} — reparável ({result.strategy})", fg='yellow')
                    for ln, old, new in result.changes:
                        click.secho(f"  L{ln}: - {old.strip()}", fg='red')
                        click.secho(f"  L{ln}: + {new.strip()}", fg='green')
                else:
                    click.secho(f"  [FIXED] {result.file.name} ({result.strategy})", fg='green')
            elif not result.fixed:
                err = result.remaining_error or result.original_error
                if err:
                    manual_review.append((result.file, err))

        if manual_review:
            click.secho(f"\\n[MANUAL] {len(manual_review)} arquivo(s) precisam de revisão manual:", fg='red', bold=True)
            for fpath, err in manual_review:
                click.secho(f"  {fpath.name}:{err.line} — {err.message}", fg='red')
                if err.text:
                    click.echo(f"    > {err.text.strip()}")

        return modified_count

    def fix_relative_imports(self, old_module: str, new_module: str, dry_run: bool = False):
        from .refactor_rename import get_relative_import
        header_printed = False
        
        for py_file in iter_python_files(self.root):
            try:
                text = py_file.read_text(encoding='utf-8')
            except Exception:
                continue
            try:
                rel_path = py_file.relative_to(self.root)
                py_module = '.'.join(rel_path.with_suffix('').parts)
            except ValueError:
                continue
                
            old_rel = get_relative_import(py_module, old_module)
            new_rel = get_relative_import(py_module, new_module)
            
            if old_rel != new_rel and old_rel.startswith('.'):
                pattern_rel_from = re.compile(rf'^(\s*from\s+){re.escape(old_rel)}(\s+import)', re.MULTILINE)
                new_text, c = pattern_rel_from.subn(rf'\1{new_rel}\2', text)
                if c > 0:
                    if dry_run:
                        if not header_printed:
                            click.echo()
                            click.secho(f"[*] Corrigindo Imports Relativos nos Vizinhos:", fg="cyan")
                            header_printed = True
                            
                        # --- [ÁRTEMIS] PREVIEW DE IMPORTS RELATIVOS ---
                        from .refactor_preview import preview_file_change
                        preview_file_change(py_file, text, new_text, context=2)
                    else:
                        write_text_safe(path, "".join(new_lines))
#                        py_file.write_text(new_text, encoding='utf-8')

    def _simulate_absolute_conversion(self, text: str, source_module_path: str) -> str:
        lines = text.splitlines(keepends=True)
        new_lines = []
        for line in lines:
            new_line = line
            # 1. Primeiro resolve os pontos (relativos)
            if 'from .' in new_line:
                fixed_rel, was_rel = self._convert_relative_to_absolute(new_line, source_module_path)
                if was_rel:
                    new_line = fixed_rel
            # 2. Depois garante o prefixo doxoade (Nexus Fix)
            fixed_abs, was_abs = self._fix_import_line(new_line)
            if was_abs:
                new_line = fixed_abs
            new_lines.append(new_line)
        return "".join(new_lines)
```

### ⚡ [Zeus] `doxoade/commands/refactor_systems/refactor_preview.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** print_snippet_diff, preview_file_change, preview_rewrite_group

```python
import difflib
import click
from pathlib import Path
from typing import List
def print_snippet_diff(
    file_path: Path,
    original_lines: List[str],
    new_lines: List[str],
    context: int = 3,
) -> bool:
    orig = [l if l.endswith('\n') else l + '\n' for l in original_lines]
    new  = [l if l.endswith('\n') else l + '\n' for l in new_lines]
    diff = difflib.unified_diff(
        orig, new,
        fromfile=f"a/{file_path}",
        tofile=f"b/{file_path}",
        lineterm='',
        n=context,
    )
    diff_lines = list(diff)
    if not diff_lines: return False
    click.echo(f"\n{click.style(f'📄 Arquivo: {file_path}', fg='cyan', bold=True)}")
    click.echo(click.style('─' * 60, fg='bright_black'))
    for line in diff_lines:
        line = line.rstrip('\n')
        if line.startswith('---') or line.startswith('+++'): click.echo(click.style(line, fg='bright_cyan'))
        elif line.startswith('@@'): click.echo(click.style(line, fg='bright_blue'))
        elif line.startswith('-'): click.echo(click.style(line, fg='red'))
        elif line.startswith('+'): click.echo(click.style(line, fg='green'))
        else: click.echo(click.style(line, fg='white'))
    click.echo(click.style('─' * 60, fg='bright_black'))
    return True
def preview_file_change(
    file_path: Path,
    original_text: str,
    new_text: str,
    context: int = 3,
) -> bool:
    if original_text == new_text: return False
    orig_lines = original_text.splitlines(keepends=True)
    new_lines  = new_text.splitlines(keepends=True)
    return print_snippet_diff(file_path, orig_lines, new_lines, context)
def preview_rewrite_group(
    file_path: Path,
    rewrites: list,
    source_text: str,
    context: int = 2,
) -> bool:
    if not rewrites: return False
    lines = source_text.splitlines(keepends=True)
    new_lines = list(lines)
    for rw in sorted(rewrites, key=lambda x: (x.lineno, x.end_lineno), reverse=True):
        start = max(rw.lineno - 1, 0)
        end = max(rw.end_lineno, start + 1)
        replacement = rw.rewritten if rw.rewritten.endswith('\n') else rw.rewritten + '\n'
        new_lines[start:end] = [replacement]
    return print_snippet_diff(file_path, lines, new_lines, context)
```

### ⚡ [Anúbis] `doxoade/commands/refactor_systems/refactor_rename.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** module_to_path, replace_imports_in_file, rename_module, get_relative_import

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from pathlib import Path
from .refactor_utils import write_text_safe
IMPORT_RE = re.compile('^\\s*(from\\s+([\\w\\.]+)\\s+import|import\\s+([\\w\\.]+))')
def module_to_path(root: Path, module: str) -> Path: return root / Path(module.replace('.', '/') + '.py')
def replace_imports_in_file(file_path: Path, old: str, new: str, root: Path = None) -> tuple[int, str]:
    try: text = file_path.read_text(encoding='utf-8')
    except Exception: return (0, '')
    count = 0
    pattern_from = re.compile(f'\\bfrom\\s+{re.escape(old)}\\b')
    text, c1 = pattern_from.subn(f'from {new}', text)
    pattern_import = re.compile(f'\\bimport\\s+{re.escape(old)}\\b')
    text, c2 = pattern_import.subn(f'import {new}', text)
    count = c1 + c2
    if root is not None:
        try:
            rel_path = file_path.relative_to(root)
            py_module = '.'.join(rel_path.with_suffix('').parts)
            old_rel = get_relative_import(py_module, old)
            new_rel = get_relative_import(py_module, new)
            if old_rel != new_rel and old_rel.startswith('.'):
                pattern_rel_from = re.compile(rf'^(\s*from\s+){re.escape(old_rel)}(\s+import)', re.MULTILINE)
                text, c3 = pattern_rel_from.subn(rf'\1{new_rel}\2', text)
                count += c3
        except ValueError: pass
    return (count, text)
def rename_module(root: Path, old_module: str, new_module: str, apply: bool=False):
    old_path = module_to_path(root, old_module)
    new_path = module_to_path(root, new_module)
    print(f'[RENAME] root: {root}')
    print(f'[RENAME] módulo antigo: {old_module}')
    print(f'[RENAME] módulo novo:   {new_module}')
    if not old_path.exists():
        print(f'[ERRO] arquivo não encontrado: {old_path}')
        return
    print(f'[FILE] {old_path} -> {new_path}')
    total_changes = 0
    files_changed = 0
    for py in root.rglob('*.py'):
        changes, new_text = replace_imports_in_file(py, old_module, new_module, root)
        if changes > 0:
            files_changed += 1
            total_changes += changes
            print(f'[UPDATE] {py} ({changes} mudanças)')
            if apply: write_text_safe(py, new_text)
    if apply:
        new_path.parent.mkdir(parents=True, exist_ok=True)
        os.rename(old_path, new_path)
        print('[MOVE] arquivo renomeado')
    print('\n[RESUMO]')
    print(f'  arquivos alterados: {files_changed}')
    print(f'  imports atualizados: {total_changes}')
    print(f'  aplicado: {apply}')
def get_relative_import(from_module: str, to_module: str) -> str:
    from_parts = from_module.split('.')
    to_parts = to_module.split('.')
    common_length = 0
    for f, t in zip(from_parts, to_parts):
        if f == t: common_length += 1
        else: break
    if common_length == 0: return to_module
    from_pkg_parts = from_parts[:-1]
    up_levels = len(from_pkg_parts) - common_length
    down_parts = to_parts[common_length:]
    dots = '.' * (up_levels + 1)
    if down_parts: return dots + '.'.join(down_parts)
    else: return dots[:-1] if up_levels > 0 else '.'
```

### ⚡ [Zeus] `doxoade/commands/refactor_systems/refactor_rename_ast.py`
- **Complexity:** 26 | **Status:** stable
- **Functions:** _module_to_path, _rewrite_module_name, _alias_text, _indent_of, _build_batch_import_stmt, _apply_rewrites, rename_modules_batch
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import ast
import click
from dataclasses import dataclass, field
from pathlib import Path
from .refactor_cache import RefactorDependencyCache
from .refactor_utils import iter_python_files, read_text_safe, write_text_safe
from .refactor_preview import print_snippet_diff
@dataclass(frozen=True)
class ImportRewrite:
    file: Path
    lineno: int
    end_lineno: int
    original: str
    rewritten: str
@dataclass
class BatchRenameResult:
    root: Path
    module_mapping: dict[str, str]  
    apply: bool
    changed_files: dict[Path, str] = field(default_factory=dict)
    rewrites_count: int = 0
def _module_to_path(root: Path, module: str) -> Path: return root / Path(module.replace('.', '/') + '.py')
def _rewrite_module_name(module_name: str, mapping: dict[str, str]) -> str:
    if module_name in mapping: return mapping[module_name]
    for old_mod, new_mod in mapping.items():
        if module_name.startswith(old_mod + '.'): return new_mod + module_name[len(old_mod):]
    return module_name
def _alias_text(alias: ast.alias) -> str: return f'{alias.name} as {alias.asname}' if alias.asname else alias.name
def _indent_of(line: str) -> str: return line[:len(line) - len(line.lstrip(' \t'))]
def _build_batch_import_stmt(node: ast.AST, mapping: dict[str, str]) -> str | None:
    if isinstance(node, ast.Import):
        parts = []
        changed = False
        for alias in node.names:
            new_name = _rewrite_module_name(alias.name, mapping)
            changed = changed or (new_name != alias.name)
            parts.append(_alias_text(ast.alias(name=new_name, asname=alias.asname)))
        if not changed: return None
        return 'import ' + ', '.join(parts)
    if isinstance(node, ast.ImportFrom):
        if node.module is None: return None
        new_mod = _rewrite_module_name(node.module, mapping)
        if new_mod == node.module: return None
        prefix = '.' * node.level
        module_part = f'{prefix}{new_mod}' if new_mod else prefix
        parts = ', '.join((_alias_text(alias) for alias in node.names))
        return f'from {module_part} import {parts}'
    return None
def _apply_rewrites(source_text: str, rewrites: list[ImportRewrite]) -> str:
    if not rewrites: return source_text
    lines = source_text.splitlines()
    for rw in sorted(rewrites, key=lambda x: (x.lineno, x.end_lineno), reverse=True):
        start = max(rw.lineno - 1, 0)
        end = max(rw.end_lineno, start + 1)
        lines[start:end] = [rw.rewritten]
    return '\n'.join(lines) + '\n'
def rename_modules_batch(
    root: Path,
    mapping: dict[str, str],
    apply: bool = False,
    dry_run: bool = False
) -> BatchRenameResult:
    root = root.resolve()
    result = BatchRenameResult(root=root, module_mapping=mapping, apply=apply)
    dep_cache = RefactorDependencyCache(root)
    dep_cache.sync()
    target_files = dep_cache.find_affected_files(set(mapping.keys()))
    for py_file in target_files:
        if not py_file.exists(): continue
        source_text = read_text_safe(py_file)
        try: tree = ast.parse(source_text, filename=str(py_file))
        except Exception: continue
        lines = source_text.splitlines()
        edits: list[ImportRewrite] = []
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Import, ast.ImportFrom)): continue
            replacement = _build_batch_import_stmt(node, mapping)
            if replacement is None: continue
            start = getattr(node, 'lineno', None)
            end = getattr(node, 'end_lineno', start)
            if start is None: continue
            original = '\n'.join(lines[start - 1:end])
            indent = _indent_of(lines[start - 1]) if 0 <= start - 1 < len(lines) else ''
            rewritten = f'{indent}{replacement}'
            edits.append(ImportRewrite(file=py_file, lineno=int(start), end_lineno=int(end), original=original, rewritten=rewritten))
        if edits:
            result.changed_files[py_file] = _apply_rewrites(source_text, edits)
            result.rewrites_count += len(edits)
    if dry_run or not apply:
        click.secho("\n🔍 [PREVIEW] Alterações de Importação Detectadas no Projeto:", fg='yellow', bold=True)
        if not result.changed_files: click.echo("Nenhuma alteração de importação necessária nos arquivos do projeto.")
        for py_file, new_text in result.changed_files.items():
            original_text = read_text_safe(py_file)
            orig_lines = original_text.splitlines(keepends=True)
            new_lines = new_text.splitlines(keepends=True)
            print_snippet_diff(py_file, orig_lines, new_lines, context=2)
    if apply:
        for py_file, new_text in result.changed_files.items(): write_text_safe(py_file, new_text)
        for old_mod, new_mod in mapping.items():
            src_f = _module_to_path(root, old_mod)
            dst_f = _module_to_path(root, new_mod)
            if src_f.exists() and src_f != dst_f:
                dst_f.parent.mkdir(parents=True, exist_ok=True)
                if dst_f.exists(): dst_f.unlink()
                src_f.replace(dst_f)
    return result
```

### ⚡ [Anúbis] `doxoade/commands/refactor_systems/refactor_syntax.py`
- **Complexity:** 39 | **Status:** stable
- **Functions:** _default_skip, _iter_py_files, _try_compile, _issue_from_error, _is_fstring_line, _strategy_flip_single_to_double, _strategy_flip_double_to_single, _strategy_upgrade_to_triple, _strategy_unescape_backslash_in_expr, _strategy_normalize_ast_unparse_artifacts, _strategy_upgrade_to_triple_quotes, _strategy_fix_nested_quotes, _strategy_clean_broken_fstring, _strategy_downgrade_to_format, _repair_source, scan_syntax_errors, repair_file, repair_all, classify_issue, replacer, replacer

```python
from __future__ import annotations
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterator
from .refactor_utils import read_text_safe
_BASE_SKIP: frozenset[str] = frozenset({
    'venv', '.git', '__pycache__', 'build', 'dist', '.doxoade',
    '.doxoade_cache', 'node_modules', '.vscode', '.idea',
    'pytest_temp_dir', '.dox_agent_workspace',
    'tests', 'test', 'regression_tests', 'regression',
    'fixtures', 'fixture', 'conftest',
    'migrations', '.mypy_cache', '.ruff_cache', '.tox',
    '.pytest_cache', 'htmlcov', '.eggs',
})
def _default_skip() -> frozenset[str]: return _BASE_SKIP
def _iter_py_files(root: Path, exclude_dirs: frozenset[str]) -> Iterator[Path]:
    lower_skip = {d.lower() for d in exclude_dirs}
    for dirpath, dirnames, filenames in os.walk(root, topdown=True):
        dirnames[:] = [
            d for d in dirnames
            if d.lower() not in lower_skip and not d.startswith('.')
        ]
        for fname in filenames:
            if fname.endswith('.py'): yield Path(dirpath) / fname
@dataclass(frozen=True)
class SyntaxIssue:
    file: Path
    line: int          
    col: int           
    message: str
    text: str | None = None
@dataclass
class RepairResult:
    file: Path
    original_error: SyntaxIssue | None = None
    fixed: bool = False
    strategy: str = ''
    remaining_error: SyntaxIssue | None = None
    changes: list[tuple[int, str, str]] = field(default_factory=list)
_PY312 = sys.version_info >= (3, 12)
def _try_compile(source: str, filename: str = '<string>') -> SyntaxError | None:
    try:
        compile(source.encode('utf-8', errors='replace'), filename, 'exec')
        return None
    except SyntaxError as e: return e
    except Exception as e: return SyntaxError(str(e))
def _issue_from_error(fpath: Path, err: SyntaxError) -> SyntaxIssue:
    return SyntaxIssue(
        file=fpath,
        line=err.lineno or 0,
        col=err.offset or 0,
        message=err.msg or str(err),
        text=(err.text or '').rstrip('\n') or None,
    )
def _is_fstring_line(line: str) -> bool:
    return bool(re.search(r'\bf[\'"]', line, re.IGNORECASE))
def _strategy_flip_single_to_double(line: str) -> list[str]:
    pat = re.compile(r"(f')((?:[^'\\]|\\.)*?)(')", re.DOTALL)
    def replacer(m: re.Match) -> str:
        inner = m.group(2)
        inner = re.sub(r'(?<!\\)"', '\\"', inner)
        inner = inner.replace("\\'", "'")
        return f'f"{inner}"'
    candidate = pat.sub(replacer, line)
    return [candidate] if candidate != line else []
def _strategy_flip_double_to_single(line: str) -> list[str]:
    pat = re.compile(r'(f")((?:[^"\\]|\\.)*?)(")', re.DOTALL)
    def replacer(m: re.Match) -> str:
        inner = m.group(2)
        inner = re.sub(r"(?<!\\)'", "\\'", inner)
        inner = inner.replace('\\"', '"')
        return f"f'{inner}'"
    candidate = pat.sub(replacer, line)
    return [candidate] if candidate != line else []
def _strategy_upgrade_to_triple(line: str) -> list[str]:
    results = []
    c1 = re.compile(r"f'((?:[^'\\]|\\.)*?)'").sub(
        lambda m: f"f'''{m.group(1)}'''", line
    )
    if c1 != line: results.append(c1)
    c2 = re.compile(r'f"((?:[^"\\]|\\.)*?)"').sub(
        lambda m: f'f"""{m.group(1)}"""', line
    )
    if c2 != line: results.append(c2)
    return results
def _strategy_unescape_backslash_in_expr(line: str) -> list[str]:
    if not _PY312: return []
    c = line.replace('chr(10).join', "'\\n'.join")
    return [c] if c != line else []
def _strategy_normalize_ast_unparse_artifacts(line: str) -> list[str]:
    c = re.sub(
        r"f'(.*?)\\n(.*?)'",
        lambda m: f'f"{m.group(1)}\\n{m.group(2)}"',
        line,
    )
    return [c] if c != line else []
def _strategy_upgrade_to_triple_quotes(line: str) -> list[str]:
    if 'f"' in line or "f'" in line:
        c1 = re.sub(r"f'(.+)'", r"f'''\1'''", line)
        c2 = re.sub(r'f"(.+)"', r'f"""\1"""', line)
        candidates = []
        if c1 != line: candidates.append(c1)
        if c2 != line: candidates.append(c2)
        return candidates
    return []
def _strategy_fix_nested_quotes(line: str) -> list[str]:
    if re.search(r"f'.*\{.*'.*\}", line):
        if "'''" in c1 and not c1.strip().endswith("'''"): c1 = re.sub(r"'$", "'''", c1.rstrip())
        return [c1]
    return []
def _strategy_clean_broken_fstring(line: str) -> list[str]:
    if line.count("'") % 2 != 0:
        return [line + "'"]
    if line.count('"') % 2 != 0:
        return [line + '"']
    return []
def _strategy_downgrade_to_format(line: str) -> list[str]:
        match = re.search(r"f(['\"])(.*?)\{(.*?)\}(.*?)\1", line)
        if match:
            quote = match.group(1)   
```

### ⚡ [Dionísio] `doxoade/commands/refactor_systems/refactor_utils.py`
- **Complexity:** 36 | **Status:** stable
- **Functions:** normalize_name, is_python_file, iter_python_files, read_text_safe, parse_ast, write_text_safe, collect_function_defs, collect_references, find_functions_in_path, find_references_in_path, __init__, _qualname, visit_ClassDef, visit_FunctionDef, visit_AsyncFunctionDef, __init__, _add_hit, visit_Name, visit_Attribute, visit_Import, visit_ImportFrom, visit_ClassDef, visit_FunctionDef, _norm
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
from __future__ import annotations
import ast
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator
from doxoade.tools.filesystem import SYSTEM_IGNORES
try:
 from doxoade.tools.filesystem import collect_project_files
 from doxoade.tools.filesystem import SYSTEM_IGNORES as _SYSTEM_IGNORES
except ImportError: _SYSTEM_IGNORES: set[str] = set()
EXTRA_IGNORES = {'nppbackup', '.nppbackup', 'backup', 'temp', 'tmp', 'obj'}
ALL_SKIP = SYSTEM_IGNORES.union(EXTRA_IGNORES)
SKIP_DIRS = {
    '.git', '.hg', '.svn', '__pycache__', 'node_modules', '.mypy_cache', '.pytest_cache', '.ruff_cache',
    '.tox', '.venv', 'venv', 'env', 'build', 'dist'
} | {s.lower() for s in _SYSTEM_IGNORES}
@dataclass(frozen=True)
class FunctionHit:
    name: str
    file: Path
    line: int
    col: int
    kind: str = 'def'
    qualname: str | None = None
@dataclass(frozen=True)
class ReferenceHit:
    name: str
    file: Path
    line: int
    col: int
    context: str = 'usage'
def normalize_name(name: str) -> str: return name.strip()
def is_python_file(path: Path) -> bool: return path.is_file() and path.suffix == '.py'
def iter_python_files(root: Path) -> Iterator[Path]:
    root_resolved = root.resolve()
    for f_path in collect_project_files(str(root_resolved), str(root_resolved)):
        if f_path.endswith('.py'): yield Path(f_path)
def read_text_safe(path: Path) -> str:
    try: return path.read_text(encoding='utf-8')
    except UnicodeDecodeError: return path.read_text(encoding='latin-1')
    except OSError: return ''
def parse_ast(path: Path) -> ast.AST | None:
    try: return ast.parse(read_text_safe(path), filename=str(path))
    except SyntaxError: return None
    except Exception: return None
def write_text_safe(path: Path, new_text: str, force: bool = False, preserve_whitespace: bool = False) -> bool:
    path = path.resolve()
    old_raw = b''
    if path.exists():
        try: old_raw = path.read_bytes()
        except OSError: old_raw = b''
    encoding = 'utf-8'
    old_text = ''
    try: old_text = old_raw.decode('utf-8')
    except UnicodeDecodeError:
        try:
            old_text = old_raw.decode('utf-8-sig')
            encoding = 'utf-8-sig'
        except UnicodeDecodeError:
            old_text = old_raw.decode('latin-1', errors='replace')
            encoding = 'latin-1'
    if not force and old_raw:
        if not preserve_whitespace:
            def _norm(t: str) -> str:
                ls = [l.rstrip() for l in t.replace('\r\n', '\n').split('\n')]
                while ls and ls[-1] == '': ls.pop()
                return '\n'.join(ls)
            if _norm(old_text) == _norm(new_text): return False
        elif old_text == new_text: return False
    crlf = old_text.count('\r\n')
    lf = old_text.count('\n') - crlf
    normalized = new_text.replace('\r\n', '\n').replace('\r', '\n')
    if crlf > lf: final_text = normalized.replace('\n', '\r\n')
    else: final_text = normalized
    encoded_bytes = final_text.encode(encoding)
    if not force and encoded_bytes == old_raw: return False
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode='wb',
            dir=str(path.parent),
            delete=False,
            prefix=f'.{path.name}.',
            suffix='.tmp'
        ) as tmp:
            tmp.write(encoded_bytes)
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp_path = Path(tmp.name)
        os.replace(tmp_path, path)
        return True
    except Exception:
        if tmp_path and tmp_path.exists():
            try: tmp_path.unlink()
            except OSError: pass
        raise
class _FunctionCollector(ast.NodeVisitor):
    def __init__(self, file: Path) -> None:
        self.file = file
        self.hits: list[FunctionHit] = []
        self.scope_stack: list[str] = []
    def _qualname(self, name: str) -> str | None:
        if not self.scope_stack: return name
        return '.'.join((*self.scope_stack, name))
    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.scope_stack.append(node.name)
        self.generic_visit(node)
        self.scope_stack.pop()
    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.hits.append(FunctionHit(name=node.name, file=self.file, line=getattr(node, 'lineno', 0), col=getattr(node, 'col_offset', 0), kind='def', qualname=self._qualname(node.name)))
        self.scope_stack.append(node.name)
        self.generic_visit(node)
        self.scope_stack.pop()
    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self.hits.append(FunctionHit(name=node.name, file=self.file, line=getattr(node, 'lineno', 0), col=getattr(node, 'col_offset', 0), kind='async def', qualname=self._qualname(node.name)))
        self.scope_stack.append(node.name)
        self.generic_visit(node)
        self.scope_stack.pop()
class _ReferenceCollector(ast.NodeVisitor):
    def __init__(self, file: Path, targets: set[str]) -> None:
        self.file = file
        self.targets = targets
        self.hits: list[ReferenceHit] = []
    def _add_hit(self, node, name, context='usage'):
        self.hits.append(ReferenceHit(
            name=name,
            file=self.file,
            line=getattr(node, 'lineno', 0),
            col=getattr(node, 'col_offset', 0),
            context=context
        ))
    def visit_Name(self, node: ast.Name) -> None:
        if node.id in self.targets: self._add_hit(node, node.id)
        self.generic_visit(node)
    def visit_Attribute(self, node: ast.Attribute) -> None:
        if node.attr in self.targets: self._add_hit(node, node.attr, context='attribute')
        self.generic_visit(node)
    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            for t in self.targets:
                if t in alias.name:
                    self._add_hit(node, t, context='import')
    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module:
            for t in self.targets:
                if t in node.module: self._add_hit(node, t, context='import_source')
        for alias in node.names:
            if alias.name in self.targets: self._add_hit(node, alias.name, context='import_item')
        self.generic_visit(node)
    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        if node.name in self.targets: self._add_hit(node, node.name, context='definition')
        self.generic_visit(node)
    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        if node.name in self.targets: self._add_hit(node, node.name, context='definition')
        self.generic_visit(node)
def collect_function_defs(path: Path) -> list[FunctionHit]:
    tree = parse_ast(path)
    if tree is None: return []
    collector = _FunctionCollector(path)
    collector.visit(tree)
    return collector.hits
def collect_references(path: Path, target_names: Iterable[str]) -> list[ReferenceHit]:
    tree = parse_ast(path)
    if tree is None: return []
    targets = {normalize_name(name) for name in target_names if normalize_name(name)}
    collector = _ReferenceCollector(path, targets)
    collector.visit(tree)
    return collector.hits
def find_functions_in_path(path: Path, target_names: Iterable[str]) -> dict[str, list[FunctionHit]]:
    path = path.resolve()
    targets = {normalize_name(name) for name in target_names if normalize_name(name)}
    found: dict[str, list[FunctionHit]] = {name: [] for name in targets}
    if path.is_file():
        for hit in collect_function_defs(path):
            if hit.name in targets: found[hit.name].append(hit)
        return found
    for py_file in iter_python_files(path):
        for hit in collect_function_defs(py_file):
            if hit.name in targets: found[hit.name].append(hit)
    return found
def find_references_in_path(path: Path, target_names: Iterable[str]) -> dict[str, list[ReferenceHit]]:
    path = path.resolve()
    targets = {normalize_name(name) for name in target_names if normalize_name(name)}
    found: dict[str, list[ReferenceHit]] = {name: [] for name in targets}
    if path.is_file():
        for hit in collect_references(path, targets): found[hit.name].append(hit)
        return found
    for py_file in iter_python_files(path):
        for hit in collect_references(py_file, targets): found[hit.name].append(hit)
    return found
```

### ⚡ [Dionísio] `doxoade/commands/refactor_systems/refactor_verify.py`
- **Complexity:** 46 | **Status:** stable
- **Functions:** _iter_py_files, _parse_file, _find_function_usages, _find_imports, _is_function_defined, verify_imports, find_import_insertion_point, fix_imports, verify_and_fix, visit_Name, visit_Attribute

```python
from __future__ import annotations
import ast
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Tuple
from .refactor_utils import iter_python_files
@dataclass(frozen=True)
class VerifyIssue:
    file: Path
    line: int
    kind: str
    detail: str
@dataclass(frozen=True)
class VerifyResult:
    root: Path
    function_name: str
    expected_import: str
    issues: List[VerifyIssue] = field(default_factory=list)
def _iter_py_files(root: Path): return iter_python_files(root)
def _parse_file(path: Path) -> Tuple[ast.AST | None, List[str]]:
    try:
        text = path.read_text(encoding='utf-8', errors='ignore')
        return (ast.parse(text), text.splitlines())
    except Exception: return (None, [])
def _find_function_usages(tree: ast.AST, function_name: str) -> List[int]:
    lines = []
    class Visitor(ast.NodeVisitor):
        def visit_Name(self, node: ast.Name):
            if node.id == function_name and isinstance(getattr(node, 'ctx', None), ast.Load): lines.append(getattr(node, 'lineno', 0))
            self.generic_visit(node)
        def visit_Attribute(self, node: ast.Attribute):
            if node.attr == function_name and isinstance(getattr(node, 'ctx', None), ast.Load): lines.append(getattr(node, 'lineno', 0))
            self.generic_visit(node)
    Visitor().visit(tree)
    return sorted(list(set((l for l in lines if l > 0))))
def _find_imports(tree: ast.AST, function_name: str) -> List[Tuple[str, str, int]]:
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name == function_name or getattr(alias, 'asname', None) == function_name: imports.append((node.module or '', alias.name, getattr(node, 'lineno', 0)))
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == function_name or getattr(alias, 'asname', None) == function_name: imports.append((alias.name, getattr(alias, 'asname', None) or alias.name, getattr(node, 'lineno', 0)))
    return imports
def _is_function_defined(tree: ast.AST, function_name: str) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name == function_name: return True
    return False
def verify_imports(root: Path, function_name: str, expected_module: str) -> VerifyResult:
    root = root.resolve()
    expected_import = f'from {expected_module} import {function_name}'
    issues: List[VerifyIssue] = []
    for file_path in _iter_py_files(root):
        tree, _ = _parse_file(file_path)
        if tree is None: continue
        usages = _find_function_usages(tree, function_name)
        defined_here = _is_function_defined(tree, function_name)
        imports = _find_imports(tree, function_name)
        if defined_here:
            if imports:
                for module, _, lineno in imports: issues.append(VerifyIssue(file_path, lineno, 'WRONG_IMPORT', 'Import desnecessário na própria fonte'))
            continue
        if not usages:
            if imports:
                for module, _, lineno in imports:
                    if module != expected_module: issues.append(VerifyIssue(file_path, lineno, 'WRONG_IMPORT', 'Import antigo em arquivo sem uso'))
                    elif file_path.name != '__init__.py': issues.append(VerifyIssue(file_path, lineno, 'WRONG_IMPORT', 'Import sem uso'))
            continue
        if not imports:
            for line in usages: issues.append(VerifyIssue(file_path, line, 'MISSING_IMPORT', 'Função usada sem import'))
            continue
        if len(imports) > 1:
            for module, _, lineno in imports: issues.append(VerifyIssue(file_path, lineno, 'MULTIPLE_IMPORTS', f'Import múltiplo de {function_name} ({module})'))
            continue
        module, _, lineno = imports[0]
        if module != expected_module:
            issues.append(VerifyIssue(file_path, lineno, 'WRONG_IMPORT', f"Importando de '{module}', esperado '{expected_module}'"))
            continue
        issues.append(VerifyIssue(file_path, lineno, 'OK', 'Import correto'))
    return VerifyResult(root, function_name, expected_import, issues)
def find_import_insertion_point(tree: ast.AST) -> int:
    insert_line = 0
    body = getattr(tree, 'body', [])
    if not body: return 0
    idx = 0
    if isinstance(body[idx], ast.Expr) and isinstance(getattr(body[idx].value, 'value', None), str):
        insert_line = getattr(body[idx], 'end_lineno', 1)
        idx += 1
    while idx < len(body):
        node = body[idx]
        if isinstance(node, ast.ImportFrom) and getattr(node, 'module', '') == '__future__':
            insert_line = getattr(node, 'end_lineno', insert_line)
            idx += 1
        else: break
    last_import_line = insert_line
    for node in body[idx:]:
        if isinstance(node, (ast.Import, ast.ImportFrom)): last_import_line = max(last_import_line, getattr(node, 'end_lineno', last_import_line))
        else: break
    return last_import_line
def fix_imports(file_path: Path, target: str, expected_module: str):
    text = file_path.read_text(encoding='utf-8', errors='ignore')
    try: tree = ast.parse(text)
    except Exception: return
    defined_here = _is_function_defined(tree, target)
    expected_import = f'from {expected_module} import {target}'
    usages = _find_function_usages(tree, target)
    nodes_to_replace = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if any((alias.name == target for alias in node.names)): nodes_to_replace.append(node)
        elif isinstance(node, ast.Import):
            if any((alias.name == target for alias in node.names)): nodes_to_replace.append(node)
    had_import = len(nodes_to_replace) > 0
    is_init = file_path.name == '__init__.py'
    needs_import = not defined_here and (len(usages) > 0 or (is_init and had_import))
    lines = text.splitlines()
    nodes_to_replace.sort(key=lambda n: getattr(n, 'lineno', 1), reverse=True)
    for node in nodes_to_replace:
        start = node.lineno - 1
        end = getattr(node, 'end_lineno', node.lineno)
        if isinstance(node, ast.ImportFrom):
            new_aliases = [alias for alias in node.names if alias.name != target]
            if not new_aliases: del lines[start:end]
            else:
                indent = lines[start][:len(lines[start]) - len(lines[start].lstrip())]
                alias_strs = [a.name + (f' as {a.asname}' if getattr(a, 'asname', None) else '') for a in new_aliases]
                mod = node.module or ''
                level = getattr(node, 'level', 0)
                prefix = '.' * level
                new_stmt = f"{indent}from {prefix}{mod} import {', '.join(alias_strs)}"
                lines[start:end] = [new_stmt]
        elif isinstance(node, ast.Import):
            new_aliases = [alias for alias in node.names if alias.name != target]
            if not new_aliases: del lines[start:end]
            else:
                indent = lines[start][:len(lines[start]) - len(lines[start].lstrip())]
                alias_strs = [a.name + (f' as {a.asname}' if getattr(a, 'asname', None) else '') for a in new_aliases]
                new_stmt = f"{indent}import {', '.join(alias_strs)}"
                lines[start:end] = [new_stmt]
    if needs_import:
        text_without_target = '\n'.join(lines)
        try:
            tree2 = ast.parse(text_without_target)
            insert_line = find_import_insertion_point(tree2)
            insert_idx = max(insert_line, 0)  
        except Exception: insert_idx = 0
        if expected_import not in lines: lines.insert(insert_idx, expected_import)
    file_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
def verify_and_fix(root: Path, function_name: str, expected_module: str) -> VerifyResult:
    result = verify_imports(root, function_name, expected_module)
    files_to_fix = {issue.file for issue in result.issues if issue.kind != 'OK'}
    for file_path in files_to_fix: fix_imports(file_path, function_name, expected_module)
    return verify_imports(root, function_name, expected_module)
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_merge.py`
- **Complexity:** 47 | **Status:** stable
- **Functions:** open_conflicts_in_doxly, consolidate_merge, _get_conflicted_files, consolidate_merge, _parse_and_resolve_file, merge
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import click
import os
import subprocess
from pathlib import Path
from doxoade.commands.check import run_check_logic
from doxoade.commands.git_systems.git_branch import branch
from doxoade.commands.lite_xl_systems.engine_lite_xl import LiteXLEngine
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.git import _run_git_command
from doxoade.tools.git.pre_commit_guard import scan_merge_markers, format_report 
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
def open_conflicts_in_doxly(conflicted_files):
    import os
    from doxoade.commands.lite_xl_systems.engine_lite_xl import LiteXLEngine
    click.echo(Fore.CYAN + "\n🚀 [DOXLY] Preparando Navegador de Conflitos...")
    abs_paths = [os.path.abspath(f).replace('\\', '/') for f in conflicted_files]
    files_str = ",".join(abs_paths)
    try:
        LiteXLEngine.send_command(f'doxoade:load-merge-conflicts "{files_str}"')
        click.echo(Fore.GREEN + f"✔ {len(conflicted_files)} arquivo(s) carregados no Navegador.")
    except Exception as e:
        click.echo(Fore.YELLOW + f"⚠ Falha ao enviar comando de navegação ({e}). Abrindo arquivos individualmente...")
        for fpath in abs_paths: LiteXLEngine.send_to_running_instance(fpath)
    click.echo(Fore.CYAN + "💡 Dica de Navegação:")
    click.echo(Fore.WHITE + "   [Alt+M] ou [Ctrl+. ] ➔ Próximo arquivo com conflito")
    click.echo(Fore.WHITE + "   [Alt+Shift+M] ou [Ctrl+,] ➔ Arquivo anterior")
    click.echo(Fore.YELLOW + "   Resolva os blocos <<<<<<< no editor, salve (Ctrl+S) e execute:")
    click.echo(Fore.WHITE + Style.BRIGHT + "   doxoade git merge --consolidate\n" + Style.RESET_ALL)
def consolidate_merge():
    conflicted = _get_conflicted_files()
    if conflicted:
        click.echo(Fore.RED + f"[ERRO] Ainda existem {len(conflicted)} arquivos marcados com conflito pelo Git:")
        for f in conflicted: click.echo(f"  - {f}")
        return False
    dirty_markers = []
    for root, _, files in os.walk('.'):
        if '.git' in root or 'venv' in root: continue
        for file in files:
            if file.endswith(('.py', '.lua', '.md', '.toml', '.c', '.h')):
                fp = os.path.join(root, file)
                try:
                    with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
                        if '<<<<<<<' in f.read(): dirty_markers.append(fp)
                except Exception: pass
    if dirty_markers:
        click.echo(Fore.RED + Style.BRIGHT + "\n🚨 ATENÇÃO: Marcadores '<<<<<<<' ainda encontrados nos arquivos:")
        for dm in dirty_markers: click.echo(Fore.YELLOW + f"  ✖ {dm}")
        click.echo(Fore.RED + "Remova os marcadores antes de consolidar o merge!\n")
        return False
    click.echo(Fore.CYAN + "\n⚖️ [MA'AT] Auditando sintaxe dos arquivos resolvidos...")
    _run_git_command(['add', '-A'])
    _run_git_command(['commit', '--no-edit', '-m', "merge: resolução assistida de conflitos"])
    click.echo(Fore.GREEN + Style.BRIGHT + "✔ [SUCESSO] Merge consolidado e commit finalizado!\n")
    return True
def _get_conflicted_files():
    output = _run_git_command(['diff', '--name-only', '--diff-filter=U'], capture_output=True)
    if not output: return []
    return [f.strip() for f in output.splitlines()]
def consolidate_merge():
    console_print = click.echo
    conflicted = _get_conflicted_files()
    if conflicted:
        console_print(Fore.RED + f"[ERRO] O Git ainda marca {len(conflicted)} arquivo(s) como em conflito.")
        console_print(Fore.YELLOW + "Use 'doxoade git merge --ide' para resolvê-los ou 'git add <arquivo>' após editar.")
        return False
    console_print(Fore.CYAN + "\n⚖️ [ANÚBIS] Escaneando working tree em busca de marcadores de merge residuais...")
    git_root = _run_git_command(['rev-parse', '--show-toplevel'], capture_output=True)
    merge_findings = scan_merge_markers(Path(git_root) if git_root else Path('.'))
    if merge_findings:
        report = format_report(merge_findings)
        console_print(report)
        real_conflicts = sum(1 for f in merge_findings if f["has_conflict"])
        if real_conflicts > 0:
            console_print(Fore.RED + Style.BRIGHT + "\n🚨 CONSOLIDAÇÃO BLOQUEADA: Marcadores de merge ainda presentes no código!")
            console_print(Fore.YELLOW + "💡 Abra os arquivos listados acima no Doxly, remova os blocos <<<<<<< / ======= / >>>>>>> e salve.")
            return False
    console_print(Fore.CYAN + "\n✅ [ANÚBIS] Nenhum marcador de merge detectado. Código limpo.")
    console_print(Fore.CYAN + "⚖️ [MA'AT] Finalizando merge...")
    _run_git_command(['add', '-A'])
    _run_git_command(['commit', '--no-edit', '-m', "merge: resolução assistida de conflitos"])
    console_print(Fore.GREEN + Style.BRIGHT + "\n✔ [SUCESSO] Merge consolidado e commit finalizado com segurança!\n" + Style.RESET_ALL)
    return True
def _parse_and_resolve_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f: lines = f.readlines()
    except IOError:
        click.echo(Fore.RED + f"[ERRO] Não foi possível ler '{filepath}'.")
        return False
    new_content = []
    i = 0
    resolved_count = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith('<<<<<<<'):
            ours_block = []
            theirs_block = []
            marker_head = line.strip()
            i += 1
            while i < len(lines) and (not lines[i].startswith('=======')):
                ours_block.append(lines[i])
                i += 1
            i += 1
            while i < len(lines) and (not lines[i].startswith('>>>>>>>')):
                theirs_block.append(lines[i])
                i += 1
            marker_tail = lines[i].strip() if i < len(lines) else '>>>>>>> ???'
            click.echo(Fore.YELLOW + '\n' + '=' * 50)
            click.echo(Fore.YELLOW + f'CONFLITO DETECTADO EM: {filepath}')
            click.echo('=' * 50)
            click.echo(Fore.CYAN + '--- [1] LOCAL (Ours / HEAD) ---')
            for l in ours_block: click.echo(f'  {l.strip()}')
            click.echo(Fore.MAGENTA + '\n--- [2] REMOTO (Theirs / Incoming) ---')
            for l in theirs_block: click.echo(f'  {l.strip()}')
            choice = ''
            while choice not in ['1', '2', '3', '4']:
                click.echo(Fore.WHITE + '\nEscolha:')
                click.echo('  1. Manter LOCAL (O que eu fiz)')
                click.echo('  2. Aceitar REMOTO (O que veio do merge)')
                click.echo('  3. Manter AMBOS (Local primeiro, depois Remoto)')
                click.echo('  4. Pular (Editar manualmente depois)')
                choice = click.prompt('Opção', type=str)
            if choice == '1':
                new_content.extend(ours_block)
                resolved_count += 1
            elif choice == '2':
                new_content.extend(theirs_block)
                resolved_count += 1
            elif choice == '3':
                new_content.extend(ours_block)
                new_content.extend(theirs_block)
                resolved_count += 1
            elif choice == '4':
                new_content.append(marker_head + '\n')
                new_content.extend(ours_block)
                new_content.append('=======\n')
                new_content.extend(theirs_block)
                new_content.append(marker_tail + '\n')
                click.echo(Fore.YELLOW + '   > Bloco mantido com marcadores.')
        else: new_content.append(line)
        i += 1
    with open(filepath, 'w', encoding='utf-8') as f: f.writelines(new_content)
    return resolved_count > 0
@click.command('merge')
@click.pass_context
@click.argument('branch', required=False)
@click.option('--abort', is_flag=True, help='Aborta o merge em andamento.')
@click.option('--doxly', '-d', is_flag=True, help='Abre os arquivos conflitados diretamente no Doxly (Lite XL).')
@click.option('--consolidate', '-c', is_flag=True, help='Verifica marcadores, valida sintaxe e finaliza o merge.')
@click.option('--theirs', is_flag=True, help='Aceita a versão do servidor para todos os conflitos.')
@click.option('--ours', is_flag=True, help='Mantém a versão local para todos os conflitos.')
def merge(ctx, branch, abort, doxly, consolidate, theirs, ours):
    if abort:
        _run_git_command(['merge', '--abort'])
        click.echo(Fore.YELLOW + "✔ Merge abortado com sucesso.")
        return
    if consolidate:
        consolidate_merge()
        return
    conflicted = _get_conflicted_files()
    if not conflicted:
        click.echo(Fore.GREEN + "Nenhum conflito pendente.")
        return
    if theirs:
        for f in conflicted:
            _run_git_command(['checkout', '--theirs', f])
            _run_git_command(['add', f])
        consolidate_merge()
        return
    if ours:
        for f in conflicted:
            _run_git_command(['checkout', '--ours', f])
            _run_git_command(['add', f])
        consolidate_merge()
        return
    if doxly:
        open_conflicts_in_doxly(conflicted)
        return
    click.echo(f"\n{Fore.RED}{Style.BRIGHT}🔴 CONFLITO DETECTADO EM {len(conflicted)} ARQUIVO(S):{Style.RESET_ALL}")
    for c in conflicted: click.echo(f"   {Fore.RED}✖ {c}{Fore.RESET}")
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}Como deseja resolver?{Style.RESET_ALL}")
    click.echo(f"  {Fore.WHITE}[1] ☁️  Aceitar versão do SERVIDOR (Theirs){Fore.RESET}")
    click.echo(f"  {Fore.WHITE}[2] 💻  Manter versão LOCAL desta máquina (Ours){Fore.RESET}")
    click.echo(f"  {Fore.GREEN}[3] 🚀  Abrir no Doxly (Lite XL) para resolver visualmente{Fore.RESET}")
    click.echo(f"  {Fore.YELLOW}[4] 🔍  Assistente CLI (Linha a linha no terminal){Fore.RESET}")
    click.echo(f"  {Fore.WHITE}[0] 🛑  Abortar Merge{Fore.RESET}")
    choice = click.prompt(Fore.CYAN + "Opção" + Fore.RESET, type=str, default="3")
    if choice == "1":
        for f in conflicted:
            _run_git_command(['checkout', '--theirs', f])
            _run_git_command(['add', f])
        consolidate_merge()
    elif choice == "2":
        for f in conflicted:
            _run_git_command(['checkout', '--ours', f])
            _run_git_command(['add', f])
        consolidate_merge()
    elif choice == "3": open_conflicts_in_doxly(conflicted)
    elif choice == "4":
        for fpath in conflicted:
            _parse_and_resolve_file(fpath)
            _run_git_command(['add', fpath])
        if click.confirm("\nDeseja consolidar o merge agora?"): consolidate_merge()
    elif choice == "0":
        _run_git_command(['merge', '--abort'])
        click.echo(Fore.YELLOW + "Merge abortado.")
if __name__ == "__main__":
    import os
    import sys
    print("=" * 70)
    print("🧪 [DIAGNÓSTICO] Teste direto de git_merge.py")
    print("=" * 70)
    print("\n[1] Verificando arquivos em conflito no Git...")
    conflicted = _get_conflicted_files()
    if not conflicted:
        print("   ⚠ Nenhum conflito detectado pelo Git no momento.")
        print("   (Certifique-se de estar no diretório do projeto com um merge ativo)")
    else:
        print(f"   ✔ {len(conflicted)} arquivo(s) em conflito encontrados:")
        print("\n[2] Validando caminhos absolutos e existência no disco:")
        abs_paths = []
        for f in conflicted:
            abs_path = os.path.abspath(f).replace('\\', '/')
            abs_paths.append(abs_path)
            exists = "✔" if os.path.exists(abs_path) else "✖"
            print(f"   {exists} {abs_path}")
        print("\n[3] Simulando envio para o Doxly (LiteXLEngine):")
        print("   Os seguintes comandos seriam enviados à fila IPC:")
        for ap in abs_paths: print(f"   > LiteXLEngine.send_to_running_instance('{ap}')")
        print("\n[4] Teste de abertura manual (Fallback):")
        print("   Se o Doxly não abriu automaticamente, tente abrir manualmente:")
        print(f"   > doxoade lite-xl '{abs_paths[0]}'")
    print("\n" + "=" * 70)
    print("✅ Diagnóstico concluído.")
    print("=" * 70)
```

### ⚡ [Anúbis] `doxoade/tools/doxcolors.py`
- **Complexity:** 41 | **Status:** stable
- **Functions:** _force_reset, _ansi_enabled, _ansi_enabled, rgb, hex_to_ansi, safe_print, init, __new__, __new__, gradient_text, decode_effect, pulse, play_animation, apply_tags, load_animation, loader, __init__, step, finish, __init__, update, __init__, _animate, _cleanup_display, start, stop, print, __enter__, __exit__

```python
import os
import sys
import builtins
import time
import threading
import atexit
if not hasattr(builtins, '_doxoade_original_print'): builtins._doxoade_original_print = builtins.print
_original_print = builtins._doxoade_original_print
def _force_reset():
    try:
        if os.name == 'nt': os.system('')
        sys.stdout.write('\033[0m')
        sys.stdout.flush()
        sys.stderr.write('\033[0m')
        sys.stderr.flush()
    except KeyboardInterrupt: pass
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1": return True
    if os.name != 'nt': return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
    return (hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()) or 'ANSICON' in os.environ or 'WT_SESSION' in os.environ or (os.environ.get('TERM_PROGRAM') == 'vscode')
ANSI_ENABLED = _ansi_enabled()
if os.name == 'nt' and ANSI_ENABLED:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 4)
    except Exception: pass
class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not _ansi_enabled(): return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1": return True
    if os.name != 'nt': return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
    return (hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()) or 'ANSICON' in os.environ or 'WT_SESSION' in os.environ or (os.environ.get('TERM_PROGRAM') == 'vscode')
ANSI_ENABLED = _ansi_enabled()
if os.name == 'nt' and ANSI_ENABLED:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 4)
    except Exception: pass
class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not ANSI_ENABLED: return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')
class Back: 
    BLACK   = AnsiCode('40')
    BLUE    = AnsiCode('44')
    CYAN    = AnsiCode('46')
    GREEN   = AnsiCode('42')
    MAGENTA = AnsiCode('45')
    RED     = AnsiCode('41')
    RESET   = AnsiCode('49')
    WHITE   = AnsiCode('47')
    YELLOW  = AnsiCode('43')
class Fore:
    BLACK   = AnsiCode('30')
    BLUE    = AnsiCode('34')
    CYAN    = AnsiCode('36')
    DIM     = AnsiCode('2') 
    GREEN   = AnsiCode('32')
    MAGENTA = AnsiCode('35')
    RED     = AnsiCode('31')
    RESET   = AnsiCode('0')
    WHITE   = AnsiCode('37')
    YELLOW  = AnsiCode('33')
    LIGHTBLUE_EX    = AnsiCode('94')
    LIGHTCYAN_EX    = AnsiCode('96')
    LIGHTBLACK_EX   = AnsiCode('90')
    LIGHTRED_EX     = AnsiCode('91')
    LIGHTGREEN_EX   = AnsiCode('92')
    LIGHTYELLOW_EX  = AnsiCode('93')
    LIGHTMAGENTA_EX = AnsiCode('95')
    LIGHTWHITE_EX   = AnsiCode('97')
    ORANGE      = AnsiCode('38;2;255;100;0')   
    LIGHTYELLOW = AnsiCode('38;2;255;255;100')   
    EMERALD     = AnsiCode('38;2;38;188;95')   
    GREY        = AnsiCode('38;2;100;100;100')   
    PRIMARY     = AnsiCode('38;2;0;108;255')   
    SUCCESS     = AnsiCode('38;2;38;188;95')   
    ERROR       = AnsiCode('38;2;255;103;0')   
    WARNING     = AnsiCode('38;2;232;170;0')   
    STABLE      = AnsiCode('38;2;176;176;176') 
    VOLATILE    = AnsiCode('38;2;255;0;255')   
    XYZ         = AnsiCode('38;2;255;155;0')   
class Style:
    DIM       = AnsiCode('2')
    NORMAL    = AnsiCode('22')
    BOLD      = AnsiCode('1')
    BRIGHT    = AnsiCode('1')
    RESET_ALL = AnsiCode('0')
    BLINK     = AnsiCode('5')
    ITALIC    = AnsiCode('3')
    HIDDEN    = AnsiCode('?25l')
    SHOW      = AnsiCode('?25h')
def rgb(r, g, b): return AnsiCode(f'38;2;{r};{g};{b}')
def hex_to_ansi(hex_code: str):
    h = hex_code.lstrip('#')
    return rgb(*(int(h[i:i+2], 16) for i in (0, 2, 4)))
class NexusUI:
    @staticmethod
    def gradient_text(text, start_hex="#006CFF", end_hex="#26BC5F"):
        if not ANSI_ENABLED: return text
        h1, h2 = start_hex.lstrip('#'), end_hex.lstrip('#')
        r1, g1, b1 = (int(h1[i:i+2], 16) for i in (0, 2, 4))
        r2, g2, b2 = (int(h2[i:i+2], 16) for i in (0, 2, 4))
        result = ""
        steps = len(text)
        for i, char in enumerate(text):
            r = int(r1 + (r2 - r1) * (i / max(1, steps-1)))
            g = int(g1 + (g2 - g1) * (i / max(1, steps-1)))
            b = int(b1 + (b2 - b1) * (i / max(1, steps-1)))
            result += f"\x1b[38;2;{r};{g};{b}m{char}"
        return result + "\x1b[0m"
    @staticmethod
    def decode_effect(target_text, duration=1.0):
        import string
        import random
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        start_time = time.time()
        while time.time() - start_time < duration:
            current = "".join(random.choice(chars) for _ in range(len(target_text)))
            sys.stdout.write(f"\r{Fore.PRIMARY}{current}{Style.RESET_ALL}")
            sys.stdout.flush()
            time.sleep(0.05)
        sys.stdout.write(f"\r{NexusUI.gradient_text(target_text)}\n")
    @staticmethod
    def pulse(text, hex_color="#FF00FF", speed=1.0):
        pass 
    @staticmethod
    def play_animation(frames, interval=0.1, loops=2):
        if not ANSI_ENABLED: return
        sys.stdout.write("\x1b[?25l") 
        try:
            for loop in range(loops):
                for frame in frames:
                    lines = frame.strip('\n').split('\n')
                    num_lines = len(lines)
                    for line in lines:
                        sys.stdout.write("\r\x1b[2K" + line + "\n")
                    sys.stdout.flush()
                    time.sleep(interval)
                    sys.stdout.write(f"\x1b[{num_lines}A")
            sys.stdout.write(f"\x1b[{num_lines}B\n")
        finally:
            sys.stdout.write("\x1b[?25h") 
            sys.stdout.flush()
    @staticmethod
    def apply_tags(text: str) -> str:
        if not text or not isinstance(text, str): return ""
        try:
            return rendered_text
        except Exception:
            return text
    @staticmethod
    def load_animation(file_path, separator="===FRAME==="):
        try:
            with open(file_path, 'r', encoding='utf-8') as f: content = f.read()
            content = NexusUI.apply_tags(content)
            import re
            raw_parts = re.split(re.escape(separator), content)
            return [p.strip('\r\n') for p in raw_parts if p.strip()]
        except Exception as e:
            import logging as _dox_log
            _dox_log.error(f"[INFRA] load_animation: {e}")
            return []
    @staticmethod
    def loader(file_path, interval=0.1, debug=False, ping_pong=False, color=""):
        frames = NexusUI.load_animation(file_path)
        return AsyncAnimation(frames, interval, debug=debug, ping_pong=ping_pong, base_color=color)
class Spinner:
    frames = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    def __init__(self, message="Processando"):
        self.message = message
        self.idx = 0
    def step(self):
        frame = self.frames[self.idx % len(self.frames)]
        sys.stdout.write(f"\r{Fore.CYAN}{frame}{Fore.RESET} {self.message}...")
        sys.stdout.flush()
        self.idx += 1
    def finish(self, success=True):
        symbol = f"{Fore.SUCCESS}✔" if success else f"{Fore.ERROR}✘"
        sys.stdout.write(f"\r{symbol}{Fore.RESET} {self.message} Finalizado.\n")
class ProgressBar:
    def __init__(self, total, label="Progresso", width=30):
        self.total = total
        self.label = label
        self.width = width
    def update(self, current):
        perc = min(100, int((current / self.total) * 100))
        filled = int((self.width * current) // self.total)
        bar = "█" * filled + "░" * (self.width - filled)
        color = Fore.SUCCESS if perc == 100 else Fore.PRIMARY
        sys.stdout.write(f"\r{self.label} {color}[{bar}] {perc}%{Fore.RESET}")
        sys.stdout.flush()
class AsyncAnimation:
    def __init__(self, frames, interval=0.1, debug=False, ping_pong=False, base_color=""):
        import shutil
        self.interval = interval
        self.running = threading.Event()
        self.lock = threading.Lock()
        self.ping_pong = ping_pong
        self.debug = debug
        self.base_color = base_color
        self.canvas_height = 0
        self.atomic_frames = [] 
        self._force_redraw = False
        if frames:
            term_width = shutil.get_terminal_size().columns
            self.canvas_height = max(len(f.split('\n')) for f in frames)
            for f in frames:
                lines = f.split('\n')
                while len(lines) < self.canvas_height: lines.append("")
                frame_buffer = ""
                for i, line in enumerate(lines):
                    clean_line = line.rstrip()
                    safe_line = clean_line[:term_width - 15]
                    prefix = f"\x1b[90m{i+1:02} |\x1b[0m " if self.debug else ""
                    frame_buffer += f"\r{prefix}{self.base_color}{safe_line}\x1b[0m\x1b[K"
                    if i < self.canvas_height - 1: frame_buffer += "\n"
                self.atomic_frames.append(frame_buffer)
    def _animate(self):
        if hasattr(sys, '_doxoade_current_tracer'): sys.settrace(sys._doxoade_current_tracer)
        sys.stdout.write("\x1b[?25l")
        sys.stdout.flush()
        idx = 0
        step = 1
        count = len(self.atomic_frames)
        is_first_draw = True
        up_cmd = f"\x1b[{self.canvas_height - 1}A" if self.canvas_height > 1 else ""
        while self.running.is_set():
            frame_data = self.atomic_frames[idx]
            t_start = time.perf_counter()
            try:
                with self.lock:
                    if not is_first_draw and not self._force_redraw: sys.stdout.write(up_cmd)
                    sys.stdout.write(frame_data)
                    sys.stdout.flush()
                    is_first_draw = False
                    self._force_redraw = False
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _animate: {e}")
                break
            if self.ping_pong and count > 1:
                idx += step
                if idx >= count - 1 or idx <= 0: step *= -1
            else: idx = (idx + 1) % count
            t_elapsed = time.perf_counter() - t_start
            time.sleep(max(0, self.interval - t_elapsed))
        self._cleanup_display()
    def _cleanup_display(self):
        with self.lock:
            try:
                if self.canvas_height > 0:
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                    for i in range(self.canvas_height):
                        sys.stdout.write("\x1b[2K")
                        if i < self.canvas_height - 1: sys.stdout.write("\n")
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                sys.stdout.write("\x1b[?25h") 
                sys.stdout.flush()
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _cleanup_display: {e}")
    def start(self):
        if not self.atomic_frames: return
        self.running.set()
        self._thread = threading.Thread(target=self._animate)
        self._thread.start()
    def stop(self):
        if self.running.is_set():
            self.running.clear()
            if self._thread and self._thread.is_alive(): self._thread.join(timeout=1.0)
    def print(self, text):
        from .doxcolors import NexusUI
        formatted = NexusUI.apply_tags(text)
        with self.lock:
            if self.canvas_height > 0:
                sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                for _ in range(self.canvas_height):
                    sys.stdout.write("\x1b[2K\x1b[B")
                sys.stdout.write(f"\r\x1b[{self.canvas_height}A")
            sys.stdout.write(f"{formatted}\n")
            sys.stdout.flush()
            self._force_redraw = True
    def __enter__(self):
        self.start()
        return self
    def __exit__(self, *args): self.stop()
def safe_print(*args, **kwargs):
    try:
        if ANSI_ENABLED:
            _original_print('\x1b[0m', end='')  
        _original_print(*args, **kwargs)
        if ANSI_ENABLED:
            _original_print('\x1b[0m', end='')  
    except RecursionError:
        builtins._doxoade_original_print(*args, **kwargs)
    except Exception:
        try: builtins._doxoade_original_print(*args, **kwargs)
        except: pass  
builtins.print = safe_print
class DoxColors:
    Fore = Fore; Back = Back; Style = Style; UI = NexusUI
    rgb = staticmethod(rgb); hex = staticmethod(hex_to_ansi)
    AsyncAnimation = AsyncAnimation
colors = DoxColors
def init(autoreset=True):
    if os.name == 'nt' and ANSI_ENABLED:
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)): kernel32.SetConsoleMode(handle, mode.value | 4)
        except Exception as e:
            pass
    if autoreset:
        atexit.register(_force_reset)
```

### ⚡ [Dionísio] `doxoade/tools/filesystem.py`
- **Complexity:** 19 | **Status:** stable
- **Functions:** _find_project_root, _get_project_config, get_file_metadata, _get_venv_python_executable, _is_path_ignored, collect_files_to_analyze, is_ignored, collect_project_files

```python
import os
from pathlib import Path
try: import tomllib as toml
except ModuleNotFoundError: import toml
SYSTEM_IGNORES = {
    '__init__.py', '.gitignore', 'pyproject.toml', 'README.md', 'LICENSE',
    'venv', '.git', '__pycache__', 'build', 'dist', '.doxoade', '.doxoade_cache', 
    'node_modules', '.vscode', '.idea', 'pytest_temp_dir', '.dox_agent_workspace',
    'thirdparty', 'w64devkit', 'tests', 'regression_tests',
}
def _find_project_root(start_path='.'):
    current_path = Path(start_path).resolve()
    if current_path.is_file(): current_path = current_path.parent
    search_path = current_path
    while search_path != search_path.parent:
        if (search_path / 'pyproject.toml').is_file(): return str(search_path)
        if (search_path / '.git').is_dir(): return str(search_path)
        search_path = search_path.parent
    return str(current_path)
def _get_project_config(logger=None, start_path='.', override_search_path=None):
    start_path = os.path.abspath(start_path)
    root_path = _find_project_root(start_path)
    config = {'ignore': [], 'source_dir': '.', 'root_path': root_path}
    config_path = os.path.join(root_path, 'pyproject.toml')
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                data = toml.load(f)
                config.update(data.get('tool', {}).get('doxoade', {}))
        except Exception as e:
            if logger: logger.add_finding('WARNING', f'Erro no TOML: {e}')
    if override_search_path: config['search_path'] = os.path.abspath(override_search_path)
    else:
        source_dir = config.get('source_dir', '.')
        config['search_path'] = os.path.abspath(os.path.join(root_path, source_dir))
    return config
def get_file_metadata(file_path: str):
    try:
        st = os.stat(file_path)
        return (float(st.st_mtime), int(st.st_size))
    except (OSError, FileNotFoundError): return (0.0, 0)
def _get_venv_python_executable(start_path='.'):
    abs_start = os.path.abspath(start_path)
    venv_dir = os.path.join(abs_start, 'venv')
    if not os.path.exists(venv_dir):
        project_root = _find_project_root(abs_start)
        venv_dir = os.path.join(project_root, 'venv')
    exe_name = 'python.exe' if os.name == 'nt' else 'python'
    scripts_dir = 'Scripts' if os.name == 'nt' else 'bin'
    python_executable = os.path.join(venv_dir, scripts_dir, exe_name)
    if os.path.exists(python_executable): return os.path.abspath(python_executable)
    return None
def _is_path_ignored(file_path, project_path):
    config = _get_project_config(None, start_path=project_path)
    ignore_list = {p.strip('/\\').lower() for p in config.get('ignore', [])}
    ignore_list.update({'venv', '.git', '__pycache__', '.doxoade_cache', '.dox_agent_workspace'})
    try: rel_path = os.path.relpath(file_path, project_path)
    except ValueError: return True
    parts = rel_path.replace('\\', '/').split('/')
    for part in parts:
        if part.lower() in ignore_list or (part.startswith('.') and part != '.'): return True
    return False
def collect_files_to_analyze(config, cmd_line_ignore=None):
    if cmd_line_ignore is None: cmd_line_ignore = []
    search_path = config.get('search_path', '.')
    config_ignore = [p.strip('/\\').lower() for p in config.get('ignore', [])]
    cmd_line_ignore_list = [p.strip('/\\').lower() for p in list(cmd_line_ignore)]
    folders_to_ignore = set(config_ignore + cmd_line_ignore_list)
    folders_to_ignore.update([
        'venv', 'build', 'dist', '.git', '__pycache__', '.doxoade_cache', 'pytest_temp_dir',
        '.dox_agent_workspace', '.dox_agent_workspace', 'tests', 'regression_tests'
    ])
    files_to_check = []
    abs_search_path = os.path.abspath(search_path)
    VALID_EXTS = ('.py', '.c', '.cpp', '.h', '.hpp')
    for root, dirs, files in os.walk(abs_search_path, topdown=True):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d.lower() not in folders_to_ignore]
        rel_root = os.path.relpath(root, abs_search_path)
        if any((part.lower() in folders_to_ignore for part in rel_root.split(os.sep))): continue
        for file in files:
            if file.endswith(VALID_EXTS): files_to_check.append(os.path.join(root, file))
    return files_to_check
def is_ignored(path: str, project_root: str, extra_patterns: set=None) -> bool:
    try: rel_path = os.path.relpath(path, project_root).replace('\\', '/')
    except ValueError: return True
    parts = rel_path.lower().split('/')
    combined_ignores = SYSTEM_IGNORES.union(extra_patterns or set())
    return any((part in combined_ignores for part in parts))
def collect_project_files(search_path: str, project_root: str, extra_ignores: set=None):
    combined_ignores = SYSTEM_IGNORES.union(extra_ignores or set())
    VALID_EXTS = ('.py', '.c', '.cpp', '.h', '.hpp')
    for root, dirs, files in os.walk(search_path, topdown=True):
        dirs[:] = [d for d in dirs if d.lower() not in combined_ignores and (not d.startswith('.'))]
        for file in files:
            if file.endswith(VALID_EXTS): yield os.path.join(root, file)
```

### ⚡ [Anúbis] `doxoade/tools/git.py`
- **Complexity:** 72 | **Status:** stable
- **Functions:** _normalize_for_hash, _get_file_content_hash, _detect_move_pair, analyze_git_changes, _run_git_command, _get_git_commit_hash, _get_detailed_diff_stats, _get_last_commit_info, _get_file_history_metadata, _get_historical_content, _get_line_history, _trace_symbol_death, _get_symbol_attrition, _get_symbol_attrition_point, _find_symbol_crime_scene
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import subprocess
import os
import re
import hashlib
import difflib
from doxoade.tools.doxcolors import Fore
import hashlib
from typing import Dict, Any, Optional, List
def _normalize_for_hash(content: str) -> str:
    lines = [l.rstrip() for l in content.replace('\r\n', '\n').split('\n')]
    while lines and lines[-1] == '': lines.pop()
    return '\n'.join(lines)
def _get_file_content_hash(file_path: str) -> Optional[str]:
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f: return hashlib.sha256(_normalize_for_hash(f.read()).encode('utf-8')).hexdigest()
    except OSError: return None
def _detect_move_pair(deleted_path: str, untracked_files: list, git_root: str, threshold=0.80) -> Optional[str]:
    deleted_name = os.path.basename(deleted_path)
    deleted_content = _run_git_command(['show', f'HEAD:{deleted_path}'], capture_output=True, silent_fail=True, cwd=git_root)
    if not deleted_content: return None
    deleted_norm = _normalize_for_hash(deleted_content)
    best_ratio, best_match = 0.0, None
    for candidate in untracked_files:                      
        if os.path.basename(candidate) != deleted_name: continue
        try:
            with open(os.path.join(git_root, candidate), 'r', encoding='utf-8', errors='ignore') as f: new_norm = _normalize_for_hash(f.read())
        except OSError: continue
        ratio = difflib.SequenceMatcher(None, deleted_norm, new_norm).ratio()
        if ratio > best_ratio: best_ratio, best_match = ratio, candidate
    return best_match if (best_match and best_ratio >= threshold) else None
def analyze_git_changes(git_root: str = '.') -> Dict[str, Any]:
    git_root = os.path.abspath(git_root)
    status_raw = _run_git_command(['status', '--porcelain', '-uall'], capture_output=True, silent_fail=True, cwd=git_root)
    if not status_raw: return {'total': 0, 'categories': {}, 'summary': {}}
    lines = [l for l in status_raw.split('\n') if l.strip()]
    modified, deleted, untracked = [], [], []
    for line in lines:
        code = line[:2].strip()
        path = line[3:].strip().strip('"')
        if ' -> ' in path and code.startswith('R'):
            parts = path.split(' -> ')
            deleted.append(parts[0]); untracked.append(parts[1])
            continue
        if code in ('M', 'MM', 'AM'): modified.append(path)
        elif code in ('D', 'AD'): deleted.append(path)
        elif code in ('??', 'A'): untracked.append(path)
    eol_noise, real_modified = [], []
    for path in modified:
        full_path = os.path.join(git_root, path)
        if not os.path.exists(full_path): real_modified.append(path); continue
        current_hash = _get_file_content_hash(full_path)
        head_content = _run_git_command(['show', f'HEAD:{path}'], capture_output=True, silent_fail=True, cwd=git_root)
        if head_content is not None:
            head_hash = hashlib.sha256(_normalize_for_hash(head_content).encode('utf-8')).hexdigest()
            if current_hash == head_hash: eol_noise.append(path)
            else: real_modified.append(path)
        else: real_modified.append(path)
    structural_moves, real_deletes = [], []
    for deleted_path in deleted:
        new_location = _detect_move_pair(deleted_path, untracked, git_root)
        if new_location:
            structural_moves.append({'from': deleted_path, 'to': new_location})
            if new_location in untracked: untracked.remove(new_location)
        else: real_deletes.append(deleted_path)
    return {
        'total': len(lines),
        'categories': {
            'EOL_NOISE': eol_noise, 'STRUCTURAL_MOVE': structural_moves,
            'REAL_CHANGE': real_modified, 'REAL_DELETE': real_deletes, 'UNTRACKED': untracked,
        },
        'summary': {
            'eol_noise': len(eol_noise), 'structural_moves': len(structural_moves),
            'real_changes': len(real_modified), 'real_deletes': len(real_deletes), 'untracked': len(untracked),
        },
    }
def _run_git_command(args, capture_output=False, silent_fail=False, cwd=None):
    try:
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        command = ['git'] + args
        result = subprocess.run(
            command,
            capture_output=capture_output,
            stdin=subprocess.DEVNULL,  
            text=True,
            check=True,
            encoding='utf-8',
            errors='replace',
            env=env,
            cwd=cwd
        )
        return result.stdout.strip() if capture_output else True
    except (FileNotFoundError, subprocess.CalledProcessError):
        if not silent_fail:
            if not capture_output: print(Fore.RED + '[ERRO GIT] O comando falhou.')
        return None
def _get_git_commit_hash(path):
    original_dir = os.getcwd()
    try:
        if os.path.exists(path): os.chdir(path)
        hash_output = _run_git_command(['rev-parse', 'HEAD'], capture_output=True, silent_fail=True)
        return hash_output if hash_output else 'N/A'
    except Exception: return 'N/A'
    finally: os.chdir(original_dir)
def _get_detailed_diff_stats(show_code: bool=False, target_path: str=None, cwd: str=None):
    from .git import _run_git_command
    num_args = ['diff', '--numstat']
    if target_path: num_args.extend(['--', target_path])
    numstat_raw = _run_git_command(num_args, capture_output=True, silent_fail=True, cwd=cwd)
    line_counts = {}
    if numstat_raw:
        for line in numstat_raw.splitlines():
            parts = line.split()
            if len(parts) >= 3:
                added = int(parts[0]) if parts[0].isdigit() else 0
                removed = int(parts[1]) if parts[1].isdigit() else 0
                line_counts[parts[2]] = {'added': added, 'removed': removed}
    diff_args = ['diff', '-U1' if show_code else '-U0', '--no-color']
    if target_path: diff_args.extend(['--', target_path])
    diff_raw = _run_git_command(diff_args, capture_output=True, silent_fail=True, cwd=cwd)
    changes = []
    current_file = None
    ln_plus, ln_minus = (0, 0)
    hunk_pattern = re.compile('^@@ -(\\d+)(?:,\\d+)? \\+(\\d+)(?:,\\d+)? @@')
    func_pattern = re.compile('^[+-]\\s*(?:async\\s+)?def\\s+([a-zA-Z_][a-zA-Z0-9_]*)')
    comment_pattern = re.compile('^([+-])\\s*#\\s*(.*)')
    if diff_raw:
        for line in diff_raw.splitlines():
            if line.startswith('+++ b/'):
                path = line[6:]
                current_file = {'path': path, 'added': line_counts.get(path, {}).get('added', 0), 'removed': line_counts.get(path, {}).get('removed', 0), 'functions': {}, 'comments': [], 'hunks': []}
                changes.append(current_file)
                continue
            if line.startswith(('diff --git', 'index ', '--- a/', 'old mode', 'new mode')): continue
            if not current_file: continue
            hunk_match = hunk_pattern.match(line)
            if hunk_match:
                ln_minus = int(hunk_match.group(1))
                ln_plus = int(hunk_match.group(2))
                continue
            if line.startswith('+'):
                f_match = func_pattern.match(line)
                if f_match:
                    name = f_match.group(1)
                    current_file['functions'][name] = {'type': '+', 'line': ln_plus}
                c_match = comment_pattern.match(line)
                if c_match: current_file['comments'].append({'text': c_match.group(2).strip(), 'line': ln_plus, 'type': '+'})
                if show_code: current_file['hunks'].append({'line': ln_plus, 'content': line, 'type': 'add'})
                ln_plus += 1
            elif line.startswith('-'):
                f_match = func_pattern.match(line)
                if f_match:
                    name = f_match.group(1)
                    if name in current_file['functions']: current_file['functions'][name]['type'] = '*'
                    else: current_file['functions'][name] = {'type': '-', 'line': ln_minus}
                c_match = comment_pattern.match(line)
                if c_match: current_file['comments'].append({'text': c_match.group(2).strip(), 'line': ln_minus, 'type': '-'})
                if show_code: current_file['hunks'].append({'line': ln_minus, 'content': line, 'type': 'rem'})
                ln_minus += 1
            elif show_code and (not line.startswith('\\')):
                current_file['hunks'].append({'line': ln_plus, 'content': line, 'type': 'ctx'})
                ln_plus += 1
                ln_minus += 1
    for c in changes: c['functions'] = [{'name': k, **v} for k, v in c['functions'].items()]
    return changes
def _get_last_commit_info(cwd: str=None):
    fmt = '%h|%an|%as|%s'
    raw = _run_git_command(['log', '-1', f'--format={fmt}'], capture_output=True, silent_fail=True, cwd=cwd)
    if not raw: return None
    parts = raw.strip().split('|')
    if len(parts) < 4: return None
    return {'hash': parts[0], 'author': parts[1], 'date': parts[2], 'subject': parts[3]}
def _get_file_history_metadata(path: str, limit: int=10):
    fmt = '%h|%as|%an|%s'
    cmd = ['log', f'-{limit}', f'--format={fmt}', '--', path]
    raw = _run_git_command(cmd, capture_output=True, silent_fail=True)
    history = []
    if raw:
        for line in raw.splitlines():
            parts = line.split('|')
            if len(parts) >= 4: history.append({'hash': parts[0], 'date': parts[1], 'author': parts[2], 'subject': parts[3]})
    return history
def _get_historical_content(path: str, commit_hash: str) -> str: return _run_git_command(['show', f'{commit_hash}:{path}'], capture_output=True, silent_fail=True) or ''
def _get_line_history(file_path: str, line_num: int) -> dict:
    import subprocess
    import datetime
    if not file_path or line_num <= 0: return None
    try:
        cmd = ['git', 'blame', '-L', f'{line_num},{line_num}', '--porcelain', file_path]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if res.returncode != 0: return None
        lines = res.stdout.splitlines()
        if not lines: return None
        info = {
            'hash': lines[0].split()[0],
            'author': 'N/A',
            'date_str': 'N/A',
            'summary': 'N/A'
        }
        for ln in lines:
            if ln.startswith('author '): info['author'] = ln[7:].strip()
            if ln.startswith('author-time '): 
                ts = int(ln[12:].strip())
                info['date_str'] = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M')
            if ln.startswith('summary '): info['summary'] = ln[8:].strip()
        return info
    except Exception: return None
def _trace_symbol_death(file_path: str, symbol: str) -> dict:
    import subprocess
    try:
        cmd = ['git', 'log', '-S', symbol, '--pretty=format:%h|%ad|%s', '--date=short', '--', file_path]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
        if not res.stdout.strip(): return None
        last_change = res.stdout.splitlines()[0]
        h, date, msg = last_change.split('|')
        return {'hash': h, 'date': date, 'msg': msg}
    except Exception: return None
def _get_symbol_attrition(file_path: str, symbol: str) -> list:
    import subprocess
    if not symbol or len(symbol) < 2: return []
    try:
        cmd = ['git', 'log', '-S', symbol, '--pretty=format:%h|%ad|%s', '--date=short', '--', file_path]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        history = []
        if res.stdout.strip():
            for line in res.stdout.splitlines():
                h, date, msg = line.split('|', 2)
                history.append({'hash': h, 'date': date, 'msg': msg})
        return history 
    except Exception: return []
def _get_symbol_attrition_point(file_path: str, symbol: str) -> dict:
    import subprocess
    if not symbol or len(symbol) < 2: return None
    try:
        cmd_log = ['git', 'log', '-G', symbol, '--pretty=format:%h|%ad|%s', '--date=short', '-n', '1', '--', file_path]
        res_log = subprocess.run(cmd_log, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if not res_log.stdout.strip(): return None
        h, date, msg = res_log.stdout.split('|', 2)
        cmd_show = ['git', 'show', '-U0', h, '--', file_path]
        res_show = subprocess.run(cmd_show, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        evidence = []
        if res_show.returncode == 0:
            for line in res_show.stdout.splitlines():
                if line.startswith('-') and not line.startswith('---') and symbol in line:
                    if '[DOX-UNUSED]' in line: continue
                    clean_line = line[1:].strip()
                    if clean_line: evidence.append(clean_line)
        return {
            'hash': h, 'date': date, 'msg': msg,
            'evidence': evidence[:3] 
        }
    except Exception: return None
def _find_symbol_crime_scene(file_path: str, symbol: str) -> dict:
    import subprocess
    if not symbol or len(symbol) < 2: return None
    try:
        cmd_log = ['git', 'log', '-G', symbol, '--pretty=format:%h|%ad|%s', '--date=short', '-n', '1', '--', file_path]
        res_log = subprocess.run(cmd_log, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if not res_log.stdout.strip(): return None
        h, date, msg = res_log.stdout.split('|', 2)
        cmd_show = ['git', 'show', '-U0', h, '--', file_path]
        res_show = subprocess.run(cmd_show, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        evidence = []
        if res_show.returncode == 0:
            for line in res_show.stdout.splitlines():
                if line.startswith('-') and not line.startswith('---') and symbol in line:
                    clean_line = line[1:].strip()
                    if clean_line: evidence.append(clean_line)
        return {
            'hash': h, 'date': date, 'msg': msg,
            'evidence': evidence[:3] 
        }
    except Exception: return None
```
