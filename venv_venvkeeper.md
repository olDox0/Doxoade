# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-08T13:01:35.621990+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 13
- **Files in Report:** 13
- **Avg Complexity:** 22.77
- **Debt Tags:** 0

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

### ⚡ [Zeus] `doxoade/commands/terminal_sys/project_cmd.py`
- **Complexity:** 13 | **Status:** stable
- **Functions:** _load_projects, _save_projects, _locate_activate_bat, _launch_project_environment, project_group, add_project, open_project, list_projects, remove_project, parse_args

```python
# -*- coding: utf-8 -*-
import os
import sys
import json
import ctypes
import subprocess
from pathlib import Path
import click
PROJECTS_FILE = Path.home() / ".doxoade" / "projects.json"
def _load_projects() -> dict:
    if not PROJECTS_FILE.exists():
        return {}
    try:
        with open(PROJECTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}
def _save_projects(dat: dict):
    PROJECTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(PROJECTS_FILE, "w", encoding="utf-8") as f:
        json.dump(dat, f, indent=2, ensure_ascii=False)
def _locate_activate_bat(project_dir: Path) -> Path:
    candidates = [
        project_dir / "venv" / "Scripts" / "activate.bat",
        project_dir / ".venv" / "Scripts" / "activate.bat",
    ]
    for c in candidates:
        if c.exists():
            return c
    return None
def _launch_project_environment(nm: str, target_path_str: str):
    tgt_pth = Path(target_path_str).resolve()
    if not target_path.exists():
        click.secho(f"[!] Diretório não encontrado: {target_path}", fg="red")
        return
    click.secho(f"🚀 [DOXOADE] Abrindo projeto '{name}'...", fg="cyan", bold=True)
    if os.name == "nt":
        subprocess.Popen(f'explorer "{target_path}"', shell=True)
    activate_bat = _locate_activate_bat(tgt_pth)
    window_title = f"DOXOADE_VENV_{name.upper()}"
    if os.name == "nt":
        if activate_bat:
            cmd_chain = f'cd /d "{target_path}" && title {window_title} && "{activate_bat}"'
        else:
            click.secho(" [!] Venv não localizado na raiz. Abrindo shell padrão.", fg="yellow")
            cmd_chain = f'cd /d "{target_path}" && title {window_title}'
        cmd_args = f'/k "{cmd_chain}"'
        ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",
            "cmd.exe",
            cmd_args,
            str(tgt_pth),
            1  
        )
    else:
        click.secho("Abertura automática com elevação configurada para Windows (NT).", fg="yellow")
class ProjectQuickGroup(click.Group):
    def parse_args(self, ctx, args):
        if args and not args[0].startswith("-"):
            cmd_name = args[0]
            if cmd_name not in self.commands:
                args = ["open"] + args
        return super().parse_args(ctx, args)
@click.group(cls=ProjectQuickGroup)
def project_group():
    pass
@project_group.command(nm="add")
@click.argument("name")
@click.argument("path", type=click.Path(exists=True, file_okay=False))
def add_project(nm, pth):
    projects = _load_projects()
    abs_pth = str(Path(pth).resolve())
    projects[name.lower()] = abs_pth
    _save_projects(projects)
    click.secho(f"✅ Projeto '{name}' registrado -> {abs_path}", fg="green")
@project_group.command(nm="open")
@click.argument("name")
def open_project(nm):
    projects = _load_projects()
    key = name.lower()
    if key not in projects:
        click.secho(f"[!] Projeto '{name}' não está cadastrado.", fg="red")
        click.echo("Cadastre com: doxoade project add <nome> <caminho>")
        return
    _launch_project_environment(nm, projects[key])
@project_group.command(nm="list")
def list_projects():
    projects = _load_projects()
    if not projects:
        click.echo("Nenhum projeto registrado.")
        return
    click.secho("\nProjetos cadastrados:", fg="cyan", bold=True)
    for nm, p in projects.items():
        click.echo(f"  • {name.ljust(15)} -> {p}")
    click.echo()
@project_group.command(nm="remove")
@click.argument("name")
def remove_project(nm):
    projects = _load_projects()
    key = name.lower()
    if key in projects:
        del projects[key]
        _save_projects(projects)
        click.secho(f"🗑️ Projeto '{name}' removido.", fg="yellow")
    else:
        click.secho(f"[!] Projeto '{name}' não encontrado.", fg="red")
```

### ⚡ [Zeus] `doxoade/commands/terminal_sys/shell_cmd.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** shell_group, terminal, wsl_shell

```python
import os
import click
import ctypes
@click.group()
def shell_group():
    pass
@shell_group.command(nm='terminal')
@click.option('--admin', is_flag=True, help='Abrir como Administrador')
def terminal(admin):
    current_dir = os.getcwd()
    if os.name == 'nt':
        if admin:
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f'/k "cd /d {current_dir}"', None, 1)
        else:
            os.system(f'start cmd.exe /k "cd /d {current_dir}"')
@shell_group.command(nm='wsl-shell')
@click.option('--distro', default='doxlinux', help='Nome da distro')
def wsl_shell(distro):
    click.echo(f"[*] Invocando terminal {distro}...")
    if os.name == 'nt':
        os.system(f'start wsl.exe -d {distro}')
```

### ⚡ [Zeus] `doxoade/commands/terminal_sys/venv_cmd.py`
- **Complexity:** 21 | **Status:** stable
- **Functions:** _find_activate_script, _quote_if_needed, _resolve_venv_context, _open_windows_shell, _open_posix_shell, open_venv_shell, venv_cmd

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import shutil
import subprocess
from pathlib import Path
from typing import Optional
import click
from doxoade.tools.filesystem import _get_venv_python_executable
def _find_activate_script(venv_python: Path) -> Optional[Path]:
    scripts_dir = venv_python.parent
    candidates = [
        scripts_dir / "activate.bat",
        scripts_dir / "activate",
        scripts_dir / "Activate.ps1",
    ]
    for c in candidates:
        if c.exists():
            return c
    return None
def _quote_if_needed(pth: str) -> str:
    if not pth:
        return pth
    if " " in pth or "&" in pth or "(" in pth:
        inr = path.strip('"')
        return f'"{inner}"'
    return pth
def _resolve_venv_context() -> dict:
    venv_python_str = _get_venv_python_executable()
    if not venv_python_str:
        return {
            "ok": False,
            "python": None,
            "activate": None,
            "cwd": os.path.normpath(os.getcwd()),
            "reason": "venv não localizado a partir do cwd",
        }
    venv_python = Path(venv_python_str).resolve()
    if not venv_python.exists():
        return {
            "ok": False,
            "python": venv_python,
            "activate": None,
            "cwd": os.path.normpath(os.getcwd()),
            "reason": f"python do venv declarado mas ausente: {venv_python}",
        }
    activate = _find_activate_script(venv_python)
    project_cwd = str(venv_python.parent.parent.parent.resolve())
    return {
        "ok": True,
        "python": venv_python,
        "activate": activate,
        "cwd": os.path.normpath(project_cwd),
        "reason": None,
    }
def _open_windows_shell(
    cwd: str,
    activate: Optional[Path],
    title: str,
    admin: bool,
) -> None:
    parts = [f'cd /d "{cwd}"', f'title {title}']
    if activate is not None:
        parts.append(f'"{activate}"')
    cmd_chain = " && ".join(parts)
    cmd_args = f'/k "{cmd_chain}"'
    if admin:
        import ctypes
        res = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", "cmd.exe", cmd_args, cwd, 1
        )
        if res <= 32:
            raise RuntimeError(
                f"ShellExecuteW runas falhou (código {result}). "
                "Verifique se você confirmou o UAC."
            )
        return
    CREATE_NEW_CONSOLE = 0x00000010
    try:
        subprocess.Popen(
            ["cmd.exe", "/k", cmd_chain],
            cwd=cwd,
            creationflags=CREATE_NEW_CONSOLE,
            close_fds=True,
        )
    except FileNotFoundError:
        os.system(f'start "" cmd.exe {cmd_args}')
def _open_posix_shell(
    cwd: str,
    activate: Optional[Path],
    title: str,
) -> None:
    shell = os.environ.get("SHELL", "/bin/bash")
    if activate:
        inr = f'cd "{cwd}" && source "{activate}" && exec {shell}'
    else:
        inr = f'cd "{cwd}" && exec {shell}'
    candidates = [
        ("gnome-terminal", ["gnome-terminal", f"--title={title}", "--", "bash", "-c", inr]),
        ("konsole",        ["konsole", "-p", f"tabtitle={title}", "-e", "bash", "-c", inr]),
        ("xterm",          ["xterm", "-T", title, "-e", "bash", "-c", inr]),
        ("open -a Terminal", ["open", "-a", "Terminal", cwd]),  
    ]
    for nm, cmd in candidates:
        exe = name.split()[0]
        if shutil.which(exe):
            try:
                subprocess.Popen(cmd)
                return
            except Exception:
                continue
    print(f"\n[!] Nenhum terminal gráfico detectado.")
    print(f"    Execute manualmente:")
    if activate:
        print(f"      cd \"{cwd}\" && source \"{activate}\"")
    else:
        print(f"      cd \"{cwd}\"")
def open_venv_shell(
    admin: bool = False,
    title: Optional[str] = None,
    project_name: Optional[str] = None,
    cwd: Optional[str] = None,
) -> int:
    work_cwd = os.path.normpath(cwd or os.getcwd())
    ctx = _resolve_venv_context()
    if not ctx["ok"] and cwd is None:
        click.secho(f" [!] {ctx['reason']}", fg="red")
        click.echo("     Verifique se há venv/ ou .venv/ no projeto.")
        return 1
    target_cwd = ctx["cwd"] if ctx["ok"] else work_cwd
    activate = ctx["activate"]
    if activate is None and ctx["ok"]:
        click.secho(
            f" [!] Script de ativação ausente em {ctx['python'].parent}",
            fg="yellow",
        )
        click.echo("     Abrindo shell puro (sem activate).")
    final_title = title or f"DOXOADE_VENV_{Path(target_cwd).name}"
    try:
        if os.name == "nt":
            _open_windows_shell(target_cwd, activate, final_title, admin)
        else:
            _open_posix_shell(target_cwd, activate, final_title)
        return 0
    except Exception as e:
        click.secho(f" [✘] Falha ao abrir shell: {e}", fg="red")
        return 1
@click.command("venv")
@click.option("--admin", is_flag=True, help="Abrir com privilégios de Administrador (UAC).")
@click.option("--title", default=None, help="Título customizado para a janela.")
@click.option("--name", "project_name", default=None, help="Nome do projeto (usado no título default).")
@click.option("--dry-run", is_flag=True, help="Mostra o que faria, sem abrir janela (ProDeNov §5.3).")
def venv_cmd(admin: bool, title: Optional[str], project_name: Optional[str], dry_run: bool):
    ctx = _resolve_venv_context()
    if dry_run:
        click.secho("\n🔍 VENV — DRY-RUN (nada será aberto)\n", fg="cyan", bold=True)
        if ctx["ok"]:
            click.echo(f"  ✔ venv detectado:")
            click.echo(f"      python   : {ctx['python']}")
            click.echo(f"      activate : {ctx['activate'] or '(ausente)'}")
            click.echo(f"      cwd      : {ctx['cwd']}")
        else:
            click.secho(f"  ⚠ {ctx['reason']}", fg="yellow")
            click.echo(f"      cwd      : {ctx['cwd']}")
        click.echo(f"  Comando alvo:")
        if os.name == "nt":
            chain = f'cd /d "{ctx["cwd"]}" && title DOXOADE_VENV_<proj>'
            if ctx["activate"]:
                chain += f' && "{ctx["activate"]}"'
            click.echo(f'      cmd.exe /k "{chain}"')
            if admin:
                click.echo(f"      [elevação UAC ativa]")
        else:
            click.echo(f"      bash -c 'cd \"{ctx['cwd']}\" && source \"{ctx['activate']}\"'")
        click.echo()
        return
    rc = open_venv_shell(
        admin=admin,
        title=title,
        project_name=project_name,
    )
    sys.exit(rc)
```

### ⚡ [Zeus] `doxoade/commands/terminal_sys/venv_up.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** venv_up, _execute_activation

```python
import os
import click
from doxoade.tools.vulcan.bridge import vulcan_bridge
from doxoade.tools.filesystem import _get_venv_python_executable
@click.command('venv-up')
@click.option('--title', help='Título da janela')
@click.option('--admin', is_flag=True, help='Forçar privilégios de Administrador')
def venv_up(title, admin):
    _execute_activation(title, admin)
def _execute_activation(title, admin):
    venv_python = _get_venv_python_executable()
    if not venv_python:
        click.secho(' Venv não localizado.', fg='red')
        return
    current_dir = os.path.normpath(os.getcwd())
    activate_bat = os.path.normpath(os.path.join(os.path.dirname(venv_python), 'activate.bat'))
    window_title = title or f'DOXOADE_{os.path.basename(current_dir)}'
    if os.name == 'nt':
        if admin:
            params = f'/k "cd /d "{current_dir}" && title {window_title} && "{activate_bat}""'
            import ctypes
            ctypes.windll.shell32.ShellExecuteW(None, 'runas', 'cmd.exe', params, None, 1)
        else:
            import subprocess
            subprocess.Popen(cwd=current_dir, creationflags=16)
vulcan_bridge.apply_turbo('venv_up', globals())
```

### ⚡ [Zeus] `doxoade/commands/venvkeeper_systems/__main__.py`
- **Complexity:** 0 | **Status:** stable

```python
# doxoade/doxoade/commands/venvkeeper_systems/__main__.py
# python -m venvkeeper
```

### ⚡ [Zeus] `doxoade/commands/venvkeeper_systems/cli.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** cli, process_result, main, __init__, list_commands, get_command, _print_fatal_import
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import os
import time
import click
import traceback
from importlib import import_module
if sys.stdout.encoding != 'utf-8':
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception as e:
        import sys as exc_sys
        from traceback import print_tb as exc_trace
        _, exc_obj, exc_tb = exc_sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        ln_num = exc_tb.tb_lineno
        print(f"\033[31m ■ Archibe: {fname} - line: {line_number}  \n ■ Exception type: {e} . . .\n  ■ Exception value: {chr(10).join([''] + str(exc_obj).split(chr(39)))}\n")
        exc_trace(exc_tb)
class DoxoadeLazyGroup(click.Group):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._lazy_map = {
            'android': 'doxoade.commands.android:android_group',
            'apicheck': 'doxoade.commands.apicheck:apicheck',
            'audit': 'doxoade.commands.audit_cmd:audit',
            'auto': 'doxoade.commands.auto:auto',
            'branch': 'doxoade.commands.git_systems.git_branch:branch',
            'canonize': 'doxoade.commands.canonize:canonize',
            'check': 'doxoade.commands.check:check',
            'clean': 'doxoade.commands.clean:clean',
            'config': 'doxoade.commands.config:config_group',
            'create-pipeline': 'doxoade.commands.utils:create_pipeline',
            'dashboard': 'doxoade.commands.dashboard:dashboard',
            'db-query': 'doxoade.commands.db_query:db_query',
            'debug': 'doxoade.commands.debug:debug',
            'deepcheck': 'doxoade.commands.deepcheck:deepcheck',
            'diagnose': 'doxoade.commands.diagnose:diagnose',
            'diff': 'doxoade.commands.diff:diff',
            'doctor': 'doxoade.commands.vulcan_cmd.vulcan_command:doctor',
            'encoding': 'doxoade.commands.encoding:encoding',
            'fix': 'doxoade.commands.fix:fix',
            'flow': 'doxoade.commands.run:flow_command',
            'git-clean': 'doxoade.commands.git_systems.git_clean:git_clean',
            'git-new': 'doxoade.commands.git_systems.git_new:git_new',
            'global-health': 'doxoade.commands.global_health:global_health',
            'guicheck': 'doxoade.commands.guicheck:guicheck',
            'hack': 'doxoade.commands.hacking:hack',
            'health': 'doxoade.commands.health:health',
            'history': 'doxoade.commands.history:history',
            'ide': 'doxoade.commands.mobile_ide:ide',
            'impact-analysis': 'doxoade.commands.impact_analysis:impact_analysis',
            'init': 'doxoade.commands.init_systems.init_cmd:init',
            'install': 'doxoade.commands.install:install',
            'intelligence': 'doxoade.commands.intelligence:intelligence',
            'kvcheck': 'doxoade.commands.kvcheck:kvcheck',
            'log': 'doxoade.commands.utils:log',
            'maestro': 'doxoade.commands.maestro:maestro',
            'merge': 'doxoade.commands.git_systems.git_merge:merge',
            'migrate-colors': 'doxoade.commands.doxcolors_systems.colors_command:migrate_colors',
            'migrate-db': 'doxoade.commands.migrate_db:migrate_db',
            'mirror': 'doxoade.commands.mirror:mirror',
            'mk': 'doxoade.commands.utils:mk',
            'moddify': 'doxoade.commands.moddify:moddify',
            'pedia': 'doxoade.commands.pedia:pedia',
            'purge-history': 'doxoade.commands.purge_history:purge_history',
            'pr': 'doxoade.commands.git_systems.git_pr:pr',
            'python': 'doxoade.commands.python:python',
            'rebuild': 'doxoade.commands.rebuild:rebuild',
            'regression-test': 'doxoade.commands.regression_test:regression_test',
            'release': 'doxoade.commands.git_systems.git_workflow:release',
            'rescue': 'doxoade.commands.rescue_cmd:rescue',
            'rewind': 'doxoade.commands.backup_systems.rewind:rewind',
            'risk': 'doxoade.commands.risk:risk',
            'run': 'doxoade.commands.run:run',
            'save': 'doxoade.commands.git_systems.save:save',
            'scaffold': 'doxoade.commands.scaffold:scaffold',
            'search': 'doxoade.commands.search:search',
            'security': 'doxoade.commands.security_systems.security_cmd:security',
            'self-test': 'doxoade.commands.self_test:self_test',
            'setup-health': 'doxoade.commands.utils:setup_health_cmd',
            'show-trace': 'doxoade.commands.utils:show_trace',
            'style': 'doxoade.commands.style:style',
            'sync': 'doxoade.commands.git_systems.git_workflow:sync',
            'telemetry': 'doxoade.commands.telemetry_systems.telemetry:telemetry',
            'termux-config': 'doxoade.commands.termux_command:termux_config',
            'test': 'doxoade.commands.test:test',
            'timeline': 'doxoade.commands.timeline:timeline',
            'venvkeeper': 'doxoade.commands.venvkeeper_systems.venvkeeper:venvkeeper',
'venv-up': 'doxoade.commands.terminal_sys.venv_up:venv_up',
            'verilog': 'doxoade.commands.verilog:verilog',
            'vulcan': 'doxoade.commands.vulcan_cmd.vulcan_command:vulcan_group',
            'webcheck': 'doxoade.commands.webcheck:webcheck',
        }
    def list_commands(self, ctx):
        return sorted(self._lazy_map.keys())
    def get_command(self, ctx, nm):
        if nm not in self._lazy_map: return None
        module_path, attr_name = self._lazy_map[nm].split(':')
        try:
            mod = import_module(module_path)
            return getattr(mod, attr_name)
        except Exception as e:
            import sys as exc_sys
            from traceback import print_tb as exc_trace
            _, exc_obj, exc_tb = exc_sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            ln_num = exc_tb.tb_lineno
            print(f"\033[31m ■ Archibe: {fname} - line: {line_number}  \n ■ Exception type: {e} . . .\n  ■ Exception value: {chr(10).join([''] + str(exc_obj).split(chr(39)))}\n")
            exc_trace(exc_tb)
            self._print_fatal_import(nm, e)
            return None
    def _print_fatal_import(self, cmd_name, e):
        print(f"\033[31m\n[ FATAL ] Erro ao carregar comando '{cmd_name}'")
        print(f"   ■ Causa: {e}\033[0m")
        if '--debug' in sys.argv: traceback.print_exc()
@click.group(cls=DoxoadeLazyGroup, invoke_without_command=True)
@click.option('--guard', is_flag=True, help="Verificação de integridade Aegis.")
@click.pass_context
def cli(ctx, grd):
    ctx.ensure_object(dict)
    from doxoade.tools.db_utils import start_persistence_worker
    start_persistence_worker()
    main()
```

### ⚡ [Dionísio] `doxoade/commands/venvkeeper_systems/constants.py`
- **Complexity:** 0 | **Status:** stable

```python
from __future__ import annotations
from pathlib import Path
BASE            = Path.home() / ".doxoade" / "venvkeeper"
MANIFEST        = BASE / "manifest.json"
SUPPORTED_NAMES = {"venv", ".venv", "env"}
DUMP_DIR_NAMES: set[str] = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".cache",
    "htmlcov",
    "tmp",
    "temp",
}
DUMP_FILE_SUFFIXES: set[str] = {
    ".pyc",
    ".pyo",
    ".log",
    ".tmp",
}
```

### ⚡ [Zeus] `doxoade/commands/venvkeeper_systems/dump.py`
- **Complexity:** 28 | **Status:** stable
- **Functions:** _dir_size, _resolve_real_path, collect_dump_targets, _execute_dump, dump_venv, batch_dump_venvs

```python
from __future__ import annotations
import os
import shutil
import click
from pathlib import Path
from .constants import DUMP_DIR_NAMES, DUMP_FILE_SUFFIXES
from .manifest import load_manifest
from .ops import scan_venvs
from .utils import fmt_size, is_venv, manifest_key
from .constants import DUMP_DIR_NAMES, DUMP_FILE_SUFFIXES
def _dir_size(pth: Path) -> int:
    tot = 0
    try:
        for ent in path.rglob("*"):
            if not entry.is_symlink() and entry.is_file():
                try:
                    tot += entry.stat().st_size
                except OSError:
                    pass
    except OSError:
        pass
    return tot
def _resolve_real_path(src: Path) -> list[Path]:
    src = src.absolute()
    dat  = load_manifest()
    items = dat["items"]
    key = manifest_key(src)
    if key in items:
        stored = Path(items[key]["stored"])
        if not stored.exists():
            raise RuntimeError(f"Armazenamento não encontrado: {stored}")
        return [stored]
    if is_venv(src):
        return [src]
    if src.is_dir():
        venvs = scan_venvs(src)
        if not venvs:
            raise RuntimeError(f"Nenhum venv encontrado em: {src}")
        resolved: list[Path] = []
        for venv in venvs:
            vkey = manifest_key(venv)
            if vkey in items:
                stored = Path(items[vkey]["stored"])
                if stored.exists():
                    resolved.append(stored)
                else:
                    click.secho(f"[SKIP] {venv}: armazenamento perdido ({stored})", fg="yellow")
            else:
                resolved.append(venv)
        return resolved
    raise RuntimeError(f"Caminho inválido (não é venv nem diretório): {src}")
DumpTargets = tuple[list[tuple[Path, int]], list[tuple[Path, int]]]
def collect_dump_targets(venv_pth: Path) -> DumpTargets:
    dirs_targets:  list[tuple[Path, int]] = []
    files_targets: list[tuple[Path, int]] = []
    for cur, dirs, files in os.walk(venv_pth):
        current_path = Path(cur)
        residual_dirs = [d for d in dirs if d in DUMP_DIR_NAMES]
        dirs[:] = [d for d in dirs if d not in DUMP_DIR_NAMES]
        for d in residual_dirs:
            dp = current_path / d
            dirs_targets.append((dp, _dir_size(dp)))
        for f in files:
            fp = current_path / f
            if fp.suffix in DUMP_FILE_SUFFIXES:
                try:
                    size = fp.stat().st_size
                except OSError:
                    size = 0
                files_targets.append((fp, size))
    return dirs_targets, files_targets
def _execute_dump(real_path: Path, display_label: str, dry_run: bool) -> int:
    dirs_targets, files_targets = collect_dump_targets(real_path)
    total_dirs  = len(dirs_targets)
    total_files = len(files_targets)
    total_bytes = sum(s for _, s in dirs_targets) + sum(s for _, s in files_targets)
    if not dirs_targets and not files_targets:
        click.secho(f"[DUMP] {display_label} — nenhum resíduo encontrado.", fg="green")
        return 0
    if dry_run:
        click.secho(f"[DRY-RUN] {display_label}", fg="yellow", bold=True)
        click.echo(f"  {total_dirs} dir(s), {total_files} arquivo(s) — {fmt_size(total_bytes)} a liberar")
        for dp, size in dirs_targets:
            click.echo(f"  [DIR ] {dp}  ({fmt_size(size)})")
        for fp, size in files_targets:
            click.echo(f"  [FILE] {fp}  ({fmt_size(size)})")
    else:
        click.secho(f"[DUMP] {display_label} — Limpando...", fg="cyan")
        for dp, _ in dirs_targets:
            try:
                shutil.rmtree(dp, ignore_errors=True)
            except Exception as e:
                click.secho(f"  [ERRO] Falha ao remover dir {dp.name}: {e}", fg="red")
        for fp, _ in files_targets:
            try:
                fp.unlink(missing_ok=True)
            except Exception as e:
                click.secho(f"  [ERRO] Falha ao remover arquivo {fp.name}: {e}", fg="red")
        click.secho(f"  [OK] {fmt_size(total_bytes)} liberados com sucesso!\n", fg="green", bold=True)
    return total_bytes
def dump_venv(src: Path, dry_run: bool = False) -> None:
    src = src.absolute()
    real_paths = _resolve_real_path(src)
    total_freed = 0
    for real_path in real_paths:
        lbl = str(src) if real_path == src else f"{src}  (real: {real_path})"
        total_freed += _execute_dump(real_path, lbl, dry_run)
    if len(real_paths) > 1:
        prefix = "[DRY-RUN] " if dry_run else ""
        click.echo(f"\n{prefix}Total: {fmt_size(total_freed)} em {len(real_paths)} venv(s)")
def batch_dump_venvs(rt: Path | None, dry_run: bool = False) -> None:
    dat  = load_manifest()
    items = dat["items"]
    if not items:
        click.echo("[BATCH-DUMP] Nenhum venv registrado.")
        return
    if rt is not None:
        rt = root.absolute()
        targets = {
            k: v for k, v in items.items()
            if Path(v["source"]).absolute().is_relative_to(rt)
        }
    else:
        targets = items
    if not targets:
        click.echo("[BATCH-DUMP] Nenhum venv encontrado para o filtro informado.")
        return
    total_freed = 0
    processed   = 0
    failures    = 0
    for key, inf in targets.items():
        src    = Path(inf["source"])
        stored = Path(inf["stored"])
        if not stored.exists():
            click.secho(
                f"[SKIP] {src}: armazenamento não encontrado ({stored})",
                fg="yellow",
            )
            failures += 1
            continue
        freed = _execute_dump(stored, str(src), dry_run)
        total_freed += freed
        processed   += 1
    prefix = "[DRY-RUN] " if dry_run else ""
    click.echo("")
    click.echo(
        f"{prefix}[BATCH-DUMP] {processed} venv(s) processados"
        f" — {fmt_size(total_freed)} liberados"
    )
    if failures:
        click.secho(f"             {failures} falha(s)", fg="yellow")
```

### ⚡ [Dionísio] `doxoade/commands/venvkeeper_systems/links.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** make_link, remove_link, protect_from_sync

```python
from __future__ import annotations
import os
import subprocess
from pathlib import Path
def make_link(src: Path, dst: Path) -> None:
    if os.name == "nt":
        res = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(src), str(dst)],
            capture_output=True,
            txt=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"Falha ao criar junction:\n{result.stderr.strip()}")
        subprocess.run(
            ["attrib", "+S", str(src)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        os.symlink(dst, src, target_is_directory=True)
def remove_link(pth: Path) -> None:
    if os.name == "nt":
        subprocess.run(
            ["attrib", "-S", str(pth)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            ["cmd", "/c", "rmdir", str(pth)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        path.unlink()
def protect_from_sync(pth: Path) -> None:
    subprocess.run(
        ["attrib", "+S", str(pth)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
```

### ⚡ [Hades] `doxoade/commands/venvkeeper_systems/manifest.py`
- **Complexity:** 6 | **Status:** stable
- **Functions:** ensure_base, load_manifest, save_manifest

```python
from __future__ import annotations
import json
import os
import subprocess
from .constants import BASE, MANIFEST
def ensure_base() -> None:
    BASE.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        subprocess.run(
            ["attrib", "+S", str(BASE)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
def load_manifest() -> dict:
    if not MANIFEST.exists():
        return {"items": {}}
    raw = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if "items" in raw:
        return raw
    items: dict = {}
    for k, v in raw.items():
        if isinstance(v, str):
            items[k] = {"stored": v}
        elif isinstance(v, dict):
            items[k] = v
    migrated = {"items": items}
    save_manifest(migrated)
    return migrated
def save_manifest(dat: dict) -> None:
    ensure_base()
    MANIFEST.write_text(
        json.dumps(dat, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
```

### ⚡ [Zeus] `doxoade/commands/venvkeeper_systems/ops.py`
- **Complexity:** 30 | **Status:** stable
- **Functions:** _unique_storage_name, _record_item, scan_venvs, move_venv, return_venv, show_status, batch_move_venvs, batch_return_venvs

```python
from __future__ import annotations
import hashlib
import os
import shutil
from pathlib import Path
import click
from .constants import BASE, SUPPORTED_NAMES
from .links import make_link, remove_link
from .manifest import ensure_base, load_manifest, save_manifest
from .utils import is_active_venv, is_link_like, is_venv, manifest_key, now_iso
def _unique_storage_name(src: Path) -> str:
    key = manifest_key(src)
    digest = hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]
    return f"{src.name}_{digest}"
def _record_item(src: Path, dst: Path) -> dict:
    return {
        "source": str(src),
        "stored": str(dst),
        "source_name": src.name,
        "created_at": now_iso(),
        "state": "moved",
    }
def scan_venvs(rt: Path) -> list[Path]:
    rt = root.absolute()
    found: list[Path] = []
    seen: set[str] = set()
    for cur, dirs, files in os.walk(rt):
        current_path = Path(cur)
        if current_path == BASE or BASE in current_path.parents:
            dirs[:] = []
            continue
        if "pyvenv.cfg" in files and current_path.name in SUPPORTED_NAMES:
            key = str(current_path.absolute())
            if key not in seen:
                found.append(current_path)
                seen.add(key)
        dirs[:] = [
            d for d in dirs
            if d not in {".git", "__pycache__", "node_modules"}
        ]
    return found
def move_venv(src: Path, force: bool = False) -> None:
    src = src.absolute()
    if not src.exists():
        raise RuntimeError(f"Venv não existe: {src}")
    if not is_venv(src):
        raise RuntimeError(f"Não é um venv válido: {src}")
    if is_link_like(src):
        raise RuntimeError(f"Já está relocado por link/junction: {src}")
    if is_active_venv(src):
        click.echo("[WARN] Venv ativo detectado")
        if not force:
            click.echo("Sugestão: execute 'deactivate' ou use --force")
            raise RuntimeError("Abortado por segurança")
    ensure_base()
    dat = load_manifest()
    items = dat["items"]
    key = manifest_key(src)
    if key in items and not force:
        raise RuntimeError("Já está registrado no manifest")
    dst = BASE / _unique_storage_name(src)
    if dst.exists():
        raise RuntimeError(f"Destino já existe: {dst}")
    shutil.move(str(src), str(dst))
    if not dst.exists() or not (dst / "pyvenv.cfg").exists():
        raise RuntimeError("Falha ao mover venv: destino inválido")
    try:
        make_link(src, dst)
    except Exception:
        shutil.move(str(dst), str(src))   
        raise
    items[key] = _record_item(src, dst)
    save_manifest(dat)
    click.echo(f"[OK] moved -> {dst}")
    click.echo(f"[LINK] {src} -> {dst}")
def return_venv(src: Path, force: bool = False) -> None:
    src = src.absolute()
    dat = load_manifest()
    items = data.get("items", {})
    key = manifest_key(src)
    if key not in items:
        raise RuntimeError("Não registrado")
    ent = items[key]
    stored = Path(ent if isinstance(ent, str) else ent["stored"])
    if not stored.exists():
        raise RuntimeError(f"Destino perdido: {stored}")
    if src.exists():
        if is_link_like(src):
            remove_link(src)
        elif not force:
            raise RuntimeError(f"O caminho de origem já existe e não é link: {src}")
    shutil.move(str(stored), str(src))
    del items[key]
    save_manifest(dat)
    click.echo(f"[OK] restored -> {src}")
def show_status(rt: Path | None = None) -> None:
    dat = load_manifest()
    items = dat["items"]
    if not items:
        click.echo("[STATUS] Nenhum venv registrado.")
        return
    filtered = (
        {
            k: v for k, v in items.items()
            if Path(v["source"]).absolute().is_relative_to(root.absolute())
        }
        if rt is not None else items
    )
    if not filtered:
        click.echo("[STATUS] Nada encontrado para o filtro informado.")
        return
    for src, inf in filtered.items():
        click.echo(f"- {src}")
        click.echo(f"  stored: {info['stored']}")
        click.echo(f"  state : {info.get('state', 'unknown')}")
        click.echo(f"  at    : {info.get('created_at', '-')}")
def batch_move_venvs(rt: Path, force: bool = False, dry_run: bool = False) -> None:
    rt = root.absolute()
    venvs = scan_venvs(rt)
    if not venvs:
        click.echo("[BATCH] Nenhum venv encontrado.")
        return
    if dry_run:
        click.echo(f"[DRY-RUN] {len(venvs)} venv(s) seriam movidos:")
        for venv in venvs:
            click.echo(f"  {venv}")
        return
    for venv in venvs:
        try:
            move_venv(venv, force=force)
        except Exception as e:
            click.secho(f"[FAIL] {venv}: {e}", fg="red")
def batch_return_venvs(rt: Path, force: bool = False) -> None:
    rt = root.absolute()
    dat = load_manifest()
    items = dat["items"]
    targets = [
        (key, Path(inf["source"]).absolute(), Path(inf["stored"]))
        for key, inf in items.items()
        if Path(inf["source"]).absolute().is_relative_to(rt)
    ]
    if not targets:
        click.echo("[BATCH] Nada para restaurar.")
        return
    for key, src, stored in targets:
        try:
            if not stored.exists():
                raise RuntimeError(f"Destino perdido: {stored}")
            if src.exists():
                if is_link_like(src):
                    remove_link(src)
                elif not force:
                    raise RuntimeError(f"Origem já existe e não é link: {src}")
            shutil.move(str(stored), str(src))
            del items[key]
            save_manifest(dat)
            click.echo(f"[OK] restored -> {src}")
        except Exception as e:
            click.secho(f"[FAIL] {src}: {e}", fg="red")
```

### ⚡ [Zeus] `doxoade/commands/venvkeeper_systems/utils.py`
- **Complexity:** 33 | **Status:** stable
- **Functions:** log, _build_log_query, _render_log_entry, show_trace, mk, create_pipeline, _display_log_entry, _find_latest_trace_file, setup_regression, setup_health_cmd, _get_github_repo_info, _analyze_traceback

```python
import os
import sys
import re
import json
import textwrap
import doxoade.tools.aegis.nexus_db as sqlite3  
import click
from pathlib import Path
from datetime import datetime
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.display import _print_finding_details
from doxoade.tools.analysis import _get_code_snippet
from doxoade.tools.git import _run_git_command
from ..database import get_db_connection
from doxoade.tools.filesystem import _find_project_root
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
__version__ = '34.0 Alfa'
@click.command('log')
@click.option('-n', '--lines', 'limit', default=10, help='Limite de findings.')
@click.option('-s', '--snippets', is_flag=True, help='Exibe código.')
def log(lmt, snippets):
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT f.*, e.command, e.project_path, e.timestamp FROM findings f JOIN events e ON f.event_id = e.id ORDER BY e.timestamp DESC LIMIT ?', (lmt,))
        findings = cursor.fetchall()
        if not findings:
            click.echo('[-] Nenhum registro encontrado.')
            return
        for row in reversed(findings):
            f_dict = dict(row)
            f_dict['details'] = f"CMD: {f_dict.get('command')} | Data: {f_dict.get('timestamp')}"
            if snippets and f_dict.get('file') and f_dict.get('line'):
                full_p = os.path.join(f_dict.get('project_path', ''), f_dict['file'])
                if os.path.exists(full_p):
                    f_dict['snippet'] = _get_code_snippet(full_p, f_dict['line'])
            _print_finding_details(f_dict)
            print()
    finally:
        conn.close()
def _build_log_query(search_term, command, fl, category, severity, after, before, lmt):
    base = 'SELECT f.*, e.command, e.project_path, e.timestamp FROM findings f JOIN events e ON f.event_id = e.id'
    clauses, params = ([], [])
    if search_term:
        clauses.append('f.message LIKE ?')
        params.append(f'%{search_term}%')
    if command:
        clauses.append('e.command LIKE ?')
        params.append(f'%{command}%')
    if fl:
        clauses.append('f.file LIKE ?')
        params.append(f"%{file.replace('\\', '/')}%")
    if category:
        clauses.append('f.category = ?')
        params.append(category.upper())
    if severity:
        clauses.append('f.severity = ?')
        params.append(severity.upper())
    if after:
        clauses.append('e.timestamp >= ?')
        params.append(after)
    if before:
        clauses.append('e.timestamp <= ?')
        params.append(f'{before} 23:59:59')
    qry = base + (' WHERE ' + ' AND '.join(clauses) if clauses else '')
    qry += ' ORDER BY e.timestamp DESC LIMIT ?'
    params.append(lmt)
    return (qry, params)
def _render_log_entry(f_dict, show_snippets):
    f_dict['details'] = f"CMD: {f_dict.get('command')} | Data: {f_dict.get('timestamp')}"
    if show_snippets and f_dict.get('file') and f_dict.get('line'):
        full_p = os.path.join(f_dict.get('project_path', ''), f_dict['file'])
        if os.path.exists(full_p):
            f_dict['snippet'] = _get_code_snippet(full_p, f_dict['line'])
    _print_finding_details(f_dict)
    print()
@click.command('show-trace')
@click.pass_context
@click.argument('filepath', type=click.Path(exists=True, dir_okay=False), required=False)
def show_trace(ctx, filepath):
    target_file = filepath
    if not target_file:
        click.echo(Fore.CYAN + 'Nenhum arquivo especificado. Procurando pelo trace mais recente...')
        target_file = _find_latest_trace_file()
        if not target_file:
            click.echo(Fore.RED + "Nenhum arquivo de trace ('doxoade_trace_*.jsonl') encontrado no diretório atual.")
            return
        click.echo(Fore.GREEN + f"Encontrado: '{target_file}'")
    click.echo(Fore.CYAN + Style.BRIGHT + f"\n--- [TRACE REPLAY] Exibindo sessão de '{target_file}' ---")
    try:
        with open(target_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        if not lines:
            click.echo(Fore.YELLOW + 'O arquivo de trace está vazio.')
            return
        first_ts = json.loads(lines[0]).get('ts', 0)
        for ln in lines:
            try:
                ent = json.loads(ln)
                ts = entry.get('ts', 0)
                stream = entry.get('stream', 'unknown')
                dat = entry.get('data', '').rstrip('\n')
                relative_time = ts - first_ts
                clr = Fore.YELLOW
                if stream == 'stdout':
                    clr = Fore.GREEN
                elif stream == 'stderr':
                    clr = Fore.RED
                click.echo(clr + f'[{relative_time:8.3f}s] [{stream.upper():<6}] ' + Style.RESET_ALL + dat)
            except (json.JSONDecodeError, KeyError):
                click.echo(Fore.RED + f'[ERRO] Linha malformada no arquivo de trace: {line.strip()}')
                continue
    except Exception as e:
        click.echo(Fore.RED + f'Falha ao processar o arquivo de trace: {e}')
    pass
@click.command('mk')
@click.argument('items', nargs=-1)
@click.option('--path', '-p', 'base_path', default='.', type=click.Path(exists=True))
@click.option('--architecture', '-a', type=click.Path(exists=True))
@click.option('--tree', '-t', is_flag=True)
def mk(base_path, items, architecture, tr):
    from .mk_systems.mk_commands import execute_mk_logic
    execute_mk_logic(base_path, items, architecture, tr)
@click.command('create-pipeline')
@click.pass_context
@click.argument('filename')
@click.argument('commands', nargs=-1, required=True)
def create_pipeline(ctx, filename, commands):
    click.echo(Fore.CYAN + f'--- [CREATE-PIPELINE] Criando arquivo de pipeline: {filename} ---')
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"# Pipeline gerado pelo doxoade em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            for command in commands:
                f.write(f'{command}\n')
        click.echo(Fore.GREEN + f"[OK] Pipeline '{filename}' criado com sucesso com {len(commands)} passo(s).")
        click.echo(Fore.YELLOW + f'Agora você pode executá-lo com: doxoade auto --file {filename}')
    except IOError as e:
        click.echo(Fore.RED + f"[ERRO] Não foi possível escrever no arquivo '{filename}': {e}")
        sys.exit(1)
    pass
def _display_log_entry(cursor, event, index, tot, show_snippets=False):
    ts_local = event['timestamp']
    hdr = f'--- Entrada de Log #{index}/{total} ({ts_local}) ---'
    click.echo(Fore.CYAN + Style.BRIGHT + hdr)
    click.echo(Fore.WHITE + f"Comando: {event['command']} (Doxoade v{event['doxoade_version']})")
    click.echo(Fore.WHITE + f"Projeto: {event['project_path']}")
    click.echo(Fore.WHITE + Style.DIM + f"Tempo: {event['execution_time_ms']:.2f}ms")
    cursor.execute('SELECT * FROM findings WHERE event_id = ?', (event['id'],))
    findings = cursor.fetchall()
    if not findings:
        click.echo(Fore.GREEN + 'Resultado: Nenhum problema encontrado nesta execução.')
    else:
        summary_text = f'Resultado: {len(findings)} problema(s) encontrado(s).'
        click.echo(Fore.YELLOW + summary_text)
        click.echo(Fore.WHITE + 'Detalhes dos Problemas:')
        for finding in findings:
            finding_dict = dict(finding)
            if show_snippets and finding_dict.get('file') and finding_dict.get('line'):
                project_path = event['project_path']
                full_file_path = os.path.join(project_path, finding_dict['file'])
                if os.path.exists(full_file_path):
                    snippet = _get_code_snippet(full_file_path, finding_dict['line'])
                    if snippet:
                        finding_dict['snippet'] = snippet
            _print_finding_details(finding_dict)
    click.echo('')
    pass
def _find_latest_trace_file():
    try:
        trace_dir = Path.home() / '.doxoade' / 'traces'
        if not trace_dir.exists():
            return None
        trace_files = list(trace_dir.glob('trace_*.jsonl'))
        if not trace_files:
            return None
        latest_file = max(trace_files, key=lambda p: p.stat().st_mtime)
        return str(latest_file)
    except Exception:
        return None
    pass
@click.command('setup-regression')
def setup_regression():
    click.echo(Fore.CYAN + '--- [SETUP-REGRESSION] Configurando o ambiente do Projeto Cânone ---')
    base_dir = 'regression_tests'
    fixtures_dir = os.path.join(base_dir, 'fixtures')
    canon_dir = os.path.join(base_dir, 'canon')
    patient_zero_project = os.path.join(fixtures_dir, 'project_syntax_error')
    patient_zero_code = 'def func():\\n    pass # Erro de indentacao'
    canon_toml_content = textwrap.dedent('\n        # Define os casos de teste para o sistema de regressão.\n        [[test_case]]\n        id = "check_finds_syntax_error"\n        command = "doxoade check ."\n        project = "project_syntax_error"\n    ')
    try:
        os.makedirs(patient_zero_project, exist_ok=True)
        os.makedirs(canon_dir, exist_ok=True)
        with open(os.path.join(patient_zero_project, 'main.py'), 'w', encoding='utf-8') as f:
            f.write(patient_zero_code)
        with open(os.path.join(base_dir, 'canon.toml'), 'w', encoding='utf-8') as f:
            f.write(canon_toml_content)
        click.echo(Fore.GREEN + '   > [OK] Estrutura de regressão simplificada criada com sucesso.')
    except OSError as e:
        click.echo(Fore.RED + f'\\n[ERRO] Falha ao criar a estrutura de diretórios: {e}')
        sys.exit(1)
@click.command('setup-health')
@click.argument('path', default='.')
@click.pass_context
def setup_health_cmd(ctx, pth):
    rt = _find_project_root(os.path.abspath(pth))
    click.echo(Fore.CYAN + f"--- [SETUP-HEALTH] Configurando '{os.path.basename(root)}' ---")
    with ExecutionLogger('setup-health', rt, ctx.params) as _:
        venv_pth = os.path.join(rt, 'venv')
        if not os.path.exists(venv_pth):
            click.echo(Fore.YELLOW + '   > Criando venv...')
            import subprocess
            subprocess.run([sys.executable, '-m', 'venv', venv_pth], check=True, capture_output=True)
        pyproject_path = os.path.join(rt, 'pyproject.toml')
        if not os.path.exists(pyproject_path):
            with open(pyproject_path, 'w', encoding='utf-8') as f:
                f.write('[tool.doxoade]\nignore = ["venv/", ".git/", "__pycache__/"]\nsource_dir = "."\n')
        click.secho('✅ Estado de Ouro configurado.', fg='green', bold=True)
def _get_github_repo_info():
    try:
        url = _run_git_command(['remote', 'get-url', 'origin'], capture_output=True)
        if not url:
            return 'unknown/unknown'
        match = re.search('github\\.com[:/]([\\w-]+)/([\\w-]+)', url)
        if match:
            return f'{match.group(1)}/{match.group(2)}'
    except Exception as e:
        import sys, os
        _, exc_obj, exc_tb = sys.exc_info()
        f_name = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        print(f'\x1b[1;34m[ FORENSIC ]\x1b[0m \x1b[1mFile: {f_name} | L: {line_n} | Func: _get_github_repo_info\x1b[0m')
        print(f'\x1b[31m  ■ Type: {type(e).__name__} | Value: {e}\x1b[0m')
    return 'unknown/unknown'
def _analyze_traceback(stderr_output):
    diagnostics = {'ModuleNotFoundError': 'Erro de importação. Lib não instalada no venv.', 'AttributeError': 'Erro de atributo. Cheque digitação ou versão da API.', 'FileNotFoundError': 'Arquivo não encontrado. Verifique caminhos e escapes.'}
    click.echo(Fore.YELLOW + '\n--- [DIAGNÓSTICO] ---')
    for key, message in diagnostics.items():
        if key in stderr_output:
            click.echo(Fore.CYAN + f'[PADRÃO DETECTADO] {message}')
            return
    click.echo(Fore.CYAN + 'Analise o traceback acima para detalhes.')
```

### ⚡ [Zeus] `doxoade/commands/venvkeeper_systems/venvkeeper.py`
- **Complexity:** 148 | **Status:** stable
- **Functions:** now_iso, manifest_key, is_venv, is_link_like, current_runtime_venv, is_active_venv, fmt_size, _is_relative_to, _remove_existing_path, ensure_base, save_manifest, load_manifest, make_link, remove_link, protect_from_sync, scan_venvs, unique_storage_name, record_item, move_venv, return_venv, show_status, batch_move_venvs, batch_return_venvs, _dir_size, _collect_dump_targets, _resolve_real_paths, _execute_dump, dump_venv, batch_dump_venvs, _get_site_packages_path, _scan_project_imports, _analyze_libs, _optimize_conf, _optimize_update, _optimize_clean_lib, _optimize_alloc, _batch_optimize_alloc, optimize_venv, venvkeeper
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
from __future__ import annotations
import ast
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
import click
BASE = Path.home() / ".doxoade" / "venvkeeper"
MANIFEST = BASE / "manifest.json"
SUPPORTED_NAMES = {"venv", ".venv", "env"}
DUMP_DIR_NAMES: set[str] = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".cache",
    "htmlcov",
    "tmp",
    "temp",
}
DUMP_FILE_SUFFIXES: set[str] = {".pyc", ".pyo", ".log", ".tmp"}
def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
def manifest_key(pth: Path) -> str:
    return str(path.absolute())
def is_venv(pth: Path) -> bool:
    return (pth / "pyvenv.cfg").exists()
def is_link_like(pth: Path) -> bool:
    try:
        return path.is_symlink() or path.is_junction()
    except AttributeError:
        return path.is_symlink()
def current_runtime_venv() -> Path | None:
    act = os.environ.get("VIRTUAL_ENV")
    if act:
        try:
            return Path(act).resolve()
        except Exception:
            return Path(act).absolute()
    if sys.prefix != sys.base_prefix:
        try:
            return Path(sys.prefix).resolve()
        except Exception:
            return Path(sys.prefix).absolute()
    return None
def is_active_venv(src: Path) -> bool:
    act = current_runtime_venv()
    return act is not None and act == src.resolve()
def fmt_size(n_bytes: int) -> str:
    val = float(n_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if val < 1024:
            return f"{value:.1f} {unit}"
        val /= 1024
    return f"{value:.1f} TB"
def _is_relative_to(chd: Path, par: Path) -> bool:
    chd = child.resolve()
    par = parent.resolve()
    try:
        return child.is_relative_to(par)
    except AttributeError:
        try:
            child.relative_to(par)
            return True
        except ValueError:
            return False
def _remove_existing_path(pth: Path) -> None:
    if not path.exists():
        return
    if is_link_like(pth):
        remove_link(pth)
        return
    if path.is_dir():
        shutil.rmtree(pth)
    else:
        path.unlink()
def ensure_base() -> None:
    BASE.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        subprocess.run(
            ["attrib", "+S", str(BASE)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
def save_manifest(dat: dict) -> None:
    ensure_base()
    MANIFEST.write_text(
        json.dumps(dat, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
def load_manifest() -> dict:
    if not MANIFEST.exists():
        return {"items": {}}
    raw = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if "items" in raw:
        if isinstance(raw["items"], dict):
            return raw
        return {"items": {}}
    items: dict = {}
    for k, v in raw.items():
        if isinstance(v, str):
            items[k] = {"stored": v}
        elif isinstance(v, dict):
            items[k] = v
    migrated = {"items": items}
    save_manifest(migrated)
    return migrated
def make_link(src: Path, dst: Path) -> None:
    if os.name == "nt":
        res = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(src), str(dst)],
            capture_output=True,
            txt=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"Falha ao criar junction:\n{result.stderr.strip()}")
        subprocess.run(
            ["attrib", "+S", str(src)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        os.symlink(dst, src, target_is_directory=True)
def remove_link(pth: Path) -> None:
    if os.name == "nt":
        subprocess.run(
            ["attrib", "-S", str(pth)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            ["cmd", "/c", "rmdir", str(pth)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        path.unlink()
def protect_from_sync(pth: Path) -> None:
    subprocess.run(
        ["attrib", "+S", str(pth)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
def scan_venvs(rt: Path) -> list[Path]:
    rt = root.absolute()
    found: list[Path] = []
    seen: set[str] = set()
    for cur, dirs, files in os.walk(rt):
        current_path = Path(cur)
        if current_path == BASE or BASE in current_path.parents:
            dirs[:] = []
            continue
        if "pyvenv.cfg" in files and current_path.name in SUPPORTED_NAMES:
            key = str(current_path.absolute())
            if key not in seen:
                found.append(current_path)
                seen.add(key)
        dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", "node_modules"}]
    return found
def unique_storage_name(src: Path) -> str:
    digest = hashlib.sha1(manifest_key(src).encode()).hexdigest()[:12]
    return f"{src.name}_{digest}"
def record_item(src: Path, dst: Path) -> dict:
    return {
        "source": str(src),
        "stored": str(dst),
        "source_name": src.name,
        "created_at": now_iso(),
        "state": "moved",
    }
def move_venv(src: Path, force: bool = False) -> None:
    src = src.absolute()
    if not src.exists():
        raise RuntimeError(f"Venv não existe: {src}")
    if not is_venv(src):
        raise RuntimeError(f"Não é um venv válido: {src}")
    if is_link_like(src):
        raise RuntimeError(f"Já está relocado por link/junction: {src}")
    if is_active_venv(src):
        click.echo("[WARN] Venv ativo detectado")
        if not force:
            click.echo("Sugestão: execute 'deactivate' ou use --force")
            raise RuntimeError("Abortado por segurança")
    ensure_base()
    dat = load_manifest()
    items = dat["items"]
    key = manifest_key(src)
    if key in items and not force:
        raise RuntimeError("Já está registrado no manifest")
    dst = BASE / unique_storage_name(src)
    if dst.exists():
        raise RuntimeError(f"Destino já existe: {dst}")
    shutil.move(str(src), str(dst))
    if not (dst / "pyvenv.cfg").exists():
        raise RuntimeError("Falha ao mover venv: destino inválido")
    try:
        make_link(src, dst)
    except Exception:
        shutil.move(str(dst), str(src))
        raise
    items[key] = record_item(src, dst)
    save_manifest(dat)
    click.echo(f"[OK] moved -> {dst}")
    click.echo(f"[LINK] {src} -> {dst}")
def return_venv(src: Path, force: bool = False) -> None:
    src = src.absolute()
    dat = load_manifest()
    items = data.get("items", {})
    key = manifest_key(src)
    if key not in items:
        raise RuntimeError("Não registrado")
    ent = items[key]
    stored = Path(ent if isinstance(ent, str) else ent["stored"])
    if not stored.exists():
        raise RuntimeError(f"Destino perdido: {stored}")
    if src.exists():
        if is_link_like(src):
            remove_link(src)
        elif force:
            _remove_existing_path(src)
        else:
            raise RuntimeError(f"O caminho de origem já existe e não é link: {src}")
    shutil.move(str(stored), str(src))
    del items[key]
    save_manifest(dat)
    click.echo(f"[OK] restored -> {src}")
def show_status(rt: Path | None = None) -> None:
    dat = load_manifest()
    items = dat["items"]
    if rt is not None:
        rt = root.absolute()
        filtered = {
            k: v for k, v in items.items()
            if _is_relative_to(Path(v["source"]).absolute(), rt)
        }
    else:
        filtered = items
    if not filtered:
        msg = "[STATUS] Nenhum venv registrado." if not rt else "[STATUS] Nada encontrado para o filtro informado."
        click.echo(msg)
        return
    for src, inf in filtered.items():
        click.echo(f"- {src}")
        click.echo(f"  stored: {info['stored']}")
        click.echo(f"  state : {info.get('state', 'unknown')}")
        click.echo(f"  at    : {info.get('created_at', '-')}")
def batch_move_venvs(rt: Path, force: bool = False, dry_run: bool = False) -> None:
    venvs = scan_venvs(root.absolute())
    if not venvs:
        click.echo("[BATCH] Nenhum venv encontrado.")
        return
    if dry_run:
        click.echo(f"[DRY-RUN] {len(venvs)} venv(s) seriam movidos:")
        for v in venvs:
            click.echo(f"  {v}")
        return
    for v in venvs:
        try:
            move_venv(v, force=force)
        except Exception as e:
            click.secho(f"[FAIL] {v}: {e}", fg="red")
def batch_return_venvs(rt: Path, force: bool = False) -> None:
    rt = root.absolute()
    dat = load_manifest()
    items = dat["items"]
    targets = [
        (key, Path(inf["source"]).absolute(), Path(inf["stored"]))
        for key, inf in items.items()
        if _is_relative_to(Path(inf["source"]).absolute(), rt)
    ]
    if not targets:
        click.echo("[BATCH] Nada para restaurar.")
        return
    for key, src, stored in targets:
        try:
            if not stored.exists():
                raise RuntimeError(f"Destino perdido: {stored}")
            if src.exists():
                if is_link_like(src):
                    remove_link(src)
                elif force:
                    _remove_existing_path(src)
                else:
                    raise RuntimeError(f"Origem já existe e não é link: {src}")
            shutil.move(str(stored), str(src))
            del items[key]
            save_manifest(dat)
            click.echo(f"[OK] restored -> {src}")
        except Exception as e:
            click.secho(f"[FAIL] {src}: {e}", fg="red")
def _dir_size(pth: Path) -> int:
    tot = 0
    try:
        for ent in path.rglob("*"):
            try:
                if not entry.is_symlink() and entry.is_file():
                    tot += entry.stat().st_size
            except OSError:
                pass
    except OSError:
        pass
    return tot
def _collect_dump_targets(
    venv_pth: Path,
) -> tuple[list[tuple[Path, int]], list[tuple[Path, int]]]:
    dirs_targets: list[tuple[Path, int]] = []
    files_targets: list[tuple[Path, int]] = []
    for cur, dirs, files in os.walk(venv_pth):
        current_path = Path(cur)
        residual = [d for d in dirs if d in DUMP_DIR_NAMES]
        dirs[:] = [d for d in dirs if d not in DUMP_DIR_NAMES]
        for d in residual:
            dp = current_path / d
            dirs_targets.append((dp, _dir_size(dp)))
        for f in files:
            fp = current_path / f
            if fp.suffix in DUMP_FILE_SUFFIXES:
                try:
                    sz = fp.stat().st_size
                except OSError:
                    sz = 0
                files_targets.append((fp, sz))
    return dirs_targets, files_targets
def _resolve_real_paths(src: Path) -> list[Path]:
    src = src.absolute()
    items = load_manifest()["items"]
    key = manifest_key(src)
    if key in items:
        stored = Path(items[key]["stored"])
        if not stored.exists():
            raise RuntimeError(f"Armazenamento não encontrado: {stored}")
        return [stored]
    if is_venv(src):
        return [src]
    if src.is_dir():
        venvs = scan_venvs(src)
        if not venvs:
            raise RuntimeError(f"Nenhum venv encontrado em: {src}")
        resolved: list[Path] = []
        for venv in venvs:
            vkey = manifest_key(venv)
            if vkey in items:
                stored = Path(items[vkey]["stored"])
                if stored.exists():
                    resolved.append(stored)
                else:
                    click.secho(f"[SKIP] {venv}: armazenamento perdido", fg="yellow")
            else:
                resolved.append(venv)
        return resolved
    raise RuntimeError(f"Caminho inválido (não é venv nem diretório): {src}")
def _execute_dump(real_path: Path, lbl: str, dry_run: bool) -> int:
    dirs_targets, files_targets = _collect_dump_targets(real_path)
    total_bytes = sum(s for _, s in dirs_targets) + sum(s for _, s in files_targets)
    if not dirs_targets and not files_targets:
        click.echo(f"[DUMP] {label} — nenhum resíduo encontrado.")
        return 0
    if dry_run:
        click.echo(f"[DRY-RUN] {label}")
        click.echo(
            f"  {len(dirs_targets)} dir(s), {len(files_targets)} arquivo(s)"
            f" — {fmt_size(total_bytes)} a liberar"
        )
        for dp, sz in dirs_targets:
            click.echo(f"  [DIR ] {dp}  ({fmt_size(sz)})")
        for fp, sz in files_targets:
            click.echo(f"  [FILE] {fp}  ({fmt_size(sz)})")
        return total_bytes
    rd = rf = errs = 0
    for dp, _ in dirs_targets:
        try:
            shutil.rmtree(dp)
            rd += 1
        except Exception as e:
            click.secho(f"  [FAIL] {dp}: {e}", fg="red")
            errs += 1
    for fp, _ in files_targets:
        try:
            fp.unlink()
            rf += 1
        except Exception as e:
            click.secho(f"  [FAIL] {fp}: {e}", fg="red")
            errs += 1
    click.echo(f"[DUMP] {label}")
    click.echo(f"  dirs     : {rd}/{len(dirs_targets)}")
    click.echo(f"  arquivos : {rf}/{len(files_targets)}")
    click.echo(f"  liberado : {fmt_size(total_bytes)}")
    if errs:
        click.secho(f"  erros    : {errs}", fg="yellow")
    return total_bytes
def dump_venv(src: Path, dry_run: bool = False) -> None:
    src = src.absolute()
    real_paths = _resolve_real_paths(src)
    tot = 0
    for real in real_paths:
        lbl = str(src) if real == src else f"{src}  (real: {real})"
        tot += _execute_dump(real, lbl, dry_run)
    if len(real_paths) > 1:
        prefix = "[DRY-RUN] " if dry_run else ""
        click.echo(f"\n{prefix}Total: {fmt_size(total)} em {len(real_paths)} venv(s)")
def batch_dump_venvs(rt: Path | None, dry_run: bool = False) -> None:
    dat = load_manifest()
    items = dat["items"]
    if not items:
        click.echo("[BATCH-DUMP] Nenhum venv registrado.")
        return
    targets = (
        {
            k: v for k, v in items.items()
            if _is_relative_to(Path(v["source"]).absolute(), root.absolute())
        }
        if rt else items
    )
    if not targets:
        click.echo("[BATCH-DUMP] Nenhum venv encontrado para o filtro informado.")
        return
    total_freed = processed = failures = 0
    for inf in targets.values():
        stored = Path(inf["stored"])
        if not stored.exists():
            click.secho(f"[SKIP] {info['source']}: armazenamento não encontrado", fg="yellow")
            failures += 1
            continue
        total_freed += _execute_dump(stored, inf["source"], dry_run)
        processed += 1
    prefix = "[DRY-RUN] " if dry_run else ""
    click.echo(f"\n{prefix}[BATCH-DUMP] {processed} venv(s) — {fmt_size(total_freed)} liberados")
    if failures:
        click.secho(f"             {failures} falha(s)", fg="yellow")
def _get_site_packages_path(venv_pth: Path) -> Path | None:
    if os.name == "nt":
        sp = venv_pth / "Lib" / "site-packages"
    else:
        lib_dir = venv_pth / "lib"
        if not lib_dir.exists():
            return None
        subdirs = [d for d in lib_dir.iterdir() if d.is_dir() and d.name.startswith("python")]
        if not subdirs:
            return None
        sp = subdirs[0] / "site-packages"
    return sp if sp.exists() else None
def _scan_project_imports(prj_rt: Path) -> set[str]:
    imported_modules = set()
    ignore_dirs = {".git", "__pycache__", "node_modules", "tmp", "temp"}
    for rt, dirs, files in os.walk(prj_rt):
        current_path = Path(rt)
        if is_venv(current_path) or current_path.name in ignore_dirs:
            dirs[:] = []
            continue
        for f in files:
            if f.endswith(".py"):
                fl_pth = current_path / f
                try:
                    tr = ast.parse(file_path.read_text(encoding="utf-8"))
                    for nd in ast.walk(tr):
                        if isinstance(nd, ast.Import):
                            for alias in node.names:
                                imported_modules.add(alias.name.split(".")[0].lower())
                        elif isinstance(nd, ast.ImportFrom) and node.module:
                            imported_modules.add(node.module.split(".")[0].lower())
                except Exception:
                    pass
    return imported_modules
def _analyze_libs(venv_pth: Path) -> dict:
    sp = _get_site_packages_path(venv_pth)
    if not sp:
        click.secho(f"  [WARN] Pasta site-packages não encontrada em {venv_path}", fg="yellow")
        return {}
    lib_sizes: dict[str, int] = {}
    for itm in sp.iterdir():
        if item.name in DUMP_DIR_NAMES or item.name.startswith("_"):
            continue
        base_name = item.name.split("-")[0].split(".")[0].lower()
        size = _dir_size(itm) if item.is_dir() else (item.stat().st_size if item.is_file() else 0)
        lib_sizes[base_name] = lib_sizes.get(base_name, 0) + size
    sorted_libs = dict(sorted(lib_sizes.items(), key=lambda x: x[1], reverse=True))
    click.secho("\n>> Análise de Bibliotecas (Top 15 maiores)", fg="cyan", bold=True)
    click.secho(f"{'BIBLIOTECA':<30} | {'TAMANHO':<15}", fg="magenta")
    click.echo("-" * 48)
    cnt = 0
    total_size = 0
    for nm, size in sorted_libs.items():
        total_size += size
        if cnt < 15:
            click.echo(f"{name:<30} | {fmt_size(size):<15}")
        cnt += 1
    click.echo("-" * 48)
    click.echo(f"Total na site-packages: {fmt_size(total_size)} em {len(sorted_libs)} pacotes primários.\n")
    return sorted_libs
def _optimize_conf(venv_pth: Path, dry_run: bool) -> None:
    cfg_file = venv_pth / "pyvenv.cfg"
    if not cfg_file.exists():
        click.secho("  [SKIP] pyvenv.cfg não encontrado.", fg="yellow")
        return
    lines = cfg_file.read_text(encoding="utf-8").splitlines()
    modified = False
    new_lines = []
    for ln in lines:
        if line.startswith("home = "):
            current_home = line.split("=", 1)[1].strip()
            if not Path(current_home).exists():
                new_home = sys.base_prefix
                if dry_run:
                    click.secho(
                        f"  [DRY-RUN] pyvenv.cfg quebrado! 'home' mudaria de {current_home} -> {new_home}",
                        fg="yellow",
                    )
                else:
                    ln = f"home = {new_home}"
                    modified = True
                    click.secho(f"  [FIX] pyvenv.cfg corrigido: apontando para {new_home}", fg="green")
        new_lines.append(ln)
    if modified and not dry_run:
        cfg_file.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    elif not modified and not dry_run:
        click.echo("  [OK] pyvenv.cfg está saudável.")
def _optimize_update(venv_pth: Path, py_exe: Path, dry_run: bool) -> None:
    click.echo("  [1/2] Verificando pacotes desatualizados...")
    try:
        res = subprocess.run(
            [str(py_exe), "-m", "pip", "list", "--outdated", "--format=json"],
            capture_output=True,
            txt=True,
        )
        if result.returncode != 0:
            click.secho(f"  [WARN] pip list --outdated falhou:\n{result.stderr.strip()}", fg="yellow")
            return
        outdated_raw = json.loads(result.stdout or "[]")
        outdated = [pkg["name"] for pkg in outdated_raw if "name" in pkg]
    except Exception as e:
        click.secho(f"  [ERRO] Falha ao consultar pacotes desatualizados: {e}", fg="red")
        return
    if not outdated:
        click.secho("  [OK] Nenhum pacote desatualizado detectado.", fg="green")
        return
    safe_core = {"pip", "setuptools", "wheel"}
    candidates = [pkg for pkg in outdated if pkg.lower() not in safe_core]
    click.secho(f"  [INFO] {len(outdated)} pacote(s) desatualizado(s) detectado(s).", fg="cyan")
    if candidates:
        click.echo("    candidatos: " + ", ".join(candidates))
    else:
        click.echo("    apenas pacotes de base (pip/setuptools/wheel).")
    if dry_run:
        click.secho("  [DRY-RUN] Nenhum pacote foi atualizado.", fg="yellow")
        return
    if not click.confirm("  [?] Deseja atualizar os pacotes listados?", default=False):
        click.secho("  [SKIP] Atualização cancelada pelo usuário.", fg="magenta")
        return
    if candidates:
        cmd = [str(py_exe), "-m", "pip", "install", "-U"] + candidates
        res = subprocess.run(cmd, capture_output=True, txt=True)
        if result.returncode == 0:
            click.secho("  [OK] Pacotes atualizados.", fg="green")
        else:
            click.secho(f"  [WARN] Falha ao atualizar alguns pacotes:\n{result.stderr.strip()}", fg="yellow")
    else:
        click.secho("  [OK] Nenhum pacote adicional para atualizar.", fg="green")
    core_cmd = [str(py_exe), "-m", "pip", "install", "-U", "pip", "setuptools", "wheel"]
    res = subprocess.run(core_cmd, capture_output=True, txt=True)
    if result.returncode == 0:
        click.secho("  [OK] Ferramentas base atualizadas.", fg="green")
    else:
        click.secho(f"  [WARN] Falha ao atualizar ferramentas base:\n{result.stderr.strip()}", fg="yellow")
def _optimize_clean_lib(venv_pth: Path, py_exe: Path, dry_run: bool) -> None:
    click.echo("  [1/3] Verificando integridade das bibliotecas (pip check)...")
    try:
        res = subprocess.run([str(py_exe), "-m", "pip", "check"], capture_output=True, txt=True)
        if result.returncode == 0:
            click.echo("  [OK] Nenhuma quebra de dependência detectada.")
        else:
            click.secho(f"  [WARN] Conflitos encontrados:\n{result.stdout.strip()}", fg="yellow")
    except Exception as e:
        click.secho(f"  [ERRO] Falha ao rodar pip check: {e}", fg="red")
    click.echo("  [2/3] Purgando cache residual do pip...")
    if not dry_run:
        subprocess.run(
            [str(py_exe), "-m", "pip", "cache", "purge"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    click.echo("  [OK] Cache de instalação avaliado/limpo.")
    click.echo("  [3/3] Caçador de Fantasmas (Cruzamento AST vs Árvore de Dependências)...")
    prj_rt = venv_path.parent
    imported_modules = _scan_project_imports(prj_rt)
    _PROBE_SCRIPT = r"""
import json
from importlib import metadata
results = {"package_deps": {}, "module_map": {}}
try:
    for dist in metadata.distributions():
        pkg_name = dist.metadata['name'].lower().replace('_', '-')
        results["package_deps"][pkg_name] = [
            req.split(';')[0].split(' ')[0].split('=')[0].split('>')[0].split('<')[0].lower().replace('_', '-')
            for req in (dist.requires or []) if 'extra ==' not in req
        ]
        provided = set()
        try:
            top_level = dist.read_text('top_level.txt')
            if top_level:
                provided.update(t.lower().replace('-', '_') for t in top_level.strip().split())
        except Exception:
            pass
        provided.add(pkg_name.replace('-', '_'))
        results["module_map"][pkg_name] = list(provided)
except Exception:
    pass
print(json.dumps(results))
"""
    try:
        res = subprocess.run([str(py_exe), "-c", _PROBE_SCRIPT], capture_output=True, txt=True, check=True)
        probe_results = json.loads(result.stdout)
        module_to_pkg: dict[str, str] = {}
        for pkg, mods in probe_results.get("module_map", {}).items():
            for mod in mods:
                module_to_pkg[mod] = pkg
        root_used_pkgs = {module_to_pkg[mod] for mod in imported_modules if mod in module_to_pkg}
        fully_used = set(root_used_pkgs)
        to_process = list(root_used_pkgs)
        deps_map = probe_results.get("package_deps", {})
        while to_process:
            cur = to_process.pop()
            for dep in deps_map.get(cur, []):
                if dep and dep not in fully_used:
                    fully_used.add(dep)
                    to_process.append(dep)
        all_installed = set(deps_map.keys())
        safelist = {"pip", "setuptools", "wheel", "pytest", "coverage", "black", "bandit", "click", "rich"}
        ghosts = sorted(list(all_installed - fully_used - safelist))
        if not ghosts:
            click.secho("  [OK] Nenhum pacote ocioso/fantasma detectado.", fg="green")
        else:
            click.secho(f"  [ALERTA] {len(ghosts)} pacote(s) órfão(s) detectado(s):", fg="yellow")
            click.echo("    " + ", ".join(ghosts))
            if dry_run:
                click.secho("  [DRY-RUN] Os pacotes acima seriam desinstalados.", fg="yellow")
            else:
                if click.confirm(
                    f"\n  [?] Deseja remover permanentemente estes {len(ghosts)} pacotes para liberar espaço?",
                    default=False,
                ):
                    click.echo("  Iniciando desinstalação segura...")
                    subprocess.run(
                        [str(py_exe), "-m", "pip", "uninstall", "-y"] + ghosts,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    click.secho("  [OK] Fantasmas eliminados com sucesso!", fg="green")
                else:
                    click.secho("  [SKIP] Remoção cancelada pelo usuário.", fg="magenta")
    except Exception as e:
        click.secho(f"  [ERRO] Falha no Caçador de Fantasmas: {e}", fg="red")
def _optimize_alloc(venv_pth: Path, dry_run: bool) -> None:
    scripts_dir = venv_pth / "Scripts" if os.name == "nt" else venv_pth / "bin"
    if not scripts_dir.exists():
        click.secho("  [ERRO] Pasta Scripts/bin não encontrada no Venv.", fg="red")
        return
    num_cores = os.cpu_count() or 4
    alloc_vars_bat = [
        "\n:: [DOXOADE ALLOC OPTIMIZATIONS]",
        "set PYTHONOPTIMIZE=1",
        "set PYTHONTRACEMALLOC=0",
        f"set OMP_NUM_THREADS={num_cores}",
        f"set MKL_NUM_THREADS={num_cores}\n",
    ]
    alloc_vars_ps1 = [
        "\n# [DOXOADE ALLOC OPTIMIZATIONS]",
        "$env:PYTHONOPTIMIZE=1",
        "$env:PYTHONTRACEMALLOC=0",
        f"$env:OMP_NUM_THREADS={num_cores}",
        f"$env:MKL_NUM_THREADS={num_cores}\n",
    ]
    patched = False
    bat_file = scripts_dir / "activate.bat"
    if bat_file.exists():
        cnt = bat_file.read_text(encoding="utf-8")
        if "DOXOADE ALLOC OPTIMIZATIONS" not in cnt:
            if dry_run:
                click.secho(f"  [DRY-RUN] Injetaria otimizações de Alocação no {bat_file.name}", fg="yellow")
            else:
                bat_file.write_text(cnt + "\n".join(alloc_vars_bat), encoding="utf-8")
                patched = True
    ps1_file = scripts_dir / "Activate.ps1"
    if ps1_file.exists():
        cnt = ps1_file.read_text(encoding="utf-8")
        if "DOXOADE ALLOC OPTIMIZATIONS" not in cnt:
            if dry_run:
                click.secho(f"  [DRY-RUN] Injetaria otimizações de Alocação no {ps1_file.name}", fg="yellow")
            else:
                ps1_file.write_text(cnt + "\n".join(alloc_vars_ps1), encoding="utf-8")
                patched = True
    if not dry_run:
        if patched:
            click.secho(
                f"  [OK] Scripts de ativação turbinados com sucesso! ({num_cores} cores alocados)",
                fg="green",
            )
            click.secho("       (Desative e ative o venv novamente para aplicar)", fg="cyan")
        else:
            click.echo("  [OK] O Venv já possui as otimizações de alocação ativas.")
def _batch_optimize_alloc(rt: Path, dry_run: bool) -> None:
    venvs = scan_venvs(root.absolute())
    if not venvs:
        click.echo("[BATCH-ALLOC] Nenhum venv encontrado.")
        return
    for venv in venvs:
        try:
            real_paths = _resolve_real_paths(venv)
            for real in real_paths:
                click.secho(f"\n[BATCH-ALLOC] {real}", fg="cyan", bold=True)
                _optimize_alloc(real, dry_run)
        except Exception as e:
            click.secho(f"[FAIL] {venv}: {e}", fg="red")
def optimize_venv(
    venv_pth: Path,
    clean_lib: bool,
    update: bool,
    conf: bool,
    alloc: bool,
    lib_analyze: bool,
    dry_run: bool,
) -> None:
    venv_pth = venv_path.absolute()
    try:
        real_paths = _resolve_real_paths(venv_pth)
    except Exception as e:
        click.secho(f"[ERRO] {e}", fg="red")
        return
    for real_venv in real_paths:
        click.secho(f"\n[OPTIMIZE] Iniciando em: {real_venv}", fg="cyan", bold=True)
        py_exe = real_venv / "Scripts" / "python.exe" if os.name == "nt" else real_venv / "bin" / "python"
        if lib_analyze:
            _analyze_libs(real_venv)
        if conf:
            click.secho("\n>> Restaurando Configurações (-c / --conf)", fg="magenta")
            _optimize_conf(real_venv, dry_run)
        if clean_lib:
            click.secho("\n>> Limpando Bibliotecas (-cl / --clean-lib)", fg="magenta")
            _optimize_clean_lib(real_venv, py_exe, dry_run)
        if update:
            click.secho("\n>> Atualizando Bibliotecas (-u / --update)", fg="magenta")
            _optimize_update(real_venv, py_exe, dry_run)
        if alloc:
            click.secho("\n>> Alocação de Recursos (-a / --alloc)", fg="magenta")
            _optimize_alloc(real_venv, dry_run)
        click.secho("\n>> Limpeza Final de Resíduos (--dump)", fg="magenta")
        _execute_dump(real_venv, str(real_venv), dry_run)
    click.secho("\n[OPTIMIZE] Orquestração concluída com sucesso!", fg="green", bold=True)
@click.command("venvkeeper")
@click.option("--move", "-m", "move_path", type=click.Path(path_type=Path), help="Mover um venv")
@click.option("--return", "-r", "return_path", type=click.Path(path_type=Path), help="Restaurar um venv")
@click.option("--scan", type=click.Path(path_type=Path), help="Listar venvs em uma árvore")
@click.option("--batch-move", type=click.Path(path_type=Path), help="Mover todos os venvs em uma árvore")
@click.option("--batch-return", type=click.Path(path_type=Path), help="Restaurar todos os venvs sob uma árvore")
@click.option(
    "-d",
    "--dump",
    "dump_path",
    type=click.Path(path_type=Path),
    required=False,
    default=None,
    is_flag=False,
    flag_value=Path("."),
    help="Limpar resíduos (__pycache__, *.pyc, *.log…). Sem argumento usa '.'",
)
@click.option(
    "-bd",
    "--batch-dump",
    "batch_dump_root",
    type=click.Path(path_type=Path),
    default=None,
    is_flag=False,
    flag_value=Path("."),
    help="Limpar resíduos de todos os venvs na árvore atual.",
)
@click.option(
    "--optimize",
    "-o",
    "optimize_path",
    type=click.Path(path_type=Path),
    required=False,
    default=None,
    is_flag=False,
    flag_value=Path("."),
    help="Otimizar o venv (-cl, -u, -c, -a, -d)",
)
@click.option("--clean-lib", "-cl", is_flag=True, help="Remover pacotes excessivos não usados")
@click.option("--update", "-u", is_flag=True, help="Atualizar libs compatíveis")
@click.option("--conf", "-c", is_flag=True, help="Corrigir configurações de ambiente")
@click.option("--alloc", "-a", is_flag=True, help="Ajustar alocação de memória")
@click.option(
    "--batch-alloc",
    "-ba",
    "batch_alloc_root",
    type=click.Path(path_type=Path),
    default=None,
    is_flag=False,
    flag_value=Path("."),
    help="Ajustar alocação de memória em lote",
)
@click.option("--status", is_flag=True, help="Exibir manifest")
@click.option("--force", is_flag=True, help="Forçar operação mesmo com conflito")
@click.option("--dry-run", is_flag=True, help="Simular sem executar")
@click.option("--lib-analyze", "-la", is_flag=True, help="Analisar tamanho e uso das bibliotecas instaladas")
def venvkeeper(
    move_path,
    return_path,
    scan,
    batch_move,
    batch_return,
    dump_path,
    batch_dump_root,
    optimize_path,
    clean_lib,
    update,
    conf,
    alloc,
    batch_alloc_root,
    lib_analyze,
    sts,
    force,
    dry_run,
):
    if sts:
        show_status()
        return
    if scan is not None:
        found = scan_venvs(scan)
        if not found:
            click.echo("[SCAN] Nenhum venv encontrado.")
        else:
            for p in found:
                click.echo(str(p))
        return
    if batch_move is not None:
        batch_move_venvs(batch_move, force=force, dry_run=dry_run)
        return
    if batch_return is not None:
        batch_return_venvs(batch_return, force=force)
        return
    if dump_path is not None:
        try:
            dump_venv(Path(str(dump_path)), dry_run=dry_run)
        except Exception as e:
            click.secho(f"[ERRO] {e}", fg="red")
        return
    if batch_dump_root is not None:
        rt = None if str(batch_dump_root) == "__ALL__" else Path(str(batch_dump_root))
        batch_dump_venvs(rt, dry_run=dry_run)
        return
    if batch_alloc_root is not None:
        rt = Path(str(batch_alloc_root))
        _batch_optimize_alloc(rt, dry_run=dry_run)
        return
    if optimize_path is not None:
        if not any([clean_lib, update, conf, alloc, lib_analyze]):
            clean_lib = update = conf = lib_analyze = True
        tgt = Path(str(optimize_path))
        optimize_venv(tgt, clean_lib, update, conf, alloc, lib_analyze, dry_run)
        return
    if move_path is not None:
        try:
            move_venv(move_path, force=force)
        except Exception as e:
            click.secho(f"[ERRO] {e}", fg="red")
        return
    if return_path is not None:
        try:
            return_venv(return_path, force=force)
        except Exception as e:
            click.secho(f"[ERRO] {e}", fg="red")
        return
    raise click.UsageError(
        "Use --move, --return, --scan, --batch-move, --batch-return, "
        "--dump, --batch-dump, --optimize, --batch-alloc ou --status"
    )
if __name__ == "__main__":
    venvkeeper()
```
