# doxoade/tools/benzaiten_gui/templates/web_app/backend/app.py
"""
Template de backend para faces Benzaiten.
HermesRouter + FacesDiagBridge + ações ping/app:info/doxoade:diag.
Integração completa com observabilidade (ProDeNov §3.1.4).
"""
import json
import sys
import time
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("face-backend")


def create_router(window, app_name):
    """Cria HermesRouter com ações padrão + bridge de diagnóstico."""
    from doxoade.tools.benzaiten_gui.hermes_router import HermesRouter
    from doxoade.tools.benzaiten_gui.faces_diag import FacesDiagBridge

    router = HermesRouter(window)
    bridge = FacesDiagBridge(app_name)

    # ── Ação ping ──────────────────────────────────────────────────────────────
    def _ping(payload):
        log.info("Ping recebido: %s", payload)
        return {"ts": int(time.time() * 1000), "echo": payload}

    # ── Ação app:info ──────────────────────────────────────────────────────────
    def _info(payload):
        return {
            "name": app_name,
            "python": sys.version.split()[0],
            "cwd": str(Path.cwd()),
        }

    # ── Ação doxoade:diag (recebe eventos do shadow runtime JS) ───────────────
    def _on_diag(payload):
        return bridge.handle_diag(payload)

    # register_action NÃO é decorador — chamada direta (hermes_router.py:38)
    router.register_action("ping", _ping)
    router.register_action("app:info", _info)
    router.register_action("doxoade:diag", _on_diag)

    log.info("Ações registradas: ping, app:info, doxoade:diag")
    return router, bridge


def run_face(title="{{APP_NAME}}", width=900, height=650, mode="web"):
    """Entry point para executar a face via Benzaiten WebView2."""
    from doxoade.tools.benzaiten_gui.core import BenzaitenWindow
    from doxoade.tools.benzaiten_gui.faces_diag import build_js_adapter

    app_name = "{{APP_NAME}}"
    window = BenzaitenWindow(title=title, width=width, height=height, mode=mode)
    router, bridge = create_router(window, app_name)

    # Serve frontend local
    from doxoade.commands.web_systems.serve import serve_app
    server, url = serve_app(
        app=app_name,
        host="127.0.0.1",
        port=0,
        directory=Path(__file__).resolve().parent.parent / "frontend",
        open_browser=False,
    )

    js_adapter = f"""
    (function() {{
        'use strict';
        var APP = {json.dumps(app_name)};
        var setupBridge = function() {{
            if (!window.__doxoade) return setTimeout(setupBridge, 50);
            var originalEmit = window.__doxoade.emit;
            window.__doxoade.emit = function(kind, data) {{
                originalEmit(kind, data);
                var reqId = 'diag_' + Date.now() + '_' + Math.random().toString(36).substr(2, 5);
                var msg = JSON.stringify({{
                    id: reqId,
                    action: 'doxoade:diag',
                    payload: {{ kind: kind, data: data, app: APP }}
                }});
                try {{
                    if (window.__dx_send__) {{
                        // Modo browser com dx_hermes.js
                        window.__dx_send__(msg);
                    }} else if (window.chrome && window.chrome.webview) {{
                        // Modo WebView2 nativo (Benzaiten Desktop)
                        window.chrome.webview.postMessage(msg);
                    }} else if (window.__dx_native__ && window.__dx_native__.send) {{
                        // Modo Android (@JavascriptInterface)
                        window.__dx_native__.send(msg);
                    }}
                }} catch(e) {{}}
            }};
            console.info('[FacesDiag] Ponte conectada para:', APP);
        }};
        setupBridge();
    }})();
    """

    @window.on_ready
    def _on_ready():
        log.info("WebView2 pronto → %s", url)
        window.navigate(url)
        # Aguardar DOM carregar antes de injetar adapter
        time.sleep(0.3)
        try:
            window.eval_js(js_adapter)
            log.info("JS adapter de diagnóstico injetado.")
        except Exception as e:
            log.warning("Falha ao injetar JS adapter: %s", e)

    try:
        window.run()
    except KeyboardInterrupt:
        log.info("Interrupção recebida.")
    finally:
        from doxoade.commands.web_systems.serve import stop_server
        stop_server(server)
        log.info("Servidor encerrado. Eventos diag capturados: %d", bridge.count)


if __name__ == "__main__":
    run_face()
