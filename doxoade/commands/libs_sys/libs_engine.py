# doxoade/commands/libs_sys/libs_engine.py
"""
Engine de análise de bibliotecas Python.
Responsabilidades:
  - Consultar PyPI (JSON API) para metadados públicos de pacotes específicos.
  - Listar e calcular o peso local (em disco) das libs do venv via importlib.metadata.
Boundaries:
  - Source Level: separado de libs_command.py (CLI).
  - Domain: dados de pacote (nome, versão, size, deps).
  - Não faz IO de console — apenas retorna dicts ou raise exceptions tipadas.
"""

from __future__ import annotations

import importlib.metadata
import json
import logging
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Logging por operação (ProDeNov 3.1.9.3)
# ---------------------------------------------------------------------------
_LOG_DIR = Path(".doxoade") / "logs"
_LOG_DIR.mkdir(parents=True, exist_ok=True)
_LOG_FILE = _LOG_DIR / f"libs_{datetime.now():%Y%m%d}.log"

_logger = logging.getLogger("doxoade.libs")
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = logging.FileHandler(_LOG_FILE, encoding="utf-8")
    _fh.setFormatter(logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s"))
    _logger.addHandler(_fh)

# ---------------------------------------------------------------------------
# Err table (ProDeNov 5.4) — mapeia exceções em diagnósticos acionáveis (W5)
# ---------------------------------------------------------------------------
class LibsError(Exception):
    def __init__(self, message: str, what: str, where: str, why: str, action: str):
        super().__init__(message)
        self.what = what
        self.where = where
        self.why = why
        self.action = action

class PackageNotFoundError(LibsError):
    def __init__(self, package: str):
        super().__init__(
            f"Pacote '{package}' não encontrado no PyPI.",
            what="consulta PyPI",
            where=f"https://pypi.org/pypi/{package}/json",
            why="nome incorreto ou pacote não publicado",
            action="verifique o nome (PyPI é case-insensitive, usa '-' e '_')",
        )

class NetworkError(LibsError):
    def __init__(self, package: str, cause: str):
        super().__init__(
            f"Falha de rede ao consultar '{package}': {cause}",
            what="HTTP GET PyPI",
            where="pypi.org",
            why=cause,
            action="verifique conexão ou tente novamente",
        )

# ---------------------------------------------------------------------------
# PyPI fetch (Plano A - sem cache conforme solicitado)
# ---------------------------------------------------------------------------
def _fetch_pypi(package: str) -> dict:
    url = f"https://pypi.org/pypi/{package}/json"
    _logger.info("fetching %s", url)
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise PackageNotFoundError(package) from None
        raise NetworkError(package, f"HTTP {e.code}") from e
    except urllib.error.URLError as e:
        raise NetworkError(package, str(e.reason)) from e
    except TimeoutError as e:
        raise NetworkError(package, "timeout") from e
    except json.JSONDecodeError as e:
        raise LibsError(
            "Resposta inválida do PyPI", "parse JSON", url, str(e),
            "reportar ou tentar novamente"
        ) from e

# ---------------------------------------------------------------------------
# API pública
# ---------------------------------------------------------------------------
def get_installed_libs() -> dict[str, str]:
    """Retorna {nome: versao} das libs do venv atual."""
    _logger.info("listing installed libs")
    return {
        dist.metadata["Name"]: dist.version
        for dist in importlib.metadata.distributions()
        if dist.metadata.get("Name")
    }

def get_installed_libs_weight() -> list[dict[str, Any]]:
    """
    Calcula o peso local (em disco) e dependências de cada lib instalada.
    Usa importlib.metadata.files para somar o tamanho real dos arquivos.
    Ordena por tamanho decrescente para facilitar a identificação de libs pesadas.
    """
    _logger.info("calculating installed libs weight")
    results = []
    for dist in importlib.metadata.distributions():
        name = dist.metadata.get("Name")
        if not name:
            continue
        
        total_size = 0
        files = dist.files
        if files:
            for f in files:
                try:
                    # f.locate() retorna pathlib.Path (Python 3.10+)
                    p = f.locate()
                    if p.exists() and p.is_file():
                        total_size += p.stat().st_size
                except Exception:
                    # Ignora arquivos que não podem ser lidos (ex: permissões)
                    pass
        
        requires = dist.requires or []
        # Filtra dependências condicionais de 'extra' para contar apenas deps principais
        deps = [r.split()[0] for r in requires if "; extra ==" not in r.lower()]
        
        results.append({
            "name": name,
            "version": dist.version,
            "size_bytes": total_size,
            "size_mb": round(total_size / (1024 * 1024), 3),
            "deps_count": len(deps),
        })
    
    # Ordena por tamanho (decrescente) para destacar as libs pesadas
    results.sort(key=lambda x: x["size_mb"], reverse=True)
    return results

def search_package(package: str) -> dict[str, Any]:
    """Metadados públicos: nome, versão, sumário, autor, docs_url."""
    data = _fetch_pypi(package)
    info = data["info"]
    project_urls = info.get("project_urls") or {}
    return {
        "name": info["name"],
        "version": info["version"],
        "summary": info.get("summary") or "",
        "author": info.get("author") or info.get("author_email") or "N/A",
        "home_page": info.get("home_page") or "N/A",
        "docs_url": (
            info.get("docs_url")
            or project_urls.get("Documentation")
            or project_urls.get("Docs")
            or project_urls.get("Homepage")
            or "N/A"
        ),
        "license": info.get("license") or "N/A",
    }

def get_package_weight(package: str) -> dict[str, Any]:
    """Peso remoto = tamanho do download da versão atual + contagem de deps diretas."""
    data = _fetch_pypi(package)
    info = data["info"]
    urls = data.get("urls") or []
    total_size = sum(u.get("size", 0) for u in urls)

    requires = info.get("requires_dist") or []
    deps = [r.split()[0] for r in requires if "; extra ==" not in r.lower()]

    return {
        "name": info["name"],
        "version": info["version"],
        "download_size_bytes": total_size,
        "download_size_mb": round(total_size / (1024 * 1024), 3),
        "dependencies_count": len(deps),
        "dependencies": deps,
    }

# ---------------------------------------------------------------------------
# Auto-teste (ProDeNov 3.1.9)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("[TESTE] libs_engine — verificação direta")
    print("=" * 60)

    print("\n[1] get_installed_libs_weight (top 3)")
    libs = get_installed_libs_weight()
    print(f"    encontradas: {len(libs)} libs")
    for lib in libs[:3]:
        print(f"    {lib['name']:<20} {lib['size_mb']:>7} MB | {lib['deps_count']} deps")
    print("    [OK]")

    print("\n[2] search_package('click')")
    info = search_package("click")
    assert info["name"].lower() == "click"
    print(f"    {info['name']} {info['version']} — {info['summary'][:50]}")
    print("    [OK]")

    print("\n[TESTE] todos os testes passaram ✔")
