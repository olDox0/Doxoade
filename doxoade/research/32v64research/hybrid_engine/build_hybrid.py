import subprocess
import os
from pathlib import Path

GCC32 = Path(r"C:\mingw32\mingw32\bin\i686-w64-mingw32-gcc.exe")
GCC64 = Path(r"C:\Users\olDox222\Documents\A20251122\DOSSIER\Altonomo\Projetos_E_Programas\Projeto OADE\doxoade\thirdparty\w64devkit\bin\gcc.exe")

BASE = Path(__file__).resolve().parent
WORKER_C = BASE / "worker.c"
LIB_C = BASE / "workloads_lib.c"
OUT32 = BASE / "worker_32.exe"
OUT64 = BASE / "worker_64.exe"

def compilar(gcc, src, out, extra_src=None):
    if not gcc.exists():
        print(f"compilador ausente: {gcc}")
        return False
    env = os.environ.copy()
    env["PATH"] = str(gcc.parent) + os.pathsep + env.get("PATH", "")
    
    cmd = [str(gcc), "-O2", "-o", str(out)]
    if extra_src:
        cmd.append(str(extra_src))
    cmd.append(str(src))
    
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(BASE), env=env)
    if r.returncode != 0:
        print(f"erro ao compilar {src.name}:\n{r.stderr[:500]}")
        return False
    return True

if __name__ == "__main__":
    if compilar(GCC32, WORKER_C, OUT32, LIB_C) and compilar(GCC64, WORKER_C, OUT64, LIB_C):
        print("workers compilados com sucesso")
    else:
        print("falha na compilação")
