local core = require "core"
local command = require "core.command"
local keymap = require "core.keymap"
local style = require "core.style"
local RootView = require "core.rootview"

local rencache = rawget(_G, "rencache") or (pcall(require, "core.rencache") and require("core.rencache") or nil)
local native_renderer = rawget(_G, "renderer") or (pcall(require, "renderer") and require("renderer") or nil)

local function draw_rect_safe(x, y, w, h, color)
    if rencache and rencache.draw_rect then rencache.draw_rect(x, y, w, h, color)
    elseif native_renderer and native_renderer.draw_rect then native_renderer.draw_rect(x, y, w, h, color) end
end

local function draw_text_safe(font, text, x, y, color)
    if rencache and rencache.draw_text then rencache.draw_text(font, text, x, y, color)
    elseif native_renderer and native_renderer.draw_text then native_renderer.draw_text(font, text, x, y, color) end
end

local MergeNavigator = {
    visible = false,
    files = {},
    current_idx = 1,
    hide_timer = 0,
}
rawset(_G, "_DOXOADE_MERGE_NAVIGATOR", MergeNavigator)

-- Função robusta para encontrar e dar foco em um documento, mesmo que já esteja aberto em outro split
local function focus_document(doc)
    if not doc or not core.root_view or not core.root_view.root_node then return false end
    
    local function traverse(node)
        if not node then return false end
        if node.type == "leaf" then
            for _, v in ipairs(node.views or {}) do
                if v.doc == doc then
                    node.active_view = v
                    if core.root_view.set_active_node then
                        core.root_view:set_active_node(node)
                    end
                    core.set_active_view(v)
                    return true
                end
            end
        else
            if traverse(node.a) then return true end
            if traverse(node.b) then return true end
        end
        return false
    end
    
    return traverse(core.root_view.root_node)
end

local function open_file_at_index(idx)
    if #MergeNavigator.files == 0 then 
        core.log("⚠ [MERGE NAV] Lista de conflitos vazia.")
        return 
    end
    if idx < 1 then idx = #MergeNavigator.files end
    if idx > #MergeNavigator.files then idx = 1 end
    
    MergeNavigator.current_idx = idx
    local file_path = MergeNavigator.files[idx]
    
    -- 1. Tenta encontrar o documento já aberto na memória
    local target_doc = nil
    if core.docs then
        for _, d in ipairs(core.docs) do
            if d.filename == file_path then
                target_doc = d
                break
            end
        end
    end
    
    -- 2. Se não estiver aberto, abre do disco
    if not target_doc then
        target_doc = core.open_doc(file_path)
    end
    
    if target_doc then
        -- 3. Tenta dar foco no documento (funciona mesmo em splits diferentes)
        local focused = focus_document(target_doc)
        if not focused then
            -- Fallback: abre na aba ativa atual
            core.root_view:open_doc(target_doc)
        end
        
        MergeNavigator.visible = true
        MergeNavigator.hide_timer = os.clock() + 5.0 -- Reseta o timer para 5s
        
        local fname = file_path:match("[^/\\]+$") or file_path
        core.log(string.format("🔀 [MERGE NAV] Navegando para %d/%d: %s", idx, #MergeNavigator.files, fname))
        core.redraw = true
    else
        core.log("❌ [MERGE NAV] Falha ao abrir: " .. tostring(file_path))
    end
end

command.add(nil, {
    ["doxoade:load-merge-conflicts"] = function(file_list_json)
        MergeNavigator.files = {}
        if file_list_json and file_list_json ~= "" then
            file_list_json = file_list_json:gsub('^"', ''):gsub('"$', '')
            for path in file_list_json:gmatch("[^,]+") do
                table.insert(MergeNavigator.files, path:match("^%s*(.-)%s*$"))
            end
        end
        
        if #MergeNavigator.files > 0 then
            MergeNavigator.visible = true
            MergeNavigator.current_idx = 1
            MergeNavigator.hide_timer = os.clock() + 5.0
            core.log(string.format("🔀 [MERGE NAV] %d conflito(s) carregados. Use Alt+M para navegar.", #MergeNavigator.files))
            open_file_at_index(1)
        else
            MergeNavigator.visible = false
            core.log("✔ [MERGE NAV] Nenhum conflito pendente.")
        end
    end,
    
    ["doxoade:next-merge-conflict"] = function()
        core.log("🔀 [DEBUG] Comando next-merge-conflict acionado!")
        if #MergeNavigator.files == 0 then 
            core.log("⚠ [MERGE NAV] Lista de conflitos vazia. Execute 'doxoade git merge' primeiro.")
            return 
        end
        open_file_at_index(MergeNavigator.current_idx + 1)
    end,
    
    ["doxoade:prev-merge-conflict"] = function()
        core.log("🔀 [DEBUG] Comando prev-merge-conflict acionado!")
        if #MergeNavigator.files == 0 then return end
        open_file_at_index(MergeNavigator.current_idx - 1)
    end,
})

-- Hook para desenhar o overlay de navegação na tela
local orig_rootview_draw = RootView.draw
function RootView:draw(...)
    orig_rootview_draw(self, ...)
    
    if MergeNavigator.visible and os.clock() < MergeNavigator.hide_timer then
        local font = style.font or style.code_font
        local fname = MergeNavigator.files[MergeNavigator.current_idx]:match("[^/\\]+$") or MergeNavigator.files[MergeNavigator.current_idx]
        local text = string.format("🔀 Merge: %d/%d - %s", MergeNavigator.current_idx, #MergeNavigator.files, fname)
        
        local w = font:get_width(text) + 32
        local h = 36
        local x = math.floor((self.size.x - w) / 2)
        local y = math.floor(self.size.y - h - 50)
        
        -- Fundo semi-transparente com borda
        draw_rect_safe(x, y, w, h, { 15, 15, 20, 240 })
        draw_rect_safe(x, y, w, 3, style.accent or { 38, 188, 95, 255 })
        draw_rect_safe(x, y, 1, h, style.accent or { 38, 188, 95, 255 })
        draw_rect_safe(x + w - 1, y, 1, h, style.accent or { 38, 188, 95, 255 })
        draw_rect_safe(x, y + h - 1, w, 1, style.accent or { 38, 188, 95, 255 })
        
        -- Texto centralizado
        draw_text_safe(font, text, x + 16, y + 10, { 255, 255, 255, 255 })
    elseif MergeNavigator.visible and os.clock() >= MergeNavigator.hide_timer then
        MergeNavigator.visible = false
        core.redraw = true
    end
end

-- Força a sobrescrita de qualquer atalho existente (true no final)
keymap.add({
    ["alt+m"]       = "doxoade:next-merge-conflict",
    ["alt+shift+m"] = "doxoade:prev-merge-conflict",
}, true)

if core.log then
    core.log("🔀 [MERGE NAV] Navegador de Conflitos V2.1 ativo (Foco Robusto + Debug).")
end
