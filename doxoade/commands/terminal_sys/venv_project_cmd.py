# doxoade/commands/terminal_sys/venv_project_cmd.py
# -*- coding: utf-8 -*-
"""
Subcomando 'project' do grupo 'venv'.
Gestão de projetos graduados: análise de tamanho, registro e desativação de venvs.
Gera graduated.txt na raiz do projeto com requirements congelados.
"""
from __future__ import annotations
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import click

# --- CONSTANTES ---
PROJECTS_FILE = Path.home() / ".doxoade" / "projects.json"
GRADUATED_FILE = Path.home() / ".doxoade" / "venvkeeper" / "graduated_projects.json"

# Diretórios a pular durante varredura
SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".doxoade", ".doxoade_cache",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", ".cache", "venv", ".venv",
    "env", ".env", "build", "dist", ".tox", ".nox", "htmlcov", ".coverage",
    "$recycle.bin", "system volume information", "windows", "program files",
}


# ==============================================================================
# FUNÇÕES AUXILIARES DE ANÁLISE
# ==============================================================================

def _force_rmtree(target: Path) -> tuple[bool, str]:
    """Remove árvore de diretórios limpando atributos read-only/system.
    Retorna (sucesso, erro). Windows: usa onexc + fallback rmdir /s /q.
    """
    import stat

    if not target.exists():
        return True, ""

    def _on_exc(func, pth, exc):
        # Limpa atributos e tenta de novo
        try:
            os.chmod(pth, stat.S_IWRITE | stat.S_IREAD)
            func(pth)
        except Exception:
            # Se for diretório, tenta remover conteúdo primeiro
            try:
                if os.path.isdir(pth):
                    os.rmdir(pth)
                else:
                    os.unlink(pth)
            except Exception:
                pass  # deixa o fallback resolver

    # 1ª tentativa: atrib -R -S -H recursivo (Windows)
    if os.name == "nt":
        subprocess.run(
            ["attrib", "-R", "-S", "-H", str(target / "*"), "/S", "/D"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            ["attrib", "-R", "-S", "-H", str(target)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    try:
        shutil.rmtree(target, onexc=_on_exc)
        if not target.exists():
            return True, ""
    except Exception as e:
        last_err = f"{type(e).__name__}: {e}"
    else:
        last_err = "rmtree retornou mas o diretório ainda existe"

    # 2ª tentativa: rmdir nativo do Windows (mais agressivo)
    if os.name == "nt":
        try:
            res = subprocess.run(
                ["cmd", "/c", "rmdir", "/s", "/q", str(target)],
                capture_output=True, text=True, timeout=120,
            )
            if not target.exists():
                return True, ""
            last_err = res.stderr.strip() or last_err
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"

    return False, last_err

def _format_size(size_bytes: int) -> str:
    """Formata tamanho em bytes para unidade legível."""
    if size_bytes is None or size_bytes < 0:
        return "0 B"
    val = float(size_bytes)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if val < 1024.0:
            return f"{val:.2f} {unit}"
        val /= 1024.0
    return f"{val:.2f} PB"


def _get_dir_size(pth: Path, exclude_dirs: set = None) -> int:
    """Calcula o tamanho total de um diretório, excluindo pastas específicas."""
    if not pth.exists() or not pth.is_dir():
        return 0
    exclude_dirs = exclude_dirs or {"venv", ".venv", ".git", "node_modules", "__pycache__"}
    total = 0
    try:
        for root, dirs, files in os.walk(pth):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            for filename in files:
                filepath = Path(root) / filename
                try:
                    if filepath.is_file() and not filepath.is_symlink():
                        total += filepath.stat().st_size
                except (OSError, PermissionError):
                    continue
    except (OSError, PermissionError):
        pass
    return total


def _count_xml_files(pth: Path) -> tuple[int, int]:
    """Conta quantidade e tamanho total de arquivos .xml em um diretório."""
    if not pth.exists() or not pth.is_dir():
        return 0, 0
    count = 0
    total_size = 0
    try:
        for f in pth.rglob("*"):
            try:
                if f.is_file() and f.suffix.lower() == ".xml":
                    count += 1
                    total_size += f.stat().st_size
            except (OSError, PermissionError):
                continue
    except (OSError, PermissionError):
        pass
    return count, total_size


def _load_projects() -> dict:
    """Carrega registry de projetos de ~/.doxoade/projects.json."""
    if not PROJECTS_FILE.exists():
        return {}
    try:
        with open(PROJECTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_projects(projects: dict) -> None:
    """Salva registry de projetos em ~/.doxoade/projects.json."""
    PROJECTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(PROJECTS_FILE, "w", encoding="utf-8") as f:
        json.dump(projects, f, indent=2, ensure_ascii=False)


def _resolve_project_path(name_or_path: str) -> Optional[Path]:
    """Resolve nome ou path para Path absoluto."""
    p = Path(name_or_path)
    if p.exists() and p.is_dir():
        return p.resolve()
    
    projects = _load_projects()
    key = name_or_path.lower()
    if key in projects:
        return Path(projects[key]).resolve()
    
    return None


def _find_venv_in_project(project_root: Path) -> Optional[Path]:
    """Localiza venv no projeto (venv/ ou .venv/).
    Retorna o path mesmo se não tiver pyvenv.cfg (venv quebrado).
    """
    candidates = [
        project_root / "venv",
        project_root / ".venv",
    ]
    for c in candidates:
        if c.exists() and c.is_dir():
            return c
    return None


def _is_valid_venv(venv_path: Path) -> bool:
    """Verifica se o venv é válido (tem pyvenv.cfg)."""
    return venv_path.exists() and (venv_path / "pyvenv.cfg").exists()


def _is_python_project(pth: Path) -> bool:
    """Verifica se um diretório é um projeto Python."""
    markers = [
        pth / "pyproject.toml",
        pth / "requirements.txt",
        pth / "setup.py",
        pth / "main.py",
        pth / "__main__.py",
    ]
    return any(m.exists() for m in markers)


def _discover_projects(root_path: Path, max_depth: int = 6) -> list[dict]:
    """
    Descobre projetos Python não registrados na árvore de diretórios.
    """
    discovered = []
    registered_paths = {Path(p).resolve() for p in _load_projects().values()}
    
    stack = [(root_path.resolve(), 0)]
    seen_dirs = set()
    
    while stack:
        current_path, depth = stack.pop()
        
        if current_path in seen_dirs:
            continue
        seen_dirs.add(current_path)
        
        if depth > max_depth:
            continue
        
        try:
            if current_path.name.lower() in SKIP_DIRS:
                continue
            
            if _is_python_project(current_path):
                venv_path = _find_venv_in_project(current_path)
                is_registered = current_path in registered_paths
                
                discovered.append({
                    "path": current_path,
                    "name": current_path.name,
                    "has_venv": venv_path is not None,
                    "valid_venv": _is_valid_venv(venv_path) if venv_path else False,
                    "registered": is_registered,
                    "size": _get_dir_size(current_path, exclude_dirs={".git", "node_modules", "__pycache__"}),
                })
                
                continue
            
            if current_path.is_dir():
                try:
                    for entry in current_path.iterdir():
                        if entry.is_dir() and entry.name.lower() not in SKIP_DIRS:
                            stack.append((entry, depth + 1))
                except (OSError, PermissionError):
                    pass
        
        except (OSError, PermissionError):
            continue
    
    return discovered


def _render_discovered_projects(discovered: list[dict]):
    """Renderiza relatório de projetos descobertos."""
    if not discovered:
        click.secho("Nenhum projeto Python encontrado.", fg="yellow")
        return
    
    registered = [p for p in discovered if p["registered"]]
    unregistered = [p for p in discovered if not p["registered"]]
    
    click.secho("\n" + "=" * 100, fg="cyan", bold=True)
    click.secho("PROJETOS DESCOBERTOS".center(100), fg="cyan", bold=True)
    click.secho("=" * 100, fg="cyan")
    
    if unregistered:
        click.secho(f"\n  🆕 NÃO REGISTRADOS ({len(unregistered)} projetos)", fg="green", bold=True)
        click.echo(f"  {'PROJETO':<30} | {'VENV':>6} | {'VÁLIDO':>6} | {'TAMANHO':>10} | {'PATH'}")
        click.echo("  " + "-" * 96)
        
        for proj in sorted(unregistered, key=lambda x: x["size"], reverse=True):
            venv_str = "✔" if proj["has_venv"] else "✗"
            valid_str = "✔" if proj.get("valid_venv") else "✗" if proj["has_venv"] else "-"
            click.echo(
                f"  {proj['name']:<30} | {venv_str:>6} | {valid_str:>6} | "
                f"{_format_size(proj['size']):>10} | {proj['path']}"
            )
    else:
        click.secho("\n  ✔ Todos os projetos já estão registrados.", fg="green")
    
    if registered:
        click.secho(f"\n  📋 JÁ REGISTRADOS ({len(registered)} projetos)", fg="yellow", bold=True)
        click.echo(f"  {'PROJETO':<30} | {'VENV':>6} | {'VÁLIDO':>6} | {'TAMANHO':>10} | {'PATH'}")
        click.echo("  " + "-" * 96)
        
        for proj in sorted(registered, key=lambda x: x["size"], reverse=True)[:10]:
            venv_str = "✔" if proj["has_venv"] else "✗"
            valid_str = "✔" if proj.get("valid_venv") else "✗" if proj["has_venv"] else "-"
            click.echo(
                f"  {proj['name']:<30} | {venv_str:>6} | {valid_str:>6} | "
                f"{_format_size(proj['size']):>10} | {proj['path']}"
            )
        
        if len(registered) > 10:
            click.echo(f"  ... e mais {len(registered) - 10} projeto(s)")
    
    click.secho("\n  📊 RESUMO:", fg="cyan", bold=True)
    click.echo(f"     Total descoberto: {len(discovered)}")
    click.echo(f"     Não registrados: {len(unregistered)}")
    click.echo(f"     Já registrados: {len(registered)}")
    
    broken_venvs = [p for p in discovered if p["has_venv"] and not p.get("valid_venv")]
    if broken_venvs:
        click.secho(f"\n  ⚠️  VENVs QUEBRADOS ({len(broken_venvs)}):", fg="yellow", bold=True)
        for proj in broken_venvs:
            click.echo(f"     - {proj['name']}: {proj['path']}")
        click.echo(f"     Considere: doxoade venv project <nome> --del --force")
    
    if unregistered:
        click.echo(f"\n  💡 DICA: Use --register para registrar os {len(unregistered)} projeto(s) não registrado(s).")
    
    click.echo("\n" + "=" * 100 + "\n")


def _register_discovered_projects(discovered: list[dict]) -> int:
    """Registra projetos não registrados. Retorna quantidade registrada."""
    projects = _load_projects()
    unregistered = [p for p in discovered if not p["registered"]]
    
    if not unregistered:
        click.secho("Nenhum projeto para registrar.", fg="yellow")
        return 0
    
    click.secho(f"\n📝 Registrando {len(unregistered)} projeto(s)...", fg="cyan", bold=True)
    
    registered_count = 0
    for proj in unregistered:
        base_name = proj["name"].lower()
        name = base_name
        counter = 1
        while name in projects:
            name = f"{base_name}_{counter}"
            counter += 1
        
        projects[name] = str(proj["path"])
        click.echo(f"  ✔ {name} -> {proj['path']}")
        registered_count += 1
    
    _save_projects(projects)
    click.secho(f"\n✔ {registered_count} projeto(s) registrado(s) com sucesso!", fg="green", bold=True)
    
    return registered_count


def _capture_pip_freeze(venv_path: Path) -> list[str]:
    """Captura output de 'pip freeze' do venv."""
    if os.name == "nt":
        pip_exe = venv_path / "Scripts" / "pip.exe"
    else:
        pip_exe = venv_path / "bin" / "pip"
    
    if not pip_exe.exists():
        return []
    
    try:
        result = subprocess.run(
            [str(pip_exe), "freeze"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            return [line for line in result.stdout.splitlines() if line.strip()]
        return []
    except Exception:
        return []


def _generate_graduated_txt(
    project_root: Path,
    venv_path: Optional[Path],
    freeze_lines: list[str],
    venv_size: int,
) -> Path:
    """Gera graduated.txt na raiz do projeto."""
    graduated_file = project_root / "graduated.txt"
    
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    size_mb = venv_size / (1024 * 1024)
    
    content = f"""# Projeto Graduado: {project_root.name}
# Data: {now}
# Tamanho do venv: {size_mb:.2f} MB
# Razão: Projeto concluído, sem manutenção ativa

# Requirements (congelado em {now[:10]})
"""
    if freeze_lines:
        content += "\n".join(freeze_lines) + "\n"
    else:
        content += "# (pip freeze não disponível)\n"
    
    graduated_file.write_text(content, encoding="utf-8")
    return graduated_file


def _register_graduated_project(
    project_root: Path,
    venv_path: Optional[Path],
    freeze_lines: list[str],
    venv_size: int,
) -> dict:
    """Registra projeto graduado em ~/.doxoade/venvkeeper/graduated_projects.json."""
    GRADUATED_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    if GRADUATED_FILE.exists():
        try:
            data = json.loads(GRADUATED_FILE.read_text(encoding="utf-8"))
        except Exception:
            data = {}
    else:
        data = {}
    
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    
    libs = {}
    for line in freeze_lines:
        if "==" in line:
            name, ver = line.split("==", 1)
            libs[name.lower()] = ver
    
    record = {
        "project": project_root.name,
        "path": str(project_root),
        "venv_path": str(venv_path) if venv_path else None,
        "reason": "Projeto concluído, sem manutenção ativa",
        "registered_at": now,
        "libs_installed": libs,
        "venv_size": venv_size,
        "freeze_lines": freeze_lines,
    }
    
    data[project_root.name] = record
    GRADUATED_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    
    return record


def _load_graduated_projects() -> list[dict]:
    """Carrega lista de projetos graduados."""
    if not GRADUATED_FILE.exists():
        return []
    try:
        data = json.loads(GRADUATED_FILE.read_text(encoding="utf-8"))
        return list(data.values())
    except Exception:
        return []


def _render_graduated_list(projects: list[dict]):
    """Renderiza lista de projetos graduados."""
    if not projects:
        click.echo("Nenhum projeto graduado registrado.")
        return
    
    click.secho("\n" + "=" * 90, fg="cyan")
    click.secho("PROJETOS GRADUADOS".center(90), fg="cyan", bold=True)
    click.secho("=" * 90, fg="cyan")
    click.echo(f"  {'PROJETO':<30} | {'LIBS':>6} | {'TAMANHO':>10} | {'REGISTRADO EM'}")
    click.echo("  " + "-" * 85)
    
    for proj in sorted(projects, key=lambda x: x.get("registered_at", ""), reverse=True):
        name = proj["project"][:30]
        lib_count = len(proj.get("libs_installed", {}))
        size_mb = proj.get("venv_size", 0) / (1024 * 1024)
        registered = proj.get("registered_at", "?")[:10]
        
        click.echo(f"  {name:<30} | {lib_count:>6} | {size_mb:>8.2f} MB | {registered}")
    
    click.echo("=" * 90 + "\n")


def _analyze_single_project(project_root: Path) -> dict:
    """Analisa um único projeto e retorna métricas."""
    venv_path = _find_venv_in_project(project_root)
    venv_size = _get_dir_size(venv_path) if venv_path else 0
    
    thirdparty_path = project_root / "thirdparty"
    thirdparty_size = _get_dir_size(thirdparty_path)
    
    doxoade_path = project_root / ".doxoade"
    doxoade_size = _get_dir_size(doxoade_path, exclude_dirs=set())
    
    source_size = _get_dir_size(project_root, 
        exclude_dirs={"venv", ".venv", ".git", "node_modules", 
                      "__pycache__", "thirdparty", ".doxoade"})
    total_size = source_size + venv_size + thirdparty_size + doxoade_size
    
    xml_root_count, xml_root_size = _count_xml_files(project_root)
    xml_tp_count, xml_tp_size = _count_xml_files(thirdparty_path)
    xml_venv_count, xml_venv_size = _count_xml_files(venv_path) if venv_path else (0, 0)
    xml_dox_count, xml_dox_size = _count_xml_files(doxoade_path)
    
    return {
        "name": project_root.name,
        "path": str(project_root),
        "source_size": source_size,
        "thirdparty_size": thirdparty_size,
        "venv_size": venv_size,
        "doxoade_size": doxoade_size,
        "total_size": total_size,
        "has_venv": venv_path is not None,
        "valid_venv": _is_valid_venv(venv_path) if venv_path else False,
        "xml_count": xml_root_count,
        "xml_size": xml_root_size,
    }


def _render_all_projects_report():
    """Gera relatório consolidado de todos os projetos."""
    projects = _load_projects()
    
    if not projects:
        click.secho("[ERRO] Nenhum projeto registrado em projects.json", fg="red")
        click.echo("Use 'doxoade project add <nome> <caminho>' para registrar projetos.")
        return
    
    click.secho("\n" + "=" * 100, fg="cyan", bold=True)
    click.secho("RELATÓRIO GERAL DE PROJETOS".center(100), fg="cyan", bold=True)
    click.secho("=" * 100, fg="cyan")
    
    analyses = []
    seen_paths = set()
    
    for name, path_str in projects.items():
        project_root = Path(path_str)
        
        resolved_path = project_root.resolve()
        if str(resolved_path) in seen_paths:
            continue
        seen_paths.add(str(resolved_path))
        
        if not project_root.exists():
            click.secho(f"  [SKIP] {name}: caminho não existe", fg="yellow")
            continue
        
        try:
            analysis = _analyze_single_project(project_root)
            analyses.append(analysis)
        except Exception as e:
            click.secho(f"  [ERRO] {name}: {e}", fg="red")
    
    if not analyses:
        click.secho("[ERRO] Nenhum projeto pôde ser analisado", fg="red")
        return
    
    analyses.sort(key=lambda x: x["total_size"], reverse=True)
    
    click.echo(f"\n  {'PROJETO':<25} | {'CÓDIGO':>10} | {'THIRDPARTY':>10} | {'VENV':>10} | {'DOXOADE':>10} | {'TOTAL':>10} | {'XML':>6}")
    click.echo("  " + "-" * 96)
    
    total_source = 0
    total_thirdparty = 0
    total_venv = 0
    total_doxoade = 0
    total_all = 0
    total_xml = 0
    
    for a in analyses:
        venv_str = _format_size(a["venv_size"]) if a["has_venv"] else "-"
        if a["has_venv"] and not a["valid_venv"]:
            venv_str += " ⚠"
        
        click.echo(
            f"  {a['name']:<25} | "
            f"{_format_size(a['source_size']):>10} | "
            f"{_format_size(a['thirdparty_size']):>10} | "
            f"{venv_str:>10} | "
            f"{_format_size(a['doxoade_size']):>10} | "
            f"{_format_size(a['total_size']):>10} | "
            f"{a['xml_count']:>6}"
        )
        
        total_source += a["source_size"]
        total_thirdparty += a["thirdparty_size"]
        total_venv += a["venv_size"]
        total_doxoade += a["doxoade_size"]
        total_all += a["total_size"]
        total_xml += a["xml_count"]
    
    click.echo("  " + "-" * 96)
    click.echo(
        f"  {'TOTAL GERAL':<25} | "
        f"{_format_size(total_source):>10} | "
        f"{_format_size(total_thirdparty):>10} | "
        f"{_format_size(total_venv):>10} | "
        f"{_format_size(total_doxoade):>10} | "
        f"{_format_size(total_all):>10} | "
        f"{total_xml:>6}"
    )
    
    click.secho("\n  📊 RESUMO EXECUTIVO:", fg="yellow", bold=True)
    click.echo(f"     Total de projetos analisados: {len(analyses)}")
    click.echo(f"     Espaço total ocupado: {_format_size(total_all)}")
    click.echo(f"     Espaço em venvs: {_format_size(total_venv)} ({total_venv/total_all*100:.1f}% do total)")
    click.echo(f"     Espaço em thirdparty: {_format_size(total_thirdparty)} ({total_thirdparty/total_all*100:.1f}% do total)")
    click.echo(f"     Arquivos .xml: {total_xml}")
    
    click.secho("\n  💡 RECOMENDAÇÕES:", fg="green", bold=True)
    
    large_venvs = [a for a in analyses if a["venv_size"] > 500 * 1024 * 1024]
    if large_venvs:
        click.echo(f"     • {len(large_venvs)} projeto(s) com venv > 500MB:")
        for a in large_venvs[:5]:
            click.echo(f"       - {a['name']}: {_format_size(a['venv_size'])}")
        click.echo(f"       Considere: doxoade venv project <nome> --del")
    
    broken_venvs = [a for a in analyses if a["has_venv"] and not a["valid_venv"]]
    if broken_venvs:
        click.echo(f"     • {len(broken_venvs)} projeto(s) com venv quebrado:")
        for a in broken_venvs[:5]:
            click.echo(f"       - {a['name']}")
        click.echo(f"       Considere: doxoade venv project <nome> --del --force")
    
    high_xml = [a for a in analyses if a["xml_count"] > 50]
    if high_xml:
        click.echo(f"     • {len(high_xml)} projeto(s) com > 50 arquivos .xml:")
        for a in high_xml[:5]:
            click.echo(f"       - {a['name']}: {a['xml_count']} arquivos")
        click.echo(f"       Considere limpeza de .xml antigos")
    
    no_venv = [a for a in analyses if not a["has_venv"]]
    if no_venv:
        click.echo(f"     • {len(no_venv)} projeto(s) sem venv:")
        for a in no_venv[:5]:
            click.echo(f"       - {a['name']}")
    
    click.echo("\n" + "=" * 100 + "\n")


# ==============================================================================
# COMANDO PRINCIPAL
# ==============================================================================

@click.command("project")
@click.argument("name", required=False)
@click.option("--del", "delete", is_flag=True, help="Graduar e desativar venv")
@click.option("--analyze", "-a", is_flag=True, help="Analisar tamanho do projeto, venv e acúmulo de .xml")
@click.option("--list", "list_grad", is_flag=True, help="Listar projetos graduados")
@click.option("--report", "-r", is_flag=True, help="Relatório geral de todos os projetos")
@click.option("--discover", "-d", is_flag=True, help="Descobrir projetos Python não registrados")
@click.option("--register", is_flag=True, help="Registrar projetos descobertos (use com --discover)")
@click.option("--max-depth", default=6, help="Profundidade máxima de varredura (padrão: 6)")
@click.option("--dry-run", is_flag=True, default=True, help="Simular sem executar (padrão)")
@click.option("--force", is_flag=True, help="Executar de verdade (sobrescreve --dry-run)")
def project_cmd(name: Optional[str], delete: bool, analyze: bool, list_grad: bool, report: bool, 
                discover: bool, register: bool, max_depth: int, dry_run: bool, force: bool):
    """🎓 Gestão de projetos graduados e análise de espaço.
    
    Exemplos:
        doxoade venv project --report                  # Relatório geral
        doxoade venv project --discover                # Descobrir projetos não registrados
        doxoade venv project --discover --register     # Descobrir e registrar
        doxoade venv project --list                    # Listar graduados
        doxoade venv project pyest2 --analyze          # Analisar espaço e .xml
        doxoade venv project pyest2 --del              # Graduar e desativar (dry-run)
        doxoade venv project pyest2 --del --force      # Executar de verdade
    """
    is_dry_run = dry_run and not force
    
    # Descoberta de projetos
    if discover:
        click.secho(f"\n🔍 Buscando projetos Python (profundidade máxima: {max_depth})...", fg="cyan", bold=True)
        
        root_path = Path.home() / "Documents"
        
        if not root_path.exists():
            click.secho(f"[ERRO] Diretório não encontrado: {root_path}", fg="red")
            return
        
        discovered = _discover_projects(root_path, max_depth=max_depth)
        _render_discovered_projects(discovered)
        
        if register and discovered:
            _register_discovered_projects(discovered)
        
        return
    
    # Relatório geral
    if report:
        _render_all_projects_report()
        return
    
    if list_grad:
        projects = _load_graduated_projects()
        _render_graduated_list(projects)
        return
    
    if not name:
        click.secho("[ERRO] Forneça um nome de projeto ou use --list / --analyze / --report / --discover.", fg="red")
        click.echo("Exemplo: doxoade venv project pyest2 --analyze")
        click.echo("         doxoade venv project --report")
        click.echo("         doxoade venv project --discover")
        return
    
    project_root = _resolve_project_path(name)
    if not project_root:
        click.secho(f"[ERRO] Projeto '{name}' não encontrado.", fg="red")
        click.echo("Verifique se o nome está registrado em ~/.doxoade/projects.json")
        click.echo("Ou use o path direto: doxoade venv project ./caminho/projeto --analyze")
        click.echo("Ou descubra projetos: doxoade venv project --discover")
        return

    # MODO ANÁLISE
    if analyze:
        click.secho(f"\n📊 ANÁLISE DE ESPAÇO: {project_root.name}", fg="cyan", bold=True)
        click.echo(f"  Path: {project_root}\n")

        venv_path = _find_venv_in_project(project_root)
        venv_size = _get_dir_size(venv_path) if venv_path else 0
        
        thirdparty_path = project_root / "thirdparty"
        thirdparty_size = _get_dir_size(thirdparty_path)
        
        doxoade_path = project_root / ".doxoade"
        doxoade_size = _get_dir_size(doxoade_path, exclude_dirs=set())
        
        source_size = _get_dir_size(project_root, 
            exclude_dirs={"venv", ".venv", ".git", "node_modules", 
                          "__pycache__", "thirdparty", ".doxoade"})
        total_size = source_size + venv_size + thirdparty_size + doxoade_size

        click.secho("  📦 DISTRIBUIÇÃO DE ESPAÇO:", fg="yellow", bold=True)
        click.echo(f"     Código Fonte   : {_format_size(source_size):>10}")
        click.echo(f"     Thirdparty     : {_format_size(thirdparty_size):>10}")
        click.echo(f"     Venv           : {_format_size(venv_size):>10}")
        click.echo(f"     .doxoade       : {_format_size(doxoade_size):>10}")
        click.echo(f"     {'TOTAL':<15}: {_format_size(total_size):>10}")
        
        if venv_path and not _is_valid_venv(venv_path):
            click.secho(f"\n  ⚠️  VENV QUEBRADO DETECTADO: {venv_path}", fg="yellow", bold=True)
            click.echo(f"     O venv existe mas não tem pyvenv.cfg (provavelmente corrompido)")
            click.echo(f"     Use --del --force para remover")
        
        click.echo()

        if doxoade_size > 0:
            click.secho("  🔧 DETALHAMENTO .doxoade/", fg="magenta", bold=True)
            doxoade_breakdown = []
            try:
                for sub in doxoade_path.iterdir():
                    if sub.is_dir():
                        sub_size = _get_dir_size(sub, exclude_dirs=set())
                        if sub_size > 0:
                            doxoade_breakdown.append((sub.name, sub_size))
                doxoade_breakdown.sort(key=lambda x: x[1], reverse=True)
                for nm, size in doxoade_breakdown[:8]:
                    click.echo(f"     • {nm:<25} : {_format_size(size):>10}")
            except (OSError, PermissionError):
                pass
            click.echo()

        click.secho("  📄 ACÚMULO DE ARQUIVOS .XML:", fg="yellow", bold=True)
        
        xml_root_count, xml_root_size = _count_xml_files(project_root)
        xml_tp_count, xml_tp_size = _count_xml_files(thirdparty_path)
        xml_venv_count, xml_venv_size = _count_xml_files(venv_path) if venv_path else (0, 0)
        xml_dox_count, xml_dox_size = _count_xml_files(doxoade_path)
        
        xml_source_count = xml_root_count - xml_tp_count - xml_venv_count - xml_dox_count
        xml_source_size = max(0, xml_root_size - xml_tp_size - xml_venv_size - xml_dox_size)

        click.echo(f"     Na Raiz (Source) : {xml_source_count:>4} arquivos | {_format_size(xml_source_size):>10}")
        click.echo(f"     Em thirdparty/   : {xml_tp_count:>4} arquivos | {_format_size(xml_tp_size):>10}")
        click.echo(f"     Em venv/         : {xml_venv_count:>4} arquivos | {_format_size(xml_venv_size):>10}")
        click.echo(f"     Em .doxoade/     : {xml_dox_count:>4} arquivos | {_format_size(xml_dox_size):>10}")
        click.echo(f"     {'TOTAL .XML':<19}: {xml_root_count:>4} arquivos | {_format_size(xml_root_size):>10}")
        click.echo()

        if xml_root_count > 50 or xml_root_size > 50 * 1024 * 1024:
            click.secho("  ⚠️  ALERTA: Alto volume de arquivos .xml detectado. Considere limpeza.", fg="yellow")
        else:
            click.secho("  ✔ Volume de .xml dentro do esperado.", fg="green")
        
        click.echo("\n  DICA: Use 'doxoade venv project <nome> --del' para remover o venv se não for mais necessário.")
        return

    # MODO DESATIVAÇÃO (--del)
    venv_path = _find_venv_in_project(project_root)
    
    if delete:
        click.secho(f"\n🎓 GRADUAÇÃO DE PROJETO: {project_root.name}", fg="cyan", bold=True)
        click.echo(f"  Projeto : {project_root}")
        
        if venv_path:
            if _is_valid_venv(venv_path):
                click.echo(f"  Venv    : {venv_path} (válido)")
            else:
                click.secho(f"  Venv    : {venv_path} (QUEBRADO)", fg="yellow")
        else:
            click.echo(f"  Venv    : Não encontrado")
        
        # Captura pip freeze apenas se venv válido
        freeze_lines = []
        if venv_path and _is_valid_venv(venv_path):
            click.echo("\n[1/4] Capturando pip freeze...")
            freeze_lines = _capture_pip_freeze(venv_path)
            if freeze_lines:
                click.echo(f"  ✔ {len(freeze_lines)} libs capturadas")
            else:
                click.secho("  ⚠ pip freeze não disponível", fg="yellow")
        else:
            click.echo("\n[1/4] Capturando pip freeze...")
            click.secho("  ⚠ Venv não disponível ou quebrado", fg="yellow")
        
        click.echo("\n[2/4] Calculando tamanho do venv...")
        venv_size = _get_dir_size(venv_path) if venv_path else 0
        size_mb = venv_size / (1024 * 1024)
        click.echo(f"  ✔ {size_mb:.2f} MB")
        
        click.echo("\n[3/4] Gerando graduated.txt...")
        if is_dry_run:
            click.secho("  [DRY-RUN] graduated.txt seria criado em:", fg="yellow")
            click.echo(f"    {project_root / 'graduated.txt'}")
        else:
            graduated_file = _generate_graduated_txt(project_root, venv_path, freeze_lines, venv_size)
            click.secho(f"  ✔ {graduated_file.name} criado", fg="green")
        
        click.echo("\n[4/4] Registrando em graduated_projects.json...")
        if is_dry_run:
            click.secho("  [DRY-RUN] Projeto seria registrado", fg="yellow")
        else:
            record = _register_graduated_project(project_root, venv_path, freeze_lines, venv_size)
            click.secho(f"  ✔ Registrado: {record['project']}", fg="green")
        
        if venv_path:
            click.echo("\n[5/5] Removendo venv...")
            if is_dry_run:
                click.secho(f"  [DRY-RUN] Venv seria removido: {venv_path}", fg="yellow")
            else:
                if not force and not click.confirm(f"  Remover {venv_path}?", default=False):
                    click.secho("  [SKIP] Remoção cancelada pelo usuário", fg="yellow")
                    return
                try:
                    shutil.rmtree(venv_path)
                    click.secho(f"  ✔ Venv removido", fg="green")
                except Exception as e:
                    click.secho(f"  [ERRO] Falha ao remover venv: {e}", fg="red")
                    return
        else:
            click.echo("\n[5/5] Removendo venv...")
            click.echo("  [SKIP] Nenhum venv para remover")
        
        if is_dry_run:
            click.secho("\n[DRY-RUN] Nenhuma alteração foi feita.", fg="yellow")
            click.echo("Use --force para executar de verdade.")
        else:
            click.secho("\n✔ Projeto graduado com sucesso!", fg="green", bold=True)
            click.echo(f"  graduated.txt        : {project_root / 'graduated.txt'}")
            click.echo(f"  graduated_projects   : {GRADUATED_FILE}")
        return
    
    # Info básica
    click.secho(f"\n📦 PROJETO: {project_root.name}", fg="cyan", bold=True)
    click.echo(f"  Path : {project_root}")
    
    if venv_path:
        if _is_valid_venv(venv_path):
            click.echo(f"  Venv : {venv_path} (válido)")
        else:
            click.secho(f"  Venv : {venv_path} (QUEBRADO)", fg="yellow")
            click.echo(f"\nUse --del --force para remover o venv quebrado.")
    else:
        click.secho(f"  Venv : Não encontrado", fg="yellow")
        
        graduated = _load_graduated_projects()
        is_graduated = any(g["project"] == project_root.name for g in graduated)
        if is_graduated:
            click.secho(f"  Status: ✔ Graduado", fg="green")
        
        total_size = _get_dir_size(project_root, exclude_dirs={".git", "node_modules", "__pycache__"})
        click.echo(f"  Tamanho total: {_format_size(total_size)}")
        
        large_files = []
        try:
            for f in project_root.rglob("*"):
                try:
                    if f.is_file() and not f.is_symlink():
                        sz = f.stat().st_size
                        if sz > 10 * 1024 * 1024:
                            large_files.append((f, sz))
                except (OSError, PermissionError):
                    continue
        except Exception:
            pass
        
        if large_files:
            large_files.sort(key=lambda x: x[1], reverse=True)
            click.echo(f"\n  📄 TOP 5 ARQUIVOS GRANDES (>10MB):")
            for f, sz in large_files[:5]:
                rel = f.relative_to(project_root)
                click.echo(f"     {_format_size(sz):>10} | {rel}")
    
    click.echo(f"\nUse --analyze para ver métricas de espaço.")
    click.echo(f"Use --report para ver relatório geral de todos os projetos.")
