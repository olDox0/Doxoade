"""Servidor HTTP stdlib para sistemas montados."""
from __future__ import annotations

import socket
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .web_log import get_logger


class _QuietHandler(SimpleHTTPRequestHandler):
    """Handler com log suprimido (o websys já loga)."""

    def __init__(self, *a, logger=None, **kw):
        self._logger = logger
        super().__init__(*a, **kw)

    def log_message(self, fmt, *args):
        if self._logger:
            self._logger.debug("http " + fmt, *args)

    def end_headers(self):
        # evita cache agressivo do WebView2 durante dev
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def _free_port(host: str, start: int) -> int:
    for port in range(start, start + 50):
        try:
            with socket.socket() as s:
                s.bind((host, port))
                return port
        except OSError:
            continue
    raise OSError(f"nenhama porta livre em {host}:{start}-{start+49}")


def serve_app(
    app: str,
    host: str = "127.0.0.1",
    port: int = 0,
    directory: Path | None = None,
    open_browser: bool = False,
    verbose: bool = False,
) -> tuple[ThreadingHTTPServer, str]:
    """Sobe servidor em thread. Retorna (server, url)."""
    root = directory or Path.cwd() / "dist" / app
    if not root.is_dir():
        raise FileNotFoundError(f"dist ausente: {root} (rode 'websys build {app}' primeiro)")

    port = port or _free_port(host, 8765)
    log = get_logger(app, "runtime", verbose)

    handler = lambda *a, **kw: _QuietHandler(*a, directory=str(root), logger=log, **kw)
    server = ThreadingHTTPServer((host, port), handler)

    url = f"http://{host}:{port}/"
    log.info("serve %s em %s", app, url)

    t = threading.Thread(target=server.serve_forever, daemon=True, name=f"websys-{app}")
    t.start()

    if open_browser:
        webbrowser.open(url)

    return server, url


def stop_server(server: ThreadingHTTPServer) -> None:
    server.shutdown()
