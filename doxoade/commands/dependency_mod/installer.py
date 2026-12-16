# doxoade/commands/dependency_mod/installer.py
import os
import shutil
import subprocess
import sys
import py7zr
import tempfile
import urllib.request
from pathlib import Path

# --- constantes ---
WINLIBS_URL = (
    "https://github.com/brechtsanders/winlibs_mingw/releases/download/"
    "16.2.0posix-14.0.0-ucrt-r3/"
    "winlibs-i686-posix-dwarf-gcc-16.2.0-mingw-w64ucrt-14.0.0-r3.7z"
)
WINLIBS_SHA256 = None  # [PENDENTE: obter do .sha256 ao lado do arquivo]

THIRDPARTY = Path(__file__).resolve().parents[2] / "thirdparty"
MINGW32_DIR = Path(r"C:\mingw32")
GCC32_REL = "mingw32/bin/i686-w64-mingw32-gcc.exe"


def _achar_7z() -> str | None:
    """Retorna caminho do 7z disponível no sistema."""
    for exe in ("7z", "7za", "7zr"):
        caminho = shutil.which(exe)
        if caminho:
            return caminho
    # caminhos comuns no Windows
    for p in (r"C:\Program Files\7-Zip\7z.exe",
              r"C:\Program Files (x86)\7-Zip\7z.exe"):
        if Path(p).exists():
            return p
    return None


def _extrair_7z(arquivo: Path, destino: Path) -> bool:
    destino.mkdir(parents=True, exist_ok=True)
    try:
        with py7zr.SevenZipFile(arquivo, mode='r') as z:
            z.extractall(path=destino)
        return True
    except Exception as e:
        print(f"ERRO py7zr: {e}", file=sys.stderr)
        return False
    # """Extrai .7z usando 7z do sistema."""
    # sete = _achar_7z()
    # if not sete:
    #     print("ERRO: 7-Zip nao encontrado. Instale 7-Zip ou PeaZip.", file=sys.stderr)
    #     return False
    # destino.mkdir(parents=True, exist_ok=True)
    # # -x extrai com caminhos completos, -o define destino, -y confirma tudo
    # r = subprocess.run(
    #     [sete, "x", str(arquivo), f"-o{destino}", "-y"],
    #     capture_output=True, text=True, timeout=300,
    # )
    # if r.returncode != 0:
    #     print(f"ERRO 7z: {r.stderr[:300]}", file=sys.stderr)
    #     return False
    # return True


def _gcc32_path() -> Path:
    return MINGW32_DIR / GCC32_REL


def _testar_gcc32(gcc: Path) -> bool:
    """Compila e executa hello.c com o compilador 32 bits."""
    if not gcc.exists():
        print(f"[teste] gcc nao existe: {gcc}", file=sys.stderr)
        return False

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        src = td_path / "h.c"
        exe = td_path / "h.exe"
        src.write_text(
            '#include <stdio.h>\nint main(void){printf("ok\\n");return 0;}',
            encoding="ascii",
        )

        import os
        bindir = str(gcc.parent)
        env = os.environ.copy()
        env["PATH"] = bindir + os.pathsep + env.get("PATH", "")

        # usar cwd=td e nomes relativos para evitar espacos no caminho
        r = subprocess.run(
            [str(gcc), "-O2", "h.c", "-o", "h.exe"],
            capture_output=True, text=True, timeout=60, env=env, cwd=str(td_path),
        )
        if r.returncode != 0:
            print(f"[teste] COMPILE FALHOU (rc={r.returncode})", file=sys.stderr)
            print(f"[teste] stdout: {r.stdout[:800]}", file=sys.stderr)
            print(f"[teste] stderr: {r.stderr[:800]}", file=sys.stderr)
            return False

        if not exe.exists():
            print(f"[teste] binario nao gerado: {exe}", file=sys.stderr)
            return False

        r = subprocess.run([str(exe)], capture_output=True, text=True, timeout=15, env=env)
        if r.returncode != 0:
            print(f"[teste] EXEC FALHOU (rc={r.returncode})", file=sys.stderr)
            print(f"[teste] stdout: {r.stdout[:800]}", file=sys.stderr)
            print(f"[teste] stderr: {r.stderr[:800]}", file=sys.stderr)
            return False

        if r.stdout.strip() != "ok":
            print(f"[teste] saida inesperada: {r.stdout!r}", file=sys.stderr)
            return False

        return True


def verificar_instalacao() -> dict:
    """Retorna estado da instalação do GCC 32 bits."""
    gcc = _gcc32_path()
    return {
        "path": str(MINGW32_DIR) if MINGW32_DIR.exists() else None,
        "gcc32": str(gcc) if gcc.exists() else None,
        "gcc32_ok": _testar_gcc32(gcc),
    }


def injetar_path_no_processo() -> None:
    """Adiciona mingw32/bin ao PATH do processo atual (nao persiste)."""
    bindir = str(MINGW32_DIR / "mingw32" / "bin")
    if not Path(bindir).exists():
        return
    atual = os.environ.get("PATH", "")
    if bindir not in atual.split(os.pathsep):
        os.environ["PATH"] = bindir + os.pathsep + atual
        print(f"PATH do processo atualizado: {bindir}")


def instalar(force: bool = False) -> bool:
    """Baixa e instala WinLibs i686 em thirdparty/mingw32/."""
    THIRDPARTY.mkdir(parents=True, exist_ok=True)

    # se já existe e funciona, não baixa de novo
    if not force:
        st = verificar_instalacao()
        if st["gcc32_ok"]:
            print(f"GCC 32 bits ja instalado: {st['gcc32']}")
            injetar_path_no_processo()
            return True

    # download
    arquivo = THIRDPARTY / "winlibs-i686.7z"
    print(f"Baixando WinLibs i686 (~108 MiB)...")
    print(f"URL: {WINLIBS_URL}")
    try:
        urllib.request.urlretrieve(WINLIBS_URL, arquivo)
    except Exception as e:
        print(f"ERRO download: {e}", file=sys.stderr)
        return False

    # validar checksum se disponível
    if WINLIBS_SHA256:
        # [PENDENTE: implementar validação SHA256]
        pass

    # extrair
    print("Extraindo...")
    if not _extrair_7z(arquivo, MINGW32_DIR):
        return False

    # limpar
    arquivo.unlink(missing_ok=True)

    # validar
    st = verificar_instalacao()
    if st["gcc32_ok"]:
        print(f"GCC 32 bits instalado: {st['gcc32']}")
        injetar_path_no_processo()
        return True
    else:
        print("ERRO: compilador 32 bits nao passou no teste de compilacao/execucao.",
              file=sys.stderr)
        return False

def _localizar_7z_local() -> Path | None:
    """Procura winlibs-i686.7z em thirdparty/ (evita re-download)."""
    candidatos = list(THIRDPARTY.glob("winlibs-i686*.7z"))
    if candidatos:
        return candidatos[0]
    return None


def instalar(force: bool = False) -> bool:
    THIRDPARTY.mkdir(parents=True, exist_ok=True)

    if not force:
        st = verificar_instalacao()
        if st["gcc32_ok"]:
            print(f"GCC 32 bits ja instalado: {st['gcc32']}")
            injetar_path_no_processo()
            return True

    # 1) tentar arquivo local primeiro
    arquivo = _localizar_7z_local()
    if arquivo:
        print(f"Usando arquivo local: {arquivo}")
    else:
        # 2) baixar se não existir
        arquivo = THIRDPARTY / "winlibs-i686.7z"
        print(f"Baixando WinLibs i686 (~108 MiB)...")
        print(f"URL: {WINLIBS_URL}")
        try:
            urllib.request.urlretrieve(WINLIBS_URL, arquivo)
        except Exception as e:
            print(f"ERRO download: {e}", file=sys.stderr)
            return False

    # validação SHA256 (se fixado)
    if WINLIBS_SHA256:
        import hashlib
        h = hashlib.sha256(arquivo.read_bytes()).hexdigest()
        if h != WINLIBS_SHA256:
            print(f"ERRO SHA256: esperado {WINLIBS_SHA256}, obtido {h}", file=sys.stderr)
            return False
        print("SHA256 OK")

    # extração
    print("Extraindo com py7zr...")
    if not _extrair_7z(arquivo, MINGW32_DIR):
        return False

    # limpar só se foi baixado agora (não apagar o local do usuário)
    if not _localizar_7z_local():
        arquivo.unlink(missing_ok=True)

    st = verificar_instalacao()
    if st["gcc32_ok"]:
        print(f"GCC 32 bits instalado: {st['gcc32']}")
        injetar_path_no_processo()
        return True
    print("ERRO: compilador 32 bits nao passou no teste.", file=sys.stderr)
    return False

def self_test() -> dict:
    """Valida instalacao ponta a ponta. Retorna dict com resultados."""
    resultados = {}

    # 1) py7zr disponível?
    try:
        import py7zr
        resultados["py7zr"] = True
    except ImportError:
        resultados["py7zr"] = False
        return resultados  # sem py7zr, não adianta continuar

    # 2) arquivo .7z presente?
    arquivo = _localizar_7z_local()
    resultados["arquivo_7z"] = str(arquivo) if arquivo else None

    # 3) diretório de instalação existe?
    resultados["mingw32_dir"] = MINGW32_DIR.exists()

    # 4) gcc32 compila e executa?
    st = verificar_instalacao()
    resultados["gcc32_path"] = st["gcc32"]
    resultados["gcc32_ok"] = st["gcc32_ok"]

    # 5) PATH injetado? (Injeta e depois verifica)
    injetar_path_no_processo()
    bindir = str(MINGW32_DIR / "mingw32" / "bin")
    resultados["path_injetado"] = bindir in os.environ.get("PATH", "").split(os.pathsep)
    
    return resultados
