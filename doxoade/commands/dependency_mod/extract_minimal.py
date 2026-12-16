#!/usr/bin/env python3
"""
extract_minimal.py — Extração seletiva do WinLibs i686.

Estratégia:
1. Listar conteúdo do .7z (leve, sem carregar dados).
2. Filtrar apenas caminhos sob 'mingw32/'.
3. Tentar 7-Zip externo (baixo consumo de RAM); se ausente, py7zr com targets.
4. Mostrar progresso por arquivo.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path

try:
    import py7zr
except ImportError:
    py7zr = None


# --- constantes ---
THIRDPARTY = Path(__file__).resolve().parents[3] / "thirdparty"
ARQUIVO_7Z = THIRDPARTY / "winlibs-i686.7z"
DESTINO = THIRDPARTY / "mingw32"
PREFIXO_ALVO = "mingw32/"   # extrair apenas o que está sob esta pasta


def log(level: str, msg: str) -> None:
    ts = time.strftime("%H:%M:%S")
    print(f"[{ts}] [{level}] {msg}")


def achar_7z() -> str | None:
    """Retorna caminho do 7-Zip nativo, se existir."""
    for exe in ("7z", "7za", "7zr"):
        p = shutil.which(exe)
        if p:
            return p
    for p in (r"C:\Program Files\7-Zip\7z.exe",
              r"C:\Program Files (x86)\7-Zip\7z.exe"):
        if Path(p).exists():
            return p
    return None


def listar_conteudo(arquivo: Path) -> list[str]:
    """Lista nomes de arquivos no .7z sem extrair."""
    if py7zr is None:
        log("ERROR", "py7zr nao instalado; nao e possivel listar")
        return []
    log("INFO", f"listando conteudo de {arquivo.name}...")
    with py7zr.SevenZipFile(arquivo, "r") as z:
        nomes = z.getnames()
    log("INFO", f"total de entradas: {len(nomes)}")
    return nomes

PREFIXOS_PERMITIDOS = [
    "mingw32/bin/i686-w64-mingw32-gcc",
    "mingw32/bin/i686-w64-mingw32-c++",
    "mingw32/bin/as.exe",
    "mingw32/bin/ld.exe",
    "mingw32/bin/dlltool.exe",
    "mingw32/bin/libwinpthread",
    "mingw32/bin/libgcc_s",
    "mingw32/bin/libstdc++",
    "mingw32/i686-w64-mingw32/lib/",
    "mingw32/i686-w64-mingw32/include/",
    "mingw32/lib/gcc/",
]

def filtrar_alvos(nomes: list[str]) -> list[str]:
    alvos = []
    for n in nomes:
        if any(n.startswith(p) for p in PREFIXOS_PERMITIDOS):
            alvos.append(n)
    return alvos


def extrair_com_7z(sete: str, arquivo: Path, destino: Path) -> bool:
    destino.mkdir(parents=True, exist_ok=True)
    includes = [
        r"-i!mingw32\bin\as.exe",
        r"-i!mingw32\bin\dlltool.exe",
        r"-i!mingw32\bin\i686-w64-mingw32-c++*",
        r"-i!mingw32\bin\i686-w64-mingw32-gcc*",
        r"-i!mingw32\bin\ld.exe",
        r"-i!mingw32\bin\libgcc_s*",
        r"-i!mingw32\bin\libiconv-2.dll",
        r"-i!mingw32\bin\libintl-8.dll",
        r"-i!mingw32\bin\libstdc++*",
        r"-i!mingw32\bin\libwinpthread*",
        r"-i!mingw32\bin\libzstd.dll",
        r"-i!mingw32\bin\zlib1.dll",
        r"-i!mingw32\i686-w64-mingw32\include\*",
        r"-i!mingw32\i686-w64-mingw32\lib\*",
        r"-i!mingw32\lib\gcc\*",
        r"-i!mingw32\libexec\gcc\*",
    ]
    cmd = [sete, "x", str(arquivo), f"-o{destino}", "-y", "-bsp1"] + includes
    log("INFO", f"executando 7z com {len(includes)} includes")
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, bufsize=1)
    for linha in proc.stdout:
        linha = linha.rstrip()
        if linha:
            print(f"  {linha}")
    rc = proc.wait()
    if rc != 0:
        log("ERROR", f"7z retornou {rc}")
        return False
    return True

def verificar_espaco(destino: Path, minimo_mb: int = 200) -> bool:
    """Verifica se ha espaco livre suficiente no destino."""
    import shutil
    livre_mb = shutil.disk_usage(destino).free // (1024 * 1024)
    log("INFO", f"espaco livre em {destino}: {livre_mb} MB")
    if livre_mb < minimo_mb:
        log("ERROR", f"espaco insuficiente: {livre_mb} MB < {minimo_mb} MB")
        return False
    return True

def extrair_com_py7zr(arquivo: Path, destino: Path, alvos: list[str]) -> bool:
    """Fallback: py7zr com extração seletiva. Mais RAM, mas funciona."""
    if py7zr is None:
        log("ERROR", "py7zr nao instalado")
        return False
    destino.mkdir(parents=True, exist_ok=True)
    log("INFO", f"extraindo {len(alvos)} entradas via py7zr...")
    total = len(alvos)
    # py7zr não tem callback de progresso nativo; logar por lotes
    try:
        with py7zr.SevenZipFile(arquivo, "r") as z:
            z.extract(path=destino, targets=alvos)
        log("INFO", f"py7zr extraiu {total} entradas")
        return True
    except Exception as e:
        log("ERROR", f"py7zr falhou: {e}")
        return False


def verificar_extraido(destino: Path) -> dict:
    candidatos = list(destino.rglob("i686-w64-mingw32-gcc*.exe"))
    # preferir o wrapper sem versão, se existir
    gcc = None
    for c in candidatos:
        if c.name == "i686-w64-mingw32-gcc.exe":
            gcc = c
            break
    if gcc is None and candidatos:
        gcc = candidatos[0]
    return {
        "destino": str(destino) if destino.exists() else None,
        "gcc32": str(gcc) if gcc else None,
        "ok": gcc is not None,
    }

def _localizar_7z() -> Path | None:
    """Procura o .7z em locais conhecidos."""
    base = Path(__file__).resolve()
    candidatos = [
        base.parents[2] / "thirdparty" / "winlibs-i686.7z",  # doxoade/doxoade/thirdparty
        base.parents[3] / "thirdparty" / "winlibs-i686.7z",  # doxoade/thirdparty
    ]
    for c in candidatos:
        if c.exists():
            return c
    return None

def main() -> int:
    ARQUIVO_7Z = _localizar_7z()
    if ARQUIVO_7Z is None:
        log("ERROR", "winlibs-i686.7z nao encontrado em thirdparty/")
        return 1

    # 0) verificar espaço
    if not verificar_espaco(DESTINO.parent, minimo_mb=200):
        return 1

    # 1) listar
    nomes = listar_conteudo(ARQUIVO_7Z)
    if not nomes:
        return 1

    # 2) filtrar (agora com assinatura correta)
    alvos = filtrar_alvos(nomes)
    if not alvos:
        log("ERROR", "nenhuma entrada corresponde aos prefixos permitidos")
        return 1
    log("INFO", f"entradas filtradas: {len(alvos)} (de {len(nomes)})")

    # 3) escolher método
    sete = achar_7z()
    if sete:
        log("INFO", f"usando 7-Zip externo: {sete}")
        ok = extrair_com_7z(sete, ARQUIVO_7Z, DESTINO)
    else:
        log("WARN", "7-Zip externo ausente; usando py7zr")
        ok = extrair_com_py7zr(ARQUIVO_7Z, DESTINO, alvos)

    if not ok:
        return 1

    # 4) verificar
    st = verificar_extraido(DESTINO)
    log("INFO", f"destino: {st['destino']}")
    log("INFO", f"gcc32:   {st['gcc32']}")
    if st["ok"]:
        log("INFO", "EXTRACAO OK")
        return 0
    log("ERROR", "gcc32 nao encontrado apos extracao")
    return 1

if __name__ == "__main__":
    sys.exit(main())
