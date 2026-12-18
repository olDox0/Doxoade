# doxoade/commands/dependency_mod/extractor.py
"""
Extração seletiva de archives .7z do WinLibs.
Fonte única: 7z externo (baixo RAM) → py7zr com targets (fallback).
"""
from __future__ import annotations
import shutil, subprocess, time
from pathlib import Path

def log(level: str, msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] [{level}] {msg}")

def achar_7z() -> str | None:
    for exe in ("7z", "7za", "7zr"):
        if (p := shutil.which(exe)):
            return p
    for p in (r"C:\Program Files\7-Zip\7z.exe",
              r"C:\Program Files (x86)\7-Zip\7z.exe"):
        if Path(p).exists():
            return p
    return None

def listar_conteudo(arquivo: Path) -> list[str]:
    import py7zr
    with py7zr.SevenZipFile(arquivo, "r") as z:
        return z.getnames()

def filtrar_alvos(nomes: list[str], prefixes: tuple[str, ...]) -> list[str]:
    return [n for n in nomes if any(n.startswith(p) for p in prefixes)]

def extrair_com_7z(sete: str, arquivo: Path, destino: Path, prefixes: tuple[str, ...]) -> bool:
    destino.mkdir(parents=True, exist_ok=True)
    includes = [f"-i!{p}*" if not p.endswith("/") and not p.endswith("*") else f"-i!{p}"
                for p in prefixes]
    cmd = [sete, "x", str(arquivo), f"-o{destino}", "-y", "-bsp1"] + includes
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, bufsize=1)
    for linha in proc.stdout:
        if linha.strip(): print(f"  {linha.rstrip()}")
    return proc.wait() == 0

def extrair_com_py7zr(arquivo: Path, destino: Path, alvos: list[str]) -> bool:
    import py7zr
    destino.mkdir(parents=True, exist_ok=True)
    try:
        with py7zr.SevenZipFile(arquivo, "r") as z:
            z.extract(path=destino, targets=alvos)
        return True
    except Exception as e:
        log("ERROR", f"py7zr falhou: {e}")
        return False

def extrair(arquivo: Path, destino: Path, prefixes: tuple[str, ...]) -> bool:
    """Ponto de entrada único: escolhe 7z ou py7zr."""
    nomes = listar_conteudo(arquivo)
    alvos = filtrar_alvos(nomes, prefixes)
    if not alvos:
        log("ERROR", "nenhuma entrada corresponde aos prefixos")
        return False
    log("INFO", f"extraindo {len(alvos)} de {len(nomes)} entradas")
    if (sete := achar_7z()):
        log("INFO", f"usando 7-Zip: {sete}")
        return extrair_com_7z(sete, arquivo, destino, prefixes)
    log("WARN", "7-Zip ausente; usando py7zr (mais RAM)")
    return extrair_com_py7zr(arquivo, destino, alvos)
