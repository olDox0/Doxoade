"""
Fase 5 — Análise de Cascata: consistência interna do DSL.

Detecta violações entre CALL e DEF dentro do próprio .macrothon:
  - call_extra: CALL passa arg que DEF não aceita
  - call_missing: DEF espera arg que CALL não passa
  - call_type_mismatch: tipos incompatíveis entre CALL e DEF
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from parser import parse_macrothon


# ─────────────────────────────────────────────────────────────
# Modelos de violação
# ─────────────────────────────────────────────────────────────
@dataclass
class CascadeViolation:
    type: str  # 'call_extra', 'call_missing', 'call_type_mismatch'
    caller: str
    callee: str
    detail: str
    severity: str = 'ERROR'

    def render(self) -> str:
        icon = '✘' if self.severity == 'ERROR' else '⚠'
        return f"{icon} [{self.type}] {self.caller} → {self.callee}: {self.detail}"


@dataclass
class CascadeReport:
    violations: List[CascadeViolation]

    def has_errors(self) -> bool:
        return any(v.severity == 'ERROR' for v in self.violations)

    def render(self) -> str:
        if not self.violations:
            return "✔ Nenhuma violação de cascata detectada."
        
        lines = [f"Relatório de Cascata ({len(self.violations)} violações):\n"]
        for v in self.violations:
            lines.append(f"  {v.render()}")
        
        errors = sum(1 for v in self.violations if v.severity == 'ERROR')
        warnings = sum(1 for v in self.violations if v.severity == 'WARNING')
        lines.append(f"\nTotal: {errors} erros, {warnings} avisos")
        
        return "\n".join(lines)


# ─────────────────────────────────────────────────────────────
# Analisador de Cascata
# ─────────────────────────────────────────────────────────────
def analyze_cascade(macrothon_path: Path) -> CascadeReport:
    """
    Analisa consistência interna do .macrothon.
    
    Para cada CALL interno, compara contratos passados com
    contratos esperados pelo DEF alvo.
    """
    violations: List[CascadeViolation] = []
    
    # 1. Parseia o DSL
    source = macrothon_path.read_text(encoding='utf-8')
    model = parse_macrothon(source)
    
    # 2. Cria índice de funções (nome → contratos)
    func_index: Dict[str, Dict[str, str]] = {}
    for func in model.functions:
        func_index[func.name] = {
            c.name: c.type_hint or ''
            for c in func.contracts
        }
    
    # 3. Para cada função, valida suas chamadas internas
    for func in model.functions:
        for call in func.calls:
            # Só valida chamadas internas
            if call.is_external:
                continue
            
            # Função alvo existe?
            if call.target not in func_index:
                continue  # Já foi detectado pela Fase 4
            
            callee_params = func_index[call.target]
            call_params = {c.name: c.type_hint or '' for c in call.contracts}
            
            # 3.1 Args passados mas não aceitos (call_extra)
            for param_name in call_params:
                if param_name not in callee_params:
                    violations.append(CascadeViolation(
                        type='call_extra',
                        caller=func.name,
                        callee=call.target,
                        detail=f"CALL passa '{param_name}' mas DEF não aceita",
                        severity='ERROR',
                    ))
            
            # 3.2 Args esperados mas não passados (call_missing)
            for param_name in callee_params:
                if param_name not in call_params:
                    violations.append(CascadeViolation(
                        type='call_missing',
                        caller=func.name,
                        callee=call.target,
                        detail=f"DEF espera '{param_name}' mas CALL não passa",
                        severity='ERROR',
                    ))
            
            # 3.3 Tipos incompatíveis (call_type_mismatch)
            for param_name in call_params:
                if param_name not in callee_params:
                    continue
                
                call_type = call_params[param_name]
                callee_type = callee_params[param_name]
                
                # Só valida se ambos têm tipo especificado
                if call_type and callee_type and call_type != callee_type:
                    violations.append(CascadeViolation(
                        type='call_type_mismatch',
                        caller=func.name,
                        callee=call.target,
                        detail=f"Tipo de '{param_name}' diverge: CALL='{call_type}' vs DEF='{callee_type}'",
                        severity='ERROR',
                    ))
    
    return CascadeReport(violations=violations)


# ─────────────────────────────────────────────────────────────
# CLI mínimo para teste
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Uso: python cascade.py <arquivo.macrothon>")
        sys.exit(1)
    
    macrothon_path = Path(sys.argv[1])
    report = analyze_cascade(macrothon_path)
    print(report.render())
    
    sys.exit(1 if report.has_errors() else 0)
