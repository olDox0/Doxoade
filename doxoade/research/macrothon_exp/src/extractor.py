"""
Fase 1.2 — Extrator AST com filtragem inteligente:
  - CALLs posicionais mapeados para nomes reais
  - Imports lazy (dentro de funções) aninhados no DEF
  - CALL_EXTERNAL filtrado: só funções/classes importadas
  - Ignora: métodos de objetos, decorators, libs externas
"""
from __future__ import annotations

import ast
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


@dataclass
class ModuleContract:
    module_name: str
    imports: List[ImportBlock] = field(default_factory=list)
    functions: List[FuncDef] = field(default_factory=list)


# ─────────────────────────────────────────────────────────────
# Helpers de AST
# ─────────────────────────────────────────────────────────────
def _unparse_annotation(node: Optional[ast.expr]) -> Optional[str]:
    """Converte nó de tipo em string legível. Retorna None se ausente."""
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

    # Args posicionais (exclui 'self'/'cls' se existirem)
    all_positional = args.posonlyargs + args.args
    for arg in all_positional:
        if arg.arg in {"self", "cls"}:
            continue
        contracts.append(Contract(
            name=arg.arg,
            type_hint=_unparse_annotation(arg.annotation),
        ))

    # kwonly
    for arg in args.kwonlyargs:
        contracts.append(Contract(
            name=arg.arg,
            type_hint=_unparse_annotation(arg.annotation),
        ))

    # *args
    if args.vararg:
        contracts.append(Contract(
            name=f"*{args.vararg.arg}",
            type_hint=_unparse_annotation(args.vararg.annotation),
        ))

    # **kwargs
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
        if arg.arg not in {"self", "cls"}:
            names.append(arg.arg)
    for arg in args.kwonlyargs:
        names.append(arg.arg)
    return names


# ─────────────────────────────────────────────────────────────
# Visitor
# ─────────────────────────────────────────────────────────────
class MacrothonExtractor(ast.NodeVisitor):
    """Coleta contratos de um módulo com filtragem inteligente."""

    def __init__(self, module_name: str, tree: ast.Module):
        self.module_name = module_name
        self.tree = tree
        
        # Primeira passada: coletar funções definidas e seus parâmetros
        self.func_signatures: Dict[str, ast.FunctionDef] = {}
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.func_signatures[node.name] = node
        
        # Coletar símbolos importados (para CALL_EXTERNAL filtrado)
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

    # ── Imports ──────────────────────────────────────────────
    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        # Só imports internos (relativos ou do pacote doxoade)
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

        # Se estamos dentro de uma função, é import local
        if self._current_func is not None:
            self._current_local_imports.append(imp)
            self._current_local_imports_symbols.update(symbols)
        else:
            # Import de módulo
            existing = next(
                (b for b in self.model.imports if b.module == full_module),
                None,
            )
            if existing:
                existing.symbols.extend(symbols)
            else:
                self.model.imports.append(imp)

    # ── Funções ──────────────────────────────────────────────
    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        func = FuncDef(
            name=node.name,
            contracts=_extract_contracts(node),
            return_type=_unparse_annotation(node.returns),
        )

        # Visita corpo para coletar CALLs e imports locais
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

    # ── Chamadas ─────────────────────────────────────────────
    def visit_Call(self, node: ast.Call) -> None:
        if self._current_func is None:
            return

        target_name = self._resolve_call_target(node)
        if not target_name:
            return

        # Determina se é chamada interna ou externa
        is_internal = target_name in self.func_signatures
        
        # Se é externa, verifica se é símbolo importado (filtragem)
        if not is_internal:
            # Só captura se é símbolo importado (função/classe)
            all_imported = self.imported_symbols | self._current_local_imports_symbols
            if target_name not in all_imported:
                # Ignora: métodos de objetos, libs externas, etc.
                return
        
        # Extrai contratos passados na chamada
        contracts = self._extract_call_contracts(node, target_name, is_internal)

        call = CallSite(
            target=target_name,
            contracts=contracts,
            is_external=not is_internal,
        )

        # Evita duplicatas
        if target_name not in self._current_calls:
            self._current_calls[target_name] = call

        self.generic_visit(node)

    def _resolve_call_target(self, node: ast.Call) -> Optional[str]:
        """Resolve nome da função chamada. Ignora métodos de objetos."""
        if isinstance(node.func, ast.Name):
            return node.func.id
        if isinstance(node.func, ast.Attribute):
            # Se é Attribute (ex: click.echo), só captura se o valor é um módulo importado
            # Caso contrário, é método de objeto (ignorar)
            if isinstance(node.func.value, ast.Name):
                # Verifica se o valor é um módulo importado
                if node.func.value.id in self.imported_symbols or node.func.value.id in self._current_local_imports_symbols:
                    return node.func.attr
            # Ignora métodos de objetos (ex: os.path.relpath, str.replace)
            return None
        return None

    def _extract_call_contracts(
        self, 
        node: ast.Call, 
        target_name: str, 
        is_internal: bool
    ) -> List[Contract]:
        """Extrai contratos de uma chamada, mapeando posicionais se possível."""
        contracts: List[Contract] = []
        
        # Se é função interna, temos a assinatura para mapear posicionais
        if is_internal and target_name in self.func_signatures:
            param_names = _get_param_names(self.func_signatures[target_name])
            
            # Args posicionais
            for i, arg in enumerate(node.args):
                if i < len(param_names):
                    contracts.append(Contract(name=param_names[i]))
                else:
                    contracts.append(Contract(name=f"arg{i}"))
            
            # Kwargs nomeados
            for kw in node.keywords:
                if kw.arg is None:  # **unpack
                    contracts.append(Contract(name="**kwargs"))
                else:
                    contracts.append(Contract(name=kw.arg))
        else:
            # Função externa: usa arg0, arg1 ou nomes de kwargs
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
    extractor = MacrothonExtractor(module_name, tree)
    extractor.visit(tree)
    return extractor.model


def render_macrothon(model: ModuleContract) -> str:
    """Serializa ModuleContract no formato .macrothon."""
    lines: List[str] = []
    lines.append(f"MODULE {model.module_name}")
    lines.append("")

    # Imports do módulo
    for imp in model.imports:
        lines.append(f"IMPORT {imp.module}")
        for sym in imp.symbols:
            lines.append(f"    SYMBOL {sym}")
        lines.append("")

    # Funções
    for func in model.functions:
        lines.append(f"DEF {func.name}")

        if func.contracts:
            rendered = ", ".join(c.render() for c in func.contracts)
            lines.append(f"    CONTRACT {rendered}")

        if func.return_type:
            lines.append(f"    RETURN {func.return_type}")

        # Imports locais (lazy)
        if func.local_imports:
            lines.append("")
            for imp in func.local_imports:
                lines.append(f"    IMPORT {imp.module}")
                for sym in imp.symbols:
                    lines.append(f"        SYMBOL {sym}")

        lines.append("")

        # Chamadas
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


def extract_file(path: Path, module_name: Optional[str] = None) -> str:
    """Lê arquivo Python e retorna .macrothon renderizado."""
    source = path.read_text(encoding="utf-8")
    if module_name is None:
        module_name = path.stem
    model = extract_module(source, module_name)
    return render_macrothon(model)


# ─────────────────────────────────────────────────────────────
# CLI mínimo para teste
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Uso: python extractor.py <arquivo.py> [module.name]")
        sys.exit(1)
    path = Path(sys.argv[1])
    mod = sys.argv[2] if len(sys.argv) > 2 else None
    print(extract_file(path, mod))
