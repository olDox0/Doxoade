# doxoade/research/machine_learning/ml_experiments/exp_dll_check.py
"""
Verificar qual DLL está sendo carregada pelo CommandPredictor
"""
import sys
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

print("=" * 70)
print("🔍 VERIFICAÇÃO: Qual DLL está sendo carregada?")
print("=" * 70)

# Teste 1: Verificar imports
print("\n[1/3] Verificando imports no command_predictor.py...")
cp_path = Path(__file__).resolve().parents[1] / "ml_core" / "from_scratch" / "command_predictor.py"

with open(cp_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Procurar por imports de backend C
if "gru_c_optimized" in content:
    print("  ✓ command_predictor.py importa gru_c_optimized")
elif "gru_c" in content:
    print("  ⚠ command_predictor.py importa gru_c (antigo)")
else:
    print("  ✗ command_predictor.py NÃO importa backend C")

# Teste 2: Verificar gru_c_optimized.py
print("\n[2/3] Verificando gru_c_optimized.py...")
gco_path = Path(__file__).resolve().parents[1] / "native" / "gru_c_optimized.py"

if gco_path.exists():
    with open(gco_path, 'r', encoding='utf-8') as f:
        gco_content = f.read()
    
    if "gru_backward_optimized.dll" in gco_content:
        print("  ✓ gru_c_optimized.py carrega gru_backward_optimized.dll")
    elif "gru_backward.dll" in gco_content:
        print("  ✗ gru_c_optimized.py carrega gru_backward.dll (ERRADA!)")
    else:
        print("  ? gru_c_optimized.py não especifica DLL explicitamente")
else:
    print("  ✗ gru_c_optimized.py NÃO existe")

# Teste 3: Verificar DLLs disponíveis
print("\n[3/3] Verificando DLLs disponíveis...")
native_dir = Path(__file__).resolve().parents[1] / "native"

dlls = list(native_dir.glob("*.dll"))
print(f"  DLLs encontradas: {len(dlls)}")
for dll in dlls:
    size_mb = dll.stat().st_size / 1024 / 1024
    print(f"    - {dll.name} ({size_mb:.2f}MB)")

print("\n" + "=" * 70)
print("📋 CONCLUSÃO:")
print("=" * 70)
print("  Se o benchmark está carregando gru_backward.dll (antiga),")
print("  então o command_predictor.py precisa ser atualizado para")
print("  importar gru_c_optimized em vez de gru_c.")
