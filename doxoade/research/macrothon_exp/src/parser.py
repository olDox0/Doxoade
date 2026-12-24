"""
Fase 2 — Parser DSL: .macrothon → estrutura interna.

Pipeline:
  1. Lê arquivo .macrothon
  2. Parseia linha por linha (indentação de 4 espaços)
  3. Reconstrói ModuleContract
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional

# Reutiliza modelos do extractor
from extractor import (
    CallSite,
    Contract,
    FuncDef,
    ImportBlock,
    ModuleContract,
)


# ─────────────────────────────────────────────────────────────
# Parser
# ─────────────────────────────────────────────────────────────
def parse_macrothon(source: str) -> ModuleContract:
    """Parseia texto .macrothon e retorna ModuleContract."""
    lines = source.splitlines()
    
    model = ModuleContract(module_name="")
    current_func: Optional[FuncDef] = None
    current_call: Optional[CallSite] = None
    current_import: Optional[ImportBlock] = None
    in_local_import = False
    
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        
        # Ignora linhas vazias e comentários
        if not stripped or stripped.startswith('#'):
            i += 1
            continue
        
        # Calcula indentação
        indent = len(line) - len(line.lstrip())
        
        # ── MODULE ───────────────────────────────────────────
        if stripped.startswith('MODULE '):
            model.module_name = stripped[7:].strip()
            i += 1
            continue
        
        # ── IMPORT (nível 0 ou 4) ────────────────────────────
        if stripped.startswith('IMPORT '):
            module = stripped[7:].strip()
            imp = ImportBlock(module=module, symbols=[])
            
            if indent == 0:
                # Import de módulo
                model.imports.append(imp)
                current_import = imp
                in_local_import = False
            elif indent == 4 and current_func is not None:
                # Import local (dentro de DEF)
                current_func.local_imports.append(imp)
                current_import = imp
                in_local_import = True
            
            i += 1
            continue
        
        # ── SYMBOL (nível 4 ou 8) ────────────────────────────
        if stripped.startswith('SYMBOL '):
            symbol = stripped[7:].strip()
            if current_import is not None:
                current_import.symbols.append(symbol)
            i += 1
            continue
        
        # ── DEF (nível 0) ────────────────────────────────────
        if stripped.startswith('DEF '):
            func_name = stripped[4:].strip()
            current_func = FuncDef(name=func_name)
            model.functions.append(current_func)
            current_call = None
            current_import = None
            in_local_import = False
            i += 1
            continue
        
        # ── CONTRACT (nível 4 ou 8) ──────────────────────────
        if stripped.startswith('CONTRACT '):
            contracts_str = stripped[9:].strip()
            contracts = _parse_contracts(contracts_str)
            
            if indent == 4 and current_func is not None:
                # Contrato da função
                current_func.contracts = contracts
            elif indent == 8 and current_call is not None:
                # Contrato da chamada
                current_call.contracts = contracts
            
            i += 1
            continue
        
        # ── RETURN (nível 4) ─────────────────────────────────
        if stripped.startswith('RETURN '):
            return_type = stripped[7:].strip()
            if current_func is not None:
                current_func.return_type = return_type
            i += 1
            continue
        
        # ── CALL / CALL_EXTERNAL (nível 4) ───────────────────
        if stripped.startswith('CALL_EXTERNAL '):
            target = stripped[14:].strip()
            current_call = CallSite(target=target, is_external=True)
            if current_func is not None:
                current_func.calls.append(current_call)
            i += 1
            continue
        
        if stripped.startswith('CALL '):
            target = stripped[5:].strip()
            current_call = CallSite(target=target, is_external=False)
            if current_func is not None:
                current_func.calls.append(current_call)
            i += 1
            continue
        
        # Linha desconhecida
        i += 1
    
    return model


def _parse_contracts(contracts_str: str) -> List[Contract]:
    """Parseia string de contratos: 'arg1, arg2: str, **kwargs'."""
    if not contracts_str:
        return []
    
    contracts = []
    parts = [p.strip() for p in contracts_str.split(',')]
    
    for part in parts:
        if ':' in part:
            name, type_hint = part.split(':', 1)
            contracts.append(Contract(name=name.strip(), type_hint=type_hint.strip()))
        else:
            contracts.append(Contract(name=part))
    
    return contracts


def parse_file(path: Path) -> ModuleContract:
    """Lê arquivo .macrothon e retorna ModuleContract."""
    source = path.read_text(encoding='utf-8')
    return parse_macrothon(source)


# ─────────────────────────────────────────────────────────────
# CLI mínimo para teste
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Uso: python parser.py <arquivo.macrothon>")
        sys.exit(1)
    
    path = Path(sys.argv[1])
    model = parse_file(path)
    
    print(f"MODULE: {model.module_name}")
    print(f"IMPORTS: {len(model.imports)}")
    print(f"FUNCTIONS: {len(model.functions)}")
    
    for func in model.functions:
        print(f"\n  DEF {func.name}")
        print(f"    CONTRACT: {[c.render() for c in func.contracts]}")
        if func.return_type:
            print(f"    RETURN: {func.return_type}")
        print(f"    LOCAL IMPORTS: {len(func.local_imports)}")
        print(f"    CALLS: {len(func.calls)}")
