# fix_softclub_v16.py — uso: python fix_softclub_v16.py
from pathlib import Path

p = Path('doxoade/tools/benzaiten_gui/softclub/bg_image.py')
src = p.read_text(encoding='utf-8')

if 'def _logp' not in src:
    add = (
        'def _logp(msg):\n'
        '    """Progresso de degraus: sempre visível, assíncrono (não bloqueia)."""\n'
        '    _LOG_Q.append(f"[BG_IMAGE] {msg}")\n'
        '    _ensure_pump()\n'
        '\n'
    )
    # insere antes do primeiro uso público (wanted_bg_path), após _log/_ensure_pump
    anchor = 'def wanted_bg_path():'
    if anchor in src:
        src = src.replace(anchor, add + anchor, 1)
        p.write_text(src, encoding='utf-8')
        print('✔ _logp adicionado (logs de degrau ativos)')
    else:
        print('⚠ anchor wanted_bg_path não encontrado — insira _logp manualmente após _log')
else:
    print('✔ _logp já existe')