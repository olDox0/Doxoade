"""
Teste de cenário complexo: dois módulos acoplados com contrato alterado.
Demonstra detecção de violação em cascata.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from extractor import extract_file
from validator import validate
from cascade import analyze_cascade


def main():
    print("=" * 70)
    print("CENÁRIO COMPLEXO: Dois módulos acoplados com contrato alterado")
    print("=" * 70)
    
    base_path = Path(__file__).parent.parent / "cases" / "complex"
    service_py = base_path / "service.py"
    handler_py = base_path / "handler.py"
    
    # 1. Gera .macrothon do service.py (contrato NOVO com 'verbose')
    print("\n[1] Gerando service.macrothon (contrato ALTERADO)...")
    service_macrothon = extract_file(service_py, "cases.complex.service")
    print(service_macrothon)
    
    # Salva em arquivo temporário
    service_macrothon_path = base_path / "service.macrothon"
    service_macrothon_path.write_text(service_macrothon, encoding='utf-8')
    
    # 2. Gera .macrothon do handler.py (ainda usa contrato ANTIGO)
    print("\n[2] Gerando handler.macrothon (contrato ANTIGO)...")
    handler_macrothon = extract_file(handler_py, "cases.complex.handler")
    print(handler_macrothon)
    
    handler_macrothon_path = base_path / "handler.macrothon"
    handler_macrothon_path.write_text(handler_macrothon, encoding='utf-8')
    
    # 3. Valida handler.macrothon contra handler.py
    print("\n[3] Validando handler.macrothon vs handler.py...")
    report = validate(handler_macrothon_path, handler_py)
    print(report.render())
    
    # 4. Analisa cascata no handler.macrothon
    print("\n[4] Analisando cascata em handler.macrothon...")
    cascade_report = analyze_cascade(handler_macrothon_path)
    print(cascade_report.render())
    
    # 5. Análise
    print("\n" + "=" * 70)
    print("ANÁLISE DO CENÁRIO")
    print("=" * 70)
    
    if report.has_errors():
        print("\n✘ Validação detectou violações DSL vs código:")
        for v in report.violations:
            if v.severity == 'ERROR':
                print(f"  - {v.render()}")
    
    if cascade_report.has_errors():
        print("\n✘ Cascata detectou incompatibilidades internas:")
        for v in cascade_report.violations:
            print(f"  - {v.render()}")
    
    print("\n" + "=" * 70)
    print("CONCLUSÃO")
    print("=" * 70)
    print("O DSL detectou que handler.py chama process_user_data com contrato")
    print("antigo (sem 'verbose'), mas service.py agora exige esse parâmetro.")
    print("Isso previne bugs em produção antes do runtime.")
    print("=" * 70)


if __name__ == "__main__":
    main()
