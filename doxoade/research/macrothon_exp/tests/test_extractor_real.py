"""Teste da Fase 1: extrator AST sobre diff.py REAL."""
from pathlib import Path
import sys

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from extractor import extract_file


def main():
    # Caminho para o diff.py real
    real_diff = Path(__file__).parent.parent.parent.parent / "commands" / "diff.py"
    
    if not real_diff.exists():
        print(f"ERRO: Arquivo não encontrado em {real_diff}")
        print("Tentando caminho alternativo...")
        # Tenta caminho absoluto baseado na estrutura do projeto
        real_diff = Path("C:/Users/Victor Alexandre/Documents/doxoade_proj/doxoade/doxoade/commands/diff.py")
    
    if not real_diff.exists():
        print(f"ERRO: Arquivo não encontrado em {real_diff}")
        return
    
    print(f"Processando: {real_diff}\n")
    output = extract_file(real_diff, "doxoade.commands.diff")
    print(output)
    print("\n" + "=" * 60)
    print("ANÁLISE:")
    print("  - Quantos DEF foram gerados?")
    print("  - Os imports internos foram capturados?")
    print("  - As chamadas _run_standard_diff e _run_legacy_audit aparecem?")
    print("  - Os contratos batem com o código real?")


if __name__ == "__main__":
    main()
