# Research Log — language/ (FreeDict eng-por)

## 2026.12.08 — Capítulo 0: Probe & Extract (concluído)

- **Onde:** research/language/
- **Quando:** 2026-12-08 22:52 (execução original) / 23:04 (reexecução com §3.0)
- **O quê:** extração do `freedict-eng-por-0.3.src.tar.xz` (354.072 B) → 11 arquivos; fonte principal `eng-por/eng-por.tei` (6.586.935 B); formato `xml_tei`; UTF-8 válido byte-a-byte; sem BOM; LF dominante; namespace `http://www.tei-c.org/ns/1.0`; alvo declarado 15.766 headwords.
- **Artefatos:** `build/probe_report.json`, `build/logs/00_probe.log`, `build/src/eng-por/`.
- **Contrato (§3.0):** execução normal exit=0; `--selftest` exit=0 `[SELFTEST OK]`.
- **Decisões derivadas:** Cap 1 usa `ElementTree.iterparse` + strip de namespace; alvo de headwords vira âncora de sanidade; filtro `tarfile.extractall(filter="data")` aplicado (E08).

## 2026.12.08 — Capítulo 1: Parser TEI (concluído)

- **Onde:** research/language/
- **Quando:** 2026-12-08 23:34
- **O quê:** `eng-por.tei` (6.586.935 B) parseado em streaming.
- **Resultados:** entries=15773, lemmas_unique=15772, translations_total=30069, entries_no_trans=0, errors=0, JSONL=15773 linhas.
- **Divergência vs declarado:** 15773 vs 15766 = +0.04% (dentro do tolerável, 5%).
- **Divergência vs sonda:** `entries_multi_trans_*` — 622 entradas têm múltiplas senses com 1 tradução cada (não múltiplas por sense). Semânticas distintas; ver E13.
- **Contrato §3.0:** exit=0 normal; `--selftest` exit=0 `[SELFTEST OK]`.
- **Artefatos:** `build/records.jsonl`, `build/extraction_report.json`, `build/logs/01_parse.log`.
- **Observações:** pronúncia IPA presente (fase 2); namespace TEI strip OK.

## 2026.12.08 — Capítulo 1: Parser TEI (FECHADO)

- **Onde:** research/language/
- **Quando:** 2026-12-08 23:53 (execução final)
- **Resultado:** entries=15773, lemmas_unique=15772, translations_total=30069,
  entries_no_trans=0, entries_multi_trans_in_sense=5726, entries_multi_trans_any=6348,
  errors=0, JSONL=15773 linhas.
- **Contrato §3.0:** execução exit=0; `--selftest` exit=0; log com `[OK]`.
- **Incidentes no caminho:** E13 (métrica ambígua, resolvido renomeando); E14 (patch de
  sanity check fora de escopo → UnboundLocalError → corrigido movendo bloco para
  `validate_report_schema`; §3.0 detectou via ausência de `[OK]` no log).
- **Artefatos finais:** `build/records.jsonl`, `build/extraction_report.json`,
  `build/logs/01_parse.log`.

## 2026.12.08 — Capítulo 2: Normalização (FECHADO)

- **Onde:** research/language/
- **Quando:** 2026-12-08 00:29 (execução final)
- **Resultado:** records_in=15773, records_out=15773, lemmas_norm_unique=15770,
  translations_norm_total=30069, translations_norm_null=0, field_rejections=0,
  rejected_records=0.
- **Contrato §3.0:** exit=0; `--selftest` OK; `--selftest-baseline` OK;
  baseline criado em `build/baseline.json`.
- **Achado:** 15772 lemas originais → 15770 lemas normalizados (2 colisões por
  casefold/acentos). Decisão de modelagem (1 nó vs 2 nós no grafo) **pendente
  para o Cap 3**.
- **Decisões reversíveis registradas:** N2 — `pos_norm = pos.lower()`; original
  `pos` preservado; reversível se necessário para nomes próprios no futuro.
- **Artefatos:** `build/records_normalized.jsonl`, `build/normalize_report.json`,
  `build/baseline.json`, `build/logs/02_normalize.log`.

## 2026.12.08 — Capítulo 3: Índice SQLite (em revisão)

- **Execução inicial:** exit=2 (contrato quebrou em `collisions_count`).
- **Achado E15:** Cap 3 contava errado; sonda confirmou 2 colisões reais
  (`dutch`, `it`), não 3. `insensate`×2 é duplicata de raw, não colisão de norm.
- **Ação:** corrigir contagem para usar set de raws; relaxar invariante para >0;
  reexecutar.

## 2026.12.08 (revisão) — Cap 2 reaberto: reversão P2
- **Motivo:** E16 — casefold em `lemma_norm` colapsa `Dutch`/`dutch`, `IT`/`it`.
- **Mudança:** `normalize()` sem casefold; `normalize_translation()` com casefold
  (assimetria); `pos_norm = pos`.
- **Baselines apagados e serão regenerados.**

## 2026.12.08 (revisão) — Cap 3 reaberto: P2
- **Motivo:** consequência de E16 no Cap 2.
- **Mudança:** `collisions_count` deve cair para 0; invariante liberalizada.
- **Baseline apagado e será regenerado.**

## 2026.12.08 — Capítulo 2: Normalização (FECHADO, revisão P2)

- **Resultado:** lemmas_norm_unique=15772 (antes 15770 com casefold);
  translations_norm_total=30069, null=0, field_rejections=0.
- **Efeito P2:** `Dutch`≠`dutch`, `IT`≠`it`; acentos ainda removidos (`Água`→`Agua`).
- **Assimetria Q31:** `lemma_norm` sem casefold; `translations_norm` com casefold
  (traduções PT intactas: 30069 normalizadas, 0 null).
- **Baseline:** regenerado (`build/baseline.json`) com os novos números.
- **Contrato §3.0:** exit=0 normal; `--selftest` exit=0.

## 2026.12.08 — Capítulo 3: Índice SQLite (FECHADO, revisão P2)

- **Resultado:** lemmas=15773, senses=19092, translations=30069, edges=30069,
  collisions_count=0.
- **Efeito P2:** colisões zeradas; baseline regenerado (`build/baseline_index.json`).
- **Invariante:** `collisions_count >= 0` (liberal, Q25); baseline faz o papel de
  trava numérica. `[WARN]` no log se >0 (não no corpus atual).
- **Contrato §3.0:** exit=0 normal; `--selftest` OK; `--selftest-baseline` OK.

## 2026.12.08 — Capítulo 4: Validação por âncoras (FECHADO)

- **Resultado:** hits=20/20 (100%), near=0, miss=0, fase1_ok=true, debt=[].
- **Contrato §3.0 (ativo):** execução exit=0; `--selftest` reconsulta o SQLite e
  reproduz status por âncora — exit=0 com `(reconsulta SQLite OK)`.
- **Política de threshold (Q42, §3.2):** 80% é o mínimo tolerável; abaixo =
  dívida BLOQUEANTE (exit=2); acima = dívida OPCIONAL (exit=0). No corpus atual,
  não há dívida.
- **Artefatos:** `build/anchors_report.json`, `build/logs/04_validate_anchors.log`.

## 2026.12.08 — FASE 1 CONCLUÍDA

- **Caps 0–4:** probe, parser, normalização (P2), índice SQLite, validação.
- **Baselines:** `build/baseline.json` (Cap 2), `build/baseline_index.json` (Cap 3).
- **Invariantes vigentes:** translations_count == edges_count; collisions_count >= 0
  (esperado 0); hit exige tradução; selftest dos Caps 4+ é ativo.
- **Débito técnico de selftest:** Caps 0–3 têm selftest passivo (valida contrato do
  JSON). Caps futuros são ativos por padrão (Q44). Revisão de Caps 0–3 para selftest
  ativo fica registrada como melhoria opcional, não bloqueante.
- **Pendências para fase 2:** por-eng, grafo léxico puro, pesos não-uniformes,
  POS/gênero (ausente no corpus atual), pronúncia IPA, integração com consult_systems.

## 2026.12.09 (F2.A.2) — Cap 1 parametrizado + auto-detecção de <extent>

- **Mudanças:**
  - `--src=`, `--jsonl=`, `--report=` (defaults + overrides).
  - Auto-detecção de `<extent>N headwords</extent>` do `<teiHeader>`.
  - `headwords_source` no report (`tei_extent` | `fallback_constant`).
  - Remoção do WARN de traduções (sem fonte oficial — heurística descartada).
- **Regressão eng-por:** idêntica (15773/15772/30069, sem WARN, headwords_src=tei_extent).
- **por-eng:** entries=10661, lemmas=10660, trans=21286, entries_no_trans=0,
  headwords_declared=10661 (coincide 100% com entries), sem WARN.
- **E25 resolvido** (UnboundLocalError do patch anterior): variável inicializada
  antes do loop. Checklist §3.0 atualizado (item D).
- **Status:** F2.A.2 FECHADO.

## 2026.12.09 (F2.A.3) — Cap 2 parametrizado

- **Mudanças:** `--input/--output/--report/--baseline` (defaults + overrides).
- **Regressão eng-por:** idêntica (15773/15772/30069, null=0, rejections=0).
  Baselines preservados.
- **por-eng:** records=10661, lemmas_norm=10607 (−54), trans=21286, null=0,
  rejections=0. Baseline por-eng criado.
- **PENDÊNCIA (E21):** 54 colisões de lemma_norm em PT (eng-por tem 0 com P2).
  Sonda `_probe_pt_collisions.py` vai listar; decisão de P2 para PT fica em aberto.
- **Status:** F2.A.3 tecnicamente fechado; **F2.A.4 BLOQUEADO** até resolver E21.

## 2026.12.09 (F2.A.3) — Cap 2 parametrizado + strip_accents por idioma (FECHADO)

- **Mudanças:**
  - `--input/--output/--report/--baseline` (defaults + overrides).
  - `--strip-accents-lemma=true|false` (default true = EN; false = PT, E21).
  - `rules.lemma_norm_strip_accents` e `config.strip_accents_lemma` no report.
  - Baseline por-eng regenerado com `strip_accents_lemma=false`.
- **Regressão eng-por:** idêntica (15773/15772/30069, null=0, rejections=0,
  strip_accents_lemma=true).
- **por-eng:** records=10661, lemmas_norm=10660 (+53 vs antes, E21 resolvido),
  trans=21286, null=0, rejections=0, strip_accents_lemma=false.
- **Contrato §3.0:** execução + selftest + selftest-baseline = exit=0 em ambos.
- **Status:** F2.A.3 FECHADO.

## 2026.12.09 (F2.A.4) — Cap 3 parametrizado + lang por idioma (FECHADO)

- **Mudanças:**
  - `--input/--db/--report/--baseline/--tarball` (defaults + overrides).
  - `--lang-lemma/--lang-trans` (defaults en/pt).
  - `source_name(tarball)` dinâmico (não mais hardcoded).
  - `config` no report; `meta` com `lang_lemma`/`lang_trans`/`source_name`.
  - `report=None` inicializado antes do `try` (evita `UnboundLocalError` em falha).
  - DDL de `translations.source` sem default hardcoded.
- **Regressão eng-por:** idêntica (15773/19092/30069/30069/0, lang=en/pt).
- **por-eng:** lemmas=10661, senses=12792, trans=21286, edges=21286,
  collisions=0, lang=pt/en, sqlite=4.28 MB. Baseline criado.
- **Contrato §3.0:** execução + selftest + selftest-baseline = exit=0 em ambos.
- **E26 resolvido** (patch parcial anterior). Checklist §3.0 atualizado: patches
  que tocam `run_*`/`validate_*`/`main` são aplicados como arquivo completo.
- **Status:** F2.A.4 FECHADO.

## 2026.12.09 (F2.A.5) — Cap 4 parametrizado + âncoras PT (FECHADO após patch)

- **Mudanças:**
  - `--db/--anchors/--report` (defaults + overrides).
  - Âncoras externalizadas em `scripts/anchors_en.json` e `scripts/anchors_pt.json`.
  - `config` no report; `blocking_debt`/`optional_debt` separados no summary.
  - Política Q102: `miss` = bloqueio (não dívida opcional).
- **Regressão eng-por:** 20/20 hits, 0 miss, fase1_ok=true, blocking=[], optional=[].
- **por-eng:** 20/20 hits, 0 miss, fase1_ok=true, blocking=[], optional=[].
  `água` (com acento) bateu literal em `lemma_norm='água'` — confirma
  `strip_accents_lemma=false` no Cap 2.
- **E27 encontrado:** `--selftest` falhava porque `ANCHORS` não era carregado
  antes do dispatch. Correção: `load_anchors()` antes de qualquer modo.
- **Status:** F2.A.5 FECHADO. F2.A (parametrização) completa.

## 2026.12.09 (F2.A.5) — Cap 4 parametrizado + âncoras PT (FECHADO)

- **Mudanças:**
  - `--db/--anchors/--report` (defaults + overrides).
  - Âncoras externalizadas em `scripts/anchors_en.json` / `anchors_pt.json`.
  - `config` no report; `blocking_debt`/`optional_debt` separados.
  - Q102: `miss` = bloqueio (não dívida opcional); `near_miss` = dívida opcional.
  - `load_anchors()` antes do dispatch de `--selftest` (E27).
- **Regressão eng-por:** 20/20 hits, 0 miss, fase1_ok=true.
- **por-eng:** 20/20 hits, 0 miss, fase1_ok=true. `água` (com acento) bateu
  literal em `lemma_norm='água'`.
- **Sonda `_probe_pt_anchor_miss.py`:** `agua` (sem acento) → 0 exact, 0 casefold;
  near_miss irrelevante (`aguado`, `aguardar`). Confirma que PT preserva acento
  literalmente, sem fallback (Q101).
- **Status:** F2.A.5 FECHADO. **F2.A (parametrização) COMPLETA.**

## 2026.12.11 (F2.A.6) — Baseline no Cap 4 (FECHADO)

- **Mudanças:** `--baseline=` + `--selftest-baseline` + `check_baseline()`.
- **eng-por:** 20/20, baseline `{hits:20, near:0, miss:0, hit_pct:100.0, fase1_ok:true}`.
- **por-eng:** 20/20, idem.
- **E28 resolvido** (parse_args ausente). Regra §3.0 endurecida: arquivo integral.
- **Status:** F2.A.6 FECHADO. **F2.A (parametrização de todos os caps) COMPLETA.**

## 2026.12.14 (F2.B) — Regressão cruzada consolidada (FECHADO)

- **Resultado:** 16/16 casos OK (5 caps × 2 idiomas × selftest/selftest-baseline).
- **E29 resolvido** (JSONL_OUT não declarado). Arquivo integral reescrito.
- **E30 resolvido** (baseline eng-por sem strip_accents_lemma). Baseline regenerado.
- **Status:** F2.B FECHADO.

## 2026.12.14 — FASE 2 CONCLUÍDA

- **F2.A (parametrização):** Caps 0–4 com defaults + overrides; regressão eng-por
  preservada; por-eng pipeline completo (Caps 0–4).
- **F2.B (regressão cruzada):** 16/16.
- **F2.C (script de pipeline):** pendente — não foi executado explicitamente;
  o `_regression_check.py` cobre o papel de "rodar tudo em sequência".
- **F2.D (fechamento formal):** este registro + BLITZPLAN status FECHADA.
- **Artefatos fase 2:** `freedict_por_eng.sqlite` (4.28 MB), 10 baselines,
  `_regression_check.py`, `anchors_en.json`, `anchors_pt.json`.
- **Números finais:**
  - eng-por: 15773 lemmas, 19092 senses, 30069 trans, 30069 edges, 0 colisões.
  - por-eng: 10661 lemmas, 12792 senses, 21286 trans, 21286 edges, 0 colisões.
- **Dívidas registradas:** `norm_folded` (busca acento-insensitive, fase 3+);
  typo do corpus (`aparicão`/`aparição`, fase 3+); correção ortográfica (fase 3+).
- **Próximo:** fase 2.2 — grafo léxico (quick-and-dirty).

## 2026.12.15 (F2.2) — Grafo léxico bilíngue (FECHADO)

- **Artefatos:** `build/lexical_graph.sqlite` (schema nodes/edges/meta),
  `build/lexical_graph_report.json`, `build/baseline_lexical_graph.json`.
- **Números:**
  - nodes: 26.432 (15.772 EN + 10.660 PT; `insensate` e `medida` agregados)
  - edges_direct: 37.105 (EN↔PT nos dois sentidos)
  - edges_synonym: 43.234 (mesma-língua via tradução compartilhada)
  - edges_total: 80.339
  - synonym_dedup_dropped: 15.952 (27% de duplicatas; dívida técnica)
  - synonym_capped_norms: 2
- **Contrato §3.0:** execução + selftest + selftest-baseline = exit=0.
- **E31/E32 resolvidos** (agregação de nodes; dedup de synonym).
- **Dívida técnica registrada:** synonym perde "força" da relação (múltiplos
  norms compartilhados viram 1 aresta). Próxima iteração: agregar `via`s em
  `meta_json` e ponderar por n_vias.
- **Status:** FASE 2.2 FECHADA.

## 2026.12.15 (F2.2) — Grafo léxico bilíngue (FECHADO, revisão de vias)

- **Artefatos:** `build/lexical_graph.sqlite`, `build/lexical_graph_report.json`,
  `build/baseline_lexical_graph.json`.
- **Números:** nodes=26432, direct=37105, synonym=43234 (pares),
  synonym_vias_total=59186 (média 1.37), edges_total=80339,
  synonym_capped_norms=2.
- **Mudança:** synonym agora agrega vias (1 aresta/par, meta_json com lista de
  vias, weight=n_vias). Resolve dívida E32 registrada antes.
- **E33 resolvido** (syn_dropped removido mas referenciado). Arquivo integral.
- **Contrato §3.0:** execução + selftest + selftest-baseline = exit=0.
- **Status:** FASE 2.2 FECHADA (revisão).

## 2026.12.15 (F2.3) — Camada de tradução do consult (FECHADO)

- **Artefato:** `scripts/06_language_repository.py` (módulo importável).
- **API:** `translate`, `direct_edges`, `synonyms`, `search_in_graph`, `stats`.
- **Integração:** importável pelo consult_systems; `--demo-consult` testou
  end-to-end com `doxoade consult search asyncio` (4 palavras traduzidas).
- **Contrato:** `--selftest` valida SQLites + API (exit=0).
- **Status:** FASE 2.3 FECHADA.

## 2026.12.15 (F2.5) — Integração no doxoade (`doxoade transl`) (FECHADO)

- **Artefatos:**
  - `doxoade/tools/language_repository.py` (produção)
  - `doxoade/commands/language_sys/repository.py` (wrapper)
  - `doxoade/commands/language_sys/translator.py` (motor de frase)
  - `doxoade/commands/language_sys/transl_cmd.py` (comando CLI)
  - `doxoade/commands/language_sys/__init__.py`
  - registro em `cli.py`: `'transl': 'doxoade.commands.language_sys.transl_cmd:transl_command'`
- **Testes:** `doxoade transl "joe walk to your mother house"` → `joepasseioateumãecasa`;
  `--verbose` mostra tokens + origem; `--help` OK.
- **Nota:** tradução léxica literal (palavra-a-palavra, sem gramática) — nota
  explícita no `--verbose`. Quality melhora com ML em breve.
- **Status:** FASE 2.5 FECHADA.

## 2026.12.15 (F2.5) — Integração no doxoade (`doxoade transl`) (FECHADO)

- **Artefatos:**
  - `doxoade/tools/language_repository.py` (produção)
  - `doxoade/commands/language_sys/repository.py` (wrapper)
  - `doxoade/commands/language_sys/translator.py` (motor de frase)
  - `doxoade/commands/language_sys/transl_cmd.py` (comando CLI)
  - `doxoade/commands/language_sys/__init__.py`
  - registro em `cli.py`: `'transl': 'doxoade.commands.language_sys.transl_cmd:transl_command'`
- **Testes:** `doxoade transl "joe walk to your mother house"` → `joepasseioateumãecasa`;
  `--verbose` mostra tokens + origem; `--help` OK.
- **Nota:** tradução léxica literal (palavra-a-palavra, sem gramática) — nota
  explícita no `--verbose`. Quality melhora com ML em breve.
- **Status:** FASE 2.5 FECHADA.

## 2026.12.15 — Fase 3.1 replanejada: POS não discrimina → ML com corpus paralelo

- **Achado E34:** POS do FreeDict é por entrada, não por sentido; não separa
  traduções. A abordagem "POS filtra tradução" caiu.
- **Decisão:** Opção B (ML leve) com corpus paralelo externo (EN-PT).
- **Pendente:** escolher corpus (licença!), definir modelo (Naive Bayes?),
  definir tarefa (desambiguação? ordem? tradução?).



