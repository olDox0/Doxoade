-- doxoade/commands/lite_xl_systems/template/99_h0_waste_probe.lua
--[[
  🔬 H0 WASTE PROBE — Ciclo 0 (TEMPORÁRIO)
  Contadores de trabalho útil vs. desperdiçado nas 3 camadas:
    - Editor: tokenizadas vs. dirty (linhas que mudaram)
    - GPU: comandos vs. idênticos ao frame anterior
    - Núcleo: calls vs. calls que mudaram estado

  REMOVER APÓS VALIDAÇÃO DE H0.
]]
local Waste = {
  editor = { tokenized = 0, dirty = 0 },
  gpu    = { commands = 0, identical_to_last = 0 },
  core   = { calls = 0, state_changed = 0 },
  _last_hash = {},
  _frame_count = 0,
  _enabled = true,
}

function Waste.reset()
  Waste.editor.tokenized = 0
  Waste.editor.dirty = 0
  Waste.gpu.commands = 0
  Waste.gpu.identical_to_last = 0
  Waste.core.calls = 0
  Waste.core.state_changed = 0
  Waste._last_hash = {}
  Waste._frame_count = 0
end

function Waste.report()
  local e, g, c = Waste.editor, Waste.gpu, Waste.core
  local e_ratio = e.tokenized > 0 and (e.dirty / e.tokenized) or 0
  local g_ratio = g.commands > 0 and (g.identical_to_last / g.commands) or 0
  local c_ratio = c.calls > 0 and (c.state_changed / c.calls) or 0
  return {
    editor = {
      tokenized = e.tokenized, dirty = e.dirty,
      dirty_ratio = e_ratio, h0_confirmed = (e.tokenized > 0) and (e_ratio < 0.3),
    },
    gpu = {
      commands = g.commands, identical = g.identical_to_last,
      identical_ratio = g_ratio, h0_confirmed = (g.commands > 0) and (g_ratio > 0.5),
    },
    core = {
      calls = c.calls, state_changed = c.state_changed,
      changed_ratio = c_ratio, h0_confirmed = (c.calls > 0) and (c_ratio < 0.2),
    },
    frames = Waste._frame_count,
  }
end

-- API de contagem (chamada pelas sondas)
function Waste.count_tokenized() Waste.editor.tokenized = Waste.editor.tokenized + 1 end
function Waste.count_dirty()     Waste.editor.dirty     = Waste.editor.dirty     + 1 end
function Waste.count_gpu_cmd(name, state_hash)
  Waste.gpu.commands = Waste.gpu.commands + 1
  if Waste._last_hash[name] == state_hash then
    Waste.gpu.identical_to_last = Waste.gpu.identical_to_last + 1
  end
  Waste._last_hash[name] = state_hash
end
function Waste.count_core_call()
  Waste.core.calls = Waste.core.calls + 1
end
function Waste.count_core_state_changed()
  Waste.core.state_changed = Waste.core.state_changed + 1
end
function Waste.tick_frame() Waste._frame_count = Waste._frame_count + 1 end

_G._DOXOADE_H0_WASTE = Waste
return Waste
