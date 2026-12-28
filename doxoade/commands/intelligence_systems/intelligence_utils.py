# -*- coding: utf-8 -*-
# doxoade/commands/intelligence_utils/intelligence_utils.py
"""
Support_Utils para Intelligence (PASC 1.2 / MPoT 17).
Foco: Extração de Metadados de Documentação e Análise de Fluxo de IO.
"""
import os, ast, re, sys, json
from typing import List, Dict, Any
from html.parser import HTMLParser

# ─────────────────────────────────────────────────────────────────────────────
# VALID_EXTS — Fonte canônica de extensões suportadas pelo motor Nexus.
# Consolidado aqui para eliminar divergência entre intelligence.py e
# intelligence_engine.py (o engine já reconhecia .asm; o intelligence.py não).
# ─────────────────────────────────────────────────────────────────────────────
VALID_EXTS = (
    '.py', '.c', '.cpp', '.h', '.hpp',
    '.html', '.css', '.js', '.jsx', '.ts', '.tsx',
    '.pyd', '.so', '.toml', '.md', '.s', '.asm',
    '.json', '.txt', '.lua',
)

_PRESERVED_NAMES = {
    # Loops canônicos
    'i', 'j', 'k', 'x', 'y', 'z', '_',
    # Parâmetros especiais
    'self', 'cls', 'args', 'kwargs', 'ctx',
    # Dunder
    '__all__', '__name__', '__file__', '__doc__', '__init__',
    # Contratos e Libs Comuns (D3)
    'os', 'sys', 'ast', 'json', 're', 'time', 'pathlib', 'click', 'rich',
    'Path', 'Console', 'NodeVisitor', 'FunctionDef', 'ClassDef',
    'VALID_EXTS', 'IO_KEYWORDS', 'IO_MODULES', 'CORE_ROOT',
    # Builtins Python (proteção contra shadowing)
    'print', 'len', 'range', 'str', 'int', 'float', 'bool', 'list', 'dict', 'set', 'tuple',
    'open', 'input', 'type', 'isinstance', 'hasattr', 'getattr', 'setattr', 'delattr',
    'True', 'False', 'None', 'Exception', 'ValueError', 'TypeError', 'KeyError', 'IndexError',
    # Variáveis de escopo
    'cleared_count',
    # Nomes comuns em loops/compreensões
    'item', 'value', 'key', 'index', 'count', 'total', 'result', 'temp', 'tmp',
    'data', 'info', 'config', 'options', 'params', 'args_list', 'kwargs_dict',
}

# Padrões de IO para busca via AST
IO_KEYWORDS = {
    'open', 'read', 'write', 'load', 'dump', 'print', 'input', 'get', 'post','request'
}
IO_MODULES = {
    'os', 'sys', 'pathlib', 'shutil', 'subprocess', 'socket', 'requests', 'json', 'toml'
}

def compact_python_imports(code: str) -> str:
    """
    Concatena declarações consecutivas de 'import' com a mesma indentação em uma linha única.
    Exemplo:
        import os
        import sys
        import re
        --> import os, sys, re

    Também agrupa 'from X import A' e 'from X import B' consecutivos do mesmo módulo:
        from typing import List
        from typing import Dict
        --> from typing import List, Dict
    """
    lines = code.splitlines()
    if not lines:
        return code

    new_lines = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # ── 1. AGRUPAMENTO DE 'import mod1', 'import mod2' ─────────────
        if (stripped.startswith("import ") and 
            not stripped.startswith("import (") and 
            "#" not in line and 
            ";" not in line):
            
            indent = line[:len(line) - len(stripped)]
            collected_imports = [stripped[len("import "):].strip()]

            j = i + 1
            while j < n:
                next_line = lines[j]
                next_stripped = next_line.strip()
                next_indent = next_line[:len(next_line) - len(next_stripped)]

                if (next_indent == indent and
                    next_stripped.startswith("import ") and
                    not next_stripped.startswith("import (") and
                    "#" not in next_line and
                    ";" not in next_line):
                    
                    collected_imports.append(next_stripped[len("import "):].strip())
                    j += 1
                else:
                    break

            if len(collected_imports) > 1:
                joined_items = ", ".join(collected_imports)
                new_lines.append(f"{indent}import {joined_items}")
                i = j
                continue

        # ── 2. AGRUPAMENTO DE 'from X import A', 'from X import B' ─────
        elif (stripped.startswith("from ") and 
              " import " in stripped and 
              not stripped.endswith("(") and 
              "#" not in line and 
              ";" not in line):
            
            indent = line[:len(line) - len(stripped)]
            match = re.match(r"^from\s+([\w\.]+)\s+import\s+(.+)$", stripped)
            if match:
                mod_name = match.group(1)
                first_items = match.group(2).strip()
                collected_from_items = [first_items]

                j = i + 1
                while j < n:
                    next_line = lines[j]
                    next_stripped = next_line.strip()
                    next_indent = next_line[:len(next_line) - len(next_stripped)]

                    if (next_indent == indent and
                        next_stripped.startswith(f"from {mod_name} import ") and
                        not next_stripped.endswith("(") and
                        "#" not in next_line and
                        ";" not in next_line):
                        
                        next_match = re.match(rf"^from\s+{re.escape(mod_name)}\s+import\s+(.+)$", next_stripped)
                        if next_match:
                            collected_from_items.append(next_match.group(1).strip())
                            j += 1
                            continue
                    break

                if len(collected_from_items) > 1:
                    joined_from = ", ".join(collected_from_items)
                    new_lines.append(f"{indent}from {mod_name} import {joined_from}")
                    i = j
                    continue

        new_lines.append(line)
        i += 1

    return "\n".join(new_lines)
    
def inline_single_statement_blocks(code: str) -> str:
    """
    Concatena blocos de instrução única diretamente após ':' na mesma linha.
    Exemplo:
        if not path.exists():
            return None
        --> if not path.exists(): return None
    """
    lines = code.splitlines()
    if len(lines) < 2:
        return code

    def get_indent(line: str) -> int:
        return len(line) - len(line.lstrip())

    def has_balanced_delimiters(line: str) -> bool:
        parens = line.count('(') - line.count(')')
        brackets = line.count('[') - line.count(']')
        braces = line.count('{') - line.count('}')
        single_quotes = line.count("'") % 2
        double_quotes = line.count('"') % 2
        return parens == 0 and brackets == 0 and braces == 0 and single_quotes == 0 and double_quotes == 0

    BLOCK_KEYWORDS = (
        'if ', 'elif ', 'else:', 'while ', 'for ', 'with ',
        'try:', 'except', 'finally:', 'def ', 'class '
    )

    COMPOUND_START = (
        'if ', 'elif ', 'else:', 'while ', 'for ', 'with ',
        'try:', 'except', 'finally:', 'def ', 'class ', '@'
    )

    new_lines = []
    i = 0
    n = len(lines)

    while i < n:
        curr = lines[i]
        stripped_curr = curr.strip()

        # Checa se a linha atual termina com ':' e é um cabeçalho de bloco válido
        is_block_header = (
            stripped_curr.endswith(':') and
            any(stripped_curr.startswith(kw) for kw in BLOCK_KEYWORDS) and
            '#' not in curr  # Evita que comentários engulam a instrução inlined
        )

        if is_block_header and i + 1 < n:
            # Localiza a próxima linha com conteúdo
            next_idx = i + 1
            while next_idx < n and not lines[next_idx].strip():
                next_idx += 1

            if next_idx < n:
                nxt = lines[next_idx]
                stripped_nxt = nxt.strip()
                indent_curr = get_indent(curr)
                indent_nxt = get_indent(nxt)

                # O corpo deve estar indentado em relação ao cabeçalho
                if indent_nxt > indent_curr:
                    # O corpo deve ser uma instrução simples (não outro bloco)
                    is_simple_stmt = (
                        not stripped_nxt.endswith(':') and
                        not any(stripped_nxt.startswith(kw) for kw in COMPOUND_START) and
                        has_balanced_delimiters(stripped_nxt)
                    )

                    if is_simple_stmt:
                        # Checa se após esta linha o bloco desindenta (garante que é corpo ÚNICO)
                        after_idx = next_idx + 1
                        while after_idx < n and not lines[after_idx].strip():
                            after_idx += 1

                        is_single_body = (
                            after_idx >= n or
                            get_indent(lines[after_idx]) <= indent_curr
                        )

                        if is_single_body:
                            # ⚡ Concatena na mesma linha após o ':'
                            inlined = f"{curr} {stripped_nxt}"
                            new_lines.append(inlined)
                            i = next_idx + 1
                            continue

        new_lines.append(curr)
        i += 1

    return '\n'.join(new_lines)

def strip_py_docstrings(text: str) -> str:
    """
    Remove cirurgicamente docstrings de módulos, classes e funções.
    Dupla camada: AST estrutural + Regex de segurança para blocos triplos.
    """
    if not text:
        return text

    # ── CAMADA 1: Remoção Estrutural via AST (preserva indentação e injeta pass se necessário)
    try:
        tree = ast.parse(text)
        lines = text.splitlines()
        spans_to_remove = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
                if not node.body:
                    continue
                first = node.body[0]
                if isinstance(first, ast.Expr):
                    val = getattr(first, 'value', None)
                    is_str = False
                    if isinstance(val, ast.Constant) and isinstance(val.value, str):
                        is_str = True
                    elif isinstance(val, ast.Str):
                        is_str = True

                    if is_str:
                        start = getattr(first, 'lineno', None)
                        end = getattr(first, 'end_lineno', start)
                        if start is not None and end is not None:
                            needs_pass = len(node.body) == 1 and not isinstance(node, ast.Module)
                            indent = lines[start - 1][:len(lines[start - 1]) - len(lines[start - 1].lstrip())]
                            spans_to_remove.append((start - 1, end, needs_pass, indent))

        if spans_to_remove:
            spans_to_remove.sort(key=lambda x: x[0], reverse=True)
            for start, end, needs_pass, indent in spans_to_remove:
                if needs_pass:
                    lines[start:end] = [f"{indent}pass"]
                else:
                    del lines[start:end]
            text = '\n'.join(lines)
    except Exception:
        pass  # Se o código estiver truncado, a Camada 2 resolve

    # ── CAMADA 2: Varredura Regex de Segurança (Garante que nenhuma aspa tripla escape)
    # Remove qualquer bloco """...""" ou '''...''' isolado
    pattern = r'(?m)^[ \t]*([ruRU]?("""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'))[ \t]*\n?'
    text = re.sub(pattern, '', text)

    return text

def clean_visual_noise(code: str) -> str:
    """
    Remove ruído visual para economia de tokens (Eixo A).
    - Remove separadores repetitivos (===, ---, ***, ###)
    - Remove comentários vazios (#, //, --)
    - Colapsa múltiplas linhas em branco em uma única.
    """
    if not code:
        return code
    
    lines = code.splitlines()
    cleaned = []
    blank_count = 0
    
    for line in lines:
        stripped = line.strip()
        
        # 1. Remove comentários vazios
        if stripped in ('#', '//', '/*', '*/', '--'):
            continue
            
        # 2. Remove separadores visuais repetitivos (linhas compostas apenas por =, -, *, #)
        if re.match(r'^[=\-\*#]{3,}$', stripped):
            continue
            
        # 3. Controla linhas em branco (máximo 1 consecutiva)
        if not stripped:
            blank_count += 1
            if blank_count <= 1:
                cleaned.append("")
            continue
            
        blank_count = 0
        cleaned.append(line) # Preserva a indentação original
        
    return "\n".join(cleaned)

def _strip_py_comments(lines: List[str]) -> List[str]:
    """Remove apenas comentários Python reais (tokenize.COMMENT), preservando '#' em strings/regexes."""
    import io
    import tokenize

    if not lines:
        return lines

    source = "\n".join(lines)
    comments_by_line: Dict[int, List[int]] = {}
    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            if tok.type == tokenize.COMMENT:
                srow, scol = tok.start
                comments_by_line.setdefault(srow, []).append(scol)
    except (tokenize.TokenError, IndentationError):
        return [l for l in lines if not l.lstrip().startswith('#')]

    cleaned = []
    for idx, line in enumerate(lines, start=1):
        cols = comments_by_line.get(idx)
        if cols:
            cleaned.append(line[:min(cols)].rstrip())
        else:
            cleaned.append(line)
    return cleaned

def minify_code(code: str, filename: str, no_comments: bool, no_spaces: bool, 
                no_docstrings: bool = False, compact_blocks: bool = False, 
                compact_imports: bool = False, clean_noise: bool = False) -> str:
    """
    Pipeline de Minificação PASC-11 (Token Saver).
    Suporta Python, C/C++, JS/TS, HTML, CSS e Assembly (.s).
    """
    import re

    # 0. CAMADA DE REMOÇÃO DE DOCSTRINGS (-nd)
    if no_docstrings:
        if filename.endswith('.py'):
            body = _strip_py_comments(body)
        elif filename.endswith(('.c', '.cpp', '.h', '.hpp')):
            code = re.sub(r'/\*\*[\s\S]*?\*/', '', code)
        elif filename.endswith('.lua'):
            code = re.sub(r'--\[\[[\s\S]*?\]\]', '', code)

    # 0.4. CAMADA DE CONCATENAÇÃO DE IMPORTS (-ci)
    if compact_imports and filename.endswith('.py'):
        code = compact_python_imports(code)

    # 0.5. CAMADA DE CONCATENAÇÃO DE BLOCOS ÚNICOS APÓS ':' (-cb)
    if compact_blocks and filename.endswith('.py'):
        code = inline_single_statement_blocks(code)

    # 0.6. CAMADA DE LIMPEZA DE RUÍDO VISUAL (-cn)
    if clean_noise:
        code = clean_visual_noise(code)
        
    lines = code.splitlines()
    if not lines: 
        return code

    # Preserva Shebang ou encoding da primeira linha se existir
    if lines and lines[0].startswith(("#!", "# -*-")):
        header = [lines[0]]
        body = lines[1:]
    else:
        header = []
        body = lines

    # 1. CAMADA DE REMOÇÃO DE COMENTÁRIOS (-nc)
    if no_comments:
        if filename.endswith('.py'):
            body = _strip_py_comments(body)
        elif filename.endswith('.lua'):
            temp_body = '\n'.join(body)
            temp_body = re.sub(r'--\[(=*)\[.*?\]\1\]', '', temp_body, flags=re.DOTALL)
            temp_body = re.sub(r'--.*$', '', temp_body, flags=re.MULTILINE)
            body = temp_body.splitlines()
        elif filename.endswith(('.c', '.cpp', '.h', '.hpp', '.js', '.ts', '.jsx', '.tsx')):
            body = [re.sub(r'//.*$', '', line) for line in body]
            temp_body = '\n'.join(body)
            temp_body = re.sub(r'/\*.*?\*/', '', temp_body, flags=re.DOTALL)
            body = temp_body.splitlines()
        elif filename.endswith(('.html', '.css')):
            temp_body = '\n'.join(body)
            temp_body = re.sub(r'<!--.*?-->', '', temp_body, flags=re.DOTALL)
            temp_body = re.sub(r'/\*.*?\*/', '', temp_body, flags=re.DOTALL)
            body = temp_body.splitlines()
        elif filename.endswith('.s'):
            body = [re.sub(r';.*$', '', line) for line in body]

    # 2. CAMADA DE REMOÇÃO DE ESPAÇOS (-ns)
    if no_spaces:
        body = [l for l in body if l.strip()]
    else:
        body = [l.rstrip() for l in body]

    result = '\n'.join(header + body)

    # v6.3 — GUARD: se o input era não-vazio mas o output ficou vazio,
    # a minificação corrompeu. Retorna o input original (fail-safe).
    if code and not result.strip():
        return code

    return result

def get_ignore_spec(root: str, extra_patterns: list = None):
    """ Carrega especificações de ignorar do intelligence.toml ou defaults. """
    import toml
    import pathspec
    patterns = [
        '.git/', '__pycache__/', 'venv/', '.venv/',
        '*.pyc', '.vscode/', '.idea/', 'dist/', 'build/',
        '*.bak', 'recovery_zone/', 'chief_dossier.json',
        'node_modules/', 'doxoade.egg-info/'
    ]

    # 1. Carrega intelligence.toml (se existir)
    intel_path = os.path.join(root, "intelligence.toml")
    if os.path.exists(intel_path):
        try:
            config = toml.load(intel_path)
            intel_patterns = config.get("ignore", [])
            if intel_patterns:
                patterns.extend(intel_patterns)
        except Exception as e:
            _print_forensic("load_intelligence_toml", e)

    # 2. Carrega [tool.doxoade].ignore do pyproject.toml
    pyproject_path = os.path.join(root, "pyproject.toml")
    if os.path.exists(pyproject_path):
        try:
            import tomllib
            with open(pyproject_path, "rb") as f:
                data = tomllib.load(f)
        except ImportError:
            try:
                data = toml.load(pyproject_path)
            except Exception:
                data = {}
        except Exception:
            data = {}
        if data:
            pyproject_patterns = (
                (data.get("tool", {}) or {})
                .get("doxoade", {})
                .get("ignore", [])
            )
            if pyproject_patterns:
                patterns.extend(pyproject_patterns)

    if extra_patterns:
        patterns.extend(extra_patterns)
    return pathspec.PathSpec.from_lines('gitwildmatch', patterns)

class VariableOptimizer(ast.NodeVisitor):
    """Sonda de variáveis candidatas a renomeação (ProDeNov §1.2.1)."""
    
    # Whitelist Hardcoded (D11)
    _PRESERVED_NAMES = {
        'i', 'j', 'k', 'x', 'y', 'z', '_',
        'self', 'cls', 'args', 'kwargs', 'ctx',
        '__all__', '__name__', '__file__', '__doc__', '__init__',
        'os', 'sys', 'ast', 'json', 're', 'time', 'pathlib', 'click', 'rich',
        'Path', 'Console', 'NodeVisitor', 'FunctionDef', 'ClassDef',
        'VALID_EXTS', 'IO_KEYWORDS', 'IO_MODULES', 'CORE_ROOT',
    }
    
    TYPE_PREFIX = {
        'str': 's', 'int': 'n', 'float': 'n', 'list': 'lst',
        'dict': 'd', 'bool': 'b', 'function': 'fn', 'None': 'v',
    }
    
    KEY_MINIFY_MAP = {
        'file': 'f', 'function': 'fn', 'line': 'ln', 'original': 'orig',
        'suggested': 'sug', 'type': 't', 'candidates': 'cands', 'total': 'tot',
        'error': 'err', 'source': 'src', 'path': 'p', 'name': 'n', 'value': 'v',
        'key': 'k', 'data': 'd', 'result': 'res', 'status': 'st', 'complexity': 'cmp',
        'god_assignment': 'god', 'debt_tags': 'debt', 'mpot_violations': 'mpot',
        'prodenov_violations': 'pdv', 'graph_neighbors': 'gn', 'source_minified': 'src_min',
    }

    # Dicionário de abreviações semânticas
    SEMANTIC_ABBREVIATIONS = {
        'active': 'act', 'argument': 'arg', 'average': 'avg', 'begin': 'bgn',
        'boolean': 'bol', 'branch': 'brn', 'buffer': 'buf', 'callback': 'cbk',
        'commit': 'cmt', 'component': 'cmp', 'config': 'cfg', 'conflict': 'cfl',
        'connection': 'conn', 'constant': 'cst', 'controller': 'ctl', 'count': 'cnt',
        'current': 'cur', 'database': 'db', 'destination': 'dst', 'disabled': 'dsb',
        'dynamic': 'dyn', 'element': 'elm', 'enabled': 'enb', 'end': 'end', 'error': 'err',
        'failure': 'fail', 'finish': 'fin', 'first': 'fst', 'function': 'fn',
        'global': 'glb', 'handler': 'hnd', 'height': 'hgt', 'hidden': 'hdn',
        'inactive': 'ina', 'index': 'idx', 'info': 'inf', 'input': 'inp', 'integer': 'int',
        'iterator': 'itr', 'last': 'lst', 'length': 'len', 'local': 'lcl', 'manager': 'mgr',
        'maximum': 'max', 'merge': 'mrg', 'message': 'msg', 'minimum': 'min', 'next': 'nxt',
        'number': 'num', 'output': 'out', 'parameter': 'prm', 'patch': 'ptch',
        'previous': 'prv', 'private': 'prv', 'public': 'pub', 'query': 'qry', 'queue': 'que',
        'release': 'rel', 'request': 'req', 'response': 'rsp', 'result': 'res',
        'revision': 'rev', 'service': 'svc', 'source': 'src', 'stack': 'stk', 'start': 'stt',
        'state': 'ste', 'static': 'sta', 'status': 'sts', 'string': 'str', 'success': 'suc',
        'target': 'tgt', 'temp': 'tmp', 'total': 'tot', 'transaction': 'txn', 'user': 'usr',
        'variable': 'var', 'version': 'ver', 'visible': 'vis', 'warning': 'wrn',
        'width': 'wid',
    }

    _TYPE_PATTERN_ABBREVS = {'dat', 'dic', 'lst', 'arr', 'obj', 'var', 'str', 'num', 'bol'}
    
    def __init__(self, source_code: str, filename: str, toml_preserves: list = None, semantic: bool = False):
        self.source = source_code
        self.filename = filename
        self.candidates = []
        self.global_vars = set()
        self.semantic = semantic  # 🆕 EIXO B
        
        self.preserved = set(self._PRESERVED_NAMES)
        if toml_preserves:
            self.preserved.update(toml_preserves)
        
        try:
            self.tree = ast.parse(source_code)
            self._collect_globals()
            self.visit(self.tree)
        except SyntaxError:
            self.tree = None

    _NOISE_SUFFIXES = frozenset({
        # containers / type-hints que NÃO agregam semântica ao nome:
        'data', 'dict', 'list', 'obj', 'arr', 'items',
        'values', 'entries', 'elements', 'tuple', 'set', 'map',
        # plurais "vazios":
        'info',  # se você já tem 'information' → 'inf', senão remova
    })

    def _suggest_semantic(self, name: str) -> str | None:
        # 1) match direto (ex.: nomes que já estão no dicionário como um todo)
        if name in self.SEMANTIC_ABBREVIATIONS:
            return self.SEMANTIC_ABBREVIATIONS[name]

        tokens = name.split('_')

        # 2) separa tokens "conteúdo" de tokens "ruído" (dropáveis)
        noise = getattr(self, '_NOISE_SUFFIXES', set())  # ver Patch 1.C
        kept = [t for t in tokens if t and t not in noise]

        # 3) se nenhum token "conteúdo" sobrar, cai no clássico (v0)
        if not kept:
            return None

        # 4) TODOS os tokens "conteúdo" precisam ter abreviação —
        #    se algum não tiver, não compõe (evita `err` órfão)
        if not all(t in self.SEMANTIC_ABBREVIATIONS for t in kept):
            return None

        candidate = '_'.join(self.SEMANTIC_ABBREVIATIONS[t] for t in kept)

        # 5) filtro no-op: só aceita se economizar bytes
        if len(candidate) >= len(name):
            return None

        return candidate

    def _collect_globals(self):
        """Coleta nomes de módulo (imports, defs, classes, assigns) como contrato."""
        if not self.tree: return
        for node in ast.iter_child_nodes(self.tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    for n in ast.walk(t):
                        if isinstance(n, ast.Name):
                            self.global_vars.add(n.id)
            elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
                if isinstance(node.target, ast.Name):
                    self.global_vars.add(node.target.id)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                for a in node.names:
                    self.global_vars.add(a.asname or a.name.split('.')[0])
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.global_vars.add(node.name)
        
        # 🆕 Coleta variáveis nonlocal e global
        for node in ast.walk(self.tree):
            if isinstance(node, (ast.Global, ast.Nonlocal)):
                for name in node.names:
                    self.global_vars.add(name)

    def _infer_type(self, node) -> str:
        if isinstance(node, ast.Constant):
            v = node.value
            if isinstance(v, bool): return 'bool'
            if isinstance(v, str): return 'str'
            if isinstance(v, int): return 'int'
            if isinstance(v, float): return 'float'
        if isinstance(node, ast.List): return 'list'
        if isinstance(node, ast.Dict): return 'dict'
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in ('str', 'int', 'float', 'list', 'dict', 'bool'):
                return node.func.id
        return 'None'

    def _generate_short_name(self, var_name: str, var_type: str, counter: dict) -> str:
        prefix = self.TYPE_PREFIX.get(var_type, 'v')
        idx = counter.get(prefix, 0)
        counter[prefix] = idx + 1
        return f"{prefix}{idx}"

    # def _generate_semantic_name(self, var_name: str, var_type: str, used_names: set) -> str:
    #     """
    #     Gera nome curto (3 letras) baseado em padrões semânticos.
    #     Se não houver padrão, usa truncamento inteligente.
    #     """
    #     lower_name = var_name.lower()
        
    #     # 1. Verifica se contém algum padrão conhecido
    #     for pattern, abbrev in self.SEMANTIC_ABBREVIATIONS.items():
    #         if pattern in lower_name:
    #             if abbrev not in used_names:
    #                 return abbrev
    #             # Se já usado, tenta com sufixo numérico
    #             for i in range(1, 100):
    #                 alt = f"{abbrev}{i}"
    #                 if alt not in used_names:
    #                     return alt
        
    #     # 2. Fallback: truncamento inteligente (primeiras 3 letras)
    #     clean = re.sub(r'^(get_|set_|is_|has_|to_|from_)', '', lower_name)
    #     base = clean[:3] if len(clean) >= 3 else clean
        
    #     if not base.isidentifier():
    #         base = 'var'
        
    #     if base not in used_names:
    #         return base
        
    #     for i in range(1, 100):
    #         alt = f"{base}{i}"
    #         if alt not in used_names:
    #             return alt
        
    #     return 'v0'

    def _own_scope(self, node):
        """Percorre o corpo sem entrar em escopos aninhados (Correção B7)."""
        stack = list(node.body)
        while stack:
            cur = stack.pop()
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            yield cur
            stack.extend(ast.iter_child_nodes(cur))

    def visit_FunctionDef(self, node):
        a = node.args
        params = {x.arg for x in a.args + a.kwonlyargs + a.posonlyargs}
        if a.vararg: params.add(a.vararg.arg)
        if a.kwarg: params.add(a.kwarg.arg)

        counter, seen = {}, {}
        for child in self._own_scope(node):
            if not isinstance(child, ast.Assign):
                continue
            for target in child.targets:
                if not isinstance(target, ast.Name):
                    continue
                name = target.id
                if (name in self.preserved or name in params or 
                    name in self.global_vars or name in seen):
                    continue
                
                vtype = self._infer_type(child.value)
                # 🆕 EIXO B: modo semântico vs modo compacto
                if self.semantic:
                    suggested = self._suggest_semantic(name)
                    if suggested is None:
                        # Sem composição válida em modo semântico: NÃO renomeia.
                        # (o fallback clássico `v0`/`n0` perde a semântica inteira)
                        continue
                    used = set(seen.values()) | self.global_vars | self.preserved
                    # Desambiguação: usr, usr1, usr2...
                    short = suggested
                    if short in used:
                        for _i in range(1, 100):
                            alt = f"{suggested}{_i}"
                            if alt not in used:
                                short = alt
                                break
                else:
                    short = self._generate_short_name(name, vtype, counter)

                # 🆕 GUARD (Eixo B): só emite candidato se houver economia real.
                if len(short) >= len(name):
                    continue

                seen[name] = short
                self.candidates.append({
                    'file': self.filename, 'function': node.name,
                    'line': child.lineno, 'original': name,
                    'suggested': short, 'type': vtype,
                })
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    def get_report(self) -> dict:
        return {
            'file': self.filename,
            'candidates': self.candidates,
            'total': len(self.candidates),
        }

# 🆕 Função de Minificação de Chaves (D9 — 9.c)
def minify_dict_keys(obj, key_map: dict, active: bool = True):
    """Minifica chaves de dicionário recursivamente se ativo."""
    if not active: return obj
    if isinstance(obj, dict):
        return {key_map.get(k, k): minify_dict_keys(v, key_map, active) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [minify_dict_keys(item, key_map, active) for item in obj]
    return obj

def apply_variable_renaming(source_code: str, mapping: dict) -> str:
    """
    Renomeia apenas variáveis locais seguras por escopo de função (AST + bytes UTF-8).
    Preserva atributos (.attr), kwargs (fn(k=v)), defs/classes, closures e renomeia dentro de f-strings.
    """
    if not mapping or not source_code:
        return source_code

    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return source_code

    module_globals = set()
    for node in ast.iter_child_nodes(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                for n in ast.walk(t):
                    if isinstance(n, ast.Name):
                        module_globals.add(n.id)
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
            if isinstance(node.target, ast.Name):
                module_globals.add(node.target.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                module_globals.add(a.asname or a.name.split('.')[0])
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            module_globals.add(node.name)

    def _walk_target(target_node, dest_set):
        if isinstance(target_node, ast.Name):
            dest_set.add(target_node.id)
        elif isinstance(target_node, (ast.Tuple, ast.List)):
            for elt in target_node.elts:
                _walk_target(elt, dest_set)
        elif isinstance(target_node, ast.Starred):
            _walk_target(target_node.value, dest_set)

    def _collect_local_scope_info(fn_node):
        params = {
            arg.arg for arg in (
                fn_node.args.args + fn_node.args.kwonlyargs + fn_node.args.posonlyargs
            )
        }
        if fn_node.args.vararg:
            params.add(fn_node.args.vararg.arg)
        if fn_node.args.kwarg:
            params.add(fn_node.args.kwarg.arg)

        local_bound = set()
        excluded = set(params) | module_globals
        all_used_names = set(params)
        name_nodes_by_id: Dict[str, List[ast.Name]] = {}
        nested_roots = []

        stack = list(fn_node.body)
        while stack:
            cur = stack.pop()
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    excluded.add(cur.name)
                    all_used_names.add(cur.name)
                nested_roots.append(cur)
                continue

            if isinstance(cur, (ast.Global, ast.Nonlocal)):
                excluded.update(cur.names)
                all_used_names.update(cur.names)
            elif isinstance(cur, (ast.Import, ast.ImportFrom)):
                for a in cur.names:
                    alias_name = a.asname or a.name.split('.')[0]
                    excluded.add(alias_name)
                    all_used_names.add(alias_name)
            elif isinstance(cur, ast.ExceptHandler) and cur.name:
                excluded.add(cur.name)
                all_used_names.add(cur.name)
            elif isinstance(cur, ast.Assign):
                for t in cur.targets:
                    _walk_target(t, local_bound)
            elif isinstance(cur, ast.AnnAssign):
                _walk_target(cur.target, local_bound)
            elif isinstance(cur, ast.NamedExpr):
                _walk_target(cur.target, local_bound)
            elif isinstance(cur, (ast.For, ast.AsyncFor)):
                _walk_target(cur.target, local_bound)
            elif isinstance(cur, (ast.With, ast.AsyncWith)):
                for item in cur.items:
                    if item.optional_vars is not None:
                        _walk_target(item.optional_vars, local_bound)
            elif isinstance(cur, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                for gen in cur.generators:
                    _walk_target(gen.target, excluded)
            elif isinstance(cur, ast.Name):
                all_used_names.add(cur.id)
                name_nodes_by_id.setdefault(cur.id, []).append(cur)

            stack.extend(ast.iter_child_nodes(cur))

        for nroot in nested_roots:
            for sub in ast.walk(nroot):
                if isinstance(sub, ast.Name):
                    excluded.add(sub.id)
                    all_used_names.add(sub.id)
                elif isinstance(sub, ast.arg):
                    all_used_names.add(sub.arg)

        return local_bound, excluded, all_used_names, name_nodes_by_id

    lines_bytes = [line.encode('utf-8') for line in source_code.splitlines(keepends=True)]
    edits = []

    for fn_node in ast.walk(tree):
        if not isinstance(fn_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        local_bound, excluded, all_used_names, name_nodes_by_id = _collect_local_scope_info(fn_node)
        used_targets = set(all_used_names) | module_globals

        for orig, sug in mapping.items():
            if orig not in local_bound or orig in excluded:
                continue
            if not sug or sug == orig or sug in used_targets:
                continue

            nodes = name_nodes_by_id.get(orig, [])
            if not nodes:
                continue

            orig_bytes = orig.encode('utf-8')
            sug_bytes = sug.encode('utf-8')
            pending = []
            all_valid = True
            for n in nodes:
                end_col = getattr(n, 'end_col_offset', None)
                if end_col is None or n.lineno != getattr(n, 'end_lineno', n.lineno):
                    all_valid = False
                    break
                line_idx = n.lineno - 1
                if line_idx < 0 or line_idx >= len(lines_bytes):
                    all_valid = False
                    break
                if lines_bytes[line_idx][n.col_offset:end_col] != orig_bytes:
                    all_valid = False
                    break
                pending.append((n.lineno, n.col_offset, end_col, sug_bytes))

            if all_valid:
                edits.extend(pending)
                used_targets.add(sug)

    if not edits:
        return source_code

    edits.sort(key=lambda e: (e[0], e[1]), reverse=True)
    for lineno, col_start, col_end, repl in edits:
        line_idx = lineno - 1
        lb = lines_bytes[line_idx]
        lines_bytes[line_idx] = lb[:col_start] + repl + lb[col_end:]

    return b"".join(lines_bytes).decode('utf-8')

class ChiefInsightVisitor(ast.NodeVisitor):
    def __init__(self, no_docstrings: bool = False):
        self.no_docstrings = no_docstrings
        self.stats = {
            "classes":      [], "functions": [], 
            "imports":      {"stdlib": [], "external": []},
            "complexities": [], "mpot_4_violations": 0, "docstrings": {}
        }
    def _detect_io_calls(self, node: ast.AST) -> List[str]:
        """Rastreia chamadas de IO dentro da função (PASC 8.2)."""
        io_found = set()
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                # Detecta chamadas diretas (ex: print())
                if isinstance(child.func, ast.Name) and child.func.id in IO_KEYWORDS:
                    io_found.add(child.func.id)
                # Detecta chamadas de módulo (ex: os.path.join())
                elif isinstance(child.func, ast.Attribute):
                    if isinstance(child.func.value, ast.Name) and child.func.value.id in IO_MODULES:
                        io_found.add(f"{child.func.value.id}.{child.func.attr}")
        return list(io_found)
    def _analyze_func(self, node):
        line_count = (node.end_lineno - node.lineno) if node.end_lineno else 0
        if line_count > 60: self.stats["mpot_4_violations"] += 1
        
        complexity = 1 + sum(1 for child in ast.walk(node) if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler, ast.With)))
        self.stats["complexities"].append(complexity)
        
        self.stats["functions"].append({
            "name":      node.name, 
            "lines":     line_count, 
            "complexity":complexity, 
            "args":      len(node.args.args),
            "io_flow":   self._detect_io_calls(node) # Novo: Rastreio de Fluxo
        })
    def visit_FunctionDef(self, node):
        if not self.no_docstrings:
            doc = ast.get_docstring(node) or ""
            if doc:
                self.stats["docstrings"][node.name] = doc
        self._analyze_func(node)
        self.generic_visit(node)
        self.generic_visit(node)
    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self._analyze_func(node)
        self.generic_visit(node)
    # REINTEGRANDO LOGICA RESGATADA DO DOSSIER (22/01)
    def visit_ClassDef(self, node):
        methods = [n.name for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        self.stats['classes'].append({'name': node.name, 'methods_count': len(methods)})
        self.generic_visit(node)
    def visit_Import(self, node):
        for alias in node.names:
            self._sort_import(alias.name)
    def visit_ImportFrom(self, node):
        if node.module:
            self._sort_import(node.module)
    def _sort_import(self, name):
        """Separa stdlib de externos (PASC 6.1)."""
        root_mod = name.split('.')[0]
        if root_mod in sys.builtin_module_names or root_mod in ['os', 'sys', 'ast', 'json', 're', 'time']:
            self.stats["imports"]["stdlib"].append(name)
        else:
            self.stats["imports"]["external"].append(name)
def analyze_document(file_path: str, ext: str) -> Dict[str, Any]:
    """Extrai dados ricos de documentação (PASC 3.2 / 8.3)."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            if ext == '.json':
                data = json.loads(content)
                # Retorna chaves principais para não sobrecarregar se for gigante
                return {"doc_type": "structured_data", "keys": list(data.keys())[:20], "raw": data if len(content) < 5000 else "truncated"}
            elif ext == '.md':
                headers = re.findall(r'^#+\s+(.*)', content, re.MULTILINE)
                return {"doc_type": "markdown", "headers": headers[:10], "brief": content[:500]}
    except Exception as e:
        from traceback import print_tb as exc_trace
        _, exc_obj, exc_tb = sys.exc_info()
        print(f"\033[31m ■ Exception type: {e} . . .  ■ Exception value: {'\n  >>>   '.join(str(exc_obj).split('\''))}\n")
        exc_trace(exc_tb)
        return {"error": str(e)}
    return {}
def find_debt_tags(content: str) -> List[Dict[str, Any]]:
    debt = []
    patterns = r'#\s*(TODO|FIXME|BUG|HACK|ADTI)\b[:\s]*(.*)'
    for i, line in enumerate(content.splitlines(), 1):
        m = re.search(patterns, line, re.IGNORECASE)
        if m: debt.append({"line": i, "tag": m.group(1).upper(), "msg": m.group(2).strip()})
    return debt
def _print_forensic(func_name: str, e: Exception):
    import os as _dox_os
    _, _, exc_tb = sys.exc_info()
    f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1] if exc_tb else "unknown"
    line_n = exc_tb.tb_lineno if exc_tb else 0
    print(f"\033[1;34m\n[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: {func_name}\033[0m")
    print(f"\033[31m    ■ Type: {type(e).__name__} | Value: {e}\033[0m")
    
def get_god_glossary():
    """Retorna o glossário de arquétipos de engenharia (God Assignment)."""
    return {
        "Zeus": "⚡ Kernel / Orquestrador / Root. Controla permissões e roteamento (CLI, __main__).",
        "Hera": "🦚 Consistência / Contratos / Estado. Mantém a integridade de dados inter-sistemas.",
        "Poseidon": "🌊 Streams / I/O / Caos controlável. Lida com I/O de arquivos e redes.",
        "Hades": "💀 Persistência / Arquivamento. Armazena histórico e logs profundos (banco de dados, cache).",
        "Atena": "🦉 Estratégia / Arquitetura. Define design patterns e lógica de análise profunda.",
        "Ares": "⚔️ Força Bruta / Hack. Ofensiva, scripts rígidos e de execução agressiva (segurança, check).",
        "Apolo": "☀️ Ordem / Código Limpo. Responsável por UI/UX clara no terminal (display, telemetry).",
        "Ártemis": "🏹 Ferramentas Autônomas. Espírito original do Doxoade, independência e precisão.",
        "Hefesto": "🔨 Construção / Engenharia. Build systems, compilação C/Cython (Vulcan).",
        "Hermes": "🪽 Comunicação. APIs, bridges inter-sistemas (integração, middlewares).",
        "Dionísio": "🍷 Caos Criativo. Prototipagem, laboratórios de experimentação, documentação.",
        "Rá": "☀️ Loop Principal. Fonte de energia, clock do sistema.",
        "Osíris": "🌱 Persistência e Renascimento. Snapshots e recovery.",
        "Ísis": "✨ Integração. Magia de juntar partes quebradas (Middlewares).",
        "Hórus": "🦅 Observabilidade. O olho que tudo vê (Telemetria, Chronos).",
        "Ma'at": "⚖️ Ordem e Invariantes. O que nunca pode quebrar (Asserções, auditoria).",
        "Anúbis": "🐺 Validação e Auditoria. O juiz que decide o que passa ou morre (check, security).",
        "Thoth": "📖 Linguagem e Lógica. AST Parsers, Inteligência Simbólica.",
        "Set": "🏜️ Entropia. Falhas esperadas, inputs maliciosos. O sistema maduro espera por Set.",
        "Vulcan": "🔥 Metalurgia Nativa. Compilação C/Cython de alta performance."
    }
    
class SemanticAnalyzer:
    """Extrai a estrutura lógica para tokens de IA (OSL 4 / PASC 8.10)."""
    def __init__(self, code, no_docstrings: bool = False):
        self.code = code
        self.no_docstrings = no_docstrings
        try:
            self.tree = ast.parse(code)
        except Exception:
            self.tree = None
            import sys as _dox_sys, os as _dox_os
            exc_obj, exc_tb = _dox_sys.exc_info() #exc_type
            f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_n = exc_tb.tb_lineno
            print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: __init__\033[0m")
            print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
            self.tree = None

    def get_map(self):
        if not self.tree: return {"role": "CORRUPT_SOURCE"}
        
        # Identifica o papel do arquivo (God Assignment)
        imports = [n.names[0].name for n in ast.walk(self.tree) if isinstance(n, ast.Import)]
        
        return {
            "role":             self._infer_role(imports),
            "classes":          [n.name for n in ast.walk(self.tree) if isinstance(n, ast.ClassDef)],
            "exported_symbols": [n.name for n in ast.walk(self.tree) if isinstance(n, ast.FunctionDef) if not n.name.startswith('_')],
            "complexity_index":  len([n for n in ast.walk(self.tree) if isinstance(n, (ast.If, ast.For, ast.While))])
        }

    def _infer_role(self, imports):
        if 'click'   in imports: return "ZEUS_CLI"
        if 'socket'  in imports  or 'requests' in imports: return "POSEIDON_NET"
        if 'sqlite3' in imports: return "HADES_DB"
        return "GENERIC_LOGIC"

    def get_summary(self):
        """Retorna um mapa simplificado da 'alma' do arquivo."""
        if not self.tree: 
            return {"status": "corrupt", "classes": [], "functions": [], "complexity": 0}
        
        funcs = []
        for n in ast.walk(self.tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if self.no_docstrings:
                    doc_preview = ""
                else:
                    doc = ast.get_docstring(n)
                    doc_preview = doc.split('\n')[0] if doc else ""
                funcs.append({
                    "name": n.name,
                    "docstring": doc_preview
                })
                
        return {
            "status": "stable",
            "classes":    [n.name for n in ast.walk(self.tree) if isinstance(n, ast.ClassDef)],
            "functions":  funcs,
            "complexity":  len([n for n in ast.walk(self.tree) if isinstance(n, (ast.If, ast.For, ast.While))])
        }

    # def get_docstrings(self):
    #     """Mapeia docstrings a símbolos para entendimento contextual."""
    #     docs = {}
    #     if not self.tree or self.no_docstrings: 
    #         return docs
    #     for node in ast.walk(self.tree):
    #         if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)):
    #             doc = ast.get_docstring(node)
    #             if doc:
    #                 name = getattr(node, 'name', 'module_root')
    #                 docs[name] = {"intent": doc.split('\n')[0], "full_doc": doc}
    #     return docs

    def get_docstrings(self):
        if self.no_docstrings:
            return {}
        docs = {}
        blocks = re.findall(r'/\*\*?(.*?)\*/', self.code, re.DOTALL)
        if blocks:
            docs["c_cpp_comments"] = {"intent": "Extracted block comments", "full_doc": "\n".join(blocks[:3])}
        return docs

class NexusThothMapper:
    """Mapeia a topologia do código para o panteão Doxoade (AI-Ready)."""
    GOD_MAP = {
        "Zeus":    {"keywords":["cli",   "main",        "orchestrator"],"imports":["click", "getopt.h", "argparse.hpp"]},
        "Poseidon":{"keywords":["stream","socket",      "io", "flow"  ],"imports":["asyncio","socket", "sys/socket.h", "curl/curl.h", "arpa/inet.h"]},
        "Hades":   {"keywords":["db",    "storage",     "cache"       ],"imports":["sqlite3","json", "sqlite3.h", "mysql.h", "pqxx"]},
        "Atena":   {"keywords":["logic", "architecture","nexus"       ],"imports": ["abc", "memory", "algorithm", "vector"]},
        "Anúbis":  {"keywords": ["check", "security",    "audit"       ],"imports":["hashlib", "re", "openssl/sha.h", "openssl/md5.h", "regex.h"]}
    }
    
    @classmethod
    def identify(cls, file_path, imports):
        name = file_path.lower()
        for god, criteria in cls.GOD_MAP.items():
            if any(k in name for k in criteria["keywords"]) or \
               any(imp in imports for imp in criteria["imports"]):
                return god
        return "Dionísio"


class CSemanticAnalyzer:
    def __init__(self, code, no_docstrings: bool = False):
        self.code = code
        self.no_docstrings = no_docstrings
        self.classes = []
        self.functions = []
        self.includes = []
        self.complexity = 1
        self._parse()

    def _parse(self):
        # 1. Mapeamento de Includes
        self.includes = re.findall(r'#include\s*[<"]([^>"]+)[>"]', self.code)
        
        # 2. Mapeamento de Classes e Structs
        self.classes = re.findall(r'\b(?:class|struct)\s+([a-zA-Z_][a-zA-Z0-9_]*)\b', self.code)
        
        # 3. Mapeamento de Funções (Heurística)
        # Captura: Tipo Retorno + Nome Função + (Args) + {
        func_pattern = r'\b[a-zA-Z_][a-zA-Z0-9_*:&<>\s]+\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\([^;]*\)\s*\{'
        funcs = re.findall(func_pattern, self.code)
        
        # Filtra palavras reservadas capturadas acidentalmente como funções
        reserved = {'if', 'for', 'while', 'switch', 'catch', 'return'}
        self.functions = list(set([f for f in funcs if f not in reserved]))
        
        # 4. Mapeamento de Complexidade (Ramos lógicos)
        logic_branches = re.findall(r'\b(?:if|for|while|catch|case)\b', self.code)
        self.complexity = len(logic_branches) + 1

    def get_summary(self):
        """Retorna um mapa simplificado da 'alma' do arquivo C/C++."""
        return {
            "status": "stable_c_cpp",
            "classes": self.classes,
            "functions": self.functions,
            "complexity": self.complexity
        }

    def get_docstrings(self):
        """Extração simplificada de blocos de comentários."""
        docs = {}
        blocks = re.findall(r'/\*\*?(.*?)\*/', self.code, re.DOTALL)
        if blocks:
            docs["c_cpp_comments"] = {"intent": "Extracted block comments", "full_doc": "\n".join(blocks[:3])}
        return docs
        
class _HTMLStatsParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}
        self.scripts = 0
        self.styles = 0
        self.complexity = 0
        
    def handle_starttag(self, tag, attrs):
        self.complexity += 1
        self.tags[tag] = self.tags.get(tag, 0) + 1
        if tag == 'script':
            self.scripts += 1
        elif tag == 'style':
            self.styles += 1

class HTMLSemanticAnalyzer:
    """Analisador Semântico para arquivos HTML (PASC Compliance)."""
    def __init__(self, content: str):
        self.content = content
        self.parser = _HTMLStatsParser()
        self.lines_of_code = 0
        self._parse()
        
    def _parse(self):
        try:
            self.lines_of_code = len(self.content.splitlines())
            self.parser.feed(self.content)
        except Exception as e:
            from doxoade.tools.error_info import handle_error
            handle_error(e, context="HTMLSemanticAnalyzer._parse", silent=True)
            
    def get_summary(self):
        # Seleciona as 5 tags mais usadas para compor o profile do arquivo
        top_tags = dict(sorted(self.parser.tags.items(), key=lambda item: item[1], reverse=True)[:5])
        
        return {
            "lines": self.lines_of_code,
            "complexity": self.parser.complexity,  # Complexidade baseada em volume de nós/tags
            "html_stats": {
                "unique_tags": len(self.parser.tags),
                "embedded_scripts": self.parser.scripts,
                "embedded_styles": self.parser.styles,
                "top_tags": top_tags
            }
        }

class TOMLSemanticAnalyzer:
    """Extrai a estrutura de arquivos de configuração TOML (PASC 12.1)."""
    def __init__(self, content: str):
        self.content = content
        self.sections = []
        self.keys = []
        self._parse()

    def _parse(self):
        try:
            import toml
            data = toml.loads(self.content)
            for k, v in data.items():
                if isinstance(v, dict): self.sections.append(k)
                else: self.keys.append(k)
        except Exception:
            self.sections = re.findall(r'^\s*\[([^\]]+)\]', self.content, re.MULTILINE)

    def get_summary(self):
        return {
            "status": "stable_toml",
            "classes": self.sections,      
            "functions": self.keys,        
            "complexity": len(self.sections) + len(self.keys)
        }

class MDSemanticAnalyzer:
    """Extrai a estrutura de documentação Markdown (PASC 12.2)."""
    def __init__(self, content: str):
        self.content = content
        self.headers = []
        self.code_blocks = 0
        self._parse()

    def _parse(self):
        self.headers = re.findall(r'^#+\s+(.*)', self.content, re.MULTILINE)
        self.code_blocks = len(re.findall(r'^```', self.content, re.MULTILINE)) // 2

    def get_summary(self):
        return {
            "status": "stable_md",
            "classes": [],
            "functions": self.headers[:20], 
            "complexity": len(self.headers) + self.code_blocks,
            "doc_stats": {
                "total_headers": len(self.headers),
                "embedded_code_blocks": self.code_blocks
            }
        }

class AssemblySemanticAnalyzer:
    """Extrai a estrutura de arquivos Assembly (.s) via Regex (PASC 12.3)."""
    def __init__(self, content: str):
        self.content = content
        self.labels = []     
        self.includes = []   
        self._parse()

    def _parse(self):
        self.labels = len(re.findall(r'^[a-zA-Z_\.]\w*:', clean_content, re.MULTILINE))
        self.sections = len(re.findall(r'^\s*(section|SEGMENT)\b', clean_content, re.MULTILINE | re.IGNORECASE))
        self.globals = len(re.findall(r'^\s*(global|GLOBAL|extern|EXTERN)\b', clean_content, re.MULTILINE | re.IGNORECASE))
        self.includes = re.findall(r'(?:\.include|\.import)\s+["<]([^">]+)[">]', self.content)
        
    def get_summary(self):
        branches = re.findall(r'\b(?:j[a-z]{1,3}|call|loop|jmp)\b', self.content, re.IGNORECASE)
        return {
            "status": "stable_asm",
            "classes": [],
            "functions": self.labels,
            "complexity": len(branches) + 1,
            "asm_stats": {
                "total_labels": len(self.labels),
                "branch_instructions": len(branches)
            }
        }

class JSONSemanticAnalyzer:
    """Extrai a estrutura de arquivos de dados JSON (PASC 12.4)."""
    def __init__(self, content: str):
        self.content = content
        self.keys = []
        self.type = "unknown"
        self._parse()

    def _parse(self):
        try:
            import json
            data = json.loads(self.content)
            if isinstance(data, dict):
                self.type = "object"
                self.keys = list(data.keys())[:30] # Limita para não poluir o dossiê
            elif isinstance(data, list):
                self.type = "array"
                self.keys = [f"item_{i}" for i in range(min(len(data), 5))]
        except Exception:
            self.type = "malformed"

    def get_summary(self):
        return {
            "status": "stable_json",
            "classes": [],
            "functions": self.keys,
            "complexity": len(self.keys),
            "json_stats": {"type": self.type, "top_level_keys": len(self.keys)}
        }

class TXTSemanticAnalyzer:
    """Extrai a estrutura de arquivos de texto puro (PASC 12.5)."""
    def __init__(self, content: str):
        self.content = content
        self.lines = 0
        self.words = 0
        self._parse()

    def _parse(self):
        self.lines = len(self.content.splitlines())
        self.words = len(self.content.split())

    def get_summary(self):
        return {
            "status": "stable_txt",
            "classes": [],
            "functions": [],
            "complexity": 1,
            "txt_stats": {"lines": self.lines, "words": self.words}
        }

if __name__ == "__main__":
    # ==========================================
    # AUTO-TESTE / VERIFICAÇÃO DIRETA
    # ==========================================
    print("[TESTE] Iniciando verificação de intelligence_utils...")
    
    # Teste 1: apply_variable_renaming
    print("\n[TESTE 1] apply_variable_renaming - renomeação básica")
    test_code = """
def foo():
    user_data = "test"
    config_dict = {"key": "value"}
    return user_data, config_dict
"""
    mapping = {"user_data": "s0", "config_dict": "d0"}
    result = apply_variable_renaming(test_code, mapping)
    assert "s0" in result, "user_data não foi renomeado para s0"
    assert "d0" in result, "config_dict não foi renomeado para d0"
    assert "user_data" not in result, "user_data ainda existe"
    assert "config_dict" not in result, "config_dict ainda existe"
    print("[OK] Teste 1 passou")
    
    # Teste 2: Evitar substituição parcial e múltiplas ocorrências
    print("\n[TESTE 2] apply_variable_renaming - múltiplas ocorrências")
    test_code2 = """
def test():
    data = 1
    user_data = 2
    return data, user_data
"""
    mapping2 = {"data": "v0", "user_data": "s0"}
    result2 = apply_variable_renaming(test_code2, mapping2)
    # data e user_data aparecem 2 vezes cada (atribuição e return)
    assert result2.count("v0") == 2, f"v0 deveria aparecer 2 vezes, apareceu {result2.count('v0')}"
    assert result2.count("s0") == 2, f"s0 deveria aparecer 2 vezes, apareceu {result2.count('s0')}"
    assert "data" not in result2, "data ainda existe"
    assert "user_data" not in result2, "user_data ainda existe"
    print("[OK] Teste 2 passou")
    
    # Teste 3: VariableOptimizer
    print("\n[TESTE 3] VariableOptimizer - sonda de candidatos")
    test_code3 = """
def test_func():
    my_var = 10
    another_var = "hello"
    return my_var, another_var
"""
    optimizer = VariableOptimizer(test_code3, "test.py")
    report = optimizer.get_report()
    assert report['total'] == 2, f"Esperado 2 candidatos, got {report['total']}"
    names = [c['original'] for c in report['candidates']]
    assert "my_var" in names, "my_var não foi detectado"
    assert "another_var" in names, "another_var não foi detectado"
    print("[OK] Teste 3 passou")

    # Teste 4: VariableOptimizer — Modo Semântico (EIXO B)
    print("\n[TESTE 4] VariableOptimizer - naming semântico")
    test_code4 = """
def process():
    user_data = "john"
    config_dict = {"key": 1}
    error_message = "fail"
    return user_data, config_dict, error_message
"""
    optimizer_sem = VariableOptimizer(test_code4, "test.py", semantic=True)
    report_sem = optimizer_sem.get_report()
    suggestions = {c['original']: c['suggested'] for c in report_sem['candidates']}
    
    assert suggestions.get('user_data') == 'usr', f"user_data → {suggestions.get('user_data')}, esperado 'usr'"
    assert suggestions.get('config_dict') == 'cfg', f"config_dict → {suggestions.get('config_dict')}, esperado 'cfg'"
    assert suggestions.get('error_message') == 'err_msg', f"error_message → {suggestions.get('error_message')}, esperado 'err_msg'"
    print("[OK] Teste 4 passou")

    # Teste 5: Filtro de no-op — variáveis curtas não devem gerar candidato
    print("\n[TESTE 5] VariableOptimizer - filtro de renomeações sem economia")
    test_code5 = """
def f():
    rel = 1
    nav = 2
    return rel + nav
"""
    opt5 = VariableOptimizer(test_code5, "t.py", semantic=True)
    rep5 = opt5.get_report()
    assert rep5['total'] == 0, f"Esperado 0 candidatos (no-ops filtrados), got {rep5['total']}"
    print("[OK] Teste 5 passou")

    print("\n[TESTE 4b] VariableOptimizer - composição multi-token (regressão)")
    multi_src = "\n".join([
        "def f():",
        "    user_config = 1",
        "    error_message = 2",
        "    error_handling = 3",   # DEVE cair no clássico (não compor parcial)
        "    x_data = 4",           # DEVE cair no clássico (nada a compor)
        "    total_count = 5",
        "    current_index = 6",
    ])
    opt = VariableOptimizer(multi_src, "t.py", [], semantic=True).get_report()
    suggestions = {c["original"]: c["suggested"] for c in opt["candidates"]}

    assert suggestions.get("user_config")   == "usr_cfg",  f"user_config → {suggestions.get('user_config')}"
    assert suggestions.get("error_message") == "err_msg",  f"error_message → {suggestions.get('error_message')}"
    assert suggestions.get("error_handling") is None,     f"error_handling deveria ser None (fallback clássico), veio {suggestions.get('error_handling')}"
    assert suggestions.get("x_data")        is None,      f"x_data deveria ser None, veio {suggestions.get('x_data')}"
    assert suggestions.get("total_count")   == "tot_cnt",  f"total_count → {suggestions.get('total_count')}"
    assert suggestions.get("current_index") == "cur_idx",  f"current_index → {suggestions.get('current_index')}"
    print("[OK] Teste 4b passou")

    print("\n[TESTE 6] _strip_py_comments / minify_code (-nc preserva # em strings)")
    py_with_hashes = (
        "def fx(hex_code):\n"
        "    h = hex_code.lstrip('#')  # comentario real\n"
        "    pat = r'^#.*'\n"
        "    # linha so de comentario\n"
        "    return f'{h}#L1'\n"
    )
    min_nc = minify_code(py_with_hashes, "a.py", no_comments=True, no_spaces=True)
    assert "lstrip('#')" in min_nc, f"Perdeu '#' em lstrip: {min_nc}"
    assert "r'^#.*'" in min_nc, f"Perdeu '#' em regex: {min_nc}"
    assert "f'{h}#L1'" in min_nc, f"Perdeu '#' em f-string: {min_nc}"
    assert "comentario real" not in min_nc, f"Comentario real nao removido: {min_nc}"
    compile(min_nc, "<test_nc>", "exec")
    print("[OK] Teste 6 passou")

    print("\n[TESTE 7] apply_variable_renaming (attr, f-string, kwarg, method, emoji)")
    tricky_src = (
        "class Box:\n"
        "    def count(self):\n"
        "        return self.count\n"
        "def run(total_arg):\n"
        "    queue = [1, 2]\n"
        "    total = len(queue)\n"
        "    x = queue.pop(0)\n"
        "    bar = dict(total=total)\n"
        "    msg = f'📊 {total} / {queue}'\n"
        "    return x, bar, msg\n"
    )
    tricky_map = {"queue": "que", "total": "tot", "count": "cnt"}
    renamed = apply_variable_renaming(tricky_src, tricky_map)
    assert "def count(self):" in renamed, f"Renomeou def count: {renamed}"
    assert "que = [1, 2]" in renamed and "que.pop(0)" in renamed, f"Quebrou queue.pop: {renamed}"
    assert "dict(total=tot)" in renamed, f"Quebrou kwarg total=tot: {renamed}"
    assert "f'📊 {tot} / {que}'" in renamed, f"Quebrou f-string com emoji: {renamed}"
    compile(renamed, "<test_renaming>", "exec")
    print("[OK] Teste 7 passou")
    
    print("\n[✔] Todos os testes de intelligence_utils passaram!")
