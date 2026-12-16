"""CLI websys (Click)."""
from __future__ import annotations

import click
import time
from pathlib import Path

from .build_web import WebBuilder
from .web_log import CHANNELS, clear_log, log_file, read_log
from doxoade.commands.web_systems.telemetry_desktop import start_collector, LOG_FILE

@click.group(name="websys", context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option("1.0.0", prog_name="websys")
def web_cmd() -> None:
    """Sistema de montagem web para WebView2."""


@web_cmd.command("list")
def cmd_list() -> None:
    """Lista sistemas disponíveis em static/."""
    systems = WebBuilder().list_systems()
    if not systems:
        click.echo("nenhum sistema em static/")
        return
    for s in systems:
        click.echo(f"  {s}")


@web_cmd.command("init")
@click.argument("app")
@click.option("-v", "--verbose", is_flag=True)
def cmd_init(app: str, verbose: bool) -> None:
    """Cria novo sistema web."""
    ok, info = WebBuilder().init_system(app, verbose)
    if ok:
        click.echo(f"criado: {info}")
        raise SystemExit(0)
    click.echo(f"erro: {info}", err=True)
    raise SystemExit(1)


@web_cmd.command("build")
@click.argument("app")
@click.option("-o", "--output", default="dist", show_default=True)
@click.option("--minify", is_flag=True, help="Minificação conservadora")
@click.option("--no-inline", is_flag=True, help="Mantém arquivos separados")
@click.option("--no-diagnostics", is_flag=True, help="Não injeta runtime de diagnóstico")
@click.option("--shadow", is_flag=True, help="Injeta rastreadores de erro e performance (Shadowing)")
@click.option("-v", "--verbose", is_flag=True)
def cmd_build(app, output, minify, no_inline, no_diagnostics, shadow, verbose) -> None:
    """Monta o sistema web."""
    res = WebBuilder().build(
        app=app,
        output_dir=output,
        minify=minify,
        inline=not no_inline,
        diagnostics=not no_diagnostics,
        shadow=shadow,
        verbose=verbose,
    )
    if not res.success:
        click.echo(f"build falhou: {res.error}", err=True)
        click.echo(f"log: {log_file(app, 'build')}", err=True)
        raise SystemExit(1)

    shadow_status = " [SHADOW ATIVO]" if shadow else ""
    click.echo(f"ok: {res.output_path}{shadow_status}")
    click.echo(f"   {res.size_kb:.2f} KB | {res.build_time_ms:.0f} ms | {len(res.warnings)} warn")
    raise SystemExit(0)


@web_cmd.command("log")
@click.argument("app")
@click.option("-c", "--channel", type=click.Choice(CHANNELS), default="build")
@click.option("-n", "--tail", type=int, default=40, show_default=True)
@click.option("-f", "--follow", is_flag=True, help="Acompanha em tempo real")
@click.option("--clear", is_flag=True)
def cmd_log(app, channel, tail, follow, clear) -> None:
    """Mostra logs do sistema."""
    if clear:
        n = clear_log(app, None if channel == "build" else channel)
        click.echo(f"{n} arquivo(s) removido(s)")
        return

    path = log_file(app, channel)
    if not path.exists():
        click.echo(f"sem log: {path}", err=True)
        raise SystemExit(1)

    if follow:
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            fh.seek(0, 2)
            try:
                while True:
                    line = fh.readline()
                    if line:
                        click.echo(line.rstrip())
                    else:
                        time.sleep(0.3)
            except KeyboardInterrupt:
                return
    else:
        click.echo(read_log(app, channel, tail) or "(vazio)")


@web_cmd.command("serve")
@click.argument("app")
@click.option("-p", "--port", type=int, default=0, help="0 = porta livre automática")
@click.option("--host", default="127.0.0.1", show_default=True)
@click.option("--open/--no-open", default=True, help="Abre o navegador automaticamente")
@click.option("-v", "--verbose", is_flag=True)
def cmd_serve(app, port, host, open, verbose) -> None:
    """Sobe servidor HTTP para o app montado (Ctrl+C para parar)."""
    from .serve import serve_app

    try:
        server, url = serve_app(app, host=host, port=port, open_browser=open, verbose=verbose)
    except FileNotFoundError as e:
        click.echo(str(e), err=True)
        raise SystemExit(1)
    except OSError as e:
        click.echo(f"Erro de rede: {e}", err=True)
        raise SystemExit(1)

    click.echo(f"servindo: {url}  (Ctrl+C para parar)")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        click.echo("\nparando servidor...")
        server.shutdown()
        click.echo("servidor encerrado.")


@web_cmd.command("run")
@click.argument("app")
@click.option("-p", "--port", type=int, default=0)
@click.option("--host", default="127.0.0.1", show_default=True)
@click.option("--title", default=None)
@click.option("--width", type=int, default=1100, show_default=True)
@click.option("--height", type=int, default=760, show_default=True)
@click.option("--debug/--no-debug", default=False, help="DevTools do WebView2")
@click.option("-v", "--verbose", is_flag=True)
def cmd_run(app, port, host, title, width, height, debug, verbose) -> None:
    """Abre o app em janela WebView2 com bridge de diagnóstico."""
    from .run import run_app

    run_app(
        app=app, host=host, port=port,
        title=title, width=width, height=height,
        debug=debug, verbose=verbose,
    )

@web_cmd.command("telemetry")
@click.option("--interval", default=2.0, show_default=True, type=float)
@click.option("--debug", is_flag=True, help="Mostra linhas brutas sendo parseadas")
def cmd_telemetry(interval: float, debug: bool):
    """Dashboard de telemetria da ponte Hermes (desktop)."""
    from doxoade.commands.web_systems.telemetry_desktop import (
        start_collector, LOG_FILE
    )

    click.secho(f"📡 Telemetria Hermes Desktop (Ctrl+C para sair)",
                fg="cyan", bold=True)
    if debug:
        click.secho("🔍 Modo DEBUG ativo", fg="yellow")

    latest = {
        "js_msgs": 0,
        "rt_sizes": [],
        "hb_state": "unknown",
        "tel": {},
        "actions": {},
    }

    def on_event(ev):
        if ev["kind"] == "js_message":
            latest["js_msgs"] += 1
            act = ev.get("action", "?")
            latest["actions"][act] = latest["actions"].get(act, 0) + 1
            if act == "telemetry:report":
                data = ev.get("payload", {}).get("data", {})
                if data:
                    latest["tel"] = data
            elif act == "sysutils:heartbeat":
                latest["hb_state"] = "ok"
        elif ev["kind"] == "js_message_partial":
            latest["js_msgs"] += 1
            act = ev.get("action", "?")
            latest["actions"][act] = latest["actions"].get(act, 0) + 1
        elif ev["kind"] == "roundtrip":
            latest["rt_sizes"].append(ev["len"])
            latest["rt_sizes"] = latest["rt_sizes"][-50:]

    t, stop = start_collector(on_event=on_event, debug=debug)
    try:
        while True:
            click.clear()
            rt = latest["rt_sizes"]
            avg = sum(rt) / len(rt) if rt else 0
            tel = latest["tel"]

            click.secho("═══ HERMES TELEMETRY (DESKTOP) ═══",
                        fg="cyan", bold=True)
            click.echo(f"  Mensagens JS→PY: {latest['js_msgs']}")
            click.echo(f"  Round-trip size: avg={avg:.0f}B  (n={len(rt)})")
            click.echo(f"  Heartbeat    : {latest['hb_state']}")
            click.echo(f"  Throughput   : {tel.get('throughput_kbps', '0')} kbps")
            click.echo(f"  Calls/Erros  : {tel.get('calls', 0)} / {tel.get('errors', 0)}")
            click.echo(f"  Uptime       : {tel.get('uptime_s', 0)}s")
            click.echo(f"  p50/p95 RT   : {tel.get('p50_ms', 0)}ms / {tel.get('p95_ms', 0)}ms")
            click.echo()
            click.echo("  Ações recebidas:")
            for act, cnt in sorted(latest["actions"].items(),
                                   key=lambda x: -x[1])[:8]:
                click.echo(f"    {act:<28} {cnt}")
            click.echo()
            click.echo(f"  Log: {LOG_FILE}")
            time.sleep(interval)
    except KeyboardInterrupt:
        stop.set()
        click.secho("\n[OK] Telemetria encerrada.", fg="green")
