# fix_softclub_fase1e_indent.py — uso: python fix_softclub_fase1e_indent.py
import ast, re
from pathlib import Path

APP = Path('doxoade/tools/benzaiten_gui/softclub/notes_app.py')
src = APP.read_text(encoding='utf-8')

# Procura o bloco quebrado do drop wrapper
broken = re.compile(
    r"(?P<I>[ \t]*)if hasattr\(r, 'on_drop'\):\n"
    r"[ \t]*_orig_drop = handle_drop\n"
    r"[ \t]*def handle_drop\(path\):\n"
    r"[ \t]*_orig_drop\(path\)\n"
    r"[ \t]*_pf\['bg_path'\] = bg_image\.wanted_bg_path\(\)\n"
    r"[ \t]*_save_prefs_now\(\)\n"
    r"r\.on_drop\(handle_drop\)\n",
    re.MULTILINE
)

FIXED = '''{I}if hasattr(r, 'on_drop'):
{I}    _orig_drop = handle_drop
{I}
{I}    def _drop_wrapper(path):
{I}        _orig_drop(path)
{I}        _pf['bg_path'] = bg_image.wanted_bg_path()
{I}        _save_prefs_now()
{I}
{I}    r.on_drop(_drop_wrapper)
'''

src, n = broken.subn(lambda m: FIXED.format(I=m.group('I')), src, count=1)

if n:
    APP.write_text(src, encoding='utf-8')
    print(f'✔ drop wrapper re-indentado (1 substituição)')
    try:
        ast.parse(src)
        print('✔ sintaxe OK (ast.parse)')
    except SyntaxError as e:
        print(f'❌ SyntaxError linha {e.lineno}: {e.msg}')
else:
    # Tenta padrão alternativo (indentação ligeiramente diferente)
    alt = re.compile(
        r"(?P<I>[ \t]*)if hasattr\(r, 'on_drop'\):\n"
        r"[ \t]*_orig_drop = handle_drop\n"
        r" def handle_drop\(path\):\n"
        r"     _orig_drop\(path\)\n"
        r"     _pf\['bg_path'\] = bg_image\.wanted_bg_path\(\)\n"
        r"     _save_prefs_now\(\)\n"
        r"r\.on_drop\(handle_drop\)\n",
        re.MULTILINE
    )
    src, n = alt.subn(lambda m: FIXED.format(I=m.group('I')), src, count=1)
    if n:
        APP.write_text(src, encoding='utf-8')
        print(f'✔ drop wrapper re-indentado (padrão alternativo)')
        ast.parse(src)
        print('✔ sintaxe OK (ast.parse)')
    else:
        print('⚠ padrão não encontrado — verifique manualmente')
        print('  Busque por: "if hasattr(r, \'on_drop\'):"')
        print('  O bloco deve ficar assim (8 espaços base):')
        print('''
        if hasattr(r, 'on_drop'):
            _orig_drop = handle_drop

            def _drop_wrapper(path):
                _orig_drop(path)
                _pf['bg_path'] = bg_image.wanted_bg_path()
                _save_prefs_now()

            r.on_drop(_drop_wrapper)
''')