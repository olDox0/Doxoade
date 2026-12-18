# doxoade/tools/benzaiten_gui/faces_diag.py
"""
Módulo de diagnóstico reutilizável para faces Benzaiten.
Inspirado no BenzaitenDiagBridge do sysutils, mas desacoplado.
Responsável por: receber eventos shadow via HermesRouter e persistir em logs.
Não faz renderização, bridge JS ou scaffolding.
"""
import json
import logging
from pathlib import Path


def _faces_log_dir(app: str) -> Path:
    """Retorna .doxoade/faces/{app}/ (separado de websys)."""
    return Path(".doxoade") / "faces" / app


def get_face_logger(app: str, channel: str = "runtime", verbose: bool = False) -> logging.Logger:
    """Logger específico para faces, com arquivo em .doxoade/faces/{app}/."""
    name = f"doxoade.faces.{app}.{channel}"
    lg = logging.getLogger(name)
    lg.setLevel(logging.DEBUG)
    lg.propagate = False
    if lg.handlers:
        return lg

    log_dir = _faces_log_dir(app)
    log_dir.mkdir(parents=True, exist_ok=True)
    path = log_dir / f"{channel}.log"

    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)-7s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    fh = logging.FileHandler(path, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    lg.addHandler(fh)

    import sys
    sh = logging.StreamHandler(sys.stderr)
    sh.setLevel(logging.DEBUG if verbose else logging.INFO)
    sh.setFormatter(logging.Formatter("%(levelname)-7s %(message)s"))
    lg.addHandler(sh)

    return lg


class FacesDiagBridge:
    """
    Bridge de diagnóstico para faces.
    Recebe payloads do shadow runtime via HermesRouter e direciona
    para os canais runtime/error apropriados.
    """

    def __init__(self, app: str, verbose: bool = False):
        self._runtime = get_face_logger(app, "runtime", verbose)
        self._error = get_face_logger(app, "error", verbose)
        self._count = 0

    def handle_diag(self, payload: dict) -> dict:
        """Processa um evento de diagnóstico vindo do shadow runtime JS."""
        kind = payload.get("kind", "?")
        data = payload.get("data", {})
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
                self._runtime.info(
                    "NET <- %s %s [%s] (%sms)",
                    data.get("method"), data.get("url"),
                    data.get("status"), data.get("time_ms"),
                )
            elif n_type == "req_error":
                self._error.error(
                    "NET X %s %s: %s",
                    data.get("method"), data.get("url"), data.get("error"),
                )

        elif kind == "error":
            self._error.error(
                "JS_CRASH msg=%s src=%s line=%s col=%s",
                data.get("msg"), data.get("src"),
                data.get("line"), data.get("col"),
            )
            if data.get("stack"):
                self._error.debug("stack:\n%s", data["stack"])

        elif kind == "unhandledrejection":
            self._error.error("JS_PROMISE_REJECT: %s", data.get("reason"))

        elif kind == "perf":
            self._runtime.info("PERF domready=%sms", data.get("domready"))

        elif kind in ("ui", "evt", "focus", "blur", "scroll", "mutation"):
            self._runtime.debug("SHADOW %s: %s", kind, json.dumps(data, ensure_ascii=False)[:200])

        else:
            self._runtime.debug("EVT kind=%s data=%s", kind, json.dumps(data, ensure_ascii=False)[:200])

        return {"status": "acked"}

    @property
    def count(self) -> int:
        return self._count


# ── JS Adapter para injeção via eval_js ────────────────────────────────────────

def build_js_adapter(app: str) -> str:
    """
    Gera o snippet JS que conecta o shadow runtime ao HermesRouter.
    Deve ser injetado via window.eval_js() após on_ready.
    """
    return f"""
(function() {{
    'use strict';
    var APP = {json.dumps(app)};
    var setupBridge = function() {{
        if (window.__doxoade && window.__dx_send__) {{
            var originalEmit = window.__doxoade.emit;
            window.__doxoade.emit = function(kind, data) {{
                originalEmit(kind, data);
                var reqId = 'diag_' + Date.now() + '_' + Math.random().toString(36).substr(2, 5);
                try {{
                    window.__dx_send__(JSON.stringify({{
                        id: reqId,
                        action: 'doxoade:diag',
                        payload: {{ kind: kind, data: data, app: APP }}
                    }}));
                }} catch(e) {{}}
            }};
            console.info('[FacesDiag] Ponte de diagnóstico conectada para:', APP);
        }} else {{
            setTimeout(setupBridge, 50);
        }}
    }};
    setupBridge();
}})();
"""


# ── Self-teste (§3.1.9 ProDeNov) ──────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 70)
    print("[TESTE] FacesDiagBridge — verificação direta")
    print("=" * 70)

    # 1. Instanciação
    print("\n[TESTE 1] Instanciação")
    bridge = FacesDiagBridge("test_diag_app", verbose=False)
    assert bridge.count == 0
    print("[OK] Bridge criada com count=0")

    # 2. Evento console info
    print("\n[TESTE 2] Evento console info")
    res = bridge.handle_diag({"kind": "console", "data": {"level": "info", "msg": "hello"}})
    assert res == {"status": "acked"}
    assert bridge.count == 1
    print("[OK] console info processado")

    # 3. Evento error
    print("\n[TESTE 3] Evento error")
    bridge.handle_diag({"kind": "error", "data": {"msg": "TypeError", "src": "app.js", "line": 42}})
    assert bridge.count == 2
    print("[OK] error processado")

    # 4. Evento perf
    print("\n[TESTE 4] Evento perf")
    bridge.handle_diag({"kind": "perf", "data": {"domready": 137}})
    assert bridge.count == 3
    print("[OK] perf processado")

    # 5. Evento ui
    print("\n[TESTE 5] Evento ui")
    bridge.handle_diag({"kind": "ui", "data": {"label": "button#ping-btn", "tag": "button"}})
    assert bridge.count == 4
    print("[OK] ui processado")

    # 6. JS Adapter
    print("\n[TESTE 6] JS Adapter")
    adapter = build_js_adapter("test_diag_app")
    assert "test_diag_app" in adapter
    assert "__doxoade.emit" in adapter
    assert "doxoade:diag" in adapter
    print(f"[OK] JS adapter gerado ({len(adapter)} chars)")

    # 7. Logger file
    print("\n[TESTE 7] Logger file")
    log_path = _faces_log_dir("test_diag_app") / "runtime.log"
    assert log_path.exists(), f"[ER] Log não criado: {log_path}"
    content = log_path.read_text(encoding="utf-8")
    assert "hello" in content
    print(f"[OK] Log persistido em {log_path}")

    # Cleanup
    import shutil
    shutil.rmtree(_faces_log_dir("test_diag_app"), ignore_errors=True)
    print("[OK] Cleanup concluído")

    print("\n" + "=" * 70)
    print("[OK] Todos os testes passaram.")
    print("=" * 70)