# -*- coding: utf-8 -*-
# doxoade/commands/lite_xl_systems/cmd_lite_xl.py
""" CLI para Orquestração, Diagnóstico, Profiler e Gestão do Lite XL (Doxly). """
import os
import re
import sys
import time
import json
import shutil
import subprocess
import threading
from datetime import datetime, timedelta
from pathlib import Path
import click

from .lite_xl_paths import LiteXLPaths
from .chaos_canary_probe import run_canary_probe
from .chaos_deep_runner import DeepChaosRunner
from .chaos_payload import MEGA_CHAOS_PAYLOAD
from .chaos_sandbox_runner import ChaosSandboxRunner
from .cmd_typhon_deploy import deploy_group
from .engine_lite_xl import LiteXLEngine
from .keymap_radar import KeymapRadar, QWERTY_BASE_KEYS
from .typhon_doxly.cmd_typhon_doxly import typhon_doxly_group

from doxoade.tools.doxcolors import Fore, Style, Back
from doxoade.tools.lua_systems.chaos_validator import ChaosValidator
from doxoade.tools.lua_systems.profiler import ProfilerEngine

@click.group("lite-xl", help="⚡ Gestão, diagnóstico e automação do Lite XL.")
def lite_xl_group():
    """Grupo de comandos do ecossistema Lite XL."""
    pass

lite_xl_group.add_command(deploy_group)

@lite_xl_group.command(
    "check-templates",
    help=(
        "Audita individualmente cada arquivo de template .lua com snippets"
        " forenses."
    ),
)
@click.option(
    "--fix",
    "-f",
    is_flag=True,
    help="Simula o autorreparo de templates (DRY-RUN por padrão).",
)
@click.option(
    "--apply",
    "-a",
    is_flag=True,
    help="Aplica as correções no disco (sai do modo Dry-Run).",
)
def cmd_check_templates(fix, apply):
    is_fix_active = fix or apply
    is_dry_run = not apply

    t_dir = LiteXLEngine.get_template_dir()
    click.echo(
        f"\n{Fore.CYAN}{Style.BRIGHT}🧩 AUDITORIA DE TEMPLATES MODULARES LITE"
        f" XL{Style.RESET_ALL}"
    )
    click.echo(f"  {Fore.WHITE}Diretório:{Fore.RESET} {t_dir}\n")

    info = LiteXLEngine.lua_runtime_info()
    if info:
        lua_path, lua_version = info
        click.echo(f"  {Fore.GREEN}✔ Cobertura TOTAL:{Fore.RESET} Compilação real ativa ({lua_version}).")
    else:
        click.echo(
            f"  {Fore.YELLOW}⚠ Cobertura PARCIAL:{Fore.RESET} Scanner interno + balanceamento "
            f"(sem runtime Lua externo).\n"
            f"    {Fore.LIGHTBLACK_EX}Dica: Execute 'doxoade lite-xl lua --install' para validação 100% real.{Fore.RESET}"
        )
    click.echo()
    
    # ═══════════════════════════════════════════════════════════
    # 1. AUTO-FIX ENGINE (COM DRY-RUN E SNIPPETS DE DIFF)
    # ═══════════════════════════════════════════════════════════
    if is_fix_active:
        fix_report = LiteXLEngine.fix_templates(dry_run=is_dry_run)

        if fix_report["total_fixes"] > 0:
            if is_dry_run:
                click.echo(
                    f"{Fore.YELLOW}{Style.BRIGHT}🔍 [DRY-RUN] PRÉVIA DE"
                    f" AUTORREPARO ({fix_report['total_fixes']} correções"
                    f" propostas):{Style.RESET_ALL}\n"
                )
            else:
                click.echo(
                    f"{Fore.GREEN}{Style.BRIGHT}✔ [APPLY] AUTORREPARO APLICADO"
                    f" COM SUCESSO ({fix_report['total_fixes']} correções"
                    f" gravadas):{Style.RESET_ALL}\n"
                )

            for item in fix_report["fixed_files"]:
                click.echo(
                    f"  {Fore.CYAN}📄 {item['file']}{Fore.RESET} ({item['fixes']}"
                    " reparos):"
                )
                for diff in item["diffs"]:
                    click.echo(
                        f"    {Fore.WHITE}┌─ [{item['file']}:{diff['line']}]"
                        f" → {diff['type']}{Fore.RESET}"
                    )
                    click.echo(f"    {Fore.RED} - {diff['old']}{Fore.RESET}")
                    click.echo(f"    {Fore.GREEN} + {diff['new']}{Fore.RESET}")
                    click.echo(f"    {Fore.WHITE}└{'─' * 60}{Fore.RESET}")
                click.echo()

            if is_dry_run:
                click.echo(
                    f"{Fore.YELLOW}💡 Nenhuma alteração foi gravada no disco."
                    " Execute com --apply para efetivar:{Fore.RESET}"
                )
                click.echo(
                    f"   {Fore.WHITE}doxoade lite-xl check-templates --fix"
                    f" --apply{Fore.RESET}\n"
                )
        elif fix:
            click.echo(
                f"{Fore.GREEN}✔ Nenhum reparo pendente nos"
                f" templates.{Fore.RESET}\n"
            )

    # ═══════════════════════════════════════════════════════════
    # 2. AUDITORIA E SNIPPETS FORENSES DE CÓDIGO
    # ═══════════════════════════════════════════════════════════
    report = LiteXLEngine.verify_templates()

    # 🐺 FASE 2: SHADOW RUNTIME AUDIT (Headless Mock Engine)
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🐺 AUDITORIA SEMÂNTICA SHADOW (Active Simulator){Style.RESET_ALL}")
    shadow_report = LiteXLEngine.run_shadow_audit()
    if shadow_report.get("status") == "SKIPPED":
        click.echo(f"  {Fore.YELLOW}⚠ Shadow Audit ignorado: {shadow_report.get('reason')}{Fore.RESET}\n")
    else:
        for fname, sdata in shadow_report.get("files", {}).items():
            status_tag = f"{Fore.GREEN}[SHADOW PASS]{Fore.RESET}" if sdata["status"] == "PASS" else f"{Fore.RED}[SHADOW FAIL]{Fore.RESET}"
            time_badge = f"{Fore.LIGHTBLACK_EX}({sdata.get('time_ms', 0):.2f}ms){Fore.RESET}"
            click.echo(f"  {status_tag} {Style.BRIGHT}{fname:<35}{Style.RESET_ALL} {time_badge}")
            if sdata.get("error"):
                click.echo(f"      {Fore.RED}✖ {sdata['error']}{Fore.RESET}")

        cmd_count = shadow_report.get("commands_count", 0)
        cmd_passed = shadow_report.get("commands_passed", 0)
        cmd_crashed = shadow_report.get("commands_crashed", 0)

        if cmd_count > 0:
            status_color = Fore.GREEN if cmd_crashed == 0 else Fore.RED
            click.echo(f"\n  {status_color}✔ Simulação Ativa de Comandos:{Fore.RESET} {cmd_passed}/{cmd_count} executaram com sucesso ({cmd_crashed} falhas).")

        if shadow_report.get("crashed_commands"):
            click.echo(f"  {Fore.RED}✖ Comandos que Falharam na Execução Ativa:{Fore.RESET}")
            for c in shadow_report["crashed_commands"]:
                click.echo(f"      {Fore.RED}• [{c['command']}]: {Fore.YELLOW}{c['error']}{Fore.RESET}")

        if shadow_report.get("prompt_crashes"):
            click.echo(f"  {Fore.RED}✖ Falhas em Callbacks de Prompt (Submit):{Fore.RESET}")
            for p in shadow_report["prompt_crashes"]:
                click.echo(f"      {Fore.RED}• [{p['prompt']}]: {Fore.YELLOW}{p['error']}{Fore.RESET}")

        if shadow_report.get("orphan_keys"):
            click.echo(f"  {Fore.RED}⚠ Atalhos Órfãos Detectados:{Fore.RESET}")
            for ok in shadow_report["orphan_keys"]:
                click.echo(f"      {Fore.YELLOW}• {ok}{Fore.RESET}")

    for fname, data in report["files"].items():
        status_badge = (
            f"{Fore.GREEN}[PASS]{Fore.RESET}"
            if data["status"] == "PASS"
            else f"{Fore.RED}[FAIL]{Fore.RESET}"
        )
        click.echo(
            f"  {status_badge} {Style.BRIGHT}{fname:<35}{Style.RESET_ALL}"
            f" ({data['lines']} linhas)"
        )

        for err in data["errors"]:
            click.echo(f"      {Fore.RED}✖ {err}{Fore.RESET}")

        # Renderização de Snippets Visuais
        for finding in data.get("findings", []):
            if finding.get("snippet"):
                line_no = finding["line"]
                click.echo(
                    f"        {Fore.CYAN}┌─ [{fname}:{line_no}]{Fore.RESET}"
                )
                for ln, is_target, code_text in finding["snippet"]:
                    prefix = f"{Fore.RED}>>{Fore.RESET}" if is_target else "  "
                    click.echo(
                        f"        {prefix} {Fore.YELLOW}{ln:4d} |{Fore.RESET}"
                        f" {code_text}"
                    )
                click.echo(f"        {Fore.CYAN}└{'─' * 50}{Fore.RESET}")

    if report["all_ok"]:
        click.echo(
            f"\n{Fore.GREEN}{Style.BRIGHT}✔ Todos os {report['total_files']}"
            f" passaram na auditoria (scanner + balanceamento){Style.RESET_ALL}\n"
        )
    else:
        click.echo(
            f"\n{Fore.RED}{Style.BRIGHT}✖ Foram encontrados erros nos"
            f" templates acima.{Style.RESET_ALL}"
        )
        if not is_fix_active:
            click.echo(
                f"{Fore.YELLOW}💡 Dica: Execute 'doxoade lite-xl"
                f" check-templates --fix' para simular o auto-reparo.{Fore.RESET}\n"
            )

    # 🛡️ GATE: Shadow FAIL reprova o comando (bloqueia a cadeia && deploy)
    _shadow_bad = (
        shadow_report.get("status") == "FAIL"
        or shadow_report.get("commands_crashed", 0) > 0
        or any(f.get("status") == "FAIL" for f in shadow_report.get("files", {}).values())
    )
    if _shadow_bad:
        click.echo(f"\n{Fore.RED}{Style.BRIGHT}✖ GATE REPROVADO pelo Shadow Audit — corrija os templates antes de deployar.{Style.RESET_ALL}")
        sys.exit(1)


@lite_xl_group.command("resolve-line")
@click.argument("line_no", type=int)
@click.option("--mode", "-m", default="production")
@click.option("--from-init", is_flag=True,
              help="Usa o init.lua REAL (evita buffer stale)")
def cmd_resolve_line(line_no, mode, from_init):
    from .typhon_doxly.doxly_khonsu_gate import DoxlyKhonsuGate
    from .typhon_deploy import TyphonDeployEngine
    from .lite_xl_paths import LiteXLPaths
    import hashlib

    target_dir = TyphonDeployEngine._get_deploy_dir(mode)
    init_file = target_dir / "init.lua"

    # ⚠ Fase 3.2: detectar AOT antes de tentar resolver
    if init_file.exists():
        head = init_file.read_bytes()[:4]
        if head.startswith(b"\x1bLua"):
            click.echo(f"\n{Fore.RED}{Style.BRIGHT}✖ Init.lua é bytecode AOT{Fore.RESET}")
            click.echo(f"  Source map NÃO funciona em bytecode.")
            click.echo(f"  O traceback aponta para linhas do bytecode, não do source.")
            click.echo(f"\n  {Fore.YELLOW}Para resolver:{Fore.RESET}")
            click.echo(f"    1. doxoade doxly deploy production --force --no-khonsu")
            click.echo(f"    2. Reproduza o crash")
            click.echo(f"    3. doxoade doxly resolve-line {line_no}")
            return

    # ⚠ Fase 3.2: detectar buffer stale
    t_dir = LiteXLPaths.get_template_dir()
    templates = sorted([t for t in t_dir.glob("*.lua") if t.is_file()])
    unified_source, source_map = DoxlyKhonsuGate.assemble_unified_buffer(
        templates, mode=mode)
    current_hash = hashlib.sha256(unified_source.encode("utf-8")).hexdigest()[:16]

    buffer_file = LiteXLPaths.get_user_dir() / ".doxoade" / "diagnostics" / \
                  f"last_preflight_aot_{mode}.lua"
    if buffer_file.exists():
        cached_hash = hashlib.sha256(buffer_file.read_bytes()).hexdigest()[:16]
        if cached_hash != current_hash:
            click.echo(f"{Fore.YELLOW}⚠ Buffer mudou desde o último deploy.{Fore.RESET}")
            click.echo(f"  Cache: {cached_hash}  Atual: {current_hash}")
            click.echo(f"  Mapeamento pode estar incorreto — deploy foi regenerado?\n")

    tmpl, path, rel_line = source_map.resolve(line_no)
    click.echo(f"\n🔍 Linha Unificada: {line_no}")
    click.echo(f"📄 Template Original: {tmpl} (Linha {rel_line})")
    if path and path.exists():
        DoxlyKhonsuGate.render_culprit_snippet(path, rel_line, radius=3)

@lite_xl_group.command("chaos-canary", help="🐤 Prova de execução do init do sandbox.")
def cmd_chaos_canary():
    """Verifica se o Lite XL está lendo o init.lua do sandbox."""
    try:
        run_canary_probe()
    except Exception as e:
        click.echo(f"{Fore.RED}✖ Falha no canário forense: {e}{Fore.RESET}")
        sys.exit(1)

@lite_xl_group.command("chaos-deep", help="🏜️ Testes de crash, falha e erro oculto no sandbox.")
@click.option("--category", "-c", multiple=True,
              type=click.Choice(["crash", "fault", "hidden"]),
              help="Filtra por categoria (pode repetir). Padrão: todos.")
def cmd_chaos_deep(category):
    """Executa a suíte de caos profundo no sandbox isolado."""
    try:
        cats = list(category) if category else None
        results = DeepChaosRunner.run_deep_suite(categories=cats)
        if results["missed"] > 0:
            sys.exit(1)
    except Exception as e:
        click.echo(f"{Fore.RED}✖ Falha na suíte profunda: {e}{Fore.RESET}")
        sys.exit(1)

@lite_xl_group.command("chaos-test", help="⚖️ Injeta erros propositalmente para testar se a auditoria os detecta.")
def cmd_chaos_test():
    """Executa a suíte de validação de falhas (Mutation Testing)."""
    try:
        results = ChaosValidator.run_chaos_suite()
        if results["escaped"] > 0:
            sys.exit(1) # Força saída com erro se a auditoria falhou em detectar
        else:
            click.echo(f"{Fore.GREEN}✔ Teste de Caos concluído com sucesso.{Fore.RESET}")
    except Exception as e:
        click.echo(f"{Fore.RED}✖ Falha na execução do Chaos Validator: {e}{Fore.RESET}")
        sys.exit(1)

@lite_xl_group.command("kill", help="Encerra todos os processos do Lite XL em execução.")
def cmd_kill():
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/F", "/IM", "lite-xl.exe"], capture_output=True)
    else:
        subprocess.run(["pkill", "-f", "lite-xl"], capture_output=True)
    click.echo(f"{Fore.GREEN}✔ Processos do Lite XL encerrados.{Fore.RESET}")

 
@lite_xl_group.command("restart", help="🔄 Reinicia o Lite XL preservando abas e projetos da sessão.")
@click.argument("target", required=False, default="")
@click.option("--clean", "-c", is_flag=True, help="Inicia uma sessão limpa sem restaurar abas anteriores.")
def cmd_restart(target, clean):
    """Reinicia o editor preservando integralmente o estado das abas e splits."""
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}⚡ REINICIALIZAÇÃO SUPERVISIONADA DO LITE XL{Style.RESET_ALL}\n")

    # 1. Fecha instâncias anteriores e aguarda finalização no Windows
    LiteXLEngine.graceful_shutdown()
    # Forçar kill do PID registrado (defesa em profundidade)
    from .typhon_deploy import TyphonDeployEngine
    TyphonDeployEngine.exorcise_instances(wait_seconds=0.8)
    time.sleep(0.3)
    # 2. Regrava o init.lua no disco com Probes inclusos
    LiteXLEngine.install_sovereign_config()
    # 3. Relaunch com restauração ativa da sessão
    ok, msg = LiteXLEngine.launch_with_safety_guard(
        target_path=target or None,
        restore_session=not clean,
    )
#    LiteXLEngine.launch_with_safety_guard()
#    click.echo(f"  {Fore.GREEN}✔ Lite XL atualizado e inicializado com sucesso.{Fore.RESET}\n")    


    if ok:
        click.echo(f"  {Fore.GREEN}✔ {msg}{Fore.RESET}\n")
    else:
        click.echo(f"  {Fore.YELLOW}{Style.BRIGHT}⚠ AVISO DE AUTO-RECUPERAÇÃO:{Style.RESET_ALL}")
        for line in msg.splitlines():
            click.echo(f"    {Fore.RED}{line}{Fore.RESET}")
        click.echo(f"\n  {Fore.GREEN}✔ IDE aberta utilizando o último snapshot estável.{Fore.RESET}\n")

@lite_xl_group.command("diagnose", help="Realiza auditoria forense do init.lua (Production, Sandbox ou Test).")
@click.option("--mode", "-m", type=click.Choice(["production", "sandbox", "test"]), default="production", help="Ambiente a ser diagnosticado.")
def cmd_diagnose(mode):
    if mode == "sandbox":
        target_dir = LiteXLEngine.get_sandbox_dir()
    elif mode == "test":
        target_dir = LiteXLEngine.get_user_dir() / ".doxoade" / "test_deploy"
    else:
        target_dir = LiteXLEngine.get_user_dir()

    init_file = target_dir / "init.lua"
    err_file = target_dir / "error.txt"

    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🩺 DIAGNÓSTICO FORENSE DO INIT.LUA ({mode.upper()}){Style.RESET_ALL}")
    click.echo(f"  {Fore.WHITE}Alvo:{Fore.RESET} {init_file}\n")

    if err_file.exists() and err_file.stat().st_size > 0:
        raw_err = err_file.read_text(encoding="utf-8", errors="replace")
        click.echo(f"{Fore.RED}{Style.BRIGHT}⚠ CRASH REPORT DETECTADO (error.txt):{Style.RESET_ALL}")
        click.echo(raw_err)
        detect_khonsu_crash(raw_err, target_dir)

    report = LiteXLEngine.diagnose_init_file(init_file)
    if not report["exists"]:
        click.echo(f"{Fore.YELLOW}⚠ Arquivo init.lua não encontrado em {target_dir}.{Fore.RESET}")
        return

    if report["errors"]:
        click.echo(f"{Fore.RED}{Style.BRIGHT}✖ ERROS CRÍTICOS DETECTADOS ({len(report['errors'])}):{Style.RESET_ALL}")
        for err in report["errors"]:
            click.echo(f"  {Fore.RED}• {err}{Fore.RESET}")
    else:
        click.echo(f"{Fore.GREEN}✔ Sintaxe, escapes e módulos 100% validados!{Fore.RESET}")

def parse_traceback(traceback_text, message=""):
    """Extrai informações estruturadas do traceback OU da mensagem.
    V2.0: Prioriza arquivos do CORE do Lite XL quando o erro é no tokenizer/highlighter."""
    lines = traceback_text.strip().split('\n') if traceback_text else []
    culprit_file = None
    culprit_line = 0
    culprit_name = "core"
    frames = []

    # 🛡️ KHONSU V2: Arquivos do core têm prioridade sobre plugins
    # quando o erro é no tokenizer/highlighter/syntax
    CORE_PRIORITY_KEYWORDS = ["tokenizer", "highlighter", "syntax", "docview"]
    CORE_PRIORITY_FILES = ["tokenizer.lua", "highlighter.lua", "docview.lua", "syntax.lua"]

    error_is_core_related = any(
        kw in message.lower() or kw in traceback_text.lower()
        for kw in CORE_PRIORITY_KEYWORDS
    )

    for line in lines:
        line = line.strip()
        if not line:
            continue
        frames.append(line)
        if line.startswith('[C]:') or line.startswith('[STRING'):
            continue

        match = re.search(r'([a-zA-Z]:\\[^:\n]+|\/[^:\n]+):(\d+)', line)
        if match:
            fpath = match.group(1)
            fline = int(match.group(2))
            fname = fpath.replace('\\', '/')

            # 🛡️ KHONSU V2: Se o erro é core-related, priorizar arquivos do core
            if error_is_core_related:
                is_core_file = any(cf in fname.lower() for cf in CORE_PRIORITY_FILES)
                if is_core_file:
                    culprit_file = fpath
                    culprit_line = fline
                    culprit_name = fname.split('/')[-1]
                    break
                # Pular plugins quando procurando causa raiz no core
                if 'plugins/' in fname.lower() or 'plugins\\' in fname.lower():
                    continue
            else:
                # Comportamento original: primeiro arquivo não-core
                if 'program files' in fname.lower() and 'data/core' in fname.lower():
                    continue
                if 'plugins/' in fname.lower() or 'plugins\\' in fname.lower():
                    plug_match = re.search(r'plugins[/\\]([^/\\]+)', fname, re.IGNORECASE)
                    culprit_name = plug_match.group(1) if plug_match else fname.split('/')[-1]
                elif 'init.lua' in fname.lower():
                    culprit_name = "user_init"
                else:
                    culprit_name = fname.split('/')[-1]
                culprit_file = fpath
                culprit_line = fline
                break

    # Fallback na mensagem se o traceback não revelou o arquivo
    if not culprit_file and message:
        match = re.search(r'([a-zA-Z]:\\[^:\n]+|\/[^:\n]+):(\d+)', message)
        if match:
            culprit_file = match.group(1)
            culprit_line = int(match.group(2))
            fname = culprit_file.replace('\\', '/')
            culprit_name = fname.split('/')[-1]

    return {
        "file": culprit_file,
        "line": culprit_line,
        "name": culprit_name,
        "frames": frames,
    }

def render_snippet(file_path: Path, line_no: int, radius: int = 3, resolved_from: str = "") -> None:
    """Renderiza snippet visual forense com destaque de cor na linha culpada."""
    if not file_path.exists():
        click.echo(f"  {Fore.YELLOW}⚠ Arquivo de template não encontrado no disco: {file_path}{Fore.RESET}")
        return
    
    lines = file_path.read_text(encoding="utf-8", errors="replace").splitlines()
    if not lines:
        return

    start = max(1, line_no - radius)
    end = min(len(lines), line_no + radius)

    header_info = f"{file_path.name}:{line_no}"
    if resolved_from:
        header_info += f" {Fore.LIGHTBLACK_EX}(resolvido de {resolved_from}){Fore.CYAN}"

    click.echo(f"\n    {Fore.CYAN}┌─ [{header_info}]{Fore.RESET}")
    for ln in range(start, end + 1):
        is_target = (ln == line_no)
        prefix = f"{Fore.RED}>>{Fore.RESET}" if is_target else "  "
        color = Fore.YELLOW if is_target else Fore.WHITE
        code_text = lines[ln - 1] if ln <= len(lines) else ""
        click.echo(f"    {prefix} {color}{ln:4d} | {code_text}{Fore.RESET}")
    click.echo(f"    {Fore.CYAN}└{'─' * 65}{Fore.RESET}\n")

def detect_khonsu_crash(error_txt: str) -> None:
    """Detecta a causa do crash e exibe o snippet exato do template via Source Map Resolver."""
    if not error_txt or not error_txt.strip():
        return

    # Regex para capturar padrões como: ...khonsu_aot.lua:7157: mensagem
    m = re.search(r"([^\r\n:\"]+?\.(?:lua|luac)):(\d+):\s*(.+)", error_txt)
    if not m:
        return

    raw_file = m.group(1).strip()
    raw_line = int(m.group(2).strip())
    error_msg = m.group(3).strip()

    from .typhon_doxly.doxly_khonsu_gate import DoxlyKhonsuGate
    
    # 🧭 RESOLVER REVERSO ATIVADO
    template_path, rel_line, template_name = DoxlyKhonsuGate.resolve_unified_trace(raw_file, raw_line)

    click.echo(f"\n{Fore.MAGENTA}{Style.BRIGHT}🌙 [KHONSU CRASH DETECTOR — SOURCE MAP RESOLVER]{Style.RESET_ALL}")
    click.echo(f"  {Fore.WHITE}Erro Fatal:{Fore.RESET} {Fore.RED}{error_msg}{Fore.RESET}")
    click.echo(f"  {Fore.WHITE}Origem Unificada:{Fore.RESET} {Fore.LIGHTBLACK_EX}{Path(raw_file).name}:{raw_line}{Fore.RESET}")
    click.echo(f"  {Fore.WHITE}Template Mapeado:{Fore.RESET} {Fore.GREEN}{Style.BRIGHT}{template_name}{Style.RESET_ALL} (Linha {rel_line})")

    # Renderiza o snippet com destaque
    render_snippet(template_path, rel_line, radius=3, resolved_from=f"{Path(raw_file).name}:{raw_line}")

def _artifact_stamp(p: Path) -> str:
    """🦅 Horus: mtime + idade + tamanho — prova de frescor de um artefato forense."""
    try:
        st = p.stat()
        ts = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        age = max(0.0, time.time() - st.st_mtime)
        if age < 90:
            age_s = f"{age:.0f}s"
        elif age < 5400:
            age_s = f"{age / 60:.0f}min"
        elif age < 172800:
            age_s = f"{age / 3600:.1f}h"
        else:
            age_s = f"{age / 86400:.1f}d"
        return f"{ts} | {age_s} atrás | {st.st_size:,} bytes"
    except OSError:
        return "inacessível"

@lite_xl_group.command("log", help="📜 Exibe e monitora logs de sessão e eventos do Sensorium.")
@click.option("--mode", "-m", type=click.Choice(["production", "canonical", "sandbox", "test"]), default="production",
              help="Ambiente alvo dos logs (Padrão: production).")
@click.option("--lines", "-n", default=40, help="Quantidade de linhas recentes para exibir.")
@click.option("--follow", "-f", is_flag=True, help="Modo streaming contínuo (tail -f).")
@click.option("--errors", "-e", is_flag=True, help="Filtra apenas erros, avisos e incidentes.")
@click.option("--phanto", "-p", is_flag=True, help="Exibe capturas estruturadas do Phanto Crisis (NDJSON).")
@click.option("--clear", "-c", is_flag=True, help="Limpa os arquivos de log do ambiente selecionado.")
@click.option("--key", "-k", is_flag=True, help="Inclui eventos de teclado [KEY-RAW] (omitidos por padrão).")
def cmd_log(mode: str, lines: int, follow: bool, errors: bool, phanto: bool, clear: bool, key: bool):
    """Exibe os logs unificados de sessão do Lite XL e eventos forenses."""
    from .typhon_deploy import TyphonDeployEngine
    
    if mode == "canonical":
        target_dir = LiteXLEngine.get_user_dir() / ".doxoade" / "canonical_live"
    else:
        target_dir = TyphonDeployEngine._get_deploy_dir(mode)
        
    session_file = target_dir / "session_log.txt"
    error_file = target_dir / "error.txt"
    phanto_file = target_dir / ".doxoade" / "diagnostics" / "phanto_crisis.ndjson"

    pid_name = ".production.pid" if mode == "canonical" else f".{mode}.pid"
    if error_file.exists():
        click.echo(f"\n{Fore.RED}{Style.BRIGHT}🩺 CRASH DETECTADO (error.txt){Style.RESET_ALL} "
                   f"{Fore.LIGHTBLACK_EX}[{_artifact_stamp(error_file)}]{Fore.RESET}")
        blackbox_file = target_dir / ".doxoade" / "diagnostics" / "flow_blackbox.txt"
        if not blackbox_file.exists():
            blackbox_file = target_dir / "diagnostics" / "flow_blackbox.txt"
        if blackbox_file.exists():
            bb_text = blackbox_file.read_text(encoding="utf-8", errors="replace")
            stale = []
            ref = target_dir / pid_name
            if not ref.exists():
                ref = target_dir / "init.lua"
            try:
                if ref.exists() and blackbox_file.stat().st_mtime < ref.stat().st_mtime - 2:
                    stale.append("anterior ao último launch deste ambiente")
            except OSError:
                pass
            bb_norm = bb_text.replace("\\", "/").lower()
            tgt_norm = str(target_dir).replace("\\", "/").lower()
            root_norm = str(LiteXLEngine.get_user_dir()).replace("\\", "/").lower()
            if tgt_norm != root_norm and (root_norm + "/init.lua") in bb_norm and (tgt_norm + "/init.lua") not in bb_norm:
                stale.append("stack trace é do USERDIR raiz, não deste ambiente")
            if stale:
                click.echo(f"\n{Fore.YELLOW}{Style.BRIGHT}⚠ BLACKBOX STALE: {'; '.join(stale)}.{Style.RESET_ALL}")
                click.echo(f"{Fore.LIGHTBLACK_EX}  Evidência de sessão anterior — não usar para diagnóstico atual.{Fore.RESET}")
            click.echo(f"\n{Fore.MAGENTA}{Style.BRIGHT}🧭 TRAJETÓRIA DO SHADOW FLOW (Últimos Passos){Style.RESET_ALL} "
                       f"{Fore.LIGHTBLACK_EX}[{_artifact_stamp(blackbox_file)}]{Fore.RESET}")
            click.echo(bb_text)

    # 🧭 Exibição Automática da Caixa-Preta do Shadow Flow
    blackbox_file = target_dir / ".doxoade" / "diagnostics" / "flow_blackbox.txt"
    if not blackbox_file.exists():
        blackbox_file = target_dir / "diagnostics" / "flow_blackbox.txt"

    if blackbox_file.exists():
        click.echo(f"\n{Fore.MAGENTA}{Style.BRIGHT}🧭 TRAJETÓRIA DO SHADOW FLOW (Últimos Passos):{Style.RESET_ALL}")
        click.echo(blackbox_file.read_text(encoding="utf-8", errors="replace"))

    if clear:
        cleared = []
        for p in [session_file, error_file, phanto_file]:
            if p.exists():
                try:
                    p.unlink()
                    cleared.append(p.name)
                except Exception:
                    pass
        click.echo(f"{Fore.GREEN}✔ Logs limpos em [{mode}]: {', '.join(cleared) or 'nenhum'}{Fore.RESET}")
        return

    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}📜 DOXLY LOG VIEWER — MODO [{mode.upper()}]{Style.RESET_ALL}")
    click.echo(f"  {Fore.LIGHTBLACK_EX}Diretório:{Fore.RESET} {target_dir}")

    # 1. Seção de Crashes Críticos (error.txt)
    if error_file.exists() and error_file.stat().st_size > 0:
        click.echo(f"\n{Fore.RED}{Style.BRIGHT}🩺 CRASH DETECTADO (error.txt):{Style.RESET_ALL}")
        err_content = error_file.read_text(encoding="utf-8", errors="replace").splitlines()
        for l in err_content[:15]:
            click.echo(f"  {Fore.LIGHTRED_EX}↳ {l}{Fore.RESET}")
        click.echo()

    # 2. Seção Phanto Crisis (--phanto)
    if phanto:
        if not phanto_file.exists() or phanto_file.stat().st_size == 0:
            click.echo(f"\n{Fore.GREEN}✔ Nenhum incidente registrado no Phanto Crisis NDJSON.{Fore.RESET}\n")
            return
        click.echo(f"\n{Fore.MAGENTA}{Style.BRIGHT}👻 INCIDENTES ESTRUTURADOS (phanto_crisis.ndjson):{Style.RESET_ALL}")
        for raw_line in phanto_file.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:]:
            try:
                ev = json.loads(raw_line)
                ts = ev.get("ts_iso", "??")
                mod = ev.get("module", "unknown")
                err = ev.get("error", "")
                click.echo(f"  {Fore.LIGHTBLACK_EX}[{ts}]{Fore.RESET} {Fore.CYAN}[{mod}]{Fore.RESET} {Fore.RED}{err}{Fore.RESET}")
            except Exception:
                click.echo(f"  {raw_line}")
        click.echo()
        return

    # 3. Stream / Tail do session_log.txt
    if not session_file.exists():
        click.echo(f"{Fore.YELLOW}⚠ session_log.txt não encontrado neste ambiente.{Fore.RESET}")
        click.echo(f"  {Fore.LIGHTBLACK_EX}Procurado em: {session_file}{Fore.RESET}")
        probes = [
            ("Último launch (PID)", target_dir / pid_name),
            ("Boot telemetry", target_dir / ".doxoade" / "diagnostics" / "boot_telemetry.json"),
            ("API runtime probe", target_dir / ".doxoade" / "api_guard" / "runtime_probe.json"),
        ]
        found = False
        for label, p in probes:
            if p.exists():
                found = True
                click.echo(f"  {Fore.WHITE}{label:<20}{Fore.RESET} {Fore.CYAN}{_artifact_stamp(p)}{Fore.RESET}")
        if not found:
            click.echo(f"  {Fore.RED}✖ Nenhum artefato de boot: o init deste USERDIR nunca executou (ou foi limpo).{Fore.RESET}")
        else:
            click.echo(f"  {Fore.YELLOW}⚠ Há artefatos de boot, mas o header não gravou log nesta sessão.{Fore.RESET}")
        click.echo(f"  {Fore.YELLOW}💡 Relance com: doxoade doxly canonical  (arquiva stale + confirma boot){Fore.RESET}\n")
        return

    # Leitura em cauda protegida contra arquivos massivos (Zero-OOM)
    max_tail_bytes = 128 * 1024  # Últimos 128 KB
    file_size = session_file.stat().st_size
    with open(session_file, "r", encoding="utf-8", errors="replace") as f:
        if file_size > max_tail_bytes:
            f.seek(file_size - max_tail_bytes)
            # Descarta linha incompleta da quebra do seek
            f.readline()
        raw_lines = f.read().splitlines()
    if not key:
        raw_lines = [l for l in raw_lines if "[KEY-RAW]" not in l]

    if errors:
        filtered = [
            l for l in raw_lines
            if any(w in l for w in ["ERROR", "CRITICAL", "WARN", "💥", "⚠", "GHOST", "FALHA"])
        ]
        display_lines = filtered[-lines:]
    else:
        display_lines = raw_lines[-lines:]

    click.echo(f"{Fore.WHITE}Exibindo as últimas {len(display_lines)} linha(s) {Fore.LIGHTBLACK_EX}[{_artifact_stamp(session_file)}]{Fore.RESET}:\n")
    for l in display_lines:
        click.echo(f"  {_colorize_log_line(l)}")
    click.echo()

    # Modo Streaming Contínuo (Follow)
    if follow:
        click.echo(f"{Fore.CYAN}⏳ Monitorando logs em tempo real (Ctrl+C para sair)...{Fore.RESET}\n")
        last_size = session_file.stat().st_size
        try:
            while True:
                time.sleep(0.5)
                if session_file.exists():
                    curr_size = session_file.stat().st_size
                    if curr_size > last_size:
                        with open(session_file, "r", encoding="utf-8", errors="replace") as f:
                            f.seek(last_size)
                            new_data = f.read().splitlines()
                            for nl in new_data:
                                if not key and "[KEY-RAW]" in nl:
                                    continue
                                if not errors or any(w in nl for w in ["ERROR", "CRITICAL", "WARN", "💥", "⚠", "GHOST"]):
                                    click.echo(f"  {_colorize_log_line(nl)}")
                        last_size = curr_size
        except KeyboardInterrupt:
            click.echo(f"\n{Fore.YELLOW}🛑 Monitoramento encerrado.{Fore.RESET}\n")

@lite_xl_group.command("setup", help="Monta os templates modulares e grava no init.lua.")
@click.option("--force", "-f", is_flag=True, help="Sobrescreve sem pedir confirmação.")
@click.option("--no-backup", is_flag=True, help="Não gera arquivo .bak.")
def cmd_setup(force, no_backup):
    if sys.platform == "win32":
        try:
            import winpty
        except ImportError:
            click.echo(f"\n{Fore.YELLOW}⚠ AVISO DE CONSOLE: 'pywinpty' ausente.{Fore.RESET}")
            if click.confirm("O Terminal PTY do Doxly requer 'pywinpty'. Deseja instalar agora no virtualenv?", default=True):
                subprocess.run([sys.executable, "-m", "pip", "install", "pywinpty"])

    # [FASE 17] Validação estática ANTES de compilar
    click.echo(f"\n{Fore.CYAN}🔬 Validando templates antes do setup...{Fore.RESET}")
    from .lite_xl_init_builder import LiteXLInitBuilder
    templates_ok, failed = LiteXLInitBuilder.validate_all_templates()
    if not templates_ok:
        click.echo(f"{Fore.RED}{Style.BRIGHT}✖ Templates com erro de compilação:{Style.RESET_ALL}")
        for err in failed:
            click.echo(f"  {Fore.RED}• {err}{Fore.RESET}")
        click.echo(f"\n{Fore.YELLOW}💡 Corrija os templates antes de prosseguir com o setup.{Fore.RESET}")
        if not force:
            sys.exit(1)
        click.echo(f"{Fore.YELLOW}⚠ --force ativo: continuando mesmo com templates quebrados.{Fore.RESET}")
    else:
        click.echo(f"{Fore.GREEN}✔ Todos os templates compilam.{Fore.RESET}")

    if force:
        click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🏛️ MODO CANÔNICO: DEPLOY DE PRODUÇÃO{Style.RESET_ALL}\n")
        from .lite_xl_process import LiteXLProcess
        # Fecha instâncias vivas
        LiteXLProcess.graceful_shutdown()
        time.sleep(0.3)
        # Limpa estado de sessão
        user_dir = LiteXLEngine.get_user_dir()
        import shutil
        for fname in ["session.lua", "session.json"]:
            f = user_dir / fname
            if f.exists():
                try:
                    f.unlink()
                except Exception:
                    pass
        ws_dir = user_dir / "workspace"
        if ws_dir.exists():
            try:
                shutil.rmtree(ws_dir)
            except Exception:
                pass
        click.echo(f"  {Fore.GREEN}✔{Fore.RESET} Estado de sessão limpo")
        click.echo(f"  {Fore.GREEN}✔{Fore.RESET} init.lua será regenerado canonicamente")
        click.echo(f"  {Fore.LIGHTBLACK_EX}Use 'doxoade lite-xl canonical' para abrir.{Fore.RESET}\n")


    num_probes = len(LiteXLEngine.get_probe_files())
    num_templates = len(LiteXLEngine.get_template_files())
    click.echo(
        f"  Templates compilados ({num_templates} templates + {num_probes} probes): {LiteXLEngine.get_template_dir()}"
    )

    init_file = LiteXLEngine.get_init_lua_path()
    if init_file.exists() and not force:
        if not click.confirm(f"O arquivo {init_file} já existe. Deseja aplicar o perfil modular?"):
            click.echo(f"{Fore.YELLOW}Operação abortada.{Fore.RESET}")
            return

    success, path = LiteXLEngine.install_sovereign_config(backup=not no_backup)
    shims = LiteXLEngine.install_terminal_shims()

    if success:
        t_files = LiteXLEngine.get_template_files()
        click.echo(f"\n{Fore.GREEN}{Style.BRIGHT}✔ Configuração Modular montada com sucesso em:{Style.RESET_ALL} {path}")
        click.echo(f"  {Fore.WHITE}Templates compilados ({len(t_files)} módulos):{Fore.RESET} {LiteXLEngine.get_template_dir()}")
        if not no_backup:
            click.echo(f"  {Fore.WHITE}Backup salvo em:{Fore.RESET} {path}.bak")
        
        click.echo(f"\n{Fore.CYAN}🚀 Recursos ativos:{Fore.RESET}")
        click.echo("  • Matriz de abas coloridas e texto em branco")
        click.echo("  • Highlight de seleção global entre splits")
        click.echo("  • Fundo de cor para #HEX e {R, G, B}")
        click.echo(f"\n{Fore.YELLOW}💡 Execute 'doxoade lite-xl restart' para iniciar limpo.{Fore.RESET}\n")


@lite_xl_group.command("check-keys", help="Audita atalhos e detecta conformidade com Notepad++.")
@click.option("--detailed", "-d", is_flag=True, help="Exibe lista completa de atalhos ativos.")
def cmd_check_keys(detailed):
    init_file = LiteXLPaths.get_init_lua_path()
    if not init_file.exists():
        click.echo(f"{Fore.RED}✖ init.lua não encontrado em {init_file}.{Fore.RESET}")
        return

    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}⌨  AUDITORIA FORENSE DE KEYBINDINGS (V2){Style.RESET_ALL}")
    click.echo(f"  {Fore.WHITE}Alvo:{Fore.RESET} {init_file}\n")

    try:
        audit = LiteXLEngine.audit_keybindings(init_file)
    except Exception as e:
        click.echo(f"{Fore.RED}✖ Falha no parser de atalhos: {e}{Fore.RESET}")
        sys.exit(1)

    total_binds = audit["total"]
    covered = len(audit["npp_covered"])
    missing = len(audit["npp_missing"])
    conflicts = [k for k, v in audit["raw_map"].items() if len(v) > 1]
    
    # 1. Resumo Geral
    click.echo(f"  {Fore.WHITE}Total de Atalhos Parseados:{Fore.RESET} {Fore.CYAN}{total_binds}{Fore.RESET}")
    
    if missing == 0:
        click.echo(f"  {Fore.GREEN}✔ Paridade Notepad++:{Fore.RESET} {Fore.GREEN}100% ({covered}/{covered + missing}){Fore.RESET}")
    else:
        click.echo(f"  {Fore.YELLOW}⚠ Paridade Notepad++:{Fore.RESET} {Fore.YELLOW}{covered}/{covered + missing} ({missing} ausentes/divergentes){Fore.RESET}")
        
    # 2. Conflitos (Teclas com múltiplos comandos não intencionais)
    if conflicts:
        click.echo(f"\n  {Fore.RED}✖ Conflitos Detectados ({len(conflicts)}):{Fore.RESET}")
        for c in conflicts:
            click.echo(f"    {Fore.RED}• {c}:{Fore.RESET} {', '.join(audit['raw_map'][c])}")
    else:
        click.echo(f"  {Fore.GREEN}✔ Conflitos:{Fore.RESET} Zero atalhos sobrescritos acidentalmente.")

    # 3. Ausentes ou Divergentes
    if missing > 0:
        click.echo(f"\n  {Fore.YELLOW}⚠ Atalhos Padrão NPP Ausentes ou Divergentes:{Fore.RESET}")
        for m in audit["npp_missing"]:
            actual_str = f" (Atual: {', '.join(m['actual'])})" if m['actual'] else ""
            click.echo(f"    {Fore.YELLOW}• {m['key']:<20}{Fore.RESET} => Esperado: {Fore.CYAN}{m['expected']}{Fore.RESET}{actual_str}")

    # 4. Lista Detalhada
    if detailed:
        click.echo(f"\n  {Fore.CYAN}{Style.BRIGHT}📜 MAPA COMPLETO DE ATALHOS:{Style.RESET_ALL}")
        for b in audit["bindings_list"]:
            click.echo(f"    {Fore.GREEN}{b['raw_key']:<25}{Fore.RESET} => {b['command']}")
            
    click.echo()

TERMINAL_ONLY_SUBCOMMANDS = {
    "kill", "restart", "simulate-ghost", "trace-ghost", "deploy",
    "chaos-deep", "chaos-canary", "chaos-test", "test-sandbox",
    "check-templates", "health-check", "profile", "debug", "diagnose",
    "log", "forensic", "preflight", "sandbox", "exorcise", "rollback",
    "status", "backup", "restore", "index-build", "bridge-install",
}

def should_bypass_ipc(args_list):
    """Retorna True se o comando deve rodar no terminal mesmo com a IDE aberta."""
    if "lite-xl" in args_list:
        try:
            idx = args_list.index("lite-xl")
            # Procura o próximo argumento que não seja flag
            for i in range(idx + 1, len(args_list)):
                if not args_list[i].startswith("-"):
                    return args_list[i] in TERMINAL_ONLY_SUBCOMMANDS
        except (ValueError, IndexError):
            pass
    return False

@lite_xl_group.command("open", help="📂 Abre arquivo/pasta no Lite XL (modo canônico padrão).")
@click.argument("target", required=False, default=".")
@click.option("--new", "-n", is_flag=True, help="Força nova instância (ignora IPC).")
@click.option("--preserve-session", "-p", is_flag=True,
              help="🏛️ Preserva sessão anterior (NÃO canônico).")
def cmd_open(target: str, new: bool, preserve_session: bool):
    resolved, exists, is_dir = LiteXLEngine.resolve_target_path(target)
    if not resolved or not exists:
        click.echo(f"{Fore.RED}✖ Caminho não existe no disco: {target}{Fore.RESET}")
        sys.exit(1)

    # [FASE 13] Modo canônico padrão: limpa estado e regenera init.lua se necessário
    if not preserve_session:
        from .lite_xl_process import LiteXLProcess
        # Fecha instâncias vivas
        LiteXLProcess.graceful_shutdown()
        time.sleep(0.3)
        # Força limpeza + regeneração + abertura
        ok, msg = LiteXLProcess.launch_with_safety_guard(
            target_path=resolved, restore_session=False
        )
        if ok:
            click.echo(f"{Fore.GREEN}✔ {msg}{Fore.RESET}")
            return
        else:
            click.echo(f"{Fore.YELLOW}⚠ {msg.splitlines()[0]}{Fore.RESET}")
            click.echo(f"{Fore.GREEN}✔ IDE aberta em modo seguro.{Fore.RESET}")
            return

    # [FASE 13] Modo preservar sessão (comportamento antigo)
    if LiteXLEngine.is_process_alive() and not should_bypass_ipc(sys.argv):
        ok, sent_path = LiteXLEngine.send_to_running_instance(resolved)
        if ok:
            click.echo(f"{Fore.GREEN}✔ Enviado para instância viva via IPC: {sent_path}{Fore.RESET}")
            return
    ok, msg = LiteXLEngine.launch_with_safety_guard(resolved, restore_session=True)
    if ok:
        click.echo(f"{Fore.GREEN}✔ Lite XL iniciado: {msg}{Fore.RESET}")
    else:
        click.echo(f"{Fore.RED}✖ Falha ao iniciar: {msg}{Fore.RESET}")
        sys.exit(1)

@lite_xl_group.command("forensic", help="🦅 Analisa o session_log.txt do Lite XL e gera autópsia forense.")
def cmd_forensic():
    from rich.table import Table
    from rich.console import Console

    console = Console()
    console.print(f"\n{Fore.CYAN}{Style.BRIGHT}🦅 DOXOADE FORENSIC TELEMETRY{Style.RESET_ALL}")

    log_file = LiteXLEngine.get_session_log_path()
    if not log_file.exists():
        console.print(f"{Fore.RED}✖ session_log.txt não encontrado em: {log_file}{Fore.RESET}")
        return

    content = log_file.read_text(encoding="utf-8", errors="replace")

    # Regex não-gulosa corrigida
    error_pattern = re.compile(
        r'\[(\d{2}:\d{2}:\d{2})\]\s*\[\s*\nSTACK TRACEBACK:\n(.*?)\n\]\s*([^\r\n]+)',
        re.DOTALL | re.IGNORECASE
    )

    errors = []
    seen = set()

    for match in error_pattern.finditer(content):
        time_str = match.group(1)
        traceback_raw = match.group(2)
        message = match.group(3).strip()

        key = f"{time_str}:{message}"
        if key in seen:
            continue
        seen.add(key)

        info = parse_traceback(traceback_raw, message)
        errors.append({
            "time": time_str,
            "culprit": info["name"],
            "location": f"{Path(info['file']).name}:{info['line']}" if info['file'] else "unknown",
            "message": message
        })

    if errors:
        err_table = Table(title="🐺 Erros Capturados (Quem & Onde)", show_lines=True)
        err_table.add_column("Tempo", style="dim", width=8)
        err_table.add_column("Culpado (Plugin)", style="bold red", width=20)
        err_table.add_column("Local", style="cyan", width=25)
        err_table.add_column("Mensagem (Por Quê)", style="yellow")

        for err in errors:
            msg_short = err["message"][:80] + ("..." if len(err["message"]) > 80 else "")
            err_table.add_row(err["time"], err["culprit"], err["location"], msg_short)
        console.print(err_table)
    else:
        console.print(f"[bold green]✔ Nenhum erro capturado nesta sessão.[/bold green]")

    session_start = re.search(r'=== LITE XL SESSION INICIADA: (.*?) ===', content)
    if session_start:
        console.print(f"\n[bold cyan]⏱️  Sessão Iniciada:[/bold cyan] {session_start.group(1)}")

    console.print(f"\n[dim]📜 Log bruto em: {log_file}[/dim]")

@lite_xl_group.command("lua", help="⚙️ Gestor de runtime Lua (instalação e diagnóstico).")
@click.option("--install", is_flag=True, help="Instala o Lua automaticamente.")
@click.option("--version", default="5.4.8", help="Versão do Lua a instalar (padrão: 5.4.8).")
@click.option("--force", is_flag=True, help="Força reinstalação.")
@click.option("--uninstall", is_flag=True, help="Remove a instalação do Lua.")
def cmd_lua(install, version, force, uninstall):
    """Gestor de runtime Lua para auditoria de compilação."""
    from doxoade.tools.lua_systems import LuaInstaller, LuaRuntimeManager
    
    if uninstall:
        LuaInstaller.uninstall_lua()
        return
    
    if uninstall:
        ok = LuaInstaller.uninstall_lua()
        if ok:
            click.echo(f"{Fore.GREEN}✔ Runtime Lua gerenciado foi desinstalado com sucesso.{Style.RESET_ALL}")
        else:
            click.echo(f"{Fore.YELLOW}⚠ Nenhuma instalação gerenciada encontrada para remover.{Style.RESET_ALL}")
        return

    if install:
        exe_path = LuaInstaller.install_lua(version, force)
        if exe_path:
            click.echo(f"{Fore.GREEN}✔ Lua instalado com sucesso:{Style.RESET_ALL} {exe_path}")
        else:
            click.echo(f"{Fore.RED}✖ Falha na instalação do Lua.{Style.RESET_ALL}")
            sys.exit(1)
        return
    
    # Diagnóstico
    click.echo(f"{Fore.CYAN}{Style.BRIGHT}🔍 Diagnóstico de Runtime Lua{Style.RESET_ALL}")
    
    runtime = LuaRuntimeManager.find_lua_runtime()
    if runtime:
        exe_path, version = runtime
        click.echo(f"  {Fore.GREEN}✔ Runtime encontrado:{Style.RESET_ALL}")
        click.echo(f"    Versão: {version}")
        click.echo(f"    Caminho: {exe_path}")
    else:
        click.echo(f"  {Fore.YELLOW}⚠ Nenhum runtime Lua encontrado.{Style.RESET_ALL}")
        click.echo(f"  {Fore.WHITE}Execute: doxoade lite-xl lua --install{Style.RESET_ALL}")
    
    # Listar versões instaladas
    installed = LuaRuntimeManager.list_installed_versions()
    if installed:
        click.echo(f"\n  {Fore.CYAN}Versões instaladas:{Style.RESET_ALL}")
        for exe_path, version in installed:
            click.echo(f"    • {version} → {exe_path}")

@lite_xl_group.command("rollback", help="🛡️ Restaura o último init.lua estável conhecido.")
def cmd_rollback():
    """Restaura o ambiente do Lite XL para o último snapshot funcional."""
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🛡️ RECUPERAÇÃO DO SOVEREIGN INIT{Style.RESET_ALL}\n")
    ok, msg = LiteXLEngine.restore_stable_snapshot()
    if ok:
        click.echo(f"  {Fore.GREEN}✔ {msg}{Fore.RESET}")
        click.echo(f"  {Fore.LIGHTBLACK_EX}Execute 'doxoade lite-xl restart' para iniciar o editor.{Fore.RESET}\n")
    else:
        click.echo(f"  {Fore.RED}✖ {msg}{Fore.RESET}\n")

def _colorize_log_line(line: str) -> str:
    """Aplica formatação cromática Apolo para eventos do Lite XL e Sensorium."""
    if not line:
        return ""
    if any(w in line for w in ["CRITICAL", "ERROR", "💥", "☠", "FALHA"]):
        return f"{Fore.RED}{Style.BRIGHT}{line}{Style.RESET_ALL}"
    elif any(w in line for w in ["[PHANTO", "PHANTO_CRISIS", "GHOST"]):
        return f"{Fore.MAGENTA}{Style.BRIGHT}{line}{Style.RESET_ALL}"
    elif any(w in line for w in ["[CHAOS]", "TYPHON CHAOS"]):
        return f"{Fore.YELLOW}{Style.BRIGHT}{line}{Style.RESET_ALL}"
    elif any(w in line for w in ["[SENSOR", "[BINARY GUARD]", "[API GUARD]", "[SYNTAX SHIELD]"]):
        return f"{Fore.CYAN}{line}{Fore.RESET}"
    elif "WARN" in line or "⚠" in line:
        return f"{Fore.YELLOW}{line}{Fore.RESET}"
    elif "✔" in line or "PASS" in line or "SUCCESS" in line:
        return f"{Fore.GREEN}{line}{Fore.RESET}"
    return f"{Fore.WHITE}{line}{Fore.RESET}"

@lite_xl_group.command("debug", help="🩺 Depurador e monitor de telemetria consolidada do Lite XL.")
@click.option("--mode", "-m", type=click.Choice(["production", "sandbox", "test"]), default="production",
              help="Ambiente inspecionado (Padrão: production).")
@click.option("--watch", "-w", is_flag=True, help="Modo painel vivo atualizado continuamente a cada 2s.")
@click.option("--clear", "-c", is_flag=True, help="Limpa o arquivo de anomalias do Phanto Crisis.")
def cmd_debug(mode: str, watch: bool, clear: bool):
    from .typhon_deploy import TyphonDeployEngine
    from .lite_xl_process import LiteXLProcess

    if clear:
        target_dir = TyphonDeployEngine._get_deploy_dir(mode)
        phanto_file = target_dir / ".doxoade" / "diagnostics" / "phanto_crisis.ndjson"
        if phanto_file.exists():
            phanto_file.unlink()
            click.echo(f"{Fore.GREEN}✔ Arquivo de anomalias limpo: {phanto_file}{Fore.RESET}")
        else:
            click.echo(f"{Fore.YELLOW}⚠ Nenhum arquivo de anomalias encontrado.{Fore.RESET}")
        return

    def _render_debug_snapshot():
        target_dir = TyphonDeployEngine._get_deploy_dir(mode)
        diag_dir = target_dir / ".doxoade" / "diagnostics"
        api_dir = target_dir / ".doxoade" / "api_guard"

        is_alive = LiteXLProcess.is_process_alive()
        proc_badge = f"{Fore.GREEN}ATIVO (Em Execução){Fore.RESET}" if is_alive else f"{Fore.LIGHTBLACK_EX}INATIVO (Parado){Fore.RESET}"

        print(f"\n{Fore.CYAN}{Style.BRIGHT}{'═' * 75}")
        print(f"🩺 DOXLY CONSOLIDATED DEBUG PANEL — [{mode.upper()}]")
        print(f"{'═' * 75}{Style.RESET_ALL}")
        print(f"  • {Fore.WHITE}Processo Lite XL  :{Fore.RESET} {proc_badge}")
        print(f"  • {Fore.WHITE}Diretório de Config:{Fore.RESET} {target_dir}")

        # 1. Telemetria de Boot
        boot_file = diag_dir / "boot_telemetry.json"
        if boot_file.exists():
            try:
                bdata = json.loads(boot_file.read_text(encoding="utf-8"))
                total_t = bdata.get("total_boot_ms", 0.0)
                total_kb = bdata.get("total_boot_kb", 0.0)
                passed = bdata.get("passed_modules", 0)
                total_m = bdata.get("total_modules", 0)
                print(f"  • {Fore.WHITE}Último Boot Real  :{Fore.RESET} {Fore.GREEN}{total_t:.2f}ms{Fore.RESET} ({passed}/{total_m} módulos) | Heap: {Fore.YELLOW}{total_kb:.1f} KB{Fore.RESET}")
            except Exception:
                pass

        # 2. Contratos de API
        probe_file = api_dir / "runtime_probe.json"
        if probe_file.exists():
            try:
                pdata = json.loads(probe_file.read_text(encoding="utf-8"))
                s = pdata.get("summary", {})
                missing = s.get("missing", 0)
                total_api = s.get("total", 0)
                api_col = Fore.GREEN if missing == 0 else Fore.RED
                print(f"  • {Fore.WHITE}Contratos de API  :{Fore.RESET} {api_col}{total_api - missing}/{total_api} Íntegros{Fore.RESET} ({missing} ausentes)")
            except Exception:
                pass

        # 3. Incidentes Phanto Crisis
        phanto_file = diag_dir / "phanto_crisis.ndjson"
        phanto_count = 0
        if phanto_file.exists():
            phanto_count = len(phanto_file.read_text(encoding="utf-8", errors="replace").splitlines())
        phanto_col = Fore.GREEN if phanto_count == 0 else Fore.MAGENTA
        print(f"  • {Fore.WHITE}Phanto Crisis     :{Fore.RESET} {phanto_col}{phanto_count} anomalia(s) registrada(s){Fore.RESET}")

        # 4. Crash Report de Hardware
        error_file = target_dir / "error.txt"
        if error_file.exists() and error_file.stat().st_size > 0:
            print(f"  • {Fore.WHITE}Crash Report      :{Fore.RESET} {Fore.RED}error.txt DETECTADO com erros não-tratados!{Fore.RESET}")
        else:
            print(f"  • {Fore.WHITE}Crash Report      :{Fore.RESET} {Fore.GREEN}Nenhum crash fatal pendente.{Fore.RESET}")

        # 5. Resumo das Últimas 5 Linhas de Log
        session_file = target_dir / "session_log.txt"
        if session_file.exists():
            print(f"\n  {Fore.CYAN}📜 ÚLTIMOS EVENTOS DO SENSORIUM:{Fore.RESET}")
            lines = session_file.read_text(encoding="utf-8", errors="replace").splitlines()[-6:]
            for l in lines:
                print(f"     {_colorize_log_line(l)}")
        print(f"{Fore.CYAN}{'═' * 75}{Style.RESET_ALL}\n")

    if not watch:
        _render_debug_snapshot()
        return

    try:
        while True:
            # Limpa tela no Windows e Linux
            os.system("cls" if os.name == "nt" else "clear")
            _render_debug_snapshot()
            print(f"  {Fore.LIGHTBLACK_EX}Pressione Ctrl+C para sair do painel.{Fore.RESET}")
            time.sleep(2.0)
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}🛑 Painel de debug encerrado.{Fore.RESET}\n")



# ______ API GUARD SYS ______

from doxoade.tools.lua_systems.api_guard.api_catalog import (
    load_catalog,
    save_catalog,
    get_default_catalog,
    get_api_guard_dir,
)

@lite_xl_group.group("api-catalog", help="🧭 Gestão do Catálogo de APIs e Contratos do Lite XL.")
def api_catalog_group():
    """Grupo de comandos do catálogo de APIs."""
    pass

@api_catalog_group.command("show", help="Exibe as APIs registradas no catálogo.")
@click.option("--critical-only", "-c", is_flag=True, help="Exibe apenas APIs críticas.")
@click.option("--filter", "-f", "query", type=str, default=None, help="Filtra por ID ou módulo.")
def cmd_api_catalog_show(critical_only, query):
    
    catalog = load_catalog()
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🧭 CATÁLOGO SOBERANO DE APIS — LITE XL ({len(catalog)} registradas){Style.RESET_ALL}\n")

    for api_id, entry in sorted(catalog.items()):
        if critical_only and entry.severity_if_missing != "critical":
            continue
        if query and (query.lower() not in api_id.lower() and query.lower() not in entry.module.lower()):
            continue

        if entry.is_deprecated:
            badge = f"{Fore.RED}[DEPRECATED]{Fore.RESET}"
        elif entry.severity_if_missing == "critical":
            badge = f"{Fore.YELLOW}[CRITICAL]{Fore.RESET}"
        else:
            badge = f"{Fore.GREEN}[SAFE]{Fore.RESET}"

        patch_badge = f"{Fore.LIGHTBLUE_EX}[PATCHABLE]{Fore.RESET}" if entry.safe_to_patch else ""
        click.echo(f"  {badge} {patch_badge} {Style.BRIGHT}{api_id:<38}{Style.RESET_ALL} -> {Fore.LIGHTBLACK_EX}{entry.module}{Fore.RESET}")
        if entry.signature_notes:
            click.echo(f"      {Fore.WHITE}Contrato:{Fore.RESET} {entry.signature_notes}")
        if entry.fallback:
            click.echo(f"      {Fore.YELLOW}Fallback:{Fore.RESET} {entry.fallback}")

    click.echo()

@api_catalog_group.command("sync", help="Sincroniza e regenera catalog.json e catalog.lua.")
def cmd_api_catalog_sync():
    catalog = get_default_catalog()
    saved_path = save_catalog(catalog)
    guard_dir = get_api_guard_dir()
    click.echo(f"{Fore.GREEN}✔ Catálogo sincronizado com sucesso!{Fore.RESET}")
    click.echo(f"  JSON: {saved_path}")
    click.echo(f"  Lua : {guard_dir / 'catalog.lua'}\n")

@api_catalog_group.command("audit", help="Audita o estado real coletado pelo probe no Lite XL.")
def cmd_api_catalog_audit():
    import json
    from pathlib import Path
    import os

    # Caminhos candidatos onde o Lite XL pode ter gravado o USERDIR
    exe_path = LiteXLEngine.find_executable()
    exe_dir = exe_path.parent if exe_path else None

    candidates = [
        get_api_guard_dir() / "runtime_probe.json",
        Path.home() / ".config" / "lite-xl" / ".doxoade" / "api_guard" / "runtime_probe.json",
        Path(os.environ.get("APPDATA", "")) / "lite-xl" / ".doxoade" / "api_guard" / "runtime_probe.json",
        Path(os.environ.get("LOCALAPPDATA", "")) / "lite-xl" / ".doxoade" / "api_guard" / "runtime_probe.json",
    ]
    
    # Se for portable ao lado do executável:
    if exe_dir:
        candidates.extend([
            exe_dir / "data" / "user" / ".doxoade" / "api_guard" / "runtime_probe.json",
            exe_dir / "user" / ".doxoade" / "api_guard" / "runtime_probe.json",
            exe_dir / ".doxoade" / "api_guard" / "runtime_probe.json",
        ])

    target_json = None
    for cand in candidates:
        if cand.exists() and cand.is_file():
            target_json = cand
            break

    if not target_json:
        click.echo(f"\n{Fore.YELLOW}⚠ Nenhum probe de runtime encontrado.{Fore.RESET}")
        click.echo(f"  Procurado em:")
        for cand in candidates:
            click.echo(f"    - {cand} (existe: {cand.exists()})")
        click.echo(f"\n  Dica: Execute 'doxoade lite-xl setup -f', 'doxoade lite-xl restart' e veja o logview no Lite XL.\n")
        return

    try:
        data = json.loads(target_json.read_text(encoding="utf-8"))
    except Exception as e:
        click.echo(f"{Fore.RED}✖ Erro ao ler {target_json}: {e}{Fore.RESET}\n")
        return

    summary = data.get("summary", {})
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🔬 AUDITORIA RUNTIME PROBE — LITE XL ({data.get('litexl_version', 'N/A')}){Style.RESET_ALL}")
    click.echo(f"  Origem: {target_json}")
    click.echo(f"  Plataforma: {data.get('platform', 'N/A')} | Total auditado: {summary.get('total', 0)}")
    click.echo(f"  Status: {Fore.GREEN}{summary.get('present', 0)} PRESENT{Fore.RESET} | {Fore.RED}{summary.get('missing', 0)} MISSING{Fore.RESET} | {Fore.YELLOW}{summary.get('type_mismatch', 0)} MISMATCH{Fore.RESET}\n")

    caps = data.get("capabilities", {})
    for api_id, info in sorted(caps.items()):
        status = info.get("status")
        real_type = info.get("real_type")
        expected = info.get("expected_type")
        is_dep = info.get("is_deprecated", False)

        if status == "present":
            badge = f"{Fore.GREEN}[✔ PRESENT]{Fore.RESET}"
        elif status == "missing":
            badge = f"{Fore.RED}[✖ MISSING]{Fore.RESET}"
        else:
            badge = f"{Fore.YELLOW}[⚠ MISMATCH]{Fore.RESET}"

        dep_badge = f"{Fore.MAGENTA}[DEPRECATED]{Fore.RESET}" if is_dep else ""
        click.echo(f"  {badge} {dep_badge} {Style.BRIGHT}{api_id:<36}{Style.RESET_ALL} (tipo: {real_type}, esperado: {expected})")

    click.echo()

@api_catalog_group.command("scan", help="Escaneia os templates procurando requires ausentes e riscos de strict.lua.")
def cmd_api_catalog_scan():
    from doxoade.tools.lua_systems.api_guard.api_scan import APITemplateScanner
    template_dir = LiteXLEngine.get_template_dir()
    scanner = APITemplateScanner(template_dir)
    report = scanner.scan_all()

    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🔍 SCANNER ESTÁTICO DE TEMPLATES LITE XL (Capítulo 5){Style.RESET_ALL}")
    click.echo(f"  Diretório: {template_dir}")
    click.echo(f"  Arquivos analisados: {report['total_files']} | Inconformidades detectadas: {report['total_missing_requires']}\n")

    for fname, data in sorted(report["files"].items()):
        if data["status"] == "PASS":
            click.echo(f"  {Fore.GREEN}[PASS]{Fore.RESET} {fname}")
        else:
            click.echo(f"  {Fore.RED}[FAIL]{Fore.RESET} {Style.BRIGHT}{fname}{Style.RESET_ALL} ({len(data['missing_requires'])} ausência(s))")
            for item in data["missing_requires"]:
                click.echo(f"      {Fore.YELLOW}L{item['line']}:{Fore.RESET} Símbolo '{Fore.CYAN}{item['symbol']}{Fore.RESET}' não declarado.")
                click.echo(f"         {Fore.LIGHTBLACK_EX}Sugestão:{Fore.RESET} {Fore.GREEN}{item['suggested_require']}{Fore.RESET}")

    click.echo()

@lite_xl_group.command("test", help="🧪 Executa o sandbox_module.lua em uma IDE Lite XL 100% isolada.")
@click.option("--file", "-f", "target_file", type=click.Path(exists=True), default=None, help="Arquivo .lua customizado para testar.")
def cmd_test_sandbox(target_file):
    from doxoade.tools.lua_systems.api_guard.api_scan import APITemplateScanner
    test_path = Path(target_file) if target_file else (LiteXLEngine.get_template_dir() / "sandbox_module.lua")

    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🧪 DOXOADE LITE XL SANDBOX HARNESS{Style.RESET_ALL}")
    click.echo(f"  Alvo do teste: {test_path.name}")
    click.echo(f"  Modo: {Fore.YELLOW}ISOLADO (Sessão de trabalho preservada){Fore.RESET}\n")

    # 1. Scanner de Conformidade no arquivo de teste
    scanner = APITemplateScanner(LiteXLEngine.get_template_dir())
    scan_report = scanner.scan_file(test_path)

    if scan_report["status"] == "FAIL":
        click.echo(f"  {Fore.RED}{Style.BRIGHT}✖ SECURE BOOT: Inconformidades detectadas no teste:{Style.RESET_ALL}")
        for item in scan_report["missing_requires"]:
            click.echo(f"    • {Fore.YELLOW}L{item['line']}:{Fore.RESET} Símbolo '{item['symbol']}' sem require.")
            click.echo(f"      Sugestão: {Fore.GREEN}{item['suggested_require']}{Fore.RESET}")
        click.echo(f"\n{Fore.RED}Abortando inicialização do Sandbox para evitar crash.{Fore.RESET}\n")
        return

    click.echo(f"  {Fore.GREEN}✔ Scanner Estático: 100% PASS (Sem vazamento de escopo){Fore.RESET}")

    # 2. Lança a IDE isolada
    success, msg = LiteXLEngine.launch_sandbox(test_path)
    if not success:
        click.echo(f"  {Fore.RED}✖ {msg}{Fore.RESET}\n")
        err_file = sandbox_dir / "error.txt"
        if err_file.exists():
            try:
                err_file.unlink()
            except Exception:
                pass

    else:
        click.echo(f"  {Fore.GREEN}✔ IDE Sandbox iniciada com sucesso em:{Fore.RESET} {msg}")
        click.echo(f"  {Fore.LIGHTBLACK_EX}Dica: Teste seu comando no Sandbox pressionando Ctrl+Shift+P ou o atalho configurado.{Fore.RESET}\n")

    sandbox_err_file = LiteXLEngine.get_sandbox_dir() / "error.txt"
    if sandbox_err_file.exists():
        err_content = sandbox_err_file.read_text(encoding="utf-8", errors="replace").strip()
        if err_content:
            click.echo(f"\n{Fore.RED}{Style.BRIGHT}🚨 [SANDBOX ERROR.TXT DETECTADO]:{Style.RESET_ALL}")
            click.echo(f"{Fore.RED}{err_content}{Fore.RESET}\n")

# =============================================================================
# ⏱️ CHRONOS PROFILER & ADVISOR CLI (Unificado, Sem Duplicações)
# =============================================================================
@lite_xl_group.command("profile", help="⏱️ Chronos Advisor: Análise de performance e decisões baseadas em evidências.")
@click.option("--mode", "-m", type=click.Choice(["production", "sandbox", "test"]), default="production",
              help="Ambiente alvo (padrão: production).")
@click.option("--watch", "-w", is_flag=True, help="Modo sentinela contínuo ao vivo (estilo htop).")
@click.option("--boot", is_flag=True, help="Filtra e exibe o ranking completo de inicialização (Boot Telemetry).")
@click.option("--threads", is_flag=True, help="Filtra e exibe o consumo de CPU acumulado por corrotina ativa.")
@click.option("--export", "-e", is_flag=True, help="Exporta o laudo completo em .doxoade/diagnostics/profiler_dossier.md.")
@click.option("--up", is_flag=True, help="Abre o dossiê exportado diretamente como aba no Doxly (Lite XL).")
@click.option("--json", "as_json", is_flag=True, help="Saída em formato JSON bruto (para CI/CD).")
@click.option("--bench", is_flag=True, help="Executa o benchmark estatístico profundo de sombra.")
@click.option("--runs", "-r", default=5, type=int, help="Quantidade de amostras para o benchmark (padrão: 5).")
@click.option("--file", "-f", "target_file", default=None, help="Filtra benchmark para um template específico.")
@click.option("--timeline", "-t", is_flag=True, default=False, help="Exibe gráficos de série temporal e tendência.")
def cmd_profile(mode, watch, boot, threads, export, up, as_json, bench, runs, target_file, timeline):
    """Diagnóstico empírico de CPU, RAM e prescrições do Chronos Advisor."""
    try:
        from doxoade.tools.lua_systems.profiler.profiler_engine import ProfilerEngine
        from .engine_lite_xl import LiteXLEngine

        if watch:
            ProfilerEngine.run_watch_mode(mode=mode)
            return

        # 2. Modo Deep Benchmark (apenas se explicitamente solicitado via --bench)
        if bench:
            user_dir = LiteXLEngine.get_user_dir() if mode == "production" else (
                LiteXLEngine.get_sandbox_dir() if mode == "sandbox" else LiteXLEngine.get_user_dir() / ".doxoade" / "test_deploy"
            )
            click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}⏱️ CHRONOS DEEP PROFILER — BENCHMARK ESTATÍSTICO{Style.RESET_ALL}")
            click.echo(f"  {Fore.WHITE}Alvo:{Fore.RESET} {user_dir} | {Fore.WHITE}Amostras:{Fore.RESET} {runs} iterações\n")
            bench_res = ProfilerEngine.run_deep_benchmark(runs=runs, target_file=target_file)

            if bench_res.get("runs", 0) == 0:
                click.echo(f"{Fore.RED}✖ Não foi possível executar o benchmark de sombra (harness ausente ou sem templates).{Fore.RESET}\n")
                return

            click.echo(f"  ┌─ RESUMO GERAL DO BENCHMARK")
            click.echo(f"  │  • Tempo Médio Total : {Fore.GREEN}{bench_res.get('total_avg_ms', 0.0):5.2f} ms{Fore.RESET}")
            click.echo(f"  │  • Memória Alocada   : {Fore.CYAN}{bench_res.get('total_mem_kb', 0.0):5.1f} KB{Fore.RESET}")
            click.echo(f"  │  • Módulos Mapeados  : {bench_res.get('modules_count', 0)} módulos")
            click.echo(f"  └─────────────────────────────────────────────────────────────────\n")
            return

        # 3. Fluxo Principal: Chronos Advisor Baseado em Evidências
        show_all = not (boot or threads)
        show_boot = boot or show_all
        show_threads = threads or show_all
        should_export = export or up

        dossier_path = ProfilerEngine.render_cli_profile(
            mode=mode,
            show_boot=boot or (not threads and not timeline),
            show_threads=threads or (not boot and not timeline),
            export_dossier=export or up,
            as_json=as_json,
            timeline=timeline,
        )

        # 4. Abertura automática no Doxly (--up)
        if up and dossier_path and dossier_path.exists():
            from doxoade.tools.editor_dispatch import EditorDispatcher
            ok, ed = EditorDispatcher.open_files([dossier_path])
            if ok:
                click.echo(f"  {Fore.GREEN}✔ Dossiê aberto no {ed}: {dossier_path.name}{Fore.RESET}\n")
            else:
                click.echo(f"  {Fore.YELLOW}⚠ Falha ao abrir no editor. Arquivo salvo em: {dossier_path}{Fore.RESET}\n")

    except Exception as e:
        click.echo(f"{Fore.RED}✖ Falha no Chronos Profiler: {e}{Fore.RESET}")
        sys.exit(1)

@lite_xl_group.command("preflight", help="🛡️ Valida o init.lua antes de instalar em produção.")
def cmd_preflight():
    """Gera o init.lua em memória e valida com compilação real + shadow audit."""
    import tempfile
    from .engine_lite_xl import LiteXLEngine
    
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🛡️ PRE-FLIGHT GATE — Validação Pré-Deploy{Style.RESET_ALL}")
    
    # 1. Gera o init.lua em memória
    init_content = LiteXLEngine.generate_sovereign_init()
    temp_init = Path(tempfile.gettempdir()) / "doxoade_preflight_init.lua"
    temp_init.write_text(init_content, encoding="utf-8")
    
    click.echo(f"  {Fore.WHITE}Init gerado em memória: {len(init_content):,} bytes{Fore.RESET}")
    
    # 2. Compilação real (Lua 5.4)
    runtime = LiteXLEngine.lua_runtime_info()
    if runtime:
        lua_exe, lua_ver = runtime
        try:
            lua_safe_path = str(temp_init).replace("\\", "/")  # Unix-style para Lua
            result = subprocess.run(
                [str(lua_exe), "-e", f'dofile("{lua_safe_path}")'],
#                [str(lua_exe), "-e", f'dofile("{temp_init}")'],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                click.echo(f"  {Fore.GREEN}✔ Compilação real OK ({lua_ver}){Fore.RESET}")
            else:
                click.echo(f"  {Fore.RED}✖ ERRO DE COMPILAÇÃO:{Fore.RESET}")
                click.echo(f"    {result.stderr}")
                return
        except Exception as e:
            click.echo(f"  {Fore.YELLOW}⚠ Compilação falhou: {e}{Fore.RESET}")
    else:
        click.echo(f"  {Fore.YELLOW}⚠ Sem runtime Lua — pulando compilação real{Fore.RESET}")
    
    # 3. Shadow Audit (mock runtime)
    click.echo(f"\n  {Fore.CYAN}Executando Shadow Audit...{Fore.RESET}")
    shadow = LiteXLEngine.run_shadow_audit()
    if shadow.get("status") == "FAIL":
        click.echo(f"  {Fore.RED}✖ Shadow Audit detectou falhas:{Fore.RESET}")
        for fname, data in shadow.get("files", {}).items():
            if data["status"] == "FAIL":
                click.echo(f"    {Fore.RED}• {fname}: {data.get('error', 'unknown')}{Fore.RESET}")
        return
    
    click.echo(f"  {Fore.GREEN}✔ Shadow Audit OK{Fore.RESET}")
    
    # 4. Verifica variáveis globais indefinidas (padrão forensic_data)
    click.echo(f"\n  {Fore.CYAN}Verificando variáveis não declaradas...{Fore.RESET}")
    undeclared = []
    
    # 🆕 Literais Lua que NÃO são variáveis
    LUA_LITERALS = {"true", "false", "nil"}
    
    # Ajuste no regex de detecção de declaração prévia:
    for line_no, line in enumerate(init_content.splitlines(), 1):
        match = re.search(r'rawset\(_G,\s*"[^"]+",\s*([a-zA-Z_][a-zA-Z0-9_]*)\)', line)
        if match:
            var_name = match.group(1)
            if var_name in LUA_LITERALS:
                continue
            preceding = "\n".join(init_content.splitlines()[:line_no-1])
            has_decl = (
                re.search(rf'\blocal\s+{re.escape(var_name)}\b', preceding) or
                re.search(rf'\blocal\s+function\s+{re.escape(var_name)}\b', preceding) or
                re.search(rf'\bfunction\s+{re.escape(var_name)}\b', preceding) or
                re.search(rf'rawset\(_G,\s*"{re.escape(var_name)}"', preceding)
            )
            if not has_decl:
                undeclared.append((line_no, var_name))
    
    if undeclared:
        click.echo(f"  {Fore.RED}✖ Variáveis não declaradas detectadas:{Fore.RESET}")
        for line_no, var_name in undeclared:
            click.echo(f"    {Fore.RED}• Linha {line_no}: '{var_name}' usada antes da declaração{Fore.RESET}")
        click.echo(f"\n  {Fore.YELLOW}💡 Corrija os templates e re-execute o preflight.{Fore.RESET}")
        return
    
    click.echo(f"  {Fore.GREEN}✔ Nenhuma variável não declarada{Fore.RESET}")
    
    # 5. Sucesso — libera para deploy
    click.echo(f"\n{Fore.GREEN}{Style.BRIGHT}✔ PRE-FLIGHT OK — Init.lua validado e pronto para deploy.{Style.RESET_ALL}")
    click.echo(f"  {Fore.WHITE}Execute 'doxoade lite-xl setup --force' para instalar.{Fore.RESET}\n")

    # 6. Radar de keymap - evita conflitos de atalhos
    click.echo(f"\n  {Fore.CYAN}Verificando integridade de keymaps com Radar Forense...{Fore.RESET}")
    from .keymap_radar import KeymapRadar
    by_key, by_cmd, registered_commands = KeymapRadar.scan_templates()
    collisions = KeymapRadar.find_collisions(by_key, registered_commands)
    
    divergent_collisions = [c for c in collisions if c["type"] == "DIVERGENT_COLLISION"]
    if divergent_collisions:
        click.echo(f"  {Fore.RED}✖ COLISÕES DE TECLADO DETECTADAS ({len(divergent_collisions)} divergentes):{Fore.RESET}")
        for col in divergent_collisions:
            click.echo(f"    • Tecla {Fore.YELLOW}{col['key']}{Fore.RESET} colide em {len(col['commands'])} comandos:")
            for e in col["entries"]:
                click.echo(f"       ↳ {Fore.CYAN}{e['command']:<32}{Fore.RESET} [{e['template']}:{e['line']}]")
        click.echo(f"\n  {Fore.YELLOW}💡 Execute 'doxoade doxly radar-keys -c' para ver os snippets e sugestões.{Fore.RESET}")
        return
    else:
        click.echo(f"  {Fore.GREEN}✔ Zero colisões divergentes no teclado ({len(by_key)} teclas mapeadas){Fore.RESET}")


@lite_xl_group.command("search-bridge", help="Ponte de busca de alta velocidade Vulcan/SearchState para o Lite XL.")
@click.argument("query")
@click.option("--limit", "-n", default=300, type=int, help="Limite de ocorrências")
@click.option("--out-file", "-o", default="", help="Arquivo de saída opcional")
def cmd_search_bridge(query, limit, out_file):
    """Executa a busca via motor nativo Doxoade e gera buffer de resultados Dumppot."""
    import time
    from pathlib import Path
    from doxoade.commands.search_systems.search_engine import _search_code_logic
    from doxoade.tools.filesystem import _find_project_root

    t0 = time.time()
    root_path = _find_project_root(os.getcwd()) or os.getcwd()
    root = Path(root_path)
    matches = _search_code_logic(root, query, limit)
    elapsed = time.time() - t0

    grouped = {}
    for m in matches:
        full_p = (root / m["file"]).resolve()
        f_str = str(full_p).replace("\\", "/")
        grouped.setdefault(f_str, []).append(m)

    lines = [
        "================================================================================",
        f"  🔍 RESULTADOS DA BUSCA DOXOADE: \"{query}\"",
        f"  Ocorrências: {len(matches)} | Arquivos: {len(grouped)} | Varredura: {elapsed:.2f}s",
        "  💡 Pressione [ENTER] em qualquer linha com 'arquivo:linha' para ir direto ao código!",
        "================================================================================\n"
    ]

    if not matches:
        lines.append(f"  (Nenhum resultado encontrado para \"{query}\")\n")
    else:
        for fpath, m_list in grouped.items():
            lines.append(f"📄 {fpath}")
            for m in m_list:
                lines.append(f"   {fpath}:{m['line']}: {m['text']}")
            lines.append("")

    content = "\n".join(lines)
    if out_file:
        out_p = Path(out_file)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(content, encoding="utf-8")
    else:
        click.echo(content)

@lite_xl_group.command("chaos", help="Executa o ambiente isolado (Sandbox) para testes de templates.")
@click.option("--chaos", "-c", is_flag=True, help="Injeta o Mega-Payload de Caos (Estresse) no Sandbox.")
def cmd_test_sandbox(chaos):
    """Orquestra o Sandbox, com suporte a injeção de caos controlado."""
    
    # ═══════════════════════════════════════════════════════════
    # 🍷 MODO CAOS (DELEGAÇÃO AO RUNNER)
    # ═══════════════════════════════════════════════════════════
    if chaos:
        click.echo(f"\n{Fore.MAGENTA}{Style.BRIGHT}🍷 MODO CAOS ATIVADO: Preparando Sandbox de Estresse...{Style.RESET_ALL}")
        
        runner = ChaosSandboxRunner(
            payload_filename="99_chaos_sandbox.lua",
            payload_content=MEGA_CHAOS_PAYLOAD
        )
        
        # Executa o ciclo: Preparar -> Compilar/Executar -> Extrair Forense -> Reportar -> Limpar
        runner.run(timeout=15)
        return

    # ═══════════════════════════════════════════════════════════
    # 🧪 MODO SANDBOX PADRÃO (LÓGICA ORIGINAL)
    # ═══════════════════════════════════════════════════════════
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🧪 EXECUTANDO SANDBOX PADRÃO...{Style.RESET_ALL}")
    
    # (Aqui entra a lógica original do seu test-sandbox sem caos)
    # Ex: LiteXLEngine.launch_sandbox()
    click.echo(f"{Fore.YELLOW}💡 Dica: Use --chaos para testar a resiliência do sistema.{Fore.RESET}")

@lite_xl_group.command("health-check", help="🏥 Diagnóstico completo de saúde do sistema Doxoade.")
@click.option("--verbose", "-v", is_flag=True, help="Exibe o relatório estruturado bruto do gate.")
def cmd_health_check(verbose):
    """Executa a bateria de validação e apresenta o resultado."""
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🏥 HEALTH CHECK — Diagnóstico do Sistema Doxoade{Style.RESET_ALL}\n")

    gate = LiteXLEngine.run_health_gate()

    icons = {
        "pass": f"{Fore.GREEN}✔{Fore.RESET}",
        "warn": f"{Fore.YELLOW}⚠{Fore.RESET}",
        "fail": f"{Fore.RED}✖{Fore.RESET}",
    }
    for idx, step in enumerate(gate["steps"], start=1):
        click.echo(f"[{idx}/5] {step['label']}...")
        click.echo(f"  {icons.get(step['status'], '•')} {step['detail']}")

    total = gate["passed"] + gate["failed"] + gate["warnings"]
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}📊 RELATÓRIO FINAL{Style.RESET_ALL}")
    click.echo(f"  {Fore.GREEN}✔ Passou: {gate['passed']}/{total}{Fore.RESET}")
    click.echo(f"  {Fore.YELLOW}⚠ Avisos: {gate['warnings']}/{total}{Fore.RESET}")
    click.echo(f"  {Fore.RED}✖ Falhas: {gate['failed']}/{total}{Fore.RESET}")

    if gate["healthy"]:
        click.echo(f"\n{Fore.GREEN}{Style.BRIGHT}✔ Sistema saudável e operacional!{Style.RESET_ALL}\n")
    else:
        click.echo(f"\n{Fore.RED}{Style.BRIGHT}✖ Sistema com problemas críticos.{Style.RESET_ALL}")
        click.echo(f"{Fore.YELLOW}💡 Execute 'doxoade lite-xl check-templates --fix --apply' para reparar.{Fore.RESET}\n")

    # 📦 Modo verbose: despeja o relatório estruturado bruto (útil para o Typhon/debug)
    if verbose:
        click.echo(f"{Fore.CYAN}{Style.BRIGHT}📦 RELATÓRIO ESTRUTURADO (gate):{Style.RESET_ALL}")
        for step in gate["steps"]:
            click.echo(f"  [{step['status'].upper():4}] {step['label']}: {step['detail']}")
        click.echo(f"  healthy={gate['healthy']} passed={gate['passed']} failed={gate['failed']} warnings={gate['warnings']}\n")

@lite_xl_group.command("sandbox", help=" Lança o Lite XL no modo Sandbox isolado (não toca o init de produção).")
@click.option("--watch", "-w", default=0, help="Segundos para monitorar antes de fechar (0 = manual).")
def cmd_sandbox(watch):
    """Lança o Lite XL apontando para o sandbox isolado."""
    from .typhon import TyphonEngine
    
    sandbox_dir = TyphonEngine._get_sandbox_dir()
    exe = LiteXLEngine.find_executable()
    
    if not exe:
        click.echo(f"{Fore.RED}✖ Executável do Lite XL não encontrado.{Fore.RESET}")
        return
    
    if not sandbox_dir.exists():
        click.echo(f"{Fore.YELLOW}⚠ Sandbox não existe. Execute 'doxoade lite-xl typhon test-deploy' primeiro.{Fore.RESET}")
        return
    
    click.echo(f"{Fore.CYAN}{Style.BRIGHT}🧪 MODO SANDBOX ISOLADO{Style.RESET_ALL}")
    click.echo(f"  {Fore.WHITE}Sandbox:{Fore.RESET} {sandbox_dir}")
    click.echo(f"  {Fore.WHITE}Executável:{Fore.RESET} {exe}")
    click.echo(f"  {Fore.YELLOW}⚠ Este modo NÃO afeta seu init.lua de produção!{Fore.RESET}")
    
    # Lança o Lite XL no sandbox
    CREATE_NEW_CONSOLE = 0x00000010 if sys.platform == "win32" else 0
    proc = subprocess.Popen(
        [str(exe), "--userdir", str(sandbox_dir)],
        creationflags=CREATE_NEW_CONSOLE
    )
    
    click.echo(f"✔ Lite XL Sandbox lançado (PID: {proc.pid})")
    click.echo(f"💡 Pressione Ctrl+C para encerrar o sandbox.")
    
    if watch > 0:
        click.echo(f"️ Monitorando por {watch} segundos...")
        try:
            time.sleep(watch)
        except KeyboardInterrupt:
            pass
        finally:
            if proc.poll() is None:
                proc.kill()
                click.echo("✔ Sandbox encerrado.")
    else:
        # Aguarda o processo terminar ou Ctrl+C
        try:
            proc.wait()
        except KeyboardInterrupt:
            proc.kill()
            click.echo("✔ Sandbox encerrado pelo usuário.")

@lite_xl_group.command("terminal-shims", help="⌨️ Instala atalhos globais (lite-xl, litexl) no terminal.")
def cmd_terminal_shims():
    """Instala shims .cmd no PATH do sistema para invocar o Lite XL via terminal."""
    installed = LiteXLEngine.install_terminal_shims()
    if installed:
        click.echo(f"{Fore.GREEN}✔ Shims instalados com sucesso:{Fore.RESET}")
        for shim in installed:
            click.echo(f"   {Fore.CYAN}↳ {shim}{Fore.RESET}")
        click.echo(f"\n{Fore.YELLOW}💡 Reinicie o terminal para usar 'lite-xl <arquivo>' diretamente.{Fore.RESET}")
    else:
        click.echo(f"{Fore.RED}✖ Falha ao instalar shims.{Fore.RESET}")

# ═══════════════════════════════════════════════════════════════
# 🗂️ VULCAN INDEX & SEARCH BRIDGE V2 (Indexação + Busca Paralela)
# ═══════════════════════════════════════════════════════════════
VULCAN_IGNORED_DIRS = {
    ".git", "venv", ".venv", "env", "__pycache__", "build", "dist",
    "node_modules", ".idea", ".vscode", ".pytest_cache", ".mypy_cache",
    ".ruff_cache", ".doxoade_cache",
}
VULCAN_IGNORED_EXTS = {
    "pyc", "pyo", "pyd", "exe", "dll", "so", "dylib", "zip", "tar", "gz",
    "png", "jpg", "jpeg", "gif", "ico", "pdf", "db", "sqlite", "sqlite3", "bin",
}


def _vulcan_build_index(root: Path) -> dict:
    """Varre o projeto e grava o índice de arquivos (mtime+size)."""
    index_path = root / ".doxoade" / "vulcan_index.json"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    files = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in VULCAN_IGNORED_DIRS]
        for fn in filenames:
            ext = fn.rsplit(".", 1)[-1].lower() if "." in fn else ""
            if ext in VULCAN_IGNORED_EXTS:
                continue
            fp = Path(dirpath) / fn
            try:
                st = fp.stat()
                if st.st_size > 2_000_000:
                    continue
                files[fp.relative_to(root).as_posix()] = [st.st_mtime, st.st_size]
            except Exception:
                continue
    payload = {"version": 1, "root": str(root), "built_at": time.time(),
               "count": len(files), "files": files}
    tmp = index_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload), encoding="utf-8")
    os.replace(tmp, index_path)  # atômico
    return payload


def _vulcan_load_index(root: Path) -> dict:
    index_path = root / ".doxoade" / "vulcan_index.json"
    if index_path.exists():
        try:
            data = json.loads(index_path.read_text(encoding="utf-8"))
            if time.time() - data.get("built_at", 0) < 300:  # fresco: 5 min
                return data
        except Exception:
            pass
    return _vulcan_build_index(root)


@lite_xl_group.command("index-build", help="🗂️ Constrói/atualiza o índice Vulcan do projeto.")
@click.option("--project", "-p", default=None, help="Raiz do projeto (default: cwd).")
def cmd_index_build(project):
    root = Path(project).resolve() if project else Path.cwd().resolve()
    t0 = time.time()
    payload = _vulcan_build_index(root)
    click.echo(f"{Fore.GREEN}✔ Índice Vulcan: {payload['count']} arquivos "
               f"em {time.time() - t0:.2f}s{Fore.RESET}")


@lite_xl_group.command("search-bridge", help="🔍 Busca indexada Vulcan (paralela) → .pot")
@click.argument("query", required=False, default=None)
@click.option("-o", "--output", default=None)
@click.option("--request", default=None, help="Arquivo de pedido: L1=query L2=raiz L3=pot.")
def cmd_search_bridge(query, output, request):
    from concurrent.futures import ThreadPoolExecutor
    project_root = None
    out_path = Path(output) if output else None
    if request:
        lines = Path(request).read_text(encoding="utf-8", errors="replace").splitlines()
        if lines and lines[0].strip():
            query = lines[0].strip()
        if len(lines) > 1 and lines[1].strip():
            project_root = Path(lines[1].strip())
        if len(lines) > 2 and lines[2].strip():
            out_path = Path(lines[2].strip())
    if not query or not query.strip():
        return
    root = (project_root or Path.cwd()).resolve()
    out_path = out_path or (root / ".doxoade" / "search_results.pot")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    index = _vulcan_load_index(root)
    case_sensitive = query != query.lower()
    needle = query if case_sensitive else query.lower()

    hits, files_hit, scanned = [], 0, 0
    MAX_HITS, MAX_FILES = 1000, 100

    def scan_one(rel):
        fp = root / rel
        local = []
        try:
            with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                for lineno, line in enumerate(f, 1):
                    target = line if case_sensitive else line.lower()
                    if needle in target:
                        local.append((rel, lineno, line.strip()))
                        if len(local) >= 20:
                            return local
        except Exception:
            pass
        return local

    with ThreadPoolExecutor(max_workers=8) as pool:
        for result in pool.map(scan_one, list(index["files"].keys())):
            scanned += 1
            if result:
                files_hit += 1
                hits.extend(result)
                if len(hits) >= MAX_HITS or files_hit >= MAX_FILES:
                    break

    out = [
        "=" * 80,
        f"  🔍 RESULTADOS DA BUSCA VULCAN: {query!r}",
        f"  Ocorrências: {len(hits)} | Arquivos: {files_hit} | "
        f"Índice: {index['count']} arquivos ({time.time() - t0:.2f}s)",
        "  💡 Pressione [ENTER] em qualquer linha com 'arquivo:linha' para saltar!",
        "=" * 80, "",
    ]
    if not hits:
        out.append(f"  (Nenhum resultado encontrado para {query!r})")
    else:
        for rel, lineno, text in hits:
            out.append(f"   {(root / rel).as_posix()}:{lineno}: {text}")
        out.append("")

    tmp = out_path.with_suffix(".tmp")
    tmp.write_text("\n".join(out), encoding="utf-8")
    os.replace(tmp, out_path)  # atômico: o Lua nunca lê parcial


@lite_xl_group.command("bridge-install", help="🔌 Gera o mecanismo de acesso vulcan_search.cmd.")
def cmd_bridge_install():
    """Gera .cmd com o python ABSOLUTO — o bytecode compilado não depende de PATH/venv."""
    user_cfg = Path(os.environ.get("LITE_USERDIR",
                                   str(Path.home() / ".config" / "lite-xl")))
    dox_dir = user_cfg / ".doxoade"
    dox_dir.mkdir(parents=True, exist_ok=True)
    cmd_path = dox_dir / "vulcan_search.cmd"
    cmd_path.write_text(
        "@echo off\r\n"
        f'"{sys.executable}" -m doxoade lite-xl search-bridge '
        '--request "%~dp0search_request.txt"\r\n',
        encoding="ascii", errors="replace")
    click.echo(f"{Fore.GREEN}✔ Mecanismo de acesso instalado:{Fore.RESET} {cmd_path}")
    click.echo(f"   {Fore.CYAN}↳ Python absoluto: {sys.executable}{Fore.RESET}")

@lite_xl_group.command("trace-ghost", help="👻 Rastreia travamentos (Ghost Windows) no deploy de teste.")
def cmd_trace_ghost():
    """Analisa o log do Ghost Tracer para detectar travamentos de frame."""
    from .typhon_deploy import TyphonDeployEngine
    test_dir = TyphonDeployEngine._get_deploy_dir("test")
    trace_log = test_dir / ".doxoade" / "diagnostics" / "ghost_trace.txt"
    
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}👻 GHOST TRACER ANALYSIS{Style.RESET_ALL}")
    
    if not trace_log.exists():
        click.echo(f"{Fore.GREEN}✔ Nenhum travamento de frame (>50ms) detectado no último teste.{Fore.RESET}")
        return
        
    click.echo(f"{Fore.RED}⚠ TRAVAMENTOS DETECTADOS:{Fore.RESET}")
    lines = trace_log.read_text(encoding="utf-8").splitlines()
    for line in lines[-10:]: # Mostra os últimos 10 eventos
        click.echo(f"  {Fore.YELLOW}↳{Fore.RESET} {line}")
        
    click.echo(f"\n{Fore.LIGHTBLACK_EX}Dica: O módulo listado é o provável causador do congelamento.{Fore.RESET}")

@lite_xl_group.command("simulate-ghost", help="👻 Injeta travamentos de frame propositais para testar o Ghost Tracer.")
def cmd_simulate_ghost():
    """Executa o simulador de Ghost Window em ambiente 100% isolado."""
    from .ghost_simulator import run_ghost_simulation
    run_ghost_simulation()

@lite_xl_group.command("probe-process", help="🔬 Sonda automatizada de compatibilidade do binding C 'process' do Lite XL.")
def cmd_probe_process():
    """Executa a sonda empírica automatizada de subprocessos no sandbox."""
    try:
        from .runtime_process_probe import RuntimeProcessProbeEngine
        click.echo(f"\n{Fore.CYAN}⚡ Lançando Sonda Automatizada de Runtime...{Fore.RESET}")
        data = RuntimeProcessProbeEngine.run_probe()
        RuntimeProcessProbeEngine.render_report(data)
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context="cmd_probe_process", debug=True)
        click.echo(f"{Fore.RED}✖ Falha na sonda de processo: {e}{Fore.RESET}")
        sys.exit(1)

# ═══════════════════════════════════════════════════════════
# 🐉 TYPHON — Pipeline Supervisionado de Deploy
# ═══════════════════════════════════════════════════════════
from .typhon import TyphonEngine
@lite_xl_group.group("typhon", help="🐉 Pipeline supervisionado de deploy com auto-rollback.")
def typhon_group():
    """Typhon: O pai dos monstros. Deploy supervisionado com gates e rollback."""
    pass

lite_xl_group.add_command(typhon_doxly_group, "typhon")

@typhon_group.command("deploy", help="🐉 Deploy supervisionado do init de produção (com health gate obrigatório).")
@click.option("--force", is_flag=True, help="⚠️ Ignora o health gate e força o deploy (emergência).")
def cmd_typhon_deploy(force):
    """Executa o pipeline de deploy de produção."""
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🐉 TYPHON DEPLOY — Produção{Style.RESET_ALL}")
    if force:
        click.echo(f"  {Fore.YELLOW}⚠ --force ativo: o health gate será IGNORADO.{Fore.RESET}")
    click.echo()

    result = TyphonEngine.run_pipeline(skip_gate=force)

    for phase in result["phases"]:
        icon = f"{Fore.GREEN}✔{Fore.RESET}" if phase["ok"] else f"{Fore.RED}✖{Fore.RESET}"
        click.echo(f"  {icon} [{phase['name']}] {phase['msg'][:100]}")

    click.echo()
    if result["success"]:
        click.echo(f"  {Fore.GREEN}{Style.BRIGHT}✔ DEPLOY BEM-SUCEDIDO{Style.RESET_ALL}")
        click.echo(f"  {Fore.LIGHTBLACK_EX}Init promovido a estável.{Fore.RESET}\n")
    else:
        # 🩺 Renderiza o erro da fase que falhou como traceback
        failed_phase = next((p for p in result["phases"] if not p["ok"]), None)
        if failed_phase:
            _render_typhon_error(failed_phase["name"], failed_phase["msg"])
        click.echo(f"  {Fore.RED}{Style.BRIGHT}✖ DEPLOY FALHOU ({result['verdict']}){Style.RESET_ALL}")
        if result["verdict"] == "ABORTED_BY_GATE":
            click.echo(f"  {Fore.YELLOW}💡 Corrija os problemas ou use 'doxoade lite-xl typhon deploy --force' para ignorar.{Fore.RESET}\n")
        else:
            click.echo(f"  {Fore.YELLOW}💡 Use 'doxoade lite-xl typhon rollback' para restaurar.{Fore.RESET}\n")

def _render_typhon_error(phase_name: str, msg: str):
    """Formata erros do Typhon como traceback legível com snippet de código."""
    # click.echo(f"\n{Fore.RED}{Style.BRIGHT}{'═' * 70}{Style.RESET_ALL}")
    # click.echo(f"{Fore.RED}{Style.BRIGHT}  ✖ [{phase_name}] FALHA DETECTADA{Style.RESET_ALL}")
    # click.echo(f"{Fore.RED}{Style.BRIGHT}{'═' * 70}{Style.RESET_ALL}\n")

    print('\n' + Back.RED + f"[{phase_name}] FALHA DETECTADA".center(100) + Style.RESET_ALL)

    # ── Erro de compilação Lua ──
    if "Erro de compilação Lua" in msg or "lua54.exe" in msg:
        lua_err_match = re.search(r"lua54\.exe:\s*(.+?\.lua):(\d+):\s*(.+?)(?:\n|$)", msg)
        if lua_err_match:
            err_file, err_line, err_msg = lua_err_match.groups()
            short_file = Path(err_file).name
            err_line_no = int(err_line)
            click.echo(f"  {Fore.WHITE}🩺 CAUSA RAIZ:{Fore.RESET}")
            click.echo(f"    {Fore.WHITE}STATUS :{Fore.RESET} Erro de Sintaxe Lua")
            click.echo(f"    {Fore.WHITE}ARQUIVO:{Fore.RESET} {short_file}")
            click.echo(f"    {Fore.WHITE}LINHA  :{Fore.RESET} {err_line}")
            click.echo(f"    {Fore.WHITE}LAUDO  :{Fore.RESET} {Fore.RED}{err_msg.strip()}{Fore.RESET}")

            # 📍 SNIPPET DE CÓDIGO — usa o init.lua real (mesma numeração de linha)
            init_path = LiteXLEngine.get_init_lua_path()
            if init_path.exists():
                try:
                    src_lines = init_path.read_text(encoding="utf-8", errors="replace").splitlines()
                    start = max(0, err_line_no - 4)
                    end = min(len(src_lines), err_line_no + 3)
                    click.echo(f"\n  {Fore.CYAN}📍 CENA DO CRIME:{Fore.RESET}")
                    click.echo(f"    {Fore.CYAN}┌─ [{init_path.name}:{err_line_no}]{Fore.RESET}")
                    for idx in range(start, end):
                        ln = idx + 1
                        prefix = f"{Fore.RED}>>{Fore.RESET}" if ln == err_line_no else "  "
                        click.echo(f"    {prefix} {Fore.YELLOW}{ln:4d} |{Fore.RESET} {src_lines[idx]}")
                    click.echo(f"    {Fore.CYAN}└{'─' * 50}{Fore.RESET}")
                except Exception:
                    pass
        else:
            click.echo(f"  {Fore.RED}{msg}{Fore.RESET}")

    # ── Erro do Shadow Audit ──
    elif "Shadow Audit falhou" in msg:
        shadow_match = re.search(r"template[\\/](\d+_\w+\.lua):(\d+):\s*(.+?)(?:\n|$)", msg)
        prompt_match = re.search(r"prompt '([^']+)'", msg)
        if shadow_match:
            tmpl, line, err = shadow_match.groups()
            tmpl_line_no = int(line)
            click.echo(f"  {Fore.WHITE}🩺 CAUSA RAIZ:{Fore.RESET}")
            click.echo(f"    {Fore.WHITE}STATUS :{Fore.RESET} Shadow Audit — Simulação de Comando")
            click.echo(f"    {Fore.WHITE}TEMPLATE:{Fore.RESET} {tmpl}")
            click.echo(f"    {Fore.WHITE}LINHA  :{Fore.RESET} {line}")
            click.echo(f"    {Fore.WHITE}LAUDO  :{Fore.RESET} {Fore.RED}{err.strip()[:120]}{Fore.RESET}")
            if prompt_match:
                click.echo(f"    {Fore.WHITE}PROMPT :{Fore.RESET} {prompt_match.group(1)[:80]}")

            # 📍 SNIPPET DO TEMPLATE
            tmpl_path = LiteXLEngine.get_template_dir() / tmpl
            if tmpl_path.exists():
                try:
                    src_lines = tmpl_path.read_text(encoding="utf-8", errors="replace").splitlines()
                    start = max(0, tmpl_line_no - 4)
                    end = min(len(src_lines), tmpl_line_no + 3)
                    click.echo(f"\n  {Fore.CYAN}📍 CENA DO CRIME:{Fore.RESET}")
                    click.echo(f"    {Fore.CYAN}┌─ [{tmpl}:{tmpl_line_no}]{Fore.RESET}")
                    for idx in range(start, end):
                        ln = idx + 1
                        prefix = f"{Fore.RED}>>{Fore.RESET}" if ln == tmpl_line_no else "  "
                        click.echo(f"    {prefix} {Fore.YELLOW}{ln:4d} |{Fore.RESET} {src_lines[idx]}")
                    click.echo(f"    {Fore.CYAN}└{'─' * 50}{Fore.RESET}")
                except Exception:
                    pass
        else:
            click.echo(f"  {Fore.RED}{msg[:200]}{Fore.RESET}")

    else:
        click.echo(f"  {Fore.RED}{msg}{Fore.RESET}")
        
    click.echo(f"\n{Fore.RED}{Style.BRIGHT}{'_' * 100}{Style.RESET_ALL}\n")

@typhon_group.command("status")
def cmd_typhon_status():
    """Exibe o status do TYPHON: snapshot, último deploy, histórico."""
    status = TyphonEngine.get_status()
    click.echo(f"\n{Fore.MAGENTA}{Style.BRIGHT}🐉 TYPHON STATUS{Style.RESET_ALL}\n")
    click.echo(f"  init.lua:       {Fore.GREEN if status['init_lua_exists'] else Fore.RED}{status['init_lua_size']:,} bytes{Fore.RESET}")
    click.echo(f"  Snapshot:       {Fore.GREEN if status['stable_snapshot_exists'] else Fore.YELLOW}{status['stable_snapshot_size']:,} bytes{Fore.RESET}")
    click.echo(f"  Lite XL:        {Fore.GREEN if status['lite_xl_running'] else Fore.LIGHTBLACK_EX}{'rodando' if status['lite_xl_running'] else 'parado'}{Fore.RESET}")
    click.echo(f"  Deploys totais: {Fore.WHITE}{status['deploy_history_count']}{Fore.RESET}")

    if status["last_deploy"]:
        ld = status["last_deploy"]
        click.echo(f"\n  {Fore.CYAN}Último deploy:{Fore.RESET}")
        click.echo(f"    Timestamp:  {ld.get('timestamp', 'N/A')}")
        click.echo(f"    Boot time:  {ld.get('boot_time_ms', 0):.0f}ms")
        click.echo(f"    Init size:  {ld.get('init_size_bytes', 0):,} bytes")

    if status["recent_history"]:
        click.echo(f"\n  {Fore.CYAN}Histórico recente:{Fore.RESET}")
        for entry in status["recent_history"]:
            t = entry.get("type", "?")
            ts = entry.get("timestamp", "?")[:19]
            color = Fore.GREEN if "OK" in t else Fore.RED
            click.echo(f"    {color}• {t}{Fore.RESET} — {ts}")
    click.echo()

@typhon_group.command("rollback")
def cmd_typhon_rollback():
    """Rollback manual: restaura o init.lua a partir do snapshot estável."""
    ok, msg = TyphonEngine.rollback()
    if ok:
        click.echo(f"\n{Fore.GREEN}✔ {msg}{Fore.RESET}")
        click.echo(f"  {Fore.YELLOW}Execute 'doxoade lite-xl restart' para aplicar.{Fore.RESET}\n")
    else:
        click.echo(f"\n{Fore.RED}✖ {msg}{Fore.RESET}\n")

@typhon_group.command("test-deploy", help="🧪 Deploy de TESTE isolado no sandbox (não toca o init real).")
@click.option("--watch", "-w", default=5, show_default=True, help="Segundos de monitoramento do sandbox.")
def cmd_typhon_test_deploy(watch):
    """Executa o pipeline de test-deploy isolado no sandbox."""
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🧪 TYPHON TEST-DEPLOY — Sandbox Isolado{Style.RESET_ALL}")
    click.echo(f"  {Fore.LIGHTBLACK_EX}🛡️ O init.lua de produção NÃO será modificado.{Fore.RESET}\n")

    result = TyphonEngine.run_test_pipeline(watch_seconds=watch)

    for phase in result["phases"]:
        icon = f"{Fore.GREEN}✔{Fore.RESET}" if phase["ok"] else f"{Fore.RED}✖{Fore.RESET}"
        click.echo(f"  {icon} [{phase['name']}] {phase['msg']}")

    click.echo()
    if result["success"]:
        click.echo(f"  {Fore.GREEN}{Style.BRIGHT}✔ TEST-DEPLOY BEM-SUCEDIDO{Style.RESET_ALL}")
        click.echo(f"  {Fore.LIGHTBLACK_EX}Sandbox estável. Para promover a produção, use 'doxoade lite-xl typhon deploy'.{Fore.RESET}\n")
    else:
        click.echo(f"  {Fore.RED}{Style.BRIGHT}✖ TEST-DEPLOY FALHOU ({result['verdict']}){Style.RESET_ALL}")
        click.echo(f"  {Fore.YELLOW}💡 O init real permanece intacto. Corrija os problemas e tente novamente.{Fore.RESET}\n")

@lite_xl_group.command("pty-install", help="📦 Instala as dependências nativas do Terminal PTY (pywinpty).")
def cmd_pty_install():
    """Instala o pywinpty no ambiente virtual ativo para emulação ConPTY."""
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}📦 INSTALADOR DE DEPENDÊNCIAS DO TERMINAL PTY{Style.RESET_ALL}\n")
    if sys.platform != "win32":
        click.echo(f"{Fore.GREEN}✔ O sistema atual é Unix/POSIX (PTY nativo da biblioteca padrão). Nenhuma instalação necessária.{Fore.RESET}\n")
        return

    try:
        import winpty
        click.echo(f"{Fore.GREEN}✔ 'pywinpty' já está instalado e funcional neste Python:{Fore.RESET} {sys.executable}\n")
        return
    except ImportError:
        pass

    click.echo(f"  {Fore.YELLOW}⚠ A biblioteca 'pywinpty' não foi localizada no ambiente virtual.{Fore.RESET}")
    click.echo(f"  {Fore.WHITE}Interpretador:{Fore.RESET} {sys.executable}\n")

    if click.confirm("Deseja instalar 'pywinpty' agora via pip?", default=True):
        click.echo(f"\n{Fore.CYAN}⏳ Executando: pip install pywinpty...{Fore.RESET}")
        res = subprocess.run([sys.executable, "-m", "pip", "install", "pywinpty"])
        if res.returncode == 0:
            click.echo(f"\n{Fore.GREEN}✔ 'pywinpty' instalado com sucesso! O Terminal PTY já pode ser iniciado.{Fore.RESET}\n")
        else:
            click.echo(f"\n{Fore.RED}✖ Falha ao instalar via pip (Exit Code {res.returncode}). Tente manualmente: pip install pywinpty{Fore.RESET}\n")

@lite_xl_group.command("pty-probe", help="🔬 Roda o daemon PTY standalone para diagnóstico.")
@click.option("--shell", default="cmd", help="Shell alvo (cmd, powershell, bash).")
@click.option("--timeout", "-t", default=5.0, type=float, help="Timeout em segundos.")
def cmd_pty_probe(shell: str, timeout: float):
    """Executa o daemon do PTY fora do Lite XL para expor erros reais."""
    import tempfile, subprocess, sys
    from pathlib import Path
    
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🔬 PTY PROBE — Diagnóstico Standalone do Daemon{Style.RESET_ALL}\n")
    
    # Cria diretório temporário para IPC
    probe_dir = Path(tempfile.mkdtemp(prefix="dox_pty_probe_"))
    click.echo(f"  {Fore.WHITE}IPC dir:{Fore.RESET} {probe_dir}")
    click.echo(f"  {Fore.WHITE}Python :{Fore.RESET} {sys.executable}")
    click.echo(f"  {Fore.WHITE}Shell  :{Fore.RESET} {shell}")
    click.echo(f"  {Fore.WHITE}Timeout:{Fore.RESET} {timeout}s\n")
    
    # Verifica dependências
    click.echo(f"  {Fore.CYAN}[1/3] Verificando dependências...{Fore.RESET}")
    if sys.platform == "win32":
        try:
            import winpty
            click.echo(f"    {Fore.GREEN}✔ pywinpty instalado:{Fore.RESET} {winpty.__file__}")
        except ImportError:
            click.echo(f"    {Fore.RED}✖ pywinpty NÃO instalado{Fore.RESET}")
            click.echo(f"    {Fore.YELLOW}→ Execute: doxoade doxly pty-install{Fore.RESET}\n")
            return
    
    # Verifica se o módulo do daemon existe
    click.echo(f"  {Fore.CYAN}[2/3] Verificando módulo do daemon...{Fore.RESET}")
    try:
        from doxoade.tools.terminal_pty import pty_file_daemon
        click.echo(f"    {Fore.GREEN}✔ Módulo encontrado:{Fore.RESET} {pty_file_daemon.__file__}")
    except ImportError as e:
        click.echo(f"    {Fore.RED}✖ Módulo do daemon NÃO encontrado: {e}{Fore.RESET}")
        return
    
    # Roda o daemon
    click.echo(f"  {Fore.CYAN}[3/3] Executando daemon standalone...{Fore.RESET}")
    cmd = [
        sys.executable, "-m", "doxoade.tools.terminal_pty.pty_file_daemon",
        "--ipc-dir", str(probe_dir),
        "--shell", shell,
        "--cols", "80",
        "--rows", "24",
    ]
    click.echo(f"    {Fore.LIGHTBLACK_EX}Comando: {' '.join(cmd)}{Fore.RESET}\n")
    
    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        try:
            stdout, stderr = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            stdout, stderr = proc.communicate()
            click.echo(f"    {Fore.YELLOW}⏱ Timeout atingido — daemon provavelmente está OK (ficou rodando).{Fore.RESET}")
        
        click.echo(f"\n  {Fore.WHITE}Exit code:{Fore.RESET} {proc.returncode}")
        if stdout:
            click.echo(f"\n  {Fore.GREEN}STDOUT:{Fore.RESET}")
            for line in stdout.splitlines()[:30]:
                click.echo(f"    {line}")
        if stderr:
            click.echo(f"\n  {Fore.RED}STDERR:{Fore.RESET}")
            for line in stderr.splitlines()[:30]:
                click.echo(f"    {Fore.RED}{line}{Fore.RESET}")
        
        # Lê o status JSON se existir
        status_file = probe_dir / "pty_status.json"
        if status_file.exists():
            import json
            click.echo(f"\n  {Fore.CYAN}pty_status.json:{Fore.RESET}")
            data = json.loads(status_file.read_text(encoding="utf-8"))
            click.echo(f"    {json.dumps(data, indent=2, ensure_ascii=False)}")
        else:
            click.echo(f"\n  {Fore.YELLOW}⚠ pty_status.json não foi gerado.{Fore.RESET}")
            click.echo(f"    ↳ Isso indica que o daemon não chegou a escrever o status inicial.")
        
        click.echo(f"\n  {Fore.LIGHTBLACK_EX}Diretório de diagnóstico mantido: {probe_dir}{Fore.RESET}\n")
    except Exception as e:
        click.echo(f"  {Fore.RED}✖ Falha ao executar daemon: {e}{Fore.RESET}\n")

@lite_xl_group.command("canonical", help="🏛️ Abre o Lite XL no modo canônico isolado (Cofre).")
@click.option("--exorcise/--no-exorcise", default=True)
def cmd_canonical(exorcise):
    from .typhon_deploy import TyphonDeployEngine

    user_dir = LiteXLEngine.get_user_dir()
    target_dir = user_dir / ".doxoade" / "canonical_live"
    target_dir.mkdir(parents=True, exist_ok=True)
    target_doxoade = target_dir / ".doxoade"
    target_doxoade.mkdir(parents=True, exist_ok=True)
    target_init = target_dir / "init.lua"

    print(f"\n{Fore.CYAN}{Style.BRIGHT}🏛️ CANONICAL MODE — Lite XL Isolado{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}Userdir :{Fore.RESET} {target_dir}")
    print(f"  {Fore.WHITE}Init.lua:{Fore.RESET} {target_init}")
    print(f"  {Fore.LIGHTBLACK_EX}Sincronizando com os templates mais recentes...{Fore.RESET}")

    # 1. Sincroniza init: staging → cofre (fallback: raiz)
    try:
        staging_init = user_dir / ".doxoade" / "staging" / "init.lua"
        src_init = staging_init if staging_init.exists() else (user_dir / "init.lua")
        if src_init.exists():
            shutil.copy2(src_init, target_init)
            print(f"  {Fore.GREEN}✔ init.lua sincronizado ({src_init.parent.name}).{Fore.RESET}")
        else:
            print(f"  {Fore.YELLOW}⚠ Nenhum init.lua encontrado. Rode 'deploy staging' primeiro.{Fore.RESET}")
    except Exception as e:
        print(f"  {Fore.RED}✖ Falha ao sincronizar init.lua: {e}{Fore.RESET}")

    # 2. Infra mínima do cofre
    TyphonDeployEngine._sync_cofre_infra(user_dir, target_dir)

    # 3. Migra a sessão da raiz se o cofre ainda não tiver uma própria
    target_session = target_doxoade / "sovereign_session.lua"
    root_session = user_dir / ".doxoade" / "sovereign_session.lua"
    if not target_session.exists() and root_session.exists():
        try:
            shutil.copy2(root_session, target_session)
            print(f"  {Fore.CYAN}📋 Treeview raiz importada para o Cofre.{Fore.RESET}")
        except Exception:
            pass

    # 4. Exorcise instâncias antigas
    if exorcise:
        TyphonDeployEngine.exorcise_instances(wait_seconds=0.8)
        time.sleep(0.3)

    # 5. Arquiva stale (error.txt, session_log, blackbox)
    launch_ts = time.strftime("%Y%m%d_%H%M%S")
    diag_dir = target_doxoade / "diagnostics"
    diag_dir.mkdir(parents=True, exist_ok=True)
    for src, dst in (
        (target_dir / "error.txt", diag_dir / f"error_{launch_ts}.txt"),
        (target_dir / "session_log.txt", target_dir / "session_log.txt.bak"),
        (diag_dir / "flow_blackbox.txt", diag_dir / f"flow_blackbox_{launch_ts}.txt.bak"),
    ):
        if src.exists():
            try:
                if dst.exists():
                    dst.unlink()
                src.rename(dst)
                print(f"  {Fore.LIGHTBLACK_EX}🗄️  Stale arquivado: {src.name} → {dst.name}{Fore.RESET}")
            except Exception:
                pass

    # 6. ✅ CORRIGIDO: define exe, env e launch_time ANTES do _spawn_exe
    exe = LiteXLEngine.find_executable()
    if not exe:
        print(f"{Fore.RED}✖ Executável do Lite XL não encontrado.{Fore.RESET}\n")
        return

    env = os.environ.copy()
    env["DOXOADE_DEPLOY_MODE"] = "production"
    env["LITE_USERDIR"] = str(target_dir)
    env["XDG_CONFIG_HOME"] = str(target_dir.parent)
    launch_time = time.time()

    # 7. Launch único via _spawn_exe (com fallback UAC/WinError 740)
    try:
        pid, proc = TyphonDeployEngine._spawn_exe(exe, env, target_dir)
    except Exception as e:
        print(f"{Fore.RED}✖ Falha ao iniciar: {e}{Fore.RESET}\n")
        return

    if pid and pid > 0:
        try:
            (target_dir / ".production.pid").write_text(str(pid), encoding="utf-8")
        except Exception:
            pass

    print(f"\n{Fore.GREEN}✔ Lite XL CANÔNICO ISOLADO iniciado (PID: {pid}){Fore.RESET}")
    print(f"{Fore.LIGHTBLACK_EX}  Userdir: {target_dir}{Fore.RESET}")
    print(f"{Fore.LIGHTBLACK_EX}  ⏳ Aguardando session_log.txt do cofre (até 6s)...{Fore.RESET}")

    # 8. Confirmação de boot
    sess = target_dir / "session_log.txt"
    boot_ok = False
    deadline = time.time() + 6.0
    while time.time() < deadline:
        try:
            if sess.exists() and sess.stat().st_mtime >= launch_time - 1:
                boot_ok = True
                break
        except OSError:
            pass
        if proc is not None and proc.poll() is not None:
            break
        time.sleep(0.3)

    if boot_ok:
        print(f"{Fore.GREEN}  ✔ Boot confirmado: header gravou log no cofre.{Fore.RESET}\n")
    elif pid == 0:
        print(f"{Fore.YELLOW}  ⚠ Launch elevado: valide o boot com: doxoade doxly log -m canonical{Fore.RESET}\n")
    else:
        print(f"{Fore.YELLOW}  ⚠ Boot não confirmado em 6s. Investigue: doxoade doxly log -m canonical{Fore.RESET}\n")

@lite_xl_group.command("diagnose-init", help="🔬 Compara init.lua de test vs production e identifica divergências.")
def cmd_diagnose_init():
    from .lite_xl_paths import LiteXLPaths
    import hashlib
    import difflib

    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🔬 DIAGNÓSTICO EMPÍRICO DE INIT.LUA{Style.RESET_ALL}\n")

    user_dir = LiteXLPaths.get_user_dir()
    test_dir = user_dir / ".doxoade" / "test_deploy"

    prod_init = user_dir / "init.lua"
    test_init = test_dir / "init.lua"

    # 1. Verifica existência e tamanho
    prod_size = prod_init.stat().st_size if prod_init.exists() else 0
    test_size = test_init.stat().st_size if test_init.exists() else 0

    click.echo(f"  {Fore.WHITE}PRODUCTION:{Fore.RESET} {prod_init}")
    click.echo(f"    • Tamanho: {prod_size:,} bytes")
    click.echo(f"    • Existe: {Fore.GREEN if prod_init.exists() else Fore.RED}{prod_init.exists()}{Fore.RESET}")

    click.echo(f"\n  {Fore.WHITE}TEST:{Fore.RESET} {test_init}")
    click.echo(f"    • Tamanho: {test_size:,} bytes")
    click.echo(f"    • Existe: {Fore.GREEN if test_init.exists() else Fore.RED}{test_init.exists()}{Fore.RESET}")

    if not prod_init.exists() or not test_init.exists():
        click.echo(f"\n{Fore.RED}✖ Um dos init.lua está ausente. Não é possível comparar.{Fore.RESET}")
        return

    # 2. Compara binário (AOT vs plain)
    prod_bytes = prod_init.read_bytes()
    test_bytes = test_init.read_bytes()

    prod_is_bytecode = prod_bytes.startswith(b"\x1bLua")
    test_is_bytecode = test_bytes.startswith(b"\x1bLua")

    click.echo(f"\n  {Fore.WHITE}Tipo de arquivo:{Fore.RESET}")
    click.echo(f"    • PRODUCTION: {Fore.GREEN if prod_is_bytecode else Fore.YELLOW}{'AOT Bytecode' if prod_is_bytecode else 'Plain Text'}{Fore.RESET}")
    click.echo(f"    • TEST:       {Fore.GREEN if test_is_bytecode else Fore.YELLOW}{'AOT Bytecode' if test_is_bytecode else 'Plain Text'}{Fore.RESET}")

    # 3. Hash SHA256
    prod_hash = hashlib.sha256(prod_bytes).hexdigest()[:16]
    test_hash = hashlib.sha256(test_bytes).hexdigest()[:16]
    click.echo(f"\n  {Fore.WHITE}SHA256 (16 chars):{Fore.RESET}")
    click.echo(f"    • PRODUCTION: {prod_hash}")
    click.echo(f"    • TEST:       {test_hash}")
    click.echo(f"    • Iguais? {Fore.GREEN if prod_hash == test_hash else Fore.RED}{(prod_hash == test_hash)}{Fore.RESET}")

    # 4. Se ambos plain, comparar texto
    if not prod_is_bytecode and not test_is_bytecode:
        click.echo(f"\n  {Fore.CYAN}Comparando texto (ambos plain)...{Fore.RESET}")
        prod_text = prod_bytes.decode("utf-8", errors="replace")
        test_text = test_bytes.decode("utf-8", errors="replace")

        prod_lines = prod_text.splitlines()
        test_lines = test_text.splitlines()

        if prod_lines == test_lines:
            click.echo(f"    {Fore.GREEN}✔ Ambos init.lua são idênticos!{Fore.RESET}")
        else:
            click.echo(f"    {Fore.YELLOW}⚠ Divergências detectadas. Diff:{Fore.RESET}")
            diff = list(difflib.unified_diff(prod_lines, test_lines, "production", "test", lineterm=""))
            for line in diff[:40]:
                if line.startswith("+"):
                    click.echo(f"    {Fore.GREEN}{line}{Fore.RESET}")
                elif line.startswith("-"):
                    click.echo(f"    {Fore.RED}{line}{Fore.RESET}")
                else:
                    click.echo(f"    {Fore.WHITE}{line}{Fore.RESET}")

    # 5. Se um é bytecode e outro é plain, decompilar o bytecode
    if prod_is_bytecode and not test_is_bytecode:
        click.echo(f"\n  {Fore.YELLOW}⚠ PRODUCTION é bytecode, TEST é plain.{Fore.RESET}")
        click.echo(f"    Isso significa que os dois init.lua são gerados de forma diferente.")
    elif test_is_bytecode and not prod_is_bytecode:
        click.echo(f"\n  {Fore.YELLOW}⚠ TEST é bytecode, PRODUCTION é plain.{Fore.RESET}")
        click.echo(f"    {Fore.RED}PROBLEMA IDENTIFICADO:{Fore.RESET} Produção não está usando AOT!")

    # 6. Verifica se contém os templates-chave
    click.echo(f"\n  {Fore.CYAN}Verificação de templates-chave (busca no conteúdo):{Fore.RESET}")
    prod_lower = prod_bytes.decode("utf-8", errors="replace").lower() if not prod_is_bytecode else ""
    test_lower = test_bytes.decode("utf-8", errors="replace").lower() if not test_is_bytecode else ""

    for template_key in ["05_split_mover", "doxoade:toggle-split-orientation", "doxoade:move-tab-to-opposite-panel"]:
        in_prod = template_key.lower() in prod_lower if not prod_is_bytecode else "N/A (bytecode)"
        in_test = template_key.lower() in test_lower if not test_is_bytecode else "N/A (bytecode)"
        click.echo(f"    • {template_key}:")
        click.echo(f"        PRODUCTION: {in_prod}")
        click.echo(f"        TEST:       {in_test}")

    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}📊 CONCLUSÃO:{Style.RESET_ALL}")
    if prod_hash == test_hash:
        click.echo(f"  {Fore.GREEN}✔ Os dois init.lua são idênticos. O problema está no ambiente de execução (session, user_settings).{Fore.RESET}")
    elif prod_is_bytecode != test_is_bytecode:
        click.echo(f"  {Fore.RED}✖ Init.lua gerados com formatos diferentes (AOT vs plain).{Fore.RESET}")
        click.echo(f"  {Fore.YELLOW}💡 Alinhar os pipelines de geração.{Fore.RESET}")
    else:
        click.echo(f"  {Fore.YELLOW}⚠ Init.lua diferem no conteúdo. Verificar diff acima.{Fore.RESET}")

    click.echo()

@lite_xl_group.command("clear", help="🧹 Limpa caches, logs, testes e lixo do Lite XL e Doxoade.")
@click.option("--mode", "-m", type=click.Choice(["all", "production", "test", "sandbox"]), default="all", help="Ambiente a limpar (Padrão: all).")
@click.option("--deep", "-d", is_flag=True, help="Limpeza profunda (remove sessões, workspaces e caches Python).")
def cmd_clear(mode, deep):
    """Saneamento cross-platform de ambientes, caches e logs."""
    import shutil
    from .lite_xl_paths import LiteXLPaths
    
    user_dir = LiteXLPaths.get_user_dir()
    sandbox_dir = LiteXLEngine.get_sandbox_dir()
    test_dir = user_dir / ".doxoade" / "test_deploy"
    proj_root = Path.cwd()
    
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🧹 DOXLY CLEAR — Saneamento de Ambientes{Style.RESET_ALL}\n")
    
    cleared_count = 0
    
    def safe_rmtree(path: Path, desc: str):
        nonlocal cleared_count
        if path.exists():
            try:
                shutil.rmtree(path)
                click.echo(f"  {Fore.GREEN}✔{Fore.RESET} {desc}: {path}")
                cleared_count += 1
            except Exception as e:
                click.echo(f"  {Fore.RED}✖{Fore.RESET} Falha ao remover {path}: {e}")
                
    def safe_unlink(path: Path, desc: str):
        nonlocal cleared_count
        if path.exists():
            try:
                path.unlink()
                click.echo(f"  {Fore.GREEN}✔{Fore.RESET} {desc}: {path.name}")
                cleared_count += 1
            except Exception:
                pass

    # 1. Limpeza de Caches Python (__pycache__ e .pyc)
    click.echo(f"  {Fore.YELLOW}Limpando caches Python...{Fore.RESET}")
    for pycache in proj_root.rglob("__pycache__"):
        safe_rmtree(pycache, "pycache")
    for pyc in proj_root.rglob("*.pyc"):
        safe_unlink(pyc, "pyc")

    # 2. Limpeza de Logs e Diagnostics
    if mode in ("all", "production"):
        click.echo(f"\n  {Fore.YELLOW}Limpando Production...{Fore.RESET}")
        safe_unlink(user_dir / "session_log.txt", "session_log")
        safe_unlink(user_dir / "error.txt", "error_txt")
        safe_rmtree(user_dir / ".doxoade" / "diagnostics", "diagnostics")
        safe_rmtree(user_dir / ".doxoade" / "api_guard", "api_guard")
        if deep:
            safe_unlink(user_dir / "session.lua", "session_lua")
            safe_rmtree(user_dir / "ws", "workspace")

    if mode in ("all", "test"):
        click.echo(f"\n  {Fore.YELLOW}Limpando Test Deploy...{Fore.RESET}")
        safe_rmtree(test_dir, "test_deploy")

    if mode in ("all", "sandbox"):
        click.echo(f"\n  {Fore.YELLOW}Limpando Sandbox...{Fore.RESET}")
        safe_rmtree(sandbox_dir, "sandbox")

    click.echo(f"\n{Fore.GREEN}{Style.BRIGHT}✔ Saneamento concluído. {cleared_count} itens limpos.{Style.RESET_ALL}\n")

@lite_xl_group.command("radar-keys", help="🎯 Radar Forense de Teclado: Detecta colisões, snippets da linha e sugere alternativas.")
@click.argument("query", required=False, default="")
@click.option("--collisions-only", "-c", is_flag=True, help="Exibe apenas teclas com conflito direto.")
@click.option("--snippets", "-s", is_flag=True, default=True, help="Exibe os snippets do código onde a colisão ocorreu.")
@click.option("--matrix", "-m", is_flag=True, help="Exibe a matriz completa de combinações para a tecla informada.")
def cmd_radar_keys(query: str, collisions_only: bool, snippets: bool, matrix: bool):
    from .keymap_radar import KeymapRadar

    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🎯 RADAR FORENSE DE KEYMAPS & ANÁLISE DE INTERFERÊNCIA{Style.RESET_ALL}\n")
    
    by_key, by_cmd, registered_commands = KeymapRadar.scan_templates()
    collisions = KeymapRadar.find_collisions(by_key, registered_commands)
    
    # Se pediu lista de colisões ou não passou query
    if collisions_only or (not query and not matrix):
        click.echo(f"  {Fore.WHITE}Total de Teclas Parseadas:{Fore.RESET} {Fore.CYAN}{len(by_key)}{Fore.RESET}")
        click.echo(f"  {Fore.WHITE}Conflitos Detectados:{Fore.RESET} {Fore.RED if collisions else Fore.GREEN}{len(collisions)}{Fore.RESET}\n")
        
        if collisions:
            click.echo(f"{Fore.RED}{Style.BRIGHT}🚨 RELATÓRIO CIRÚRGICO DE COLISÕES:{Style.RESET_ALL}\n")
            for idx, col in enumerate(collisions, 1):
                badge_col = Fore.RED if col["severity"] == "CRITICAL" else Fore.YELLOW
                click.echo(f"  [{idx}] {badge_col}[{col['type']}]{Fore.RESET} Tecla: {Fore.WHITE}{Style.BRIGHT}{col['key']}{Style.RESET_ALL}")
                click.echo(f"      {Fore.LIGHTBLACK_EX}↳ {col['message']}{Fore.RESET}")
                
                # Exibe sugestões livres
                alternatives = KeymapRadar.find_free_alternatives(col["key"], by_key)
                if alternatives:
                    alt_preview = ", ".join(f"{Fore.GREEN}{a}{Fore.RESET}" for a in alternatives[:3])
                    click.echo(f"      💡 {Fore.WHITE}Alternativas 100% Livres para '{col['key']}':{Fore.RESET} {alt_preview}")
                
                click.echo()
                # Snippets forenses de cada arquivo culpado
                if snippets:
                    for e in col["entries"]:
                        click.echo(f"      {Fore.CYAN}📍 [{e['template']}:{e['line']}]{Fore.RESET} ➔ {Fore.YELLOW}{e['command']}{Fore.RESET}")
                        snips = KeymapRadar.get_code_snippet(e["path"], e["line"], radius=1)
                        click.echo(f"         {Fore.LIGHTBLACK_EX}┌{'─' * 60}{Fore.RESET}")
                        for ln, is_target, code_line in snips:
                            prefix = f"{Fore.RED}>>{Fore.RESET}" if is_target else "  "
                            color = Fore.YELLOW if is_target else Fore.WHITE
                            click.echo(f"         {prefix} {color}{ln:4d} | {code_line}{Fore.RESET}")
                        click.echo(f"         {Fore.LIGHTBLACK_EX}└{'─' * 60}{Fore.RESET}\n")
            return

    # Busca específica (ex: 'ctrl+l', 'split', 'd')
    if query:
        query_norm = KeymapRadar.normalize_chord(query)
        hits_by_key = [e for k, entries in by_key.items() if query_norm in k or query.lower() in k for e in entries]
        hits_by_cmd = [e for c, entries in by_cmd.items() if query.lower() in c.lower() for e in entries]
        
        all_hits = hits_by_key + hits_by_cmd
        click.echo(f"{Fore.WHITE}🔍 Resultados da busca por '{Fore.YELLOW}{query}{Fore.WHITE}' ({len(all_hits)} ocorrências):{Fore.RESET}\n")
        
        for h in all_hits:
            is_valid_cmd = h["command"] in registered_commands or "root:" in h["command"] or "doc:" in h["command"]
            valid_badge = f"{Fore.GREEN}✔ VÁLIDO{Fore.RESET}" if is_valid_cmd else f"{Fore.RED}⚠ NÃO DECLARADO{Fore.RESET}"
            click.echo(f"  [{Fore.GREEN}{h['normalized_key']:<22}{Fore.RESET}] ➔ {Fore.CYAN}{h['command']:<36}{Fore.RESET} {valid_badge}")
            click.echo(f"     ↳ {Fore.LIGHTBLACK_EX}{h['template']}:{h['line']}{Fore.RESET} | {Fore.WHITE}{h['code']}{Fore.RESET}\n")

    # Matriz completa de combinações QWERTY se requisitado
    if matrix:
        search_key = query.strip().lower() if query else "l"
        if "+" in search_key:
            search_key = search_key.split("+")[-1]
            
        radar_results = KeymapRadar.generate_matrix_radar(search_key, by_key)
        click.echo(f"{Fore.CYAN}{Style.BRIGHT}🗺️  MATRIZ DE COMBINAÇÕES QWERTY PARA '{search_key.upper()}':{Style.RESET_ALL}\n")
        for item in radar_results:
            chord = item["chord"]
            status = item["status"]
            if status == "FREE":
                badge = f"{Fore.LIGHTBLACK_EX}[LIVRE]     {Fore.RESET}"
                cmd_desc = f"{Fore.LIGHTBLACK_EX}(Disponível){Fore.RESET}"
            elif status == "BOUND":
                badge = f"{Fore.GREEN}[OCUPADO]   {Fore.RESET}"
                cmd_desc = f"{Fore.CYAN}{item['entries'][0]['command']}{Fore.RESET} ({item['entries'][0]['template']}:{item['entries'][0]['line']})"
            else:
                badge = f"{Fore.RED}[CONFLITO]  {Fore.RESET}"
                cmd_desc = f"{Fore.RED}{len(item['entries'])} comandos disputam esta tecla!{Fore.RESET}"
            click.echo(f"   {badge} {Style.BRIGHT}{chord:<22}{Style.RESET_ALL} ➔ {cmd_desc}")
        click.echo()

from .cmd_doxly_flow import cmd_flow
lite_xl_group.add_command(cmd_flow)

@lite_xl_group.command("shortcuts", help="🖥️ Cria apenas o atalho do Doxly Launcher no Menu Iniciar.")
def cmd_shortcuts():
    import sys, os, subprocess
    from pathlib import Path
    from doxoade.tools.doxcolors import Fore, Style
    from .engine_lite_xl import LiteXLEngine

    if sys.platform != "win32":
        click.echo(f"{Fore.YELLOW}⚠ Disponível apenas no Windows.{Fore.RESET}\n")
        return

    exe = LiteXLEngine.find_executable()
    if not exe:
        click.echo(f"{Fore.RED}✖ Executável do Lite XL não encontrado.{Fore.RESET}\n")
        return

    py_exe = sys.executable
    doxoade_exe = Path(py_exe).parent / "doxoade.exe"
    if doxoade_exe.exists():
        target = str(doxoade_exe)
        args_prefix = ""
    else:
        target = py_exe
        args_prefix = "-m doxoade "

    programs_dir = Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs"
    
    # ── CONVERSÃO DA LOGO PNG PARA ICO ──
    assets_dir = LiteXLEngine.get_template_dir().parent / "assets"
    png_logo = assets_dir / "logo.png"
    ico_logo = assets_dir / "logo.ico"
    
    if png_logo.exists() and not ico_logo.exists():
        try:
            from PIL import Image
            img = Image.open(png_logo)
            img.save(ico_logo, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
            click.echo(f"  {Fore.GREEN}✔{Fore.RESET} Logo convertida para ICO: {ico_logo.name}")
        except Exception as e:
            click.echo(f"  {Fore.YELLOW}⚠ Falha ao converter logo: {e}{Fore.RESET}")

    final_icon = str(ico_logo) if ico_logo.exists() else str(exe)

    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🖥️  GERANDO ATALHOS WINDOWS{Style.RESET_ALL}")
    
    # ── ATALHO DO LAUNCHER ──
    lnk_path = programs_dir / "Doxly - Launcher.lnk"
    full_args = f"{args_prefix}doxly deploy menu"
    
    ps_script = f'''
$WshShell = New-Object -ComObject WScript.Shell
$sc = $WshShell.CreateShortcut("{lnk_path}")
$sc.TargetPath = "cmd.exe"
$sc.Arguments = '/c "{target}" {full_args} & echo. & pause'
$sc.WorkingDirectory = "{Path.cwd()}"
$sc.IconLocation = "{final_icon}"
$sc.Description = "Doxly Launcher"
$sc.Save()
'''
    try:
        result = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True)
        if result.returncode == 0 and lnk_path.exists():
            click.echo(f"  {Fore.GREEN}✔{Fore.RESET} Doxly - Launcher")
        else:
            click.echo(f"  {Fore.RED}✖{Fore.RESET} Falha ao criar Launcher: {result.stderr.strip()[:80]}")
    except Exception as e:
        click.echo(f"  {Fore.RED}✖{Fore.RESET} Erro: {e}")

    # ✅ Força a atualização do cache de ícones do Windows
    subprocess.run(["ie4uinit.exe", "-show"], capture_output=True)

    click.echo(f"\n{Fore.GREEN}{Style.BRIGHT}✔ Launcher criado com sucesso!{Style.RESET_ALL}")
    click.echo(f"  {Fore.LIGHTBLACK_EX}Se o ícone ainda não atualizou, desfixe o antigo da barra de tarefas e fixe o novo.{Fore.RESET}\n")


@lite_xl_group.command("tray", help="🐺 Inicia o Doxly Tray Icon na Bandeja do Sistema.")
def cmd_tray():
    try:
        from .doxly_tray import start_tray
        start_tray()
    except ImportError:
        click.echo(f"{Fore.RED}✖ Biblioteca 'pystray' não encontrada.{Fore.RESET}")
        click.echo(f"  Instale com: {Fore.CYAN}pip install pystray Pillow{Fore.RESET}")

from .cmd_doxly_flow import cmd_flow
lite_xl_group.add_command(cmd_flow)


# ═══════════════════════════════════════════════════════════════════════
# 🛡️ LEAP KVM — CLI VERIFY-ONLY (ProDeNov 1.2.1)
# Templates Lua apenas LEEM estado. Estes comandos são o ÚNICO caminho
# legítimo para escrever leap_state.json a partir do terminal.
# ═══════════════════════════════════════════════════════════════════════

def _leap_state_path() -> Path:
    home = Path(os.environ.get("USERPROFILE") or os.environ.get("HOME") or ".")
    return home / ".doxoade" / "leap_state.json"


def _read_leap_state() -> dict:
    p = _leap_state_path()
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}


def _write_leap_state(active: bool, mode: str, target: str, server_ip: str, sysutils_bin: str = "") -> bool:
    p = _leap_state_path()
    try:
        data = _read_leap_state()
        data["active"] = active
        data["mode"] = mode
        data["target"] = target
        data["server_ip"] = server_ip
        data["port"] = data.get("port", 24800)
        if sysutils_bin:
            data["sysutils_bin"] = sysutils_bin
        data["updated_at"] = int(time.time())
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        return True
    except Exception as e:
        click.echo(f"{Fore.RED}✖ Falha ao gravar leap_state: {e}{Fore.RESET}")
        return False


@lite_xl_group.command("leap-status", help="🛡️ Verifica estado do Leap KVM (read-only, não altera nada).")
def cmd_leap_status():
    p = _leap_state_path()
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🛡️ LEAP KVM — STATUS (verificação read-only){Style.RESET_ALL}\n")
    if not p.exists():
        click.echo(f"  {Fore.YELLOW}⚠ Arquivo não existe: {p}{Fore.RESET}")
        click.echo(f"  {Fore.LIGHTBLACK_EX}Leap nunca foi ativado ou foi limpo.{Fore.RESET}\n")
        return
    data = _read_leap_state()
    if not data:
        click.echo(f"  {Fore.RED}✖ Arquivo corrompido/ilegível.{Fore.RESET}\n")
        return

    active = data.get("active", False)
    status_str = f"{Fore.GREEN}ATIVO{Fore.RESET}" if active else f"{Fore.LIGHTBLACK_EX}INATIVO{Fore.RESET}"
    click.echo(f"  {Fore.WHITE}Estado  :{Fore.RESET} {status_str}")
    click.echo(f"  {Fore.WHITE}Modo    :{Fore.RESET} {data.get('mode', 'idle')}")
    if active:
        if data.get("target"):
            click.echo(f"  {Fore.WHITE}Target  :{Fore.RESET} {data['target']}")
        if data.get("server_ip"):
            click.echo(f"  {Fore.WHITE}Server  :{Fore.RESET} {data['server_ip']}:{data.get('port', 24800)}")
    if data.get("sysutils_bin"):
        click.echo(f"  {Fore.WHITE}Bin     :{Fore.RESET} {data['sysutils_bin']}")
    ts = data.get("updated_at", 0)
    if ts:
        try:
            click.echo(f"  {Fore.WHITE}Updated :{Fore.RESET} {datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')}")
        except Exception:
            pass
    click.echo()


@lite_xl_group.command("leap-on", help="🛡️ Liga Leap KVM explicitamente (host ou client).")
@click.option("--mode", "-m", type=click.Choice(["host", "client"]), default="host")
@click.option("--target", "-t", default="bluebaby", help="Target (modo host).")
@click.option("--server-ip", default="192.168.18.52", help="IP do servidor (modo client).")
@click.option("--yes", "-y", is_flag=True)
def cmd_leap_on(mode, target, server_ip, yes):
    if not yes and not click.confirm(f"Ligar Leap KVM em modo {mode}?", default=False):
        return
    click.echo(f"\n{Fore.CYAN}Ligando Leap KVM ({mode})...{Fore.RESET}")

    # Executa sysutils
    try:
        if mode == "host":
            subprocess.run(
                ["sysutils", "leap", "host", target, "right", "24800"],
                capture_output=True, timeout=8, check=False,
            )
        else:
            subprocess.run(
                ["sysutils", "leap", "join", server_ip, "right", "24800"],
                capture_output=True, timeout=8, check=False,
            )
    except FileNotFoundError:
        click.echo(f"{Fore.YELLOW}⚠ 'sysutils' não encontrado no PATH. State será gravado mesmo assim.{Fore.RESET}")
    except Exception as e:
        click.echo(f"{Fore.YELLOW}⚠ sysutils falhou: {e}. State será gravado mesmo assim.{Fore.RESET}")

    if _write_leap_state(True, mode, target if mode == "host" else "", server_ip):
        click.echo(f"{Fore.GREEN}✔ Leap KVM ligado (mode={mode}).{Fore.RESET}\n")


@lite_xl_group.command("leap-off", help="🛡️ Desliga Leap KVM explicitamente.")
@click.option("--yes", "-y", is_flag=True)
def cmd_leap_off(yes):
    if not yes and not click.confirm("Desligar Leap KVM?", default=False):
        return
    click.echo(f"\n{Fore.CYAN}Desligando Leap KVM...{Fore.RESET}")
    try:
        subprocess.run(["sysutils", "leap", "stop"], capture_output=True, timeout=8, check=False)
    except FileNotFoundError:
        click.echo(f"{Fore.YELLOW}⚠ 'sysutils' não encontrado no PATH. State será gravado mesmo assim.{Fore.RESET}")
    except Exception as e:
        click.echo(f"{Fore.YELLOW}⚠ sysutils falhou: {e}. State será gravado mesmo assim.{Fore.RESET}")

    data = _read_leap_state()
    if _write_leap_state(False, "idle", "", data.get("server_ip", "192.168.18.52")):
        click.echo(f"{Fore.GREEN}✔ Leap KVM desligado.{Fore.RESET}\n")

# ─────────────────────────────────────────────────────────────────────
# Alias top-level: 'doxoade doxly reset <mode>'
# Inserido AQUI (fim do arquivo) porque 'lite_xl_group' e 'deploy_group'
# já estão definidos. try/except garante que o import do módulo NUNCA
# é derrubado se 'reset' estiver ausente (FIX 1/2 não aplicados).
# ─────────────────────────────────────────────────────────────────────
try:
    if hasattr(deploy_group, "commands") and "reset" in deploy_group.commands:
        lite_xl_group.add_command(deploy_group.commands["reset"])
except Exception:
    pass

@lite_xl_group.group("audio", help="🔊 Feedback sonoro do Doxly (daemon procedural).")
def audio_group(): pass

@audio_group.command("test", help="Toca um chime de teste imediatamente.")
@click.argument("event", default="test")
def cmd_audio_test(event):
    from doxoade.tools.audio_systems.audio_daemon import Daemon
    d = Daemon()
    wav = d._wav_for(event)
    click.echo(f"  WAV: {len(wav):,} bytes | player: {d.player.kind}")
    ok = d.player.play(wav, block=True)
    if ok:
        click.echo(f"{Fore.GREEN}✔ Som '{event}' reproduzido via {d.player.played_via}.{Fore.RESET}")
    else:
        click.echo(f"{Fore.RED}✖ Falha total de playback. Último erro: {d.player.last_error}{Fore.RESET}")

@audio_group.command("status", help="Estado do daemon, player e config.")
def cmd_audio_status():
    from doxoade.tools.audio_systems import daemon_alive, home_dox
    import json as _j
    hb = home_dox() / "audio_heartbeat.json"
    alive = daemon_alive()
    data = {}
    from doxoade.tools.audio_systems import daemon_stale
    ver = data.get("ver", "1.0/1.1 (antigo)")
    click.echo(f"  Versão cód. : {Fore.WHITE}{ver}{Fore.RESET}")
    if daemon_stale():
        click.echo(f"  {Fore.RED}⚠ DAEMON STALE: rode 'doxoade doxly audio restart'.{Fore.RESET}")
    if hb.exists():
        try: data = _j.loads(hb.read_text(encoding="utf-8"))
        except Exception: pass
    click.echo(f"\n{Fore.CYAN}🔊 DOXLY AUDIO STATUS{Fore.RESET}")
    click.echo(f"  Daemon    : {Fore.GREEN if alive else Fore.RED}{'VIVO' if alive else 'PARADO'}{Fore.RESET}")
    click.echo(f"  Player    : {Fore.WHITE}{data.get('player', '?')}{Fore.RESET}")
    click.echo(f"  Último som: {Fore.WHITE}{data.get('played_via') or 'nenhum ainda'}{Fore.RESET}")
    cfg = home_dox() / "audio_config.json"
    if cfg.exists():
        click.echo(f"  Config    : {cfg.read_text(encoding='utf-8')}")
    click.echo()

@audio_group.command("play", help="Toca evento, sequência 'f,d,g;f,d,g' ou caminho .wav.")
@click.argument("spec")
@click.option("--volume", "-v", type=int, default=None)
def cmd_audio_play(spec, volume):
    from doxoade.tools.audio_systems import play
    if "," in spec and not spec.lower().endswith(".wav"):
        seq = [list(map(float, g.split(","))) for g in spec.split(";")]
        play(seq)
    else:
        play(spec, volume=volume)
    click.echo(f"{Fore.GREEN}✔ Enviado à fila de áudio.{Fore.RESET}")

@audio_group.command("reg", help="Registra evento custom: reg NOME 'f,d,g;...' ou reg NOME som.wav")
@click.argument("name")
@click.argument("spec")
def cmd_audio_reg(name, spec):
    from doxoade.tools.audio_systems import register
    if spec.lower().endswith(".wav"):
        ok = register(name, spec)
    else:
        seq = [list(map(float, g.split(","))) for g in spec.split(";")]
        ok = register(name, seq)
    click.echo(f"{Fore.GREEN}✔ Evento '%s' registrado.{Fore.RESET}" % name if ok
               else f"{Fore.RED}✖ Falha ao registrar.{Fore.RESET}")

@audio_group.command("vol", help="Ajusta o volume global (0-100).")
@click.argument("value", type=int)
def cmd_audio_vol(value):
    from doxoade.tools.audio_systems import tune
    tune(volume=value)
    click.echo(f"{Fore.GREEN}✔ Volume: {value}%.{Fore.RESET}")

@audio_group.command("restart", help="🔄 Reinicia o daemon carregando o código atual do disco.")
def cmd_audio_restart():
    from doxoade.tools.audio_systems import restart_daemon, emit
    ok, reason = restart_daemon()
    if ok:
        emit("test")
        click.echo(f"{Fore.GREEN}✔ Daemon reiniciado (código fresco) + chime de teste enviado.{Fore.RESET}")
    else:
        click.echo(f"{Fore.RED}✖ Falha ao reiniciar: {reason}{Fore.RESET}")
        click.echo(f"{Fore.YELLOW}  Dica: rode 'python -m doxoade.tools.audio_systems.audio_daemon --once test'{Fore.RESET}")
        click.echo(f"{Fore.YELLOW}        para ver o erro real do daemon.{Fore.RESET}")

@audio_group.command("diagnose", help="🔬 Diagnóstico completo do subsistema de áudio.")
@click.option("--daemon", is_flag=True, help="Inclui auto-teste interno do daemon.")
def cmd_audio_diagnose(daemon):
    from doxoade.tools.audio_systems import run_diagnostics
    
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🔬 DOXLY AUDIO — DIAGNÓSTICO{Style.RESET_ALL}\n")
    
    # Diagnóstico da API pública
    diag = run_diagnostics(verbose=True)
    
    if daemon:
        click.echo(f"\n{Fore.CYAN}🔬 Teste interno do daemon:{Fore.RESET}\n")
        from doxoade.tools.audio_systems.audio_daemon import run_self_test
        diag2 = run_self_test(verbose=True)
        diag["ok"] = diag["ok"] and diag2["ok"]
        diag["total"] += diag2["total"]
        diag["passed"] += diag2["passed"]
        diag["failed"] += diag2["failed"]
    
    click.echo(diag["summary"])
    
    if not diag["ok"]:
        click.echo(f"{Fore.RED}✖ Diagnóstico revelou falhas. Verifique os logs acima.{Fore.RESET}\n")
        sys.exit(1)
    else:
        click.echo(f"{Fore.GREEN}✔ Subsistema de áudio operacional.{Fore.RESET}\n")

@audio_group.command("chime", help="Toca um chime de 2 notas (teste rápido).")
def cmd_audio_chime():
    from doxoade.tools.audio_systems import play
    play([(523.25, 0.07, 0.14), (659.25, 0.10, 0.12)])
    click.echo(f"{Fore.GREEN}✔ Chime enviado à fila.{Fore.RESET}")



# ═══════════════════════════════════════════════════════════════
# 🤖 ORN PANEL — SUÍTE DE TESTES (estrutura + sintaxe + lógica Lua)
# ═══════════════════════════════════════════════════════════════
@lite_xl_group.command("orn-test", help="🤖 Suíte de testes do painel ORN (estrutura + sintaxe + lógica).")
@click.option("--embedded", "-e", is_flag=True,
              help="Inclui Shadow Audit headless (executa doxoade:orn-run-tests).")
def cmd_orn_test(embedded):
    import subprocess as _sp
    t_dir = LiteXLEngine.get_template_dir()
    click.echo(f"\n{Fore.CYAN}{Style.BRIGHT}🤖 ORN PANEL TEST SUITE{Style.RESET_ALL}")
    rc = 0
    for script in ("test_orn_panel_structure.py", "test_orn_panel_lua.py"):
        p = t_dir / script
        if not p.exists():
            click.echo(f"  {Fore.RED}✗ ausente: {p}{Style.RESET_ALL}")
            rc = 1
            continue
        r = _sp.run([sys.executable, str(p)], capture_output=True, text=True)
        click.echo(r.stdout)
        if r.returncode != 0:
            if r.stderr:
                click.echo(r.stderr)
            rc = 1
    if embedded:
        shadow = LiteXLEngine.run_shadow_audit()
        crashed = shadow.get("commands_crashed", 0)
        click.echo(f"  Shadow: {shadow.get('commands_passed', 0)}/"
                   f"{shadow.get('commands_count', 0)} comandos OK, {crashed} crashes")
        if crashed or shadow.get("status") == "FAIL":
            rc = 1
    click.echo(f"\n{'✅ ORN TEST SUITE OK' if rc == 0 else '❌ FALHAS NA SUÍTE'}")
    sys.exit(rc)
