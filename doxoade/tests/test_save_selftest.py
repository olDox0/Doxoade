# doxoade/tests/test_save_selftest.py
# doxoade/tests/test_save_selftest.py
"""Self-test do comando save em 4 camadas."""
import sys
import subprocess
import importlib.util
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SAVE_PY = PROJECT_ROOT / "doxoade" / "commands" / "git_systems" / "save.py"

results = []

def report(name, ok, detail=""):
    status = "✔ PASS" if ok else "✘ FAIL"
    results.append((name, ok, detail))
    print(f"  {status}  {name}" + (f"  ({detail})" if detail else ""))

print("=" * 70)
print("🧪 SELF-TEST :: save.py")
print("=" * 70)

# ── CAMADA 1: Sintaxe ──────────────────────────────────────
print("\n[1/4] Sintaxe (py_compile)")
r = subprocess.run(
    [sys.executable, "-m", "py_compile", str(SAVE_PY)],
    capture_output=True, text=True
    encoding='utf-8', errors='replace'
)
report("py_compile save.py", r.returncode == 0, r.stderr.strip() or "OK")

# ── CAMADA 2: Import + Decorators do Click ─────────────────
print("\n[2/4] Import do módulo")
try:
    spec = importlib.util.spec_from_file_location("save_mod", SAVE_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    save_cmd = getattr(mod, "save", None)
    report("import save.py", save_cmd is not None)
    
    if save_cmd:
        # Verifica parâmetros da função
        import inspect
        sig = inspect.signature(save_cmd.callback if hasattr(save_cmd, 'callback') else save_cmd)
        params = list(sig.parameters.keys())
        
        has_force = "force" in params
        has_force_save = "force_save" in params
        has_force_merge = "force_merge" in params
        
        report("parâmetro 'force' existe", has_force)
        report("parâmetro 'force_save' OU 'force_merge' existe", 
               has_force_save or has_force_merge,
               f"params={params[-4:]}")
        
        # Detecta duplicatas
        dupes = [p for p in params if params.count(p) > 1]
        report("sem parâmetros duplicados", len(dupes) == 0, 
               f"duplicatas: {set(dupes)}" if dupes else "OK")
except Exception as e:
    report("import save.py", False, f"{type(e).__name__}: {e}")

# ── CAMADA 3: Click Parser (help) ──────────────────────────
print("\n[3/4] Click parser (--help)")
r = subprocess.run(
    [sys.executable, "-m", "doxoade", "save", "--help"],
    capture_output=True, text=True, cwd=str(PROJECT_ROOT),
    encoding='utf-8', errors='replace'  # ← Adicione estes parâmetros
)
report("doxoade save --help", r.returncode == 0, 
       f"exit={r.returncode}" if r.returncode else "OK")

# Verifica se as flags estão registradas
help_text = r.stdout + r.stderr
for flag in ["--force", "--alfa", "--apply", "--smart"]:
    report(f"flag {flag} registrada", flag in help_text)

# Detecta warning de duplicação
if "used more than once" in help_text.lower() or "duplicate" in help_text.lower():
    report("sem warning de duplicação", False, "Click detectou decorator duplicado")

# ── CAMADA 4: Dry-Run ──────────────────────────────────────
print("\n[4/4] Dry-Run (doxoade save --alfa)")
r = subprocess.run(
    [sys.executable, "-m", "doxoade", "save", "--alfa"],
    capture_output=True, text=True, cwd=str(PROJECT_ROOT)
    encoding='utf-8', errors='replace'
)
report("doxoade save --alfa (dry-run)", r.returncode == 0,
       f"exit={r.returncode}")
if "DRY-RUN" in r.stdout or "Padrão Doxoade" in r.stdout:
    report("mensagem DRY-RUN emitida", True)
else:
    report("mensagem DRY-RUN emitida", False, r.stdout[:200])

# ── RESUMO ─────────────────────────────────────────────────
print("\n" + "=" * 70)
passed = sum(1 for _, ok, _ in results if ok)
total = len(results)
print(f"📊 RESULTADO: {passed}/{total} testes passaram")
if passed == total:
    print("✔ SAVE está operacional.")
else:
    print("✘ Corrigir bugs antes de prosseguir.")
print("=" * 70)

sys.exit(0 if passed == total else 1)
