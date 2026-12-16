# Intern Registry — language/

## 2026.12.08 — E08 — DeprecationWarning tarfile.extractall (Python 3.14)
- **Contexto:** Cap 0, extração do tarball.
- **Descrição:** Python 3.14 mudará o comportamento default de `extractall`. Aviso observado em 22:52.
- **Resolução:** `filter="data"` aplicado com fallback `TypeError` para Python < 3.12.
- **Evidência:** log 23:04 sem warning; exit=0.

## 2026.12.08 — E09 — Mojibake no console Windows ao exibir log UTF-8
- **Contexto:** `type build\logs\00_probe.log` em cmd mostrou `Cap├¡tulo`.
- **Descrição:** log está correto em disco (UTF-8); console lê como cp850/cp1252.
- **Resolução:** `safe_print()` reencoda para `sys.stdout.encoding` com `errors="replace"`.
- **Observação:** `type` no cmd ainda pode exibir errado arquivos UTF-8. Workaround documentado: `chcp 65001` antes de `type`, ou usar editor/`Get-Content -Encoding UTF8` no PowerShell. Não é bug do script.

## 2026.12.08 — E11 — Layout duplicado do tarball FreeDict
- **Contexto:** Cap 0 extraiu para `build/src/eng-por/`; o tarball já contém `eng-por/` internamente.
- **Descrição:** caminho real ficou `build/src/eng-por/eng-por/eng-por.tei`.
- **Resolução:** Cap 1 usa `find_tei()` recursivo em `build/src/`, não caminho fixo. Cap 0 não é alterado (o layout é fiel ao tarball).
- **Evidência:** probe_tei log confirmou `build\src\eng-por\eng-por\eng-por.tei`.

## 2026.12.08 — E12 — Pronúncia IPA presente no TEI
- **Contexto:** Sonda Cap 1.
- **Descrição:** `<form><pron>` existe (ex.: `əfjuː`). Não está no escopo fase 1.
- **Resolução:** Cap 1 ignora, mas registra em `extraction_report.observations`.
- **Futuro:** fase 2 pode adicionar `pron` a `lemmas` ou tabela própria.

## 2026.12.08 — E13 — Ambiguidade da métrica "entradas com múltiplas traduções"
- **Contexto:** Cap 1 reportou 5726; sonda preliminar havia reportado 6348. Divergência 9.8%.
- **Descrição:** sonda contava ">1 quote no total (somando todas as senses)"; Cap 1 conta ">1 quote em uma mesma sense". Semânticas diferentes, ambas válidas.
- **Evidência:** sonda `_probe_multi_trans.py` — `multi_any=6348`, `multi_in_sense=5726`, `only_multi_sense=622` (bate exatamente).
- **Resolução:** renomear campo para `entries_multi_trans_in_sense`; adicionar `entries_multi_trans_any`. Parser inalterado.

## 2026.12.08 — E14 — Patch de sanity check fora de escopo (UnboundLocalError)
- **Contexto:** patch do Cap 1 para E13.
- **Descrição:** bloco `if "entries_multi_trans_in_sense" in report...` foi inserido em `run_parse` antes de `report` existir e fora de `validate_report_schema`. `UnboundLocalError` em `run_parse:253`.
- **Evidência:** FATAL_CRASH_DUMP.txt, exit=1, `--selftest` reportou `log missing [OK] marker` (coerente).
- **Resolução:** mover o bloco para `validate_report_schema`, antes do `return fails`.
- **Lição:** §3.0 funcionou — o `check_log` detectou que a execução "completou" mas não emitiu `[OK]`. Sem isso, o relatório antigo (com chave `entries_multiple_trans`) passaria batido.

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

- **Status:** resolvido em 2026-12-08 23:53. Bloco movido para `validate_report_schema`.
  Parser inalterado; 5726/6348 confirmados no relatório.

## 2026.12.08 — N2 — pos lowercase (decisão reversível)
- **Contexto:** Cap 2 normalização.
- **Descrição:** `pos_norm = pos.lower()`. Original `pos` preservado no registro.
- **Risco futuro:** nomes próprios e POS case-sensitive serão afetados; decisão
  reversível sem perda (original preservado).
- **Ação no Cap 3:** coluna `lemmas.pos` do SQL guardará `pos_norm`; `pos` original
  fica em `meta_json` (ou coluna `pos_raw`).

## 2026.12.08 — PENDENTE Cap 3 — Colisão de lemma_norm (15772 → 15770)
- **Contexto:** Cap 2 detectou 2 colisões por casefold/acentos.
- **Descrição:** dois `<entry>` distintos colapsam no mesmo `lemma_norm`.
- **Decisão pendente (Cap 3):**
  - (a) 1 nó de grafo por `lemma_norm`, agregando sentidos — mais compacto, perde
    distinção original.
  - (b) N nós (1 por `entry`), com `lemma_norm` igual e `lemma_raw` distinto —
    preserva o original, grafo pode ter arestas entre eles.
- **Sugestão preliminar:** (b) + índice em `lemma_norm` para busca. Mas decidir
  com dados do Cap 3 na mão.

## 2026.12.08 — E15 — Inferência errada de colisões no Cap 2
- **Contexto:** Cap 3 contou collisions_count=3; Cap 2 parecia sugerir 2
  (15772 lemmas_unique − 15770 lemmas_norm_unique).
- **Descrição:** `lemma_raw` não é único (15773 entries → 15772 raw, 1 duplicata).
  A conta `lemmas_unique − lemmas_norm_unique` não mede colisões de norm quando
  há duplicata de raw. A medida correta é contar `lemma_norm` com >1 `lemma_raw`
  distinto — que é o que o Cap 3 faz.
- **Resolução:** corrigir invariante do Cap 3 para `== 3`; documentar que a
  inferência do Cap 2 era heurística, não medida.
- **Lição:** invariantes numéricas devem ser medidas diretamente, não inferidas
  de outras métricas.

## 2026.12.08 — E15 — Collisions_count contado errado no Cap 3
- **Contexto:** Cap 3 reportou collisions_count=3; sonda `_probe_collisions.py` mediu 2.
- **Descrição:** Cap 3 contava entradas por norm (`lemma_norm_seen[norm] += 1`),
  inflando o caso `insensate`×2 (mesmo raw, entradas distintas). A medida correta
  é contar **raws distintos** por norm: `len(set_of_raws_for_norm) > 1`.
- **Evidência:** sonda = `dutch→['Dutch','dutch']`, `it→['IT','it']`, `insensate` é
  raw duplicado (não conta como colisão de norm). Total real: 2.
- **Resolução:** trocar dict de contagem por dict de set de raws. Invariante do Cap 3
  passa a `collisions_count > 0` (Q25: liberal), baseline preserva o valor medido.
- **Lição:** contagem "por ocorrência" ≠ contagem "por valor distinto". Quando o
  contrato é sobre cardinalidade de conjunto, usar `set` desde o começo.

## 2026.12.08 — E16 — Reversão de casefold em lemma_norm (P2)
- **Contexto:** Cap 3 detectou colisões reais `Dutch`/`dutch` e `IT`/`it`.
- **Descrição:** `lemma_norm` deixa de fazer `casefold()`; preserva case.
  `translations_norm` mantém casefold (assimetria proposital, Q31).
  `pos_norm` passa a ser `pos` puro (sonda: corpus já lowercase; transformação
  sem efeito hoje e com perda potencial futura).
- **Evidência:** `_probe_collisions.py` (2 colisões reais), `_probe_pos_case.py`
  (0 variações de case em pos).
- **Resolução:** patches Cap 2 + Cap 3 + BLITZPLAN §2 + baselines regenerados.
  `collisions_count` esperado após P2: **0**.

## 2026.12.08 — N2 (fechado) — pos lowercase revertido
- **Status:** decisão revertida via P2. `pos_norm = pos`; corpus já lowercase,
  sem transformação. Reversível a qualquer momento se o corpus mudar.

## E16 — Status
- **Resolvido em 2026-12-08 01:16.** lemmas_norm_unique=15772, collisions=0.
  Baselines regenerados. Assimetria `lemma_norm`/`translations_norm` documentada
  no BLITZPLAN §2.

## N2 — Status (fechado)
- **Resolvido em 2026-12-08 01:16.** `pos_norm = pos` (corpus já lowercase).
  Reversível; sem perda de informação.

## 2026.12.08 — Q44 — Selftest passivo (Caps 0–3) vs ativo (Cap 4+)
- **Contexto:** Cap 4 introduziu selftest ativo (reconsulta SQLite).
- **Descrição:** Caps 0–3 validam apenas contrato do JSON gerado; não reconsultam
  a fonte. Isso é aceitável para eles (fontes simples), mas o padrão a partir do
  Cap 4 é ativo.
- **Resolução:** Caps 0–3 mantidos como estão (economia de tempo; funcionam).
  Registrar como melhoria opcional: revisitar para selftest ativo se algum falhar
  silenciosamente. Caps futuros: ativo desde o início.

## 2026.12.09 — E25 — Variável do iterparse não inicializada (UnboundLocalError)
- **Contexto:** patch de auto-detecção de `<extent>` no Cap 1.
- **Descrição:** `headwords_from_tei` foi referenciada dentro do loop do `iterparse`
  sem inicialização prévia. `UnboundLocalError` na primeira iteração.
- **Evidência:** FATAL_CRASH_DUMP.txt; `--selftest` reportou jsonl truncado (0
  linhas) e log sem `[OK]` — contrato funcionou.
- **Resolução:** inicializar `headwords_from_tei = None` e `headwords_declared`
  antes do `with open(...)`. Sem outras mudanças.
- **Lição (reforço E14):** toda variável usada dentro de um loop de streaming
  precisa ser declarada **antes** do loop. Padrão já visto em E14; agora com
  `iterparse`. Adicionar ao checklist §3.0.

## 2026.12.09 — E21 — Colisões de lemma_norm em PT (54) vs EN (0)
- **Contexto:** Cap 2 por-eng com P2 (sem casefold, remove acentos via NFKD).
- **Descrição:** 10660 lemmas_unique → 10607 lemmas_norm_unique = 54 colisões.
  eng-por com P2 não tem colisões. PT usa acentos lexicalmente; NFKD colapsa.
- **Evidência:** `normalize_report_por_eng.json` (`lemmas_norm_unique=10607`).
- **Resolução:** pendente — sonda `_probe_pt_collisions.py` lista as 54; decisão
  entre (a) aceitar (busca PT perde distinção `e`/`é`), (b) manter acento em
  `lemma_norm` PT (assimetria EN/PT), (c) outra heurística.
- **Status:** BLOQUEIA F2.A.4.

## 2026.12.09 — E21 (em revisão) — Colisões de lemma_norm em PT (53)
- **Contexto:** Cap 2 por-eng com P2+NFKD; 10660→10607.
- **Evidência:** `_probe_pt_collisions.py` — 53 colisões, categorizadas em:
  - acento lexical (e/é, esta/está, por/pôr): perda grave
  - variante PT-PT/PT-BR (cómico/cômico, gênero/género): colisão útil
  - cedilha (calcar/calçar): perda
  - trema pré-AO90 (agüentar/aguentar): colisão útil
  - typo do corpus (aparicão/aparição): dado sujo, não corrigir
  - nome próprio (Ajax/Ájax): colisão útil
- **Resolução:** `--strip-accents-lemma=false` para PT (preserva acentos);
  EN mantém true (default). Assimetria documentada em BLITZPLAN §2.
- **Pendência fase 2.2+:** coluna `norm_folded` paralela, só para busca, que
  junta variantes ortográficas sem perder distinção lexical.
- **Status:** RESOLVIDO tecnicamente; F2.A.3 fecha após validação.

## 2026.12.09 — E21 (FECHADO) — Colisões de lemma_norm em PT
- **Resolução:** `--strip-accents-lemma=false` para PT. `lemmas_norm_unique`
  passou de 10607 para 10660 (0 colisões de norm). Assimetria EN/PT documentada
  em BLITZPLAN §2.
- **Evidência:** `normalize_report_por_eng.json` (`strip_accents_lemma=false`,
  `lemmas_norm_unique=10660`); `normalize_report.json` (eng-por inalterado,
  `strip_accents_lemma=true`, 15772).
- **Dívida técnica registrada:** coluna `norm_folded` paralela (só para busca)
  fica para fase 2.2+, para juntar variantes PT-PT/PT-BR sem perder distinção
  lexical. Typo do corpus (`aparicão`/`aparição`) tratado como oportunidade de
  sistema de correção ortográfica, fase 3+.
- **Status:** RESOLVIDO.

---

## 2026.12.09 — E26 — Patch parcial em run_build (NameError LANG_LEMMA)
- **Contexto:** F2.A.4 (Cap 3 parametrizado). Terceira ocorrência de patch com
  referência a variável nova sem declaração (E14, E25, E26).
- **Descrição:** `run_build` passou a usar `LANG_LEMMA`/`LANG_TRANS` sem que
  estivessem definidas no topo; `parse_args`/`resolve_paths` não foram
  adicionadas, então os `--input/--db` foram ignorados (comando 2 caiu nos
  defaults eng-por).
- **Resolução:** arquivo completo reescrito com constantes `DEFAULT_*`,
  `parse_args`, `resolve_paths`, `source_name(tarball)` dinâmico, `config` no
  report, `meta` com lang, `report=None` inicializado antes do `try`.
- **Lição:** patches que tocam `run_*`/`validate_*`/`main` devem ser aplicados
  como arquivo completo, nunca como diff parcial. Adicionado ao checklist §3.0:
  "patch de parametrização → arquivo completo".

---

## 2026.12.09 — E26 (FECHADO) — Patch parcial em run_build (NameError LANG_LEMMA)
- **Resolução:** arquivo completo reescrito com `DEFAULT_*`, `parse_args`,
  `resolve_paths`, `source_name`, `config` no report, `meta` com lang.
- **Evidência:** eng-por e por-eng rodaram com exit=0 e selftest/selftest-baseline
  OK; override pegou os args corretamente (log `lang_lemma=pt lang_trans=en`).
- **Status:** RESOLVIDO.

## 2026.12.09 — E27 — --selftest quebrado no Cap 4 (ANCHORS não carregado)
- **Contexto:** Cap 4 parametrizado; `--selftest` chamado antes de `load_anchors()`.
- **Descrição:** `ANCHORS` global vazia durante o selftest; validação
  `len(report.anchors) != len(ANCHORS)` falhava com `20 != 0`.
- **Evidência:** `--selftest` exit=2 em eng-por e por-eng; report com 20 âncoras.
- **Resolução:** mover `ANCHORS = load_anchors(ANCHORS_PATH)` para ANTES do
  dispatch `--selftest` em `main()`.
- **Lição:** modos de verificação (`--selftest`) dependem do mesmo estado de
  configuração do modo de execução. Carregar config antes de qualquer dispatch.
- **Status:** RESOLVIDO.

## 2026.12.09 — E27 (FECHADO) — --selftest quebrado no Cap 4
- **Resolução:** `load_anchors()` antes do dispatch `--selftest` em `main()`.
  Reexecução: `--selftest OK` em eng-por e por-eng.

## 2026.12.09 — NOTA — Âncora PT sem acento falha (sem fallback)
- **Contexto:** sonda `_probe_pt_anchor_miss.py` com `agua`.
- **Evidência:** `exact=0`, `casefold=0`; near_miss irrelevante.
- **Decisão:** aceito na fase 1 (Q101). Âncoras PT devem ser escritas com
  acento correto. Fallback `norm_folded` (busca acento-insensitive) fica para
  fase 2.2+, como coluna paralela só para busca (não afeta `lemma_norm`).
- **Status:** documentado; não bloqueia fase 2.

## 2026.12.11 — E28 (FECHADO) — parse_args ausente no Cap 4
- **Resolução:** arquivo integral reescrito. `--selftest` e `--selftest-baseline`
  OK em eng-por e por-eng; baselines criados com 20/20.
- **Status:** RESOLVIDO.


