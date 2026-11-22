-- doxoade\commands\lite_xl_systems\template\00_error_panel.lua
local core = require "core"
local common = require "core.common"
local style = require "core.style"
local View = require "core.view"

local ErrorPanel = View:extend()

function ErrorPanel:new(title, message, details)
  ErrorPanel.super.new(self)
  self.title = title or "Erro"
  self.message = message or ""
  self.details = details or ""
  self.visible = true
  self.scroll = 0
  -- Isola o painel: não afeta o DocView por baixo
  self.size.x = common.clamp(core.root_view.size.x * 0.6, 400, 900)
  self.size.y = common.clamp(core.root_view.size.y * 0.5, 250, 600)
  self.position = "center"
end

function ErrorPanel:get_name()
  return "doxoade:error-panel"
end

function ErrorPanel:close()
  self.visible = false
  -- Remove da root view sem afetar outras views
  core.root_view:remove_view(self)
end

function ErrorPanel:draw()
  if not self.visible then return end
  
  -- Fundo semi-transparente (overlay)
  local x, y = self.position.x, self.position.y
  local w, h = self.size.x, self.size.y
  
  renderer.draw_rect(x, y, w, h, style.background3)
  renderer.draw_rect(x, y, w, 32, style.accent)  -- header
  
  -- Título
  common.draw_text(style.font, style.text, self.title, "left",
                   x + 12, y + 8, w - 80, 16)
  
  -- Botão fechar (X) — hitbox isolada
  local bx, by = x + w - 28, y + 6
  renderer.draw_rect(bx, by, 22, 22, style.accent)
  common.draw_text(style.font, style.text, "×", "center",
                   bx, by, 22, 22)
  
  -- Mensagem principal
  common.draw_text(style.font, style.text, self.message, "left",
                   x + 12, y + 48, w - 24, h - 100)
  
  -- Detalhes (scrollável se longo)
  if self.details ~= "" then
    common.draw_text(style.code_font or style.font, style.dim,
                     self.details, "left",
                     x + 12, y + 100, w - 24, h - 120)
  end
end

function ErrorPanel:on_mouse_pressed(button, x, y, clicks)
  -- Hitbox do botão fechar — isolada do resto
  local bx = self.position.x + self.size.x - 28
  local by = self.position.y + 6
  if x >= bx and x <= bx + 22 and y >= by and y <= by + 22 then
    self:close()
    return true  -- consome o evento, não propaga
  end
  return true  -- qualquer clique no painel é consumido
end

function ErrorPanel:on_mouse_wheel(delta)
  self.scroll = common.clamp(self.scroll - delta * 20, 0, 1000)
  return true  -- não propaga pro editor
end

-- API pública: chamada pelo plugin mody quando o erro acontece
local active_panel = nil

local M = {}

function M.show(title, message, details)
  if active_panel then active_panel:close() end
  active_panel = ErrorPanel(title, message, details)
  core.root_view:get_active_node_default():add_view(active_panel)
end

function M.show_mody_error(stderr, hunks_failed)
  local msg = string.format(
    "Cirurgia rejeitada: %d hunk(s) com contexto insuficiente.\n\n" ..
    "Isso geralmente significa que o arquivo alvo mudou desde que o diff foi gerado.",
    hunks_failed
  )
  M.show("⚠ Mody: Cirurgia Rejeitada", msg, stderr or "")
end

return M
