# doxoade\commands\sysutils_gui_cmd.py
"""Launcher da GUI SysUtils via Benzaiten com logging robusto."""
from __future__ import annotations

import json
import logging
import os
import sys
import time
import traceback
import threading
from pathlib import Path
import click

from doxoade.tools.benzaiten_gui.core import BenzaitenWindow
from doxoade.tools.benzaiten_gui.hermes_router import HermesRouter

# Configuração de logging robusto
LOG_DIR = Path.cwd() / ".doxoade" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "sysutils_gui.log"

# Handler no STDOUT (não stderr) → sobrevive a `2>file`
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)-7s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout),   # <-- stdout, não stderr
    ]
)
log = logging.getLogger("sysutils_gui")

# Rede de segurança: QUALQUER exceção não capturada vira ruído visível
def _global_except_hook(exc_type, exc_value, exc_tb):
    msg = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    print("\n" + "=" * 60, file=sys.stdout)
    print("[FATAL] Exceção não capturada no sysutils-gui:", file=sys.stdout)
    print(msg, file=sys.stdout)
    print("=" * 60, file=sys.stdout)
    log.critical("FATAL não capturado:\n%s", msg)
    sys.stdout.flush()

sys.excepthook = _global_except_hook

def handle_ping(payload: dict):
    log.info(f"Ping recebido: {payload.get('msg')}")
    return {"pong": True, "timestamp": time.time(), "msg": "Backend Python ativo"}

def handle_echo(payload: dict):
    text = payload.get("text", "")
    log.info(f"Echo: {text}")
    return {"echoed": text, "length": len(str(text))}

def handle_android_status(payload: dict):
    log.info("Verificando status Android...")
    return {"sdk_ready": True, "message": "SDK Headless configurado (simulado)"}

def handle_hermes_log(payload: dict):
    """Recebe logs do frontend JS."""
    level = payload.get('level', 'info').upper()
    msg = payload.get('msg', '')
    data = payload.get('data')
    log.log(getattr(logging, level, logging.INFO), f"[JS] {msg} {data or ''}")

def run_sysutils_gui(verbose: bool = False):
    """Inicia a interface gráfica opcional do SysUtils."""

    # Procura assets em múltiplos locais
    possible_paths = [
        Path.cwd() / "static" / "sysutils_gui",
        Path.cwd().parent / "Projeto SysUtils" / "static" / "sysutils_gui",
        Path.home() / "Documents" / "A20251122" / "DOSSIER" / "Altonomo" / "Projetos_E_Programas" / "Projeto SysUtils" / "static" / "sysutils_gui",
    ]
    
    app_dir = None
    for p in possible_paths:
        if p.exists():
            app_dir = p
            break
    
    if not app_dir:
        log.error("Diretório static/sysutils_gui não encontrado em:")
        for p in possible_paths:
            log.error(f"  - {p}")
        log.error("Execute o comando do diretório do Projeto SysUtils")
        raise SystemExit(1)
    
    log.info(f"Assets encontrados em: {app_dir}")

    if verbose:
        log.setLevel(logging.DEBUG)
    
    log.info("=" * 60)
    log.info("INICIANDO SYSUTILS GUI")
    log.info("=" * 60)

    app_dir = Path.cwd() / "static" / "sysutils_gui"
    if not app_dir.exists():
        log.error(f"Diretório não encontrado: {app_dir}")
        log.error("Execute: doxoade websys build sysutils_gui --shadow")
        raise SystemExit(1)

    log.info(f"Assets em: {app_dir}")

    from doxoade.commands.web_systems.serve import serve_app, stop_server
    
    try:
        server, url = serve_app(
            "sysutils_gui", 
            host="127.0.0.1", 
            port=0, 
            open_browser=False, 
            verbose=verbose
        )
        log.info(f"Servidor HTTP iniciado em {url}")
    except Exception as e:
        log.error(f"Falha ao iniciar servidor: {e}", exc_info=True)
        raise SystemExit(1)

    try:
        log.info("Criando janela Benzaiten...")
        window = BenzaitenWindow(
            title="SysUtils Dashboard", 
            width=900, 
            height=650, 
            mode="web"
        )
        log.info("Janela Benzaiten criada com sucesso")
    except Exception as e:
        log.error(f"Falha ao criar janela: {e}", exc_info=True)
        stop_server(server)
        raise SystemExit(1)
    
    router = HermesRouter(window)
    router.register_action("sysutils:ping", handle_ping)
    router.register_action("sysutils:echo", handle_echo)
    router.register_action("sysutils:android_status", handle_android_status)
    router.register_action("hermes_log", handle_hermes_log)

    # Debug via observador (NÃO sobrescreve window.on_message)
    @router.observe
    def _log_raw(raw):
        log.debug(f"[JS→PY] {raw[:200]}")

    # Self-test F1: round-trip real JS→PY→JS
    ack = threading.Event()
    def _selftest_ack(payload):
        ack.set()
        return {"ack": True}
    router.register_action("sysutils:selftest_ack", _selftest_ack)

    def on_ready():
        log.info(f"Navegando para: {url}")
        window.navigate(url)
        time.sleep(0.8)
        probe = ("window.__dx__ && window.__dx__.call('sysutils:ping',{probe:1})"
                 ".then(function(r){ return window.__dx__.call('sysutils:selftest_ack',{ping:r}); })"
                 ".catch(function(e){ console.error('[SELFTEST] falha JS: '+e); });")
        window.eval_js(probe)
        if ack.wait(5):
            log.info("[SELFTEST] PASS — round-trip JS→PY→JS OK")
            print("[SELFTEST] PASS — ponte local bidirecional OK")
        else:
            log.error("[SELFTEST] FAIL — sem ack em 5s")
            print("[SELFTEST] FAIL — ver .doxoade/websys/sysutils_gui/sysutils_gui.log")

    window.on_ready(on_ready)

    def on_message(raw):
        try:
            msg = raw.decode('utf-8') if isinstance(raw, bytes) else raw
            log.debug(f"[JS→PY] {msg[:200]}")
        except Exception as e:
            log.error(f"Falha ao decodificar mensagem: {e}")

    window.on_message(on_message)

    try:
        log.info("Iniciando loop de renderização Benzaiten...")
        log.info("Pressione Ctrl+C para encerrar")
        log.info("DICA: pressione F12 dentro da janela para abrir DevTools")
        window.run()
        log.info("Loop de renderização encerrado normalmente")
    except KeyboardInterrupt:
        log.info("Interrupção recebida (Ctrl+C)")
    except Exception as e:
        log.error(f"Erro no loop de renderização: {e}", exc_info=True)
    finally:
        log.info("Encerrando servidor HTTP...")
        stop_server(server)
        log.info("Servidor encerrado")
        log.info("=" * 60)
        log.info("SYSUTILS GUI ENCERRADO")
        log.info("=" * 60)


@click.command("sysutils-gui")
@click.option("-v", "--verbose", is_flag=True, help="Logs detalhados (DEBUG)")
def cmd_sysutils_gui(verbose):
    try:
        run_sysutils_gui(verbose=verbose)
    except SystemExit:
        raise
    except Exception as e:
        print(f"\n[ERRO] sysutils-gui abortou: {type(e).__name__}: {e}", file=sys.stdout)
        traceback.print_exc()
        raise SystemExit(1)
