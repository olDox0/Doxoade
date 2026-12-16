"""Launcher WebView2 com bridge de diagnóstico."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .serve import serve_app, stop_server
from .web_log import get_logger


class _DiagBridge:
    """API exposta ao JS via pywebview. Grava em runtime.log / error.log."""

    def __init__(self, app: str, verbose: bool = False):
        self._runtime = get_logger(app, "runtime", verbose)
        self._error = get_logger(app, "error", verbose)
        self._count = 0

    def diag(self, payload: str) -> str:
        try:
            rec = json.loads(payload)
        except json.JSONDecodeError:
            self._error.warning("payload inválido: %s", payload[:200])
            return "err:bad_json"

        kind = rec.get("kind", "?")
        data = rec.get("data") or {}
        self._count += 1

        if kind == "console":
            level = data.get("level", "info").upper()
            msg = data.get("msg", "")
            if level == "ERROR":
                self._error.error("JS_CONSOLE: %s", msg)
            else:
                self._runtime.info("JS_CONSOLE [%s]: %s", level, msg)
                
        elif kind == "network":
            n_type = data.get("type")
            if n_type == "req_start":
                self._runtime.debug("NET -> %s %s", data.get("method"), data.get("url"))
            elif n_type == "req_end":
                self._runtime.info("NET <- %s %s [%s] (%sms)", data.get("method"), data.get("url"), data.get("status"), data.get("time_ms"))
            elif n_type == "req_error":
                self._error.error("NET X %s %s: %s", data.get("method"), data.get("url"), data.get("error"))
                
        elif kind == "exec":
            fn = data.get("fn")
            if data.get("type") == "start":
                self._runtime.debug("EXEC > %s", fn)
            elif data.get("type") == "end":
                self._runtime.info("EXEC < %s (%sms)", fn, data.get("time_ms"))
            elif data.get("type") == "error":
                self._error.error("EXEC X %s: %s", fn, data.get("error"))
                
        elif kind == "error":
            self._error.error("js_error msg=%s src=%s line=%s col=%s",
                data.get("msg"), data.get("src"), data.get("line"), data.get("col"))
            if data.get("stack"):
                self._error.debug("stack:\n%s", data["stack"])
        elif kind == "unhandledrejection":
            self._error.error("unhandled_promise reason=%s", data.get("reason"))
        elif kind == "perf":
            self._runtime.info("perf domready=%sms", data.get("domready"))
        else:
            self._runtime.info("evt kind=%s data=%s", kind, data)

        return "ok"

    def flush(self) -> str:
        return json.dumps({"count": self._count})


def _require_pywebview():
    try:
        import webview
        return webview
    except Exception as e:
        # Mostra o erro REAL, não apenas "não instalado"
        raise SystemExit(
            f"Falha ao carregar pywebview.\n"
            f"Erro original: {type(e).__name__}: {e}\n"
            f"\nDica: No Windows, pywebview requer pythonnet, que por sua vez requer\n"
            f"o .NET Framework ou .NET SDK instalado. Verifique sua instalação do .NET."
        ) from e


def run_app(
    app: str,
    host: str = "127.0.0.1",
    port: int = 0,
    title: str | None = None,
    width: int = 1100,
    height: int = 760,
    debug: bool = False,
    verbose: bool = False,
) -> None:
    """Abre janela WebView2 servindo o app montado."""
    webview = _require_pywebview()

    server, url = serve_app(app, host=host, port=port, verbose=verbose)
    log = get_logger(app, "runtime", verbose)
    log.info("run %s via %s", app, url)

    bridge = _DiagBridge(app, verbose)
    window = webview.create_window(
        title=title or f"doxoade · {app}",
        url=url,
        width=width,
        height=height,
        js_api=bridge,
        text_select=True,
    )

    # Injeta bridge adapter após load
    adapter = f"""
    (function () {{
      if (window.__doxoade && window.pywebview && window.pywebview.api) {{
        var orig = window.__doxoade.emit;
        window.__doxoade.emit = function (kind, payload) {{
          orig(kind, payload);
          try {{
            window.pywebview.api.diag(JSON.stringify(
              {{ t: Date.now(), kind: kind, app: {json.dumps(app)}, data: payload }}
            ));
          }} catch (e) {{}}
        }};
      }}
    }})();
    """

    window.events.loaded += lambda: window.evaluate_js(adapter)

    try:
        webview.start(debug=debug)
    finally:
        log.info("janela fechada, parando servidor")
        stop_server(server)
