# fix_softclub_v17.py — uso: python fix_softclub_v17.py
import ast
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
BGI = SC / 'bg_image.py'
EI = SC / 'editor_input.py'
NA = SC / 'notes_app.py'

# 1. bg_image.py: adicionar _RECOLOR_CACHE no escopo do módulo (corrige o NameError da thread)
src_bgi = BGI.read_text(encoding='utf-8')
if '_RECOLOR_CACHE = {}' not in src_bgi:
    src_bgi = src_bgi.replace('_FULL_CACHE = {}', '_FULL_CACHE = {}\n_RECOLOR_CACHE = {}', 1)
    BGI.write_text(src_bgi, encoding='utf-8')
    print('✔ bg_image.py: _RECOLOR_CACHE declarado (corrige crash do staircase)')

# 2. editor_input.py: remover 'import os' (apontado pelo auditor)
src_ei = EI.read_text(encoding='utf-8')
if 'import os\n' in src_ei:
    src_ei = src_ei.replace('import os\n', '', 1)
    EI.write_text(src_ei, encoding='utf-8')
    print('✔ editor_input.py: import os (não utilizado) removido')

# 3. notes_app.py: remover variáveis 'th' e 'photo' não utilizadas
src_na = NA.read_text(encoding='utf-8')
old_block = """                pal = bg_image.get_image_palette()
                if pal:
                    th = photo_theme_for(state['theme'], pal)
                    photo = True"""
new_block = """                pal = bg_image.get_image_palette()
                if pal:
                    _ = photo_theme_for(state['theme'], pal)  # aquece cache de temas"""
if old_block in src_na:
    src_na = src_na.replace(old_block, new_block, 1)
    NA.write_text(src_na, encoding='utf-8')
    print('✔ notes_app.py: variáveis th e photo removidas/corrigidas')

# Validação de sintaxe
for p in (BGI, EI, NA):
    try:
        ast.parse(p.read_text(encoding='utf-8'))
        print(f'✔ sintaxe OK: {p.name}')
    except SyntaxError as e:
        print(f'❌ SyntaxError em {p.name} linha {e.lineno}: {e.msg}')