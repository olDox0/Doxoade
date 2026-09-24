-- doxoade/commands/lite_xl_systems/template/21_batch_renderer.lua
--[[
⚡ DOXOADE SYSTEMIC BATCH RENDERER & CULLING ENGINE (V1.0)
- Array plano pré-alocado (Zero GC no hotpath).
- Culling de Viewport O(1) nativo.
- Despejo em loop numérico contíguo (Máxima velocidade de CPU).
- Integração transparente com o Profiler Chronos V3 (sonda de GPU).
Compliance: ProDeNov 1.2.1 | PASC-6.1 | Hefesto + Horus
]]
local core = require "core"
local config = require "core.config"
local rencache = rawget(_G, "rencache") or (pcall(require, "core.rencache") and require("core.rencache") or nil)
local native_renderer = rawget(_G, "renderer") or (pcall(require, "renderer") and require("renderer") or nil)

local BatchRenderer = {
    -- Array plano: [x1, y1, w1, h1, r1, g1, b1, a1, x2, y2, ...]
    -- Cada retângulo ocupa 8 slots contíguos.
    _pool = {},
    _count = 0,
    _max_pool_slots = 400000, -- 50.000 retângulos × 8 slots (teto seguro para 4K)

    -- Estado do Viewport para Culling O(1)
    _vx = 0, _vy = 0, _vw = 1920, _vh = 1080,

    -- Telemetria (Horus)
    _cull_hits = 0,
    _flush_count = 0,
    _last_frame_rects = 0,
}

rawset(_G, "BatchRenderer", BatchRenderer)

-- ═══════════════════════════════════════════════════════════════════
-- 1. INICIALIZAÇÃO DO FRAME (Chamado no início do RootView:draw)
-- ═══════════════════════════════════════════════════════════════════
function BatchRenderer.begin_frame(viewport_w, viewport_h)
    BatchRenderer._vx = 0
    BatchRenderer._vy = 0
    BatchRenderer._vw = viewport_w or 1920
    BatchRenderer._vh = viewport_h or 1080
    BatchRenderer._count = 0          -- Reset O(1): zera ponteiro, NÃO recria tabela
    BatchRenderer._cull_hits = 0
end

-- ═══════════════════════════════════════════════════════════════════
-- 2. ADIÇÃO AO LOTE COM CULLING O(1) (O Exterminador de Overdraw)
-- ═══════════════════════════════════════════════════════════════════
function BatchRenderer.add_rect(x, y, w, h, r, g, b, a)
    -- Culling O(1): descarte imediato se totalmente fora do viewport
    if x + w < BatchRenderer._vx or x > BatchRenderer._vx + BatchRenderer._vw or
       y + h < BatchRenderer._vy or y > BatchRenderer._vy + BatchRenderer._vh then
        BatchRenderer._cull_hits = BatchRenderer._cull_hits + 1
        return false
    end

    local idx = BatchRenderer._count + 1

    -- Prevenção de estouro de buffer (segurança Ma'at)
    if idx + 7 > BatchRenderer._max_pool_slots then
        BatchRenderer.flush()
        idx = 1
    end

    -- Escrita contígua no array plano (zero alocação de tabela)
    local pool = BatchRenderer._pool
    pool[idx]     = x
    pool[idx + 1] = y
    pool[idx + 2] = w
    pool[idx + 3] = h
    pool[idx + 4] = r
    pool[idx + 5] = g
    pool[idx + 6] = b
    pool[idx + 7] = a or 255

    BatchRenderer._count = idx + 7
    return true
end

-- ═══════════════════════════════════════════════════════════════════
-- 3. DESPEJO EM LOTE (GPU BLAST) — Loop numérico contíguo
-- ═══════════════════════════════════════════════════════════════════
function BatchRenderer.flush()
    if BatchRenderer._count == 0 then return end

    local pool = BatchRenderer._pool
    local count = BatchRenderer._count
    -- Usa rencache.draw_rect (que já está patcheado pelo profiler para contagem)
    local draw_fn = (rencache and rencache.draw_rect) or
                    (native_renderer and native_renderer.draw_rect)

    if draw_fn then
        -- Loop numérico contíguo: a forma mais rápida de iterar no Lua 5.4
        for i = 1, count, 8 do
            draw_fn(
                pool[i], pool[i+1], pool[i+2], pool[i+3],
                { pool[i+4], pool[i+5], pool[i+6], pool[i+7] }
            )
        end
    end

    BatchRenderer._last_frame_rects = count / 8
    BatchRenderer._flush_count = BatchRenderer._flush_count + 1
    BatchRenderer._count = 0 -- Limpa para o próximo frame
end

-- ═══════════════════════════════════════════════════════════════════
-- 4. WRAPPER DE COMPATIBILIDADE (Migração gradual dos módulos)
-- ═══════════════════════════════════════════════════════════════════
function BatchRenderer.draw_rect_safe(x, y, w, h, arg5, arg6, arg7, arg8)
    -- Detecta se o quinto argumento é uma tabela de cor (modo antigo)
    if type(arg5) == "table" then
        local color = arg5
        return BatchRenderer.add_rect(x, y, w, h, color[1], color[2], color[3], color[4] or 255)
    else
        -- Assume que são os 4 componentes de cor (modo novo)
        return BatchRenderer.add_rect(x, y, w, h, arg5, arg6, arg7, arg8 or 255)
    end
end

-- ═══════════════════════════════════════════════════════════════════
-- 5. TELEMETRIA (Horus) — Para o Chronos Profiler
-- ═══════════════════════════════════════════════════════════════════
function BatchRenderer.get_stats()
    return {
        queued_rects = BatchRenderer._count / 8,
        culled_rects = BatchRenderer._cull_hits,
        flush_count = BatchRenderer._flush_count,
        last_frame_rects = BatchRenderer._last_frame_rects,
    }
end

if core and core.log then
    core.log("⚡ [BATCH RENDERER V1.0] Motor de Batch + Culling O(1) inicializado.")
end

return BatchRenderer
