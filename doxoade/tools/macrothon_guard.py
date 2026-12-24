"""
🔍 [MACROTHON GUARD] — Sensor de Contratos via DSL Macrothon.
Integra o pipeline Macrothon (AST-based) no gate de commit do save.py.

Arquitetura:
  - Extrai contratos de todos os arquivos staged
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
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Adiciona research ao path para importar o pipeline Macrothon
_MACROTHON_SRC = Path(__file__).parent.parent.parent / "research" / "macrothon_exp" / "src"
if _MACROTHON_SRC.exists() and str(_MACROTHON_SRC) not in sys.path:
    sys.path.insert(0, str(_MACROTHON_SRC))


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
# Extração de contratos (inline, sem dependência externa)
# ─────────────────────────────────────────────────────────────
def _extract_module_contracts(source: str, module_name: str) -> Dict:
    """Extrai contratos de um módulo via AST."""
    try:
        from extractor import extract_module
        return extract_module(source, module_name)
    except ImportError:
        # Fallback: implementação inline mínima
        return _extract_module_contracts_inline(source, module_name)


def _extract_module_contracts_inline(source: str, module_name: str) -> Dict:
    """Fallback: extrator inline caso o research não esteja acessível."""
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        # Arquivo com sintaxe inválida: retorna modelo vazio
        # O sensor continua processando os outros arquivos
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


def _path_to_module(path: Path, git_root: Path) -> str:
    """Converte caminho de arquivo em nome de módulo Python."""
    try:
        rel = path.relative_to(git_root)
        parts = list(rel.with_suffix('').parts)
        return '.'.join(parts)
    except ValueError:
        return path.stem


# ─────────────────────────────────────────────────────────────
# Validação cross-module
# ─────────────────────────────────────────────────────────────
def _validate_cross_module(
    modules: Dict[str, Dict],
) -> List[MacrothonViolation]:
    """
    Valida contratos entre módulos staged.
    Detecta: chamador passa arg que callee não aceita, ou vice-versa.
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
        
        # Re-parseia para pegar chamadas (o extractor inline não captura)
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
                target_name = node.func.attr
            
            if not target_name:
                continue
            
            # Busca callee em outros módulos
            for key, callee_data in func_index.items():
                callee_func = key.split('.')[-1]
                if callee_func != target_name:
                    continue
                if callee_data['module'] == mod_name:
                    continue  # Mesmo módulo (intra-module)
                
                # Compara contratos
                call_params = _extract_call_params(node)
                callee_params = callee_data['params']
                
                # Mapeia posicionais
                mapped = _map_positional(call_params, list(callee_params.keys()))
                
                # Detecta args faltando
                for param_name in callee_params:
                    if param_name not in mapped:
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
    Detecta: funções definidas mas nunca chamadas, chamadas para funções inexistentes.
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
    
    # 1. Extrai contratos de todos os módulos staged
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
        
        module_name = _path_to_module(path, git_root_path)
        model = _extract_module_contracts(source, module_name)
        model['_source_file'] = py_file
        model['_source'] = source
        modules[module_name] = model
        
        # Registra arquivos com erro de sintaxe
        if model.get('_syntax_error'):
            syntax_errors.append(py_file)
    
    # 2. Validações
    results: Dict[str, List[MacrothonViolation]] = {}
    
    # 2.1 Cross-module
    cross_violations = _validate_cross_module(modules)
    for v in cross_violations:
        results.setdefault(v.file, []).append(v)
    
    # 2.2 Intra-module
    for mod_name, model in modules.items():
        source_file = model.get('_source_file', '')
        intra_violations = _validate_intra_module(mod_name, model, source_file)
        for v in intra_violations:
            results.setdefault(v.file, []).append(v)
    
    # 3. Formata saída compatível com save.py
    output = []
    for py_file, violations in results.items():
        module_name = _path_to_module(Path(py_file), git_root_path)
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
    
    # 4. Adiciona aviso sobre arquivos com sintaxe inválida
    if syntax_errors:
        for err_file in syntax_errors:
            module_name = _path_to_module(Path(err_file), git_root_path)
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
    print("[TESTE] 🔍 [MACROTHON GUARD] — Sensor de Contratos")
    print("=" * 70)
    
    # ═════════════════════════════════════════════════════════
    # TESTE 1: Arquivo limpo (sem violações)
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 1] Arquivo limpo (sem violações)")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        clean_file = tmp_path / "clean.py"
        clean_file.write_text(
            'def process_user(user_id: str, verbose: bool = False):\n'
            '    """Função bem definida, sem chamadas externas."""\n'
            '    return {\'user_id\': user_id, \'verbose\': verbose}\n',
            encoding='utf-8',
        )
        
        violations = macrothon_check_staged(
            [str(clean_file)],
            str(tmp_path),
        )
        
        assert len(violations) == 0, f"[ER] Deveria retornar vazio, retornou {len(violations)}"
        print("[OK] Arquivo limpo não gera falsos positivos")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 2: Cross-module — contrato alterado não propagado
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 2] Cross-module — handler com contrato antigo")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # service.py com contrato NOVO (3 parâmetros)
        service = tmp_path / "service.py"
        service.write_text(
            'def process_user(user_id: str, include_history: bool = False, verbose: bool = False):\n'
            '    """Contrato ALTERADO: adicionou verbose."""\n'
            '    return {\'user_id\': user_id, \'verbose\': verbose}\n',
            encoding='utf-8',
        )
        
        # handler.py com contrato ANTIGO (só 2 parâmetros)
        handler = tmp_path / "handler.py"
        handler.write_text(
            'from .service import process_user\n'
            '\n'
            'def handle(user_id: str):\n'
            '    """Chama process_user sem passar verbose."""\n'
            '    return process_user(user_id, include_history=True)\n',
            encoding='utf-8',
        )
        
        violations = macrothon_check_staged(
            [str(service), str(handler)],
            str(tmp_path),
        )
        
        # Deveria detectar que 'verbose' não é passado
        all_violations = []
        for r in violations:
            all_violations.extend(r['violations'])
        
        missing_verbose = any(
            v['type'] == 'MISSING_ARGS' and 'verbose' in v['detail']
            for v in all_violations
        )
        
        assert missing_verbose, f"[ER] Deveria detectar 'verbose' faltando. Violações: {all_violations}"
        print(f"[OK] Detectou {len(all_violations)} violação(ões) cross-module")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 3: Intra-module — função privada órfã
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 3] Intra-module — função privada órfã")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        orphan_file = tmp_path / "orphan.py"
        orphan_file.write_text(
            'def public_api(x: int) -> int:\n'
            '    """API pública, nunca chama _helper."""\n'
            '    return x * 2\n'
            '\n'
            'def _helper(y: int) -> int:\n'
            '    """Função privada NUNCA chamada internamente."""\n'
            '    return y + 1\n',
            encoding='utf-8',
        )
        
        violations = macrothon_check_staged(
            [str(orphan_file)],
            str(tmp_path),
        )
        
        all_violations = []
        for r in violations:
            all_violations.extend(r['violations'])
        
        orphan_detected = any(
            v['type'] == 'ORPHAN_FUNC' and '_helper' in v['callee']
            for v in all_violations
        )
        
        assert orphan_detected, f"[ER] Deveria detectar '_helper' órfã. Violações: {all_violations}"
        print("[OK] Função privada órfã detectada")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 4: Cross-module — argumento extra não aceito
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 4] Cross-module — argumento extra não aceito")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # service.py com contrato simples (1 parâmetro)
        service = tmp_path / "service.py"
        service.write_text(
            'def validate(x: str) -> bool:\n'
            '    """Só aceita 1 parâmetro."""\n'
            '    return len(x) > 0\n',
            encoding='utf-8',
        )
        
        # handler.py passa 2 parâmetros (um extra)
        handler = tmp_path / "handler.py"
        handler.write_text(
            'from .service import validate\n'
            '\n'
            'def handle(x: str, extra: bool):\n'
            '    """Passa argumento extra que validate não aceita."""\n'
            '    return validate(x, strict=extra)\n',
            encoding='utf-8',
        )
        
        violations = macrothon_check_staged(
            [str(service), str(handler)],
            str(tmp_path),
        )
        
        all_violations = []
        for r in violations:
            all_violations.extend(r['violations'])
        
        extra_detected = any(
            v['type'] == 'UNEXPECTED_KWARG' and 'strict' in v['detail']
            for v in all_violations
        )
        
        assert extra_detected, f"[ER] Deveria detectar 'strict' inesperado. Violações: {all_violations}"
        print("[OK] Argumento extra não aceito detectado")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 5: Arquivo com sintaxe inválida (fallback resiliente)
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 5] Arquivo com sintaxe inválida (fallback resiliente)")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        broken_file = tmp_path / "broken.py"
        broken_file.write_text(
            'def broken(:\n'  # Sintaxe inválida
            '    return 42\n',
            encoding='utf-8',
        )
        
        # Arquivo limpo para garantir que o sensor continua
        clean_file = tmp_path / "clean.py"
        clean_file.write_text(
            'def clean_func():\n'
            '    return 1\n',
            encoding='utf-8',
        )
        
        # Não deve crashar
        violations = macrothon_check_staged(
            [str(broken_file), str(clean_file)],
            str(tmp_path),
        )
        
        # Deve retornar aviso sobre o arquivo quebrado
        syntax_warning = any(
            any(v['type'] == 'SYNTAX_ERROR' for v in r['violations'])
            for r in violations
        )
        
        assert syntax_warning, f"[ER] Deveria gerar aviso SYNTAX_ERROR. Violações: {violations}"
        print("[OK] Arquivo com sintaxe inválida gera aviso (não crasha)")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 6: Módulo vazio (sem funções)
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 6] Módulo vazio (sem funções)")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        empty_file = tmp_path / "empty.py"
        empty_file.write_text(
            '# Módulo vazio, só constantes\n'
            'CONSTANT = 42\n'
            'ANOTHER = "value"\n',
            encoding='utf-8',
        )
        
        violations = macrothon_check_staged(
            [str(empty_file)],
            str(tmp_path),
        )
        
        assert len(violations) == 0, f"[ER] Módulo vazio não deveria gerar violações"
        print("[OK] Módulo vazio tratado corretamente")
    
    # ═════════════════════════════════════════════════════════
    # RESUMO
    # ═════════════════════════════════════════════════════════
    print("\n" + "=" * 70)
    print("[OK] Todos os 6 testes passaram!")
    print("=" * 70)
    print("\n[MACROTHON GUARD] Sensor operacional e pronto para integração.")
    print("  ✔ Cross-module validation")
    print("  ✔ Intra-module validation")
    print("  ✔ Fallback resiliente para sintaxe inválida")
    print("  ✔ Formato compatível com MA'AT-CONTRACTS")
    print("=" * 70)
