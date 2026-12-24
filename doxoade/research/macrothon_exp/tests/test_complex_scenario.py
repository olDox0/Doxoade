"""
Teste de cenário complexo: dois módulos acoplados com contrato alterado.
Demonstra detecção de violação cross-module.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from extractor import extract_file
from cross_validator import validate_cross_module


def main():
    print("=" * 70)
    print("CENÁRIO COMPLEXO: Cross-module validation")
    print("=" * 70)
    
    base_path = Path(__file__).parent.parent / "cases" / "complex"
    service_py = base_path / "service.py"
    handler_py = base_path / "handler.py"
    
    # 1. Gera .macrothon do service.py (contrato NOVO com 'verbose')
    print("\n[1] Gerando service.macrothon (contrato ALTERADO)...")
    service_macrothon = extract_file(service_py, "cases.complex.service")
    print(service_macrothon)
    
    service_macrothon_path = base_path / "service.macrothon"
    service_macrothon_path.write_text(service_macrothon, encoding='utf-8')
    
    # 2. Gera .macrothon do handler.py (ainda usa contrato ANTIGO)
    print("\n[2] Gerando handler.macrothon (contrato ANTIGO)...")
    handler_macrothon = extract_file(handler_py, "cases.complex.handler")
    print(handler_macrothon)
    
    handler_macrothon_path = base_path / "handler.macrothon"
    handler_macrothon_path.write_text(handler_macrothon, encoding='utf-8')
    
    # 3. Validação cross-module
    print("\n[3] Validando cross-module (service + handler)...")
    report = validate_cross_module([service_macrothon_path, handler_macrothon_path])
    print(report.render())
    
    # 4. Análise
    print("\n" + "=" * 70)
    print("ANÁLISE DO CENÁRIO")
    print("=" * 70)
    
    if report.has_errors():
        print("\n✘ Cross-validator detectou violações:")
        for v in report.violations:
            print(f"  {v.render()}")
        
        print("\n" + "=" * 70)
        print("CONCLUSÃO")
        print("=" * 70)
        print("O DSL detectou que handler.py chama process_user_data com contrato")
        print("antigo (sem 'verbose'), mas service.py agora exige esse parâmetro.")
        print("Isso previne bugs em produção antes do runtime.")
    else:
        print("\n✔ Nenhuma violação cross-module detectada.")
    
    print("=" * 70)


if __name__ == "__main__":
    main()
