-- doxoade/commands/lite_xl_systems/template/15b_merge_marker_guard.lua
local core = require "core"
local style = require "core.style"
local command = require "core.command"
local keymap = require "core.keymap"
local DocView = require "core.docview"

local rencache = rawget(_G, "rencache") or (pcall(require, "core.rencache") and require("core.rencache") or nil)
local native_renderer = rawget(_G, "renderer") or (pcall(require, "renderer") and require("renderer") or nil)

local function draw_rect_safe(x, y, w, h, color)
    if not color or type(color) ~= "table" then color = { 128, 128, 128, 255 } end
    if rencache and rencache.draw_rect then
        rencache.draw_rect(x, y, w, h, color)
    elseif native_renderer and native_renderer.draw_rect then
        native_renderer.draw_rect(x, y, w, h, color)
    end
end

-- Padrões estritos de conflito de merge Git (evita falsos positivos em comentários ou código Lua)
local MERGE_MARKERS = {
    ['<<<<<<<'] = { 
        pattern = "^%s*<<<<<<<%s+", 
        color = { 239, 68, 68, 50 }, 
        strip = { 239, 68, 68, 255 } 
    },
    ['======='] = { 
        pattern = "^%s*=======%s*$", 
        color = { 234, 179, 8, 50 },  
        strip = { 234, 179, 8, 255 }  
    },
    ['>>>>>>>'] = { 
        pattern = "^%s*>>>>>>>%s+", 
        color = { 59, 130, 246, 50 }, 
        strip = { 59, 130, 246, 255 } 
    },
}

local original_draw_line_body = DocView.draw_line_body

function DocView:draw_line_body(line_idx, x, y)
    local line_text = self.doc.lines[line_idx]
    if line_text then
        for marker_name, theme in pairs(MERGE_MARKERS) do
            -- A mágica: só destaca se a linha COMEÇAR com o padrão exato do Git
            if line_text:match(theme.pattern) then
                local line_h = self:get_line_height()
                local w = self.size.x
                
                -- Fundo translúcido na linha inteira
                if core.push_clip_rect then pcall(core.push_clip_rect, x, y, w, line_h) end
                draw_rect_safe(x, y, w, line_h, theme.color)
                
                -- Faixa lateral indicativa (estilo gutter de erro)
                draw_rect_safe(x, y, 4, line_h, theme.strip)
                
                if core.pop_clip_rect then pcall(core.pop_clip_rect) end
                break
            end
        end
    end
    return original_draw_line_body(self, line_idx, x, y)
end

-- Navegação entre BLOCOS de conflito (não marcadores individuais)
command.add("core.docview", {
    ["doxoade:next-conflict-block"] = function()
        local view = core.active_view
        local doc = view and view.doc
        if not doc or not doc.lines then return end

        local current_line = 1
        if type(doc.get_selection) == "function" then
            current_line = select(1, doc:get_selection()) or 1
        end

        local total_lines = #doc.lines
        local found_line = nil

        -- Busca próximo <<<<<<< a partir da linha atual + 1
        for i = current_line + 1, total_lines do
            local line = doc.lines[i]
            if line and line:match("^%s*<<<<<<<%s") then
                found_line = i
                break
            end
        end

        -- Loop: se não achou pra frente, busca do início
        if not found_line then
            for i = 1, current_line do
                local line = doc.lines[i]
                if line and line:match("^%s*<<<<<<<%s") then
                    found_line = i
                    break
                end
            end
        end

        if found_line then
            if type(doc.set_selection) == "function" then
                doc:set_selection(found_line, 1, found_line, 1)
            end
            if view.scroll_to_line then view:scroll_to_line(found_line, true) end
            core.log(string.format("🐺 [MA'AT] Conflito %s (linha %d)", "→", found_line))
        else
            core.log("✔ [MA'AT] Nenhum bloco de conflito neste arquivo.")
        end
    end,

    ["doxoade:prev-conflict-block"] = function()
        local view = core.active_view
        local doc = view and view.doc
        if not doc or not doc.lines then return end

        local current_line = 1
        if type(doc.get_selection) == "function" then
            current_line = select(1, doc:get_selection()) or 1
        end

        local total_lines = #doc.lines
        local found_line = nil

        -- Busca <<<<<<< anterior
        for i = current_line - 1, 1, -1 do
            local line = doc.lines[i]
            if line and line:match("^%s*<<<<<<<%s") then
                found_line = i
                break
            end
        end

        -- Loop: se não achou pra trás, busca do final
        if not found_line then
            for i = total_lines, current_line, -1 do
                local line = doc.lines[i]
                if line and line:match("^%s*<<<<<<<%s") then
                    found_line = i
                    break
                end
            end
        end

        if found_line then
            if type(doc.set_selection) == "function" then
                doc:set_selection(found_line, 1, found_line, 1)
            end
            if view.scroll_to_line then view:scroll_to_line(found_line, true) end
            core.log(string.format("🐺 [MA'AT] Conflito %s (linha %d)", "←", found_line))
        else
            core.log("✔ [MA'AT] Nenhum bloco de conflito neste arquivo.")
        end
    end,
    ["doxoade:jump-to-next-merge-conflict"] = function()
        local view = core.active_view
        local doc = view and view.doc
        if not doc or not doc.lines then return end

        -- Obtém a linha atual de forma segura (proteção contra nil)
        local current_line = 1
        if type(doc.get_selection) == "function" then
            current_line = select(1, doc:get_selection()) or 1
        end
        
        local total_lines = #doc.lines
        local found_line = nil

        -- 1. Busca a partir da linha atual + 1 até o final
        for i = current_line + 1, total_lines do
            local line = doc.lines[i]
            if line and (line:match("^%s*<<<<<<<%s+") or line:match("^%s*=======%s*$") or line:match("^%s*>>>>>>>%s+")) then
                found_line = i
                break
            end
        end

        -- 2. Se não achou pra frente, busca do início até a linha atual (loop)
        if not found_line then
            for i = 1, current_line do
                local line = doc.lines[i]
                if line and (line:match("^%s*<<<<<<<%s+") or line:match("^%s*=======%s*$") or line:match("^%s*>>>>>>>%s+")) then
                    found_line = i
                    break
                end
            end
        end

        -- 3. Ação de navegação
        if found_line then
            if type(doc.set_selection) == "function" then
                doc:set_selection(found_line, 1, found_line, 1)
            end
            if view.scroll_to_line then view:scroll_to_line(found_line, true) end
            core.log(string.format("🐺 [MA'AT] Marcador de merge encontrado na linha %d", found_line))
        else
            core.log("✔ [MA'AT] Nenhum marcador de merge válido encontrado neste arquivo.")
        end
    end
})

-- Registro do atalho soberano
keymap.add({
    ["alt+]"] = "doxoade:next-conflict-block",
    ["alt+["] = "doxoade:prev-conflict-block",
    ["alt+~"] = "doxoade:jump-to-next-merge-conflict"
}, true)

if core.log then
    core.log("🐺 [MA'AT] Watchdog de Merge Marker V1.1 ativo (Padrão Estrito Git). Use Ctrl+Alt+M para navegar.")
end
