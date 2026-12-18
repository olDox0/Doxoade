# BLITZPLAN — Extração FreeDict EN→PT + Índice de Relação

**Local do plano:** `research/language/BLITZPLAN.md` (vivo, revisado a cada feedback de teste)
**Contexto técnico (1):** Windows 10 (10.0.19045), Python 3.12, sem `lxml`, stdlib preferida (3.1.1). Fonte: `freedict-eng-por-0.3.src.tar.xz` (354.072 B). Alvo: SQLite em `research/language/build/`.
**Autoridade de decisão:** Dev aprova cada capítulo antes de avançar (RIT).

---

## 0. Decisões travadas (feedback do dev)

| # | Decisão |
|---|---|
| A | **Extrair primeiro**, depois sondar. Dados analisados para revisar o Blitz antes de operações maiores. |
| B | Fase 1: só `edge.type = direct`. Distribuição uniforme e outros tipos ficam para fase futura. |
| C | Schema aprovado, mas será **revisado após a sondagem** — schema é provisório até o fim da fase 1. |
| D | Normalização aprovada + **validação UTF-8** e **verificação de formatação** (BOM, CRLF, NFC/NFD, entidades) antes de processar. |
| E | Árvore de diretórios aprovada (scripts/, build/, docs/). |
| F | Planos A/B/C existem por capítulo, mas **detalhados no Blitz** (não só citados). |
| G | **Critério de sucesso = SQL gerado**. Ritmo lento, sem pressa. |

---

## 1. Escopo e não-escopo

**Em escopo (fase 1):**
- Extrair, sondar, parsear `eng-por`.
- Normalizar com validação UTF-8 e detecção de formatação.
- Gerar SQLite (`lemmas`, `translations`, `edges` com `type=direct`, `meta`).
- Validar com âncoras e relatórios.

**Fora de escopo (fase 1):**
- `por-eng` (fase 2).
- Pesos não-uniformes, `synonym`/`variant`, POS, gênero, grafo avançado (fases posteriores).
- Integração com `consult_systems` (futuro; camada `repository` isolada desde já).
- Lemmatização/stemming.

**Anti-escopo explícito (3.1.6 Anti Long Shot):** nenhuma etapa "às cegas". Cada script emite relatório antes do próximo passo.

---

## 2. Estrutura de artefatos (2.1, 7.3, 7.4)

```
research/language/
  BLITZPLAN.md                     ← este documento (vivo)
  scripts/
    00_probe_and_extract.py        ← extrai + sonda + valida UTF-8/formatação
    01_parse_source.py             ← parser tolerante (A/B/C)
    02_normalize.py                ← normalização + chave normalizada paralela
    03_build_index.py              ← SQLite: lemmas, translations, edges(direct)
    04_validate_anchors.py         ← 20 âncoras + relatório
  build/
    freedict_eng_por.sqlite
    probe_report.json
    extraction_report.json
    normalize_report.json
    index_report.json
    anchors_report.json
  docs/
    research_log.md                ← 7.1 (onde/quando/o quê)
    intern_registry.md             ← 7.5 (problemas)
    err_table.md                   ← 5.4 (previsão de erros)
```

Cada `.py` segue 2.1.1–2.1.4: comentário `# research/language/scripts/NN_*.py`, docstring de objetivo, imports no topo, funções esboçadas, e bloco `if __name__ == "__main__":` com auto-teste (3.1.9).

---

## 3. Tasklist por capítulo com planos A/B/C

### Capítulo 0 — Probe & Extract (`00_probe_and_extract.py`)

**Objetivo:** extrair o tarball em `build/src/eng-por/` e emitir `probe_report.json` com: lista de arquivos, tamanhos, encoding detectado, presença de BOM, line endings (CRLF/LF), amostra das primeiras 50 linhas do arquivo principal, contagem de `\n`, e validação UTF-8 byte a byte.

**Plano A:** `tarfile` (stdlib) + `charset_normalizer` **não disponível** → usar `codecs` + tentativa `utf-8` estrita com fallback reportado. Detecção de BOM manual (`\xef\xbb\xbf`).
**Plano B:** se `tarfile` falhar no `.xz`, usar `subprocess` chamando `tar -xf` do Windows 10 (bsdtar nativo) e então ler arquivos.
**Plano C:** se o conteúdo for binário (`.dict`), o probe reporta `format: binary` e aborta com mensagem clara; capítulo 1 assume Plano C.

**Critério de saída:** `probe_report.json` existe, com `format` ∈ `{xml_tei, xml_other, binary, unknown}` e `encoding_ok: bool`. **Dev revisa antes do capítulo 1.**

---

### §3.0 — Regra transversal: self-test + verificação de log (ProDeNov 3.1.9, 5.6)

Aplica-se a TODO script `NN_*.py` (Cap 0–4) e a qualquer script futuro:

**A. Self-test (`--selftest`)**
- Todo script expõe `--selftest` no `if __name__ == "__main__":`.
- O self-test valida **contratos do relatório que o script produz** sem efeitos destrutivos:
  - chaves obrigatórias existem;
  - tipos corretos (bool é bool, não str);
  - valores em enum (ex.: `format ∈ {xml_tei, xml_other, binary, unknown}`);
  - invariantes numéricas (contagens ≥ 0; se `records_ok > 0`, `errors[]` é lista).
- Retorna 0 (ok) ou 1 (falha), imprimindo `[SELFTEST OK]` / `[SELFTEST FAIL] motivo`.

**B. Verificação de log (`check_log()`)**
- Chamada ao fim da execução normal.
- Verifica: arquivo de log existe; tem ≥ N linhas (N por script); contém `[OK]` no final; **não** contém `Traceback` nem `[ER]`.
- Se falhar, o script sai com exit ≠ 0, mesmo que a operação principal tenha dado ok — evita "sucesso com log sujo".

**C. Exit codes canônicos**
- `0` = sucesso + self-test + log limpo.
- `1` = falha operacional.
- `2` = falha de contrato (self-test ou check_log).

**D. Checklist anti-regressão (obrigatório antes de rodar patch):**
- [ ] Toda variável referenciada em loop de streaming foi inicializada antes do loop?
- [ ] Todo sanity check está no escopo correto (não em `run_*` se usa `fails` de `validate_*`)?
- [ ] Todo campo novo do report está no `validate_report_schema.required`?
- [ ] Todo campo removido do report saiu de `required` e das checagens?
- [ ] Patch toca `run_*`, `validate_*` ou `main`? → **arquivo completo**, não diff parcial.
- [ ] Variáveis novas (LANG_*, DEFAULT_*, etc.) definidas no topo ANTES da primeira referência?

---

### Capítulo 1 — Parser (`01_parse_source.py`)

**Objetivo:** transformar `build/src/eng-por/eng-por.tei` (6.29 MB, XML TEI, UTF-8, LF) em stream de registros `{lemma, translations[], pos?, raw_ref}` → `extraction_report.json`.

**Dados reais do Cap 0 (atualizados):**
- Fonte: `eng-por/eng-por.tei`, 6.586.935 B, UTF-8 válido, sem BOM, LF.
- Namespace: `http://www.tei-c.org/ns/1.0`.
- Alvo declarado: **15.766 headwords** (`<extent>`); divergência >5% vira alerta.
- Streaming obrigatório: `ElementTree.iterparse` (memória baixa).
- Ignorar `<teiHeader>`; processar apenas `<body>`.

**Plano A (XML TEI via ElementTree):**
- `iterparse` com `events=("end",)`; comparar `tag.split('}')[-1]` (E10).
- Extrair `entry` → `form` (lema) → `sense` → `cit type="trans"` (traduções).
- `elem.clear()` após cada `entry` para liberar memória.

**Plano B (XML malformado):** parser linha-a-linha com `re` ancorado em `<entry>`/`<form>`/`<sense>`; tolerante a atributos fora de ordem. Cada linha não-parseada vai para `err_table` (não `pass` silencioso).

**Plano C (binário):** não se aplica — Cap 0 confirmou `xml_tei`. Mantido documentado caso surja variante.

**Regras de robustez:**
- Toda exceção capturada vai para `extraction_report.errors[]` com `{file, line, exc_type, msg}`.
- Nada de `except: pass` (5.2).
- Logging por operação em `build/logs/01_parse.log`.
- Self-test + `check_log()` obrigatórios (§3.0).

**Critério de saída:** `extraction_report.json` com `records_ok`, `records_skipped`, `errors[]`, `headwords_declared` (15766), `headwords_found`, `divergence_pct`. Dev revisa.

---

### Capítulo 2 — Normalização (`02_normalize.py`)

**Objetivo:** gerar `form` (original preservada) + `norm` (chave) para lemas e traduções.

## 2. Regras de normalização (D travadas, revisadas P2 em 2026-12-08)

1. `form` = string original, sem alteração.
2. `lemma_norm` = `form.strip()` → colapso de espaços internos → `NFKD` + remoção
   de combining marks. **Sem casefold** (reversão P2: preserva case para nomes
   próprios e siglas — evidência `Dutch`/`dutch`, `IT`/`it`).
3. `translations_norm` = mesma base + **casefold** (assimetria proposital:
   traduções PT são texto livre; sem distinção útil de case no corpus).
4. `pos_norm = pos` (corpus já lowercase; sem transformação — P2 estendido).
5. `pron` intocado (IPA; fase 2).
6. Validação UTF-8 byte-a-byte; BOM removido; CRLF só em logs.
7. Rejeição de campo → `norm=None`, registro preservado (N4 conservador).

**Plano A:** puro stdlib (`unicodedata`, `re`).
**Plano B:** se houver muitos rejeitados (>2%), gerar `normalize_report.quarantine.json` e **pausar** para revisão humana antes de índice.
**Plano C:** se padrões sistemáticos (ex.: mojibake CP1252), adicionar passo de "reparo documentado" e registrar em `intern_registry.md`.

**Critério de saída:** `normalize_report.json` com contagens e taxa de rejeição. Dev revisa.

### §3.0 — atualização: `--selftest` é verificação ATIVA

- `--selftest` não valida só o JSON: reconsulta a fonte (SQLite, JSONL, etc.) e
  confirma reprodutibilidade dos números/status.
- Custo extra aceitável: é a salvaguarda real contra relatório "bonito mas errado".

### §3.2 — Política de threshold (âncoras, Q42)

- **80% é o mínimo tolerável.** Abaixo: reparação imediata; dívida é BLOQUEANTE;
  exit=2; Cap 4 não fecha.
- **Acima de 80%:** dívida é OPCIONAL; exit=0; registrada em `technical_debt` para
  reparo quando conveniente (ou se bloquear fase futura).
- **Estratégia:** velocidade sob qualidade; o threshold evita "sucesso cego".


---

### Capítulo 3 — Índice (`03_build_index.py`)

**Objetivo:** gerar `build/freedict_eng_por.sqlite` com schema aprovado (C), **provisório até revisão pós-sondagem**.

**Schema inicial (revisável):**
```sql
meta(key TEXT PRIMARY KEY, value TEXT);
lemmas(id INTEGER PK, form TEXT, norm TEXT, lang TEXT, pos TEXT);
senses(id INTEGER PK, lemma_id INT, pos TEXT, gender TEXT);
translations(id INTEGER PK, sense_id INT, form TEXT, norm TEXT,
             lang TEXT, weight REAL, confidence REAL, source TEXT);
edges(id INTEGER PK, src_lemma INT, dst_lemma INT, type TEXT,
      weight REAL, confidence REAL, meta_json TEXT);
-- índices: lemmas(norm), translations(norm), edges(src,dst)
```

**Regras fase 1:**
- `edges.type = 'direct'` apenas (B).
- `weight = 1.0`, `confidence = 1.0` (B — uniforme fica pra depois).
- `senses` e `pos`/`gender` existem mas ficam `NULL` (C).
- `meta` guarda: versão do schema, hash SHA-256 do tarball, timestamp, contagens.

**Plano A:** `sqlite3` stdlib com `executemany` em transação única; `PRAGMA journal_mode=WAL`.
**Plano B:** se WAL falhar em filesystem exótico, cair para `journal_mode=DELETE` e registrar.
**Plano C:** se memória estourar (não esperado — fonte 354KB), chunked insert com `COMMIT` a cada 10k linhas.

**Critério de saída (= critério de sucesso G):** `freedict_eng_por.sqlite` existe, abre, `meta` tem hash + contagens, consultas de sanidade retornam >0. Dev revisa.

---

### Capítulo 4 — Validação (`04_validate_anchors.py`)

**Objetivo:** 20 âncoras eng → consulta no SQLite → `anchors_report.json`.

**Âncoras:** `house, water, love, run, book, time, man, woman, child, city, food, work, light, dark, good, bad, big, small, hot, cold`.

**Plano A:** consulta direta por `norm` em `lemmas`.
**Plano B:** se âncora faltar, tentar prefixo/variante próxima e reportar como `near_miss`.
**Plano C:** se >2 âncoras falharem, **não** declarar sucesso — abrir revisão de normalização/parser.

**Critério de saída:** relatório com `hit/miss/near_miss` por âncora. Dev decide se fase 1 fecha.

---

## 4. Roteiro RIT (Ritual de implementação e teste) — 5.6.1

Loop por capítulo (5.6.2):

```
discussão (dev lê o capítulo) 
  → implementação (eu escrevo o script) 
  → teste (dev roda ou eu rodo com dev presente) 
  → leitura do relatório (probe/extraction/normalize/index/anchors) 
  → discussão/fix 
  → atualização do BLITZPLAN.md 
  → só então próximo capítulo
```

**Nenhum capítulo avança sem relatório lido.** Schema, pesos e tipos ficam provisórios até o dev revisar após a sondagem (C).

---

## 5. Err Table inicial (5.4 — previsão de problemas)

| ID | Sintoma previsto | Onde | Resposta pronta |
|---|---|---|---|
| E01 | Tarball `.xz` não abre com `tarfile` | Cap 0 | Plano B (bsdtar via subprocess) |
| E02 | XML com namespace inesperado | Cap 1 | Plano B (regex ancorado) |
| E03 | Mojibake / CP1252 misto | Cap 2 | Plano C (reparo documentado + quarantine) |
| E04 | Lema com múltiplas traduções sem separador claro | Cap 1/3 | Guardar como lista; peso uniforme futuro; registrar em intern_registry |
| E05 | WAL indisponível | Cap 3 | Plano B (DELETE journal) |
| E06 | Âncora ausente por normalização agressiva | Cap 4 | Plano B (near_miss), revisar regra se >2 |
| E07 | Encoding declarado ≠ real | Cap 0/2 | Validar UTF-8 estrito; registrar divergência |
| E08 | `DeprecationWarning` em `tarfile.extractall` (Python 3.14) | Cap 0 | Adicionar `filter="data"` na revisão do Cap 0; registrar no log que o filtro foi aplicado |
| E09 | Mojibake no console Windows (`Cap├¡tulo`) ao ler log UTF-8 | Cap 0+ | Gravar log em UTF-8 (correto); no `print`, detectar `sys.stdout.encoding` e reencodar para exibição; documentar `chcp 65001` no research_log |
| E10 | Namespace TEI não tratado (`{http://www.tei-c.org/ns/1.0}entry`) | Cap 1 | Parser usa `tag.split('}')[-1]` para comparar nomes locais; nunca comparar tag crua |

Problemas reais vão para `docs/intern_registry.md` no formato `YYYY.MM.DD - CONTEXTO - DESCRIÇÃO - evidências` (7.5).

---

## 6. Preservação (7)

- `docs/research_log.md`: a cada capítulo — data, comando, artefato gerado, hash, observações.
- `docs/intern_registry.md`: problemas de ferramenta/UX/produção.
- `build/*.json`: relatórios imutáveis por execução (nomes com timestamp quando re-executar).

---

## 7. Comunicação (6)

Ao propor edição de script, sigo 6.1: **Contexto → Problema (W5) → Solução breve com snippet delimitado por início/fim do trecho anterior → Previsão de resultado**. Citações externas com URL no comentário (6.1.5). Nenhuma dependência externa nova sem registro no README (6.1.7) — até agora zero terceiros.

---

### §3.0 — Self-test (atualizado em 2026-12-08)

- **A partir do Cap 4: self-test ATIVO.** Além de validar o contrato do JSON,
  reconsulta a fonte (SQLite, JSONL, etc.) e confirma reprodutibilidade dos
  números/status. Falha se o relatório "bonito" não reproduz.
- **Caps 0–3: self-test passivo** (só contrato do JSON). Aceitável pelas fontes
  simples; revisão para ativo é melhoria opcional registrada.

### §3.2 — Política de threshold (âncoras, Q42)

- **80% é o mínimo tolerável.** Abaixo: reparação imediata; dívida BLOQUEANTE;
  exit=2; Cap 4 não fecha.
- **Acima de 80%:** dívida OPCIONAL; exit=0; registrada em `technical_debt` para
  reparo quando conveniente (ou se bloquear fase futura).
- **Estratégia:** velocidade sob qualidade; o threshold evita "sucesso cego".

---

# FASE 2 — Paridade por-eng (incremental em 2026-12-08)

**Status:** 📋 PLANEJADO, aguardando execução
**Conformidade:** ProDeNov §1.2.1 (planos A/B/C por capítulo), §3.0 (selftest ativo a partir do Cap 4), §3.2 (threshold de âncoras)
**Fonte:** `freedict-por-eng-0.2.src.tar.xz` (199.456 B)
**Alvo:** `build/freedict_por_eng.sqlite`
**Decisão Q49:** **dois SQLites separados** nesta fase. Consolidação em um só arquivo fica para fase 3+ se necessário.

## F2.0 — Princípios da paridade

1. **Zero duplicação de código:** Caps 2–4 passam a aceitar `--input`, `--output`, `--db`, `--anchors` (CLI, Q52). Cap 0 e Cap 1 já são genéricos (procuram `.tei`/`.xml` recursivamente, escolhem o maior).
2. **Zero mistura de dados:** `freedict_eng_por.sqlite` e `freedict_por_eng.sqlite` coexistem; cada um com `meta.source_tarball` próprio. `ATTACH DATABASE` futuro se precisarmos de join cross-language.
3. **Mesmo schema, `lang` invertido:** em por-eng, `lemmas.lang='pt'`, `translations.lang='en'`. Nada mais muda.
4. **P2 mantido:** `lemma_norm` sem casefold (agora preserva `Casa`/`casa` PT); `translations_norm` com casefold (agora EN). Assimetria proposital.
5. **Selftest ativo** em todos os caps (a partir do Cap 4, §3.0 revisado): reconsulta a fonte.
6. **Baselines separados:** `baseline_por_eng.json` (Cap 2), `baseline_index_por_eng.json` (Cap 3). Baselines eng-por preservados.

## F2.1 — Tasklist (com planos A/B/C por capítulo)

### Cap 0 (probe) — reexecução
- **Comando:** `python scripts\00_probe_and_extract.py --tarball freedict-por-eng-0.2.src.tar.xz --src build\src\por-eng`
- **Plano A:** `find_tei()` recursivo já basta (procura `.tei` em `build/src/`, escolhe o maior).
- **Plano B:** se houver **dois** `.tei` (eng-por e por-eng extraídos juntos), parâmetro `--src` isola em subdiretório próprio. Alternativa: `--tarball` explícito + `find_tei(SRC_ROOT)` filtrado por origem.
- **Plano C:** se o tarball por-eng tiver estrutura radicalmente diferente (ex.: não-TEI), probe reporta `format != xml_tei` e cap 1 cai para Plano B (regex) ou Plano C (binário).
- **Mudança necessária:** adicionar `--tarball` e `--src` ao Cap 0 (hoje é hardcoded em `TARBALL` e `SRC_DIR`).
- **DoD:** `probe_report_por_eng.json` com `format=xml_tei`, `utf8.ok=true`, `primary_file` identificado.

### Cap 1 (parser) — reexecução
- **Comando:** `python scripts\01_parse_source.py --src build\src\por-eng --out build\records_por_eng.jsonl --report build\extraction_report_por_eng.json`
- **Plano A:** `iterparse` genérico já funciona (namespace strip via `split('}')`).
- **Plano B:** se o TEI por-eng usar `<form>` sem `<orth>` (raro), parser já cai em `MissingLemma` e registra em `errors[]`; validar que `entries_no_trans==0` continua.
- **Plano C:** se `entries_no_trans > 0`, abrir revisão antes de seguir (invariante forte).
- **Mudança necessária:** parametrizar paths (`--src`, `--out`, `--report`, `--jsonl`).
- **DoD:** `records_por_eng.jsonl`, contagens batem com a sonda.

### Cap 2 (normalização) — reexecução
- **Comando:** `python scripts\02_normalize.py --input build\records_por_eng.jsonl --output build\records_normalized_por_eng.jsonl --report build\normalize_report_por_eng.json --baseline build\baseline_por_eng.json`
- **Plano A:** mesma função `normalize()` (P2) + `normalize_translation()` (casefold) já implementadas.
- **Plano B:** se `field_rejection_rate > 2%` (raro, dado corpus por-eng), pausar e revisar (Plano B do cap 2).
- **Plano C:** se houver mojibake (`invalid_utf8`), reparo documentado (improvável — FreeDict é UTF-8 puro).
- **Mudança necessária:** parametrizar `JSONL_IN`, `JSONL_OUT`, `REPORT`, `BASELINE`.
- **DoD:** `lemmas_norm_unique`, `translations_norm_total`, `field_rejections` registrados; `null=0`.

### Cap 3 (índice SQLite) — reexecução
- **Comando:** `python scripts\03_build_index.py --input build\records_normalized_por_eng.jsonl --db build\freedict_por_eng.sqlite --report build\index_report_por_eng.json --baseline build\baseline_index_por_eng.json --tarball freedict-por-eng-0.2.src.tar.xz`
- **Plano A:** schema idêntico; `lang='pt'` em `lemmas`, `lang='en'` em `translations`.
- **Plano B:** WAL indisponível → `journal_mode=DELETE` (já tratado).
- **Plano C:** se memória estourar (improvável — fonte 199 KB comprimida), chunked insert (já implementado, `CHUNK=5000`).
- **Mudança necessária:** parametrizar `JSONL_IN`, `SQLITE`, `REPORT`, `BASELINE`, `TARBALL`; adicionar `LANG_LEMMA`/`LANG_TRANS`.
- **DoD:** `freedict_por_eng.sqlite` existe, `integrity_check=ok`, `collisions_count >= 0`.

### Cap 4 (âncoras) — reexecução com âncoras PT
- **Comando:** `python scripts\04_validate_anchors.py --db build\freedict_por_eng.sqlite --anchors scripts\anchors_pt.json --report build\anchors_report_por_eng.json`
- **Plano A:** consulta `lemmas WHERE lemma_norm=?` em por-eng (agora `lemma_norm` são palavras PT).
- **Plano B:** near_miss (prefixo + substring) com limite 5.
- **Plano C:** se >20% falharem (threshold <80%), dívida bloqueante; revisar normalização.
- **Mudança necessária:** externalizar a lista de âncoras em `scripts/anchors_pt.json` (e opcionalmente `anchors_en.json` para o eng-por, mas o eng-por já está fechado — só migra se quisermos simetria).
- **DoD:** `hits >= 16/20` (80%); `technical_debt` registrado.

## F2.2 — Âncoras PT (20)

```json
{
  "lang": "pt",
  "anchors": [
    "casa", "água", "amor", "correr", "livro",
    "tempo", "homem", "mulher", "criança", "cidade",
    "comida", "trabalho", "luz", "escuro", "bom",
    "ruim", "grande", "pequeno", "quente", "frio"
  ]
}
```

**Nota P2:** como `lemma_norm` em por-eng **preserva acentos** (`água` ≠ `agua`), as âncoras **precisam** estar com acentos corretos. Se a busca falhar em `água`, o near_miss cobre `agua`? **Não** — `normalize()` remove acentos de `lemma_norm` no Cap 2. Então `água` e `agua` **colidem** no índice. Verificar na sonda pós-Cap 3 se há colisão por acento (esperado: algumas em PT).

## F2.3 — Err Table de Fase 2

| ID | Sintoma previsto | Onde | Resposta |
|---|---|---|---|
| E20 | Tarball por-eng tem estrutura TEI diferente (ex.: `lang="pt"` explícito, ou `<form>` sem `<orth>`) | Cap 0/1 | Sonda pós-probe identifica; parser já tolera variação |
| E21 | `lemma_norm` PT colide por acento (`água`/`agua`) | Cap 2/3 | Esperado; `collisions_count` registra; baseline captura. Se >5%, revisar P2 para PT (talvez manter acento em `lemma_norm` PT?) |
| E22 | Âncoras PT com acento não batem porque `lemma_norm` removeu acento | Cap 4 | Ajustar âncoras para forma sem acento (`agua`) ou usar near_miss; documentar |
| E23 | por-eng tem `entries_no_trans > 0` (invariante quebrada) | Cap 1 | Pausar, revisar parser; não avançar |
| E24 | Dois `.tei` em `build/src/` (eng-por + por-eng extraídos juntos) | Cap 0/1 | `--src` isola; senão `find_tei` escolhe o maior (pode errar) |

## F2.4 — Invariantes de paridade

Após Cap 3, verificar:
- `entries_no_trans == 0` (forte; quebra = bloqueio)
- `translations_count == edges_count` (fase 1: 1:1)
- `collisions_count >= 0` (esperado: algumas por acento em PT; baseline captura)
- `integrity_check == ok`
- `sqlite_bytes > 0`

Após Cap 4:
- `hits >= 16/20` (80%, §3.2)
- `fase1_ok == true` ou dívida bloqueante registrada

## F2.5 — Critério de aceite da Fase 2

- [x] `freedict_por_eng.sqlite` gerado com `integrity_check=ok`.
- [x] Relatórios `*_por_eng.json` existem.
- [x] `--selftest` e `--selftest-baseline` exit=0 em todos os caps × 2 idiomas.
- [x] Baselines separados (eng-por e por-eng).
- [x] `_regression_check.py` → 16/16.
- [x] docs/research_log.md com números reais.
- [x] docs/intern_registry.md com E20–E30 fechados.
- [x] BLITZPLAN atualizado.

**STATUS: FASE 2 FECHADA em 2026-12-14.**

## F2.6 — Fora de escopo (fase 2)

- Consolidação em um único SQLite (`ATTACH DATABASE` ou tabela unificada) — fase 3+.
- Grafo léxico puro (`dst_norm IN lemmas.norm`) — fase 3+.
- Pesos não-uniformes — fase 3+.
- Integração com `consult_systems` — fase 3+, após o consult estar estável. Separado por Q55.
- POS/gênero — gênero ausente no corpus eng-por; verificar no por-eng.
- IPA — presente em eng-por; verificar no por-eng.

## F2.7 — Riscos de curto/médio/longo prazo

- **Curto:** parametrização dos 3 caps pode introduzir regressão nos baselines eng-por. **Mitigação:** rodar `--selftest` e `--selftest-baseline` do eng-por **antes** de cada mudança; se quebrar, rollback.
- **Médio:** colisões PT podem ser maiores que eng-por; se `collisions_count > 5%`, P2 pode precisar revisão. **Mitigação:** sonda pós-Cap 3 mede; decisão baseada em dados.
- **Longo:** dois SQLites ficam desalinhados se um for atualizado e o outro não. **Mitigação:** um `make` (ou script) que roda os dois em paralelo; documentar no README que são **artefatos separados**.

## F2.8 — Ordem de execução

```
[F2.A: parametrização dos caps 0–4] ← primeiro, e testar regressão eng-por
├── T-A1: Cap 0 aceita --tarball e --src
├── T-A2: Cap 1 aceita --src, --out, --report, --jsonl
├── T-A3: Cap 2 aceita --input, --output, --report, --baseline
├── T-A4: Cap 3 aceita --input, --db, --report, --baseline, --tarball, --lang
├── T-A5: Cap 4 aceita --db, --anchors, --report
└── T-A6: criar scripts/anchors_pt.json; opcionalmente migrar eng-por para anchors_en.json (simetria)

[F2.B: regressão eng-por]
├── T-B1: rodar 00–04 sobre eng-por com os novos args, sem mudar dados
├── T-B2: --selftest e --selftest-baseline → exit=0 em todos
└── T-B3: comparar 1:1 com os relatórios originais (lemmas=15773, collisions=0 etc.)

[F2.C: por-eng pipeline]
├── T-C1: Cap 0 sobre freedict-por-eng-0.2.src.tar.xz → probe_report_por_eng.json
├── T-C2: Cap 1 → records_por_eng.jsonl
├── T-C3: Cap 2 → records_normalized_por_eng.jsonl
├── T-C4: Cap 3 → freedict_por_eng.sqlite
├── T-C5: Cap 4 com âncoras PT → anchors_report_por_eng.json
└── T-C6: invariantes de paridade (F2.4)

[F2.D: fechamento]
├── T-D1: research_log + intern_registry atualizados
├── T-D2: BLITZPLAN status "FASE 2 FECHADA"
└── T-D3: baseline_por_eng.json + baseline_index_por_eng.json versionados
```

**Ritual mantido:** cada sub-bloco (A, B, C, D) é discutido antes; código é revisado antes de rodar; rodar → selftest → selftest-baseline → revisão → próximo.

---

# ESTRATÉGIA DE PROTOTIPAGEM (Quick-and-Dirty, ProDeNov 4.4)

**Vigência:** fase de laboratório (research/language). Em produção, volta-se ao
modo estrito (§3.0, §3.2).

**Modo de operação:**
1. Implementar o sistema em pacote primeiro (estrutura mínima funcional).
2. Testar e self-test **depois** — sem parar a implementação para planejar cada
   detalhe do teste.
3. Registrar problemas no `intern_registry.md` conforme aparecerem (4.4.3).
4. Não bloquear por falta de self-test completo; self-test pode vir no fim do
   bloco.
5. **Prazo > perfeição** nesta fase; dívida técnica é registrada, não escondida.

**Exceção:** falhas de contrato em pipeline já fechado (ex.: Cap 2 na F2.B)
**continuam bloqueando** — não se avança sobre contrato quebrado.

---

# REFERÊNCIAS DE ML (research/machine_learning)

**Status:** laboratório de referência, **não** dependência do pipeline de
linguagem. `ML-From-Scratch` está clonado em
`research/machine_learning/ml_clones/ML-From-Scratch/` como inspiração para
algoritmos (KNN, decision trees, random forest, gradient boosting, PCA, etc.).

**Política de dependências (Q130, decisão do dev):**
- **NumPy:** aceitável e essencial (base matemática). Não é "dependência pesada".
- **sklearn, pandas, matplotlib:** considerados pesados — **não** usar em produção
  no pipeline de linguagem.
- **Python puro + stdlib:** preferido quando viável.
- **ML-From-Scratch:** inspiração/referência; suas implementações dependem de
  numpy+sklearn+pandas+matplotlib, então **não** copiar cegamente para produção.

**Onde ML pode entrar (fase futura, com calma):**
- Classificação de complexidade de código (ver `blitz_guia_1.md`).
- Detecção de anomalias em logs/telemetria.
- Sugestão de comandos (KNN sobre histórico de uso).
- **Não** no pipeline de extração/índice de linguagem (que é determinístico).
