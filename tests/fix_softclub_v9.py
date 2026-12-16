# fix_softclub_v9.py — uso: python fix_softclub_v9.py
import ast, re
from pathlib import Path

BGI = Path('doxoade/tools/benzaiten_gui/softclub/bg_image.py')
src = BGI.read_text(encoding='utf-8')

# ── 1. Véu frio no lugar de dessat+LUT ──
src = src.replace(
    "_DESAT_FOR = {'day': 0.55, 'night': 0.45}",
    "# Véu de vidro frio: (cor_neutra, alpha). Frio mata o cast amarelo;\n"
    "# alpha moderado = contraste na medida (não 'forte').\n"
    "_VEIL_FOR = {'day': ((226, 234, 242), 0.35), 'night': ((22, 24, 32), 0.45)}",
    1)

# ── 2. _bilinear: interpolação natural + véu (sem LUT/desat) ──
src = src.replace(
    "def _bilinear_bgra(tw, th, small, W, H, lut, desat=0.0):",
    "def _bilinear_bgra(tw, th, small, W, H, veil, alpha):", 1)
src = src.replace(
    "    tw = max(2, tw); th = max(2, th)\n"
    "    out = bytearray(W * H * 4)\n",
    "    tw = max(2, tw); th = max(2, th)\n"
    "    vr, vg, vb = veil\n"
    "    out = bytearray(W * H * 4)\n", 1)
src = src.replace(
    "            if desat > 0.0:\n"
    "                lum = (cr * 299 + cg * 587 + cb * 114) // 1000\n"
    "                cr = int(cr + (lum - cr) * desat)\n"
    "                cg = int(cg + (lum - cg) * desat)\n"
    "                cb = int(cb + (lum - cb) * desat)\n"
    "            out[o] = lut[cb if 0 <= cb <= 255 else (0 if cb < 0 else 255)]\n"
    "            out[o + 1] = lut[cg if 0 <= cg <= 255 else (0 if cg < 0 else 255)]\n"
    "            out[o + 2] = lut[cr if 0 <= cr <= 255 else (0 if cr < 0 else 255)]\n"
    "            out[o + 3] = 255\n",
    "            cr = int(cr + (vr - cr) * alpha)\n"
    "            cg = int(cg + (vg - cg) * alpha)\n"
    "            cb = int(cb + (vb - cb) * alpha)\n"
    "            out[o] = cb; out[o + 1] = cg; out[o + 2] = cr\n"
    "            out[o + 3] = 255\n", 1)

# ── 3. _kick usa véu ──
src = src.replace(
    "            lut = _lut_for(variant)\n"
    "            desat = _DESAT_FOR.get(variant, 0.0)\n"
    "            for i in range(len(smalls)):\n"
    "                k2 = (bw, bh, variant, i)\n"
    "                if k2 not in _FULL_CACHE:\n"
    "                    _FULL_CACHE[k2] = _bilinear_bgra(\n"
    "                        tw, th, smalls[i], bw, bh, lut, desat)\n",
    "            veil, alpha = _VEIL_FOR.get(variant, ((128, 128, 128), 0.30))\n"
    "            for i in range(len(smalls)):\n"
    "                k2 = (bw, bh, variant, i)\n"
    "                if k2 not in _FULL_CACHE:\n"
    "                    _FULL_CACHE[k2] = _bilinear_bgra(\n"
    "                        tw, th, smalls[i], bw, bh, veil, alpha)\n", 1)

# ── 4. Animator com cap de ~5 fps (UI respira, animação roda) ──
src = src.replace(
    "                d = proc[4][_frame_idx % len(proc[2])] / 1000.0\n",
    "                d = max(0.20, proc[4][_frame_idx % len(proc[2])] / 1000.0)\n", 1)

BGI.write_text(src, encoding='utf-8')
ast.parse(src)
print('✔ bg_image v9: véu frio (sem cast amarelo) + animator 5fps')