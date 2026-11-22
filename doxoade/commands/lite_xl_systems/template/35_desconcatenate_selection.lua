-- doxoade/commands/lite_xl_systems/template/35_desconcatenate_selection.lua
--[[
🔓 DESCONCATENADOR DE SELEÇÃO (V1.0 — Alt+C)
Expande escapes LITERAIS em texto real dentro da seleção:
  \n → newline | \r\n → newline | \r → newline | \t → tab
  \\ → \ | \" → " | \' → '
Backslash seguido de newline FÍSICO (continuação de linha) é PRESERVADO.
Mutação via doc:remove/doc:insert (undo nativo Ctrl+Z, Ma'at I1).
Multi-seleção suportada (processa de trás para frente, offsets estáveis).
Compliance: ProDeNov 1.2.1 | PASC-6.1 | Limite < 50KB.
]]
local core = require "core"
local command = require "core.command"
local keymap = require "core.keymap"

local ESCAPES = {
  n = "\n",
  t = "\t",
  ['"'] = '"',
  ["'"] = "'",
  ["\\"] = "\\",
}

local function unescape_blob(text)
  local out = {}
  local i, n, count = 1, #text, 0
  while i <= n do
    local c = text:sub(i, i)
    if c == "\\" and i < n then
      local nxt = text:sub(i + 1, i + 1)
      if nxt == "r" and text:sub(i + 2, i + 3) == "\\n" then
        out[#out + 1] = "\n"; count = count + 1; i = i + 4
      elseif nxt == "n" or nxt == "t" or nxt == '"' or nxt == "'" or nxt == "\\" then
        out[#out + 1] = ESCAPES[nxt]; count = count + 1; i = i + 2
      elseif nxt == "r" then
        out[#out + 1] = "\n"; count = count + 1; i = i + 2
      else
        out[#out + 1] = c; i = i + 1  -- continuation \/ desconhecido: preserva
      end
    else
      out[#out + 1] = c; i = i + 1
    end
  end
  return table.concat(out), count
end

local function desconcatenate_doc(doc)
  local get_sels = rawget(_G, "DOXOADE_GET_ALL_SELECTIONS")
  local sels = {}
  if type(get_sels) == "function" then
    sels = get_sels(doc) or {}
  elseif doc.has_selection and doc:has_selection() then
    local l1, c1, l2, c2 = doc:get_selection(true)
    sels = { { l1, c1, l2, c2 } }
  end
  if #sels == 0 then
    core.log("⚠ [DESCONCAT] Nenhuma seleção ativa para desconcatenar.")
    return 0
  end
  local total_escapes, regions = 0, 0
  for idx = #sels, 1, -1 do
    local l1, c1, l2, c2 = sels[idx][1], sels[idx][2], sels[idx][3], sels[idx][4]
    if not (l1 == l2 and c1 == c2) then
      local text = doc:get_text(l1, c1, l2, c2)
      local expanded, count = unescape_blob(text)
      if count > 0 and expanded ~= text then
        doc:remove(l1, c1, l2, c2)
        doc:insert(l1, c1, expanded)
        total_escapes = total_escapes + count
        regions = regions + 1
      end
    end
  end
  if regions == 0 then
    core.log("🔓 [DESCONCAT] Nenhum escape literal (\\n, \\t, \\\\) na seleção.")
  else
    core.log(string.format(
      "🔓 [DESCONCAT] %d escape(s) expandidos em %d região(ões). Ctrl+Z desfaz.",
      total_escapes, regions))
  end
  core.redraw = true
  return regions
end

command.add("core.docview", {
  ["doxoade:desconcatenate-selection"] = function()
    local doc = core.active_view and core.active_view.doc
    if not doc then return end
    desconcatenate_doc(doc)
  end,
})

keymap.add({ ["alt+c"] = "doxoade:desconcatenate-selection" }, true)

if core.log then
  core.log("🔓 [DESCONCAT] Desconcatenador de seleções registrado (Alt+C).")
end
