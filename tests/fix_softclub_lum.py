# fix_softclub_lum.py — uso: python fix_softclub_lum.py
import ast, re
from pathlib import Path

BGI = Path('doxoade/tools/benzaiten_gui/softclub/bg_image.py')
src = BGI.read_text(encoding='utf-8')

NEW_LUT = '''def _lut_for(variant):
    """Banda de LUMINÂNCIA p/ legibilidade, blend parcial (preserva profundidade).
    Aplicada por razão (escala dos canais) -> hue intacto, sem cast amarelado."""
    lut = bytearray(256)
    for L in range(256):
        t = L / 255.0
        s = t * t * (3.0 - 2.0 * t)
        if variant == 'night':
            band = 10 + (118 - 10) * s          # fundo escuro p/ tinta clara
            v = L + (band - L) * 0.85
        else:
            band = 128 + (246 - 128) * s        # fundo claro p/ tinta escura
            v = L + (band - L) * 0.65
        lut[L] = 0 if v < 0 else (255 if v > 255 else int(v))
    return bytes(lut)
'''

NEW_BIL = '''def _bilinear_bgra(tw, th, small, W, H, lut):
    tw = max(2, tw); th = max(2, th)
    out = bytearray(W * H * 4)
    for y in range(H):
        gy = (y + 0.5) * th / H - 0.5
        y0 = int(gy)
        if y0 < 0:
            y0, fy = 0, 0.0
        elif y0 > th - 2:
            y0, fy = th - 2, 1.0
        else:
            fy = gy - y0
        r0, r1 = y0 * tw * 3, (y0 + 1) * tw * 3
        o = y * W * 4
        for x in range(W):
            gx = (x + 0.5) * tw / W - 0.5
            x0 = int(gx)
            if x0 < 0:
                x0, fx = 0, 0.0
            elif x0 > tw - 2:
                x0, fx = tw - 2, 1.0
            else:
                fx = gx - x0
            i00 = r0 + x0 * 3
            i01 = r1 + x0 * 3
            cr = cg = cb = 0
            for k in range(3):
                a = small[i00 + k]; b = small[i00 + 3 + k]
                c = small[i01 + k]; d = small[i01 + 3 + k]
                top = a + (b - a) * fx
                bot = c + (d - c) * fx
                v = int(top + (bot - top) * fy)
                if k == 0:
                    cr = v
                elif k == 1:
                    cg = v
                else:
                    cb = v
            # banda só na luminância; canais escalam pela razão (hue preservado)
            L = (cr * 299 + cg * 587 + cb * 114) // 1000
            L2 = lut[L if 0 <= L <= 255 else (0 if L < 0 else 255)]
            if L > 4:
                f = L2 / L
                cr = min(255, int(cr * f))
                cg = min(255, int(cg * f))
                cb = min(255, int(cb * f))
            else:
                cr = cg = cb = L2
            out[o] = cb; out[o + 1] = cg; out[o + 2] = cr
            out[o + 3] = 255
            o += 4
    return bytes(out)
'''

src, n1 = re.subn(r'def _lut_for\(variant\):.*?return bytes\(lut\)\n',
                  NEW_LUT, src, count=1, flags=re.S)
src, n2 = re.subn(r'def _bilinear_bgra\(tw, th, small, W, H, lut\):.*?return bytes\(out\)\n',
                  NEW_BIL, src, count=1, flags=re.S)
n3 = src.count('_v2.raw')
src = src.replace('_v2.raw', '_v3.raw')   # invalida caches full antigos
BGI.write_text(src, encoding='utf-8')
print(f'✔ lut luminância: {n1} | ✔ bilinear por razão: {n2} | ✔ cache v3: {n3} locais')
ast.parse(src)
print('✔ sintaxe OK: bg_image.py')