# -*- coding: utf-8 -*-
"""ORN V3: consumo de teclas ANTES do keymap + paste defensivo."""
import subprocess, sys
from pathlib import Path

HERE     = Path(__file__).resolve().parent
TEMPLATE = HERE / "14_orn_ai_panel.lua"
LUA_DIR  = Path(r"C:\Users\Victor Alexandre\Documents\doxoade_proj\doxoade\venv\Scripts\lua_runtime")

t = TEMPLATE.read_text(encoding="utf-8")

# ── [1] paste defensivo (system pode não existir em mocks/shadow) ────────
old = '    local clip = system.get_clipboard and system.get_clipboard()'
new = ('    local _sys = rawget(_G, "system")\n'
       '    local clip = (_sys and _sys.get_clipboard) and _sys.get_clipboard() or nil')
if old in t:
    assert t.count(old) == 1
    t = t.replace(old, new, 1)
    print("[1] paste defensivo aplicado")
else:
    print("[1] paste já defensivo")

# ── [2] interceptação nos choke points ───────────────────────────────────
if "keymap.on_key_pressed = function" not in t:
    INTERCEPT = '''-- ── Consumo de teclas ANTES da tabela de keymap (V3) ────────────────────
-- Por quê: bindings em lista executam o comando do core (doc:newline etc.)
-- ANTES do comando gateado retornar falso — o doc já foi modificado.
-- Interceptar em keymap.on_key_pressed / core.on_text_input resolve na raiz.
local _orig_kmap_press = keymap.on_key_pressed
if _orig_kmap_press then
  keymap.on_key_pressed = function(k, ...)
    if orn_panel_is_focused() then
      if k == "return" or k == "kp_enter" then
        submit(); return true
      end
      if k == "escape" then
        OrnPanel.visible, OrnPanel._focused = false, false
        core.redraw = true
        return true
      end
      if k == "backspace" then
        if OrnPanel.input_cursor > 1 then
          OrnPanel.input_text = OrnPanel.input_text:sub(1, OrnPanel.input_cursor - 2)
                              .. OrnPanel.input_text:sub(OrnPanel.input_cursor)
          OrnPanel.input_cursor = OrnPanel.input_cursor - 1
          core.redraw = true
        end
        return true
      end
      if k == "v" and keymap.modkeys and (keymap.modkeys["ctrl"] or keymap.modkeys["control"]) then
        local _sys = rawget(_G, "system")
        local clip = (_sys and _sys.get_clipboard) and _sys.get_clipboard() or nil
        if clip and clip ~= "" then
          clip = clip:gsub("[\\r\\n]+", " ")
          local c = OrnPanel.input_cursor
          OrnPanel.input_text = OrnPanel.input_text:sub(1, c - 1) .. clip .. OrnPanel.input_text:sub(c)
          OrnPanel.input_cursor = c + #clip
          core.redraw = true
        end
        return true
      end
    end
    return _orig_kmap_press(k, ...)
  end
end

local _orig_core_text_input = core.on_text_input
if _orig_core_text_input then
  core.on_text_input = function(text, ...)
    if orn_panel_is_focused() then
      if not text or text == "" or text:find("^[%z\\1-\\31\\127]$") then return true end
      local c = OrnPanel.input_cursor
      OrnPanel.input_text = OrnPanel.input_text:sub(1, c - 1) .. text .. OrnPanel.input_text:sub(c)
      OrnPanel.input_cursor = c + #text
      core.redraw = true
      return true
    end
    return _orig_core_text_input(text, ...)
  end
end

'''
    anchor = 'if core.log then core.log("🤖 [ORN] Painel IA carregado'
    assert t.count(anchor) == 1, f"âncora log final: {t.count(anchor)}"
    t = t.replace(anchor, INTERCEPT + anchor, 1)
    TEMPLATE.write_text(t, encoding="utf-8")
    print("[2] interceptação inserida (keymap.on_key_pressed + core.on_text_input)")
else:
    print("[2] interceptação já presente")

# ── [3] validação ────────────────────────────────────────────────────────
luac, lua = LUA_DIR / "luac54.exe", LUA_DIR / "lua54.exe"
H_NEW = HERE.parent / "tests" / "orn_panel" / "test_orn_panel_logic.lua"
r1 = subprocess.run([str(luac), "-p", str(TEMPLATE)], capture_output=True, text=True)
print(f"[3] sintaxe template: {'OK' if r1.returncode == 0 else r1.stderr}")
r2 = subprocess.run([str(lua), str(H_NEW), str(TEMPLATE)], capture_output=True, text=True)
tail = [l for l in r2.stdout.splitlines() if "checks" in l or "✅" in l or "❌" in l]
print("[3] harness:", " | ".join(tail[-2:]) if tail else r2.stdout[-400:])
ok = r1.returncode == 0 and r2.returncode == 0
print("✅ PRONTO" if ok else "❌ falhas")
sys.exit(0 if ok else 1)