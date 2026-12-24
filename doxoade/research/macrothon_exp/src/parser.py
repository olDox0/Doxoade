"""
Fase 2.1 — Parser DSL aprimorado:
  - Suporte a tipos genéricos com vírgulas (Dict[str, Any], Tuple[int, str])
  - Mapeamento posicional preservado
  - Imports relativos corrigidos para funcionar como módulo
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional

# Import relativo corrigido
from .extractor import (
    CallSite,
    Contract,
    FuncDef,
    ImportBlock,
    ModuleContract,
)


def parse_macrothon(source: str) -> ModuleContract:
    """Parseia texto .macrothon e retorna ModuleContract."""
    lines = source.splitlines()
    
    model = ModuleContract(module_name="")
    current_func: Optional[FuncDef] = None
    current_call: Optional[CallSite] = None
    current_import: Optional[ImportBlock] = None
    
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        
        if not stripped or stripped.startswith('#'):
            i += 1
            continue
        
        indent = len(line) - len(line.lstrip())
        
        # MODULE
        if stripped.startswith('MODULE '):
            model.module_name = stripped[7:].strip()
            i += 1
            continue
        
        # IMPORT
        if stripped.startswith('IMPORT '):
            module = stripped[7:].strip()
            imp = ImportBlock(module=module, symbols=[])
            
            if indent == 0:
                model.imports.append(imp)
                current_import = imp
            elif indent == 4 and current_func is not None:
                current_func.local_imports.append(imp)
                current_import = imp
            
            i += 1
            continue
        
        # SYMBOL
        if stripped.startswith('SYMBOL '):
            symbol = stripped[7:].strip()
            if current_import is not None:
                current_import.symbols.append(symbol)
            i += 1
            continue
        
        # DEF
        if stripped.startswith('DEF '):
            func_name = stripped[4:].strip()
            current_func = FuncDef(name=func_name)
            model.functions.append(current_func)
            current_call = None
            current_import = None
            i += 1
            continue
        
        # CONTRACT
        if stripped.startswith('CONTRACT '):
            contracts_str = stripped[9:].strip()
            contracts = _parse_contracts(contracts_str)
            
            if indent == 4 and current_func is not None:
                current_func.contracts = contracts
            elif indent == 8 and current_call is not None:
                current_call.contracts = contracts
            
            i += 1
            continue
        
        # RETURN
        if stripped.startswith('RETURN '):
            return_type = stripped[7:].strip()
            if current_func is not None:
                current_func.return_type = return_type
            i += 1
            continue
        
        # CALL / CALL_EXTERNAL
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
        
        i += 1
    
    return model


def _parse_contracts(contracts_str: str) -> List[Contract]:
    """
    Parseia string de contratos respeitando tipos genéricos.
    Ex: 'user_id: str, data: Dict[str, Any], pretty: bool'
    """
    if not contracts_str:
        return []
    
    contracts = []
    
    # Split por vírgula, mas ignora vírgulas dentro de colchetes
    parts = _split_contracts(contracts_str)
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
        
        if ':' in part:
            # Tem tipo
            colon_idx = part.index(':')
            name = part[:colon_idx].strip()
            type_hint = part[colon_idx+1:].strip()
            contracts.append(Contract(name=name, type_hint=type_hint))
        else:
            # Sem tipo
            contracts.append(Contract(name=part))
    
    return contracts


def _split_contracts(s: str) -> List[str]:
    """
    Split por vírgula respeitando colchetes (para tipos genéricos).
    Ex: 'a: Dict[str, Any], b: int' -> ['a: Dict[str, Any]', 'b: int']
    """
    parts = []
    current = []
    bracket_depth = 0
    
    for char in s:
        if char == '[':
            bracket_depth += 1
            current.append(char)
        elif char == ']':
            bracket_depth -= 1
            current.append(char)
        elif char == ',' and bracket_depth == 0:
            parts.append(''.join(current))
            current = []
        else:
            current.append(char)
    
    if current:
        parts.append(''.join(current))
    
    return parts


def parse_file(path: Path) -> ModuleContract:
    """Lê arquivo .macrothon e retorna ModuleContract."""
    source = path.read_text(encoding='utf-8')
    return parse_macrothon(source)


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
        print(f"    Contratos: {len(func.contracts)}")
        for c in func.contracts:
            print(f"      - {c.render()}")
        if func.return_type:
            print(f"    RETURN: {func.return_type}")
        print(f"    Calls: {len(func.calls)}")
        print(f"    Local imports: {len(func.local_imports)}")
