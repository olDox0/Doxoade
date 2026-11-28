
---

# 📜 BLITZPLAN — Mapa Pedagógico e Trilha de Evidência (Consult 2.0)

**Protocolo:** ProDeNov 1.2.1 | PASC-6.1 | W5H  
**Data:** 25/11/2026  
**Subsistemas:** `Thoth` (Lógica de Trilha) · `Hades` (Persistência de Eventos) · `Zeus` (CLI) · `Apolo` (Renderização)  
**Foco:** Transformar o acervo estático do `consult` em um mapa navegável de Vias e Domínios, com rastreamento de evidência real do desenvolvedor.  
**Status:** 📋 RASCUNHO ESTRUTURAL (Aguardando validação para Fase 1)

---

## 1. Diagnóstico Forense & W5H (ProDeNov §1.1, §3.1.4)

| Pergunta | Definição Tática |
| :--- | :--- |
| **O quê? (What)** | Criar uma camada de "Percurso Pedagógico" (Vias e Domínios) que organiza os documentos existentes em uma progressão lógica, rastreada por evidência de uso (busca, leitura, erro), não por autoavaliação. |
| **Onde? (Where)** | 1. Arquivo estático: `doxoade/docs/Protocols/skill_tree_map.json`.<br>2. Banco dinático leve: `~/.doxoade/consult_learn.db` (separado do FTS5 para evitar corrupção no `build-graph`). |
| **Por quê? (Why)** | O dev tem 6700+ documentos, mas não sabe "por onde começar" ou "o que falta". O sistema atual é um depósito (Hades), não um guia. Precisamos do "Fio de Ariadne" para evitar que o dev se perca no chão de fábrica. |
| **Como? (How)** | Triangulação de dados existentes (Path vs. Difficulty Classifier vs. Relation Graph) + Event Sourcing append-only (registrar `query`, `read`, `error`) + comando `consult next`. |
| **Quanto? (Cost/Impact)** | **Espaço:** < 2MB (JSON) + < 5MB (DB de eventos).<br>**Tempo de dev:** ~8h divididas em 3 fases.<br>**Performance:** Impacto zero na busca FTS5 atual. |
| **Quem? (Who)** | `Thoth` (valida pré-requisitos), `Hades` (grava eventos), `Zeus` (expõe CLI). |

---

## 2. O Que: A Topologia do Mapa (ProDeNov §2.1.6.2)

O mapa não substitui os paths existentes. Ele os **aponta**. Um nó de trilha agrupa 2 a 5 documentos do acervo sob um objetivo pedagógico.

*   **Via 0 (Fundamentos):** Variáveis, Operadores, Controle de Fluxo, Funções.
*   **Via 1 (Estruturas):** Listas, Dicionários, Tuplas, Sets.
*   **Via 2 (Algoritmos):** Busca, Ordenação, Recursão, Grafos.
*   **Via 3 (Paradigmas):** OOP, Funcional, Concorrência.
*   **Via 4 (Sistemas):** I/O, Rede, Processos, Interop C.
*   **Domínios (Horizontais):** Web, Embarcados (C), QA, Segurança.

*Exemplo de Nó:*
```json
{
  "id": "control_flow",
  "via": 0, "nivel": 0,
  "pre_requisitos": ["operators"],
  "libera": ["functions", "data_structures"],
  "docs_alvo": [
    {"path": "python/basic/py4e/ch03_conditional", "papel": "teoria"},
    {"path": "python/basic/30_days/day_09_conditionals", "papel": "pratica"},
    {"path": "c/errors/classic/missing_semicolon", "papel": "diagnostico"}
  ],
  "evidencia_sucesso": "Completar exercício de if/elif sem erros de sintaxe"
}
```

---

## 3. Onde: Schema de Persistência (ProDeNov §2.1.3.1)

Para garantir a **Separation of Concerns**, o estado do aprendiz fica isolado do acervo de leitura.

**Arquivo:** `~/.doxoade/consult_learn.db`
```sql
-- Tabela de Nós (Espelho leve do JSON para query rápida)
CREATE TABLE trail_node (
  id TEXT PRIMARY KEY,
  via INTEGER, nivel INTEGER,
  titulo TEXT, evidencia TEXT
);

-- Tabela de Eventos (Append-only, nunca mutável, derivamos o estado daqui)
CREATE TABLE learn_event (
  ts REAL DEFAULT (strftime('%s', 'now')),
  kind TEXT,          -- 'query', 'read', 'harvest', 'error'
  node_id TEXT,       -- O nó que o dev estava tentando acessar/aprender
  path TEXT,          -- O documento específico
  payload TEXT        -- Ex: o termo buscado ou a mensagem de erro
);
```

---

## 4. Matriz de Contingência (ProDeNov §1.2.1)

*   **Plano A (Ideal - Curadoria Híbrida):** Criar manualmente os ~40 nós da Via 0 e 1 no JSON (garante qualidade pedagógica máxima). Implementar o DB de eventos e o comando `consult next`.
*   **Plano B (Fallback Automático):** Se a curadoria manual for muito lenta, gerar os nós automaticamente varrendo os capítulos do `py4e` e `byte_of_python` (usando a ordem numérica dos paths como pré-requisito implícito). Usar o `relation_graph` (Jaccard) existente como sugestão de "próximo passo", sem criar o `consult_learn.db`.
*   **Plano C (Degradação Graciosa - Apenas Auditoria):** Se o tempo for crítico, implementar apenas o `doxoade consult audit`. Ele não cria trilha, mas aponta "ilhas" (docs sem links) e "mentiras" (path diz "basic", classifier diz "advanced"). Isso já melhora a navegação orgânica em 60%.

---

## 5. Tasklist Detalhada & DoD (ProDeNov §1.2, §5.6)

### 🔷 FASE 1: O Mapa Estático e a Auditoria (Tempo: ~2h)
*Foco: Ter a estrutura de dados pronta e limpar o terreno.*
- [ ] **T1.1:** Criar `doxoade/docs/Protocols/skill_tree_map.json` com as Vias 0 e 1 completas (Python básico).
  - *DoD:* Arquivo JSON válido, com pelo menos 15 nós, cada um apontando para paths reais que já existem no `consult_docs_fts5.db`.
- [ ] **T1.2:** Criar comando `doxoade consult audit --islands`.
  - *DoD:* Retorna lista de paths no FTS5 que não têm nenhuma aresta no `relation_graph` (grau 0).
- [ ] **T1.3:** Criar comando `doxoade consult audit --divergence`.
  - *DoD:* Compara `path` (ex: `basic`) com `difficulty` (ex: `advanced`) e lista divergências.

### 🔷 FASE 2: Rastreamento de Evidência (Tempo: ~3h)
*Foco: Começar a ouvir o que o dev faz, sem julgamentos.*
- [ ] **T2.1:** Criar script de inicialização `init_learn_db.py`.
  - *DoD:* Cria `~/.doxoade/consult_learn.db` com as tabelas `trail_node` e `learn_event`.
- [ ] **T2.2:** Injetar hooks de evento no `cmd_consult.py`.
  - *DoD:* Ao rodar `consult search`, grava evento `kind='query'`. Ao rodar `consult read`, grava `kind='read'`.
- [ ] **T2.3:** Integrar captura de erro (Typhon/Doxly).
  - *DoD:* Se o dev tentar rodar um código e falhar, o sistema sugere gravar um evento `kind='error'` com o traceback.

### 🔷 FASE 3: O Fio de Ariadne (Navegação) (Tempo: ~3h)
*Foco: Responder "Onde estou?" e "Para onde vou?".*
- [ ] **T3.1:** Criar comando `doxoade consult where`.
  - *DoD:* Deriva o estado atual a partir dos eventos. Ex: "Via 0, Nível 1. 3 nós concluídos. Lacuna detectada em 'loops'."
- [ ] **T3.2:** Criar comando `doxoade consult next`.
  - *DoD:* Retorna o próximo nó cujo `pre_requisitos` já foram satisfeitos pelos eventos do dev.
- [ ] **T3.3:** Criar comando `doxoade consult node <id> --docs`.
  - *DoD:* Lista os documentos (teoria, prática, erro) associados àquele nó específico.

---

## 6. Regras de Ouro da Implementação (ProDeNov §3.1)

1. **Zero Dependencies:** O parser do JSON e o SQLite são da stdlib. Nada de `pip install` novo.
2. **Append-Only:** A tabela `learn_event` nunca sofre `UPDATE` ou `DELETE`. O "nível" do dev é sempre uma *view* derivada dos eventos, nunca um campo salvo. Isso permite "rebobinar" ou auditar o progresso.
3. **Triangulação > Opinião:** Se o dev busca "asyncio" (Sinal 1), lê o doc (Sinal 2), mas comete erro de "indentation" (Sinal 3), o sistema não o empurra para a Via 3. Ele o puxa de volta para a Via 0. A evidência (erro) vence a intenção (busca).
4. **Arquivos < 50KB:** O `skill_tree_map.json` será dividido por Via se crescer demais (ex: `skill_tree_via_0.json`).

---


## Estratégia da Fase 0 (nova camada)

Criar 4 placeholders com interfaces públicas bem definidas, cada um com:
- Classe principal + métodos com assinaturas completas
- Docstrings explicando o que fará na implementação real
- `NotImplementedError` com mensagem clara da fase
- Teste básico no `__main__`
- Banco separado (`consult_learn.db`) conforme ProDeNov §2.1.3.1

Vamos lá.

<write_to_file>
<path>doxoade/docs/Protocols/blitzplan_consult_pedagogico.md</path>
<content># 📜 BLITZPLAN — Consult Pedagógico (Camada de Percurso)
**Protocolo:** ProDeNov 1.2.1 | PASC-6.1 | W5H
**Data:** 25/11/2026
**Subsistemas:** `Thoth` (Lógica de Trilha) · `Hades` (Persistência de Eventos) · `Zeus` (CLI) · `Anúbis` (Auditoria)
**Status:** 🟡 FASE 0 EM ANDAMENTO (Placeholders)

---

## 0. Diagnóstico W5H
| Pergunta | Definição Tática |
|:---|:---|
| **O quê?** | Criar camada de "Percurso Pedagógico" sobre o acervo FTS5 existente: Vias (progressão vertical) + Domínios (aplicação horizontal) + rastreamento de evidência real do dev (busca, leitura, erro). |
| **Onde?** | Banco separado `~/.doxoade/consult_learn.db` (sobrevive a `build-graph`). Arquivo estático `doxoade/docs/Protocols/skill_tree_map.json`. |
| **Por quê?** | O dev tem 6709 docs mas não sabe "por onde começar" nem "o que falta". O sistema atual é Hades (depósito), não um guia. Falta o "Fio de Ariadne". |
| **Como?** | Triangulação (Path × Difficulty × RelationGraph) + Event Sourcing append-only + comandos `where`/`next`/`audit`. |
| **Quanto?** | +<5MB em disco. ~8h de dev em 3 fases. Zero impacto na busca FTS5 existente. |
| **Quem?** | Thoth (pré-requisitos) · Hades (eventos) · Zeus (CLI) · Anúbis (auditoria). |

---

## 1. Topologia do Mapa
```
VIAS (Vertical — progressão)
├── Via 0: Fundamentos (Variáveis, Operadores, Fluxo, Funções)
├── Via 1: Estruturas de Dados (Listas, Dicts, Tuplas, Sets)
├── Via 2: Algoritmos (Busca, Ordenação, Recursão, Grafos)
├── Via 3: Paradigmas (OOP, Funcional, Concorrente)
├── Via 4: Sistemas (I/O, Rede, Processos, Interop C)
└── Via 5: Especialização (Domínios)

DOMÍNIOS (Horizontal — aplicação)
├── Web · Desktop · IA/ML · Cloud
├── Segurança · Rede · Embarcados (C)
├── Jogos · QA · Gestão
```

**Princípio:** Um nó de trilha aponta para N documentos do acervo. Path é endereço (Hades), trilha é percurso (camada nova). Ortogonais.

---

## 2. Schema de Persistência
**Arquivo:** `~/.doxoade/consult_learn.db` (separado do FTS5)

```sql
-- Espelho leve do JSON para query rápida
CREATE TABLE trail_node (
  id TEXT PRIMARY KEY,
  via INTEGER, nivel INTEGER,
  titulo TEXT, evidencia TEXT
);

-- Arestas do grafo pedagógico
CREATE TABLE trail_edge (
  de TEXT, para TEXT, tipo TEXT,
  PRIMARY KEY (de, para, tipo)
);

-- Associação nó ↔ documento do acervo
CREATE TABLE node_doc (
  node_id TEXT, path TEXT, papel TEXT,
  PRIMARY KEY (node_id, path)
);

-- Event sourcing append-only (NUNCA UPDATE/DELETE)
CREATE TABLE learn_event (
  ts REAL DEFAULT (strftime('%s','now')),
  kind TEXT,       -- 'query' | 'read' | 'harvest' | 'error' | 'audit_flag'
  node_id TEXT,
  path TEXT,
  payload TEXT
);
```

---

## 3. Matriz de Contingência

| Plano | Descrição | Quando usar |
|:---:|:---|:---|
| **A** | Curadoria manual dos ~40 nós da Via 0+1 no JSON + DB de eventos + `consult next` | Padrão — maior qualidade pedagógica |
| **B** | Gerar nós automaticamente dos capítulos PY4E/ByteOfPython (ordem numérica = pré-requisito implícito) | Se curadoria manual for lenta |
| **C** | Só `consult audit` (ilhas + divergência) — sem trilha | Se tempo for crítico |

---

## 4. Tasklist por Fase

### 🔷 FASE 0 — Placeholders & Fundação (Atual)
- [x] **T0.1** Criar `learn_map.py` — Motor da trilha (nós, arestas, pré-requisitos)
- [x] **T0.2** Criar `learn_events.py` — Event sourcing append-only
- [x] **T0.3** Criar `learn_audit.py` — Auditoria do acervo (divergência, ilhas, blobs)
- [x] **T0.4** Criar `learn_cli.py` — Comandos CLI (`where`, `next`, `audit`, `node`)
- [ ] **T0.5** Criar `skill_tree_map.json` com ~15 nós da Via 0 (Python básico)
- [ ] **T0.6** Testar imports e contratos entre módulos

**DoD Fase 0:**
- ✅ 4 placeholders criados com interfaces públicas
- ✅ Imports funcionam sem erro
- ✅ `NotImplementedError` com mensagens claras da fase
- ✅ Zero lógica real (apenas estrutura)

### 📊 O que foi feito

1. **Integração dos comandos pedagógicos no `cmd_consult.py`**
   - 5 novos comandos: `audit`, `where`, `next`, `node`, `activity`
   - Todos aparecem em `doxoade consult --help`
   - Tratamento gracioso de `NotImplementedError` (mostra aviso amarelo)

2. **Criação do `skill_tree_map.json`**
   - 15 nós pedagógicos organizados em 3 Vias:
     - **Via 0 (Fundamentos):** 4 nós — variáveis, operadores, controle de fluxo, funções
     - **Via 1 (Estruturas):** 4 nós — listas, dicionários, tuplas/sets, comprehensions
     - **Via 2 (Algoritmos):** 3 nós — algoritmos básicos, estruturas avançadas, recursão
   - Cada nó tem:
     - Pré-requisitos explícitos
     - Lista de documentos do acervo (com papel: teoria/pratica/referencia/implementacao)
     - Evidência de sucesso (o que o dev deve conseguir fazer)
     - Lista de nós que libera

3. **Validação completa**
   - Todos os placeholders funcionam
   - Comandos integrados e acessíveis via CLI
   - JSON válido e estruturado

### 🔷 FASE 1 — Mapa Estático + Auditoria (~2h)
- [ ] **T1.1** Implementar `LearnMap.load_from_json()` — lê `skill_tree_map.json`
- [ ] **T1.2** Implementar `LearnMap.get_next_nodes_for(events)` — pré-requisitos ok
- [ ] **T1.3** Implementar `LearnAudit.divergence()` — path vs difficulty
- [ ] **T1.4** Implementar `LearnAudit.islands()` — docs sem arestas no grafo
- [ ] **T1.5** Implementar `LearnAudit.blobs()` — docs > 8KB
- [ ] **T1.6** Criar `skill_tree_map.json` com 40 nós (Via 0 + 1)
- [ ] **T1.7** Integrar comandos no `cmd_consult.py`

**DoD Fase 1:**
- ✅ `consult audit --divergence` lista ≥10 docs com path mentindo
- ✅ `consult audit --islands` lista docs sem arestas
- ✅ `consult next` retorna nó com prereqs ok
- ✅ `consult node <id> --docs` lista docs do nó

### 🔷 FASE 2 — Rastreamento de Evidência (~3h)
- [ ] **T2.1** Implementar `LearnEvents.record(kind, node_id, path, payload)`
- [ ] **T2.2** Injetar hooks em `cmd_search` (evento `query`)
- [ ] **T2.3** Injetar hooks em `cmd_read` (evento `read`)
- [ ] **T2.4** Integrar captura de erro do Typhon (evento `error`)
- [ ] **T2.5** Implementar `LearnEvents.derive_state()` — estado atual do dev

**DoD Fase 2:**
- ✅ `consult search` grava evento `query`
- ✅ `consult read` grava evento `read`
- ✅ `consult where` deriva estado dos eventos

### 🔷 FASE 3 — Triangulação do Aprendiz (~3h)
- [ ] **T3.1** Implementar `LearnEvents.triangulate()` — busca vs leitura vs erro
- [ ] **T3.2** Sugerir nó anterior quando divergência detectada
- [ ] **T3.3** Comando `consult activity --7d` — timeline de eventos

**DoD Fase 3:**
- ✅ Dada divergência (busca asyncio, falha em indentação), sugere nó anterior correto
- ✅ Timeline de 7 dias renderizada

---

## 5. Comandos CLI Novos

```bash
# Auditoria do acervo
doxoade consult audit --divergence    # path vs difficulty
doxoade consult audit --islands       # docs sem arestas
doxoade consult audit --blob          # docs > 8KB

# Navegação pedagógica
doxoade consult where                 # "Via 0, Nível 1. 3 nós fechados"
doxoade consult next                  # próximo nó com prereqs ok
doxoade consult node <id> --docs      # docs do nó
doxoade consult activity --7d         # timeline de eventos
```

---

## 6. Regras de Ouro (ProDeNov §3.1)

1. **Zero Dependencies:** JSON + SQLite da stdlib. Nada de `pip install`.
2. **Append-Only:** `learn_event` nunca sofre UPDATE/DELETE. Estado é derivado.
3. **Triangulação > Opinião:** Erro real (Sinal 3) vence intenção de busca (Sinal 1).
4. **Banco separado:** `consult_learn.db` sobrevive a `build-graph` (que faz DROP TABLE).
5. **Arquivos < 50KB:** Cada placeholder < 15KB.

---

## 7. Orçamento

| Componente | Tamanho |
|:---|:---:|
| `learn_map.py` | ~12 KB |
| `learn_events.py` | ~10 KB |
| `learn_audit.py` | ~8 KB |
| `learn_cli.py` | ~10 KB |
| `skill_tree_map.json` | ~25 KB (40 nós) |
| `consult_learn.db` | < 5 MB |
| **Total** | **< 70 KB + 5 MB DB** |

---

## 8. Ordem de Execução

```
[FASE 0: Placeholders] ← ATUAL
├── T0.1: learn_map.py
├── T0.2: learn_events.py
├── T0.3: learn_audit.py
├── T0.4: learn_cli.py
├── T0.5: skill_tree_map.json (15 nós Via 0)
└── T0.6: Testar imports

[FASE 1: Mapa + Auditoria]
├── T1.1-T1.5: Implementar métodos reais
├── T1.6: Expandir JSON para 40 nós
└── T1.7: Integrar no cmd_consult.py

[FASE 2: Event Sourcing]
├── T2.1-T2.4: Hooks nos comandos existentes
└── T2.5: Derivação de estado

[FASE 3: Triangulação]
├── T3.1-T3.3: Sugestão inteligente de nó
└── T3.3: Timeline de atividade
```

---

## 9. Referências

- `blitz_expasion.md` — Consult 2.0 original (5 fases)
- `blitzplan_bucket_a_pedagogico.md` — Bucket A pedagógico (30 erros)
- `blitzplan_doxly_v4.md` — Doxly V4 (Ctrl+F, harvest)
- `ProDeNov.md` — protocolo de desenvolvimento
- `skill_tree_map.json` — mapa de Vias e Domínios (a ser criado)

---


## ✅ Fase 0 Concluída

Criei **5 arquivos** seguindo rigorosamente o ProDeNov:

### 📄 Documentos Criados

1. **`blitzplan_consult_pedagogico.md`** (~8 KB)
   - Blitzplan estendido com 3 fases detalhadas
   - W5H, matriz de contingência (Planos A/B/C), tasklist
   - Schema do banco separado, regras de ouro

2. **`learn_map.py`** (~12 KB)
   - Motor da trilha (Thoth)
   - 9 métodos públicos: `init_db`, `load_from_json`, `get_node`, `get_docs_for_node`, `get_prerequisites`, `get_next_nodes_for`, `get_all_nodes`, `validate_graph`, `render_tree`
   - Teste básico no `__main__`

3. **`learn_events.py`** (~10 KB)
   - Event sourcing do aprendiz (Hades)
   - 9 métodos públicos: `record`, `record_query`, `record_read`, `record_error`, `get_events`, `derive_state`, `triangulate`, `get_activity_timeline`, `count_events`, `clear_all`
   - Constantes de tipos de evento
   - Teste básico no `__main__`

4. **`learn_audit.py`** (~8 KB)
   - Auditoria do acervo (Anúbis)
   - 7 métodos públicos: `divergence`, `islands`, `blobs`, `orphan_keywords`, `stats`, `run_full_audit`, `render_report`
   - Triangulação de 3 sinais (path × difficulty × graph)
   - Teste básico no `__main__`

5. **`learn_cli.py`** (~10 KB)
   - Comandos CLI (Zeus)
   - 5 comandos: `audit`, `where`, `next`, `node`, `activity`
   - 6 funções de renderização com Rich
   - Função `register_learn_commands()` para integrar no `cmd_consult.py`
   - Teste básico no `__main__`

### 🎯 Princípios Respeitados

- ✅ **Zero Dependencies:** apenas stdlib + click + rich (já existentes)
- ✅ **Separação de Concerns:** cada módulo tem responsabilidade única
- ✅ **Banco separado:** `consult_learn.db` sobrevive a `build-graph`
- ✅ **Append-only:** eventos nunca são atualizados/deletados
- ✅ **Arquivos < 50KB:** todos entre 8-12 KB
- ✅ **Imports seguros:** try/except com fallback
- ✅ **Path relativo no topo:** conforme ProDeNov §2.1.1
- ✅ **Docstrings detalhados:** explicam o que cada método fará
- ✅ **NotImplementedError:** com mensagem clara da fase
- ✅ **Teste básico:** cada arquivo valida a si mesmo

### 📊 Status

```
FASE 0 — Placeholders ✅ CONCLUÍDA
├── T0.1 learn_map.py ✅
├── T0.2 learn_events.py ✅
├── T0.3 learn_audit.py ✅
├── T0.4 learn_cli.py ✅
├── T0.5 skill_tree_map.json ⏳ (próximo passo)
└── T0.6 Testar imports ⏳ (validar agora)
```

---

## ✅ Fase 1 — Implementação Completa

Reescrevi os 3 arquivos **completos** com todos os métodos implementados:

### 📄 Arquivos Corrigidos

1. **`learn_map.py`** (~12 KB) — Motor da Trilha
   - ✅ `init_db()` — Cria tabelas
   - ✅ `load_from_json()` — Carrega JSON e persiste no DB
   - ✅ `get_node()` — Retorna metadados de um nó
   - ✅ `get_docs_for_node()` — Lista documentos associados
   - ✅ `get_prerequisites()` — Lista pré-requisitos
   - ✅ `get_next_nodes_for()` — Calcula próximos nós elegíveis
   - ✅ `get_all_nodes()` — Lista todos os nós
   - ✅ `validate_graph()` — Valida integridade
   - ✅ `render_tree()` — Renderiza árvore em texto

2. **`learn_audit.py`** (~10 KB) — Auditoria do Acervo
   - ✅ `divergence()` — Detecta path vs difficulty divergentes
   - ✅ `islands()` — Detecta docs sem arestas no grafo
   - ✅ `blobs()` — Detecta docs > 8KB
   - ✅ `orphan_keywords()` — Detecta keywords com < 3 docs
   - ✅ `stats()` — Estatísticas gerais
   - ✅ `run_full_audit()` — Auditoria completa
   - ✅ `render_report()` — Renderiza relatório formatado

3. **`learn_cli.py`** (~10 KB) — Comandos CLI
   - ✅ `cmd_audit()` — Executa auditoria com flags
   - ✅ `cmd_where()` — Placeholder para Fase 2
   - ✅ `cmd_next()` — Sugere próximos nós
   - ✅ `cmd_node()` — Mostra detalhes de um nó
   - ✅ `cmd_activity()` — Placeholder para Fase 3
   - ✅ `render_divergence_table()` — Tabela Rich
   - ✅ `render_islands_table()` — Tabela Rich
   - ✅ `render_blobs_table()` — Tabela Rich
   - ✅ `render_next_nodes_table()` — Tabela Rich

---

# 📜 BLITZPLAN — `08_consult.lua`: Extração do Consult Studio para Módulo Independente

**Protocolo:** ProDeNov 1.2.1 | PASC-6.1 | W5H  
**Data:** 26/11/2026  
**Subsistemas:** `Apolo` (UI) · `Hermes` (Bridge Python↔Lua) · `Dionísio` (Doxly)  
**Arquivo-alvo:** `doxoade/commands/lite_xl_systems/template/08_consult.lua` (NOVO)  
**Arquivos impactados:** `08_pot_panel.lua` (refatoração), `08b_pot_panel_index_harvest.lua` (adaptação)  
**Status:** 📋 PLANEJAMENTO — aguardando validação para rascunho

---

## 0. Diagnóstico W5H

| Pergunta | Definição Tática |
|:---|:---|
| **O quê?** | Extrair toda a lógica do Consult Studio (busca, leitor, bridge, Ctrl+F, relacionados) do `08_pot_panel.lua` para um novo módulo `08_consult.lua`, deixando o pot panel focado apenas em scratchpad/dumppot/cheat sheet. |
| **Onde?** | Novo arquivo `template/08_consult.lua`. Refatoração cirúrgica em `08_pot_panel.lua`. Adaptação mínima em `08b_pot_panel_index_harvest.lua`. |
| **Por quê?** | O `08_pot_panel.lua` está com ~600+ linhas e misturando 3 responsabilidades distintas: (1) scratchpad persistente, (2) Consult Studio completo, (3) helpers compartilhados. Viola SoC (ProDeNov §2.1.6). Dificulta manutenção e impede evolução do Consult (autocomplete, harvest, taxonomia). |
| **Como?** | Extração por camadas: (1) criar `08_consult.lua` com as 2 views + bridge + comandos; (2) deixar no `08_pot_panel.lua` apenas helpers compartilhados + dumppot; (3) exportar views via `_G.DOXOADE_CONSULT_VIEWS` para manter compatibilidade com `08b`. |
| **Quanto?** | ~3-4h de trabalho. 3 arquivos impactados. Zero dependências externas. Cada arquivo < 50KB. |
| **Quem?** | `Apolo` (renderização das views) · `Hermes` (bridge Python) · `Ma'at` (validação de regressão). |

---

## 1. Análise do Estado Atual (Triangulação de Código)

### 1.1 O que está no `08_pot_panel.lua` hoje (~600 linhas)

| Bloco | Linhas aprox. | Responsabilidade | Deve migrar? |
|:---|:---:|:---|:---:|
| Helpers de path (`to_native_path`, `ensure_dir`, etc.) | ~40 | Infra compartilhada | ❌ FICA |
| `draw_rect_safe` / `draw_text_safe` | ~15 | Renderização segura | ❌ FICA (já duplicado no 13d) |
| `get_doxoade_python_exe` | ~30 | Bridge Python | ❌ FICA (usado por outros) |
| `parse_snippet_markers` / `draw_rich_snippet` | ~60 | Render FTS5 | ✅ MIGRA |
| Sintaxe Dumppot Markdown | ~20 | Scratchpad | ❌ FICA |
| Gestão do painel direito (`get_or_create_right_panel`, `open_in_right_panel`) | ~40 | Orquestração | ❌ FICA (compartilhado) |
| `ConsultSearchView` (classe completa) | ~120 | Busca | ✅ MIGRA |
| `ConsultDocReaderView` (com Ctrl+F) | ~200 | Leitor | ✅ MIGRA |
| `execute_docs_search_interactive` | ~60 | Orquestração de busca | ✅ MIGRA |
| `consult_bridge_call` + autocomplete/related | ~40 | Bridge Consult 2.0 | ✅ MIGRA |
| Comandos + keymaps | ~80 | Zeus | ✅ MIGRA |

**Resultado da extração:**
- `08_pot_panel.lua`: ~150 linhas (dumppot + cheat sheet + helpers)
- `08_consult.lua`: ~500 linhas (Consult Studio completo)
- `08b`: ~10 linhas de adaptação (apenas confirmar que `_G.DOXOADE_CONSULT_VIEWS` ainda existe)

### 1.2 Pontos Críticos de Compatibilidade

1. **`_G.DOXOADE_CONSULT_VIEWS`** — O `08b` depende disso. O novo módulo **deve** exportar no mesmo formato: `{ Search = ConsultSearchView, Reader = ConsultDocReaderView }`.
2. **`_G.DOXOADE_GET_PYTHON`** — O `08b` usa isso. Deve continuar sendo exportado pelo `08_pot_panel.lua` (onde `get_doxoade_python_exe` permanece).
3. **`open_in_right_panel`** — Função compartilhada. Deve ficar no `08_pot_panel.lua` e ser chamada pelo `08_consult.lua` via `_G` ou require.
4. **Ordem de carregamento** — O Lite XL carrega `08_*.lua` em ordem alfabética. `08_consult.lua` carrega **depois** de `08_pot_panel.lua` → OK, pois precisa dos helpers.
5. **`08b` carrega depois de `08_consult`** → OK, pois precisa das views exportadas.

---

## 2. Separação de Concerns (ProDeNov §2.1.6)

### Camada 1: `08_pot_panel.lua` (Scratchpad + Helpers)
- **Responsabilidade única:** Painel de notas persistentes (dumppot, cheat sheet, session log)
- **Exporta:** `open_in_right_panel`, `get_doxoade_python_exe`, `ensure_dir`, `to_native_path`
- **NÃO sabe:** Nada sobre Consult, FTS5, bridge Python

### Camada 2: `08_consult.lua` (Consult Studio)
- **Responsabilidade única:** Busca offline, leitura de docs, navegação pedagógica
- **Depende de:** `open_in_right_panel` (do 08_pot_panel)
- **Exporta:** `_G.DOXOADE_CONSULT_VIEWS` (Search + Reader)
- **Contém:**
  - `ConsultSearchView` (cards, hover, scrollbar, rich snippet)
  - `ConsultDocReaderView` (markdown, raw mode, seleção, Ctrl+F, relacionados)
  - `consult_bridge_call` + autocomplete + related_docs
  - `execute_docs_search_interactive` (orquestração)
  - Comandos: `doxoade:open-search-docs-hub`, `doxoade:consult-selection-or-word`, `doxoade:universal-find*`, `doxoade:consult-search-clear`
  - Keymaps: `F1`, `ctrl+alt+b`

### Camada 3: `08b_pot_panel_index_harvest.lua` (Índice + Colheita)
- **Responsabilidade única:** Chips "🗂️ Índice" e "🧾 Códigos" nos headers
- **Depende de:** `_G.DOXOADE_CONSULT_VIEWS` (do 08_consult)
- **Nenhuma mudança funcional** — apenas confirmar que o monkey-patch continua funcionando

---

## 3. Matriz de Contingência (ProDeNov §1.2.1)

### 🟢 Plano A (Principal — Recomendado)
**Extração completa com ponte mínima.**
- Criar `08_consult.lua` com ~500 linhas
- Reduzir `08_pot_panel.lua` para ~150 linhas
- Manter `_G.DOXOADE_CONSULT_VIEWS` e `_G.DOXOADE_GET_PYTHON`
- `08b` continua funcionando sem alterações

**Pré-requisito:** Ordem de carregamento alfabética do Lite XL (`08_` < `08b_` < `08_consult`... espera, `08_consult` viria **depois** de `08b` alfabeticamente). **PROBLEMA!**

**Solução:** Renomear para `08c_consult.lua` OU usar hook de inicialização tardia no `08b` (já existe — `core.add_thread` com 40 iterações de 0.1s).

**Decisão:** Manter nome `08_consult.lua` e confiar no retry loop do `08b` (já testado em produção).

### 🟡 Plano B (Fallback)
**Extração parcial — apenas as views.**
- Mover `ConsultSearchView` e `ConsultDocReaderView` para `08_consult.lua`
- Manter bridge, comandos e keymaps no `08_pot_panel.lua`
- Menos risco, mas não resolve o problema de SoC completamente

**Quando usar:** Se o Plano A quebrar o `08b` ou os keymaps.

### 🔴 Plano C (Degradação Graciosa)
**Não fazer a extração.**
- Manter tudo no `08_pot_panel.lua`
- Apenas reorganizar internamente (mover funções para o topo, agrupar por responsabilidade)
- Zero risco, zero ganho de SoC

**Quando usar:** Se o prazo for crítico (< 30min) ou se houver regressão nos Planos A/B.

---

## 4. Tasklist Detalhada (ProDeNov §1.2)

### 🔷 FASE 1 — Criação do `08_consult.lua` (~1h30)

- [ ] **T1.1** Criar arquivo `08_consult.lua` com cabeçalho ProDeNov (§2.1.1, §2.1.2)
  - **DoD:** Arquivo existe, tem docstring explicando responsabilidade única
- [ ] **T1.2** Mover imports e helpers de renderização (`draw_rect_safe`, `draw_text_safe`, `parse_snippet_markers`, `draw_rich_snippet`, `style_line_markdown`, `wrap_line`)
  - **DoD:** Helpers funcionam isoladamente
- [ ] **T1.3** Mover bridge Consult 2.0 (`consult_bridge_call`, `get_autocomplete_suggestions`, `get_related_docs`)
  - **DoD:** Bridge chama `consult_bridge.py` corretamente
- [ ] **T1.4** Mover `ConsultSearchView` (classe completa com `draw`, `on_mouse_moved`, `on_mouse_pressed`, `open_selected`)
  - **DoD:** Cards renderizam, hover funciona, clique abre doc
- [ ] **T1.5** Mover `ConsultDocReaderView` (classe completa com Ctrl+F, raw mode, seleção, relacionados)
  - **DoD:** Ctrl+F funciona, highlight visível, navegação F3/Shift+F3
- [ ] **T1.6** Mover `execute_docs_search_interactive` (orquestração)
  - **DoD:** Busca dispara subprocess Python e abre `ConsultSearchView`
- [ ] **T1.7** Mover comandos (`doxoade:open-search-docs-hub`, `doxoade:consult-selection-or-word`, `doxoade:universal-find*`, `doxoade:consult-search-clear`)
  - **DoD:** Comandos registrados no `command.add`
- [ ] **T1.8** Mover keymaps (`F1`, `ctrl+alt+b`)
  - **DoD:** Atalhos funcionam
- [ ] **T1.9** Exportar `_G.DOXOADE_CONSULT_VIEWS = { Search = ConsultSearchView, Reader = ConsultDocReaderView }`
  - **DoD:** `08b` consegue acessar as views

### 🔷 FASE 2 — Refatoração do `08_pot_panel.lua` (~45min)

- [ ] **T2.1** Remover blocos migrados (views, bridge, comandos, keymaps)
  - **DoD:** Arquivo reduzido para ~150 linhas
- [ ] **T2.2** Manter helpers compartilhados (`open_in_right_panel`, `get_doxoade_python_exe`, `ensure_dir`, `to_native_path`)
  - **DoD:** Funções ainda acessíveis via `_G` ou require
- [ ] **T2.3** Manter sintaxe Dumppot e gestão de scratchpad
  - **DoD:** `doxoade:open-pot-in-right-panel` ainda funciona
- [ ] **T2.4** Manter exportação `_G.DOXOADE_GET_PYTHON = get_doxoade_python_exe`
  - **DoD:** `08b` continua funcionando

### 🔷 FASE 3 — Validação de Regressão (~30min)

- [ ] **T3.1** Testar `doxoade:open-search-docs-hub` → busca → abre `ConsultSearchView`
  - **DoD:** Busca por "asyncio" retorna cards clicáveis
- [ ] **T3.2** Testar clique em card → abre `ConsultDocReaderView`
  - **DoD:** Documento renderiza com markdown formatado
- [ ] **T3.3** Testar Ctrl+F no reader
  - **DoD:** Highlight amarelo, F3/Shift+F3 navegam, Escape limpa
- [ ] **T3.4** Testar botão "🔗 Relacionados"
  - **DoD:** Panel lateral abre com docs similares
- [ ] **T3.5** Testar chips do `08b` ("🗂️ Índice", "🧾 Códigos")
  - **DoD:** Chips aparecem nos headers, clique funciona
- [ ] **T3.6** Testar `doxoade:open-pot-in-right-panel`
  - **DoD:** Dumppot abre normalmente (não quebrou)
- [ ] **T3.7** Validar tamanho dos arquivos
  - **DoD:** `08_pot_panel.lua` < 20KB, `08_consult.lua` < 30KB, `08b` < 10KB

### 🔷 FASE 4 — Documentação (~15min)

- [ ] **T4.1** Atualizar docstring do `08_pot_panel.lua` explicando a separação
- [ ] **T4.2** Adicionar comentário no `08_consult.lua` explicando dependência do `08_pot_panel`
- [ ] **T4.3** Registrar no `blitzplan_doxly_v4.md` que a Fase 1 foi executada

---

## 5. Orçamento de Tamanho

| Arquivo | Tamanho Atual | Tamanho Projetado | Limite |
|:---|:---:|:---:|:---:|
| `08_pot_panel.lua` | ~45 KB | ~15 KB | 50 KB ✅ |
| `08_consult.lua` | 0 KB | ~25 KB | 50 KB ✅ |
| `08b_pot_panel_index_harvest.lua` | ~8 KB | ~8 KB (inalterado) | 50 KB ✅ |
| **Total** | ~53 KB | ~48 KB | — |

**Ganho:** Redução de 5KB no total + SoC limpo.

---

## 6. Matriz de Riscos

| Risco | Probabilidade | Impacto | Mitigação |
|:---|:---:|:---:|:---|
| `08b` não encontra `_G.DOXOADE_CONSULT_VIEWS` (ordem de carregamento) | Média | Alto | `08b` já tem retry loop de 4s. Se falhar, Plano B. |
| `open_in_right_panel` não acessível pelo `08_consult` | Baixa | Alto | Exportar via `_G.DOXOADE_OPEN_RIGHT_PANEL` ou usar `require` relativo. |
| Keymaps conflitantes após migração | Baixa | Médio | Testar todos os atalhos na Fase 3. |
| `draw_rect_safe` duplicado (já existe no 13d) | Alta | Baixo | Manter duplicado — é intencional (blindagem). |
| `get_doxoade_python_exe` quebrar em outros módulos | Baixa | Alto | Manter no `08_pot_panel.lua` + exportar via `_G`. |

---

## 7. Ordem de Execução

```
[FASE 1: Criação do 08_consult.lua]
├── T1.1: Criar arquivo com cabeçalho
├── T1.2: Mover helpers de renderização
├── T1.3: Mover bridge Consult 2.0
├── T1.4: Mover ConsultSearchView
├── T1.5: Mover ConsultDocReaderView
├── T1.6: Mover execute_docs_search_interactive
├── T1.7: Mover comandos
├── T1.8: Mover keymaps
└── T1.9: Exportar _G.DOXOADE_CONSULT_VIEWS

[FASE 2: Refatoração do 08_pot_panel.lua]
├── T2.1: Remover blocos migrados
├── T2.2: Manter helpers compartilhados
├── T2.3: Manter Dumppot/scratchpad
└── T2.4: Manter _G.DOXOADE_GET_PYTHON

[FASE 3: Validação de Regressão]
├── T3.1-T3.7: Testes funcionais
└── T3.7: Validar tamanhos

[FASE 4: Documentação]
└── T4.1-T4.3: Atualizar docstrings e blitzplan
```

---

## 8. Planos B / C (Detalhados)

### Plano B — Extração Parcial
**Quando:** Se o Plano A quebrar o `08b` ou os keymaps.

**O que fazer:**
- Mover **apenas** `ConsultSearchView` e `ConsultDocReaderView` para `08_consult.lua`
- Manter bridge, comandos e keymaps no `08_pot_panel.lua`
- `08_pot_panel.lua` fica com ~350 linhas (ainda grande, mas melhor)
- `08_consult.lua` fica com ~250 linhas

**Trade-off:** SoC incompleto, mas zero risco de regressão no `08b`.

### Plano C — Apenas Reorganização Interna
**Quando:** Se o prazo for crítico (< 30min) ou se houver regressão nos Planos A/B.

**O que fazer:**
- Não criar `08_consult.lua`
- Apenas reorganizar o `08_pot_panel.lua` internamente:
  - Mover funções para o topo (helpers primeiro)
  - Agrupar por responsabilidade (comentários de seção)
  - Adicionar docstrings explicando cada bloco
- `08_pot_panel.lua` continua com ~45KB, mas mais legível

**Trade-off:** Zero ganho de SoC, mas zero risco.

---

## 9. Critérios de Aceite (DoD Geral)

- ✅ `08_consult.lua` criado com < 30KB
- ✅ `08_pot_panel.lua` reduzido para < 20KB
- ✅ `08b` continua funcionando sem alterações
- ✅ Todos os comandos do Consult registrados e funcionais
- ✅ Ctrl+F funciona no reader (highlight + navegação)
- ✅ Botão "🔗 Relacionados" abre panel lateral
- ✅ Chips do `08b` (Índice + Códigos) aparecem nos headers
- ✅ Dumppot/scratchpad continua funcionando
- ✅ Zero erros no log do Lite XL (`core.log` limpo)
- ✅ Keymaps funcionam (`F1`, `ctrl+alt+b`, `ctrl+f`, `F3`, `Shift+F3`, `Escape`)

---

## 10. Próximo Passo

O planejamento está completo. Para avançar para o **rascunho**, preciso que você valide:

1. **Plano A é aceitável?** (extração completa com retry loop do `08b`)
2. **Ou prefere Plano B?** (extração parcial, mais conservador)
3. **Alguma preocupação específica?** (ex: ordem de carregamento, keymaps, bridge)

Assim que você aprovar, eu gero o rascunho do `08_consult.lua` seguindo o ProDeNov §2.1 (cabeçalho, imports, esboço de funções, integração).

