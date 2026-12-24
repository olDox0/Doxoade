"""Teste da Fase 3: extrator AST sobre check.py REAL (caso complexo)."""
from pathlib import Path
import sys

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from extractor import extract_file


def main():
    # Caminho para o check.py real
    check_path = Path("C:/Users/Victor Alexandre/Documents/doxoade_proj/doxoade/doxoade/commands/check.py")
    
    if not check_path.exists():
        print(f"ERRO: Arquivo não encontrado em {check_path}")
        return
    
    print(f"Processando: {check_path}\n")
    output = extract_file(check_path, "doxoade.commands.check")
    print(output)
    print("\n" + "=" * 60)
    print("ANÁLISE DO CASO COMPLEXO:")
    print("  - Quantos DEF foram gerados?")
    print("  - A função hub 'check' capturou todos os imports lazy?")
    print("  - Os **kwargs foram tratados corretamente?")
    print("  - As chamadas condicionais (if kwargs.get(...)) apareceram?")


if __name__ == "__main__":
    main()
