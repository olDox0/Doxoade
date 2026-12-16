#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verifica py_compile em todos os blocos .py do dossiê Markdown.
Não executa o código — só valida SINTXE.

Uso:
    python tests/verify_dossier_pycompile.py out.md
    python tests/verify_dossier_pycompile.py out.md -v
    python tests/verify_dossier_pycompile.py out.md --json

Exit:
    0 → todos os arquivos .py compilam
    1 → pelo menos um falhou
    2 → erro de uso (arquivo inexistente, sem blocos, etc)
"""
import sys
import os
import re
import json
import py_compile
import tempfile
from pathlib import Path


# Header do _save_md_report: ### ⚡ [God] `path/to/file.py`
HEADER_RE = re.compile(r'^###\s+[^\[]+\[\w+\]\s+`([^`]+)`\s*$')


def extract_python_blocks(md_path: str):
    """Retorna [{path, source, start_line}, ...] — fence-aware."""
    text = Path(md_path).read_text(encoding='utf-8', errors='replace')
    lines = text.splitlines()

    blocks = []
    current_path = None
    i = 0
    while i < len(lines):
        line = lines[i]

        m = HEADER_RE.match(line)
        if m:
            current_path = m.group(1)

        # Abertura de fence: ``` ou ```python ou ```py ou ```` (3+)
        fm = re.match(r'^(`{3,})([a-zA-Z0-9_+-]*)\s*$', line)
        if fm:
            fence = fm.group(1)
            lang = fm.group(2).lower()
            start_line = i + 1

            # Consome até o fence de fechamento EXATO (mesmo comprimento)
            j = i + 1
            body = []
            while j < len(lines):
                if lines[j].startswith(fence) and lines[j].strip() == fence:
                    break
                body.append(lines[j])
                j += 1

            if (lang in ('python', 'py', '')
                    and current_path
                    and current_path.endswith('.py')):
                blocks.append({
                    'path': current_path,
                    'source': '\n'.join(body),
                    'start_line': start_line,
                })
            i = j

        i += 1
    return blocks


def _compile_source(source: str) -> tuple[bool, str | None]:
    """Retorna (ok, error_str). Não polui __pycache__ (cfile em temp)."""
    tmp_src = tmp_cfile = None
    try:
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.py', delete=False, encoding='utf-8'
        ) as f:
            f.write(source)
            tmp_src = f.name
        tmp_cfile = tempfile.mktemp(suffix='.pyc')
        py_compile.compile(tmp_src, cfile=tmp_cfile, doraise=True)
        return True, None
    except py_compile.PyCompileError as e:
        return False, str(e)
    except Exception as e:
        return False, f'{type(e).__name__}: {e}'
    finally:
        for p in (tmp_src, tmp_cfile):
            if p:
                try: os.unlink(p)
                except OSError: pass


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 2

    md_path = sys.argv[1]
    verbose = ('-v' in sys.argv) or ('--verbose' in sys.argv)
    as_json = '--json' in sys.argv

    if not Path(md_path).is_file():
        print(f"ERRO: arquivo não existe: {md_path}")
        return 2

    blocks = extract_python_blocks(md_path)
    if not blocks:
        print(f"Nenhum bloco .py encontrado em {md_path}")
        return 2

    results = []
    for b in blocks:
        ok, err = _compile_source(b['source'])
        results.append({
            'path': b['path'],
            'status': 'OK' if ok else 'FAIL',
            'error': err,
            'lines': len(b['source'].splitlines()),
        })

    ok_list = [r for r in results if r['status'] == 'OK']
    fail_list = [r for r in results if r['status'] == 'FAIL']

    if as_json:
        print(json.dumps({
            'dossier': md_path,
            'total': len(results),
            'ok': len(ok_list),
            'fail': len(fail_list),
            'results': results,
        }, indent=2, ensure_ascii=False))
    else:
        print(f"📄 {md_path}")
        print(f"🔬 Verificação py_compile: {len(ok_list)}/{len(results)} OK\n")
        if fail_list:
            print(f"❌ {len(fail_list)} arquivo(s) NÃO compilam:\n")
            for r in fail_list:
                print(f"  ● {r['path']}  ({r['lines']} linhas)")
                for line in (r['error'] or '').splitlines():
                    print(f"      {line}")
                print()
        if verbose and ok_list:
            print(f"✅ OK ({len(ok_list)}):")
            for r in ok_list:
                print(f"  ● {r['path']}  ({r['lines']} linhas)")

    return 0 if not fail_list else 1


if __name__ == '__main__':
    sys.exit(main())
