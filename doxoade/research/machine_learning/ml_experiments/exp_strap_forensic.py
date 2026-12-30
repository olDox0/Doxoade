# doxoade/research/machine_learning/ml_experiments/exp_strap_forensic.py
"""
Análise Forense: Comparar PASSO 4 do gru_strap.c vs gru_backward_optimized.c
Objetivo: Identificar o bug exato no cálculo do gradiente do gate R
"""
import sys
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

def extract_passo4(filepath: str) -> str:
    """Extrai o PASSO 4 de um arquivo C."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Encontrar PASSO 4
    start_marker = "PASSO 4:"
    end_marker = "PASSO 5:"
    
    start_idx = content.find(start_marker)
    if start_idx == -1:
        return "PASSO 4 não encontrado"
    
    end_idx = content.find(end_marker, start_idx)
    if end_idx == -1:
        end_idx = len(content)
    
    passo4 = content[start_idx:end_idx]
    return passo4

def compare_passo4():
    """Compara PASSO 4 entre STRAP e optimized."""
    strap_path = Path(__file__).resolve().parents[1] / "native" / "gru_strap.c"
    optimized_path = Path(__file__).resolve().parents[1] / "native" / "gru_backward_optimized.c"
    
    print("=" * 70)
    print("🔬 ANÁLISE FORENSE: PASSO 4 (Gradiente do Gate R)")
    print("=" * 70)
    
    print("\n[1/2] Extraindo PASSO 4 do gru_strap.c...")
    passo4_strap = extract_passo4(str(strap_path))
    print(f"  Tamanho: {len(passo4_strap)} caracteres")
    
    print("\n[2/2] Extraindo PASSO 4 do gru_backward_optimized.c...")
    passo4_optimized = extract_passo4(str(optimized_path))
    print(f"  Tamanho: {len(passo4_optimized)} caracteres")
    
    print("\n" + "=" * 70)
    print("📄 PASSO 4 - gru_strap.c:")
    print("=" * 70)
    print(passo4_strap[:2000])  # Primeiros 2000 chars
    
    print("\n" + "=" * 70)
    print("📄 PASSO 4 - gru_backward_optimized.c (referência):")
    print("=" * 70)
    print(passo4_optimized[:2000])
    
    # Análise de diferenças
    print("\n" + "=" * 70)
    print("🔍 ANÁLISE DE DIFERENÇAS:")
    print("=" * 70)
    
    # Procurar por padrões críticos
    critical_patterns = [
        ("grad_concat[b * concat_dim + k] +=", "Acumulação com +="),
        ("grad_concat[b * concat_dim + k] =", "Atribuição direta (BUG?)"),
        ("memset(grad_concat, 0", "Zerar buffer antes de usar"),
    ]
    
    for pattern, description in critical_patterns:
        in_strap = pattern in passo4_strap
        in_optimized = pattern in passo4_optimized
        
        status = "✓" if in_strap == in_optimized else "✗"
        print(f"  {status} {description}:")
        print(f"      STRAP:      {'✓ presente' if in_strap else '✗ ausente'}")
        print(f"      OPTIMIZED:  {'✓ presente' if in_optimized else '✗ ausente'}")

if __name__ == "__main__":
    compare_passo4()
