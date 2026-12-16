#!/usr/bin/env python3
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

TS = datetime.now().strftime("%Y%m%d_%H%M%S")
BASE = Path(__file__).resolve().parent
WORKLOADS = BASE / "workloads"
BIN = BASE / "bin"
LOGS = BASE / "logs"
MANIFEST = LOGS / f"workload_manifest_{TS}.json"

# Caminhos absolutos (ajuste se necessario)
GCC32 = Path(r"C:\mingw32\mingw32\bin\i686-w64-mingw32-gcc.exe")
GCC64 = Path(r"C:\Users\olDox222\Documents\A20251122\DOSSIER\Altonomo\Projetos_E_Programas\Projeto OADE\doxoade\thirdparty\w64devkit\bin\gcc.exe")

WORKLOAD_NAMES = ["cpu_bound", "mem_bound", "ptr_heavy"]
FLAGS = ["-O2"]

def log(level, msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [{level}] {msg}")

def compilar(gcc: Path, src: Path, out: Path) -> bool:
    if not gcc.exists():
        log("WARN", f"compilador ausente: {gcc}")
        return False
    BIN.mkdir(parents=True, exist_ok=True)
    
    # Injetar o diretório do compilador no PATH para usar o as.exe correto
    import os
    env = os.environ.copy()
    bindir = str(gcc.parent)
    env["PATH"] = bindir + os.pathsep + env.get("PATH", "")
    
    r = subprocess.run([str(gcc), "-B", bindir, *FLAGS, src.name, "-o", str(out)],
                       capture_output=True, text=True, timeout=120, 
                       cwd=str(WORKLOADS), env=env)
    if r.returncode != 0:
        log("ERROR", f"compile falhou: {src.name}\n{r.stderr[:500]}")
        return False
    return True

def executar_checksum(binario: Path) -> str | None:
    try:
        r = subprocess.run([str(binario)], capture_output=True, text=True, timeout=30)
        if r.returncode != 0:
            log("ERROR", f"exec falhou: {binario.name} (rc={r.returncode})")
            return None
        for linha in r.stdout.splitlines():
            if linha.startswith("checksum="):
                return linha.split("=", 1)[1].strip()
    except subprocess.TimeoutExpired:
        log("ERROR", f"timeout: {binario.name}")
    return None

def main() -> int:
    LOGS.mkdir(parents=True, exist_ok=True)
    manifest = {}

    for nome in WORKLOAD_NAMES:
        src = WORKLOADS / f"{nome}.c"
        if not src.exists():
            log("WARN", f"workload ausente: {src}")
            continue
        
        entry = {}
        out32 = BIN / f"{nome}_32.exe"
        out64 = BIN / f"{nome}_64.exe"

        # 32 bits
        if compilar(GCC32, src, out32):
            cs32 = executar_checksum(out32)
            if cs32:
                entry["32"] = {"bin": str(out32), "checksum": cs32}

        # 64 bits
        if compilar(GCC64, src, out64):
            cs64 = executar_checksum(out64)
            if cs64:
                entry["64"] = {"bin": str(out64), "checksum": cs64}

        # validar
        if "32" in entry and "64" in entry:
            if entry["32"]["checksum"] == entry["64"]["checksum"]:
                entry["valido"] = True
                entry["checksum_esperado"] = entry["32"]["checksum"]
                log("INFO", f"{nome}: checksum OK ({entry['checksum_esperado']})")
            else:
                entry["valido"] = False
                log("ERROR", f"{nome}: checksum divergente 32 vs 64")
                log("ERROR", f"  32: {entry['32']['checksum']}")
                log("ERROR", f"  64: {entry['64']['checksum']}")
        else:
            entry["valido"] = False
            log("WARN", f"{nome}: apenas um dos bits compilou")

        manifest[nome] = entry

    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    log("INFO", f"manifest salvo em {MANIFEST}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
