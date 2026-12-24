"""
Fase 6.1 — Validador Cross-Module com mapeamento posicional.

Detecta violações entre módulos:
  - missing_param: DEF espera arg que CALL não passa
  - extra_param: CALL passa arg que DEF não aceita
  - contract_mismatch: tipos incompatíveis
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from parser import parse_macrothon


@dataclass
class CrossViolation:
    type: str
    caller_module: str
    caller_func: str
    callee_module: str
    callee_func: str
    detail: str
    severity: str = 'ERROR'

    def render(self) -> str:
        icon = '✘' if self.severity == 'ERROR' else '⚠'
        return f"{icon} [{self.type}] {self.caller_module}.{self.caller_func} → {self.callee_module}.{self.callee_func}: {self.detail}"


@dataclass
class CrossReport:
    violations: List[CrossViolation]

    def has_errors(self) -> bool:
        return any(v.severity == 'ERROR' for v in self.violations)

    def render(self) -> str:
        if not self.violations:
            return "✔ Nenhuma violação cross-module detectada."
        
        lines = [f"Relatório Cross-Module ({len(self.violations)} violações):\n"]
        for v in self.violations:
            lines.append(f"  {v.render()}")
        
        errors = sum(1 for v in self.violations if v.severity == 'ERROR')
        warnings = sum(1 for v in self.violations if v.severity == 'WARNING')
        lines.append(f"\nTotal: {errors} erros, {warnings} avisos")
        
        return "\n".join(lines)


def validate_cross_module(macrothon_paths: List[Path]) -> CrossReport:
    """
    Valida contratos entre múltiplos módulos.
    
    Para cada CALL_EXTERNAL, busca o DEF correspondente em outros módulos
    e compara contratos com mapeamento posicional.
    """
    violations: List[CrossViolation] = []
    
    # 1. Carrega todos os módulos
    modules: Dict[str, any] = {}
    for path in macrothon_paths:
        source = path.read_text(encoding='utf-8')
        model = parse_macrothon(source)
        modules[model.module_name] = model
    
    # 2. Cria índice global de funções (module.func → lista de contratos)
    func_index: Dict[str, List[Dict[str, str]]] = {}
    for mod_name, model in modules.items():
        for func in model.functions:
            key = f"{mod_name}.{func.name}"
            func_index[key] = [
                {'name': c.name, 'type': c.type_hint or ''}
                for c in func.contracts
            ]
    
    # 3. Para cada módulo, valida chamadas externas
    for mod_name, model in modules.items():
        for func in model.functions:
            for call in func.calls:
                if not call.is_external:
                    continue
                
                # Busca função alvo em outros módulos
                for target_mod, target_model in modules.items():
                    if target_mod == mod_name:
                        continue
                    
                    target_func = next(
                        (f for f in target_model.functions if f.name == call.target),
                        None
                    )
                    
                    if target_func is None:
                        continue
                    
                    # Compara contratos com mapeamento posicional
                    call_contracts = call.contracts
                    callee_contracts = target_func.contracts
                    
                    # Mapeia posicionais (arg0, arg1) para nomes reais
                    mapped_call_params = _map_positional_args(
                        call_contracts, 
                        callee_contracts
                    )
                    
                    callee_params = {c.name: c.type_hint or '' for c in callee_contracts}
                    
                    # Valida args passados mas não aceitos
                    for param_name in mapped_call_params:
                        if param_name not in callee_params:
                            violations.append(CrossViolation(
                                type='extra_param',
                                caller_module=mod_name,
                                caller_func=func.name,
                                callee_module=target_mod,
                                callee_func=call.target,
                                detail=f"CALL passa '{param_name}' mas DEF não aceita",
                                severity='ERROR',
                            ))
                    
                    # Valida args esperados mas não passados
                    for param_name in callee_params:
                        if param_name not in mapped_call_params:
                            violations.append(CrossViolation(
                                type='missing_param',
                                caller_module=mod_name,
                                caller_func=func.name,
                                callee_module=target_mod,
                                callee_func=call.target,
                                detail=f"DEF espera '{param_name}' mas CALL não passa",
                                severity='ERROR',
                            ))
                    
                    # Valida tipos incompatíveis
                    for param_name, call_type in mapped_call_params.items():
                        if param_name not in callee_params:
                            continue
                        
                        callee_type = callee_params[param_name]
                        
                        if call_type and callee_type and call_type != callee_type:
                            violations.append(CrossViolation(
                                type='contract_mismatch',
                                caller_module=mod_name,
                                caller_func=func.name,
                                callee_module=target_mod,
                                callee_func=call.target,
                                detail=f"Tipo de '{param_name}' diverge: CALL='{call_type}' vs DEF='{callee_type}'",
                                severity='ERROR',
                            ))
    
    return CrossReport(violations=violations)


def _map_positional_args(
    call_contracts: List,
    callee_contracts: List
) -> Dict[str, str]:
    """
    Mapeia argumentos posicionais (arg0, arg1) para nomes reais.
    
    Ex:
      call_contracts: [arg0, arg1]
      callee_contracts: [user_id: str, include_history: bool, verbose: bool]
      Resultado: {'user_id': '', 'include_history': ''}
    """
    result = {}
    
    for i, call_c in enumerate(call_contracts):
        if call_c.name.startswith('arg'):
            # Posicional: mapeia para o i-ésimo parâmetro do callee
            if i < len(callee_contracts):
                result[callee_contracts[i].name] = call_c.type_hint or ''
        else:
            # Nomeado: usa diretamente
            result[call_c.name] = call_c.type_hint or ''
    
    return result


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Uso: python cross_validator.py <arquivo1.macrothon> [arquivo2.macrothon] ...")
        sys.exit(1)
    
    paths = [Path(p) for p in sys.argv[1:]]
    report = validate_cross_module(paths)
    print(report.render())
    
    sys.exit(1 if report.has_errors() else 0)
