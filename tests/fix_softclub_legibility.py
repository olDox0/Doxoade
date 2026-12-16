# fix_softclub_legibility.py — uso: python fix_softclub_legibility.py
import ast, re
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
BGI, PAL = SC / 'bg_image.py', SC / 'palette.py'
rep = []

# ── 1. bg_image: LUT de banda (contraste p/ legibilidade) ──
bgi = BGI.read_text(encoding='utf-8')
NEW_LUT = '''def _lut_for(variant):
    """Banda de luminância p/ legibilidade (smoothstep preserva o hue):
    day = fundo claro p/ tinta escura | night = fundo escuro p/ tinta clara.
    Mata os pontos estourados/pretos que engolem o texto."""
    lo, hi = (16, 108) if variant == 'night' else (148, 236)
    lut = bytearray(256)
    for c in range(256):
        t = c / 255.0
        t = t * t * (3.0 - 2.0 * t)
        lut[c] = int(lo + (hi - lo) * t)
    return bytes(lut)
'''
bgi, n = re.subn(r'def _lut_for\(variant\):.*?return bytes\(lut\)\n',
                 NEW_LUT, bgi, count=1, flags=re.S)
rep.append('✔ bg_image: LUT de banda' if n else '⚠ bg_image: _lut_for não casou')
if '_v2.raw' not in bgi:
    k = bgi.count('_{bw}x{bh}_{variant}.raw')
    bgi = bgi.replace('_{bw}x{bh}_{variant}.raw', '_{bw}x{bh}_{variant}_v2.raw')
    rep.append(f'✔ bg_image: cache full versionado ({k} locais; olds órfãos)')
BGI.write_text(bgi, encoding='utf-8')

# ── 2. palette: _sat + tintas mais fortes/saturadas ──
pal = PAL.read_text(encoding='utf-8')
ANCH = 'def _lighten(c, t): return _lerp(c, _LIGHT, t)'
SAT = ('''def _sat(c, t):
    """Empurra p/ longe do cinza: cor + saturada/+ forte sem estourar."""
    m = (c[0] + c[1] + c[2]) / 3.0
    return tuple(max(0, min(255, int(m + (ch - m) * (1.0 + t)))) for ch in c)''')
if 'def _sat' not in pal and ANCH in pal:
    pal = pal.replace(ANCH, ANCH + '\n' + SAT, 1)
    rep.append('✔ palette: _sat')
OLD_N = ("        ink       = _lerp(vib, _LIGHT, 0.72)\n"
         "        ink_muted = _lerp(vib, _LIGHT, 0.52)\n"
         "        accent    = _lerp(vib, _LIGHT, 0.35)\n"
         "        accent2   = _lerp(d2,  _LIGHT, 0.50)\n")
NEW_N = ("        ink       = _sat(_lerp(vib, _LIGHT, 0.66), 0.45)\n"
         "        ink_muted = _sat(_lerp(vib, _LIGHT, 0.50), 0.35)\n"
         "        accent    = _sat(_lerp(vib, _LIGHT, 0.30), 0.50)\n"
         "        accent2   = _sat(_lerp(d2,  _LIGHT, 0.45), 0.40)\n")
if OLD_N in pal:
    pal = pal.replace(OLD_N, NEW_N, 1); rep.append('✔ palette: night forte')
OLD_D = ("    ink       = _lerp(vib, _DARK, 0.80)\n"
         "    ink_muted = _lerp(vib, _DARK, 0.62)\n"
         "    accent    = _lerp(vib, _DARK, 0.50)\n"
         "    accent2   = _lerp(d2,  _DARK, 0.55)\n")
NEW_D = ("    ink       = _sat(_lerp(vib, _DARK, 0.72), 0.45)\n"
         "    ink_muted = _sat(_lerp(vib, _DARK, 0.58), 0.35)\n"
         "    accent    = _sat(_lerp(vib, _DARK, 0.45), 0.50)\n"
         "    accent2   = _sat(_lerp(d2,  _DARK, 0.50), 0.40)\n")
if OLD_D in pal:
    pal = pal.replace(OLD_D, NEW_D, 1); rep.append('✔ palette: day forte')
PAL.write_text(pal, encoding='utf-8')

for f in (BGI, PAL):
    ast.parse(f.read_text(encoding='utf-8'))
    rep.append(f'✔ sintaxe OK: {f.name}')
print('\n'.join(rep))