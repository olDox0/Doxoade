# fix_dib.py — remove o fóssil soft_create_dib do dxgui_win.c
import pathlib

p = pathlib.Path(r'doxoade\tools\benzaiten_gui\native\dxgui_win.c')
src = p.read_text(encoding='utf-8')

start = src.find('static bool soft_create_dib')
end   = src.find('static LRESULT CALLBACK SoftWndProc')

if start != -1 and end != -1 and start < end:
    src = src[:start] + src[end:]
    p.write_text(src, encoding='utf-8')
    print('✔ soft_create_dib removido (design StretchDIBits ativo).')
else:
    print('⚠ soft_create_dib não encontrado — nada a fazer.')