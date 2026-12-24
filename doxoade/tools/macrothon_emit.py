"""
📝 [MACROTHON EMIT] — Emissor de Contratos .macrothon.
Gera arquivos .macrothon a partir de código Python real.

Arquitetura:
  - Extrai contratos via AST (modo espelho)
  - Filtra ruído (decorators Click, funções triviais)
  - Preserva hierarquia DEF → CALL → CONTRACT
  - Fallback resiliente para sintaxe inválida

Uso:
    from doxoade.tools.macrothon_emit import emit_macrothon
    result = emit_macrothon(py_file, git_root)
"""
from __future__ import annotations

import ast
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set


# ─────────────────────────────────────────────────────────────
# Modelos internos
# ─────────────────────────────────────────────────────────────
@dataclass
class Contract:
    name: str
    type_hint: Optional[str] = None

    def render(self) -> str:
        if self.type_hint:
            return f"{self.name}: {self.type_hint}"
        return self.name


@dataclass
class CallSite:
    target: str
    contracts: List[Contract] = field(default_factory=list)
    is_external: bool = False


@dataclass
class ImportBlock:
    module: str
    symbols: List[str] = field(default_factory=list)


@dataclass
class FuncDef:
    name: str
    contracts: List[Contract] = field(default_factory=list)
    return_type: Optional[str] = None
    calls: List[CallSite] = field(default_factory=list)
    local_imports: List[ImportBlock] = field(default_factory=list)
    is_click_command: bool = False
    is_click_callback: bool = False


@dataclass
class ModuleContract:
    module_name: str
    imports: List[ImportBlock] = field(default_factory=list)
    functions: List[FuncDef] = field(default_factory=list)


@dataclass
class EmitResult:
    """Resultado da emissão de um arquivo."""
    py_file: str
    macro_file: str
    module_name: str
    functions: int = 0
    imports: int = 0
    calls: int = 0
    warnings: List[str] = field(default_factory=list)
    success: bool = True
    error: Optional[str] = None


# ─────────────────────────────────────────────────────────────
# Helpers de AST
# ─────────────────────────────────────────────────────────────
def _unparse_annotation(node: Optional[ast.expr]) -> Optional[str]:
    """Converte nó de tipo em string legível."""
    if node is None:
        return None
    try:
        return ast.unparse(node)
    except Exception:
        return "Any"


def _extract_contracts(func: ast.FunctionDef) -> List[Contract]:
    """Extrai contratos (args + type hints) de uma FunctionDef."""
    contracts: List[Contract] = []
    args = func.args

    all_positional = args.posonlyargs + args.args
    for arg in all_positional:
        if arg.arg in {"self", "cls", "ctx"}:  # Exclui ctx do Click
            continue
        contracts.append(Contract(
            name=arg.arg,
            type_hint=_unparse_annotation(arg.annotation),
        ))

    for arg in args.kwonlyargs:
        contracts.append(Contract(
            name=arg.arg,
            type_hint=_unparse_annotation(arg.annotation),
        ))

    if args.vararg:
        contracts.append(Contract(
            name=f"*{args.vararg.arg}",
            type_hint=_unparse_annotation(args.vararg.annotation),
        ))

    if args.kwarg:
        contracts.append(Contract(
            name=f"**{args.kwarg.arg}",
            type_hint=_unparse_annotation(args.kwarg.annotation),
        ))

    return contracts


def _get_param_names(func: ast.FunctionDef) -> List[str]:
    """Retorna lista de nomes de parâmetros na ordem."""
    args = func.args
    names = []
    for arg in args.posonlyargs + args.args:
        if arg.arg not in {"self", "cls", "ctx"}:
            names.append(arg.arg)
    for arg in args.kwonlyargs:
        names.append(arg.arg)
    return names


def _is_click_decorated(func: ast.FunctionDef) -> bool:
    """Detecta se função tem decorators Click (@click.command, @click.option, etc)."""
    for dec in func.decorator_list:
        dec_str = ast.unparse(dec) if hasattr(ast, 'unparse') else ''
        if 'click.' in dec_str or dec_str.startswith('click'):
            return True
    return False


def _is_trivial_func(func: ast.FunctionDef) -> bool:
    """Detecta funções triviais (getter/setter de 1 linha, docstring-only)."""
    if len(func.body) == 1:
        stmt = func.body[0]
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            return True  # Só docstring
        if isinstance(stmt, ast.Return):
            return True  # Só return
        if isinstance(stmt, ast.Pass):
            return True
    return False


# ─────────────────────────────────────────────────────────────
# Visitor
# ─────────────────────────────────────────────────────────────
class MacrothonEmitter(ast.NodeVisitor):
    """Coleta contratos de um módulo com filtros inteligentes."""

    def __init__(self, module_name: str, tree: ast.Module):
        self.module_name = module_name
        self.tree = tree
        
        # Primeira passada: coletar funções definidas
        self.func_signatures: Dict[str, ast.FunctionDef] = {}
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.func_signatures[node.name] = node
        
        # Coletar símbolos importados
        self.imported_symbols: Set[str] = set()
        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for alias in node.names:
                    name = alias.asname if alias.asname else alias.name
                    self.imported_symbols.add(name)
        
        self.model = ModuleContract(module_name=module_name)
        self._current_func: Optional[str] = None
        self._current_calls: Dict[str, CallSite] = {}
        self._current_local_imports: List[ImportBlock] = []
        self._current_local_imports_symbols: Set[str] = set()

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        module = node.module or ""
        is_internal = (
            node.level > 0
            or module.startswith("doxoade.")
            or module == "doxoade"
        )
        if not is_internal:
            return

        prefix = "." * node.level if node.level > 0 else ""
        full_module = f"{prefix}{module}"

        symbols = [alias.name for alias in node.names if alias.name != "*"]
        if not symbols:
            return

        imp = ImportBlock(module=full_module, symbols=symbols)

        if self._current_func is not None:
            self._current_local_imports.append(imp)
            self._current_local_imports_symbols.update(symbols)
        else:
            existing = next(
                (b for b in self.model.imports if b.module == full_module),
                None,
            )
            if existing:
                existing.symbols.extend(symbols)
            else:
                self.model.imports.append(imp)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        # Filtro: pula funções triviais (getter/setter de 1 linha)
        if _is_trivial_func(node):
            return
        
        is_click = _is_click_decorated(node)
        
        func = FuncDef(
            name=node.name,
            contracts=_extract_contracts(node),
            return_type=_unparse_annotation(node.returns),
            is_click_command=is_click,
        )

        self._current_func = node.name
        self._current_calls = {}
        self._current_local_imports = []
        self._current_local_imports_symbols = set()
        
        for child in ast.iter_child_nodes(node):
            self.visit(child)
        
        func.calls = list(self._current_calls.values())
        func.local_imports = self._current_local_imports
        
        self._current_func = None

        self.model.functions.append(func)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Call(self, node: ast.Call) -> None:
        if self._current_func is None:
            return

        target_name = self._resolve_call_target(node)
        if not target_name:
            return

        is_internal = target_name in self.func_signatures
        
        if not is_internal:
            all_imported = self.imported_symbols | self._current_local_imports_symbols
            if target_name not in all_imported:
                return
        
        contracts = self._extract_call_contracts(node, target_name, is_internal)

        call = CallSite(
            target=target_name,
            contracts=contracts,
            is_external=not is_internal,
        )

        if target_name not in self._current_calls:
            self._current_calls[target_name] = call

        self.generic_visit(node)

    def _resolve_call_target(self, node: ast.Call) -> Optional[str]:
        if isinstance(node.func, ast.Name):
            return node.func.id
        if isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name):
                if node.func.value.id in self.imported_symbols or node.func.value.id in self._current_local_imports_symbols:
                    return node.func.attr
            return None
        return None

    def _extract_call_contracts(
        self, 
        node: ast.Call, 
        target_name: str, 
        is_internal: bool
    ) -> List[Contract]:
        contracts: List[Contract] = []
        
        if is_internal and target_name in self.func_signatures:
            param_names = _get_param_names(self.func_signatures[target_name])
            
            for i, arg in enumerate(node.args):
                if i < len(param_names):
                    contracts.append(Contract(name=param_names[i]))
                else:
                    contracts.append(Contract(name=f"arg{i}"))
            
            for kw in node.keywords:
                if kw.arg is None:
                    contracts.append(Contract(name="**kwargs"))
                else:
                    contracts.append(Contract(name=kw.arg))
        else:
            for i, _ in enumerate(node.args):
                contracts.append(Contract(name=f"arg{i}"))
            
            for kw in node.keywords:
                if kw.arg is None:
                    contracts.append(Contract(name="**kwargs"))
                else:
                    contracts.append(Contract(name=kw.arg))
        
        return contracts


# ─────────────────────────────────────────────────────────────
# Pipeline público
# ─────────────────────────────────────────────────────────────
def extract_module(source: str, module_name: str) -> ModuleContract:
    """Extrai contrato de um módulo a partir do source code."""
    tree = ast.parse(source)
    emitter = MacrothonEmitter(module_name, tree)
    emitter.visit(tree)
    return emitter.model


def render_macrothon(model: ModuleContract) -> str:
    """Serializa ModuleContract no formato .macrothon."""
    lines: List[str] = []
    lines.append(f"MODULE {model.module_name}")
    lines.append("")

    for imp in model.imports:
        lines.append(f"IMPORT {imp.module}")
        for sym in imp.symbols:
            lines.append(f"    SYMBOL {sym}")
        lines.append("")

    for func in model.functions:
        lines.append(f"DEF {func.name}")

        if func.contracts:
            rendered = ", ".join(c.render() for c in func.contracts)
            lines.append(f"    CONTRACT {rendered}")

        if func.return_type:
            lines.append(f"    RETURN {func.return_type}")

        if func.local_imports:
            lines.append("")
            for imp in func.local_imports:
                lines.append(f"    IMPORT {imp.module}")
                for sym in imp.symbols:
                    lines.append(f"        SYMBOL {sym}")

        lines.append("")

        for call in func.calls:
            if call.is_external:
                lines.append(f"    CALL_EXTERNAL {call.target}")
            else:
                lines.append(f"    CALL {call.target}")
            
            if call.contracts:
                rendered = ", ".join(c.render() for c in call.contracts)
                lines.append(f"        CONTRACT {rendered}")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _path_to_module(path: Path, git_root: Path) -> str:
    """Converte caminho de arquivo em nome de módulo Python."""
    try:
        rel = path.relative_to(git_root)
        parts = list(rel.with_suffix('').parts)
        return '.'.join(parts)
    except ValueError:
        return path.stem


def emit_macrothon(
    py_file: str,
    git_root: str,
    output_path: Optional[str] = None,
    dry_run: bool = False,
) -> EmitResult:
    """
    Emite arquivo .macrothon para um arquivo Python.
    
    Args:
        py_file: Caminho absoluto do arquivo .py
        git_root: Caminho raiz do repositório
        output_path: Caminho de saída (default: ao lado do .py)
        dry_run: Se True, não escreve arquivo (apenas preview)
    
    Returns:
        EmitResult com estatísticas e warnings
    """
    py_path = Path(py_file)
    git_root_path = Path(git_root)
    
    result = EmitResult(
        py_file=py_file,
        macro_file=output_path or str(py_path.with_suffix('.macrothon')),
        module_name=_path_to_module(py_path, git_root_path),
    )
    
    if not py_path.exists():
        result.success = False
        result.error = f"Arquivo não encontrado: {py_file}"
        return result
    
    try:
        source = py_path.read_text(encoding='utf-8')
    except Exception as e:
        result.success = False
        result.error = f"Falha ao ler arquivo: {e}"
        return result
    
    try:
        model = extract_module(source, result.module_name)
    except SyntaxError as e:
        result.success = False
        result.error = f"Erro de sintaxe: {e}"
        return result
    except Exception as e:
        result.success = False
        result.error = f"Falha na extração: {e}"
        return result
    
    # Estatísticas
    result.functions = len(model.functions)
    result.imports = len(model.imports)
    result.calls = sum(len(f.calls) for f in model.functions)
    
    # Warnings
    if result.functions == 0:
        result.warnings.append("Nenhuma função extraída (módulo vazio ou só constantes)")
    
    # Detecta funções Click (pode gerar contratos ruidosos)
    click_funcs = [f for f in model.functions if f.is_click_command]
    if click_funcs:
        result.warnings.append(
            f"{len(click_funcs)} função(ões) Click detectada(s) "
            f"({', '.join(f.name for f in click_funcs[:3])})"
        )
    
    # Detecta funções com **kwargs (contratos incompletos)
    kwargs_funcs = [
        f for f in model.functions 
        if any(c.name.startswith('**') for c in f.contracts)
    ]
    if kwargs_funcs:
        result.warnings.append(
            f"{len(kwargs_funcs)} função(ões) com **kwargs "
            f"(contratos podem estar incompletos)"
        )
    
    if dry_run:
        return result
    
    # Escreve arquivo
    try:
        macrothon_content = render_macrothon(model)
        macro_path = Path(result.macro_file)
        macro_path.write_text(macrothon_content, encoding='utf-8')
    except Exception as e:
        result.success = False
        result.error = f"Falha ao escrever .macrothon: {e}"
        return result
    
    return result


def emit_batch(
    py_files: List[str],
    git_root: str,
    dry_run: bool = False,
) -> List[EmitResult]:
    """Emite .macrothon para múltiplos arquivos Python."""
    results = []
    for py_file in py_files:
        result = emit_macrothon(py_file, git_root, dry_run=dry_run)
        results.append(result)
    return results


# ═════════════════════════════════════════════════════════════
# AUTO-TESTE (Regra 3.1.9 ProDeNov)
# ═════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import tempfile
    
    print("=" * 70)
    print("[TESTE] 📝 [MACROTHON EMIT] — Emissor de Contratos")
    print("=" * 70)
    
    # ═════════════════════════════════════════════════════════
    # TESTE 1: Emissão básica
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 1] Emissão básica")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        py_file = tmp_path / "service.py"
        py_file.write_text(
            'def process_user(user_id: str, verbose: bool = False) -> dict:\n'
            '    """Processa dados do usuário."""\n'
            '    return {"user_id": user_id, "verbose": verbose}\n',
            encoding='utf-8',
        )
        
        result = emit_macrothon(str(py_file), str(tmp_path))
        
        assert result.success, f"[ER] Emissão falhou: {result.error}"
        assert result.functions == 1, f"[ER] Deveria ter 1 função, teve {result.functions}"
        assert Path(result.macro_file).exists(), "[ER] Arquivo .macrothon não foi criado"
        print(f"[OK] Emissão básica: {result.functions} função, {result.imports} imports, {result.calls} calls")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 2: Emissão com imports internos
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 2] Emissão com imports internos")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        py_file = tmp_path / "handler.py"
        py_file.write_text(
            'from doxoade.tools.doxcolors import Fore\n'
            'from .service import process_user\n'
            '\n'
            'def handle(user_id: str) -> str:\n'
            '    data = process_user(user_id)\n'
            '    return Fore.GREEN + str(data)\n',
            encoding='utf-8',
        )
        
        result = emit_macrothon(str(py_file), str(tmp_path))
        
        assert result.success, f"[ER] Emissão falhou: {result.error}"
        assert result.imports >= 1, f"[ER] Deveria ter imports, teve {result.imports}"
        assert result.calls >= 1, f"[ER] Deveria ter calls, teve {result.calls}"
        print(f"[OK] Emissão com imports: {result.functions} funções, {result.imports} imports, {result.calls} calls")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 3: Dry-run (não escreve arquivo)
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 3] Dry-run (não escreve arquivo)")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        py_file = tmp_path / "test.py"
        py_file.write_text('def foo(): return 42\n', encoding='utf-8')
        
        result = emit_macrothon(str(py_file), str(tmp_path), dry_run=True)
        
        assert result.success, f"[ER] Dry-run falhou: {result.error}"
        assert not Path(result.macro_file).exists(), "[ER] Dry-run não deveria criar arquivo"
        print("[OK] Dry-run não criou arquivo")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 4: Arquivo com sintaxe inválida
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 4] Arquivo com sintaxe inválida")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        py_file = tmp_path / "broken.py"
        py_file.write_text('def broken(:\n    return 42\n', encoding='utf-8')
        
        result = emit_macrothon(str(py_file), str(tmp_path))
        
        assert not result.success, "[ER] Deveria falhar em arquivo com sintaxe inválida"
        assert "sintaxe" in result.error.lower(), f"[ER] Erro deveria mencionar sintaxe: {result.error}"
        print(f"[OK] Sintaxe inválida detectada: {result.error}")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 5: Detecção de Click decorators
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 5] Detecção de Click decorators")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        py_file = tmp_path / "cli.py"
        py_file.write_text(
            'import click\n'
            '\n'
            '@click.command()\n'
            '@click.option("--verbose", is_flag=True)\n'
            'def cli(verbose):\n'
            '    """Comando CLI."""\n'
            '    pass\n',
            encoding='utf-8',
        )
        
        result = emit_macrothon(str(py_file), str(tmp_path))
        
        assert result.success, f"[ER] Emissão falhou: {result.error}"
        click_warnings = [w for w in result.warnings if 'Click' in w]
        assert len(click_warnings) > 0, "[ER] Deveria detectar função Click"
        print(f"[OK] Click detectado: {click_warnings[0]}")
    
    # ═════════════════════════════════════════════════════════
    # TESTE 6: Emissão em lote
    # ═════════════════════════════════════════════════════════
    print("\n[TESTE 6] Emissão em lote")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        files = []
        for i in range(3):
            py_file = tmp_path / f"module{i}.py"
            py_file.write_text(f'def func{i}(): return {i}\n', encoding='utf-8')
            files.append(str(py_file))
        
        results = emit_batch(files, str(tmp_path))
        
        assert len(results) == 3, f"[ER] Deveria ter 3 resultados, teve {len(results)}"
        assert all(r.success for r in results), "[ER] Todas emissões deveriam ter sucesso"
        print(f"[OK] Emissão em lote: {len(results)} arquivos processados")
    
    # ═════════════════════════════════════════════════════════
    # RESUMO
    # ═════════════════════════════════════════════════════════
    print("\n" + "=" * 70)
    print("[OK] Todos os 6 testes passaram!")
    print("=" * 70)
    print("\n[MACROTHON EMIT] Emissor operacional.")
    print("  ✔ Emissão básica")
    print("  ✔ Imports internos")
    print("  ✔ Dry-run")
    print("  ✔ Detecção de erros de sintaxe")
    print("  ✔ Detecção de Click decorators")
    print("  ✔ Emissão em lote")
    print("=" * 70)
