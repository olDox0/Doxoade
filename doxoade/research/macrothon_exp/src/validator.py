# doxoade/research/macrothon_exp/src/validator.py
"""
Fase 4 — Validador de Conformidade: .macrothon vs AST real.

Detecta violações:
  - extra_in_dsl: parâmetro/função no DSL mas não no código
  - missing_in_dsl: parâmetro/função no código mas não no DSL
  - invalid_call: CALL para função inexistente
  - type_mismatch: tipos incompatíveis
"""
from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from extractor import extract_module
from parser import parse_macrothon


# ─────────────────────────────────────────────────────────────
# Modelos de violação
# ─────────────────────────────────────────────────────────────
@dataclass
class Violation:
    type: str  # 'extra_in_dsl', 'missing_in_dsl', 'invalid_call', 'type_mismatch'
    function: str
    detail: str
    severity: str = 'ERROR'  # 'ERROR' | 'WARNING'

    def render(self) -> str:
        icon = '✘' if self.severity == 'ERROR' else '⚠'
        return f"{icon} [{self.type}] {self.function}: {self.detail}"


@dataclass
class ValidationReport:
    violations: List[Violation]

    def has_errors(self) -> bool:
        return any(v.severity == 'ERROR' for v in self.violations)

    def render(self) -> str:
        if not self.violations:
            return "✔ Nenhuma violação detectada."
        
        lines = [f"Relatório de Validação ({len(self.violations)} violações):\n"]
        for v in self.violations:
            lines.append(f"  {v.render()}")
        
        errors = sum(1 for v in self.violations if v.severity == 'ERROR')
        warnings = sum(1 for v in self.violations if v.severity == 'WARNING')
        lines.append(f"\nTotal: {errors} erros, {warnings} avisos")
        
        return "\n".join(lines)


# ─────────────────────────────────────────────────────────────
# Validador
# ─────────────────────────────────────────────────────────────
def validate(macrothon_path: Path, python_path: Path) -> ValidationReport:
    """
    Valida .macrothon contra código Python real.
    
    Args:
        macrothon_path: Caminho para arquivo .macrothon
        python_path: Caminho para arquivo .py correspondente
    
    Returns:
        ValidationReport com violações detectadas
    """
    violations: List[Violation] = []
    
    # 1. Carrega estruturas
    macrothon_source = macrothon_path.read_text(encoding='utf-8')
    dsl_model = parse_macrothon(macrothon_source)
    
    python_source = python_path.read_text(encoding='utf-8')
    ast_model = extract_module(python_source, dsl_model.module_name)
    
    # 2. Cria índices para comparação
    dsl_funcs = {f.name: f for f in dsl_model.functions}
    ast_funcs = {f.name: f for f in ast_model.functions}
    
    # 3. Valida funções
    for func_name, dsl_func in dsl_funcs.items():
        if func_name not in ast_funcs:
            violations.append(Violation(
                type='extra_in_dsl',
                function=func_name,
                detail=f"Função definida no DSL mas não existe no código",
                severity='ERROR',
            ))
            continue
        
        ast_func = ast_funcs[func_name]
        
        # 3.1 Valida contratos (parâmetros)
        dsl_params = {c.name: c for c in dsl_func.contracts}
        ast_params = {c.name: c for c in ast_func.contracts}
        
        # Args no DSL mas não no código
        for param_name in dsl_params:
            if param_name not in ast_params:
                violations.append(Violation(
                    type='extra_in_dsl',
                    function=func_name,
                    detail=f"Parâmetro '{param_name}' no DSL mas não na assinatura real",
                    severity='ERROR',
                ))
        
        # Args no código mas não no DSL
        for param_name in ast_params:
            if param_name not in dsl_params:
                violations.append(Violation(
                    type='missing_in_dsl',
                    function=func_name,
                    detail=f"Parâmetro '{param_name}' no código mas não no DSL",
                    severity='WARNING',
                ))
        
        # 3.2 Valida tipos (se especificados em ambos)
        for param_name, dsl_contract in dsl_params.items():
            if param_name not in ast_params:
                continue
            
            ast_contract = ast_params[param_name]
            
            # Só valida se ambos têm tipo
            if dsl_contract.type_hint and ast_contract.type_hint:
                if dsl_contract.type_hint != ast_contract.type_hint:
                    violations.append(Violation(
                        type='type_mismatch',
                        function=func_name,
                        detail=f"Tipo de '{param_name}' diverge: DSL='{dsl_contract.type_hint}' vs Código='{ast_contract.type_hint}'",
                        severity='ERROR',
                    ))
        
        # 3.3 Valida CALLs (funções internas)
        for call in dsl_func.calls:
            if call.is_external:
                continue  # Não valida calls externas
            
            if call.target not in ast_funcs:
                violations.append(Violation(
                    type='invalid_call',
                    function=func_name,
                    detail=f"CALL para '{call.target}' mas função não existe no módulo",
                    severity='ERROR',
                ))
    
    # 4. Valida funções no código mas não no DSL
    for func_name in ast_funcs:
        if func_name not in dsl_funcs:
            violations.append(Violation(
                type='missing_in_dsl',
                function=func_name,
                detail=f"Função existe no código mas não foi documentada no DSL",
                severity='WARNING',
            ))
    
    return ValidationReport(violations=violations)


# ─────────────────────────────────────────────────────────────
# CLI mínimo para teste
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Uso: python validator.py <arquivo.macrothon> <arquivo.py>")
        sys.exit(1)
    
    macrothon_path = Path(sys.argv[1])
    python_path = Path(sys.argv[2])
    
    report = validate(macrothon_path, python_path)
    print(report.render())
    
    sys.exit(1 if report.has_errors() else 0)
