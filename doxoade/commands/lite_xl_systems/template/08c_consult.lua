-- doxoade/commands/lite_xl_systems/template/08c_consult.lua
--[[
Módulo Consult Studio V4.1 — Extraído do 08_pot_panel.lua (Fase 1 do Blitzplan).
Responsabilidade única: Busca offline, leitura de docs, navegação pedagógica.

Dependências:
- 08_pot_panel.lua (helpers: open_in_right_panel, get_doxoade_python_exe, ensure_dir)
- 08b_pot_panel_index_harvest.lua (usa _G.DOXOADE_CONSULT_VIEWS exportado aqui)

Exporta:
- _G.DOXOADE_CONSULT_VIEWS = { Search = ConsultSearchView, Reader = ConsultDocReaderView }

Compliance: ProDeNov 1.2.1 | PASC-6.1 | Limite < 50KB.
]]

local core    = require "core"
local common  = require "core.common"
local View    = require "core.view"
local DocView = require "core.docview"
local command = require "core.command"
local keymap  = require "core.keymap"
local style   = require "core.style"
local system  = rawget(_G, "system") or (pcall(require, "system") and require("system") or nil)

local PLATFORM = rawget(_G, "PLATFORM") or (package.config:sub(1, 1) == "\\" and "Windows" or "Linux")
local user_dir = USERDIR or "."
local sep = PATHSEP or "/"

-- ═══════════════════════════════════════════════════════════════════════
-- HELPERS DE RENDERIZAÇÃO (duplicados intencionalmente — blindagem)
-- ═══════════════════════════════════════════════════════════════════════

local rencache = rawget(_G, "rencache") or (pcall(require, "core.rencache") and require("core.rencache") or nil)
local native_renderer = rawget(_G, "renderer") or (pcall(require, "renderer") and require("renderer") or nil)

local function draw_rect_safe(x, y, w, h, color)
    if not color or type(color) ~= "table" then color = { 128, 128, 128, 255 } end
    if rencache and rencache.draw_rect then rencache.draw_rect(x, y, w, h, color)
    elseif native_renderer and native_renderer.draw_rect then native_renderer.draw_rect(x, y, w, h, color) end
end

local function draw_text_safe(font, text, x, y, color)
    if not font or not text or text == "" then return end
    if type(color) ~= "table" then color = { 255, 255, 255, 255 } end
    if not color[1] or not color[2] or not color[3] then color = { 255, 255, 255, 255 } end
    if not color[4] then color[4] = 255 end
    if rencache and rencache.draw_text then rencache.draw_text(font, text, x, y, color)
    elseif native_renderer and native_renderer.draw_text then native_renderer.draw_text(font, text, x, y, color) end
end

-- ═══════════════════════════════════════════════════════════════════════
-- SNIPPET HELPERS (rich snippet com markers 0x02/0x03)
-- ═══════════════════════════════════════════════════════════════════════

local function parse_snippet_markers(snippet)
    local segments = {}
    if not snippet or snippet == "" then return segments end
    local buf = {}
    local in_hit = false
    local i = 1
    local len = #snippet
    while i <= len do
        local c = snippet:sub(i, i)
        local next_c = snippet:sub(i + 1, i + 1)
        local is_start = (c == "\x02") or (c == "\\" and next_c == "2")
        local is_end   = (c == "\x03") or (c == "\\" and next_c == "3")
        if is_start then
            if #buf > 0 then table.insert(segments, { text = table.concat(buf), highlighted = in_hit }); buf = {} end
            in_hit = true; i = i + (c == "\\" and 2 or 1)
        elseif is_end then
            if #buf > 0 then table.insert(segments, { text = table.concat(buf), highlighted = true }); buf = {} end
            in_hit = false; i = i + (c == "\\" and 2 or 1)
        else
            table.insert(buf, c); i = i + 1
        end
    end
    if #buf > 0 then table.insert(segments, { text = table.concat(buf), highlighted = in_hit }) end
    return segments
end

local function draw_rich_snippet(view, snippet, x, y, max_width)
    local segments = parse_snippet_markers(snippet)
    if #segments == 0 then return 0 end
    local font = style.code_font or style.font
    local line_height = font:get_height() + 2
    local cur_x, cur_y, line_count, max_x = x, y, 1, x + max_width
    local function newline() cur_x, cur_y, line_count = x, cur_y + line_height, line_count + 1 end
    local function put_text(text, color, bg)
        if not text or text == "" then return end
        text = text:gsub("\2", ""):gsub("\3", ""):gsub("\x02", ""):gsub("\x03", "")
        if text == "" then return end
        if type(color) ~= "table" then color = { 220, 220, 225, 255 } end
        if not color[1] or not color[2] or not color[3] then color = { 220, 220, 225, 255 } end
        if not color[4] then color[4] = 255 end
        local w = font:get_width(text)
        if cur_x + w <= max_x then
            if bg then draw_rect_safe(cur_x, cur_y, w, line_height, bg) end
            draw_text_safe(font, text, cur_x, cur_y, color); cur_x = cur_x + w; return
        end
        local remaining = text
        while remaining ~= "" and line_count <= 3 do
            local space_left, fit_len = max_x - cur_x, 0
            for i = #remaining, 1, -1 do if font:get_width(remaining:sub(1, i)) <= space_left then fit_len = i; break end end
            if fit_len == 0 then
                newline(); space_left = max_x - cur_x
                for i = #remaining, 1, -1 do if font:get_width(remaining:sub(1, i)) <= space_left then fit_len = i; break end end
                if fit_len == 0 then fit_len = math.min(math.floor(max_width / (font:get_width("M"))), #remaining) end
            end
            local piece = remaining:sub(1, fit_len)
            local w_piece = font:get_width(piece)
            if bg then draw_rect_safe(cur_x, cur_y, w_piece, line_height, bg) end
            draw_text_safe(font, piece, cur_x, cur_y, color); cur_x = cur_x + w_piece
            remaining = remaining:sub(fit_len + 1)
            if remaining ~= "" then newline() end
        end
    end
    for _, seg in ipairs(segments) do
        if line_count > 3 then break end
        local base_color, bg, pos = seg.highlighted and style.accent or style.text, seg.highlighted and style.background2 or nil, 1
        while pos <= #seg.text do
            if line_count > 3 then break end
            local a, b = seg.text:find("`", pos) if not a then put_text(seg.text:sub(pos), base_color, bg); break end if a > pos then put_text(seg.text:sub(pos, a - 1), base_color, bg) end local c, d = seg.text:find("`", b + 1)
            if not c then put_text(seg.text:sub(b + 1), base_color, bg); break end
            put_text(seg.text:sub(b + 1, c - 1), style.syntax or {120,220,120,255}, bg); pos = d + 1
        end
    end
    return line_count * line_height
end

-- ═══════════════════════════════════════════════════════════════════════
-- HELPERS COMPARTILHADOS (acessados via _G do 08_pot_panel.lua)
-- ═══════════════════════════════════════════════════════════════════════

local function get_doxoade_python_exe()
    if rawget(_G, "DOXOADE_GET_PYTHON") then
        return rawget(_G, "DOXOADE_GET_PYTHON")()
    end
    return "python"
end

local function to_native_path(path)
    local native_sep = PATHSEP or package.config:sub(1, 1)
    path = tostring(path or "")
    if native_sep == "\\" then return (path:gsub("/", "\\")) end
    return (path:gsub("\\", "/"))
end

local function to_python_path(path)
    return (tostring(path or ""):gsub("\\", "/"))
end

local function ensure_dir(target_dir)
    if not target_dir or target_dir == "" then return end
    if not system or not system.mkdir then return end
    local native_sep = PATHSEP or package.config:sub(1, 1)
    local normalized = tostring(target_dir):gsub("\\", "/")
    local drive = normalized:match("^(%a:)")
    local is_absolute = normalized:sub(1, 1) == "/"
    local rest = normalized
    local current = ""
    if drive then
        current = drive
        rest = normalized:sub(3):gsub("^/+", "")
    elseif is_absolute then
        current = "/"
        rest = normalized:gsub("^/+", "")
    end
    for part in rest:gmatch("[^/]+") do
        if current == "" or current == "/" then current = current .. part
        else current = current .. native_sep .. part end
        pcall(system.mkdir, current)
    end
end

local function open_in_right_panel(file_or_view, log_msg)
    if rawget(_G, "DOXOADE_OPEN_RIGHT_PANEL") then
        return rawget(_G, "DOXOADE_OPEN_RIGHT_PANEL")(file_or_view, log_msg)
    end
    -- Fallback local (caso 08_pot_panel não tenha exportado)
    local function get_doc_leaves(n, list)
        list = list or {}
        if not n then return list end
        if n.type == "leaf" and not n.locked then table.insert(list, n)
        elseif n.type ~= "leaf" then get_doc_leaves(n.a, list); get_doc_leaves(n.b, list) end
        return list
    end
    local leaves = get_doc_leaves(core.root_view.root_node)
    local right_node = (#leaves >= 2) and leaves[#leaves] or (leaves[1] and leaves[1]:split("right")) or core.root_view.root_node:get_primary_node()
    local view = nil
    if type(file_or_view) == "string" then
        local doc = core.open_doc(file_or_view)
        if not doc then return nil end
        view = DocView(doc)
    elseif type(file_or_view) == "table" and file_or_view.doc then view = DocView(file_or_view)
    elseif type(file_or_view) == "table" and file_or_view.is then view = file_or_view end
    if not view then return nil end
    for _, v in ipairs(right_node.views or {}) do
        if v == view or (v.doc and view.doc and v.doc == view.doc) then
            right_node.active_view = v; core.set_active_view(v); core.redraw = true; return v
        end
    end
    if right_node.add_view then right_node:add_view(view) end
    core.set_active_view(view)
    if log_msg and core.log then core.log(log_msg) end
    core.redraw = true; return view
end

-- ═══════════════════════════════════════════════════════════════════════
-- CONSULT 2.0 BRIDGE (Fase 1) — FILE-BASED (anti strict-mode)
-- ═══════════════════════════════════════════════════════════════════════
-- 🛡️ FIX P3: o bridge NÃO usa json.decode (global inexistente no strict mode
-- do Lite XL). Em vez disso, cada comando grava um arquivo (.lua ou .md)
-- no disco e o caller lê com dofile/io.open. Padrão idêntico ao 08b.
local function consult_bridge_exec(command, args_list)
  local py_exe = get_doxoade_python_exe()
  local udir = USERDIR or "."
  local p_sep = PATHSEP or "/"
  local bridge_py = udir .. p_sep .. ".doxoade" .. p_sep .. "consult_bridge.py"
  -- 🦺 FIX P4 (cópia stale): recopia se a FONTE é mais nova que a cópia.
  -- Causa do timeout de 13:20: cópia antiga sem 'skill_tree' respondia
  -- "Comando desconhecido" e nunca gravava o .lua => polling expirava às cegas.
  local candidates = {
    (core.project_dir or "") .. p_sep .. "doxoade" .. p_sep .. "commands" .. p_sep .. "consult_systems" .. p_sep .. "consult_bridge.py",
    udir .. p_sep .. ".." .. p_sep .. "doxoade" .. p_sep .. "commands" .. p_sep .. "consult_systems" .. p_sep .. "consult_bridge.py",
    (core.project_dir or "") .. p_sep .. "consult_bridge.py",
  }
  local function _copy_bridge(src)
    local fin = io.open(src, "r")
    if not fin then return false end
    local content = fin:read("*a"); fin:close()
    local fout = io.open(bridge_py, "w")
    if not fout then return false end
    fout:write(content); fout:close()
    return true
  end
  local copy_info = system.get_file_info(bridge_py)
  if not copy_info then
    for _, c in ipairs(candidates) do
      if c ~= "" and system.get_file_info(c) then _copy_bridge(c); break end
    end
  else
    for _, c in ipairs(candidates) do
      local ci = (c ~= "") and system.get_file_info(c) or nil
      if ci and (ci.modified or 0) > (copy_info.modified or 0) then
        if _copy_bridge(c) and core.log then
          core.log("🔗 [BRIDGE] Cópia atualizada de: " .. c)
        end
        break
      end
    end
  end
  if not system.get_file_info(bridge_py) then
    if core.log then core.log("❌ [BRIDGE] consult_bridge.py não encontrado") end
    return false
  end
  local parts = { '"' .. py_exe .. '"', '"' .. bridge_py .. '"', command }
  for _, a in ipairs(args_list or {}) do parts[#parts + 1] = '"' .. tostring(a) .. '"' end
  local cmd = table.concat(parts, " ")
  if core.log then core.log("🔗 [BRIDGE] " .. cmd) end
  local ok = pcall(system.exec, cmd)
  return ok
end

local function get_autocomplete_suggestions(prefix, limit)
  return {} -- word-tree ainda não integrado ao reader; mantido como no-op seguro
end

local function get_related_docs(path, limit)
  return {} -- Jaccard integration pendente da Fase 1 do Blitzplan Doxly V4
end

-- ═══════════════════════════════════════════════════════════════════════
-- CONSULT SEARCH VIEW
-- ═══════════════════════════════════════════════════════════════════════

local ConsultSearchView = View:extend()

function ConsultSearchView:new(query, search_data)
    ConsultSearchView.super.new(self)
    self.scrollable = true
    self.query = query or ""
    self.results = (search_data and search_data.results) or {}
    self.total = (search_data and search_data.total) or #self.results
    self.hovered_idx = nil; self.selected_idx = 1
    self.header_h = 42; self.card_h = 76
    self.font_title = style.font or style.code_font
    self.font_sub = style.font or style.code_font
end

function ConsultSearchView:get_name() return string.format("🔍 Docs: %s (%d)", self.query, self.total) end

function ConsultSearchView:get_scrollable_size() return self.header_h + (#self.results * (self.card_h + 6)) + 30 end

function ConsultSearchView:draw()
    self:draw_background(style.background2 or { 24, 24, 28, 255 })
    local x, y, w, h = self.position.x, self.position.y, self.size.x, self.size.y
    local scroll_y = self.scroll.y or 0
    local scrollbar_w = style.scrollbar_size or 8
    draw_rect_safe(x, y, w, self.header_h, style.background3 or { 32, 32, 38, 255 })
    draw_rect_safe(x, y + self.header_h - 1, w, 1, style.divider or { 60, 60, 70, 255 })
    draw_rect_safe(x, y, w, 2, style.accent or { 56, 189, 248, 255 })
    local header_text = string.format("🔍 Resultados para: %q — %d documento(s) offline", self.query, self.total)
    draw_text_safe(self.font_title, header_text, x + 14, y + 12, style.accent or { 56, 189, 248, 255 })
    if #self.results == 0 then
        draw_text_safe(self.font_sub, "Nenhum documento encontrado. Tente termos mais amplos.", x + 14, y + self.header_h + 20, style.dim)
        return
    end
    core.push_clip_rect(x, y + self.header_h, w - scrollbar_w - 2, h - self.header_h)
    local cur_y = y + self.header_h + 8 - scroll_y
    for i, item in ipairs(self.results) do
        if (cur_y + self.card_h) > y + self.header_h and cur_y < (y + h) then
            local is_hovered = (self.hovered_idx == i)
            local is_selected = (self.selected_idx == i)
            local card_x, card_w = x + 10, w - scrollbar_w - 24
            local bg_col = style.background or { 18, 18, 22, 255 }
            if is_selected then bg_col = { 35, 45, 60, 255 }
            elseif is_hovered then bg_col = style.background3 or { 32, 32, 38, 255 } end
            draw_rect_safe(card_x, cur_y, card_w, self.card_h, bg_col)
            draw_rect_safe(card_x, cur_y, card_w, 1, { 50, 50, 60, 255 })
            draw_rect_safe(card_x, cur_y + self.card_h - 1, card_w, 1, { 20, 20, 25, 255 })
            if is_selected or is_hovered then draw_rect_safe(card_x, cur_y, 3, self.card_h, style.accent or { 56, 189, 248, 255 }) end
            local title_str = string.format("📄 %d. %s", i, item.title or "Sem título")
            draw_text_safe(self.font_title, title_str, card_x + 12, cur_y + 8, is_hovered and { 255, 255, 255, 255 } or (style.accent or { 56, 189, 248, 255 }))
            draw_rich_snippet(self, tostring(item.snippet or ""), card_x + 14, cur_y + 48, card_w - 28)
            item.rect = { x = card_x, y = cur_y, w = card_w, h = self.card_h }
        end
        cur_y = cur_y + self.card_h + 6
    end
    core.pop_clip_rect(); self:draw_scrollbar()
end

function ConsultSearchView:on_mouse_moved(px, py, dx, dy)
    ConsultSearchView.super.on_mouse_moved(self, px, py, dx, dy)
    local prev = self.hovered_idx; self.hovered_idx = nil
    for i, item in ipairs(self.results) do
        if item.rect and px >= item.rect.x and px <= (item.rect.x + item.rect.w) and py >= item.rect.y and py <= (item.rect.y + item.rect.h) then
            self.hovered_idx = i; break
        end
    end
    if prev ~= self.hovered_idx then core.redraw = true end
end

function ConsultSearchView:on_mouse_pressed(button, px, py, clicks)
    local scrollbar_w = (style.scrollbar_size or 8) + 6
    if px >= (self.position.x + self.size.x - scrollbar_w) then return ConsultSearchView.super.on_mouse_pressed(self, button, px, py, clicks) end
    if button == "left" and self.hovered_idx then
        if self.is_loading_doc then return true end
        self.selected_idx = self.hovered_idx; self:open_selected(self.hovered_idx); return true
    end
    return ConsultSearchView.super.on_mouse_pressed(self, button, px, py, clicks)
end

-- ═══════════════════════════════════════════════════════════════════════
-- CONSULT DOC READER VIEW (COM CTRL+F INTEGRADO)
-- ═══════════════════════════════════════════════════════════════════════

local ConsultDocReaderView = View:extend()

function ConsultDocReaderView:new(title, doc_path, md_lines, parent_search_view)
    ConsultDocReaderView.super.new(self)
    self.scrollable = true
    self.doc_title = title or "Documentação"
    self.doc_path = doc_path or ""
    -- 🛡️ FIX D4: normaliza fences ~~~~ (PY4E) para ``` antes de qualquer render
    self.lines_formatted = self:_normalize_fences(md_lines)
    self.parent_search_view = parent_search_view
    self.header_h = 38; self.line_h = 19
    self.hovered_back, self.hovered_raw_btn, self.hovered_copy_btn, self.hovered_related_btn = false, false, false, false
    self.raw_mode = false
    self.lines_raw = self:generate_raw_lines(self.lines_formatted)
    self.is_selecting, self.sel_start_line, self.sel_end_line = false, nil, nil
    self.related_docs, self.showing_related = nil, false
    -- 🆕 ESTADO DE BUSCA (CTRL+F)
    self.search_query = ""
    self.search_matches = {}
    self.search_match_positions = {}
    self.search_current = 0
    self.search_active = false
    self.close_search_btn_rect = nil
end

-- 🛡️ FIX D4: PY4E usa fences ~~~~ {.python .trinket}; o reader só entende ```
function ConsultDocReaderView:_normalize_fences(lines)
    local out = {}
    for _, l in ipairs(lines or {}) do
        local t = tostring(l or "")
        if t:match("^%s*~~~~") then
            local lang = t:match("^%s*~~~~%s*{?%.?([%w]*)") or ""
            t = "```" .. lang
        end
        -- 🦺 Higiene: link vazio "[](url)" (TOC do 30days) vira linha em branco
        if t:match("^%[%]%(") then t = "" end
        out[#out + 1] = t
    end
    return out
end

-- 🆕 MÉTODOS DE BUSCA
function ConsultDocReaderView:perform_search(query)
    if not query or query == "" then self:clear_search(); return end
    self.search_query = query:lower()
    self.search_matches, self.search_match_positions = {}, {}
    local active = self:get_active_lines()
    for line_idx, line in ipairs(active) do
        local lower_line = line:lower()
        local positions = {}
        local start = 1
        while true do
            local s, e = lower_line:find(self.search_query, start, true)
            if not s then break end
            table.insert(positions, {s, e})
            start = e + 1
        end
        if #positions > 0 then
            table.insert(self.search_matches, line_idx)
            self.search_match_positions[line_idx] = positions
        end
    end
    if #self.search_matches > 0 then
        self.search_current = 1
        self:scroll_to_line(self.search_matches[1])
    end
    self.search_active = true
    core.redraw = true
end

function ConsultDocReaderView:search_next()
    if #self.search_matches == 0 then return end
    self.search_current = (self.search_current % #self.search_matches) + 1
    self:scroll_to_line(self.search_matches[self.search_current])
    core.redraw = true
end

function ConsultDocReaderView:search_prev()
    if #self.search_matches == 0 then return end
    self.search_current = ((self.search_current - 2) % #self.search_matches) + 1
    self:scroll_to_line(self.search_matches[self.search_current])
    core.redraw = true
end

function ConsultDocReaderView:clear_search()
    self.search_query, self.search_matches, self.search_match_positions = "", {}, {}
    self.search_current, self.search_active, self.close_search_btn_rect = 0, false, nil
    core.redraw = true
end

function ConsultDocReaderView:scroll_to_line(line_idx)
    local target_y = (line_idx - 1) * self.line_h
    local view_h = self.size.y - self.header_h
    self.scroll.y = math.max(0, target_y - (view_h / 2))
end

-- ═══════════════════════════════════════════════════════════════════════
-- MARKDOWN STYLING HELPERS
-- ═══════════════════════════════════════════════════════════════════════

local function style_line_markdown(line)
    if not line or line == "" then return { { text = "", style = {220,220,225,255} } } end
    line = line:gsub("\x02", ""):gsub("\x03", ""):gsub("\2", ""):gsub("\3", "")
    local parts = {}
    local header_mark, header_text = line:match("^(#+)%s+(.+)$")
    if header_mark then
        local color = (#header_mark == 1) and {56,189,248,255} or (#header_mark == 2) and {34,197,94,255} or {251,191,36,255}
        table.insert(parts, { text = header_text, style = color }); return parts
    end
    local quote = line:match("^>%s?(.*)$")
    if quote then table.insert(parts, { text = quote, style = style.dim or {140,140,150,255} }); return parts end
    local list = line:match("^([%-%*%+])%s+(.*)$")
    if list then table.insert(parts, { text = "• ", style = {200,200,210,255} }); line = list end
    local text_color, code_color, bold_color = {220,220,225,255}, style.syntax or {120,220,120,255}, {255,255,255,255}
    local pos = 1
    while pos <= #line do
        local a, b = line:find("`", pos)
        local c_bold = line:find("**", pos, true)
        local next_special = a or c_bold or math.huge
        if c_bold and c_bold < next_special then next_special = c_bold end
        if a and a < next_special then next_special = a end
        if next_special == math.huge then
            table.insert(parts, { text = line:sub(pos), style = text_color }); break
        end
        if next_special > pos then
            table.insert(parts, { text = line:sub(pos, next_special - 1), style = text_color })
        end
        if next_special == a then
            local d = line:find("`", b + 1)
            if d then
                table.insert(parts, { text = line:sub(b + 1, d - 1), style = code_color }); pos = d + 1
            else
                table.insert(parts, { text = line:sub(b + 1), style = text_color }); break
            end
        else
            local d = line:find("**", next_special + 2, true)
            if d then
                table.insert(parts, { text = line:sub(next_special + 2, d - 1), style = bold_color }); pos = d + 2
            else
                table.insert(parts, { text = line:sub(next_special), style = text_color }); break
            end
        end
    end
    return parts
end

local function wrap_line(line, width)
    local parts = {}
    while #line > width do
        local seg, cut = line:sub(1, width), nil
        for i = width, 1, -1 do
            if seg:sub(i, i) == " " then cut = i; break end
        end
        cut = cut or width
        parts[#parts + 1] = line:sub(1, cut)
        line = line:sub(cut + 1):gsub("^%s+", "")
    end
    parts[#parts + 1] = line
    return parts
end

function ConsultDocReaderView:reflow()
    local char_w = 7
    local cols = math.max(40, math.floor((self.size.x - 24) / char_w))
    if self._rf_cols == cols and self._rf_n == #self.lines_formatted then return end
    self._rf_cols, self._rf_n = cols, #self.lines_formatted
    local view, in_code = {}, false
    for _, raw in ipairs(self.lines_formatted) do
        local is_fence = raw:match("^%s*`") ~= nil
        local state = is_fence and true or in_code
        local pieces = (#raw > cols) and wrap_line(raw, cols) or { raw }
        for i, p in ipairs(pieces) do
            view[#view + 1] = { text = p, cont = (i > 1), code = state }
        end
        if is_fence then in_code = not in_code end
    end
    self.view_lines = view
end

function ConsultDocReaderView:get_scrollable_size()
    -- 🛡️ FIX D4: scrollable mede a MESMA fonte que draw() itera (get_active_lines)
    return (#self:get_active_lines() + 1) * self.line_h + self.header_h
end

function ConsultDocReaderView:generate_raw_lines(source_lines)
    local raw_lines, in_code = {}, false
    for _, line in ipairs(source_lines) do
        local text = tostring(line or "")
        if text:find("^```") then
            in_code = not in_code
            table.insert(raw_lines, text)
        elseif in_code then
            table.insert(raw_lines, text)
        else
            table.insert(raw_lines, text)
        end
    end
    return raw_lines
end

function ConsultDocReaderView:get_active_lines()
    return self.raw_mode and self.lines_raw or self.lines_formatted
end

function ConsultDocReaderView:get_name()
    return "📖 " .. (self.doc_title:sub(1, 24))
end

function ConsultDocReaderView:copy_selection_to_clipboard()
    if not self.sel_start_line or not self.sel_end_line then
        local active, code_lines, in_code = self:get_active_lines(), {}, false
        for _, l in ipairs(active) do
            if l:find("^```") then
                in_code = not in_code
            elseif in_code then
                table.insert(code_lines, l)
            end
        end
        if #code_lines > 0 then
            system.set_clipboard(table.concat(code_lines, "\n"))
            if core.log then core.log("✔ Códigos copiados!") end
        end
        return
    end
    local active = self:get_active_lines()
    local s, e = math.min(self.sel_start_line, self.sel_end_line), math.max(self.sel_start_line, self.sel_end_line)
    local copied = {}
    for i = s, math.min(e, #active) do
        table.insert(copied, active[i] or "")
    end
    system.set_clipboard(table.concat(copied, "\n"))
    if core.log then core.log(string.format("✔ %d linha(s) copiada(s)!", #copied)) end
end

function ConsultDocReaderView:show_related_docs()
    if self.related_docs then
        self.showing_related = true
        core.redraw = true
        return
    end
    local related = get_related_docs(self.doc_path, 5)
    if #related == 0 then
        if core.log then core.log("ℹ️ Nenhum documento relacionado encontrado.") end
        return
    end
    self.related_docs, self.showing_related = related, true
    core.redraw = true
    if core.log then core.log(string.format("🔗 %d documentos relacionados encontrados", #related)) end
end

function ConsultDocReaderView:open_related_doc(idx)
    if not self.related_docs or not self.related_docs[idx] then return end
    local path = self.related_docs[idx].path
    local search_view = ConsultSearchView("Relacionados", {results = {{path = path, title = path:match("[^/]+$") or path}}})
    search_view:open_selected(1)
end

-- ═══════════════════════════════════════════════════════════════════════
-- CONSULT DOC READER VIEW - DRAW
-- ═══════════════════════════════════════════════════════════════════════

function ConsultDocReaderView:draw()
    self:draw_background(style.background2 or { 20, 20, 24, 255 })
    local x, y, w, h = self.position.x, self.position.y, self.size.x, self.size.y
    local scroll_y = self.scroll.y or 0
    local scrollbar_w = style.scrollbar_size or 8
    local font = style.code_font or style.font

    -- 1. Barra de Ações Superior
    draw_rect_safe(x, y, w, self.header_h, style.background3 or { 30, 30, 36, 255 })
    draw_rect_safe(x, y + self.header_h - 1, w, 1, style.divider or { 60, 60, 70, 255 })
    draw_rect_safe(x, y, w, 2, { 34, 197, 94, 255 })

    local back_w, back_rect = 145, { x = x + 8, y = y + 6, w = 145, h = 26 }
    self.back_rect = back_rect
    draw_rect_safe(back_rect.x, back_rect.y, back_rect.w, back_rect.h, self.hovered_back and { 50, 60, 75, 255 } or { 40, 40, 48, 255 })
    draw_text_safe(font, "⬅ Voltar à Busca", back_rect.x + 10, back_rect.y + 5, self.hovered_back and { 255, 255, 255, 255 } or style.accent)

    local raw_w, raw_x = 150, back_rect.x + back_w + 8
    local raw_rect = { x = raw_x, y = y + 6, w = raw_w, h = 26 }
    self.raw_btn_rect = raw_rect
    local raw_bg = self.raw_mode and { 34, 197, 94, 200 } or (self.hovered_raw_btn and { 50, 60, 75, 255 } or { 40, 40, 48, 255 })
    local raw_fg = self.raw_mode and { 0, 0, 0, 255 } or (self.hovered_raw_btn and { 255, 255, 255, 255 } or { 200, 200, 210, 255 })
    draw_rect_safe(raw_rect.x, raw_rect.y, raw_rect.w, raw_rect.h, raw_bg)
    draw_text_safe(font, self.raw_mode and "⚡ Modo Raw: ATIVO" or "⚡ Modo Raw: OFF", raw_rect.x + 10, raw_rect.y + 5, raw_fg)

    local copy_w, copy_x = 90, raw_x + raw_w + 8
    local copy_rect = { x = copy_x, y = y + 6, w = copy_w, h = 26 }
    self.copy_btn_rect = copy_rect
    draw_rect_safe(copy_rect.x, copy_rect.y, copy_rect.w, copy_rect.h, self.hovered_copy_btn and { 50, 60, 75, 255 } or { 40, 40, 48, 255 })
    draw_text_safe(font, "📋 Copiar", copy_rect.x + 10, copy_rect.y + 5, self.hovered_copy_btn and { 255, 255, 255, 255 } or style.dim)

    -- 🆕 Fase 1: Botão "Relacionados"
    local related_w, related_x = 110, copy_x + copy_w + 8
    local related_rect = { x = related_x, y = y + 6, w = related_w, h = 26 }
    self.related_btn_rect = related_rect
    local related_bg = self.showing_related and { 56, 189, 248, 200 } or (self.hovered_related_btn and { 50, 60, 75, 255 } or { 40, 40, 48, 255 })
    local related_fg = self.showing_related and { 0, 0, 0, 255 } or (self.hovered_related_btn and { 255, 255, 255, 255 } or style.dim)
    draw_rect_safe(related_rect.x, related_rect.y, related_rect.w, related_rect.h, related_bg)
    draw_text_safe(font, self.showing_related and "🔗 Relacionados: ON" or "🔗 Relacionados", related_rect.x + 10, related_rect.y + 5, related_fg)

    -- 🆕 CTRL+F: Mini-bar de Busca
    if self.search_active then
        local search_text = string.format("🔍 %s (%d/%d)", self.search_query, self.search_current, #self.search_matches)
        local search_w = font:get_width(search_text) + 20
        local search_x = related_x + related_w + 14
        draw_rect_safe(search_x, y + 6, search_w, 26, { 40, 40, 48, 255 })
        draw_text_safe(font, search_text, search_x + 10, y + 11, { 255, 255, 255, 255 })
        local close_x = search_x + search_w + 5
        draw_rect_safe(close_x, y + 6, 26, 26, { 239, 68, 68, 255 })
        draw_text_safe(font, "✕", close_x + 8, y + 11, { 255, 255, 255, 255 })
        self.close_search_btn_rect = { x = close_x, y = y + 6, w = 26, h = 26 }
    else
        self.close_search_btn_rect = nil
        draw_text_safe(font, "» " .. self.doc_path, related_x + related_w + 14, y + 10, style.dim)
    end

    -- 2. Renderização do Conteúdo
    if self.showing_related and self.related_docs then
        local panel_w, panel_x = math.min(300, w * 0.3), x + w - math.min(300, w * 0.3) - scrollbar_w - 10
        local panel_y, panel_h = y + self.header_h + 10, h - self.header_h - 20
        draw_rect_safe(panel_x, panel_y, panel_w, panel_h, { 30, 30, 36, 240 })
        draw_rect_safe(panel_x, panel_y, panel_w, 2, { 56, 189, 248, 255 })
        draw_text_safe(font, "🔗 Documentos Relacionados", panel_x + 10, panel_y + 10, { 56, 189, 248, 255 })
        local cur_y = panel_y + 35
        for idx, related in ipairs(self.related_docs) do
            if cur_y > panel_y + panel_h - 30 then break end
            local doc_name = related.path:match("[^/]+$") or related.path
            draw_rect_safe(panel_x + 5, cur_y, panel_w - 10, 40, { 40, 40, 48, 255 })
            draw_text_safe(font, doc_name, panel_x + 10, cur_y + 5, { 220, 220, 225, 255 })
            draw_text_safe(font, string.format("Jaccard: %.2f", related.similarity or 0), panel_x + 10, cur_y + 22, style.dim)
            related.rect = { x = panel_x + 5, y = cur_y, w = panel_w - 10, h = 40 }
            cur_y = cur_y + 45
        end
        core.push_clip_rect(x, y + self.header_h, w - panel_w - scrollbar_w - 20, h - self.header_h)
    else
        core.push_clip_rect(x, y + self.header_h, w - scrollbar_w - 2, h - self.header_h)
    end

    local cur_y = y + self.header_h + 10 - scroll_y
    local active = self:get_active_lines()
    local s_sel = self.sel_start_line and self.sel_end_line and math.min(self.sel_start_line, self.sel_end_line)
    local e_sel = self.sel_start_line and self.sel_end_line and math.max(self.sel_start_line, self.sel_end_line)
    local in_code_block = false

    for line_idx, line in ipairs(active) do
        local text = tostring(line or "")
        if text:find("^```") then in_code_block = not in_code_block end
        if (cur_y + self.line_h) > (y + self.header_h) and cur_y < (y + h) then
            if s_sel and e_sel and line_idx >= s_sel and line_idx <= e_sel then
                draw_rect_safe(x + 10, cur_y, w - scrollbar_w - 20, self.line_h, { 56, 189, 248, 70 })
            end
            -- 🆕 CTRL+F: Highlight dos matches
            if self.search_active and self.search_match_positions[line_idx] then
                for _, span in ipairs(self.search_match_positions[line_idx]) do
                    local prefix_w = font:get_width(text:sub(1, span[1] - 1))
                    local match_w = font:get_width(text:sub(span[1], span[2]))
                    draw_rect_safe(x + 18 + prefix_w, cur_y, match_w, self.line_h, { 250, 204, 21, 90 })
                end
            end
            if text:find("^```") then
                if not self.raw_mode then draw_rect_safe(x + 14, cur_y + math.floor(self.line_h / 2), w - scrollbar_w - 28, 2, { 60, 60, 75, 255 }) end
--                draw_rect_safe(x + 14, cur_y + math.floor(self.line_h / 2), w - scrollbar_w - 28, 2, { 60, 60, 75, 255 })
            elseif in_code_block and not self.raw_mode then
                draw_rect_safe(x + 14, cur_y, w - scrollbar_w - 28, self.line_h, { 14, 14, 18, 255 })
                draw_rect_safe(x + 14, cur_y, 2, self.line_h, self.raw_mode and { 34, 197, 94, 255 } or { 100, 100, 140, 255 })
                local code_color = text:find("^# ↳") and { 130, 140, 150, 255 } or { 230, 230, 140, 255 }
                draw_text_safe(font, text, x + 24, cur_y + 1, code_color)
            else
                local parts = self.raw_mode and { { text = text, style = { 200, 200, 205, 255 } } } or style_line_markdown(text)
                -- 🛡️ BLINDAGEM+FORENSE (P2): se o splitter comer texto, desenha a
                -- linha inteira plain e conta. Log único por view => sabemos se o
                -- culpado é o splitter Lua ou o arquivo .md (sonda Python confirma).
                local joined = ""
                for _, p in ipairs(parts) do joined = joined .. (p.text or "") end
                local plain_src = text:gsub("^%s*[%-%*%+]%s+", "")
                if #joined < (#plain_src * 0.5) then
                    self._fb_count = (self._fb_count or 0) + 1
                    if not self._fb_logged then
                        self._fb_logged = true
                        if core.log then
                            core.log(string.format(
                                "⚠️ [READER] Blindagem de render acionada (%s). Dump: linha %d = %q",
                                self.doc_path, line_idx, text:sub(1, 80)))
                        end
                    end
                    draw_text_safe(font, text, x + 18, cur_y + 1, { 220, 220, 225, 255 })
                else
                    local cur_x = x + 18
                    for _, p in ipairs(parts) do
                        if p.text and p.text ~= "" then
                            draw_text_safe(font, p.text, cur_x, cur_y + 1, p.style)
                            cur_x = cur_x + font:get_width(p.text)
                        end
                    end
                end
            end
        end
        cur_y = cur_y + self.line_h
    end
    core.pop_clip_rect()
    self:draw_scrollbar()
end

-- ═══════════════════════════════════════════════════════════════════════
-- CONSULT DOC READER VIEW - MOUSE HANDLERS
-- ═══════════════════════════════════════════════════════════════════════

function ConsultDocReaderView:on_mouse_moved(px, py, dx, dy)
    ConsultDocReaderView.super.on_mouse_moved(self, px, py, dx, dy)
    local prev_b, prev_r, prev_c, prev_rel = self.hovered_back, self.hovered_raw_btn, self.hovered_copy_btn, self.hovered_related_btn
    self.hovered_back, self.hovered_raw_btn, self.hovered_copy_btn, self.hovered_related_btn = false, false, false, false
    if self.back_rect and px >= self.back_rect.x and px <= (self.back_rect.x + self.back_rect.w) and py >= self.back_rect.y and py <= (self.back_rect.y + self.back_rect.h) then
        self.hovered_back = true
    end
    if self.raw_btn_rect and px >= self.raw_btn_rect.x and px <= (self.raw_btn_rect.x + self.raw_btn_rect.w) and py >= self.raw_btn_rect.y and py <= (self.raw_btn_rect.y + self.raw_btn_rect.h) then
        self.hovered_raw_btn = true
    end
    if self.copy_btn_rect and px >= self.copy_btn_rect.x and px <= (self.copy_btn_rect.x + self.copy_btn_rect.w) and py >= self.copy_btn_rect.y and py <= (self.copy_btn_rect.y + self.copy_btn_rect.h) then
        self.hovered_copy_btn = true
    end
    if self.related_btn_rect and px >= self.related_btn_rect.x and px <= (self.related_btn_rect.x + self.related_btn_rect.w) and py >= self.related_btn_rect.y and py <= (self.related_btn_rect.y + self.related_btn_rect.h) then
        self.hovered_related_btn = true
    end
    local scrollbar_w = (style.scrollbar_size or 8) + 6
    if self.is_selecting and py > (self.position.y + self.header_h) and px < (self.position.x + self.size.x - scrollbar_w) then
        local line_idx = math.floor((py - self.position.y - self.header_h + self.scroll.y) / self.line_h) + 1
        self.sel_end_line = math.max(1, math.min(#self:get_active_lines(), line_idx))
        core.redraw = true
    end
    if prev_b ~= self.hovered_back or prev_r ~= self.hovered_raw_btn or prev_c ~= self.hovered_copy_btn or prev_rel ~= self.hovered_related_btn then
        core.redraw = true
    end
end

function ConsultDocReaderView:on_mouse_pressed(button, px, py, clicks)
    local scrollbar_w = (style.scrollbar_size or 8) + 6
    if px >= (self.position.x + self.size.x - scrollbar_w) then
        self.is_selecting = false
        return ConsultDocReaderView.super.on_mouse_pressed(self, button, px, py, clicks)
    end
    if button == "left" then
        if self.hovered_back and self.parent_search_view then
            open_in_right_panel(self.parent_search_view, "🔍 Retornado aos resultados.")
            return true
        end
        if self.hovered_raw_btn then
            self.raw_mode = not self.raw_mode
            core.redraw = true
            return true
        end
        if self.hovered_copy_btn then
            self:copy_selection_to_clipboard()
            return true
        end
        if self.hovered_related_btn then
            if self.showing_related then
                self.showing_related = false
            else
                self:show_related_docs()
            end
            core.redraw = true
            return true
        end
        if self.showing_related and self.related_docs then
            for idx, related in ipairs(self.related_docs) do
                if related.rect and px >= related.rect.x and px <= (related.rect.x + related.rect.w) and py >= related.rect.y and py <= (related.rect.y + related.rect.h) then
                    self:open_related_doc(idx)
                    return true
                end
            end
        end
        -- 🆕 CTRL+F: Fechar busca
        if self.close_search_btn_rect and px >= self.close_search_btn_rect.x and px <= (self.close_search_btn_rect.x + self.close_search_btn_rect.w) and py >= self.close_search_btn_rect.y and py <= (self.close_search_btn_rect.y + self.close_search_btn_rect.h) then
            self:clear_search()
            return true
        end
        if py > (self.position.y + self.header_h) then
            local line_idx = math.floor((py - self.position.y - self.header_h + self.scroll.y) / self.line_h) + 1
            self.is_selecting = true
            self.sel_start_line = math.max(1, math.min(#self:get_active_lines(), line_idx))
            self.sel_end_line = self.sel_start_line
            core.redraw = true
        end
    end
    return ConsultDocReaderView.super.on_mouse_pressed(self, button, px, py, clicks)
end

function ConsultDocReaderView:on_mouse_released(button, px, py)
    if button == "left" and self.is_selecting then
        self.is_selecting = false
    end
    return ConsultDocReaderView.super.on_mouse_released(self, button, px, py)
end

-- 🛡️ FIX D3: Escape é tratado LOCALMENTE (só com busca ativa), sem keymap global
function ConsultDocReaderView:on_key_pressed(key, ...)
    if key == "escape" and self.search_active then
        self:clear_search()
        return true
    end
    return ConsultDocReaderView.super.on_key_pressed(self, key, ...)
end

-- ═══════════════════════════════════════════════════════════════════════
-- TRANSIÇÃO: ABERTURA DO DOCUMENTO NO LEITOR
-- ═══════════════════════════════════════════════════════════════════════

function ConsultSearchView:open_selected(idx)
    local item = self.results[idx]
    if not item or not item.path or self.is_loading_doc then return end
    self.is_loading_doc = true
    local py_exe, udir, p_sep = get_doxoade_python_exe(), USERDIR or ".", PATHSEP or "/"
    local doxoade_dir = udir .. p_sep .. ".doxoade"
    ensure_dir(doxoade_dir)
    local out_md_win, out_md_py = to_native_path(doxoade_dir .. p_sep .. "consult_active_doc.md"), to_python_path(doxoade_dir .. p_sep .. "consult_active_doc.md")
    local runner_py = to_native_path(doxoade_dir .. p_sep .. "run_read.py")
    pcall(os.remove, out_md_win)
    pcall(os.remove, runner_py)
    core.log(string.format("📄 [CONSULT READ] Abrindo: '%s'", tostring(item.title)))
    local f_run = io.open(runner_py, "w")
    if not f_run then self.is_loading_doc = false; return end
    local script_content = string.format([=[# -*- coding: utf-8 -*-
import sys, traceback, sqlite3
from pathlib import Path
stderr_path = Path(%q) / "run_read.stderr"
try:
    stderr_path.parent.mkdir(parents=True, exist_ok=True)
    sys.stderr = open(stderr_path, "w", encoding="utf-8")
except Exception: pass
db_path = Path.home() / ".doxoade" / "consult_docs_fts5.db"
doc_path = %q
out_path = Path(%q)
try:
    conn = sqlite3.connect(str(db_path), timeout=5.0)
    row = conn.execute("SELECT title, content FROM docs WHERE path = ? LIMIT 1;", (doc_path,)).fetchone()
    if not row:
        row = conn.execute("SELECT title, content FROM docs WHERE path LIKE ? ORDER BY length(path) LIMIT 1;", (f"%%{doc_path}%%",)).fetchone()
    conn.close()
    if row and row[1]:
        title, content = row
        md = content if content.strip().startswith("# ") else f"# 📖 {title}\n\n{content}\n"
    else:
        md = f"# ⚠️ Documento não localizado.\n\nPath: `{doc_path}`\n\n"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding="utf-8")
except Exception as e:
    try:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(f"# ⚠️ Erro:\n\n```\n{type(e).__name__}: {e}\n```\n", encoding="utf-8")
    except Exception: pass
]=], doxoade_dir, item.path, out_md_py)
    f_run:write(script_content)
    f_run:close()
    local t0, exec_cmd = os.clock(), string.format('"%s" "%s"', py_exe, runner_py)
    if core.log then core.log("🔍 [CONSULT READ] Exec: " .. exec_cmd) end
    local ok_exec = pcall(system.exec, exec_cmd)
    if not ok_exec then
        core.log("❌ [CONSULT READ] system.exec FALHOU")
        self.is_loading_doc = false
        return
    end
    local search_view = self
    core.add_thread(function()
        for i = 1, 150 do
            coroutine.yield(0.05)
            local info = system.get_file_info(out_md_win)
            if info and (info.size or 0) > 10 then
                local md_lines = {}
                local f = io.open(out_md_win, "r")
                if f then
                    for line in f:lines() do
                        table.insert(md_lines, line)
                    end
                    f:close()
                end
                local reader = ConsultDocReaderView(item.title, item.path, md_lines, search_view)
                open_in_right_panel(reader, string.format("📖 %s", item.title:sub(1, 25)))
                search_view.is_loading_doc = false
                return
            end
        end
        search_view.is_loading_doc = false
        core.log("❌ [CONSULT READ] TIMEOUT")
    end)
end

-- ═══════════════════════════════════════════════════════════════════════
-- ORQUESTRAÇÃO DE BUSCA ULTRA-RÁPIDA
-- ═══════════════════════════════════════════════════════════════════════

local function execute_docs_search_interactive(query)
    if not query or query:match("^%s*$") then return end
    local py_exe, udir, p_sep = get_doxoade_python_exe(), USERDIR or ".", PATHSEP or "/"
    local doxoade_dir = udir .. p_sep .. ".doxoade"
    ensure_dir(doxoade_dir)
    local out_file_win, out_file_py = to_native_path(doxoade_dir .. p_sep .. "consult_search.lua"), to_python_path(doxoade_dir .. p_sep .. "consult_search.lua")
    local runner_py = to_native_path(doxoade_dir .. p_sep .. "run_consult.py")
    pcall(os.remove, out_file_win)
    pcall(os.remove, runner_py)
    local f_run = io.open(runner_py, "w")
    if not f_run then return end
    local script_content = string.format([=[# -*- coding: utf-8 -*-
import sqlite3, re
from pathlib import Path
db_path = Path.home() / ".doxoade" / "consult_docs_fts5.db"
query = %q
out_path = Path(%q)
try:
    conn = sqlite3.connect(str(db_path), timeout=15.0)
    clean_q = re.sub(r'[^\w\s]', ' ', query).strip()
    tokens = clean_q.split()
    fts_query = " OR ".join([f'"{tok}"*' for tok in tokens])
    sql = "SELECT path, title, snippet(docs_fts, 3, '\x02', '\x03', '...', 60) FROM docs_fts WHERE docs_fts MATCH ? ORDER BY rank LIMIT 25;"
    results = conn.execute(sql, (fts_query,)).fetchall()
    conn.close()
except Exception: results = []
def clean_lua_str(value):
    if value is None: return ""
    clean = str(value).replace("\x02", "\u200B").replace("\x03", "\u200C").replace("\\", "\\\\").replace('"', '\\"').replace("\r", "").replace("\n", "\\n")
    return clean.replace("\u200B", "\2").replace("\u200C", "\3")
lines = ["return {", f'  query = "{clean_lua_str(query)}",', f'  total = {len(results)},', "  results = {"]
for path, title, snippet in results:
    lines.extend(["    {", f'      title = "{clean_lua_str(title)}",', f'      path = "{clean_lua_str(path)}",', f'      snippet = "{clean_lua_str(snippet or title)}"', "    },"])
lines.extend(["  }", "}"])
out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text("\n".join(lines), encoding="utf-8")
]=], query, out_file_py)
    f_run:write(script_content)
    f_run:close()
    system.exec(string.format('"%s" "%s"', py_exe, runner_py))
    core.add_thread(function()
        local t0 = os.clock()
        for _ = 1, 100 do
            coroutine.yield(0.05)
            local info = system.get_file_info(out_file_win)
            if info and (info.size or 0) > 10 then
                local ok, data = pcall(dofile, out_file_win)
                if ok and type(data) == "table" and data.results then
                    open_in_right_panel(ConsultSearchView(query, data), string.format("✔ %d resultado(s) em %dms.", data.total or #data.results, math.floor((os.clock() - t0) * 1000)))
                end
                return
            end
        end
    end)
end

-- ═══════════════════════════════════════════════════════════════════════
-- COMANDOS E KEYMAPS (COM DISPATCHER UNIVERSAL DE CTRL+F)
-- ═══════════════════════════════════════════════════════════════════════

command.add(nil, {
    ["doxoade:open-search-docs-hub"] = function()
        core.command_view:enter("🔍 Buscar Documentação Python (Ex: asyncio, json): ", {
            submit = function(text) execute_docs_search_interactive(text) end
        })
    end,
    ["doxoade:consult-selection-or-word"] = function()
        local view = core.active_view
        local doc = view and view.doc
        local query = nil
        if doc and doc.get_selection then
            local l1, c1, l2, c2 = doc:get_selection(true)
            local has_sel = (l1 ~= l2) or (c1 ~= c2)
            if has_sel then
                query = doc:get_text(l1, c1, l2, c2)
            else
                local line, col = doc:get_selection(true)
                if line and doc.lines then
                    local text = doc.lines[line] or ""
                    local s = col or 1
                    while s > 1 and text:sub(s - 1, s - 1):match("[%w_%.]") do s = s - 1 end
                    local e = col or 1
                    while e <= #text and text:sub(e, e):match("[%w_%.]") do e = e + 1 end
                    if s < e then query = text:sub(s, e - 1) end
                end
            end
        end
        if query and query ~= "" then
            execute_docs_search_interactive(query)
        else
            command.perform("doxoade:open-search-docs-hub")
        end
    end,
    -- 🆕 DISPATCHER UNIVERSAL DE CTRL+F
    ["doxoade:universal-find"] = function()
        local v = core.active_view
        if v and v.is and v:is(ConsultDocReaderView) then
            core.command_view:enter("🔍 Buscar neste documento: ", {
                text = v.search_query or "",
                submit = function(text) v:perform_search(text) end
            })
        else
            command.perform("find-replace:find")
        end
    end,
    ["doxoade:universal-find-next"] = function()
        local v = core.active_view
        if v and v.is and v:is(ConsultDocReaderView) then
            v:search_next()
        else
            command.perform("find-replace:repeat-find")
        end
    end,
    ["doxoade:universal-find-prev"] = function()
        local v = core.active_view
        if v and v.is and v:is(ConsultDocReaderView) then
            v:search_prev()
        else
            command.perform("find-replace:previous-find")
        end
    end,
    ["doxoade:consult-search-clear"] = function()
        local v = core.active_view
        if v and v.is and v:is(ConsultDocReaderView) then

            v:clear_search()
        end
    end,
    ["doxoade:universal-copy"] = function()
      local v = core.active_view
      if v and v.is and v:is(ConsultDocReaderView) then
        v:copy_selection_to_clipboard()
      else
        command.perform("doc:copy")
      end
    end,
})

command.add(function()
    local av = core.active_view
    return av and type(av.is) == "function" and av:is(ConsultDocReaderView)
end, {
    ["doxoade:copy-reader-selection"] = function()
        if core.active_view and core.active_view.copy_selection_to_clipboard then
            core.active_view:copy_selection_to_clipboard()
        end
    end
})

keymap.add({
    ["ctrl+alt+b"] = "doxoade:open-search-docs-hub",
    ["f1"] = "doxoade:consult-selection-or-word",
    ["ctrl+c"] = "doxoade:universal-copy",
    -- 🛡️ FIX D3: SEM 'escape' e SEM 'ctrl+c' globais (evita conflito real e
    -- regressão do copy no editor). Escape vive em Reader:on_key_pressed.
    ["ctrl+f"] = "doxoade:universal-find",
    ["f3"] = "doxoade:universal-find-next",
    ["shift+f3"] = "doxoade:universal-find-prev",
}, true)

--[[ ═══════════════════════════════════════════════════════════════════
     🌳 ÁRVORE PEDAGÓGICA (SKILL TREE) — navegação visual da trilha
     Fonte: consult_bridge.py skill_tree → consult_skill_tree.lua
     Estado: mesmo consult_learn.db do CLI (where/next/complete)
     ═══════════════════════════════════════════════════════════════════]]
local STATUS_ICON = { done = "[x]", progress = "[~]", eligible = "[ ]", blocked = "[#]" }
--local STATUS_ICON = { done = "✅", progress = "⟳", eligible = "🟢", blocked = "🔒" }
local STATUS_COLOR = {
  done     = { 110, 231, 183, 255 },
  progress = { 234, 179, 8, 255 },
  eligible = { 56, 189, 248, 255 },
  blocked  = { 120, 120, 128, 255 },
}

local ConsultSkillTreeView = View:extend()

function ConsultSkillTreeView:new(tree)
  ConsultSkillTreeView.super.new(self)
  self.scrollable = true
  self.tree = tree or { vias = {}, stats = { done = 0, total = 0 } }
  self.expanded = {}
  self.rows = {}
  self.hovered = nil
  self.line_h = 20
  self.header_h = 38
  self.font = style.code_font or style.font
  self:flatten()
end

function ConsultSkillTreeView:get_name() return "🌳 Trilha de Aprendizado" end

function ConsultSkillTreeView:flatten()
  self.rows = {}
  for _, via in ipairs(self.tree.vias or {}) do
    local vid = via.id or ""
    table.insert(self.rows, { kind = "via", id = vid, label = via.nome or vid, depth = 0 })
    if self.expanded["via:" .. vid] then
      for _, n in ipairs(via.nodes or {}) do
        table.insert(self.rows, {
          kind = "node", id = n.id, label = n.titulo or n.id,
          status = n.status or "blocked", depth = 1, node = n,
        })
        if self.expanded["node:" .. (n.id or "")] then
          for _, d in ipairs(n.docs or {}) do
            table.insert(self.rows, {
              kind = "doc",
              label = (d.papel or "doc") .. ": " .. (d.path or ""),
              path = d.path, depth = 2,
            })
          end
        end
      end
    end
  end
end

function ConsultSkillTreeView:get_scrollable_size()
  return self.header_h + (#self.rows * self.line_h) + 40
end

function ConsultSkillTreeView:draw()
  self:draw_background(style.background2 or { 20, 20, 24, 255 })
  local x, y, w, h = self.position.x, self.position.y, self.size.x, self.size.y
  local scroll_y = self.scroll.y or 0
  draw_rect_safe(x, y, w, self.header_h, style.background3 or { 30, 30, 36, 255 })
  draw_rect_safe(x, y, w, 2, { 34, 197, 94, 255 })
  local st = self.tree.stats or {}
  draw_text_safe(self.font, string.format(
    "TRILHA — %s/%s nós concluídos · clique no ícone de status = concluir",
    tostring(st.done or 0), tostring(st.total or 0)),
    x + 12, y + 12, { 34, 197, 94, 255 })
  core.push_clip_rect(x, y + self.header_h, w, h - self.header_h)
  local cur_y = y + self.header_h + 6 - scroll_y
  for i, row in ipairs(self.rows) do
    if (cur_y + self.line_h) > y + self.header_h and cur_y < (y + h) then
      local indent = x + 10 + row.depth * 16
      if self.hovered == i then
        draw_rect_safe(x, cur_y, w, self.line_h, { 35, 45, 60, 255 })
      end
      row.rect = { x = x, y = cur_y, w = w, h = self.line_h }
      row.icon_rect = nil
      if row.kind == "via" then
        local marker = self.expanded["via:" .. (row.id or "")] and "▾ " or "▸ "
        draw_text_safe(self.font, marker .. row.label, indent, cur_y + 2, { 251, 191, 36, 255 })
      elseif row.kind == "node" then
        local marker = self.expanded["node:" .. (row.id or "")] and "▾ " or "▸ "
        draw_text_safe(self.font, marker, indent, cur_y + 2, style.dim)
        row.icon_rect = { x = indent + 12, y = cur_y, w = 18, h = self.line_h }
        draw_text_safe(self.font, STATUS_ICON[row.status] or "•", indent + 12, cur_y + 2,
          STATUS_COLOR[row.status] or { 220, 220, 225, 255 })
        draw_text_safe(self.font, row.label, indent + 34, cur_y + 2,
          row.status == "done" and (style.dim or { 140, 140, 150, 255 }) or { 220, 220, 225, 255 })
      else
        draw_text_safe(self.font, "» " .. row.label, indent + 12, cur_y + 2, { 147, 197, 253, 255 })
      end
    end
    cur_y = cur_y + self.line_h
  end
  core.pop_clip_rect()
  self:draw_scrollbar()
end

function ConsultSkillTreeView:on_mouse_moved(px, py, dx, dy)
  ConsultSkillTreeView.super.on_mouse_moved(self, px, py, dx, dy)
  local prev = self.hovered
  self.hovered = nil
  for i, row in ipairs(self.rows) do
    if row.rect and py >= row.rect.y and py <= (row.rect.y + row.rect.h) then
      self.hovered = i; break
    end
  end
  if prev ~= self.hovered then core.redraw = true end
end

function ConsultSkillTreeView:on_mouse_pressed(button, px, py, clicks)
  if button ~= "left" then
    return ConsultSkillTreeView.super.on_mouse_pressed(self, button, px, py, clicks)
  end
  local row = (self.hovered and self.rows[self.hovered]) or nil
  if not row then
    return ConsultSkillTreeView.super.on_mouse_pressed(self, button, px, py, clicks)
  end
  if row.kind == "via" then
    local k = "via:" .. (row.id or "")
    self.expanded[k] = not self.expanded[k]
    self:flatten(); core.redraw = true
    return true
  end
  if row.kind == "node" then
    if row.icon_rect and px >= row.icon_rect.x and px <= (row.icon_rect.x + row.icon_rect.w) then
      request_complete_node(self, row.id)
      return true
    end
    local k = "node:" .. (row.id or "")
    self.expanded[k] = not self.expanded[k]
    self:flatten(); core.redraw = true
    return true
  end
  if row.kind == "doc" and row.path then
    local sv = ConsultSearchView("Trilha→Doc", { results = { { path = row.path, title = row.path } } })
    sv:open_selected(1)
    return true
  end
  return ConsultSkillTreeView.super.on_mouse_pressed(self, button, px, py, clicks)
end

-- Forward declarations (evita vazamento de globais no strict mode do Lite XL)
local request_complete_node
local skill_tree_load
local open_skill_tree

-- 🛡️ FIX: request_complete_node como LOCAL (era global → crash no strict mode)
function request_complete_node(view, node_id)
  if not node_id then return end
  core.add_thread(function()
    local ok = consult_bridge_exec("complete_node", { node_id })
    if ok and core.log then core.log("✅ [TRILHA] Nó concluído: " .. node_id) end
    if view and view.refresh then view:refresh() end
  end)
end

-- 🦺 Lê o rastro forense do bridge (pedido de log detalhado do Victor)
local function _bridge_sidecar_log()
  local home = os.getenv("USERPROFILE") or os.getenv("HOME") or "."
  local s = PATHSEP or "/"
  local lp = home .. s .. ".doxoade" .. s .. "consult_bridge_last.log"
  local f = io.open(lp, "r")
  if not f then return "(sem log do bridge em " .. lp .. ")" end
  local content = f:read("*a"); f:close()
  return content:sub(-600)
end

-- 🛡️ FIX P3+P4: file-based polling (igual 08b) — evita json.decode e garante
-- que o arquivo exista antes do dofile. Thread-safe, não congela UI.
-- Agora passa o map_path ABSOLUTO (imune a _HERE deslocado na cópia) e,
-- em timeout, despeja o log do bridge no core.log (diagnóstico completo).
local function skill_tree_load()
  local s = PATHSEP or "/"
  local out = (USERDIR or ".") .. s .. ".doxoade" .. s .. "consult_skill_tree.lua"
  local map_path = (core.project_dir or "") .. s .. "doxoade" .. s .. "docs" .. s .. "Protocols" .. s .. "skill_tree_map.json"
  pcall(os.remove, out)
  consult_bridge_exec("skill_tree", { out, map_path })
  -- polling: até 4s esperando o bridge Python gravar o arquivo
  for _ = 1, 40 do
    local info = system.get_file_info(out)
    if info and (info.size or 0) > 10 then
      local ok, data = pcall(dofile, out)
      if ok and type(data) == "table" then
        if data.error and core.log then
          core.log("⚠️ [TRILHA] Bridge reportou: " .. tostring(data.error))
        end
        return data
      end
      if core.log then core.log("⚠️ [TRILHA] Arquivo gerado mas inválido: " .. tostring(out)) end
      return nil
    end
    coroutine.yield(0.1)
  end
  if core.log then
    core.log("❌ [TRILHA] Timeout: bridge não gerou " .. out)
    core.log("🦺 [BRIDGE LOG] " .. _bridge_sidecar_log():gsub("\n", " ⏎ "))
  end
  return nil
end

function ConsultSkillTreeView:refresh()
  local data = skill_tree_load()
  if data then
    self.tree = data
    self:flatten()
    core.redraw = true
  end
end

open_skill_tree = function()
  core.add_thread(function()
    local data = skill_tree_load()
    if data then
      open_in_right_panel(ConsultSkillTreeView(data), "🌳 Trilha de aprendizado aberta.")
    elseif core.log then
      core.log("❌ [TRILHA] Falha ao carregar a árvore (bridge ou mapa ausente).")
    end
  end)
end

command.add(nil, {
  ["doxoade:consult-skill-tree"] = function() open_skill_tree() end,
})
keymap.add({ ["alt+b"] = "doxoade:consult-skill-tree" }, true)

-- ═══════════════════════════════════════════════════════════════════
-- EXPORTAÇÃO GLOBAL (para 08b_pot_panel_index_harvest.lua)
-- ═══════════════════════════════════════════════════════════════════

rawset(_G, "DOXOADE_CONSULT_VIEWS", { Search = ConsultSearchView, Reader = ConsultDocReaderView })

if core.log then
    core.log("✅ [CONSULT] 08c_consult.lua carregado — Views exportadas") end
