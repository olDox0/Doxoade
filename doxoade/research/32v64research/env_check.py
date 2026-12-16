#!/usr/bin/env python3
"""
env_check.py — Fase 1 do 32v64research.

Diagnostica o ambiente e grava:
  logs/env_<ts>.log          (legível)
  logs/env_state_<ts>.json   (contrato consumido pelas fases 2 e 4)

Não instala nada. Não altera configuração do sistema.
"""
from __future__ import annotations

import glob
import json
import platform
import re
import shutil
import struct
import subprocess
import sys, os
import tempfile
from datetime import datetime
from pathlib import Path

try:
    import psutil
except ImportError:
    print("ERRO: psutil não instalado. Rode: pip install psutil", file=sys.stderr)
    sys.exit(2)

TS = datetime.now().strftime("%Y%m%d_%H%M%S")
OUT_DIR = Path("logs")
LOG_PATH = OUT_DIR / f"env_{TS}.log"
JSON_PATH = OUT_DIR / f"env_state_{TS}.json"

_estado: dict = {}
_avisos: list[dict] = []


def log(level: str, msg: str) -> None:
    linha = f"[{datetime.now().strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3]}] [{level}] {msg}"
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(linha + "\n")
    print(linha)


def aviso(tag: str, msg: str) -> None:
    _avisos.append({"tag": tag, "msg": msg})
    log("WARN", f"{tag} — {msg}")


def run_cmd(cmd: list[str], timeout: int = 30) -> dict:
    """Executa comando externo. Retorna dict com ok/out/err/rc."""
    try:
        r = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        return {"ok": r.returncode == 0, "out": r.stdout.strip(),
                "err": r.stderr.strip(), "rc": r.returncode}
    except subprocess.TimeoutExpired:
        return {"ok": False, "out": "", "err": "timeout", "rc": -1}
    except FileNotFoundError:
        return {"ok": False, "out": "", "err": "not found", "rc": -1}

TS = datetime.now().strftime("%Y%m%d_%H%M%S")
OUT_DIR = Path("logs")
LOG_PATH = OUT_DIR / f"env_{TS}.log"
JSON_PATH = OUT_DIR / f"env_state_{TS}.json"

_estado: dict = {}
_avisos: list[dict] = []


def log(level: str, msg: str) -> None:
    linha = f"[{datetime.now().strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3]}] [{level}] {msg}"
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(linha + "\n")
    print(linha)


def aviso(tag: str, msg: str) -> None:
    _avisos.append({"tag": tag, "msg": msg})
    log("WARN", f"{tag} — {msg}")


def run_cmd(cmd: list[str], timeout: int = 30) -> dict:
    """Executa comando externo. Retorna dict com ok/out/err/rc."""
    try:
        r = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        return {"ok": r.returncode == 0, "out": r.stdout.strip(),
                "err": r.stderr.strip(), "rc": r.returncode}
    except subprocess.TimeoutExpired:
        return {"ok": False, "out": "", "err": "timeout", "rc": -1}
    except FileNotFoundError:
        return {"ok": False, "out": "", "err": "not found", "rc": -1}

def get_sistema() -> None:
    log("INFO", "coletando SO e hardware")
    uname = platform.uname()
    vm = psutil.virtual_memory()

    boot = datetime.fromtimestamp(psutil.boot_time())
    uptime_min = (datetime.now() - boot).total_seconds() / 60

    _estado["os"] = {
        "name": uname.system,
        "version": uname.version,
        "release": uname.release,
        "build": platform.win32_ver()[1] if sys.platform == "win32" else None,
        "architecture": uname.machine,
        "uptime_min": round(uptime_min, 1),
    }

    # CPU: nome e MHz vêm do CIM; contagem vem do psutil
    cpu_name, cpu_mhz = None, None
    if sys.platform == "win32":
        r = run_cmd(["powershell", "-NoProfile", "-Command",
                     "Get-CimInstance Win32_Processor | "
                     "Select-Object -First 1 Name,MaxClockSpeed | "
                     "ConvertTo-Json -Compress"])
        if r["ok"] and r["out"]:
            try:
                d = json.loads(r["out"])
                cpu_name = d.get("Name")
                cpu_mhz = d.get("MaxClockSpeed")
            except json.JSONDecodeError:
                pass
    _estado["cpu"] = {
        "name": cpu_name or uname.processor or "desconhecido",
        "cores": psutil.cpu_count(logical=False),
        "threads": psutil.cpu_count(logical=True),
        "max_mhz": cpu_mhz,
    }
    _estado["ram"] = {
        "total_kb": vm.total // 1024,
        "free_kb": vm.available // 1024,
    }

    if uptime_min < 30:
        aviso("uptime_curto", "uptime menor que 30 min; servicos de boot podem estar ativos")

def get_python() -> None:
    log("INFO", "coletando Python")
    _estado["python_atual"] = {
        "bits": struct.calcsize("P") * 8,
        "version": platform.python_version(),
        "path": sys.executable,
    }

    # procurar Python 32 bits em caminhos conhecidos (heurístico, sem instalar)
    candidatos: list[str] = []
    if sys.platform == "win32":
        pf86 = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
        localapp = Path(os.environ.get("LOCALAPPDATA", ""))
        candidatos += [str(p) for p in pf86.glob(r"Python*\python.exe")]
        if localapp:
            candidatos += [str(p) for p in localapp.glob(r"Programs\Python\Python*-32\python.exe")]
    else:
        candidatos += glob.glob("/usr/bin/python3*") + glob.glob("/usr/local/bin/python3*")

    py32 = None
    for exe in candidatos:
        r = run_cmd([exe, "-c", "import struct; print(struct.calcsize('P')*8)"])
        if r["ok"] and r["out"].strip() == "32":
            py32 = exe
            break
    _estado["python32"] = py32
    if py32 is None:
        aviso("python32_ausente",
              "Python 32 bits nao encontrado; combinacoes Python/32 serao puladas")

HELLO_C = '#include <stdio.h>\nint main(void){ printf("ok\\n"); return 0; }\n'


def test_compilacao(gcc: str, flag: str) -> dict:
    """Compila E executa hello.c. Compilar sem executar não prova WOW64 funcional."""
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "hello.c"
        exe = Path(td) / "hello.exe"
        src.write_text(HELLO_C, encoding="ascii")

        c = run_cmd([gcc, flag, "-O2", str(src), "-o", str(exe)])
        if not c["ok"]:
            return {"ok": False, "motivo": f"compile_fail: {c['err'][:200]}"}

        r = run_cmd([str(exe)])
        if not r["ok"]:
            return {"ok": False, "motivo": f"run_fail: {r['err'][:200]}"}
        if r["out"].strip() != "ok":
            return {"ok": False, "motivo": "output_inesperado"}
        return {"ok": True, "motivo": ""}


def get_toolchain() -> None:
    log("INFO", "coletando toolchain C")
    gcc = shutil.which("gcc")
    if not gcc:
        _estado["gcc"] = None
        aviso("gcc_ausente", "gcc nao encontrado no PATH; Fase 2 precisara instalar toolchain")
        return

    versao = run_cmd([gcc, "--version"])
    _estado["gcc"] = {
        "path": gcc,
        "version": versao["out"].splitlines()[0] if versao["ok"] and versao["out"] else None,
        "m32_ok": test_compilacao(gcc, "-m32")["ok"],
        "m64_ok": test_compilacao(gcc, "-m64")["ok"],
    }
    if not _estado["gcc"]["m32_ok"]:
        aviso("gcc_m32_falhou",
              "gcc nao compila/executa -m32; Fase 2 precisara de toolchain 32 bits")
    if not _estado["gcc"]["m64_ok"]:
        aviso("gcc_m64_falhou", "gcc nao compila/executa -m64")


def get_hypervisor() -> None:
    log("INFO", "coletando estado do hypervisor")
    launch = None
    if sys.platform == "win32":
        r = run_cmd(["bcdedit", "/enum", "{current}"])
        if r["ok"]:
            m = re.search(r"hypervisorlaunchtype\s+(\w+)", r["out"])
            if m:
                launch = m.group(1)
        else:
            # bcdedit exige admin; degradação graciosa
            aviso("bcdedit_sem_admin",
                  "bcdedit indisponivel (requer admin?); hypervisorlaunchtype nao registrado")

    cs_hv = False
    if sys.platform == "win32":
        r = run_cmd(["powershell", "-NoProfile", "-Command",
                     "(Get-CimInstance Win32_ComputerSystem).HypervisorPresent"])
        cs_hv = r["ok"] and r["out"].strip().lower() == "true"

    ativo = (launch == "Auto") and cs_hv
    _estado["hypervisor"] = {
        "launch_type": launch,
        "cs_hypervisor": cs_hv,
        "ativo": ativo,
    }
    if ativo:
        aviso("hypervisor_ativo",
              "Hyper-V ativo; medicoes podem estar distorcidas (variavel nao-controlada)")


def get_energia() -> None:
    log("INFO", "coletando plano de energia")
    plano = None
    if sys.platform == "win32":
        r = run_cmd(["powercfg", "/getactivescheme"])
        if r["ok"]:
            plano = r["out"]
    _estado["energia"] = {"plano": plano}
    if plano and not re.search(r"Alto desempenho|High performance", plano):
        aviso("energia_nao_alto_desempenho",
              "plano de energia nao e Alto desempenho; considerar trocar antes da bateria")


def get_pagefile() -> None:
    log("INFO", "coletando pagefile")
    swap = psutil.swap_memory()
    _estado["pagefile"] = {
        "total_mb": swap.total // (1024 * 1024),
        "used_mb": swap.used // (1024 * 1024),
        "free_mb": swap.free // (1024 * 1024),
    }

def save_estado() -> None:
    _estado["avisos"] = _avisos
    _estado["timestamp"] = TS
    _estado["script_version"] = "0.1.0"
    JSON_PATH.write_text(
        json.dumps(_estado, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    log("INFO", f"estado salvo em {JSON_PATH}")


def write_resumo() -> None:
    log("INFO", "=== resumo ===")
    os_ = _estado["os"]
    cpu = _estado["cpu"]
    ram = _estado["ram"]
    log("INFO", f"SO: {os_['name']} build {os_.get('build')} ({os_['architecture']})")
    log("INFO", f"CPU: {cpu['name']} ({cpu['cores']}C/{cpu['threads']}T, {cpu['max_mhz']} MHz)")
    log("INFO", f"RAM: {ram['total_kb']:,} KB total, {ram['free_kb']:,} KB livre")
    log("INFO", f"Python atual: {_estado['python_atual']['bits']} bits "
                f"({_estado['python_atual']['version']})")
    py32 = _estado["python32"] or "ausente"
    log("INFO", f"Python 32 bits: {py32}")
    gcc = _estado["gcc"]
    if gcc:
        log("INFO", f"gcc: {gcc['version']} (m32={gcc['m32_ok']}, m64={gcc['m64_ok']})")
    else:
        log("INFO", "gcc: ausente")
    log("INFO", f"Hyper-V ativo: {_estado['hypervisor']['ativo']}")
    log("INFO", f"Avisos: {len(_avisos)}")
    for a in _avisos:
        log("WARN", f"  - {a['tag']}: {a['msg']}")

    # veredito de viabilidade
    pode_c = bool(gcc) and (gcc["m32_ok"] or gcc["m64_ok"])
    pode_py = _estado["python_atual"] is not None
    log("INFO", f"viabilidade: C={pode_c} Python={pode_py}")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    log("INFO", f"env_check iniciado (ts={TS})")

    get_sistema()
    get_python()
    get_toolchain()
    get_hypervisor()
    get_energia()
    get_pagefile()

    save_estado()
    write_resumo()
    log("INFO", "env_check concluido")
    print(f"\nLog:  {LOG_PATH}")
    print(f"JSON: {JSON_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

