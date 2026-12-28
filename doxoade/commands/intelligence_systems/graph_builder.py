# -*- coding: utf-8 -*-
# doxoade/commands/intelligence_systems/graph_builder.py
"""
Motor de Grafo de Dependências para o Intelligence (PASC 13.0).
Rastreia imports (AST) e referências textuais (comportamento Nexus Search).
"""
import os
import ast
from pathlib import Path  # ← ADICIONAR ESTA LINHA

from doxoade.dnm import DNM
from doxoade.tools.hermes_systems.blacklist import is_blacklisted


def get_module_path(file_path, project_root):
    """Converte caminho físico (abs ou rel) em caminho de módulo Python."""
    # Normaliza para relativo
    if os.path.isabs(file_path):
        rel = os.path.relpath(file_path, project_root)
    else:
        rel = file_path
    rel = rel.replace(os.sep, '/').replace('\\', '/')
    if rel.endswith('.py'):
        rel = rel[:-3]
    if rel.endswith('/__init__'):
        rel = rel[:-9]
    return rel.replace('/', '.')


def extract_imports(file_path):
    """Extrai imports via AST. Retorna set de strings de módulo."""
    imports = set()
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.add(node.module)
    except Exception:
        pass
    return imports


def build_project_graph(project_root, ignore_spec):
    """
    Constrói o mapa de módulos e dependências AST do projeto.
    Retorna:
        module_to_file: {modulo_str: caminho_relativo}
        file_deps:      {caminho_relativo: set(modulos_importados)}
        module_dependents: {modulo_str: set(caminhos_relativos_que_importam)}
    """
    module_to_file = {}
    file_to_module = {}
    file_deps = {}
    module_dependents = {}

    nav = DNM(project_root)
    all_files = nav.scan(extensions=[
        '.py', '.c', '.cpp', '.h', '.html', '.js', '.ts',
        '.md', '.txt', '.toml', '.json', '.css', '.lua' ])

    # 1. Mapeia arquivos para módulos
    for f_abs in all_files:
        rel_path = os.path.relpath(f_abs, project_root).replace('\\', '/')
        if ignore_spec.match_file(rel_path):
            continue
        mod_path = get_module_path(f_abs, project_root)
        module_to_file[mod_path] = rel_path
        file_to_module[rel_path] = mod_path

    # 2. Mapeia quem importa quem
    for rel_path, mod_path in file_to_module.items():
        f_abs = os.path.join(project_root, rel_path)
        imports = extract_imports(f_abs)
        file_deps[rel_path] = imports
        for imp in imports:
            if imp not in module_dependents:
                module_dependents[imp] = set()
            module_dependents[imp].add(rel_path)

    return module_to_file, file_deps, module_dependents


def build_text_index(project_root, ignore_spec, target_terms):
    """
    Cria um índice reverso de texto para achar dependências 'ocultas'
    (ex: referências em .txt, .md, .json, ou imports dinâmicos).
    Simula o comportamento do `doxoade search`.
    """
    index = {term: set() for term in target_terms}
    if not target_terms:
        return index
    
    nav = DNM(project_root)
    all_files = nav.scan(extensions=[
        '.py', '.c', '.cpp', '.h', '.html', '.js', '.ts',
        '.md', '.txt', '.toml', '.json', '.css', '.lua'  # <--- ADICIONE '.lua' AQUI
    ])
    
    project_root_path = Path(project_root).resolve()
    
    for f_abs in all_files:
        f_rel = os.path.relpath(f_abs, project_root).replace('\\', '/')
        
        # 1. Respeita gitignore
        if ignore_spec.match_file(f_rel):
            continue
        
        # 2. NOVO: Respeita blacklist do Hermes
        try:
            # Converte path para module name
            f_path = Path(f_abs)
            if f_path.suffix == '.py':
                module_name = str(f_path.relative_to(project_root_path).with_suffix('')).replace(os.sep, '.')
                if is_blacklisted(module_name, project_root_path):
                    continue
            
            # 3. NOVO: Bloqueia binários nativos mesmo com extensão .py
            if f_path.suffix.lower() in {'.pyd', '.so', '.dll', '.exe', '.o'}:
                continue
                
        except (ValueError, AttributeError):
            pass
        
        try:
            with open(f_abs, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                for term in target_terms:
                    if term in content:
                        index[term].add(f_rel)
        except Exception:
            pass
    
    return index


def resolve_import(imp, module_to_file):
    """Tenta resolver uma string de import para um arquivo físico (rel)."""
    # Match exato
    if imp in module_to_file:
        return module_to_file[imp]
    # Match parcial: doxoade.commands.intelligence -> doxoade/commands/intelligence.py
    # Tenta como pacote (__init__.py)
    pkg_key = imp
    if pkg_key in module_to_file:
        return module_to_file[pkg_key]
    # Fallback: prefixo
    for mod, f in module_to_file.items():
        if mod == imp or mod.startswith(imp + '.'):
            return f
    return None


def build_module_map(project_root, ignore_spec):
    """Mapa módulo->arquivo LEVE: só varre paths, não lê conteúdo nem faz ast.parse."""
    module_to_file = {}
    nav = DNM(project_root)
    for f_abs in nav.scan(extensions=['.py']):
        rel_path = os.path.relpath(f_abs, project_root).replace('\\', '/')
        if ignore_spec.match_file(rel_path):
            continue
        module_to_file[get_module_path(f_abs, project_root)] = rel_path
    return module_to_file


def get_graph_neighbors(initial_files_abs, project_root, ignore_spec, depth):
    """
    BFS de dependências apenas por IMPORTS DE SAÍDA (AST).
    - Sem Text Search (elimina varredura do projeto inteiro).
    - Sem dependências reversas (quem importa).
    - Só faz ast.parse dos arquivos da fronteira, não do projeto todo.
    """
    if depth <= 0:
        return {}, []

    initial_files_rel = set()
    for f in initial_files_abs:
        initial_files_rel.add(os.path.relpath(f, project_root).replace('\\', '/'))

    module_to_file = build_module_map(project_root, ignore_spec)

    visited = set(initial_files_rel)
    current_level = set(initial_files_rel)
    edges = {f: set() for f in initial_files_rel}

    for _ in range(depth):
        next_level = set()
        for curr in current_level:
            edges.setdefault(curr, set())
            curr_abs = os.path.join(project_root, curr)
            for imp in extract_imports(curr_abs):          # só imports de saída
                target = resolve_import(imp, module_to_file)
                if target and target != curr and target not in visited:
                    if not ignore_spec.match_file(target):
                        edges[curr].add(target)
                        next_level.add(target)
                        visited.add(target)
        current_level = next_level
        if not current_level:
            break

    edges_abs = {}
    for k, v in edges.items():
        if v:
            edges_abs[os.path.join(project_root, k)] = sorted(
                os.path.join(project_root, x) for x in v
            )

    new_files_abs = sorted(
        os.path.join(project_root, x) for x in (visited - initial_files_rel)
    )
    return edges_abs, new_files_abs
def _run_self_tests():
    import tempfile
    import pathspec

    print("[TESTE] Iniciando verificação de graph_builder...")

    assert get_module_path("doxoade/cli.py", ".") == "doxoade.cli"
    assert get_module_path("pkg/__init__.py", ".") == "pkg"
    assert resolve_import("pkg.sub", {"pkg.sub": "pkg/sub.py"}) == "pkg/sub.py"
    print("[OK] Teste 1 (get_module_path / resolve_import) passou")

    with tempfile.TemporaryDirectory() as tmpdir:
        pkg = Path(tmpdir) / "pkg"
        ign = Path(tmpdir) / "ignored"
        pkg.mkdir()
        ign.mkdir()

        a_py = pkg / "a.py"
        b_py = pkg / "b.py"
        c_py = pkg / "c.py"
        s_py = ign / "secret.py"

        a_py.write_text("import pkg.b\nimport os\n", encoding="utf-8")
        b_py.write_text("from pkg.c import helper\n", encoding="utf-8")
        c_py.write_text("def helper():\n    return 1\n", encoding="utf-8")
        s_py.write_text("x = 1\n", encoding="utf-8")

        assert extract_imports(str(a_py)) == {"pkg.b", "os"}

        spec = pathspec.PathSpec.from_lines("gitwildmatch", ["ignored/"])

        edges_d1, new_d1 = get_graph_neighbors([str(a_py)], tmpdir, spec, depth=1)
        assert [Path(p).name for p in new_d1] == ["b.py"], f"Depth 1 inesperado: {new_d1}"
        assert len(edges_d1) == 1

        edges_d2, new_d2 = get_graph_neighbors([str(a_py)], tmpdir, spec, depth=2)
        assert sorted(Path(p).name for p in new_d2) == ["b.py", "c.py"], f"Depth 2 inesperado: {new_d2}"
        print("[OK] Teste 2 (extract_imports / get_graph_neighbors depth=1,2) passou")

    print("\n[✔] Todos os testes de graph_builder passaram!")


if __name__ == "__main__":
    _run_self_tests()
