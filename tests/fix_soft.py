# fix_soft.py — python fix_soft.py
import pathlib

p = pathlib.Path('doxoade/tools/benzaiten_gui/native/dxgui_win.c')
src = p.read_text(encoding='utf-8')

MARKER = '// ─── SOFT MODE (mode 2)'
ANCHOR = 'DX_EXPORT void* dxgui_create_window'

if src.count(MARKER) != 1:
    raise SystemExit(f'⚠ Esperava 1 bloco SOFT, achei {src.count(MARKER)} — resolva duplicatas manualmente.')

i_m = src.find(MARKER)
i_a = src.find(ANCHOR)
if i_a == -1:
    raise SystemExit(' Anchor dxgui_create_window não encontrado.')

if i_m < i_a:
    print('✔ Bloco SOFT já está antes de dxgui_create_window — nada a fazer.')
else:
    block = src[i_m:]                      # do marcador até o EOF
    head  = src[:i_m]
    # cura o typedef se veio sem os asteriscos
    block = block.replace(
        'typedef void (dxgui_key_cb)(int vk, const char utf8_text);',
        'typedef void (*dxgui_key_cb)(int vk, const char* utf8_text);')
    j = head.find(ANCHOR)
    p.write_text(head[:j] + block + '\n' + head[j:], encoding='utf-8')
    print('✔ Bloco SOFT movido para ANTES de dxgui_create_window.')