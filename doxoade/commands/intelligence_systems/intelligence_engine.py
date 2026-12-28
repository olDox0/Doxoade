# -*- coding: utf-8 -*-
# doxoade/commands/intelligence_systems/intelligence_engine.py
# [DOX-UNUSED] import re
import os
import re
import ast
from datetime import datetime

from doxoade.commands.intelligence_systems.intelligence_utils import (
    SemanticAnalyzer, CSemanticAnalyzer, HTMLSemanticAnalyzer,
    NexusThothMapper, ChiefInsightVisitor, find_debt_tags,
    TOMLSemanticAnalyzer, MDSemanticAnalyzer, AssemblySemanticAnalyzer,
    JSONSemanticAnalyzer, TXTSemanticAnalyzer # <-- ADICIONADO
)
from doxoade.commands.intelligence_systems.intelligence_css import CSSSemanticAnalyzer
from doxoade.commands.intelligence_systems.intelligence_js  import JSSemanticAnalyzer
from doxoade.commands.intelligence_systems.intelligence_lua import LuaSemanticAnalyzer
from doxoade.commands.intelligence_systems.intelligence_truncation import TruncationChecker
from doxoade.commands.intelligence_systems.intelligence_lua_truncation import analyze_lua_integrity

CRITICAL_THRESHOLD = datetime(2026, 2, 14, 21, 0, 0)
SOURCE_CHAR_LIMIT = int(os.environ.get("DOXOADE_SOURCE_LIMIT", "0"))  # 0 = ilimitado

def analyze_file_chief(file_path: str, project_root: str, docs=False, source=False, no_docstrings=False) -> dict:
    """Motor de Scan Nexus v100.1 com suporte a exclusão de docstrings (-nd)."""
    rel_path = os.path.relpath(file_path, project_root).replace('\\', '/')
    
    data = {
        "path": rel_path,
        "size": os.path.getsize(file_path),
        "god_assignment": "Unknown"
    }
    
    valid_exts = (
        '.py', '.c', '.cpp', '.h', '.hpp', '.html', '.css',
        '.js', '.jsx', '.ts', '.tsx', '.pyd', '.so', '.dll', '.exe',
        '.toml', '.md', '.s', '.asm', '.json', '.txt', '.lua'
    )
    if not file_path.endswith(valid_exts): return data
    try:
        if file_path.endswith(('.pyd', '.so', '.dll', '.exe')):
            data.update({
                "status": "native_compiled",
                "complexity": 0,
                "god_assignment": "Vulcan",
                "binary_info": {
                    "last_modified": datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat(),
                    "type": "Binary Executable/Library"
                }
            })
            return data

        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        if file_path.endswith('.lua'):
            trunc_check = analyze_lua_integrity(content)
        else:
            trunc_check = TruncationChecker.analyze(file_path, content)

        if trunc_check["status"] in ("truncated", "corrupt"):
            data.update({
                "status": trunc_check["status"],
                "complexity": 0,
                "god_assignment": "Anúbis",
                "truncation_reason": trunc_check["reason"],
                "mpot_4_violations": 0,
                "debt_tags": []
            })
            if source and content:
                data["source_minified"] = content if SOURCE_CHAR_LIMIT == 0 else content[:SOURCE_CHAR_LIMIT]
            return data            
            
        is_python = file_path.endswith('.py')
        is_html = file_path.endswith('.html')
        is_css = file_path.endswith('.css')
        is_js = file_path.endswith(('.js', '.jsx', '.ts', '.tsx'))
        is_toml = file_path.endswith('.toml')
        is_md = file_path.endswith('.md')
        is_asm = file_path.endswith(('.s', '.asm'))
        #is_asm = file_path.endswith('.s')
        is_json = file_path.endswith('.json')
        is_txt = file_path.endswith('.txt')
        is_lua = file_path.endswith('.lua')
        
        if is_python:
            # 👈 Repassa no_docstrings para o analisador e visitor
            sem = SemanticAnalyzer(content, no_docstrings=no_docstrings)
            data.update(sem.get_summary())

            visitor = ChiefInsightVisitor(no_docstrings=no_docstrings)
            if sem.tree:
                visitor.visit(sem.tree)
            all_imports = visitor.stats["imports"]["stdlib"] + visitor.stats["imports"]["external"]
            data["god_assignment"]    = NexusThothMapper.identify(rel_path, all_imports)
            data["mpot_4_violations"] = visitor.stats["mpot_4_violations"]
            data["debt_tags"]         = find_debt_tags(content)

            backups = _get_safe_backups(file_path)
            if backups:
                data["archaeology_layers"] = _perform_triple_diff(content, backups)

        elif is_lua:
            sem_lua = LuaSemanticAnalyzer(content)
            data.update(sem_lua.get_summary())
            data["god_assignment"] = NexusThothMapper.identify(rel_path, sem_lua.imports)
            data["mpot_4_violations"] = 0
            data["debt_tags"] = find_debt_tags(content)

        elif is_html:
            sem_html = HTMLSemanticAnalyzer(content)
            data.update(sem_html.get_summary())
            data["god_assignment"] = NexusThothMapper.identify(rel_path, [])
            data["mpot_4_violations"] = 0 
            data["debt_tags"]         = find_debt_tags(content)

        elif is_css:
            sem_css = CSSSemanticAnalyzer(content)
            data.update(sem_css.get_summary())
            data["god_assignment"] = NexusThothMapper.identify(rel_path, [])
            data["mpot_4_violations"] = 0 
            data["debt_tags"]         = find_debt_tags(content) 

        elif is_js:
            sem_js = JSSemanticAnalyzer(content)
            data.update(sem_js.get_summary())
            data["god_assignment"] = NexusThothMapper.identify(rel_path, sem_js.imports)
            data["mpot_4_violations"] = 0 
            data["debt_tags"]         = find_debt_tags(content)

        elif is_toml:
            sem_toml = TOMLSemanticAnalyzer(content)
            data.update(sem_toml.get_summary())
            data["god_assignment"] = "Hades"
            data["mpot_4_violations"] = 0
            data["debt_tags"] = []

        elif is_md:
            sem_md = MDSemanticAnalyzer(content)
            data.update(sem_md.get_summary())
            data["god_assignment"] = "Dionísio"
            data["mpot_4_violations"] = 0
            data["debt_tags"] = []

        elif is_asm:
            sem_asm = AssemblySemanticAnalyzer(content)
            data.update(sem_asm.get_summary())
            data["god_assignment"] = "Vulcan"
            data["mpot_4_violations"] = 0
            data["debt_tags"] = find_debt_tags(content)

        elif is_json:
            sem_json = JSONSemanticAnalyzer(content)
            data.update(sem_json.get_summary())
            data["god_assignment"] = "Hades"
            data["mpot_4_violations"] = 0
            data["debt_tags"] = []

        elif is_txt:
            sem_txt = TXTSemanticAnalyzer(content)
            data.update(sem_txt.get_summary())
            data["god_assignment"] = "Dionísio"
            data["mpot_4_violations"] = 0
            data["debt_tags"] = find_debt_tags(content)

        else: # C/C++
            # 👈 Repassa no_docstrings
            sem_c = CSemanticAnalyzer(content, no_docstrings=no_docstrings)
            data.update(sem_c.get_summary())
            data["god_assignment"] = NexusThothMapper.identify(rel_path, sem_c.includes)
            data["mpot_4_violations"] = 0
            data["debt_tags"] = find_debt_tags(content)

        if source:
            src_clean = content
            if no_docstrings:
                if is_python:
                    from doxoade.commands.intelligence_systems.intelligence_utils import strip_py_docstrings
                    src_clean = strip_py_docstrings(src_clean)
                elif file_path.endswith(('.c', '.cpp', '.h', '.hpp')):
                    src_clean = re.sub(r'/\*\*[\s\S]*?\*/', '', src_clean)
                elif file_path.endswith('.lua'):
                    src_clean = re.sub(r'--\[\[[\s\S]*?\]\]', '', src_clean)

            if SOURCE_CHAR_LIMIT > 0:
                data["source_minified"] = src_clean[:SOURCE_CHAR_LIMIT]
                if len(src_clean) > SOURCE_CHAR_LIMIT:
                    data["source_truncated_at"] = SOURCE_CHAR_LIMIT
            else:
                data["source_minified"] = src_clean
        
    except Exception as e:
        data["error"] = str(e)

    # ─── v6.4: FALLBACK DE SOURCE (usa content já em memória) ─────────────
    # Se source=True foi pedido mas o analyzer especializado não populou
    # source_minified, usa o `content` já lido (sem re-abrir arquivo).
    # Isso cobre o caso de exceção parcial no bloco `if source:`.
    if source and "source_minified" not in data:
        # `content` está no escopo local se o `with open` rodou
        _content = locals().get('content')
        if _content:
            data["source_minified"] = _content
        else:
            # Fallback derradeiro: re-abre arquivo
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as _fb:
                    _raw = _fb.read()
                if _raw:
                    data["source_minified"] = _raw
            except Exception:
                pass

    return data
    
def _get_safe_backups(file_path, count=3):
    """Localiza os backups mais recentes dentro da zona de segurança (Janela Ma'at)."""
    candidates = []
    # Busca .bak e nppBackup
    potentials = [file_path + ".bak"]
    npp_dir = os.path.join(os.path.dirname(file_path), 'nppBackup')
    if os.path.exists(npp_dir):
        base = os.path.basename(file_path)
        potentials.extend([os.path.join(npp_dir, f) for f in os.listdir(npp_dir) if f.startswith(base)])
    for p in potentials:
        if os.path.exists(p):
            mtime = datetime.fromtimestamp(os.path.getmtime(p))
            # Só aceita se for ANTES do incidente
            if mtime < CRITICAL_THRESHOLD:
                candidates.append((mtime, p))
    
    # Retorna os 'count' mais recentes da zona segura
    candidates.sort(key=lambda x: x[0], reverse=True)
    return [c[1] for c in candidates[:count]]
#    return [] # Implementação detalhada enviada no bloco anterior

def _perform_triple_diff(current_code, backup_list):
    """Compara o código atual com até 3 backups (Protocolo Osíris)."""
    diff_report =[]
    try:
        curr_tree = ast.parse(current_code)
        curr_funcs = {n.name: ast.unparse(n) for n in ast.walk(curr_tree) if isinstance(n, ast.FunctionDef)}
        for i, b_path in enumerate(backup_list):
            layer = _analyze_layer(i + 1, b_path, curr_funcs)
            if layer:
                diff_report.append(layer)
    except (SyntaxError, IndentationError):
        pass # Ignora silenciosamente arquivos mal formados
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context="intelligence_engine._perform_triple_diff", silent=True)
    return diff_report

def _analyze_layer(level, b_path, curr_funcs):
    """Analisa uma única camada de backup contra o código atual."""
    try:
        with open(b_path, 'r', encoding='utf-8', errors='ignore') as f:
            b_code = f.read()
        
        b_tree = ast.parse(b_code)
        b_funcs = {n.name: ast.unparse(n) for n in ast.walk(b_tree) if isinstance(n, ast.FunctionDef)}
        
        mtime = os.path.getmtime(b_path)
        report = {
            "layer": level,
            "date": datetime.fromtimestamp(mtime).isoformat(),
            "lost_logic":[]
        }
        # Detecta o que foi removido (Logic Loss)
        for name, code in b_funcs.items():
            if name not in curr_funcs and not name.startswith('_'):
                report["lost_logic"].append({"function": name, "raw_code": code})
        
        return report if report["lost_logic"] else None
        
    except (SyntaxError, IndentationError):
        # Normal para backups parciais do Notepad++ (código quebrado durante digitação)
        return None
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context="intelligence_engine._analyze_layer", silent=True)
        return None

def _run_self_tests():
    import tempfile
    from pathlib import Path

    print("[TESTE] Iniciando verificação de intelligence_engine...")

    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)

        # 1. Python estável + strip de docstring + TODO tag
        py_ok = root / "sample.py"
        py_ok.write_text(
            'def greet(name):\n'
            '    """Docstring."""\n'
            '    # TODO: validar vazio\n'
            '    if not name:\n'
            '        return "anon"\n'
            '    return name\n',
            encoding="utf-8",
        )
        res_py = analyze_file_chief(str(py_ok), tmpdir, source=True, no_docstrings=True)
        assert res_py.get("status") == "stable", f"Esperado stable, veio {res_py}"
        assert "error" not in res_py, f"Erro inesperado: {res_py.get('error')}"
        assert res_py.get("complexity", 0) >= 1
        assert len(res_py.get("debt_tags", [])) == 1, "Deveria detectar 1 debt tag (TODO)"
        assert '"""Docstring."""' not in res_py.get("source_minified", ""), "Docstring deveria ter sido removida"
        print("[OK] Teste 1 (Python + no_docstrings + debt_tags) passou")

        # 2. Python truncado -> Anúbis
        py_bad = root / "broken.py"
        py_bad.write_text("def broken(\n", encoding="utf-8")
        res_bad = analyze_file_chief(str(py_bad), tmpdir, source=True)
        assert res_bad.get("status") == "truncated", f"Esperado truncated, veio {res_bad}"
        assert res_bad.get("god_assignment") == "Anúbis"
        print("[OK] Teste 2 (Python truncado) passou")

        # 3. C/C++ com no_docstrings=True (valida import re)
        c_file = root / "mod.c"
        c_file.write_text(
            "/** doc */\nint add_one(int x) {\n    if (x > 0) { return x + 1; }\n    return 0;\n}\n",
            encoding="utf-8",
        )
        res_c = analyze_file_chief(str(c_file), tmpdir, source=True, no_docstrings=True)
        assert "error" not in res_c, f"Erro C (import re?): {res_c.get('error')}"
        assert res_c.get("status") == "stable_c_cpp"
        assert "/** doc */" not in res_c.get("source_minified", "")
        print("[OK] Teste 3 (C + no_docstrings) passou")

        # 4. Lua com no_docstrings=True (valida import re + integridade)
        lua_file = root / "script.lua"
        lua_file.write_text(
            "--[[ comentario longo ]]\nlocal function ping()\n    if true then return 1 end\nend\n",
            encoding="utf-8",
        )
        res_lua = analyze_file_chief(str(lua_file), tmpdir, source=True, no_docstrings=True)
        assert "error" not in res_lua, f"Erro Lua: {res_lua.get('error')}"
        assert "lua_stats" in res_lua
        assert "--[[" not in res_lua.get("source_minified", "")
        print("[OK] Teste 4 (Lua + no_docstrings) passou")

        # 5. Binário (.dll) -> Vulcan
        dll_file = root / "native.dll"
        dll_file.write_bytes(b"MZ\x00\x00")
        res_dll = analyze_file_chief(str(dll_file), tmpdir)
        assert res_dll.get("status") == "native_compiled"
        assert res_dll.get("god_assignment") == "Vulcan"
        print("[OK] Teste 5 (binário Vulcan) passou")

        # 6. Triple diff arqueológico
        bak_file = root / "old.py.bak"
        bak_file.write_text("def legacy_fn():\n    return 42\n", encoding="utf-8")
        diff_res = _perform_triple_diff("def current_fn():\n    return 1\n", [str(bak_file)])
        assert len(diff_res) == 1 and diff_res[0]["lost_logic"][0]["function"] == "legacy_fn"
        print("[OK] Teste 6 (_perform_triple_diff) passou")

    print("\n[✔] Todos os testes de intelligence_engine passaram!")


if __name__ == "__main__":
    _run_self_tests()
