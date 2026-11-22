-- doxoade/commands/lite_xl_systems/template/08b_pot_panel_index_harvest.lua
--[[
Módulo complementar do Consult Studio V4 — Índice (A1) + Colheita de Código (B1).
Monkey-patcha os chips "🗂️ Índice" e "🧾 Códigos" nos headers do
ConsultSearchView e ConsultDocReaderView (exportados pelo 08_pot_panel).
Transporte: harvest -> .md (io.open); index -> .lua (dofile). Reusa padrão open_selected.
Compliance: ProDeNov 1.2.1 | PASC-6.1 | Limite < 50KB.
]]
local core    = require "core"
local View    = require "core.view"
local command = require "core.command"
local keymap  = require "core.keymap"
local style   = require "core.style"
local system  = rawget(_G, "system") or (pcall(require, "system") and require("system") or nil)

local rencache = rawget(_G, "rencache") or (pcall(require, "core.rencache") and require("core.rencache") or nil)
local native_renderer = rawget(_G, "renderer") or (pcall(require, "renderer") and require("renderer") or nil)

local function draw_rect_safe(x, y, w, h, c)
    if not c or type(c) ~= "table" then c = { 128, 128, 128, 255 } end
    if rencache and rencache.draw_rect then rencache.draw_rect(x, y, w, h, c)
    elseif native_renderer and native_renderer.draw_rect then native_renderer.draw_rect(x, y, w, h, c) end
end
local function draw_text_safe(font, text, x, y, c)
    if not font or not text or text == "" then return end
    if type(c) ~= "table" or not c[1] then c = { 255, 255, 255, 255 } end
    if not c[4] then c[4] = 255 end
    if rencache and rencache.draw_text then rencache.draw_text(font, text, x, y, c)
    elseif native_renderer and native_renderer.draw_text then native_renderer.draw_text(font, text, x, y, c) end
end

-- ── Caminhos / ponte ──
local _BRIDGE_RESOLVED = nil
local function bridge_path()
    if _BRIDGE_RESOLVED then return _BRIDGE_RESOLVED end
    local s = PATHSEP or "/"
    -- Candidatos: raiz do projeto (canônico) → USERDIR → HOME
    local candidates = {}
    if core.project_dir then
        candidates[#candidates+1] = core.project_dir .. s .. "doxoade" .. s ..
            "commands" .. s .. "consult_systems" .. s .. "consult_bridge.py"
    end
    local u = USERDIR or "."
    candidates[#candidates+1] = u .. s .. "doxoade" .. s .. "commands" .. s ..
        "consult_systems" .. s .. "consult_bridge.py"
    candidates[#candidates+1] = u .. s .. ".doxoade" .. s .. "consult_bridge.py"
    local home = os.getenv("USERPROFILE") or os.getenv("HOME") or "."
    candidates[#candidates+1] = home .. s .. ".doxoade" .. s .. "consult_bridge.py"
    for _, c in ipairs(candidates) do
        if system and system.get_file_info and system.get_file_info(c) then
            _BRIDGE_RESOLVED = c
            if core.log then core.log("🔗 [CONSULT2] Bridge resolvido: " .. c) end
            return c
        end
    end
    return candidates[1]  -- para a mensagem de erro apontar o alvo certo
end
local function cfg_file(name)
    local u = USERDIR or "."
    local s = PATHSEP or "/"
    return u .. s .. ".doxoade" .. s .. name
end
local function py_exe()
    if rawget(_G, "DOXOADE_GET_PYTHON") then
        return rawget(_G, "DOXOADE_GET_PYTHON")()
    end
    return "python"
end

-- ── Dispara bridge -> arquivo, com polling em thread (igual open_selected) ──
local function run_bridge_to_file(args, out_file, on_ready)
    local bp = bridge_path()
    if not (system and system.get_file_info and system.get_file_info(bp)) then
        if core.log then core.log("❌ [CONSULT2] Bridge ausente: " .. bp) end
        return
    end
    local parts = { '"' .. py_exe() .. '"', '"' .. bp .. '"' }
    for _, a in ipairs(args) do parts[#parts + 1] = '"' .. tostring(a) .. '"' end
    local cmd = table.concat(parts, " ")
    pcall(system.exec, cmd)
    core.add_thread(function()
        for i = 1, 150 do
            coroutine.yield(0.05)
            local info = system.get_file_info(out_file)
            if info and (info.size or 0) > 8 then
                on_ready(out_file)
                return
            end
        end
        if core.log then core.log("❌ [CONSULT2] Timeout aguardando: " .. out_file) end
    end)
end

-- ── ConsultIndexView (A1 — árvore global navegável) ──
local ConsultIndexView = View:extend()
function ConsultIndexView:new(tree)
    ConsultIndexView.super.new(self)
    self.scrollable = true
    self.tree = tree or {}
    self.expanded = {}          -- [prefixo] = true
    self.rows = {}              -- cache de linhas visíveis
    self.hovered = nil
    self.line_h = 20
    self.header_h = 38
    self.font = style.code_font or style.font
    self:flatten()
end
function ConsultIndexView:get_name() return "🗂️ Índice do Corpus" end
function ConsultIndexView:flatten()
    self.rows = {}
    local function walk(nodes, depth, prefix)
        for _, n in ipairs(nodes or {}) do
            local key = (prefix == "" and n.label) or (prefix .. "/" .. n.label)
            local is_leaf = (not n.children) or #n.children == 0
            table.insert(self.rows, {
                label = n.label, count = n.count or 0, depth = depth,
                path = n.path, is_leaf = is_leaf, key = key,
                expandable = not is_leaf,
            })
            if is_leaf and n.path then
                -- folha-doc: não desce
            elseif n.children and self.expanded[key] then
                walk(n.children, depth + 1, key)
            end
        end
    end
    walk(self.tree, 0, "")
end
function ConsultIndexView:get_scrollable_size()
    return self.header_h + (#self.rows * self.line_h) + 40
end
function ConsultIndexView:draw()
    self:draw_background(style.background2 or { 20, 20, 24, 255 })
    local x, y, w, h = self.position.x, self.position.y, self.size.x, self.size.y
    local scroll_y = self.scroll.y or 0
    draw_rect_safe(x, y, w, self.header_h, style.background3 or { 30, 30, 36, 255 })
    draw_rect_safe(x, y, w, 2, { 56, 189, 248, 255 })
    draw_text_safe(self.font, string.format("🗂️ Índice — %d nós visíveis", #self.rows),
                   x + 12, y + 12, { 56, 189, 248, 255 })
    core.push_clip_rect(x, y + self.header_h, w, h - self.header_h)
    local cur_y = y + self.header_h + 6 - scroll_y
    for i, row in ipairs(self.rows) do
        if (cur_y + self.line_h) > y + self.header_h and cur_y < (y + h) then
            local indent = x + 10 + row.depth * 16
            local hov = (self.hovered == i)
            if hov then draw_rect_safe(x, cur_y, w, self.line_h, { 35, 45, 60, 255 }) end
            local marker = row.expandable and (self.expanded[row.key] and "▾ " or "▸ ") or "  "
            local col = row.is_leaf and { 220, 220, 225, 255 } or { 34, 197, 94, 255 }
            draw_text_safe(self.font, marker .. row.label, indent, cur_y + 2, col)
            draw_text_safe(self.font, string.format("  (%d)", row.count),
                           indent + self.font:get_width(marker .. row.label) + 4, cur_y + 2, style.dim)
            row.rect = { x = x, y = cur_y, w = w, h = self.line_h }
        end
        cur_y = cur_y + self.line_h
    end
    core.pop_clip_rect()
    self:draw_scrollbar()
end
function ConsultIndexView:on_mouse_moved(px, py, dx, dy)
    ConsultIndexView.super.on_mouse_moved(self, px, py, dx, dy)
    local prev = self.hovered
    self.hovered = nil
    for i, row in ipairs(self.rows) do
        if row.rect and py >= row.rect.y and py <= (row.rect.y + row.rect.h) then
            self.hovered = i; break
        end
    end
    if prev ~= self.hovered then core.redraw = true end
end
function ConsultIndexView:on_mouse_pressed(button, px, py, clicks)
    if button == "left" and self.hovered then
        local row = self.rows[self.hovered]
        if row then
            if row.is_leaf and row.path then
                -- Lógica inline para evitar qualquer problema de escopo/hoisting no Lua strict
                local V = rawget(_G, "DOXOADE_CONSULT_VIEWS")
                if V and V.Search then
                    local sv = V.Search("Índice→Doc", { results = { { path = row.path, title = row.path } } })
                    sv:open_selected(1)
                end
                return true
            elseif row.expandable then
                self.expanded[row.key] = not self.expanded[row.key]
                self:flatten()
                core.redraw = true
                return true
            end
        end
    end
    return ConsultIndexView.super.on_mouse_pressed(self, button, px, py, clicks)
end

-- ── Abre doc pelo path (reusa a View de busca do 08) ──
local function open_doc_from_path(path)
    local V = rawget(_G, "DOXOADE_CONSULT_VIEWS")
    if not V or not V.Search then return end
    local sv = V.Search("Índice→Doc", { results = { { path = path, title = path } } })
    sv:open_selected(1)
end

-- ── open_in_right_panel (reimplementação curta, idempotente e LOCAL para evitar erro de global) ──
local function get_leaves(n, list)
    list = list or {}
    if not n then return list end
    if n.type == "leaf" and not n.locked then list[#list + 1] = n
    elseif n.type ~= "leaf" then get_leaves(n.a, list); get_leaves(n.b, list) end
    return list
end
local function open_in_right_panel(view, msg)
    local leaves = get_leaves(core.root_view.root_node)
    local node = (#leaves >= 2) and leaves[#leaves] or (leaves[1] and leaves[1]:split("right"))
                 or core.root_view.root_node:get_primary_node()
    if node.add_view then node:add_view(view) end
    core.set_active_view(view)
    if msg and core.log then core.log(msg) end
    core.redraw = true
end

-- ── Ações públicas ──
local function do_index()
    local out = cfg_file("consult_index.lua")
    run_bridge_to_file({ "index", out }, out, function(f)
        local ok, data = pcall(dofile, f)
        if ok and type(data) == "table" and data.tree then
            open_in_right_panel(ConsultIndexView(data.tree), "🗂️ Índice do corpus aberto.")
        elseif core.log then
            core.log("❌ [CONSULT2] Falha ao carregar índice.")
        end
    end)
end
local function do_harvest(query)
    local out = cfg_file("consult_harvest.md")
    run_bridge_to_file({ "harvest", query, out }, out, function(f)
        local lines = {}
        local fh = io.open(f, "r")
        if fh then for l in fh:lines() do lines[#lines + 1] = l end fh:close() end
        local V = rawget(_G, "DOXOADE_CONSULT_VIEWS")
        if V and V.Reader then
            local r = V.Reader("🧾 Códigos: " .. query, "harvest:" .. query, lines, nil)
            open_in_right_panel(r, string.format("🧾 %d linhas colhidas.", #lines))
        end
    end)
end

-- ── Chips nos headers (monkey-patch) ──
local function draw_chips(self, x, y, w, header_h, is_search)
    local font = self.font_title or style.font
    local labels = { "🗂️ Índice", "🧾 Códigos" }
    local chip_w, chip_h, gap = 110, 24, 8
    local total = (#labels * chip_w) + ((#labels - 1) * gap)
    local cx = x + w - total - 12
    local cy = y + math.floor((header_h - chip_h) / 2)
    self._chip_rects = {}
    for i, lbl in ipairs(labels) do
        local hov = (self._hovered_chip == i)
        draw_rect_safe(cx, cy, chip_w, chip_h, hov and { 50, 60, 75, 255 } or { 40, 40, 48, 255 })
        draw_rect_safe(cx, cy, chip_w, 1, { 56, 189, 248, hov and 255 or 120 })
        draw_text_safe(font, lbl, cx + 8, cy + 5, hov and { 255, 255, 255, 255 } or { 200, 200, 210, 255 })
        self._chip_rects[i] = { x = cx, y = cy, w = chip_w, h = chip_h }
        cx = cx + chip_w + gap
    end
end

local function install_patches()
    local V = rawget(_G, "DOXOADE_CONSULT_VIEWS")
    if not V then
        if core.log then core.log("⚠️ [CONSULT2] Views do 08 não exportadas; chips indisponíveis.") end
        return
    end

    -- Search: desenha chips + trata clique
    if V.Search and V.Search.draw then
        local orig_draw = V.Search.draw
        V.Search.draw = function(self, ...)
            orig_draw(self, ...)
            draw_chips(self, self.position.x, self.position.y, self.size.x, self.header_h, true)
        end
        local orig_press = V.Search.on_mouse_pressed
        V.Search.on_mouse_pressed = function(self, button, px, py, clicks)
            if button == "left" and self._chip_rects then
                for i, r in ipairs(self._chip_rects) do
                    if px >= r.x and px <= r.x + r.w and py >= r.y and py <= r.y + r.h then
                        if i == 1 then do_index() else do_harvest(self.query) end
                        return true
                    end
                end
            end
            return orig_press(self, button, px, py, clicks)
        end
        local orig_move = V.Search.on_mouse_moved
        V.Search.on_mouse_moved = function(self, px, py, dx, dy)
            orig_move(self, px, py, dx, dy)
            local prev = self._hovered_chip
            self._hovered_chip = nil
            if self._chip_rects then
                for i, r in ipairs(self._chip_rects) do
                    if px >= r.x and px <= r.x + r.w and py >= r.y and py <= r.y + r.h then
                        self._hovered_chip = i; break
                    end
                end
            end
            if prev ~= self._hovered_chip then core.redraw = true end
        end
    end

    -- Reader: desenha chips + trata clique
    if V.Reader and V.Reader.draw then
        local orig_draw = V.Reader.draw
        V.Reader.draw = function(self, ...)
            orig_draw(self, ...)
            draw_chips(self, self.position.x, self.position.y, self.size.x, self.header_h, false)
        end
        local orig_press = V.Reader.on_mouse_pressed
        V.Reader.on_mouse_pressed = function(self, button, px, py, clicks)
            if button == "left" and self._chip_rects then
                for i, r in ipairs(self._chip_rects) do
                    if px >= r.x and px <= r.x + r.w and py >= r.y and py <= r.y + r.h then
                        if i == 1 then do_index() else do_harvest(self.doc_path) end
                        return true
                    end
                end
            end
            return orig_press(self, button, px, py, clicks)
        end
        local orig_move = V.Reader.on_mouse_moved
        V.Reader.on_mouse_moved = function(self, px, py, dx, dy)
            orig_move(self, px, py, dx, dy)
            local prev = self._hovered_chip
            self._hovered_chip = nil
            if self._chip_rects then
                for i, r in ipairs(self._chip_rects) do
                    if px >= r.x and px <= r.x + r.w and py >= r.y and py <= r.y + r.h then
                        self._hovered_chip = i; break
                    end
                end
            end
            if prev ~= self._hovered_chip then core.redraw = true end
        end
    end
end

-- ── Comandos + atalhos ──
command.add(nil, {
    ["doxoade:consult-index"]  = function() do_index() end,
    ["doxoade:consult-harvest"] = function()
        local v = core.active_view
        local q = (v and v.query) or (v and v.doc_path) or ""
        if q == "" then
            core.command_view:enter("🧾 Colher código de:", { submit = function(t) do_harvest(t) end })
        else
            do_harvest(q)
        end
    end,
})
--keymap.add { ["ctrl+alt+i"] = "doxoade:consult-index", ["ctrl+alt+k"] = "doxoade:consult-harvest" }

rawset(_G, "_DOXOADE_CONSULT2", { do_index = do_index, do_harvest = do_harvest })

-- Patcha quando as views do 08 estiverem prontas (08 carrega antes de 08b no init).
local function try_install()
    if rawget(_G, "DOXOADE_CONSULT_VIEWS") then install_patches(); return true end
    return false
end
if not try_install() then
    core.add_thread(function()
        for _ = 1, 40 do
            coroutine.yield(0.1)
            if try_install() then return end
        end
        if core.log then core.log("⚠️ [CONSULT2] Views não encontradas em 4s; chips não instalados.") end
    end)
end
