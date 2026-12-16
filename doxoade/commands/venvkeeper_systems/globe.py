# doxoade/commands/venvkeeper_systems/globe.py
# -*- coding: utf-8 -*-
"""
Sistema de Globalização de Libs e Registro de Projetos Graduados.
Analisa libs duplicadas entre projetos, compara com global, sugere globalização
e registra projetos graduados (libs + versões) para desativação de venv.
Integra com venvkeeper para gestão unificada de ambientes Python.
"""
from __future__ import annotations
import ast
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import click

# --- INJEÇÃO DE PATH PARA IMPORTS RELATIVOS ---
prj_rt = str(Path(__file__).resolve().parents[3])
if prj_rt not in sys.path:
    sys.path.insert(0, prj_rt)

try:
    from .constants import BASE, MANIFEST, SUPPORTED_NAMES
    from .manifest import load_manifest, save_manifest
    from .ops import scan_venvs
    from .utils import fmt_size, is_venv, manifest_key, now_iso
except ImportError:
    from doxoade.commands.venvkeeper_systems.constants import BASE, MANIFEST, SUPPORTED_NAMES
    from doxoade.commands.venvkeeper_systems.manifest import load_manifest, save_manifest
    from doxoade.commands.venvkeeper_systems.ops import scan_venvs
    from doxoade.commands.venvkeeper_systems.utils import fmt_size, is_venv, manifest_key, now_iso

# --- CONSTANTES ---
GLOBAL_SP = Path(sys.base_prefix) / "Lib" / "site-packages" if os.name == "nt" else None
GRADUATED_PROJECTS_FILE = BASE / "graduated_projects.json"

# Libs que NUNCA devem ser globalizadas (específicas de projeto)
NEVER_GLOBAL = {
    "doxoade", "sysutils", "ocsys",  # Nossos próprios sistemas
    "numpy", "pandas", "scipy", "matplotlib",  # Pesadas e version-sensitive
    "torch", "tensorflow", "jax",  # ML frameworks
}

# Libs leves e portáteis - candidatas ideais ao global
ALWAYS_GLOBAL_CANDIDATES = {
    "click", "colorama", "rich", "pygments", "typing_extensions",
    "packaging", "pathspec", "toml", "setuptools", "wheel",
}

# Alternativas recomendadas (lib_pesada → lib_leve)
LIB_ALTERNATIVES = {
    "colorama": ("doxcolors", "Sistema interno Doxoade, 0 dependências, portável"),
    "requests": ("httpx", "Moderno, async-ready, mas mais pesado"),
    "pillow": ("pillow-simd", "SIMD-optimized, mesma API"),
}


def _get_site_packages(venv_path: Path) -> Optional[Path]:
    """Retorna path do site-packages de um venv."""
    if os.name == "nt":
        sp = venv_path / "Lib" / "site-packages"
    else:
        lib_dir = venv_path / "lib"
        if not lib_dir.exists():
            return None
        py_dirs = [d for d in lib_dir.iterdir() if d.is_dir() and d.name.startswith("python")]
        if not py_dirs:
            return None
        sp = py_dirs[0] / "site-packages"
    return sp if sp.exists() else None


def _scan_libs_in_site_packages(sp: Path) -> dict[str, tuple[str, int]]:
    """
    Escaneia site-packages e retorna {lib_name: (version, size_bytes)}.
    """
    import re
    libs = {}
    if not sp or not sp.exists():
        return libs
    
    try:
        for ent in sp.iterdir():
            if not ent.is_dir():
                continue
            nm = ent.name
            if nm.endswith(".dist-info") or nm.endswith(".egg-info"):
                # Remove sufixo
                base_name = nm.replace(".dist-info", "").replace(".egg-info", "")
                
                # Regex: nome-versão (versão começa com dígito)
                match = re.match(r'^([a-zA-Z0-9_-]+)-(\d+\..*)$', base_name)
                if match:
                    lib_name = match.group(1).lower()
                    lib_ver = match.group(2)
                else:
                    # Fallback: split por "-"
                    parts = base_name.rsplit("-", 1)
                    if len(parts) == 2 and parts[1][0].isdigit():
                        lib_name = parts[0].lower()
                        lib_ver = parts[1]
                    else:
                        lib_name = base_name.lower()
                        lib_ver = "?"
                
                # Calcula tamanho
                size = 0
                try:
                    for f in ent.rglob("*"):
                        try:
                            if f.is_file():
                                size += f.stat().st_size
                        except Exception:
                            pass
                except Exception:
                    pass
                
                libs[lib_name] = (lib_ver, size)
    except Exception:
        pass
    
    return libs


def _scan_project_imports(project_root: Path) -> set[str]:
    """Escaneia imports reais do projeto via AST."""
    imported = set()
    ignore_dirs = {".git", "__pycache__", "node_modules", "venv", ".venv", "build", "dist"}
    
    for root, dirs, files in os.walk(project_root):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        for f in files:
            if f.endswith(".py"):
                try:
                    tree = ast.parse(Path(root, f).read_text(encoding="utf-8", errors="ignore"))
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Import):
                            for alias in node.names:
                                imported.add(alias.name.split(".")[0].lower())
                        elif isinstance(node, ast.ImportFrom) and node.module:
                            imported.add(node.module.split(".")[0].lower())
                except Exception:
                    pass
    
    return imported


def _parse_requirements(project_root: Path) -> dict[str, str]:
    """Lê requirements.txt e retorna {lib_name: version}."""
    req_file = project_root / "requirements.txt"
    if not req_file.exists():
        return {}
    
    deps = {}
    try:
        for line in req_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "#" in line:
                line = line.split("#")[0].strip()
            for sep in ("==", ">=", "<=", "~=", ">", "<"):
                if sep in line:
                    nm, ver = line.split(sep, 1)
                    deps[nm.strip().lower()] = ver.strip()
                    break
            else:
                deps[line.lower()] = "*"
    except Exception:
        pass
    
    return deps


def _parse_pyproject_toml(project_root: Path) -> dict[str, str]:
    """Lê pyproject.toml e retorna {lib_name: version}."""
    toml_file = project_root / "pyproject.toml"
    if not toml_file.exists():
        return {}
    
    deps = {}
    try:
        import toml
        data = toml.load(toml_file)
        
        proj_deps = data.get("project", {}).get("dependencies", [])
        for dep in proj_deps:
            for sep in (">=", "<=", "==", "~=", ">", "<"):
                if sep in dep:
                    nm, ver = dep.split(sep, 1)
                    if ";" in ver:
                        ver = ver.split(";")[0].strip()
                    deps[nm.strip().lower()] = ver.strip()
                    break
            else:
                if dep.strip():
                    deps[dep.strip().lower()] = "*"
        
        opt_deps = data.get("project", {}).get("optional-dependencies", {})
        for group, group_deps in opt_deps.items():
            for dep in group_deps:
                for sep in (">=", "<=", "==", "~=", ">", "<"):
                    if sep in dep:
                        nm, ver = dep.split(sep, 1)
                        if ";" in ver:
                            ver = ver.split(";")[0].strip()
                        deps[nm.strip().lower()] = ver.strip()
                        break
                else:
                    if dep.strip():
                        deps[dep.strip().lower()] = "*"
    except Exception:
        pass
    
    return deps


def analyze_globalization_candidates(
    venvs: list[Path],
    min_projects: int = 3,
) -> dict:
    """
    Analisa libs em todos os venvs e identifica candidatas à globalização.
    
    Retorna:
        {
            "candidates": {lib_name: {"projects": [...], "versions": {...}, "total_size": int}},
            "global_libs": {lib_name: (version, size)},
            "duplicates": {lib_name: [project_names]},
            "recommendations": [(lib_name, action, reason)],
        }
    """
    # 1. Escaneia libs globais
    global_libs = _scan_libs_in_site_packages(GLOBAL_SP) if GLOBAL_SP else {}
    
    # 2. Escaneia libs de cada venv
    venv_libs = {}  # {venv_path: {lib_name: (version, size)}}
    for venv in venvs:
        sp = _get_site_packages(venv)
        if sp:
            venv_libs[str(venv)] = _scan_libs_in_site_packages(sp)
    
    # 3. Cruza dados
    lib_usage = defaultdict(lambda: {"projects": [], "versions": {}, "sizes": []})
    
    for venv_str, libs in venv_libs.items():
        venv_name = Path(venv_str).parent.name
        for lib_name, (ver, size) in libs.items():
            if lib_name in NEVER_GLOBAL:
                continue
            lib_usage[lib_name]["projects"].append(venv_name)
            lib_usage[lib_name]["versions"][ver] = lib_usage[lib_name]["versions"].get(ver, 0) + 1
            lib_usage[lib_name]["sizes"].append(size)
    
    # 4. Filtra candidatas (presentes em >= min_projects)
    candidates = {}
    for lib_name, data in lib_usage.items():
        if len(data["projects"]) >= min_projects:
            candidates[lib_name] = {
                "projects": data["projects"],
                "versions": data["versions"],
                "total_size": sum(data["sizes"]),
                "avg_size": sum(data["sizes"]) // len(data["sizes"]) if data["sizes"] else 0,
            }
    
    # 5. Identifica duplicatas (mesma lib em múltiplos venvs)
    duplicates = {k: v["projects"] for k, v in lib_usage.items() if len(v["projects"]) > 1}
    
    # 6. Gera recomendações
    recommendations = []
    for lib_name, data in candidates.items():
        if lib_name in ALWAYS_GLOBAL_CANDIDATES:
            recommendations.append((lib_name, "GLOBALIZE", "Lib leve e portável, ideal para global"))
        elif data["total_size"] > 50 * 1024 * 1024:  # >50MB total
            recommendations.append((lib_name, "EVALUATE", "Lib pesada, avaliar se vale globalizar"))
        elif lib_name in LIB_ALTERNATIVES:
            alt, reason = LIB_ALTERNATIVES[lib_name]
            recommendations.append((lib_name, "REPLACE", f"Considerar {alt}: {reason}"))
    
    return {
        "candidates": candidates,
        "global_libs": global_libs,
        "duplicates": duplicates,
        "recommendations": recommendations,
    }


def render_globalization_report(analysis: dict, dry_run: bool = True):
    """Renderiza relatório de globalização no terminal."""
    from doxoade.tools.doxcolors import Fore, Style
    
    candidates = analysis["candidates"]
    global_libs = analysis["global_libs"]
    recommendations = analysis["recommendations"]
    
    print("\n" + "=" * 90)
    print(f"{Fore.CYAN}{Style.BRIGHT}{'ANÁLISE DE GLOBALIZAÇÃO DE LIBS':^90}{Style.RESET_ALL}")
    print("=" * 90)
    
    # 1. Candidatas à globalização
    if candidates:
        print(f"\n{Fore.CYAN}{Style.BRIGHT}  CANDIDATAS À GLOBALIZAÇÃO ({len(candidates)} libs){Style.RESET_ALL}")
        print(f"  {Fore.DIM}Libs presentes em múltiplos projetos - candidatas ao Python global{Style.RESET_ALL}")
        print(f"  {'LIB':<30} | {'PROJETOS':>8} | {'TAMANHO TOTAL':>15} | {'VERSÕES'}")
        print("  " + "-" * 85)
        
        for lib_name, data in sorted(candidates.items(), key=lambda x: x[1]["total_size"], reverse=True)[:15]:
            proj_count = len(data["projects"])
            total_size = fmt_size(data["total_size"])
            versions = ", ".join([f"{v} ({c})" for v, c in sorted(data["versions"].items(), key=lambda x: x[1], reverse=True)[:3]])
            
            color = Fore.GREEN if lib_name in ALWAYS_GLOBAL_CANDIDATES else Fore.WHITE
            print(f"  {color}{lib_name:<30}{Style.RESET_ALL} | {proj_count:>8} | {total_size:>15} | {versions}")
    else:
        print(f"\n{Fore.GREEN}  ✔ Nenhuma lib candidata à globalização encontrada.{Style.RESET_ALL}")
    
    # 2. Recomendações
    if recommendations:
        print(f"\n{Fore.YELLOW}{Style.BRIGHT}  RECOMENDAÇÕES ({len(recommendations)}){Style.RESET_ALL}")
        for lib_name, action, reason in recommendations[:10]:
            if action == "GLOBALIZE":
                icon = f"{Fore.GREEN}🌍"
            elif action == "EVALUATE":
                icon = f"{Fore.YELLOW}⚖️"
            elif action == "REPLACE":
                icon = f"{Fore.MAGENTA}🔄"
            else:
                icon = f"{Fore.WHITE}ℹ️"
            
            print(f"  {icon} {lib_name:<25}{Style.RESET_ALL} → {reason}")
    
    # 3. Economia potencial
    if candidates:
        total_waste = sum(data["total_size"] - data["avg_size"] for data in candidates.values())
        print(f"\n{Fore.GREEN}{Style.BRIGHT}  💰 ECONOMIA POTENCIAL{Style.RESET_ALL}")
        print(f"  {Fore.YELLOW}{fmt_size(total_waste)}{Style.RESET_ALL} (ao globalizar libs duplicadas)")
    
    print("\n" + "=" * 90)
    
    if dry_run:
        print(f"{Fore.DIM}  [DRY-RUN] Use --apply para executar a globalização real.{Style.RESET_ALL}")
    print("=" * 90 + "\n")


def execute_globalization(
    lib_names: list[str],
    venvs: list[Path],
    dry_run: bool = True,
) -> dict:
    """
    Executa globalização de libs específicas.
    
    1. Instala no global (pip install --target global)
    2. Remove dos venvs (pip uninstall)
    
    Retorna: {"installed": [...], "removed": [...], "errors": [...]}
    """
    result = {"installed": [], "removed": [], "errors": []}
    
    if dry_run:
        click.secho(f"\n[DRY-RUN] Seriam globalizadas {len(lib_names)} libs:", fg="yellow", bold=True)
        for lib in lib_names:
            click.echo(f"  • {lib}")
        return result
    
    # Instala no global
    click.secho(f"\n[1/2] Instalando {len(lib_names)} libs no Python global...", fg="cyan")
    global_pip = Path(sys.base_prefix) / "Scripts" / "pip.exe" if os.name == "nt" else Path(sys.base_prefix) / "bin" / "pip"
    
    if not global_pip.exists():
        click.secho(f"[ERRO] pip global não encontrado em {global_pip}", fg="red")
        return result
    
    for lib in lib_names:
        try:
            cmd = [str(global_pip), "install", lib, "--upgrade"]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if res.returncode == 0:
                result["installed"].append(lib)
                click.secho(f"  ✔ {lib}", fg="green")
            else:
                result["errors"].append((lib, res.stderr[:100]))
                click.secho(f"  ✘ {lib}: {res.stderr[:50]}", fg="red")
        except Exception as e:
            result["errors"].append((lib, str(e)))
            click.secho(f"  ✘ {lib}: {e}", fg="red")
    
    # Remove dos venvs
    click.secho(f"\n[2/2] Removendo das venvs...", fg="cyan")
    for venv in venvs:
        venv_pip = venv / "Scripts" / "pip.exe" if os.name == "nt" else venv / "bin" / "pip"
        if not venv_pip.exists():
            continue
        
        for lib in result["installed"]:
            try:
                cmd = [str(venv_pip), "uninstall", "-y", lib]
                subprocess.run(cmd, capture_output=True, timeout=30)
                result["removed"].append((str(venv), lib))
            except Exception:
                pass
    
    return result


def register_graduated_project(
    project_root: Path,
    reason: str = "Projeto concluído, sem manutenção ativa",
) -> dict:
    """
    Registra um projeto como graduado (concluído).
    Captura libs + versões do venv antes de desativar.
    
    Retorna: {"project": str, "libs": {...}, "registered_at": str}
    """
    if not GRADUATED_PROJECTS_FILE.exists():
        GRADUATED_PROJECTS_FILE.parent.mkdir(parents=True, exist_ok=True)
        GRADUATED_PROJECTS_FILE.write_text("{}", encoding="utf-8")
    
    try:
        data = json.loads(GRADUATED_PROJECTS_FILE.read_text(encoding="utf-8"))
    except Exception:
        data = {}
    
    # Captura libs do venv
    venv_path = project_root / "venv"
    if not venv_path.exists():
        venv_path = project_root / ".venv"
    
    libs = {}
    if venv_path.exists():
        sp = _get_site_packages(venv_path)
        if sp:
            libs = _scan_libs_in_site_packages(sp)
    
    # Captura requirements/pyproject
    reqs = _parse_requirements(project_root)
    pyproj = _parse_pyproject_toml(project_root)
    
    # Registra
    project_name = project_root.name
    record = {
        "project": project_name,
        "path": str(project_root),
        "reason": reason,
        "registered_at": now_iso(),
        "libs_installed": {k: v[0] for k, v in libs.items()},  # {lib: version}
        "libs_sizes": {k: v[1] for k, v in libs.items()},  # {lib: size}
        "requirements": reqs,
        "pyproject_deps": pyproj,
        "venv_size": sum(v[1] for v in libs.values()),
    }
    
    data[project_name] = record
    
    # Salva
    GRADUATED_PROJECTS_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    
    return record


def deactivate_graduated_project(
    project_root: Path,
    dry_run: bool = True,
) -> bool:
    """
    Desativa venv de projeto graduado (remove do disco).
    Antes disso, registra libs + versões.
    """
    # Registra primeiro
    record = register_graduated_project(project_root)
    
    venv_path = project_root / "venv"
    if not venv_path.exists():
        venv_path = project_root / ".venv"
    
    if not venv_path.exists():
        click.secho(f"[WARN] Venv não encontrado em {project_root}", fg="yellow")
        return False
    
    if dry_run:
        click.secho(f"\n[DRY-RUN] Projeto graduado registrado:", fg="yellow", bold=True)
        click.echo(f"  Projeto: {record['project']}")
        click.echo(f"  Libs: {len(record['libs_installed'])}")
        click.echo(f"  Tamanho do venv: {fmt_size(record['venv_size'])}")
        click.echo(f"\n  Venv seria removido: {venv_path}")
        return True
    
    # Remove venv
    try:
        import shutil
        shutil.rmtree(venv_path)
        click.secho(f"\n[OK] Venv removido: {venv_path}", fg="green", bold=True)
        click.echo(f"  Projeto registrado em: {GRADUATED_PROJECTS_FILE}")
        return True
    except Exception as e:
        click.secho(f"\n[ERRO] Falha ao remover venv: {e}", fg="red")
        return False


def list_graduated_projects() -> list[dict]:
    """Lista todos os projetos graduados registrados."""
    if not GRADUATED_PROJECTS_FILE.exists():
        return []
    
    try:
        data = json.loads(GRADUATED_PROJECTS_FILE.read_text(encoding="utf-8"))
        return list(data.values())
    except Exception:
        return []


def render_graduated_projects_report(projects: list[dict]):
    """Renderiza relatório de projetos graduados."""
    from doxoade.tools.doxcolors import Fore, Style
    
    if not projects:
        click.echo("Nenhum projeto graduado registrado.")
        return
    
    print("\n" + "=" * 90)
    print(f"{Fore.CYAN}{Style.BRIGHT}{'PROJETOS GRADUADOS':^90}{Style.RESET_ALL}")
    print("=" * 90)
    print(f"  {'PROJETO':<30} | {'LIBS':>6} | {'TAMANHO':>10} | {'REGISTRADO EM'}")
    print("  " + "-" * 85)
    
    for proj in sorted(projects, key=lambda x: x.get("registered_at", ""), reverse=True):
        name = proj["project"][:30]
        lib_count = len(proj.get("libs_installed", {}))
        size = fmt_size(proj.get("venv_size", 0))
        registered = proj.get("registered_at", "?")[:10]
        
        print(f"  {name:<30} | {lib_count:>6} | {size:>10} | {registered}")
    
    print("=" * 90 + "\n")


# ==============================================================================
# CLI COMMAND
# ==============================================================================

@click.command("globe")
@click.option("--analyze", "-a", is_flag=True, help="Analisar candidatas à globalização")
@click.option("--apply", is_flag=True, help="Executar globalização real (sem --apply é dry-run)")
@click.option("--min-projects", default=3, help="Mínimo de projetos para considerar globalização")
@click.option("--graduate", "-g", type=click.Path(exists=True, file_okay=False), help="Registrar projeto como graduado")
@click.option("--deactivate", type=click.Path(exists=True, file_okay=False), help="Desativar venv de projeto graduado")
@click.option("--list-graduated", is_flag=True, help="Listar projetos graduados")
@click.option("--force", is_flag=True, help="Forçar operações sem confirmação")
@click.option("--dry-run", is_flag=True, default=True, help="Simular sem executar (padrão)")
def globe(analyze, apply, min_projects, graduate, deactivate, list_graduated, force, dry_run):
    """
    🌍 Sistema de Globalização de Libs e Registro de Projetos Graduados.
    
    Analisa libs duplicadas entre projetos, sugere globalização e registra
    projetos concluídos para desativação segura de venvs.
    
    Exemplos:
        doxoade venv globe --analyze              # Analisar candidatas (dry-run)
        doxoade venv globe --analyze --apply      # Executar globalização
        doxoade venv globe --graduate ./projeto   # Registrar projeto graduado
        doxoade venv globe --deactivate ./projeto # Desativar venv de graduado
        doxoade venv globe --list-graduated       # Listar graduados
    """
    actual_dry_run = dry_run and not apply
    
    # 1. Listar graduados
    if list_graduated:
        projects = list_graduated_projects()
        render_graduated_projects_report(projects)
        return
    
    # 2. Registrar graduado
    if graduate:
        proj_path = Path(graduate).resolve()
        if not is_venv(proj_path / "venv") and not is_venv(proj_path / ".venv"):
            click.secho(f"[ERRO] {proj_path} não parece ser um projeto com venv.", fg="red")
            return
        
        if not force and not click.confirm(f"Registrar '{proj_path.name}' como graduado?"):
            return
        
        record = register_graduated_project(proj_path)
        click.secho(f"\n[OK] Projeto graduado registrado:", fg="green", bold=True)
        click.echo(f"  Projeto: {record['project']}")
        click.echo(f"  Libs: {len(record['libs_installed'])}")
        click.echo(f"  Tamanho: {fmt_size(record['venv_size'])}")
        return
    
    # 3. Desativar graduado
    if deactivate:
        proj_path = Path(deactivate).resolve()
        if not force and not click.confirm(f"Desativar venv de '{proj_path.name}'? (libs serão registradas antes)"):
            return
        
        success = deactivate_graduated_project(proj_path, dry_run=actual_dry_run)
        if success and not actual_dry_run:
            click.secho("[OK] Projeto desativado com sucesso.", fg="green", bold=True)
        return
    
    # 4. Analisar globalização
    if analyze:
        click.secho("\n[SCAN] Escaneando venvs...", fg="cyan")
        
        # Escaneia todos os venvs registrados
        manifest = load_manifest()
        venvs = [Path(v["source"]) for v in manifest.get("items", {}).values()]
        
        if not venvs:
            # Fallback: escaneia Documents
            docs = Path.home() / "Documents"
            venvs = scan_venvs(docs)
        
        if not venvs:
            click.secho("[WARN] Nenhum venv encontrado.", fg="yellow")
            return
        
        click.echo(f"  {len(venvs)} venv(s) encontrado(s).")
        
        # Analisa
        analysis = analyze_globalization_candidates(venvs, min_projects=min_projects)
        render_globalization_report(analysis, dry_run=actual_dry_run)
        
        # Executa se --apply
        if apply and analysis["candidates"]:
            libs_to_globalize = [
                lib for lib in analysis["candidates"]
                if lib in ALWAYS_GLOBAL_CANDIDATES
            ]
            
            if not force and not click.confirm(f"\nGlobalizar {len(libs_to_globalize)} libs?"):
                return
            
            result = execute_globalization(libs_to_globalize, venvs, dry_run=False)
            
            click.secho(f"\n[OK] Globalização concluída:", fg="green", bold=True)
            click.echo(f"  Instaladas: {len(result['installed'])}")
            click.echo(f"  Removidas: {len(result['removed'])}")
            if result["errors"]:
                click.secho(f"  Erros: {len(result['errors'])}", fg="red")
        
        return
    
    # Sem flags
    click.echo("Use --analyze, --graduate, --deactivate ou --list-graduated.")
    click.echo("Exemplo: doxoade venv globe --analyze")


# ==============================================================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==============================================================================
if __name__ == "__main__":
    import tempfile
    import shutil
    
    print("=" * 70)
    print("[TESTE] Iniciando Auto-Teste do Globe System...")
    print("=" * 70)
    
    # 1. Teste de Detecção de Site-Packages
    print("\n[TESTE 1] Detecção de Site-Packages...")
    try:
        if os.name == "nt":
            assert GLOBAL_SP is not None, "[ER] GLOBAL_SP não deveria ser None no Windows"
            assert GLOBAL_SP.exists(), f"[ER] GLOBAL_SP não existe: {GLOBAL_SP}"
            print(f"[OK] Teste 1 passou: GLOBAL_SP = {GLOBAL_SP}")
        else:
            print("[SKIP] Teste 1: Não-Windows")
    except Exception as e:
        print(f"[FALHA] Teste 1 falhou: {e}")
    
    # 2. Teste de Scan de Libs em Site-Packages
    print("\n[TESTE 2] Scan de Libs em Site-Packages...")
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            sp = Path(tmpdir) / "site-packages"
            sp.mkdir()
            
            # Cria libs simuladas
            (sp / "click-8.3.2.dist-info").mkdir()
            (sp / "click-8.3.2.dist-info" / "METADATA").write_text("Name: click\nVersion: 8.3.2\n")
            (sp / "click").mkdir()
            (sp / "click" / "__init__.py").write_text("# click")
            
            libs = _scan_libs_in_site_packages(sp)
            assert "click" in libs, f"[ER] click não encontrado: {list(libs.keys())}"
            assert libs["click"][0] == "8.3.2", f"[ER] Versão click: {libs['click'][0]}"
            
            print(f"[OK] Teste 2 passou: {len(libs)} libs detectadas.")
    except Exception as e:
        print(f"[FALHA] Teste 2 falhou: {e}")
    
    # 3. Teste de Parse de requirements.txt
    print("\n[TESTE 3] Parse de requirements.txt...")
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            proj = Path(tmpdir) / "proj"
            proj.mkdir()
            (proj / "requirements.txt").write_text(
                "# Comentario\n"
                "click==8.3.2\n"
                "numpy>=2.0.0\n"
                "requests  # inline\n"
            )
            
            deps = _parse_requirements(proj)
            assert deps is not None, "[ER] Deveria retornar dict"
            assert deps["click"] == "8.3.2", f"[ER] click: {deps.get('click')}"
            assert deps["numpy"] == "2.0.0", f"[ER] numpy: {deps.get('numpy')}"
            assert deps["requests"] == "*", f"[ER] requests: {deps.get('requests')}"
            
            print(f"[OK] Teste 3 passou: {len(deps)} deps parseadas.")
    except Exception as e:
        print(f"[FALHA] Teste 3 falhou: {e}")
    
    # 4. Teste de Parse de pyproject.toml
    print("\n[TESTE 4] Parse de pyproject.toml...")
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            proj = Path(tmpdir) / "proj"
            proj.mkdir()
            (proj / "pyproject.toml").write_text("""
[project]
name = "test"
dependencies = [
    "click>=8.1.0",
    "numpy>=1.24.0",
    "psutil>=5.9.0; platform_system != 'Android'",
]

[project.optional-dependencies]
dev = ["pytest>=7.0.0"]
""")
            
            deps = _parse_pyproject_toml(proj)
            assert deps is not None, "[ER] Deveria retornar dict"
            assert deps["click"] == "8.1.0", f"[ER] click: {deps.get('click')}"
            assert deps["numpy"] == "1.24.0", f"[ER] numpy: {deps.get('numpy')}"
            assert deps["psutil"] == "5.9.0", f"[ER] psutil: {deps.get('psutil')}"
            assert deps["pytest"] == "7.0.0", f"[ER] pytest: {deps.get('pytest')}"
            
            print(f"[OK] Teste 4 passou: {len(deps)} deps parseadas de pyproject.toml.")
    except Exception as e:
        print(f"[FALHA] Teste 4 falhou: {e}")
    
    # 5. Teste de Análise de Candidatas à Globalização
    print("\n[TESTE 5] Análise de Candidatas à Globalização...")
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            # Cria 3 venvs simulados
            venvs = []
            for i in range(3):
                venv = Path(tmpdir) / f"proj{i}" / "venv"
                sp = venv / "Lib" / "site-packages"
                sp.mkdir(parents=True)
                
                # Lib compartilhada (click)
                (sp / "click-8.3.2.dist-info").mkdir()
                (sp / "click").mkdir()
                (sp / "click" / "__init__.py").write_text("# click")
                
                # Lib única
                (sp / f"unique{i}-1.0.dist-info").mkdir()
                (sp / f"unique{i}").mkdir()
                (sp / f"unique{i}" / "__init__.py").write_text(f"# unique{i}")
                
                venvs.append(venv)
            
            analysis = analyze_globalization_candidates(venvs, min_projects=3)
            
            assert "click" in analysis["candidates"], f"[ER] click deveria ser candidata: {analysis['candidates'].keys()}"
            assert "click" in analysis["duplicates"], f"[ER] click deveria estar em duplicatas"
            assert len(analysis["candidates"]["click"]["projects"]) == 3, "[ER] click deveria estar em 3 projetos"
            
            print(f"[OK] Teste 5 passou: {len(analysis['candidates'])} candidatas, {len(analysis['duplicates'])} duplicatas.")
    except Exception as e:
        print(f"[FALHA] Teste 5 falhou: {e}")
    
    # 6. Teste de Registro de Projeto Graduado
    print("\n[TESTE 6] Registro de Projeto Graduado...")
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            proj = Path(tmpdir) / "proj_graduado"
            proj.mkdir()
            
            # Cria venv simulado
            venv = proj / "venv"
            sp = venv / "Lib" / "site-packages"
            sp.mkdir(parents=True)
            (sp / "click-8.3.2.dist-info").mkdir()
            (sp / "click").mkdir()
            
            # Cria requirements
            (proj / "requirements.txt").write_text("click==8.3.2\n")
            
            # Registra
            record = register_graduated_project(proj, reason="Teste de graduação")
            
            assert record["project"] == "proj_graduado", f"[ER] Nome: {record['project']}"
            assert "click" in record["libs_installed"], f"[ER] libs: {record['libs_installed']}"
            assert record["reason"] == "Teste de graduação", f"[ER] reason: {record['reason']}"
            
            print(f"[OK] Teste 6 passou: Projeto registrado com {len(record['libs_installed'])} libs.")
    except Exception as e:
        print(f"[FALHA] Teste 6 falhou: {e}")
    
    # 7. Teste de Listagem de Projetos Graduados
    print("\n[TESTE 7] Listagem de Projetos Graduados...")
    try:
        projects = list_graduated_projects()
        assert isinstance(projects, list), "[ER] Deveria retornar lista"
        
        print(f"[OK] Teste 7 passou: {len(projects)} projeto(s) graduado(s) listado(s).")
    except Exception as e:
        print(f"[FALHA] Teste 7 falhou: {e}")
    
    # 8. Teste de Renderização de Relatório
    print("\n[TESTE 8] Renderização de Relatório...")
    try:
        analysis = {
            "candidates": {
                "click": {
                    "projects": ["proj1", "proj2", "proj3"],
                    "versions": {"8.3.2": 3},
                    "total_size": 3 * 1024 * 1024,
                    "avg_size": 1024 * 1024,
                }
            },
            "global_libs": {},
            "duplicates": {"click": ["proj1", "proj2", "proj3"]},
            "recommendations": [("click", "GLOBALIZE", "Lib leve e portável")],
        }
        
        render_globalization_report(analysis, dry_run=True)
        print(f"[OK] Teste 8 passou: Relatório renderizado sem erros.")
    except Exception as e:
        print(f"[FALHA] Teste 8 falhou: {e}")
    
    print("\n" + "=" * 70)
    print("[TESTE] Auto-Teste do Globe System concluído.")
    print("=" * 70)
