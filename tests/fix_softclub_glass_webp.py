# fix_softclub_glass_webp.py — uso: python fix_softclub_glass_webp.py
import ast, re
from pathlib import Path

SC = Path('doxoade/tools/benzaiten_gui/softclub')
KIT, APP, BGI = SC / 'kit.py', SC / 'notes_app.py', SC / 'bg_image.py'

# ── 1. kit.py: vidro fosco no panel_gradient ──
kit = KIT.read_text(encoding='utf-8')
GLASS_FUNC = '''GLASS_PAL = None   # paleta da foto p/ vidro fosco (notes_app seta por paint)

def panel_gradient(r, x, y, w, h, th, steps=8, edge=None):
    """Painel com degradê; com GLASS_PAL vira vidro fosco leve (tint da foto)."""
    if not FX_ENABLED:
        panel(r, x, y, w, h, th.panel, th.panel_edge)
        return
    if GLASS_PAL:
        avg = tuple(GLASS_PAL.get('avg', (128, 128, 128)))
        dom = GLASS_PAL.get('dominant') or [avg]
        lig = tuple(dom[0])
        c1 = lerp_color(avg, th.panel, 0.42)   # topo: mais "transparente"
        c2 = lerp_color(avg, th.panel, 0.80)   # base: mais sólida
        vgradient(r, x, y, w, h, c1, c2, steps=steps)
        spec = lerp_color(lig, (236, 240, 246), 0.55)   # reflexo especular
        fill_rect(r, x, y, w, 1, spec)
        fill_rect(r, x, y + 1, w, 1, lerp_color(spec, c1, 0.5))
    else:
        c1 = lerp_color(th.panel, th.ink_muted, 0.14)
        c2 = lerp_color(th.panel, th.bottom, 0.38)
        vgradient(r, x, y, w, h, c1, c2, steps=steps)
    if edge:
        _border(r, x, y, w, h, edge)
        double_bevel(r, x + 1, y + 1, w - 2, h - 2, th, t=1)
    else:
        double_bevel(r, x, y, w, h, th, t=2)
'''
new_kit, n = re.subn(
    r"def panel_gradient\(r, x, y, w, h, th, steps=8, edge=None\):.*?double_bevel\(r, x, y, w, h, th, t=2\)\n",
    GLASS_FUNC, kit, count=1, flags=re.S)
if n:
    KIT.write_text(new_kit, encoding='utf-8')
    print('✔ kit: panel_gradient com vidro fosco (GLASS_PAL)')
else:
    print('⚠ kit: anchor do panel_gradient não casou')

# ── 2. notes_app.py: liga o vidro quando houver foto ──
app = APP.read_text(encoding='utf-8')
OLD_BLK = re.compile(
    r"        th = THEMES\[state\['theme'\]\]\n"
    r"        photo = False\n"
    r"        if bg_image\.custom_active\(\):\n"
    r"            pal = bg_image\.get_image_palette\(\)\n"
    r"            if pal:\n"
    r"                th = photo_theme_for\(state\['theme'\], pal\)\n"
    r"                photo = True\n"
    r"        W, H = state\['size'\]\n")
NEW_BLK = ("        th = THEMES[state['theme']]\n"
           "        photo = False\n"
           "        pal = None\n"
           "        if bg_image.custom_active():\n"
           "            pal = bg_image.get_image_palette()\n"
           "            if pal:\n"
           "                th = photo_theme_for(state['theme'], pal)\n"
           "                photo = True\n"
           "        W, H = state['size']\n"
           "        kit.GLASS_PAL = pal if photo else None\n")
app, n = OLD_BLK.subn(NEW_BLK, app, count=1)
if n:
    APP.write_text(app, encoding='utf-8')
    print('✔ notes_app: kit.GLASS_PAL ligado por paint')
else:
    print('⚠ notes_app: bloco do photo-theme não casou')

# ── 3. bg_image.py: WebP via WIC ──
bgi = BGI.read_text(encoding='utf-8')
if "'.webp'" not in bgi:
    bgi = bgi.replace("_OK_EXT = {'.png', '.jpg', '.jpeg', '.bmp', '.gif'}",
                      "_OK_EXT = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp'}", 1)
    WIC = '''

def _thumb_via_wic(src, out_png, tw, th):
    """WIC via PresentationCore — decodifica WebP (c/ extensões da MS Store) & cia."""
    ps = ("Add-Type -AssemblyName PresentationCore;"
          "$u = [System.Uri]::new('" + src + "');"
          "$d = [System.Windows.Media.Imaging.BitmapDecoder]::Create($u,"
          "[System.Windows.Media.Imaging.BitmapCreateOptions]::None,"
          "[System.Windows.Media.Imaging.BitmapCacheOption]::OnLoad);"
          "$f = $d.Frames[0];"
          "$sx = %d / $f.PixelWidth; $sy = %d / $f.PixelHeight;"
          "$t = New-Object System.Windows.Media.Imaging.TransformedBitmap($f,"
          "(New-Object System.Windows.Media.ScaleTransform($sx, $sy)));"
          "$e = New-Object System.Windows.Media.Imaging.PngBitmapEncoder;"
          "$e.Frames.Add([System.Windows.Media.Imaging.BitmapFrame]::Create($t));"
          "$o = [System.IO.File]::Create('" + out_png + "'); $e.Save($o); $o.Close()") % (tw, th)
    subprocess.run(['powershell', '-NoProfile', '-command', ps],
                   capture_output=True, timeout=30, check=True)

'''
    bgi = bgi.replace('def _area_downscale', WIC + 'def _area_downscale', 1)
    OLD_LOOP = ("            for tentativa in (1, 2):\n"
                "                try:\n"
                "                    with _PS_LOCK:\n"
                "                        _thumb_via_powershell(str(p), str(tmp), tw, th)\n"
                "                    data = _decode_png(tmp.read_bytes())\n"
                "                    break\n"
                "                except Exception as e:\n"
                "                    _log(f'powershell tentativa {tentativa} falhou: {e}')\n")
    NEW_LOOP = ("            decoders = [('gdi', _thumb_via_powershell), ('wic', _thumb_via_wic)]\n"
                "            if p.suffix.lower() == '.webp':\n"
                "                decoders = [('wic', _thumb_via_wic), ('gdi', _thumb_via_powershell)]\n"
                "            for nome, dec in decoders:\n"
                "                try:\n"
                "                    with _PS_LOCK:\n"
                "                        dec(str(p), str(tmp), tw, th)\n"
                "                    data = _decode_png(tmp.read_bytes())\n"
                "                    _log(f'decoder {nome} ok: {p.name}')\n"
                "                    break\n"
                "                except Exception as e:\n"
                "                    _log(f'decoder {nome} falhou: {e}')\n")
    if OLD_LOOP in bgi:
        bgi = bgi.replace(OLD_LOOP, NEW_LOOP, 1)
        BGI.write_text(bgi, encoding='utf-8')
        print('✔ bg_image: .webp + decoder WIC com fallback')
    else:
        print('⚠ bg_image: loop de decoders não casou')
else:
    print('✔ bg_image: webp já presente')

for f in (KIT, APP, BGI):
    ast.parse(f.read_text(encoding='utf-8'))
    print(f'✔ sintaxe OK: {f.name}')