"""
Teste Real: Validação Cross-Module no check.py e submódulos.
Objetivo: Detectar problemas reais de contrato no código legado do doxoade.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from extractor import extract_file
from cross_validator import validate_cross_module


def main():
    print("=" * 70)
    print("TESTE REAL: Validação Cross-Module em check.py e dependências")
    print("=" * 70)
    
    base_cmd = Path("C:/Users/Victor Alexandre/Documents/doxoade_proj/doxoade/doxoade/commands")
    base_tools = Path("C:/Users/Victor Alexandre/Documents/doxoade_proj/doxoade/doxoade/tools")
    
    # Arquivos alvo para extração
    targets = {
        "doxoade.commands.check": base_cmd / "check.py",
        "doxoade.commands.check_systems.check_engine": base_cmd / "check_systems" / "check_engine.py",
        "doxoade.commands.check_systems.check_io": base_cmd / "check_systems" / "check_io.py",
        "doxoade.commands.check_systems.check_state": base_cmd / "check_systems" / "check_state.py",
        "doxoade.tools.telemetry_tools.logger": base_tools / "telemetry_tools" / "logger.py",
    }
    
    macrothon_paths = []
    
    print("\n[1] Extraindo contratos dos módulos reais...")
    for mod_name, file_path in targets.items():
        if not file_path.exists():
            print(f"  ⚠ Arquivo não encontrado: {file_path}")
            continue
        
        print(f"  Processando: {mod_name}")
        macrothon_text = extract_file(file_path, mod_name)
        
        # Salva em arquivo temporário para o validador
        macrothon_path = file_path.with_suffix(".macrothon")
        macrothon_path.write_text(macrothon_text, encoding='utf-8')
        macrothon_paths.append(macrothon_path)
        
        # Mostra um resumo do que foi extraído
        lines = macrothon_text.split('\n')
        defs = [l for l in lines if l.startswith('DEF ')]
        print(f"    -> {len(defs)} funções extraídas")
    
    print("\n[2] Executando validação cross-module...")
    report = validate_cross_module(macrothon_paths)
    
    print("\n" + report.render())
    
    print("\n" + "=" * 70)
    print("ANÁLISE DO CÓDIGO REAL")
    print("=" * 70)
    
    if report.has_errors():
        print("\n✘ O Macrothon detectou inconsistências reais no doxoade:")
        for v in report.violations:
            print(f"  {v.render()}")
        
        print("\n💡 INSIGHT:")
        print("  Essas violações indicam que o chamador (ex: check.py) está passando")
        print("  argumentos que o callee não espera, ou deixando de passar argumentos")
        print("  obrigatórios. Isso é exatamente o tipo de 'dívida de contrato' que")
        print("  o DSL foi projetado para prevenir antes do runtime.")
    else:
        print("\n✔ Nenhuma violação cross-module detectada nestes módulos.")
        print("  O código está consistentemente acoplado (ou os contratos são flexíveis).")
    
    print("=" * 70)


if __name__ == "__main__":
    main()
