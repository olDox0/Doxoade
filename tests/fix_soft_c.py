# fix_soft_c.py  —  v2: regex robusto para blindar o dxgui_win.c
import re
import pathlib

p = pathlib.Path(r'doxoade\tools\benzaiten_gui\native\dxgui_win.c')
src = p.read_text(encoding='utf-8')
changed = 0

# 1) Insere g_dib_w/g_dib_h após g_dib_bmp (se ausentes)
if 'g_dib_w' not in src:
    pattern = r'(static\s+HBITMAP\s+g_dib_bmp\s*=\s*nullptr\s*;)'
    repl = r'\1\nstatic int   g_dib_w = 0, g_dib_h = 0;'
    new, n = re.subn(pattern, repl, src, count=1)
    if n:
        src = new; changed += 1
        print('  + g_dib_w / g_dib_h inseridos após g_dib_bmp')
    else:
        print('  ! NÃO ENCONTREI g_dib_bmp — inserção manual necessária')

# 2) Garante forward declarations antes de SoftWndProc
if 'static bool soft_ensure_dib(int w, int h);' not in src:
    pattern = r'(static\s+LRESULT\s+CALLBACK\s+SoftWndProc)'
    repl = ('static bool soft_ensure_dib(int w, int h);\n'
            'static void soft_restretch(void);\n\n'
            r'\1')
    new, n = re.subn(pattern, repl, src, count=1)
    if n:
        src = new; changed += 1
        print('  + forward declarations de soft_ensure_dib / soft_restretch')

# 3) WM_PAINT: blita o DIB no tamanho REAL dele (cliente)
if 'BitBlt(dc, 0, 0, g_src_w, g_src_h' in src:
    new, n = re.subn(r'BitBlt\(dc,\s*0,\s*0,\s*g_src_w,\s*g_src_h',
                     'BitBlt(dc, 0, 0, g_dib_w, g_dib_h', src)
    if n:
        src = new; changed += 1
        print(f'  + BitBlt corrigido para g_dib_w/g_dib_h ({n} ocorrência(s))')

# 4) Remove o case morto duplicado de F1/F4/F5 fora do switch interno
dead_block = re.compile(
    r'\}\s*\n\s*case\s+VK_F1:\s*case\s+VK_F4:\s*case\s+VK_F5:\s*\n'
    r'\s*if\s*\(g_key_cb\)\s*g_key_cb\(\(int\)wp,\s*""\);\s*\n'
    r'\s*return\s+0;\s*\n(\s*return\s+0;)',
    re.MULTILINE)
new, n = dead_block.subn('}\n\\1', src)
if n:
    src = new; changed += 1
    print(f'  + case morto de VK_F1/F4/F5 removido ({n} ocorrência(s))')

p.write_text(src, encoding='utf-8')
if changed:
    print(f'\n✔ {changed} correção(ões) aplicadas em dxgui_win.c')
else:
    print('\n⚠ nenhuma mudança — arquivo já estava consistente ou regex não bateu')