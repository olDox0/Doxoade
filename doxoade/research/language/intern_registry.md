## 2026.12.14 — E29 — JSONL_OUT não declarado no topo do Cap 2
- **Contexto:** F2.B (regressão cruzada). Cap 2 falhava em `--selftest`.
- **Descrição:** `JSONL_OUT` usado em `run_selftest` e `run_normalize`, mas não
  declarado como global no topo (só `JSONL_IN`). No eng-por sem `--output`,
  `resolve_paths` não atribuía, e `NameError` explodia.
- **Evidência:** NameError em `02_normalize.py:453` (run_selftest).
- **Resolução:** arquivo integral reescrito com `JSONL_OUT = DEFAULT_JSONL_OUT`
  no topo. Checklist §3.0 verificado (todas as 5 globais declaradas).
- **Lição (5ª ocorrência do mesmo padrão):** E14/E25/E26/E28/E29. A regra
  "arquivo integral" não é suficiente se o checklist mental não é aplicado.
  **Ação:** adicionar ao checklist §3.0 um item explícito:
  "listar as globais que cada função usa e verificar que estão no topo".
- **Status:** RESOLVIDO (pendente validação).

## 2026.12.14 — E30 — Baseline eng-por desatualizado (sem strip_accents_lemma)
- **Contexto:** F2.B (regressão cruzada). `cap2 eng-por selftest-baseline` falhou.
- **Descrição:** `baseline.json` eng-por foi criado em 09/12 (antes do patch P2
  que adicionou `strip_accents_lemma`). `check_baseline` compara o campo do
  baseline (`None`) com o report atual (`True`) → mismatch.
- **Evidência:** `[SELFTEST FAIL] baseline mismatch strip_accents_lemma: True != None`.
- **Resolução:** apagar `build/baseline.json` e reexecutar `02_normalize.py`
  eng-por → baseline recriado com `strip_accents_lemma=true`. Baseline por-eng
  (criado depois) já estava consistente.
- **Lição:** mudança de schema no baseline exige regeneração dos baselines
  existentes. Adicionar ao checklist §3.0: "campo novo no baseline → regenerar
  todos os baselines existentes".
- **Status:** RESOLVIDO (pendente validação).

## 2026.12.14 — E29 (FECHADO) — JSONL_OUT não declarado
- **Resolução:** arquivo integral com JSONL_OUT no topo. `--selftest OK` em ambos.
- **Status:** RESOLVIDO.

## 2026.12.14 — E30 (FECHADO) — Baseline eng-por desatualizado
- **Resolução:** `baseline.json` regenerado com `strip_accents_lemma=true`.
  `_regression_check.py` → 16/16.
- **Status:** RESOLVIDO.

## 2026.12.14 — E31 — UNIQUE em (lemma_norm, lang) quebrou com duplicatas
- **Contexto:** primeira execução do grafo léxico (fase 2.2).
- **Descrição:** DDL tinha `UNIQUE (lemma_norm, lang)` inline, mas o corpus tem
  `insensate` × 2 no eng-por (mesmo `lemma_norm`, entries distintos). O Cap 3
  preservou ambos (M1: 1 linha por entry). O grafo, ao tentar inserir 2 nós com
  mesma chave, quebrou.
- **Evidência:** `sqlite3.IntegrityError: UNIQUE constraint failed: nodes.lemma_norm, nodes.lang`
  na escrita dos nós. Antes disso, já tinha lido 15773 EN + 10661 PT, gerado
  37105 direct e 59186 synonym.
- **Resolução:** agregar entries por `(lemma_norm, lang)` antes de criar nós
  (1 nó por norm×lang). `nodes_total` ≈ 26432 (2 a menos que entries).
  `en_dups_aggregated`/`pt_dups_aggregated` registram os agregados no report.
- **Lição:** `lemmas` do Cap 3 tem 1 linha por entry; o grafo é sobre **lemas
  (conceitos)**, não sobre entries. Agregar por norm×lang é a decisão correta
  para a camada de grafo.
- **Status:** RESOLVIDO (pendente validação).

## 2026.12.14 — E32 — UNIQUE em (src, dst, type) quebrou com synonym duplicada
- **Contexto:** segunda execução do grafo léxico (fase 2.2), após correção E31
  (agregação de nodes). O grafo leu tudo, gerou 37105 direct e 59186 synonym,
  e quebrou na inserção de edges.
- **Descrição:** o mesmo par (src, dst) com `type='synonym'` foi gerado 2+ vezes,
  provavelmente por dois norms diferentes que mapeiam para o mesmo par de nós.
  O `UNIQUE (src_id, dst_id, type)` recusou.
- **Evidência:** `sqlite3.IntegrityError: UNIQUE constraint failed: edges.src_id,
  edges.dst_id, edges.type` (linha 321).
- **Resolução:** dedup de synonym por `(src, dst)` antes da inserção;
  `synonym_dedup_dropped` registrado no report; `[INFO]` no log.
- **Lição:** quando uma aresta pode ser gerada por múltiplos caminhos (dois norms
  → mesmo par), dedup é obrigatório antes do INSERT com UNIQUE. Já era o caso
  de `direct`, não de `synonym`.
- **Status:** RESOLVIDO (pendente validação).

## 2026.12.15 — E31 (FECHADO) — UNIQUE nodes quebrou com duplicatas
- **Resolução:** agregação por (lemma_norm, lang). `nodes_total=26432`
  (`insensate` EN, `medida` PT agregados).
- **Status:** RESOLVIDO.

## 2026.12.15 — E32 (FECHADO) — UNIQUE edges quebrou com synonym duplicada
- **Resolução:** dedup por (src, dst). `synonym_dedup_dropped=15952` (27%).
- **Status:** RESOLVIDO.

## 2026.12.15 — DÍVIDA — Synonym perde "força" da relação
- **Contexto:** dedup E32 removeu 15.952 duplicatas.
- **Descrição:** dois lemas que compartilham N>1 traduções geram N caminhos,
  mas só 1 aresta (primeiro `via`). A "confiança" da relação (quantos caminhos
  compartilhados) se perde.
- **Proposta (fase 2.3+):** agregar `via`s em `meta_json` (lista de norms
  compartilhados) e `weight = n_vias / n_parceiros`. Modelo mais rico para
  inferência.
- **Status:** registrado; não bloqueia.

## 2026.12.15 — E33 — syn_dropped removido mas referenciado no log do Cap 5
- **Contexto:** patch do Cap 5 para agregar vias (E32). O dedup foi removido do
  corpo, mas a variável `syn_dropped` continuou no log e no schema.
- **Descrição:** `NameError: syn_dropped` na linha do log; `--selftest` falhou
  em `missing key: synonym_dedup_dropped`.
- **Evidência:** crash no build; selftest exit=2 nos dois modos.
- **Resolução:** arquivo integral reescrito. Log usa `vias_total`;
  schema exige `synonym_vias_total`/`synonym_vias_avg`; `check_baseline` inclui
  `synonym_vias_total`; baseline regenerado.
- **Lição (7ª ocorrência do padrão):** ao remover um conceito (dedup), remover
  TODAS as referências: corpo, log, schema, baseline. Checklist §3.0 ganha:
  "conceito removido? grep no arquivo inteiro por referências".
- **Status:** RESOLVIDO (pendente validação).

## 2026.12.15 — E33 (FECHADO) — syn_dropped removido mas referenciado
- **Resolução:** arquivo integral do 05. Log usa vias_total; schema exige
  synonym_vias_total/avg; baseline inclui vias_total.
- **Status:** RESOLVIDO.

## 2026.12.15 (F2.4) — Inferência sobre o grafo (FECHADO)
- **Artefato:** scripts/07_inference.py
- **API:** synonyms_strong, translate_with_inference (OOV), semantic_field, stats.
- **Validado:** selftest OK com house.
- **Status:** FASE 2.4 FECHADA.

## 2026.12.15 (F2.4) — Inferência sobre o grafo (FECHADO)
- **Artefato:** scripts/07_inference.py
- **API:** synonyms_strong, translate_with_inference, semantic_field, stats.
- **Contrato:** --selftest OK (house: direct com 2 traduções, semantic_field
  com ['casa','vivenda'] e back_en=['home','house']).
- **Status:** FASE 2.4 FECHADA.

## 2026.12.15 — DÍVIDA — Duas cópias do language_repository
- **Contexto:** `research/language/scripts/06_language_repository.py` e
  `doxoade/tools/language_repository.py` coexistem.
- **Descrição:** a versão de pesquisa e a de produção são independentes.
  Mudanças em uma não refletem na outra.
- **Proposta:** consolidar (research importa de tools, ou remove a cópia de
  research). Fase 3+.
- **Status:** registrado.

## 2026.12.15 — DÍVIDA — Duas cópias do language_repository
- **Contexto:** `research/language/scripts/06_language_repository.py` e
  `doxoade/tools/language_repository.py` coexistem.
- **Descrição:** a versão de pesquisa e a de produção são independentes.
  Mudanças em uma não refletem na outra.
- **Proposta:** consolidar (research importa de tools, ou remove a cópia de
  research). Fase 3+.
- **Status:** registrado.

## 2026.12.15 — E34 — POS do FreeDict não discrimina traduções
- **Contexto:** fase 3.1 (desambiguação por POS). Sonda `_probe_pos_disambig.py`.
- **Descrição:** o `pos_norm` do FreeDict eng-por é escasso (47.3% dos lemas),
  é **por entrada** (não por sentido), e **não separa traduções**:
  - Nenhum lema tem >1 POS (`lemas com >1 POS: 0`).
  - `walk` (pos='s') tem traduções de substantivo E verbo misturadas
    (`['passeio', 'andar', 'caminhar', 'marchar']`).
  - `love` (pos='s') idem (`['amor', 'afeição', 'amar', 'gostar muito', ...]`).
  - Cobertura em frases reais: 1/6, 1/6, 2/7 tokens com pos.
  - Palavras de contexto (`the`, `to`, `of`, `in`, `on`) têm `pos=None` ou vazio.
- **Consequência:** a hipótese "filtrar tradução por `pos_norm`" **não funciona**.
  O POS do dicionário não ajuda a escolher tradução.
- **Decisão (Q202):** ir para **Opção B — ML leve** com corpus paralelo externo.
  O POS tagger leve + heurística de forma (Opção A) foi descartado.
- **Status:** registrado; replanejamento da fase 3.1 em curso.

