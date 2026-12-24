"""
🔍 [MACROTHON GUARD] — Sensor de Contratos via DSL Macrothon (v2 - AST Real para Defaults).
Integra o pipeline Macrothon (AST-based) no gate de commit do save.py.

Arquitetura:
  - Extrai contratos de todos os arquivos staged
  - Usa AST real do Python para detectar parâmetros com default
  - Valida cross-module (entre módulos acoplados)
  - Valida intra-module (consistência interna)
  - Retorna violações no formato compatível com MA'AT-CONTRACTS
  - Resiliente: arquivos com sintaxe inválida são ignorados com aviso

Uso:
    from doxoade.tools.macrothon_guard import macrothon_check_staged
    violations = macrothon_check_staged(staged_files, git_root)
"""
from __future__ import annotations

import ast
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


# ─────────────────────────────────────────────────────────────
# Modelos de violação (compatíveis com save.py)
# ─────────────────────────────────────────────────────────────
@dataclass
class MacrothonViolation:
    """Violação no formato esperado pelo gate MA'AT-CONTRACTS."""
    file: str
    line: int
    type: str  # 'MISSING_ARGS', 'UNEXPECTED_KWARG', 'TYPE_MISMATCH', 'ORPHAN_FUNC'
    callee: str
    detail: str
    severity: str = 'ERROR'  # 'ERROR' | 'WARNING'


# ─────────────────────────────────────────────────────────────
# AST Real: Detecção de Defaults
# ─────────────────────────────────────────────────────────────
def _extract_function_defaults(file_path: str) -> Dict[str, Set[str]]:
    """
    Extrai parâmetros com default value de todas as funções em um arquivo Python.
    
    Returns:
        Dict mapeando nome_da_função → Set de nomes de parâmetros com default
    
    Exemplo:
        {
            'process_user': {'include_history', 'verbose'},
            'end_turn': {'rng'},
        }
    """
    try:
        source = Path(file_path).read_text(encoding='utf-8')
        tree = ast.parse(source)
    except Exception:
        return {}
    
    result: Dict[str, Set[str]] = {}
    
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defaults_set = set()
            args = node.args
            
            # Parâmetros posicionais com default
            all_positional = args.posonlyargs + args.args
            num_positional = len(all_positional)
            num_defaults = len(args.defaults)
            
            if num_defaults > 0:
                # Os defaults se aplicam aos últimos N parâmetros posicionais
                for arg in all_positional[num_positional - num_defaults:]:
                    defaults_set.add(arg.arg)
            
            # Parâmetros keyword-only com default
            for i, arg in enumerate(args.kwonlyargs):
                if i < len(args.kw_defaults) and args.kw_defaults[i] is not None:
                    defaults_set.add(arg.arg)
            
            result[node.name] = defaults_set
    
    return result


def _get_all_defaults(staged_files: List[str]) -> Dict[str, Dict[str, Set[str]]]:
    """
    Extrai defaults de todos os arquivos staged.
    
    Returns:
        Dict mapeando module_name → {func_name → Set[param_names_with_default]}
    """
    all_defaults: Dict[str, Dict[str, Set[str]]] = {}
    
    for py_file in staged_files:
        path = Path(py_file)
        if not path.exists():
            continue
        
        # Extrai nome do módulo a partir do caminho
        module_name = _path_to_module_name(path)
        func_defaults = _extract_function_defaults(py_file)
        
        if func_defaults:
            all_defaults[module_name] = func_defaults
    
    return all_defaults


def _path_to_module_name(path: Path) -> str:
    """Converte caminho de arquivo em nome de módulo Python."""
    parts = list(path.with_suffix('').parts)
    # Remove prefixos comuns como 'doxoade', 'skinwalker_city', etc.
    return '.'.join(parts)


# ─────────────────────────────────────────────────────────────
# Extração de contratos (inline, sem dependência externa)
# ─────────────────────────────────────────────────────────────
def _extract_module_contracts_inline(source: str, module_name: str) -> Dict:
    """Fallback: extrator inline caso o research não esteja acessível."""
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        # Arquivo com sintaxe inválida: retorna modelo vazio
        return {
            'module_name': module_name,
            'functions': {},
            '_syntax_error': str(e),
        }
    
    functions = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            params = []
            for arg in node.args.args:
                if arg.arg in ('self', 'cls'):
                    continue
                type_hint = None
                if arg.annotation:
                    try:
                        type_hint = ast.unparse(arg.annotation)
                    except Exception:
                        type_hint = 'Any'
                params.append({'name': arg.arg, 'type': type_hint})
            
            return_type = None
            if node.returns:
                try:
                    return_type = ast.unparse(node.returns)
                except Exception:
                    return_type = 'Any'
            
            functions[node.name] = {
                'params': params,
                'return': return_type,
                'line': node.lineno,
            }
    
    return {
        'module_name': module_name,
        'functions': functions,
    }


# ─────────────────────────────────────────────────────────────
# Validação cross-module
# ─────────────────────────────────────────────────────────────
def _validate_cross_module(
    modules: Dict[str, Dict],
    all_defaults: Dict[str, Dict[str, Set[str]]],
) -> List[MacrothonViolation]:
    """
    Valida contratos entre módulos staged.
    Detecta: chamador passa arg que callee não aceita, ou vice-versa.
    Respeita parâmetros com default (não gera violação se tem default).
    """
    violations: List[MacrothonViolation] = []
    
    # Cria índice global de funções
    func_index: Dict[str, Dict] = {}
    for mod_name, model in modules.items():
        funcs = model.get('functions', {})
        for func_name, func_data in funcs.items():
            key = f"{mod_name}.{func_name}"
            func_index[key] = {
                'module': mod_name,
                'params': {p['name']: p.get('type') for p in func_data['params']},
                'line': func_data['line'],
            }
    
    # Para cada módulo, analisa chamadas
    for mod_name, model in modules.items():
        source_file = model.get('_source_file', '')
        
        # Pula módulos com erro de sintaxe
        if model.get('_syntax_error'):
            continue
        
        # Re-parseia para pegar chamadas
        source = model.get('_source', '')
        if not source:
            continue
        
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            
            # Resolve nome da função chamada
            target_name = None
            if isinstance(node.func, ast.Name):
                target_name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Name):
                    target_name = node.func.attr
            
            if not target_name:
                continue
            
            # Busca callee em outros módulos
            for key, callee_data in func_index.items():
                callee_func = key.split('.')[-1]
                if callee_func != target_name:
                    continue
                if callee_data['module'] == mod_name:
                    continue  # Mesmo módulo
                
                # Compara contratos
                call_params = _extract_call_params(node)
                callee_params = callee_data['params']
                callee_module = callee_data['module']
                
                # Busca defaults do callee
                callee_defaults = all_defaults.get(callee_module, {}).get(target_name, set())
                
                # Mapeia posicionais
                mapped = _map_positional(call_params, list(callee_params.keys()))
                
                # Detecta args faltando (mas ignora se tem default)
                for param_name in callee_params:
                    if param_name not in mapped:
                        # Se tem default, não é violação
                        if param_name in callee_defaults:
                            continue
                        
                        violations.append(MacrothonViolation(
                            file=source_file,
                            line=node.lineno,
                            type='MISSING_ARGS',
                            callee=f"{callee_data['module']}.{target_name}",
                            detail=f"Parâmetro '{param_name}' esperado mas não passado",
                            severity='ERROR',
                        ))
                
                # Detecta args extras
                for param_name in mapped:
                    if param_name not in callee_params:
                        violations.append(MacrothonViolation(
                            file=source_file,
                            line=node.lineno,
                            type='UNEXPECTED_KWARG',
                            callee=f"{callee_data['module']}.{target_name}",
                            detail=f"Parâmetro '{param_name}' passado mas não aceito",
                            severity='ERROR',
                        ))
    
    return violations


def _extract_call_params(call_node: ast.Call) -> List[Dict]:
    """Extrai parâmetros de uma chamada (posicionais + nomeados)."""
    params = []
    
    # Posicionais
    for i, arg in enumerate(call_node.args):
        params.append({'name': f'arg{i}', 'positional': True})
    
    # Nomeados
    for kw in call_node.keywords:
        if kw.arg is None:
            params.append({'name': '**kwargs', 'positional': False})
        else:
            params.append({'name': kw.arg, 'positional': False})
    
    return params


def _map_positional(
    call_params: List[Dict],
    callee_param_names: List[str],
) -> Dict[str, str]:
    """Mapeia args posicionais para nomes reais do callee."""
    result = {}
    pos_idx = 0
    
    for p in call_params:
        if p['positional']:
            if pos_idx < len(callee_param_names):
                result[callee_param_names[pos_idx]] = ''
                pos_idx += 1
        else:
            result[p['name']] = ''
    
    return result


# ─────────────────────────────────────────────────────────────
# Validação intra-module
# ─────────────────────────────────────────────────────────────
def _validate_intra_module(
    module_name: str,
    model: Dict,
    source_file: str,
) -> List[MacrothonViolation]:
    """
    Valida consistência interna de um módulo.
    Detecta: funções definidas mas nunca chamadas.
    """
    violations: List[MacrothonViolation] = []
    funcs = model.get('functions', {})
    
    if not funcs:
        return violations
    
    # Pula módulos com erro de sintaxe
    if model.get('_syntax_error'):
        return violations
    
    # Re-parseia para pegar chamadas internas
    source = model.get('_source', '')
    if not source:
        return violations
    
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return violations
    
    # Coleta chamadas dentro de cada função
    called_funcs: Dict[str, set] = {name: set() for name in funcs}
    
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if node.name not in funcs:
            continue
        
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                target = None
                if isinstance(child.func, ast.Name):
                    target = child.func.id
                elif isinstance(child.func, ast.Attribute):
                    target = child.func.attr
                
                if target and target in funcs and target != node.name:
                    called_funcs[node.name].add(target)
    
    # Detecta funções órfãs (nunca chamadas internamente)
    all_called = set()
    for calls in called_funcs.values():
        all_called.update(calls)
    
    for func_name, func_data in funcs.items():
        # Ignora funções públicas (podem ser API externa)
        if not func_name.startswith('_'):
            continue
        
        if func_name not in all_called:
            violations.append(MacrothonViolation(
                file=source_file,
                line=func_data['line'],
                type='ORPHAN_FUNC',
                callee=func_name,
                detail=f"Função privada '{func_name}' nunca é chamada internamente",
                severity='WARNING',
            ))
    
    return violations


# ─────────────────────────────────────────────────────────────
# API pública
# ─────────────────────────────────────────────────────────────
def macrothon_check_staged(
    staged_files: List[str],
    git_root: str,
) -> List[Dict]:
    """
    Executa verificação Macrothon nos arquivos staged.
    
    Args:
        staged_files: Lista de caminhos absolutos dos arquivos .py staged
        git_root: Caminho raiz do repositório
    
    Returns:
        Lista de dicts no formato:
        [{'file': str, 'module': str, 'violations': list[MacrothonViolation]}]
    """
    git_root_path = Path(git_root)
    
    # 1. Extrai defaults de todos os módulos staged (AST real)
    all_defaults = _get_all_defaults(staged_files)
    
    # 2. Extrai contratos de todos os módulos staged
    modules: Dict[str, Dict] = {}
    syntax_errors: List[str] = []
    
    for py_file in staged_files:
        path = Path(py_file)
        if not path.exists():
            continue
        
        try:
            source = path.read_text(encoding='utf-8')
        except Exception:
            continue
        
        module_name = _path_to_module_name(path)
        model = _extract_module_contracts_inline(source, module_name)
        model['_source_file'] = py_file
        model['_source'] = source
        modules[module_name] = model
        
        # Registra arquivos com erro de sintaxe
        if model.get('_syntax_error'):
            syntax_errors.append(py_file)
    
    # 3. Validações
    results: Dict[str, List[MacrothonViolation]] = {}
    
    # 3.1 Cross-module (com defaults)
    cross_violations = _validate_cross_module(modules, all_defaults)
    for v in cross_violations:
        results.setdefault(v.file, []).append(v)
    
    # 3.2 Intra-module
    for mod_name, model in modules.items():
        source_file = model.get('_source_file', '')
        intra_violations = _validate_intra_module(mod_name, model, source_file)
        for v in intra_violations:
            results.setdefault(v.file, []).append(v)
    
    # 4. Formata saída compatível com save.py
    output = []
    for py_file, violations in results.items():
        module_name = _path_to_module_name(Path(py_file))
        output.append({
            'file': py_file,
            'module': module_name,
            'violations': [
                {
                    'file': v.file,
                    'line': v.line,
                    'type': v.type,
                    'callee': v.callee,
                    'detail': v.detail,
                    'severity': v.severity,
                }
                for v in violations
            ],
        })
    
    # 5. Adiciona aviso sobre arquivos com sintaxe inválida
    if syntax_errors:
        for err_file in syntax_errors:
            module_name = _path_to_module_name(Path(err_file))
            output.append({
                'file': err_file,
                'module': module_name,
                'violations': [
                    {
                        'file': err_file,
                        'line': 0,
                        'type': 'SYNTAX_ERROR',
                        'callee': '',
                        'detail': f"Arquivo ignorado: erro de sintaxe impede análise",
                        'severity': 'WARNING',
                    }
                ],
            })
    
    return output


# ═════════════════════════════════════════════════════════════
# AUTO-TESTE (Regra 3.1.9 ProDeNov)
# ═════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import tempfile
    
    print("=" * 70)
    print("[TESTE] 🔍 [MACROTHON GUARD v2] — AST Real para Defaults")
    print("=" * 70)
    
    # ═════════════════════════════════════════════════════════
    # TESTE 1: Extração de defaults via AST
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 1] Extração de defaults via AST")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        py_file = tmp_path / "test.py"
        py_file.write_text(
            "def process(user_id: str, include_history: bool = False, verbose: bool = True):\n"
            "    return {'user_id': user_id}\n"
            "\n"
            "def end_turn(state, rng=None):\n"
            "    return state\n",
            encoding='utf-8',
        )
        
        defaults = _extract_function_defaults(str(py_file))
        
        assert 'process' in defaults, "[ER] Deveria extrair defaults de 'process'"
        assert 'include_history' in defaults['process'], "[ER] include_history deveria ter default"
        assert 'verbose' in defaults['process'], "[ER] verbose deveria ter default"
        assert 'user_id' not in defaults['process'], "[ER] user_id não deveria ter default"
        
        assert 'end_turn' in defaults, "[ER] Deveria extrair defaults de 'end_turn'"
        assert 'rng' in defaults['end_turn'], "[ER] rng deveria ter default"
        
        print(f"[OK] Defaults extraídos: {defaults}")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 2: Validação respeita defaults
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 2] Validação respeita parâmetros com default")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # service.py com parâmetro opcional
        service = tmp_path / "service.py"
        service.write_text(
            "def process_user(user_id: str, verbose: bool = False):\n"
            "    return {'user_id': user_id}\n",
            encoding='utf-8',
        )
        
        # handler.py não passa 'verbose' (mas tem default)
        handler = tmp_path / "handler.py"
        handler.write_text(
            "from .service import process_user\n"
            "\n"
            "def handle(user_id: str):\n"
            "    return process_user(user_id)\n",
            encoding='utf-8',
        )
        
        violations = macrothon_check_staged(
            [str(service), str(handler)],
            str(tmp_path),
        )
        
        # Não deveria gerar violação porque 'verbose' tem default
        all_violations = []
        for r in violations:
            all_violations.extend(r['violations'])
        
        missing_verbose = any(
            v['type'] == 'MISSING_ARGS' and 'verbose' in v['detail']
            for v in all_violations
        )
        
        assert not missing_verbose, f"[ER] Não deveria detectar 'verbose' faltando (tem default). Violações: {all_violations}"
        print("[OK] Parâmetros com default não geram violação")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 3: Validação detecta parâmetro obrigatório faltando
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 3] Validação detecta parâmetro obrigatório faltando")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # service.py com parâmetro OBRIGATÓRIO
        service = tmp_path / "service.py"
        service.write_text(
            "def process_user(user_id: str, verbose: bool):\n"
            "    return {'user_id': user_id}\n",
            encoding='utf-8',
        )
        
        # handler.py não passa 'verbose' (obrigatório)
        handler = tmp_path / "handler.py"
        handler.write_text(
            "from .service import process_user\n"
            "\n"
            "def handle(user_id: str):\n"
            "    return process_user(user_id)\n",
            encoding='utf-8',
        )
        
        violations = macrothon_check_staged(
            [str(service), str(handler)],
            str(tmp_path),
        )
        
        # Deveria gerar violação porque 'verbose' não tem default
        all_violations = []
        for r in violations:
            all_violations.extend(r['violations'])
        
        missing_verbose = any(
            v['type'] == 'MISSING_ARGS' and 'verbose' in v['detail']
            for v in all_violations
        )
        
        assert missing_verbose, f"[ER] Deveria detectar 'verbose' faltando (obrigatório). Violações: {all_violations}"
        print("[OK] Parâmetro obrigatório faltando detectado")
    
    # ═════════════════════════════════════════════════════════
    # RESUMO
    # ═════════════════════════════════════════════════════════
    print("\n" + "=" * 70)
    print("[OK] Todos os 3 testes passaram!")
    print("=" * 70)
    print("\n[MACROTHON GUARD v2] Sensor operacional com AST real.")
    print("  ✔ Extração de defaults via AST")
    print("  ✔ Validação respeita parâmetros opcionais")
    print("  ✔ Validação detecta parâmetros obrigatórios faltando")
    print("=" * 70)
