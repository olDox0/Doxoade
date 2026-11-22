Vou criar o `taskier.md` como documento mestre de acompanhamento das 5 fases. Este será o rascunho inicial que você pode atualizar conforme avança.

<write_to_file>
<path>doxoade/docs/Protocols/taskier_consult_2.md</path>
<content># 📋 TASKIER — Consult 2.0 (5 Fases)
**Protocolo:** ProDeNov 1.2.1 | **Data:** 21/11/2026  
**Status:** 📝 Rascunho Inicial  
**Objetivo:** Documento mestre de acompanhamento das 5 fases de expansão do Consult

---

## 🎯 Visão Geral

```
[FASE 1] Busca Inteligente (3-4 dias)
    ↓
[FASE 2] Grafo de Relações (5-6 dias)
    ↓
[FASE 3] Expansão de Fontes (4-5 dias)
    ↓
[FASE 4] Revisão e QoL (2-3 dias)
    ↓
[FASE 5] Integração com IDE (TBD)
```

---

## 🔷 FASE 1 — Aprimoramento de Busca

### Objetivo
Transformar busca FTS5 bruta em motor contextual com expansão de queries e re-ranking.

### Tasklist

- [ ] **T1.1** Criar `query_expander.py` com dicionário de sinônimos Python
  - **Arquivo:** `consult_systems/query_expander.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Expande "async" → ["asyncio", "coroutine", "await", "concorrente"]
  - **Tempo estimado:** 2h

- [ ] **T1.2** Adicionar campos `tags`, `difficulty`, `related_paths` na tabela `docs`
  - **Arquivo:** `consult_systems/doc_indexer.py` (modificação schema)
  - **Complexidade:** Baixa
  - **DoD:** Migration roda sem perder dados existentes
  - **Tempo estimado:** 1h

- [ ] **T1.3** Implementar `DifficultyClassifier` automático
  - **Arquivo:** `consult_systems/difficulty_classifier.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Classifica docs como beginner/intermediate/advanced com 80%+ precisão
  - **Tempo estimado:** 2h

- [ ] **T1.4** Re-ranking em `doc_indexer.py`: combinar FTS5 rank + boost por categoria
  - **Arquivo:** `consult_systems/doc_indexer.py` (modificação)
  - **Complexidade:** Alta
  - **DoD:** Busca "decorator" retorna PEP 318 no top-3
  - **Tempo estimado:** 3h

- [ ] **T1.5** Adicionar flags `--expand`, `--strict`, `--related` no CLI
  - **Arquivo:** `consult_systems/cmd_consult.py` (modificação)
  - **Complexidade:** Baixa
  - **DoD:** `doxoade consult search --expand "async"` funciona
  - **Tempo estimado:** 1h

- [ ] **T1.6** Script de migração para popular `tags` e `difficulty` em docs existentes
  - **Arquivo:** `consult_systems/migrate_metadata.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Popula 100% dos docs existentes em < 5min
  - **Tempo estimado:** 2h

### Critérios de Aceite (DoD da Fase)
- ✅ Busca por "como usar async" retorna documentos de asyncio + exemplos práticos (top-5)
- ✅ Busca por "decorator" retorna PEP 318 + cheatsheet + exemplos do TheAlgorithms
- ✅ Tempo de busca < 50ms (Celeron N2808)
- ✅ `--expand` adiciona 30-50% mais resultados relevantes
- ✅ `--strict` mantém comportamento atual (FTS5 puro)

---

## 🔷 FASE 2 — Algoritmo de Suporte (Grafo de Relações)

### Objetivo
Construir grafo de co-ocorrência e taxonomia automática (word-tree) sem IA.

### Tasklist

- [ ] **T2.1** Criar `relation_graph.py`: extrai keywords, constrói matriz de co-ocorrência
  - **Arquivo:** `consult_systems/relation_graph.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Matriz de co-ocorrência para 2000 docs em < 2min
  - **Tempo estimado:** 4h

- [ ] **T2.2** Criar tabela `relation_graph(term_a, term_b, weight)` no SQLite
  - **Arquivo:** `consult_systems/doc_indexer.py` (schema)
  - **Complexidade:** Baixa
  - **DoD:** Tabela criada com índice composto
  - **Tempo estimado:** 30min

- [ ] **T2.3** Criar `taxonomy_builder.py`: analisa paths e constrói taxonomia
  - **Arquivo:** `consult_systems/taxonomy_builder.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Taxonomia python/basic → python/advanced funcional
  - **Tempo estimado:** 2h

- [ ] **T2.4** Criar tabela `doc_relations(path_a, path_b, similarity)` com índice Jaccard
  - **Arquivo:** `consult_systems/doc_indexer.py` (schema)
  - **Complexidade:** Baixa
  - **DoD:** Similaridade Jaccard calculada para todos os pares com sim > 0.3
  - **Tempo estimado:** 1h

- [ ] **T2.5** Implementar word-tree: trie de prefixos dos 500 termos mais frequentes
  - **Arquivo:** `consult_systems/word_tree.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Autocomplete "dec" → ["decorator", "decorators", "decoration"]
  - **Tempo estimado:** 3h

- [ ] **T2.6** Integrar grafo no `search()`: enriquece com `related_docs` (top-5 por Jaccard)
  - **Arquivo:** `consult_systems/doc_indexer.py` (modificação)
  - **Complexidade:** Alta
  - **DoD:** `consult search "asyncio"` retorna top-5 + 3 docs relacionados
  - **Tempo estimado:** 3h

- [ ] **T2.7** Criar comando `doxoade consult graph <term>`: mostra grafo de relações
  - **Arquivo:** `consult_systems/cmd_consult.py` (modificação)
  - **Complexidade:** Média
  - **DoD:** `consult graph "decorator"` mostra termos co-ocorrentes + docs relacionados
  - **Tempo estimado:** 2h

- [ ] **T2.8** Script de build inicial do grafo (rodar uma vez após ingestão)
  - **Arquivo:** `consult_systems/build_graph.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Grafo construído em < 2min para 2000 docs, tamanho < 5MB
  - **Tempo estimado:** 2h

### Critérios de Aceite (DoD da Fase)
- ✅ `consult search "asyncio"` retorna top-5 + 3 docs relacionados (via Jaccard)
- ✅ `consult graph "decorator"` mostra: termos co-ocorrentes + docs relacionados + taxonomia
- ✅ Word-tree permite autocomplete: "dec" → ["decorator", "decorators", "decoration"]
- ✅ Grafo construído em < 2min para 2000 docs
- ✅ Tamanho do grafo em disco < 5MB

---

## 🔷 FASE 3 — Expansão de Fontes

### Objetivo
Adicionar fontes de Python avançado + Sistemas + metodologias de P&D.

### Tasklist

- [ ] **T3.1** Criar `effective_python_converter.py` (90 dicas, ~300KB)
  - **Arquivo:** `consult_systems/converters/effective_python_converter.py` (novo)
  - **Complexidade:** Média
  - **DoD:** 90 dicas indexadas, busca "item 42" retorna dica correta
  - **Tempo estimado:** 3h

- [ ] **T3.2** Criar `fluent_python_converter.py` (capítulos selecionados, ~2MB)
  - **Arquivo:** `consult_systems/converters/fluent_python_converter.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Capítulos de metaclasses, descritores, concurrency indexados
  - **Tempo estimado:** 4h

- [ ] **T3.3** Criar `c_kr_converter.py` (K&R capítulos essenciais, ~1MB)
  - **Arquivo:** `consult_systems/converters/c_kr_converter.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Capítulos de pointers, structs, memory indexados
  - **Tempo estimado:** 4h

- [ ] **T3.4** Criar `linux_sysprog_converter.py` (excerpts, ~1.5MB)
  - **Arquivo:** `consult_systems/converters/linux_sysprog_converter.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Process management, IPC, file systems indexados
  - **Tempo estimado:** 4h

- [ ] **T3.5** Criar `assembly_x86_converter.py` (guia selecionado, ~800KB)
  - **Arquivo:** `consult_systems/converters/assembly_x86_converter.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Instruções básicas, registradores, calling conventions indexados
  - **Tempo estimado:** 3h

- [ ] **T3.6** Criar `lua_reference_converter.py` (manual completo, ~1MB)
  - **Arquivo:** `consult_systems/converters/lua_reference_converter.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Manual Lua 5.4 completo indexado
  - **Tempo estimado:** 3h

- [ ] **T3.7** Criar `methodology_converter.py` (Polya + Pragmatic + Clean Code, ~500KB)
  - **Arquivo:** `consult_systems/converters/methodology_converter.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Metodologias de P&D e boas práticas indexadas
  - **Tempo estimado:** 2h

- [ ] **T3.8** Registrar todos no `_get_converter_registry()`
  - **Arquivo:** `consult_systems/cmd_consult.py` (modificação)
  - **Complexidade:** Baixa
  - **DoD:** `doxoade consult ingest effective_python` funciona
  - **Tempo estimado:** 30min

- [ ] **T3.9** Testar ingestão: `doxoade consult ingest all` completa em < 10min
  - **Arquivo:** N/A (teste)
  - **Complexidade:** Baixa
  - **DoD:** +1500 novos documentos indexados, banco final < 60MB
  - **Tempo estimado:** 1h

### Critérios de Aceite (DoD da Fase)
- ✅ +1500 novos documentos indexados
- ✅ Banco final < 60MB
- ✅ Busca por "pointer in C" retorna K&R + Linux SysProg
- ✅ Busca por "x86 mov instruction" retorna assembly guide
- ✅ Busca por "problem solving" retorna Polya + Pragmatic Programmer

---

## 🔷 FASE 4 — Revisão e QoL

### Objetivo
Polish final: UX, performance, documentação, testes de regressão.

### Tasklist

- [ ] **T4.1** Otimizar queries SQLite: adicionar índices em `category`, `difficulty`, `tags`
  - **Arquivo:** `consult_systems/doc_indexer.py` (modificação)
  - **Complexidade:** Baixa
  - **DoD:** Tempo médio de busca < 30ms
  - **Tempo estimado:** 1h

- [ ] **T4.2** Adicionar cache LRU para buscas frequentes (últimas 50 queries)
  - **Arquivo:** `consult_systems/doc_indexer.py` (modificação)
  - **Complexidade:** Média
  - **DoD:** Busca repetida 10x mais rápida
  - **Tempo estimado:** 2h

- [ ] **T4.3** Melhorar output do CLI: cores, formatação, snippets mais legíveis
  - **Arquivo:** `consult_systems/consult_renderer.py` (modificação)
  - **Complexidade:** Média
  - **DoD:** Output visualmente consistente com DoxColors
  - **Tempo estimado:** 2h

- [ ] **T4.4** Criar `doxoade consult stats`: mostra estatísticas do banco
  - **Arquivo:** `consult_systems/cmd_consult.py` (modificação)
  - **Complexidade:** Baixa
  - **DoD:** Mostra total docs, categorias, tamanho do banco
  - **Tempo estimado:** 1h

- [ ] **T4.5** Documentar novo sistema no README
  - **Arquivo:** `consult_systems/README.md` (modificação)
  - **Complexidade:** Baixa
  - **DoD:** Exemplos completos de uso, flags, arquitetura
  - **Tempo estimado:** 2h

- [ ] **T4.6** Criar suite de testes: 20 queries canônicas com resultados esperados
  - **Arquivo:** `tests/test_consult_queries.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Suite passa 100% (20/20 queries canônicas)
  - **Tempo estimado:** 3h

- [ ] **T4.7** Teste de carga: 100 buscas consecutivas, medir tempo médio e pico de RAM
  - **Arquivo:** N/A (teste)
  - **Complexidade:** Baixa
  - **DoD:** Pico de RAM < 80MB, tempo médio < 30ms
  - **Tempo estimado:** 1h

- [ ] **T4.8** Revisar todos os converters: garantir que nenhum quebra com URLs mudadas
  - **Arquivo:** `consult_systems/converters/*.py` (revisão)
  - **Complexidade:** Média
  - **DoD:** Todos os converters funcionam com URLs atuais
  - **Tempo estimado:** 2h

### Critérios de Aceite (DoD da Fase)
- ✅ Tempo médio de busca < 30ms
- ✅ Pico de RAM < 80MB durante buscas
- ✅ Suite de testes passa 100% (20/20 queries canônicas)
- ✅ README atualizado com exemplos completos
- ✅ Zero erros de sintaxe ou imports em `doxoade panel --fast`

---

## 🔷 FASE 5 — Integração com IDE

### Status
⏳ **Aguardando apresentação da IDE pelo Victor**

### Tasklist (Preliminar)

- [ ] **T5.1** Definir pontos de integração com a IDE
  - **Arquivo:** TBD
  - **Complexidade:** Alta
  - **DoD:** Documento de arquitetura de integração
  - **Tempo estimado:** TBD

- [ ] **T5.2** Expor API Lua para o Doxly/Lite XL
  - **Arquivo:** TBD
  - **Complexidade:** Alta
  - **DoD:** API funcional para busca e leitura de docs
  - **Tempo estimado:** TBD

- [ ] **T5.3** Renderizar resultados no dock lateral
  - **Arquivo:** TBD
  - **Complexidade:** Alta
  - **DoD:** Resultados visíveis no dock da IDE
  - **Tempo estimado:** TBD

- [ ] **T5.4** Ctrl+F no leitor de docs
  - **Arquivo:** `template/08_pot_panel.lua` (modificação)
  - **Complexidade:** Média
  - **DoD:** Ctrl+F funcional no ConsultDocReaderView
  - **Tempo estimado:** TBD

### Critérios de Aceite (DoD da Fase)
- ⏳ TBD (depende da apresentação da IDE)

---

## 📊 Resumo de Esforço

| Fase | Tarefas | Tempo Estimado | Prioridade |
|---|---|---|---|
| **1. Busca Inteligente** | 6 | ~11h | 🔴 Alta |
| **2. Grafo de Relações** | 8 | ~19h | 🔴 Alta |
| **3. Expansão de Fontes** | 9 | ~24h | 🟡 Média |
| **4. Revisão e QoL** | 8 | ~14h | 🟡 Média |
| **5. IDE Integration** | 4 | TBD | ⏳ Aguardando |
| **TOTAL** | **35** | **~68h** | |

---

## 🎯 Próximos Passos

1. **Revisar este taskier.md** e ajustar prioridades/estimativas
2. **Iniciar Fase 1** com T1.1 (QueryExpander)
3. **Atualizar checkboxes** conforme tarefas são completadas
4. **Criar branches** para cada fase (feature/consult-fase-1, etc.)

---

## 📝 Notas

- Este documento é vivo e deve ser atualizado conforme o progresso
- Estimativas de tempo são aproximadas e podem variar
- Prioridades podem ser ajustadas conforme necessidade do projeto
- Fase 5 depende da apresentação da IDE pelo Victor

---

**Última atualização:** 21/11/2026  
**Responsável:** Victor Alexandre  
**Revisor:** Qwen3.7
</content>
</write_to_file>

Criei o `taskier.md` como documento mestre de acompanhamento. Ele organiza as 5 fases em 35 tarefas granulares com:

- **Checkboxes** para marcar progresso
- **Metadados** por tarefa (arquivo, complexidade, DoD, tempo estimado)
- **Critérios de aceite** claros por fase
- **Resumo de esforço** total (~68h estimadas)

O documento está em `doxoade/docs/Protocols/taskier_consult_2.md` e pronto para você revisar e começar a Fase 1.

Quer que eu ajuste alguma estimativa ou prioridade antes de começarmos a implementação?

---


Excelente! A **Fase 0 — Placeholder & Aquecimento** está completa.

## 📊 Resumo do que foi criado

### 6 Arquivos Placeholder
1. **`query_expander.py`** — Expansão de queries com sinônimos Python
2. **`difficulty_classifier.py`** — Classificação automática de dificuldade
3. **`relation_graph.py`** — Grafo de co-ocorrência e similaridade Jaccard
4. **`taxonomy_builder.py`** — Taxonomia automática baseada em paths
5. **`word_tree.py`** — Trie de prefixos para autocomplete
6. **`migrate_metadata.py`** — Script de migração de metadados

### Características dos Placeholders
- ✅ **Interfaces públicas definidas** — Classes e métodos com assinaturas completas
- ✅ **Docstrings detalhados** — Explicam o que cada método fará na implementação real
- ✅ **Métodos stub** — Levantam `NotImplementedError` com mensagens claras
- ✅ **Testes básicos** — Cada arquivo tem `if __name__ == "__main__"` para validação
- ✅ **Imports funcionais** — Todos testados e funcionando

### Documentação
- ✅ **`taskier_fase0_placeholder.md`** — Documento mestre da fase
- ✅ **`taskier_consult_2.md`** — Atualizado com status da Fase 0

## 🎯 Princípio Atingido

> "O rascunho garante que a pintura seja feita com excelência."

