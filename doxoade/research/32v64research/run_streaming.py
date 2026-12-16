#!/usr/bin/env python3
import csv
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
import statistics
import psutil

TS = datetime.now().strftime("%Y%m%d_%H%M%S")
BASE = Path(__file__).resolve().parent
WORKLOADS = BASE / "workloads"
BIN = BASE / "bin"
RESULTS = BASE / "results"
LOGS = BASE / "logs"

GCC32 = Path(r"C:\mingw32\mingw32\bin\i686-w64-mingw32-gcc.exe")
GCC64 = Path(r"C:\Users\olDox222\Documents\A20251122\DOSSIER\Altonomo\Projetos_E_Programas\Projeto OADE\doxoade\thirdparty\w64devkit\bin\gcc.exe")
PYTHON = sys.executable

TAMANHOS = [100_000, 1_000_000, 10_000_000]
TIPOS = [32, 16, 8]
REP_C = 15
REP_PY = 5
WARMUP = 2

def log(level, msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [{level}] {msg}")

def compilar(gcc, src, out):
    env = os.environ.copy()
    env["PATH"] = str(gcc.parent) + os.pathsep + env.get("PATH", "")
    r = subprocess.run([str(gcc), "-O2", src.name, "-o", str(out)],
                       capture_output=True, text=True, cwd=str(WORKLOADS), env=env, timeout=120)
    if r.returncode != 0:
        log("ERROR", f"compile falhou: {src.name}\n{r.stderr[:500]}")
        return False
    return True

def medir(cmd, cwd, timeout=180):
    env = os.environ.copy()
    if cmd[0].endswith(".exe"):
        env["PATH"] = str(Path(cmd[0]).parent) + os.pathsep + env.get("PATH", "")
    t0 = time.perf_counter()
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=str(cwd), env=env)
        proc = psutil.Process(p.pid)
        peak_rss = 0
        while p.poll() is None:
            try:
                mem = proc.memory_info()
                if mem.rss > peak_rss: peak_rss = mem.rss
            except psutil.NoSuchProcess: break
            time.sleep(0.005)
        stdout, stderr = p.communicate(timeout=timeout)
        t1 = time.perf_counter()
        cs = None
        for linha in stdout.splitlines():
            if linha.startswith("checksum="): cs = linha.split("=",1)[1].strip()
        return {"wall_ms": (t1-t0)*1000, "rss_kb": peak_rss//1024, "checksum": cs, "rc": p.returncode}
    except Exception as e:
        return {"wall_ms": 0, "rss_kb": 0, "checksum": None, "rc": -1}

def main():
    RESULTS.mkdir(exist_ok=True)
    LOGS.mkdir(exist_ok=True)

    log("INFO", "compilando streaming")
    src = WORKLOADS / "streaming.c"
    bin32 = BIN / "streaming_32.exe"
    bin64 = BIN / "streaming_64.exe"
    if not compilar(GCC32, src, bin32) or not compilar(GCC64, src, bin64):
        return 1

    csv_path = RESULTS / f"streaming_{TS}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["tam", "tipo", "lang", "bits", "rep", "wall_ms", "rss_kb", "checksum", "valid"])

        def registrar(tam, tipo, lang, bits, rep, res):
            valid = res["rc"] == 0 and res["checksum"] is not None
            writer.writerow([tam, tipo, lang, bits, rep, f"{res['wall_ms']:.2f}", res["rss_kb"], res["checksum"], valid])

        for tam in TAMANHOS:
            for tipo in TIPOS:
                log("INFO", f"C 32 bits | tam={tam} tipo=int{tipo}")
                cmd = [str(bin32), str(tam), str(tipo)]
                for _ in range(WARMUP): medir(cmd, BIN)
                for rep in range(1, REP_C+1):
                    registrar(tam, tipo, "c", "32", rep, medir(cmd, BIN))

                log("INFO", f"C 64 bits | tam={tam} tipo=int{tipo}")
                cmd = [str(bin64), str(tam), str(tipo)]
                for _ in range(WARMUP): medir(cmd, BIN)
                for rep in range(1, REP_C+1):
                    registrar(tam, tipo, "c", "64", rep, medir(cmd, BIN))

                # Python apenas para arrays menores (evitar 10^7 que demora muito)
                if tam <= 1_000_000:
                    log("INFO", f"Python 64 | tam={tam} tipo=int{tipo}")
                    cmd = [PYTHON, str(WORKLOADS / "streaming.py"), str(tam), str(tipo)]
                    for _ in range(WARMUP): medir(cmd, WORKLOADS)
                    for rep in range(1, REP_PY+1):
                        registrar(tam, tipo, "python", "64", rep, medir(cmd, WORKLOADS))

    log("INFO", f"csv salvo em {csv_path}")
    gerar_relatorio(csv_path, RESULTS / f"streaming_report_{TS}.md")
    return 0

def gerar_relatorio(csv_path, out_path):
    with open(csv_path, encoding="utf-8") as f:
        dados = list(csv.DictReader(f))
    grupos = {}
    for r in dados:
        if r["valid"] != "True": continue
        key = (int(r["tam"]), int(r["tipo"]), r["lang"], r["bits"])
        if key not in grupos: grupos[key] = []
        grupos[key].append((float(r["wall_ms"]), int(r["rss_kb"])))

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Relatório de Streaming: Largura de Banda e Quantização\n\n")
        f.write(f"*Gerado em {csv_path.name}*\n\n")

        f.write("## 1. C: Wall Time (ms) por tipo e arquitetura\n\n")
        f.write("| TAM | Tipo | C 32 | C 64 | Razão (64/32) |\n|---|---|---|---|---|\n")
        for tam in TAMANHOS:
            for tipo in TIPOS:
                t32 = grupos.get((tam, tipo, "c", "32"))
                t64 = grupos.get((tam, tipo, "c", "64"))
                m32 = statistics.median([x[0] for x in t32]) if t32 else None
                m64 = statistics.median([x[0] for x in t64]) if t64 else None
                s32 = f"{m32:.2f}" if m32 else "N/A"
                s64 = f"{m64:.2f}" if m64 else "N/A"
                razao = f"{m64/m32:.2f}x" if m32 and m64 else "N/A"
                f.write(f"| {tam} | int{tipo} | {s32} | {s64} | {razao} |\n")

        f.write("\n## 2. C: Impacto da Quantização (int32 vs int16 vs int8)\n\n")
        f.write("| TAM | int32 (ms) | int16 (ms) | int8 (ms) | Ganho int8/int32 |\n|---|---|---|---|---|\n")
        for tam in TAMANHOS:
            t32 = grupos.get((tam, 32, "c", "64"))
            t16 = grupos.get((tam, 16, "c", "64"))
            t8 = grupos.get((tam, 8, "c", "64"))
            m32 = statistics.median([x[0] for x in t32]) if t32 else None
            m16 = statistics.median([x[0] for x in t16]) if t16 else None
            m8 = statistics.median([x[0] for x in t8]) if t8 else None
            ganho = f"{m32/m8:.2f}x" if m32 and m8 else "N/A"
            f.write(f"| {tam} | {m32:.2f} | {m16:.2f} | {m8:.2f} | {ganho} |\n" if m32 and m16 and m8 else f"| {tam} | N/A | N/A | N/A | N/A |\n")

        f.write("\n## 3. C: Pico de RSS (KB)\n\n")
        f.write("| TAM | Tipo | C 32 | C 64 | Razão |\n|---|---|---|---|---|\n")
        for tam in TAMANHOS:
            for tipo in TIPOS:
                r32 = grupos.get((tam, tipo, "c", "32"))
                r64 = grupos.get((tam, tipo, "c", "64"))
                s32 = statistics.median([x[1] for x in r32]) if r32 else None
                s64 = statistics.median([x[1] for x in r64]) if r64 else None
                razao = f"{s64/s32:.2f}x" if s32 and s64 else "N/A"
                f.write(f"| {tam} | int{tipo} | {s32:,} | {s64:,} | {razao} |\n" if s32 and s64 else f"| {tam} | int{tipo} | N/A | N/A | N/A |\n")

if __name__ == "__main__":
    sys.exit(main())
