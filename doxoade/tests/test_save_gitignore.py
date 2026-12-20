"""Self-test do sensor de .gitignore no save."""
import sys
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SAVE_PY = PROJECT_ROOT / "doxoade" / "commands" / "git_systems" / "save.py"

print("=" * 70)
print("🧪 SELF-TEST :: save.py (gitignore sensor)")
print("=" * 70)

# Teste 1: Sintaxe
print("\n[1/3] Sintaxe (py_compile)")
r = subprocess.run(
    [sys.executable, "-m", "py_compile", str(SAVE_PY)],
    capture_output=True, text=True
)
if r.returncode == 0:
    print("  ✔ PASS  py_compile save.py")
else:
    print(f"  ✘ FAIL  {r.stderr}")
    sys.exit(1)

# Teste 2: Import
print("\n[2/3] Import do módulo")
try:
    from doxoade.commands.git_systems.save import save
    print("  ✔ PASS  import save.py")
except Exception as e:
    print(f"  ✘ FAIL  {e}")
    sys.exit(1)

# Teste 3: Parâmetros
print("\n[3/3] Parâmetros do Click")
import inspect
sig = inspect.signature(save.callback)
params = list(sig.parameters.keys())

required = ['force_ignore', 'purge_ignore']
missing = [p for p in required if p not in params]

if missing:
    print(f"  ✘ FAIL  Parâmetros ausentes: {missing}")
    sys.exit(1)
else:
    print(f"  ✔ PASS  force_ignore e purge_ignore presentes")

print("\n" + "=" * 70)
print("✔ Todos os testes passaram!")
print("=" * 70)