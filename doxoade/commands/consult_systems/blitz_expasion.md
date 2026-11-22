# 📋 BLITZPLAN CONSOLIDADO — Consult 2.0 (5 Fases)

**Protocolo:** ProDeNov 1.2.1 | **Data:** 21/11/2026  
**Subsistemas:** Thoth (parsing) · Hades (FTS5 + grafo) · Apolo (CLI) · Zeus (orquestração)  
**Princípio:** Zero IA externa · Zero dependências pesadas · 100% offline · <80MB RAM pico

---

## 🎯 Visão Geral do Ciclo

```
[FASE 1] Busca Inteligente  →  [FASE 2] Grafo de Relações  →  [FASE 3] Expansão de Fontes
      ↓                              ↓                                ↓
   TESTE                          TESTE                            TESTE
      ↓                              ↓                                ↓
[FASE 4] Polish + QoL  →  [FASE 5] Integração com IDE (Victor apresenta)
```

---

## 🔷 FASE 1 — Aprimoramento de Busca (3-4 dias)

### Objetivo
Transformar a busca FTS5 bruta em um motor contextual que entende intenção, expande queries e prioriza por relevância semântica (sem embeddings pesados).

### Arquivos Impactados
| Arquivo | Ação |
|---|---|
| `consult_systems/query_expander.py` | 🆕 Expansão de queries com sinônimos Python |
| `consult_systems/doc_indexer.py` | 🔧 Re-ranking contextual + metadados |
| `consult_systems/cmd_consult.py` | 🔧 Novas flags: `--expand`, `--strict`, `--related` |
| `~/.doxoade/consult_docs_fts5.db` | 🔧 Schema: adicionar `tags`, `difficulty`, `related_paths` |

### Tasklist
- [ ] **T1.1** Criar `query_expander.py` com dicionário de sinônimos Python (async/await/coroutine, decorator/@/wrapper, etc.)
- [ ] **T1.2** Adicionar campos `tags TEXT`, `difficulty TEXT`, `related_paths TEXT` na tabela `docs`
- [ ] **T1.3** Implementar `DifficultyClassifier` automático (beginner/intermediate/advanced baseado em indicadores)
- [ ] **T1.4** Re-ranking em `doc_indexer.py`: combinar FTS5 rank + boost por categoria + penalidade por boilerplate
- [ ] **T1.5** Adicionar flags `--expand` (expande termos), `--strict` (sem expansão), `--related` (mostra docs relacionados) no CLI
- [ ] **T1.6** Script de migração para popular `tags` e `difficulty` em documentos existentes

### Critérios de Aceite (DoD)
- ✅ Busca por "como usar async" retorna documentos de asyncio + exemplos práticos (top-5)
- ✅ Busca por "decorator" retorna PEP 318 + cheatsheet + exemplos do TheAlgorithms
- ✅ Tempo de busca < 50ms (Celeron N2808)
- ✅ `--expand` adiciona 30-50% mais resultados relevantes
- ✅ `--strict` mantém comportamento atual (FTS5 puro)

---

## 🔷 FASE 2 — Algoritmo de Suporte (Grafo de Relações) (5-6 dias)

### Objetivo
Construir um grafo de co-ocorrência e taxonomia automática que organiza os resultados em árvores de relação (word-tree), sem IA, usando apenas estatística de termos e estrutura de paths.

### Arquivos Impactados
| Arquivo | Ação |
|---|---|
| `consult_systems/relation_graph.py` | 🆕 Motor de grafo (co-ocorrência + Jaccard) |
| `consult_systems/taxonomy_builder.py` | 🆕 Constrói taxonomia automática a partir de paths |
| `consult_systems/doc_indexer.py` | 🔧 Integra grafo no `search()` |
| `consult_systems/cmd_consult.py` | 🔧 Novo comando: `doxoade consult graph <term>` |

### Algoritmo Proposto (3 Camadas)

**Camada 1: Grafo de Co-ocorrência**
```python
# Para cada documento, extrai keywords
# Constrói matriz de co-ocorrência: quantas vezes termo A e B aparecem juntos
# Salva em SQLite: relation_graph(term_a, term_b, weight)
```

**Camada 2: Similaridade Jaccard entre Documentos**
```python
# Para cada par de docs, calcula: |keywords_A ∩ keywords_B| / |keywords_A ∪ keywords_B|
# Salva: doc_relations(path_a, path_b, similarity)
# Threshold: só salva se similarity > 0.3
```

**Camada 3: Word-Tree (Árvore de Prefixos)**
```python
# Extrai os 500 termos mais frequentes do corpus
# Constrói trie de prefixos: "async" → ["asyncio", "async_def", "async_await"]
# Permite autocomplete e expansão hierárquica
```

### Tasklist
- [ ] **T2.1** Criar `relation_graph.py`: extrai keywords de todos os docs, constrói matriz de co-ocorrência
- [ ] **T2.2** Criar tabela `relation_graph(term_a, term_b, weight)` no SQLite
- [ ] **T2.3** Criar `taxonomy_builder.py`: analisa paths e constrói taxonomia (python/basic → python/advanced)
- [ ] **T2.4** Criar tabela `doc_relations(path_a, path_b, similarity)` com índice Jaccard
- [ ] **T2.5** Implementar word-tree: trie de prefixos dos 500 termos mais frequentes
- [ ] **T2.6** Integrar grafo no `search()`: após buscar FTS5, enriquece com `related_docs` (top-5 por Jaccard)
- [ ] **T2.7** Criar comando `doxoade consult graph <term>`: mostra grafo de relações de um termo
- [ ] **T2.8** Script de build inicial do grafo (rodar uma vez após ingestão)

### Critérios de Aceite (DoD)
- ✅ `consult search "asyncio"` retorna top-5 + 3 docs relacionados (via Jaccard)
- ✅ `consult graph "decorator"` mostra: termos co-ocorrentes + docs relacionados + taxonomia
- ✅ Word-tree permite autocomplete: "dec" → ["decorator", "decorators", "decoration"]
- ✅ Grafo construído em < 2min para 2000 docs
- ✅ Tamanho do grafo em disco < 5MB

---

## 🔷 FASE 3 — Expansão de Fontes (4-5 dias)

### Objetivo
Adicionar fontes de Python avançado + Sistemas (C, assembly, OS, engenharia reversa) + metodologias de P&D.

### Fontes Priorizadas

**Python (Cat 2 - Avançado)**
- [ ] Effective Python (Brett Slatkin) - 90 dicas práticas
- [ ] Fluent Python (Luciano Ramalho) - capítulos selecionados
- [ ] Python Cookbook (David Beazley) - receitas avançadas
- [ ] Real Python tutorials (seleção de 50 artigos)

**Sistemas (Cat 4 - Outrem)**
- [ ] The C Programming Language (K&R) - capítulos essenciais
- [ ] Linux System Programming (Robert Love) - excerpts
- [ ] x86 Assembly Guide (seleção)
- [ ] Batch/PowerShell scripting (Microsoft Docs)
- [ ] Bash/Shell scripting (GNU)
- [ ] Lua 5.4 Reference Manual
- [ ] Engenharia Reversa prática (seleção de artigos)

**P&D (Metodologia)**
- [ ] How to Solve It (Polya) - resolução de problemas
- [ ] The Pragmatic Programmer (excerpts)
- [ ] Clean Code (Robert Martin) - princípios
- [ ] Design Patterns (GoF) - já temos, mas expandir exemplos

### Arquivos Impactados
| Arquivo | Ação |
|---|---|
| `converters/effective_python_converter.py` | 🆕 |
| `converters/fluent_python_converter.py` | 🆕 |
| `converters/c_kr_converter.py` | 🆕 |
| `converters/linux_sysprog_converter.py` | 🆕 |
| `converters/assembly_x86_converter.py` | 🆕 |
| `converters/lua_reference_converter.py` | 🆕 |
| `cmd_consult.py` | 🔧 Registrar novos converters |

### Tasklist
- [ ] **T3.1** Criar `effective_python_converter.py` (90 dicas, ~300KB)
- [ ] **T3.2** Criar `fluent_python_converter.py` (capítulos selecionados, ~2MB)
- [ ] **T3.3** Criar `c_kr_converter.py` (K&R capítulos essenciais, ~1MB)
- [ ] **T3.4** Criar `linux_sysprog_converter.py` (excerpts, ~1.5MB)
- [ ] **T3.5** Criar `assembly_x86_converter.py` (guia selecionado, ~800KB)
- [ ] **T3.6** Criar `lua_reference_converter.py` (manual completo, ~1MB)
- [ ] **T3.7** Criar `methodology_converter.py` (Polya + Pragmatic + Clean Code, ~500KB)
- [ ] **T3.8** Registrar todos no `_get_converter_registry()`
- [ ] **T3.9** Testar ingestão: `doxoade consult ingest all` completa em < 10min

### Critérios de Aceite (DoD)
- ✅ +1500 novos documentos indexados
- ✅ Banco final < 60MB
- ✅ Busca por "pointer in C" retorna K&R + Linux SysProg
- ✅ Busca por "x86 mov instruction" retorna assembly guide
- ✅ Busca por "problem solving" retorna Polya + Pragmatic Programmer

---

## 🔷 FASE 4 — Revisão e QoL (2-3 dias)

### Objetivo
Polish final: UX, performance, documentação, testes de regressão.

### Tasklist
- [ ] **T4.1** Otimizar queries SQLite: adicionar índices em `category`, `difficulty`, `tags`
- [ ] **T4.2** Adicionar cache LRU para buscas frequentes (últimas 50 queries)
- [ ] **T4.3** Melhorar output do CLI: cores, formatação, snippets mais legíveis
- [ ] **T4.4** Criar `doxoade consult stats`: mostra estatísticas do banco (total docs, categorias, tamanho)
- [ ] **T4.5** Documentar novo sistema no README (exemplos de uso, flags, arquitetura)
- [ ] **T4.6** Criar suite de testes: 20 queries canônicas com resultados esperados
- [ ] **T4.7** Teste de carga: 100 buscas consecutivas, medir tempo médio e pico de RAM
- [ ] **T4.8** Revisar todos os converters: garantir que nenhum quebra com URLs mudadas

### Critérios de Aceite (DoD)
- ✅ Tempo médio de busca < 30ms
- ✅ Pico de RAM < 80MB durante buscas
- ✅ Suite de testes passa 100% (20/20 queries canônicas)
- ✅ README atualizado com exemplos completos
- ✅ Zero erros de sintaxe ou imports em `doxoade panel --fast`

---

## 🔷 FASE 5 — Integração com IDE (Victor apresenta)

### Status
⏳ **Aguardando apresentação da IDE**

### Escopo Preliminar
- Integrar motor de busca do `consult` como backend da IDE
- Expor API Lua para o Doxly/Lite XL
- Renderizar resultados no dock lateral
- Ctrl+F no leitor de docs (já planejado no `blitz_err_fonts.md`)

### Dependências
- Victor apresenta a IDE
- Definimos os pontos de integração
- Criamos bridge Lua ↔ Python (via JSON ou subprocesso)

---

## 📊 Cronograma Consolidado

| Fase | Duração | Entregável Principal |
|---|---|---|
| **1. Busca Inteligente** | 3-4 dias | Query expander + re-ranking + metadados |
| **2. Grafo de Relações** | 5-6 dias | Co-ocorrência + Jaccard + word-tree |
| **3. Expansão de Fontes** | 4-5 dias | +1500 docs (Python avançado + Sistemas + P&D) |
| **4. Revisão e QoL** | 2-3 dias | Otimização + testes + documentação |
| **5. IDE Integration** | TBD | Aguardando apresentação |

**Total estimado:** 14-18 dias de trabalho focado

---

## 🎯 Próximo Passo

Quer que eu comece pela **FASE 1** (aprimoramento de busca)?

Se sim, posso:
1. Criar o `query_expander.py` com dicionário de sinônimos Python
2. Implementar o `DifficultyClassifier`
3. Adicionar as flags `--expand`, `--strict`, `--related` no CLI

Ou prefere revisar alguma fase antes de começar?
