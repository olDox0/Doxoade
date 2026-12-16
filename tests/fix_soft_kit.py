# fix_soft_kit.py
import re
from pathlib import Path

p = Path(r'doxoade\tools\benzaiten_gui\native\dxgui_win.c')
src = p.read_text(encoding='utf-8')

# ── 1. Adiciona g_dib_bits e g_dib_bmp nos globals (após g_src_copy) ──────────
if 'static HBITMAP g_dib_bmp' not in src:
    src = src.replace(
        'static void* g_src_copy   = nullptr;   // último buffer apresentado (cópia C)',
        'static void* g_src_copy   = nullptr;   // último buffer apresentado (cópia C)\n'
        'static void*      g_dib_bits = nullptr;\n'
        'static HBITMAP    g_dib_bmp  = nullptr;'
    )

# ── 2. Substitui dxgui_present por versão que usa DIB persistente ────────────
old_present = r'''DX_EXPORT int dxgui_present\(const void\* bgra, int w, int h\) \{
    if \(!bgra \|\| w <= 0 \|\| h <= 0\) return 0;
    size_t need = \(size_t\)w \* \(size_t\)h \* 4;
    if \(!g_src_copy \|\| \(\(size_t\)g_src_w \* \(size_t\)g_src_h\) != \(need / 4\)\) \{
        free\(g_src_copy\);
        g_src_copy = malloc\(need\);
        if \(!g_src_copy\) \{ g_src_w = g_src_h = 0; return 0; \}
    \}
    memcpy\(g_src_copy, bgra, need\);
    g_src_w = w; g_src_h = h;
    if \(g_soft_hwnd\) InvalidateRect\(g_soft_hwnd, nullptr, FALSE\);
    return 1;
\}'''

new_present = '''static bool soft_ensure_dib(int w, int h) {
    if (g_dib_bmp && g_src_w == w && g_src_h == h) return true;
    if (g_dib_bmp) { DeleteObject(g_dib_bmp); g_dib_bmp = nullptr; g_dib_bits = nullptr; }
    BITMAPINFO bi = {};
    bi.bmiHeader.biSize        = sizeof(BITMAPINFOHEADER);
    bi.bmiHeader.biWidth       = w;
    bi.bmiHeader.biHeight      = -h;   // top-down
    bi.bmiHeader.biPlanes      = 1;
    bi.bmiHeader.biBitCount    = 32;
    bi.bmiHeader.biCompression = BI_RGB;
    g_dib_bmp = CreateDIBSection(nullptr, &bi, DIB_RGB_COLORS, &g_dib_bits, nullptr, 0);
    return g_dib_bmp != nullptr;
}

static HDC soft_draw_begin(HBITMAP* old_bmp) {
    HDC mem = CreateCompatibleDC(NULL);
    *old_bmp = (HBITMAP)SelectObject(mem, g_dib_bmp);
    return mem;
}

static void soft_draw_end(HDC mem, HBITMAP old_bmp) {
    SelectObject(mem, old_bmp);
    DeleteDC(mem);
    if (g_soft_hwnd) InvalidateRect(g_soft_hwnd, nullptr, FALSE);
}

DX_EXPORT int dxgui_present(const void* bgra, int w, int h) {
    if (!bgra || w <= 0 || h <= 0) return 0;
    if (!soft_ensure_dib(w, h)) return 0;
    memcpy(g_dib_bits, bgra, (size_t)w * h * 4);
    g_src_w = w; g_src_h = h;
    if (g_soft_hwnd) InvalidateRect(g_soft_hwnd, nullptr, FALSE);
    return 1;
}'''

if not re.search(old_present, src):
    raise SystemExit('❌ dxgui_present não encontrado no formato esperado.')
src = re.sub(old_present, new_present, src)

# ── 3. Ajusta WM_PAINT para usar g_dib_bmp (em vez de g_src_copy + StretchDIBits) ─
src = src.replace(
    '''        if (g_src_copy && g_src_w > 0 && g_src_h > 0) {
            BITMAPINFO bmi = {};
            bmi.bmiHeader.biSize        = sizeof(BITMAPINFOHEADER);
            bmi.bmiHeader.biWidth       = g_src_w;
            bmi.bmiHeader.biHeight      = -g_src_h;   // top-down
            bmi.bmiHeader.biPlanes      = 1;
            bmi.bmiHeader.biBitCount    = 32;
            bmi.bmiHeader.biCompression = BI_RGB;
            SetStretchBltMode(dc, HALFTONE);
            SetBrushOrgEx(dc, 0, 0, nullptr);
            StretchDIBits(dc, 0, 0, g_client_w, g_client_h,
                          0, 0, g_src_w, g_src_h,
                          g_src_copy, &bmi, DIB_RGB_COLORS, SRCCOPY);''',
    '''        if (g_dib_bmp) {
            HDC mem = CreateCompatibleDC(dc);
            HBITMAP old = (HBITMAP)SelectObject(mem, g_dib_bmp);
            BitBlt(dc, 0, 0, g_src_w, g_src_h, mem, 0, 0, SRCCOPY);
            SelectObject(mem, old);
            DeleteDC(mem);'''
)

p.write_text(src, encoding='utf-8')
print('✔ Helpers DIB inseridos + present ajustado + WM_PAINT simplificado.')