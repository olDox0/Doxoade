Vou criar o **rascunho mestre** do Doxly 2.0 seguindo o protocolo ProDeNov. Este documento servirá como guia para toda a implementação.

<write_to_file>
<path>doxoade/docs/Protocols/blitzplan_doxly_v4.md</path>
<content># 📜 BLITZPLAN — Doxly V4: Integração Consult 2.0 + Ctrl+F + Polish
**Protocolo:** ProDeNov 1.2.1 | PASC-6.1 | W5H
**Data:** 22/11/2026
**Subsistemas:** Apolo (UI) · Hermes (Bridge Python/Lua) · Hades (FTS5) · Thoth (Parsing)
**Arquivo-alvo:** `template/08_pot_panel.lua`
**Status:** 📋 RASCUNHO — aguardando validação

---

## 0. Diagnóstico W5H

| Pergunta | Definição Tática |
|:---|:---|
| **O quê?** | Evoluir o `08_pot_panel.lua` (Doxly V3.8) para V4, integrando o Consult 2.0 (grafo, autocomplete, taxonomia), adicionando Ctrl+F no leitor, corrigindo dívidas técnicas e otimizando performance. |
| **Onde?** | `doxoade/commands/lite_xl_systems/template/08_pot_panel.lua` + novos helpers Lua em `doxoade/commands/consult_systems/` (bridge JSON). |
| **Por quê?** | O Consult 2.0 tem grafo de relações (Jaccard), taxonomia e word-tree, mas o Doxly só usa busca FTS5 bruta. O leitor não tem Ctrl+F. Há dívidas técnicas (duplicação, magic numbers) e performance pode melhorar com cache. |
| **Como?** | (1) Bridge Lua→Python via subprocess que consome `RelationGraph`, `WordTree`, `TaxonomyBuilder`; (2) Estado de busca no `ConsultDocReaderView`; (3) Refatoração cirúrgica; (4) Viewport culling + cache de linhas. |
| **Quanto?** | ~4 fases, ~8-12h total. Zero dependências externas. Mantém < 50KB. |
| **Quem?** | Apolo (UI) + Hermes (bridge) + Thoth (autocomplete). |

---

## 1. Estado Atual do `08_pot_panel.lua` (V3.8)

### ✅ O que funciona bem
- **Blindagem de renderização** (`draw_rect_safe`, `draw_text_safe`) — fallback triplo
- **Python bridge robusto** (`get_doxoade_python_exe`) — 6 candidatos em cascata
- **Rich snippet** — aceita bytes 0x02/0x03 E escapes Lua `\2`/`\3`
- **Thread de espera** com timeout (150 iterações × 50ms = 7.5s)
- **ConsultSearchView** — cards com hover, seleção, scrollbar
- **ConsultDocReaderView** — modo raw, seleção, copy, reflow

### ⚠️ Dívidas técnicas identificadas
1. **Duplicação de `ensure_dir`** — duas versões (linha ~50 e ~1200)
2. **Dois `get_scrollable_size` no ConsultDocReaderView** — o segundo sobrescreve o primeiro
3. **Código morto** — `path_str` declarado mas nunca usado (linha ~600)
4. **Magic numbers** — `card_h=76`, `header_h=42`, `line_h=19`, `char_w=7`
5. **Subprocess sem captura de erro** — `system.exec` dispara mas não lê stderr automaticamente
6. **Refow não é chamado** — `self.view_lines` fica desatualizado

### ❌ O que falta
- Integração com Consult 2.0 (grafo, autocomplete, taxonomia)
- Ctrl+F no leitor
- Cache de documentos lidos
- Renderização incremental

---

## 2. Plano de Implementação (4 Fases)

### 🔷 FASE 1 — Integração com Consult 2.0 (3-4h)

**Objetivo:** Conectar o Doxly ao grafo de relações, taxonomia e word-tree do Consult 2.0.

#### 1.1 Bridge Python para Consult 2.0
Criar `doxoade/commands/consult_systems/consult_bridge.py` — script Python que:
- Lê `~/.doxoade/consult_graph.db`
- Expõe 3 endpoints via JSON stdout:
  - `autocomplete <prefix>` → usa WordTree
  - `related_docs <path>` → usa RelationGraph (Jaccard)
  - `taxonomy_tree` → usa TaxonomyBuilder

**Exemplo de uso:**
```bash
python consult_bridge.py autocomplete "dec"
python consult_bridge.py related_docs "python/peps/pep_0492"

```

#### 1.2 Autocomplete no prompt de busca
Modificar `execute_docs_search_interactive`:
- Adicionar callback `suggest` que chama `consult_bridge.py autocomplete`
- Mostrar sugestões em tempo real (ou ao pressionar Tab)
- Limitar a 5 sugestões

**Lua (esboço):**
```lua
local function get_autocomplete_suggestions(prefix)
    local py_exe = get_doxoade_python_exe()
    local bridge = user_dir .. sep .. ".doxoade" .. sep .. "consult_bridge.py"
    local cmd = string.format('"%s" "%s" autocomplete "%s"', py_exe, bridge, prefix)
    local handle = io.popen(cmd)
    if not handle then return {} end
    local result = handle:read("*a")
    handle:close()
    local ok, data = pcall(json.decode, result)
    if ok and data.completions then
        return data.completions
    end
    return {}
end
```

#### 1.3 Docs relacionados no leitor
Adicionar botão "🔗 Relacionados" no header do `ConsultDocReaderView`:
- Ao clicar, chama `consult_bridge.py related_docs <path>`
- Abre um mini-panel lateral com top-5 docs similares
- Cada item é clicável → abre no reader

#### 1.4 Navegação por taxonomia
Adicionar comando `doxoade:consult-browse-taxonomy`:
- Mostra árvore de categorias (python, c, git, lua, shell)
- Drill-down por categoria
- Ao selecionar folha → abre no reader

**Atalho:** `Ctrl+Alt+T` ou `F2`

---

### 🔷 FASE 2 — Ctrl+F no Leitor (3-4h)

**Objetivo:** Adicionar busca interna no `ConsultDocReaderView`.

#### 2.1 Estado de busca
Adicionar no `ConsultDocReaderView:new`:
```lua
self.search_query = ""
self.search_matches = {}         -- {line_idx, ...}
self.search_match_positions = {} -- {line_idx} = {{start, end}, ...}
self.search_current = 0
self.search_active = false
```

#### 2.2 Métodos de busca
```lua
function ConsultDocReaderView:perform_search(query)
    self.search_query = query:lower()
    self.search_matches = {}
    self.search_match_positions = {}
    self.search_current = 0
    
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
    self.search_query = ""
    self.search_matches = {}
    self.search_match_positions = {}
    self.search_current = 0
    self.search_active = false
    core.redraw = true
end

function ConsultDocReaderView:scroll_to_line(line_idx)
    local target_y = (line_idx - 1) * self.line_h
    self.scroll.y = math.max(0, target_y - self.size.y / 2)
end
```

#### 2.3 Highlight no draw()
No loop de renderização do `ConsultDocReaderView:draw()`, **antes** de desenhar o texto:
```lua
if self.search_active and self.search_match_positions[line_idx] then
    for _, span in ipairs(self.search_match_positions[line_idx]) do
        local prefix_w = font:get_width(line:sub(1, span[1] - 1))
        local match_w = font:get_width(line:sub(span[1], span[2]))
        draw_rect_safe(x + 18 + prefix_w, cur_y, match_w, self.line_h, {250, 204, 21, 90})
    end
end
```

#### 2.4 Mini-bar no header
Adicionar no header (ao lado de "Voltar", "Raw", "Copiar"):
```lua
if self.search_active then
    local search_text = string.format("🔍 %s (%d/%d)", 
        self.search_query, 
        self.search_current, 
        #self.search_matches
    )
    draw_text_safe(font, search_text, search_x, search_y, style.accent)
    -- Botão [x] para limpar
end
```

#### 2.5 Dispatcher universal de Ctrl+F
Resolver conflito com `find-replace:find`:
```lua
command.add(nil, {
    ["doxoade:universal-find"] = function()
        local v = core.active_view
        if v and v.is and v:is(ConsultDocReaderView) then
            core.command_view:enter("🔍 Buscar neste documento:", {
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
})

keymap.add({
    ["ctrl+f"] = "doxoade:universal-find",
    ["f3"] = "doxoade:universal-find-next",
    ["shift+f3"] = "doxoade:universal-find-prev",
    ["escape"] = "doxoade:consult-search-clear",
}, true)  -- overwrite=true
```

---

### 🔷 FASE 3 — Correção de Dívidas Técnicas (1-2h)

#### 3.1 Remover duplicação de `ensure_dir`
- Manter apenas a versão da linha ~1200 (mais robusta)
- Remover a versão da linha ~50

#### 3.2 Corrigir `get_scrollable_size` duplicado
- Manter apenas a segunda versão (que usa `get_active_lines`)
- Remover a primeira (que usa `view_lines` desatualizado)

#### 3.3 Remover código morto
- Remover `path_str` não usado (linha ~600)
- Remover blocos comentados

#### 3.4 Extrair magic numbers para constantes
```lua
local UI_CONSTANTS = {
    CARD_H = 76,
    HEADER_H = 42,
    LINE_H = 19,
    CHAR_W = 7,  -- largura média do glifo mono
    SCROLLBAR_W = 8,
}
```

#### 3.5 Capturar stderr do subprocess
Modificar `open_selected` para ler stderr se o output não aparecer:
```lua
local stderr_file = doxoade_dir .. sep .. "run_read.stderr"
if system.get_file_info(stderr_file) then
    local f_err = io.open(stderr_file, "r")
    if f_err then
        local err = f_err:read("*a")
        f_err:close()
        core.log("❌ [CONSULT READ] Erro do Python:\n" .. err)
    end
end
```

---

### 🔷 FASE 4 — Otimização de Performance (2-3h)

#### 4.1 Cache de documentos lidos
Adicionar cache LRU (últimos 10 docs):
```lua
local doc_cache = {}
local CACHE_MAX = 10

local function get_cached_doc(path)
    if doc_cache[path] then
        return doc_cache[path]
    end
    -- ... lê do banco ...
    if #doc_cache >= CACHE_MAX then
        local oldest = next(doc_cache)
        doc_cache[oldest] = nil
    end
    doc_cache[path] = md_lines
    return md_lines
end
```

#### 4.2 Viewport culling aprimorado
O culling já existe parcialmente (`if (cur_y + self.line_h) > y + self.header_h and cur_y < (y + h)`), mas pode ser otimizado:
- Calcular `first_visible_line` e `last_visible_line` uma vez
- Iterar apenas nesse range

```lua
local first_visible = math.max(1, math.floor(scroll_y / self.line_h))
local last_visible = math.min(#active, math.ceil((scroll_y + h) / self.line_h))
for line_idx = first_visible, last_visible do
    -- ... renderiza ...
end
```

#### 4.3 Cache de linhas formatadas
Evitar re-parse de markdown a cada frame:
```lua
function ConsultDocReaderView:cache_formatted_lines()
    if self._cached_lines and self._cache_version == #self:get_active_lines() then
        return self._cached_lines
    end
    local formatted = {}
    for _, line in ipairs(self:get_active_lines()) do
        table.insert(formatted, style_line_markdown(line))
    end
    self._cached_lines = formatted
    self._cache_version = #self:get_active_lines()
    return formatted
end
```

#### 4.4 Debounce no autocomplete
Evitar chamar Python a cada tecla:
```lua
local autocomplete_timer = nil
local AUTOCOMPLETE_DELAY = 0.3  -- 300ms

local function schedule_autocomplete(prefix)
    if autocomplete_timer then
        core.try_remove(autocomplete_timer)
    end
    autocomplete_timer = core.add_thread(function()
        coroutine.yield(AUTOCOMPLETE_DELAY)
        local suggestions = get_autocomplete_suggestions(prefix)
        -- ... mostra sugestões ...
    end)
end
```

---

## 3. Ordem de Execução

```
[FASE 1: Integração Consult 2.0]
├── T1.1: Criar consult_bridge.py (autocomplete, related_docs, taxonomy)
├── T1.2: Adicionar autocomplete no prompt de busca
├── T1.3: Adicionar botão "Relacionados" no reader
└── T1.4: Adicionar comando de navegação por taxonomia

[FASE 2: Ctrl+F no Leitor]
├── T2.1: Adicionar estado de busca no ConsultDocReaderView
├── T2.2: Implementar perform_search, search_next, search_prev
├── T2.3: Adicionar highlight no draw()
├── T2.4: Adicionar mini-bar no header
└── T2.5: Registrar dispatcher universal de Ctrl+F

[FASE 3: Dívidas Técnicas]
├── T3.1: Remover duplicação de ensure_dir
├── T3.2: Corrigir get_scrollable_size duplicado
├── T3.3: Remover código morto
├── T3.4: Extrair magic numbers para constantes
└── T3.5: Capturar stderr do subprocess

[FASE 4: Performance]
├── T4.1: Cache LRU de documentos lidos
├── T4.2: Viewport culling aprimorado
├── T4.3: Cache de linhas formatadas
└── T4.4: Debounce no autocomplete
```

---

## 4. Critérios de Aceite (DoD)

### Fase 1 — Integração Consult 2.0
- [ ] `consult_bridge.py` responde em < 50ms
- [ ] Autocomplete mostra 5 sugestões ao digitar
- [ ] "Relacionados" mostra top-5 docs similares (Jaccard > 0.3)
- [ ] Taxonomia navegável via `Ctrl+Alt+T`

### Fase 2 — Ctrl+F
- [ ] Ctrl+F abre prompt no reader
- [ ] F3 avança para próximo match
- [ ] Shift+F3 volta para match anterior
- [ ] Escape limpa busca
- [ ] Highlight amarelo visível nos matches
- [ ] Mini-bar mostra "(N/M)"
- [ ] Ctrl+F em editor normal continua funcionando

### Fase 3 — Dívidas
- [ ] Zero duplicação de `ensure_dir`
- [ ] Zero `get_scrollable_size` duplicado
- [ ] Zero magic numbers hardcoded
- [ ] stderr capturado e logado

### Fase 4 — Performance
- [ ] Cache LRU funciona (segunda abertura é instantânea)
- [ ] Viewport culling reduz redraws
- [ ] Linhas formatadas cacheadas
- [ ] Autocomplete com debounce (não trava UI)

---

## 5. Matriz de Riscos

| Risco | Probabilidade | Impacto | Mitigação |
|:---|:---:|:---:|:---|
| Bridge Python lento (> 200ms) | Média | Alto | Cache de resultados + debounce |
| Ctrl+F conflita com find-replace | Baixa | Alto | Dispatcher universal com `overwrite=true` |
| Cache estoura memória | Baixa | Médio | Limite de 10 docs + invalidação por mtime |
| Viewport culling quebra scrollbar | Média | Médio | Testar com docs > 1000 linhas |

---

## 6. Planos B / C

### Plano B (Ctrl+F)
Se `font:get_width` for lento, usar estimativa por caractere:
```lua
local match_w = (span[2] - span[1] + 1) * UI_CONSTANTS.CHAR_W
```

### Plano C (Autocomplete)
Se bridge Python for muito lento, fazer autocomplete local:
- Extrair termos do banco FTS5 uma vez
- Construir trie em Lua
- Autocomplete 100% local (zero subprocess)

### Plano D (Performance)
Se cache LRU não for suficiente, migrar para mmap:
- Mapear banco SQLite em memória
- Zero I/O em buscas repetidas

---

## 7. Tasklist Detalhada

### Fase 1 — Integração Consult 2.0
- [ ] **T1.1:** Criar `consult_bridge.py` com 3 endpoints (autocomplete, related_docs, taxonomy)
- [ ] **T1.2:** Adicionar `get_autocomplete_suggestions` no Lua
- [ ] **T1.3:** Modificar `execute_docs_search_interactive` para usar autocomplete
- [ ] **T1.4:** Adicionar botão "🔗 Relacionados" no header do reader
- [ ] **T1.5:** Implementar `show_related_docs` (chama bridge, abre mini-panel)
- [ ] **T1.6:** Criar comando `doxoade:consult-browse-taxonomy`
- [ ] **T1.7:** Registrar atalho `Ctrl+Alt+T` / `F2`
- [ ] **DoD:** Autocomplete funcional, relacionados visíveis, taxonomia navegável

### Fase 2 — Ctrl+F
- [ ] **T2.1:** Adicionar campos de busca no `ConsultDocReaderView:new`
- [ ] **T2.2:** Implementar `perform_search`
- [ ] **T2.3:** Implementar `search_next` e `search_prev`
- [ ] **T2.4:** Implementar `clear_search`
- [ ] **T2.5:** Implementar `scroll_to_line`
- [ ] **T2.6:** Adicionar highlight no `draw()`
- [ ] **T2.7:** Adicionar mini-bar no header
- [ ] **T2.8:** Registrar dispatcher universal de Ctrl+F
- [ ] **T2.9:** Registrar atalhos F3 / Shift+F3 / Escape
- [ ] **DoD:** Ctrl+F funcional, highlight visível, navegação entre matches

### Fase 3 — Dívidas
- [ ] **T3.1:** Remover duplicação de `ensure_dir`
- [ ] **T3.2:** Corrigir `get_scrollable_size` duplicado
- [ ] **T3.3:** Remover `path_str` não usado
- [ ] **T3.4:** Extrair magic numbers para `UI_CONSTANTS`
- [ ] **T3.5:** Capturar stderr do subprocess
- [ ] **DoD:** Zero duplicação, zero magic numbers, stderr logado

### Fase 4 — Performance
- [ ] **T4.1:** Implementar cache LRU de documentos lidos
- [ ] **T4.2:** Aprimorar viewport culling
- [ ] **T4.3:** Implementar cache de linhas formatadas
- [ ] **T4.4:** Implementar debounce no autocomplete
- [ ] **DoD:** Cache funcional, culling otimizado, debounce ativo

---

## 8. Orçamento de Tamanho

| Componente | Tamanho Atual | Tamanho Projetado |
|:---|:---:|:---:|
| `08_pot_panel.lua` | ~45 KB | ~48 KB (dentro do limite de 50 KB) |
| `consult_bridge.py` | 0 KB | ~3 KB |
| **Total** | ~45 KB | ~51 KB |

**Estratégia:** Se estourar 50 KB, mover `consult_bridge.py` para `doxoade/tools/` e extrair helpers para `doxoade/commands/lite_xl_systems/template/08_pot_helpers.lua`.

---

## 9. Referências

- `08_pot_panel.lua` — estado atual (V3.8)
- `consult_llm.xml` — Consult 2.0 (grafo, taxonomia, word-tree)
- `blitz_err_fonts.md` — plano original de Ctrl+F
- `ProDeNov.md` — protocolo de desenvolvimento

---

**Última atualização:** 22/11/2026
**Responsável:** Victor Alexandre
**Status:** 📋 RASCUNHO — aguardando validação
</content>
</write_to_file>

Agora vou atualizar o taskier para registrar o rascunho:

<edit_file>
<path>doxoade/docs/Protocols/taskier_consult_2.md</path>
<edits>[{"newText": "## 🔷 FASE 5 — Integração com IDE (Doxly V4)\n\n### Status\n**🟡 RASCUNHO COMPLETO** — 22/11/2026\n\n### Objetivo\nEvoluir o `08_pot_panel.lua` (Doxly V3.8) para V4, integrando Consult 2.0, adicionando Ctrl+F, corrigindo dívidas e otimizando performance.\n\n### Documentação\n- ✅ `blitzplan_doxly_v4.md` criado com plano completo (4 fases, ~8-12h)\n\n### Tasklist (4 Fases)\n\n#### Fase 1 — Integração Consult 2.0 (3-4h)\n- [ ] **T1.1** Criar `consult_bridge.py` (autocomplete, related_docs, taxonomy)\n- [ ] **T1.2** Adicionar autocomplete no prompt de busca\n- [ ] **T1.3** Adicionar botão \"Relacionados\" no reader\n- [ ] **T1.4** Adicionar comando de navegação por taxonomia\n\n#### Fase 2 — Ctrl+F no Leitor (3-4h)\n- [ ] **T2.1** Adicionar estado de busca no ConsultDocReaderView\n- [ ] **T2.2** Implementar perform_search, search_next, search_prev\n- [ ] **T2.3** Adicionar highlight no draw()\n- [ ] **T2.4** Adicionar mini-bar no header\n- [ ] **T2.5** Registrar dispatcher universal de Ctrl+F\n\n#### Fase 3 — Dívidas Técnicas (1-2h)\n- [ ] **T3.1** Remover duplicação de ensure_dir\n- [ ] **T3.2** Corrigir get_scrollable_size duplicado\n- [ ] **T3.3** Remover código morto\n- [ ] **T3.4** Extrair magic numbers para constantes\n- [ ] **T3.5** Capturar stderr do subprocess\n\n#### Fase 4 — Performance (2-3h)\n- [ ] **T4.1** Cache LRU de documentos lidos\n- [ ] **T4.2** Viewport culling aprimorado\n- [ ] **T4.3** Cache de linhas formatadas\n- [ ] **T4.4** Debounce no autocomplete\n\n### Critérios de Aceite\n- ✅ Autocomplete funcional (< 50ms)\n- ✅ Ctrl+F com highlight e navegação\n- ✅ Zero dívidas técnicas\n- ✅ Cache LRU + viewport culling\n\n---\n\n### Resultados Reais do Build (6709 docs)", "originalText": "### Resultados Reais do Build (6709 docs)"}]</edits>
</edit_file>

## 📋 Rascunho Completo Criado

Criei o **`blitzplan_doxly_v4.md`** com o plano completo para a evolução do Doxly. Aqui está o resumo:

### 🎯 Visão Geral

**4 fases, ~8-12h total:**

1. **Integração Consult 2.0** (3-4h)
   - Bridge Python (`consult_bridge.py`) com 3 endpoints
   - Autocomplete no prompt de busca
   - Botão "🔗 Relacionados" no leitor
   - Navegação por taxonomia (`Ctrl+Alt+T`)

2. **Ctrl+F no Leitor** (3-4h)
   - Estado de busca no `ConsultDocReaderView`
   - Highlight amarelo nos matches
   - Mini-bar com "(N/M)"
   - Dispatcher universal (não conflita com find-replace)

3. **Dívidas Técnicas** (1-2h)
   - Remover duplicação de `ensure_dir`
   - Corrigir `get_scrollable_size` duplicado
   - Extrair magic numbers para constantes
   - Capturar stderr do subprocess

4. **Performance** (2-3h)
   - Cache LRU de documentos lidos
   - Viewport culling aprimorado
   - Cache de linhas formatadas
   - Debounce no autocomplete

### 📊 Orçamento

- **Tamanho atual:** ~45 KB
- **Tamanho projetado:** ~48 KB (dentro do limite de 50 KB)
- **Estratégia de fallback:** Se estourar, mover `consult_bridge.py` para `doxoade/tools/`

### 🎯 Próximos Passos

O rascunho está completo e documentado em `doxoade/docs/Protocols/blitzplan_doxly_v4.md`. 

**Quer que eu:**
1. **Comece a Fase 1** (integração Consult 2.0) criando o `consult_bridge.py`?
2. **Revise o rascunho** antes de implementar?
3. **Ajuste alguma prioridade** (ex: Ctrl+F antes de integração)?

O rascunho está pronto para validação. Me diga como quer prosseguir!
