"""Runner nativo via Benzaiten (sem dependências externas de GUI)."""
from __future__ import annotations

import json
import time
from pathlib import Path

from .serve import serve_app, stop_server
from .web_log import get_logger

try:
    from doxoade.tools.benzaiten_gui.core import BenzaitenWindow
    from doxoade.tools.benzaiten_gui.hermes_router import HermesRouter
    HAS_BENZAITEN = True
except ImportError:
    HAS_BENZAITEN = False


class BenzaitenDiagBridge:
    """Adapta as mensagens do Shadow JS para o logger do Doxoade via Hermes."""
    def __init__(self, app: str, verbose: bool = False):
        self._runtime = get_logger(app, "runtime", verbose)
        self._error = get_logger(app, "error", verbose)

    def handle_diag(self, payload: dict):
        kind = payload.get("kind", "?")
        data = payload.get("data", {})
        
        if kind == "console":
            level = data.get("level", "info").upper()
            msg = data.get("msg", "")
            if level == "ERROR":
                self._error.error("JS_SHADOW: %s", msg)
            else:
                self._runtime.info("JS_SHADOW [%s]: %s", level, msg)
                
        elif kind == "network":
            n_type = data.get("type")
            if n_type == "req_end":
                self._runtime.info("NET <- %s %s [%s] (%sms)", 
                    data.get("method"), data.get("url"), data.get("status"), data.get("time_ms"))
            elif n_type == "req_error":
                self._error.error("NET X %s %s: %s", data.get("method"), data.get("url"), data.get("error"))
                
        elif kind == "error":
            self._error.error("JS_CRASH msg=%s src=%s line=%s", 
                data.get("msg"), data.get("src"), data.get("line"))
        elif kind == "unhandledrejection":
            self._error.error("JS_PROMISE_REJECT: %s", data.get("reason"))
        elif kind == "perf":
            self._runtime.info("PERF domready=%sms", data.get("domready"))
        else:
            self._runtime.debug("JS_EVT kind=%s data=%s", kind, data)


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
    """Abre o app em janela Benzaiten (WebView2 nativo) com bridge de diagnóstico."""
    if not HAS_BENZAITEN:
        raise SystemExit(
            "Motor Benzaiten não encontrado.\n"
            "Certifique-se de que 'dxgui.dll' está em .doxoade/benzaiten/\n"
            "Execute: doxoade gui build"
        )

    log = get_logger(app, "runtime", verbose)
    log.info("Iniciando motor Benzaiten para: %s", app)

    # 1. Prepara o servidor local para servir os assets (mesmo com inline, garante resolução de paths)
    server, url = serve_app(app, host=host, port=port, open_browser=False, verbose=verbose)
    
    # 2. Inicializa a Janela Benzaiten em modo 'web' (usa webview.h nativo via ctypes)
    try:
        window = BenzaitenWindow(title=title or f"doxoade · {app}", width=width, height=height, mode="web")
    except Exception as e:
        log.error("Falha ao criar janela Benzaiten: %s", e)
        stop_server(server)
        raise SystemExit(1)

    # 3. Configura a ponte Hermes
    bridge = BenzaitenDiagBridge(app, verbose)
    router = HermesRouter(window)
    
    @router.register_action("doxoade:diag")
    def _on_diag(payload: dict):
        bridge.handle_diag(payload)
        return {"status": "acked"}

    # 4. Injeta o adapter JS que conecta o Shadow ao Hermes
    # O dxgui_win.c já envolve isso em um listener de DOMContentLoaded, então é seguro injetar cedo.
    js_adapter = f"""
    (function() {{
        const setupBridge = () => {{
            if (window.__doxoade && window.__dx_send__) {{
                const originalEmit = window.__doxoade.emit;
                window.__doxoade.emit = function(kind, data) {{
                    originalEmit(kind, data); // Mantém o buffer local
                    
                    // Envia para o Python via Hermes Router
                    const reqId = 'diag_' + Date.now() + '_' + Math.random().toString(36).substr(2, 5);
                    window.__dx_send__(JSON.stringify({{
                        id: reqId,
                        action: 'doxoade:diag',
                        payload: {{ kind: kind, data: data, app: '{app}' }}
                    }}));
                }};
                console.info('[Benzaiten] Ponte de diagnóstico conectada.');
            }} else {{
                setTimeout(setupBridge, 50);
            }}
        }};
        setupBridge();
    }})();
    """

    def on_ready():
        log.info("WebView2 pronto. Navegando para: %s", url)
        window.navigate(url)
        # Pequeno delay para garantir que o DOM do about:blank -> url tenha iniciado
        time.sleep(0.3)
        window.eval_js(js_adapter)

    window.on_ready(on_ready)

    try:
        log.info("Iniciando loop de renderização Benzaiten...")
        window.run()
    except KeyboardInterrupt:
        log.info("Interrupção recebida.")
    finally:
        log.info("Encerrando servidor e limpando recursos...")
        stop_server(server)
