# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-20T19:59:39.037757+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 30
- **Files in Report:** 30
- **Avg Complexity:** 24.93
- **Debt Tags:** 0
- **Graph Edges:** 0 (Depth: 1)

## 🏛️ God Glossary

- **Zeus**: ⚡ Kernel / Orquestrador / Root. Controla permissões e roteamento (CLI, __main__).
- **Hera**: 🦚 Consistência / Contratos / Estado. Mantém a integridade de dados inter-sistemas.
- **Poseidon**: 🌊 Streams / I/O / Caos controlável. Lida com I/O de arquivos e redes.
- **Hades**: 💀 Persistência / Arquivamento. Armazena histórico e logs profundos (banco de dados, cache).
- **Atena**: 🦉 Estratégia / Arquitetura. Define design patterns e lógica de análise profunda.
- **Ares**: ⚔️ Força Bruta / Hack. Ofensiva, scripts rígidos e de execução agressiva (segurança, check).
- **Apolo**: ☀️ Ordem / Código Limpo. Responsável por UI/UX clara no terminal (display, telemetry).
- **Ártemis**: 🏹 Ferramentas Autônomas. Espírito original do Doxoade, independência e precisão.
- **Hefesto**: 🔨 Construção / Engenharia. Build systems, compilação C/Cython (Vulcan).
- **Hermes**: 🪽 Comunicação. APIs, bridges inter-sistemas (integração, middlewares).
- **Dionísio**: 🍷 Caos Criativo. Prototipagem, laboratórios de experimentação, documentação.
- **Rá**: ☀️ Loop Principal. Fonte de energia, clock do sistema.
- **Osíris**: 🌱 Persistência e Renascimento. Snapshots e recovery.
- **Ísis**: ✨ Integração. Magia de juntar partes quebradas (Middlewares).
- **Hórus**: 🦅 Observabilidade. O olho que tudo vê (Telemetria, Chronos).
- **Ma'at**: ⚖️ Ordem e Invariantes. O que nunca pode quebrar (Asserções, auditoria).
- **Anúbis**: 🐺 Validação e Auditoria. O juiz que decide o que passa ou morre (check, security).
- **Thoth**: 📖 Linguagem e Lógica. AST Parsers, Inteligência Simbólica.
- **Set**: 🏜️ Entropia. Falhas esperadas, inputs maliciosos. O sistema maduro espera por Set.
- **Vulcan**: 🔥 Metalurgia Nativa. Compilação C/Cython de alta performance.

## 🗺️ Codebase Map

### ⚡ [Anúbis] `doxoade/research/language/BLITZPLAN.md`
- **Complexity:** 0 | **Status:** corrupt

````markdown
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
````

### ⚡ [Dionísio] `doxoade/research/language/ideias.md`
- **Complexity:** 11 | **Status:** stable_md
- **Functions:** Sistemas que você pode desenvolver, Algoritmos e regras possíveis, 1. Busca lexical com ranking, 2. Desambiguação de sentido por regras, 3. Classificação baseada em regras, 4. Expansão semântica, Arquitetura mínima por boundaries, Limites importantes, O que eu priorizaria

````markdown
Sim. **FreeDict eng–pt e WordNet em inglês** permitem construir sistemas úteis, mas é importante distinguir o que cada recurso oferece:
- **FreeDict eng–pt**: principalmente equivalências de tradução entre palavras ou expressões. É a base para um tradutor lexical, não necessariamente para traduzir frases completas.
- **WordNet en**: organiza palavras inglesas em *synsets* (grupos de sentidos) e relações semânticas, como sinonímia, hiperonímia e meronímia. Ajuda a desambiguar e expandir significados, mas não fornece diretamente equivalentes em português.
## Sistemas que você pode desenvolver
| Sistema | O que faria | Adequação dos dados |
|---|---|---|
| **Dicionário/tradutor lexical** | Sugere traduções de palavras e expressões em contexto simples | Alta: FreeDict é a base principal |
| **Classificador de sentido** | Escolhe o sentido provável de uma palavra inglesa | Média: WordNet fornece os sentidos; precisa de contexto e regras ou exemplos |
| **Expansor de consultas** | Acrescenta sinônimos e termos relacionados para busca | Alta para inglês; tradução para português via FreeDict |
| **Extrator de termos bilíngues** | Identifica termos ingleses e propõe equivalentes em português | Alta, se o domínio for controlado |
| **Assistente de tradução** | Mostra opções, definições e justificativas | Boa como ferramenta de apoio; não equivale a tradução automática completa |
| **Classificador de texto por tópico ou intenção** | Categoriza frases/documentos | Possível, mas exige corpus rotulado ou regras específicas; esses dois recursos, sozinhos, não bastam |
| **Tradutor de frases** | Traduz frases preservando sintaxe e sentido | Limitada: faltam gramática bilíngue, análise sintática, tratamento de flexões e dados paralelos |
## Algoritmos e regras possíveis
### 1. Busca lexical com ranking
Para cada palavra ou expressão inglesa, recuperar as entradas do FreeDict e ordenar as opções. O ranking pode combinar:
- correspondência exata da expressão;
- categoria gramatical, se disponível;
- frequência ou prioridade definida pelo domínio;
- compatibilidade com o sentido identificado no WordNet.
Uma regra-table inicial poderia ser:
| Evidência | Ação |
|---|---|
| Expressão exata encontrada no FreeDict | Mostrar primeiro essa tradução |
| Palavra tem várias traduções | Apresentar alternativas, não escolher arbitrariamente |
| Contexto sugere uma classe gramatical | Priorizar traduções compatíveis |
| Sentido WordNet foi identificado | Filtrar ou reordenar opções associadas a esse sentido |
| Nenhuma entrada encontrada | Retornar “sem correspondência” ou usar fallback controlado |
### 2. Desambiguação de sentido por regras
O WordNet pode fornecer os sentidos candidatos de uma palavra. Um método clássico é **Lesk simplificado**: comparar as palavras do contexto com as definições e exemplos dos sentidos e escolher o sentido com maior sobreposição.
Exemplo conceitual: *bank* pode significar instituição financeira ou margem de rio. Palavras próximas como *loan* ou *river* ajudam a distinguir os sentidos. Depois, o sistema consulta o FreeDict para apresentar traduções adequadas — quando o dicionário as diferencia.
Esse método é útil como baseline, mas não garante precisão alta sem avaliação e adaptação ao domínio.
### 3. Classificação baseada em regras
É possível criar um classificador de **domínio, tópico ou intenção** com uma tabela de regras:
```text
SE contém "refund" ou "reimbursement"
E aparece "ticket" ou "booking"
ENTÃO intenção = solicitar_reembolso
```
Isso não é classificação geral aprendida dos dados: é classificação simbólica, explícita e auditável. Para estimar desempenho, será necessário montar exemplos rotulados e medir precisão, recall e F1.
### 4. Expansão semântica
O WordNet permite expandir termos ingleses com relações como sinônimos ou termos mais gerais. O FreeDict pode então mapear os termos expandidos para português. Isso pode apoiar busca bilíngue, mas a expansão deve ser controlada: sinônimos não são sempre intercambiáveis, e relações semânticas podem introduzir ruído.
## Arquitetura mínima por boundaries
```text
Texto em inglês
   → tokenização e análise linguística
   → consulta ao WordNet (sentidos e relações)
   → consulta ao FreeDict (equivalentes em português)
   → ranking/regras de domínio
   → saída com alternativas e justificativas
```
A saída ideal deve mostrar a **origem da decisão**, por exemplo: entrada do FreeDict usada, sentido WordNet considerado e regra que ordenou a tradução.
## Limites importantes
Com esses recursos, eu começaria por um **tradutor lexical assistido e auditável**, não por um tradutor automático completo. Para tradução de frases, você precisará acrescentar pelo menos:
- análise morfológica e sintática do inglês;
- regras de ordem e estrutura para o português;
- tratamento de flexões, expressões idiomáticas e palavras fora do dicionário;
- corpus paralelo para avaliação — ou outro método de validação;
- tratamento explícito de ambiguidade e casos sem cobertura.
Portanto, sim: **classificação e rule tables são possíveis**, mas a tarefa precisa ser delimitada. A combinação mais promissora é um tradutor lexical contextual, com **WordNet para candidatos de sentido**, **FreeDict para equivalentes**, e regras explícitas para ranking e classificação em um domínio escolhido.
---
Sim. Além do **FreeDict eng–pt** e do **WordNet inglês**, há fontes úteis para ampliar cobertura lexical, encontrar exemplos de tradução e treinar ou avaliar componentes. A ressalva central — também destacada no relatório *relatorio-tecnologias-pln-simbolico.pdf* — é que **software aberto não significa que todos os dados usados por ele tenham licença aberta**.
| Fonte | O que pode fornecer | Licença / cuidado |
|---|---|---|
| **OpenWordnet-PT** | Relações semânticas para português; pode complementar o WordNet inglês | O projeto informa licença **CC BY 4.0**, com atribuição. [Repositório](http://github.com/own-pt/openWordnet-PT/) |
| **Open Multilingual Wordnet (OMW)** | Wordnets em várias línguas, úteis para ligar sentidos entre idiomas | As licenças variam conforme a wordnet incluída. Verifique a licença do recurso específico antes de integrar ou redistribuir. [Projeto](https://github.com/omwn/omw-data) |
| **Tatoeba / OPUS** | Frases alinhadas em inglês e português, úteis para exemplos, testes e protótipos | Tatoeba tem conteúdo sob **CC BY 2.0 FR** e parte sob **CC0**; confira a licença por frase/conjunto e preserve atribuições. OPUS agrega corpora de terceiros, portanto não há uma única licença para todo o catálogo. [Tatoeba](https://tatoeba.org/en/downloads) · [OPUS](https://opus.nlpl.eu/) |
| **ParaCrawl** | Corpus paralelo extraído da web, potencialmente grande para experimentos de tradução | A licença associada ao pacote não necessariamente cobre os textos originais de terceiros. Não presumiria que todo o conteúdo pode ser redistribuído num produto comercial sem checagem. [ParaCrawl](https://www.paracrawl.eu/) |
| **Universal Dependencies** | Treebanks anotados para análise sintática; úteis para parsers e avaliação | A licença varia **por treebank**; consulte a ficha do conjunto específico. [Licenças UD](https://github.com/UniversalDependencies/LICENSE/blob/master/license-ud-2.9.html) |
| **Wiktionary** | Definições, traduções e informação lexical extraível | Em geral, conteúdo sob **CC BY-SA**, com exigências de atribuição e compartilhamento pela mesma licença para certos derivados. Verifique as condições atuais e o dump usado. [Wiktionary: corpora](https://en.wiktionary.org/wiki/Wiktionary:Corpora) |
### O que eu priorizaria
1. **OpenWordnet-PT + WordNet inglês/OMW** para sentidos e relações semânticas.
2. **Tatoeba** para exemplos bilíngues pequenos, prototipagem e testes — respeitando atribuição e licença por dado.
3. **Um corpus específico do OPUS** somente depois de conferir a licença daquele corpus, não apenas a página do agregador.
4. **UD-English e UD-Portuguese-Bosque** para sintaxe, verificando a licença de cada treebank; como observa o relatório, o Bosque é útil para análise sintática, mas não é por si só um dicionário de traduções.
Para um sistema comercial ou redistribuído, mantenha um **manifesto de dados** com nome, versão, URL, licença, atribuição exigida e se a licença cobre os textos ou apenas o empacotamento. Em especial, trate **CC BY-SA** e corpora web como itens para revisão jurídica antes de incorporar dados ao produto.
---
````

### ⚡ [Dionísio] `doxoade/research/language/intern_registry.md`
- **Complexity:** 16 | **Status:** stable_md
- **Functions:** 2026.12.14 — E29 — JSONL_OUT não declarado no topo do Cap 2, 2026.12.14 — E30 — Baseline eng-por desatualizado (sem strip_accents_lemma), 2026.12.14 — E29 (FECHADO) — JSONL_OUT não declarado, 2026.12.14 — E30 (FECHADO) — Baseline eng-por desatualizado, 2026.12.14 — E31 — UNIQUE em (lemma_norm, lang) quebrou com duplicatas, 2026.12.14 — E32 — UNIQUE em (src, dst, type) quebrou com synonym duplicada, 2026.12.15 — E31 (FECHADO) — UNIQUE nodes quebrou com duplicatas, 2026.12.15 — E32 (FECHADO) — UNIQUE edges quebrou com synonym duplicada, 2026.12.15 — DÍVIDA — Synonym perde "força" da relação, 2026.12.15 — E33 — syn_dropped removido mas referenciado no log do Cap 5, 2026.12.15 — E33 (FECHADO) — syn_dropped removido mas referenciado, 2026.12.15 (F2.4) — Inferência sobre o grafo (FECHADO), 2026.12.15 (F2.4) — Inferência sobre o grafo (FECHADO), 2026.12.15 — DÍVIDA — Duas cópias do language_repository, 2026.12.15 — DÍVIDA — Duas cópias do language_repository, 2026.12.15 — E34 — POS do FreeDict não discrimina traduções

```markdown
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
```

### ⚡ [Dionísio] `doxoade/research/language/research_log.md`
- **Complexity:** 27 | **Status:** stable_md
- **Functions:** Research Log — language/ (FreeDict eng-por), 2026.12.08 — Capítulo 0: Probe & Extract (concluído), 2026.12.08 — Capítulo 1: Parser TEI (concluído), 2026.12.08 — Capítulo 1: Parser TEI (FECHADO), 2026.12.08 — Capítulo 2: Normalização (FECHADO), 2026.12.08 — Capítulo 3: Índice SQLite (em revisão), 2026.12.08 (revisão) — Cap 2 reaberto: reversão P2, 2026.12.08 (revisão) — Cap 3 reaberto: P2, 2026.12.08 — Capítulo 2: Normalização (FECHADO, revisão P2), 2026.12.08 — Capítulo 3: Índice SQLite (FECHADO, revisão P2), 2026.12.08 — Capítulo 4: Validação por âncoras (FECHADO), 2026.12.08 — FASE 1 CONCLUÍDA, 2026.12.09 (F2.A.2) — Cap 1 parametrizado + auto-detecção de <extent>, 2026.12.09 (F2.A.3) — Cap 2 parametrizado, 2026.12.09 (F2.A.3) — Cap 2 parametrizado + strip_accents por idioma (FECHADO), 2026.12.09 (F2.A.4) — Cap 3 parametrizado + lang por idioma (FECHADO), 2026.12.09 (F2.A.5) — Cap 4 parametrizado + âncoras PT (FECHADO após patch), 2026.12.09 (F2.A.5) — Cap 4 parametrizado + âncoras PT (FECHADO), 2026.12.11 (F2.A.6) — Baseline no Cap 4 (FECHADO), 2026.12.14 (F2.B) — Regressão cruzada consolidada (FECHADO)

```markdown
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
```

### ⚡ [Hades] `doxoade/research/language/scripts/00_probe_and_extract.py`
- **Complexity:** 46 | **Status:** stable
- **Functions:** safe_print, log, extract_tarball, detect_bom, detect_line_endings, validate_utf8, classify_format, walk_files, pick_primary, validate_report_schema, check_log, run_selftest, parse_args, resolve_paths, main
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import json
import re
import subprocess
import sys
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"
DEFAULT_TARBALL = ROOT / "freedict-eng-por-0.3.src.tar.xz"
DEFAULT_SRC_DIR = BUILD / "src" / "eng-por"
DEFAULT_REPORT = BUILD / "probe_report.json"
TARBALL = DEFAULT_TARBALL
SRC_DIR = DEFAULT_SRC_DIR
REPORT = DEFAULT_REPORT
LOG = LOG_DIR / "00_probe.log"
BOM_UTF8 = b"\xef\xbb\xbf"
VALID_FORMATS = {"xml_tei", "xml_other", "binary", "unknown"}
MIN_LOG_LINES = 5
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    safe_print(line)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(line + "\n")
def extract_tarball() -> dict:
    SRC_DIR.mkdir(parents=True, exist_ok=True)
    if not TARBALL.exists(): return {"ok": False, "mode": "none", "error": f"missing {TARBALL}"}
    try:
        with tarfile.open(TARBALL, "r:xz") as tf:
            members = tf.getnames()
            try: tf.extractall(SRC_DIR, filter="data")
            except TypeError: tf.extractall(SRC_DIR)  
        return {"ok": True, "mode": "tarfile", "members": members}
    except Exception as e: log(f"[WARN] tarfile falhou ({type(e).__name__}: {e}). Tentando Plano B (bsdtar).")
    try:
        r = subprocess.run(
            ["tar", "-xf", str(TARBALL), "-C", str(SRC_DIR)],
            capture_output=True, text=True, timeout=60,
        )
        if r.returncode == 0: return {"ok": True, "mode": "bsdtar", "members": None}
        return {"ok": False, "mode": "bsdtar", "error": r.stderr.strip()}
    except Exception as e: return {"ok": False, "mode": "bsdtar", "error": f"{type(e).__name__}: {e}"}
def detect_bom(path: Path) -> bool:
    with open(path, "rb") as f: return f.read(3) == BOM_UTF8
def detect_line_endings(path: Path) -> dict:
    with open(path, "rb") as f: data = f.read()
    crlf = data.count(b"\r\n")
    lf_only = data.count(b"\n") - crlf
    cr_only = data.count(b"\r") - crlf
    return {"crlf": crlf, "lf": lf_only, "cr": cr_only,
            "dominant": "crlf" if crlf >= lf_only and crlf >= cr_only and crlf > 0
                        else ("cr" if cr_only > lf_only and cr_only > 0 else "lf")}
def validate_utf8(path: Path) -> dict:
    try:
        with open(path, "rb") as f: data = f.read()
        data.decode("utf-8", errors="strict")
        return {"ok": True, "bytes": len(data)}
    except UnicodeDecodeError as e:
        return {"ok": False, "bytes": None,
                "error": f"{e.reason} at byte {e.start}"}
def classify_format(path: Path) -> tuple[str, list[str]]:
    try: text = path.read_text(encoding="utf-8", errors="replace")
    except Exception: return "binary", []
    head = text[:2000]
    sample = head.splitlines()[:50]
    if re.search(r"<TEI\b", head, re.I): return "xml_tei", sample
    if re.search(r"<entry\b", head, re.I): return "xml_other", sample
    if "\x00" in head: return "binary", []
    return "unknown", sample
def walk_files() -> list[Path]: return sorted(p for p in SRC_DIR.rglob("*") if p.is_file())
def pick_primary(files: list[Path]) -> Path | None:
    if not files: return None
    xml_like = [f for f in files if f.suffix.lower() in {".xml", ".tei", ".dict"}]
    pool = xml_like or files
    return max(pool, key=lambda f: f.stat().st_size)
def validate_report_schema(report: dict) -> list[str]:
    fails = []
    required = {"timestamp", "source_tarball", "source_bytes",
                "extraction", "files_count", "primary_file",
                "format", "files"}
    for k in required:
        if k not in report: fails.append(f"missing key: {k}")
    if "extraction" in report and not isinstance(report["extraction"].get("ok"), bool): fails.append("extraction.ok must be bool")
    if report.get("format") not in VALID_FORMATS: fails.append(f"format {report.get('format')!r} not in {VALID_FORMATS}")
    if "files" in report:
        if not isinstance(report["files"], list) or len(report["files"]) != report.get("files_count"): fails.append("files_count mismatch with len(files)")
        for i, f in enumerate(report["files"]):
            for k in ("path", "size", "bom_utf8", "line_endings", "primary"):
                if k not in f: fails.append(f"files[{i}] missing {k}")
            if not isinstance(f.get("bom_utf8"), bool): fails.append(f"files[{i}].bom_utf8 must be bool")
            if "line_endings" in f:
                le = f["line_endings"]
                if le.get("dominant") not in {"crlf", "lf", "cr"}: fails.append(f"files[{i}].line_endings.dominant invalid")
    if report.get("primary_file"):
        prim = [f for f in report.get("files", []) if f.get("primary")]
        if len(prim) != 1: fails.append(f"expected exactly 1 primary file, got {len(prim)}")
        elif "utf8" in prim[0] and not isinstance(prim[0]["utf8"].get("ok"), bool): fails.append("primary.utf8.ok must be bool")
    return fails
def check_log(log_path: Path, min_lines: int) -> list[str]:
    fails = []
    if not log_path.exists(): return [f"log missing: {log_path}"]
    text = log_path.read_text(encoding="utf-8", errors="replace")
    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) < min_lines: fails.append(f"log has {len(lines)} lines, expected >= {min_lines}")
    if "Traceback" in text: fails.append("log contains Traceback")
    if "[ER]" in text: fails.append("log contains [ER]")
    if "[OK]" not in text: fails.append("log missing [OK] marker")
    return fails
def run_selftest() -> int:
    safe_print("[SELFTEST] Validando probe_report.json e log...")
    if not REPORT.exists():
        safe_print(f"[SELFTEST FAIL] relatório ausente: {REPORT}")
        return 2
    try: report = json.loads(REPORT.read_text(encoding="utf-8"))
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] JSON inválido: {type(e).__name__}: {e}")
        return 2
    fails = validate_report_schema(report)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails: safe_print(f"  - {f}")
        return 2
    safe_print(f"[SELFTEST OK] format={report['format']} "
               f"files={report['files_count']} primary={report['primary_file']}")
    return 0
def parse_args(argv: list[str]) -> dict:
    opts = {
        "tarball": None,
        "src": None,
        "report": None,
        "selftest": False,
    }
    for a in argv[1:]:
        if a == "--selftest": opts["selftest"] = True
        elif a.startswith("--tarball="): opts["tarball"] = a.split("=", 1)[1]
        elif a.startswith("--src="): opts["src"] = a.split("=", 1)[1]
        elif a.startswith("--report="): opts["report"] = a.split("=", 1)[1]
        else: safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts
def resolve_paths(opts: dict) -> None:
    global TARBALL, SRC_DIR, REPORT
    if opts.get("tarball"): TARBALL = Path(opts["tarball"]).resolve()
    if opts.get("src"): SRC_DIR = Path(opts["src"]).resolve()
    if opts.get("report"): REPORT = Path(opts["report"]).resolve()
def main() -> int:
    opts = parse_args(sys.argv)
    if opts["selftest"]:
        resolve_paths(opts)  
        return run_selftest()
    resolve_paths(opts)
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists(): LOG.unlink()
    log("=== Capítulo 0 — Probe & Extract ===")
    log(f"[CONFIG] tarball={TARBALL}")
    log(f"[CONFIG] src_dir={SRC_DIR}")
    log(f"[CONFIG] report={REPORT}")
    log(f"Fonte: {TARBALL} ({TARBALL.stat().st_size if TARBALL.exists() else 'MISSING'} bytes)")
    extraction = extract_tarball()
    log(f"Extração: ok={extraction['ok']} mode={extraction['mode']}")
    if not extraction["ok"]:
        report = {"status": "extract_failed", "extraction": extraction,
                  "timestamp": datetime.now(timezone.utc).isoformat()}
        REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        log("[ER] Extração falhou.")
        return 1
    files = walk_files()
    log(f"Arquivos extraídos: {len(files)}")
    primary = pick_primary(files)
    file_reports = []
    for f in files:
        rel = str(f.relative_to(SRC_DIR))
        entry = {
            "path": rel,
            "size": f.stat().st_size,
            "bom_utf8": detect_bom(f),
            "line_endings": detect_line_endings(f),
            "primary": (f == primary),
        }
        if f == primary:
            entry["utf8"] = validate_utf8(f)
            entry["format"], entry["sample_lines"] = classify_format(f)
        file_reports.append(entry)
    fmt = next((e["format"] for e in file_reports if e.get("primary")), "unknown")
    log(f"Arquivo principal: {primary.relative_to(SRC_DIR) if primary else 'nenhum'} | formato={fmt}")
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "elapsed_s": round(time.time() - start, 3),
        "source_tarball": TARBALL.name,
        "source_bytes": TARBALL.stat().st_size,
        "extraction": extraction,
        "files_count": len(files),
        "primary_file": str(primary.relative_to(SRC_DIR)) if primary else None,
        "format": fmt,
        "files": file_reports,
    }
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    log(f"[OK] Relatório em {REPORT}")
    fails = validate_report_schema(report)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações detectadas:")
        for f in fails: safe_print(f"  - {f}")
        return 2
    if fmt == "binary": log("[WARN] Formato binário — Capítulo 1 assume Plano C.")
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/01_parse_source.py`
- **Complexity:** 72 | **Status:** stable
- **Functions:** safe_print, log, lname, find_tei, text_of, parse_entry, parse_args, resolve_paths, run_parse, validate_report_schema, check_jsonl, check_log, run_selftest, main
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import json
import random
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"
DEFAULT_SRC_ROOT = BUILD / "src"
DEFAULT_JSONL = BUILD / "records.jsonl"
DEFAULT_REPORT = BUILD / "extraction_report.json"
SRC_ROOT = DEFAULT_SRC_ROOT
JSONL = DEFAULT_JSONL
REPORT = DEFAULT_REPORT
LOG = LOG_DIR / "01_parse.log"
HEADWORDS_DECLARED_FALLBACK = 15766
DIVERGENCE_TOL = 0.05
N_FIRST_SAMPLES = 10
N_RANDOM_SAMPLES = 10
RANDOM_SEED = 42
MIN_LOG_LINES = 5
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    safe_print(line)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(line + "\n")
def lname(tag: str) -> str:
    return tag.split("}")[-1] if "}" in tag else tag
def find_tei(src_root: Path | None = None) -> Path | None:
    root = src_root or SRC_ROOT
    candidates = sorted(root.rglob("*.tei")) + sorted(root.rglob("*.xml"))
    if not candidates: return None
    teis = [p for p in candidates if p.suffix.lower() == ".tei"]
    pool = teis or candidates
    return max(pool, key=lambda p: p.stat().st_size)
def text_of(elem) -> str | None:
    if elem is None or elem.text is None: return None
    t = elem.text.strip()
    return t or None
def parse_entry(entry) -> dict:
    lemma = None
    pron = None
    for form in entry:
        if lname(form.tag) == "form":
            for child in form:
                ln = lname(child.tag)
                if ln == "orth" and lemma is None: lemma = text_of(child)
                elif ln == "pron" and pron is None: pron = text_of(child)
            if lemma is not None: break
    pos = None
    for g in entry:
        if lname(g.tag) == "gramGrp":
            for child in g:
                if lname(child.tag) == "pos":
                    pos = text_of(child)
                    break
            if pos is not None: break
    senses = []
    translations_flat = []
    sense_idx = 0
    for child in entry:
        if lname(child.tag) != "sense": continue
        sense_n = child.get("n")
        trans = []
        for cit in child:
            if lname(cit.tag) == "cit" and cit.get("type") == "trans":
                for q in cit:
                    if lname(q.tag) == "quote":
                        t = text_of(q)
                        if t: trans.append(t)
        if trans:
            senses.append({"index": sense_idx, "n": sense_n, "translations": trans})
            for t in trans:
                translations_flat.append({"sense_index": sense_idx,
                                          "sense_n": sense_n,
                                          "text": t})
        sense_idx += 1
    return {
        "lemma": lemma,
        "pron": pron,
        "pos": pos,
        "senses": senses,
        "translations_flat": translations_flat,
    }
def parse_args(argv: list[str]) -> dict:
    opts = {"src": None, "jsonl": None, "report": None, "selftest": False}
    for a in argv[1:]:
        if a == "--selftest": opts["selftest"] = True
        elif a.startswith("--src="): opts["src"] = a.split("=", 1)[1]
        elif a.startswith("--jsonl="): opts["jsonl"] = a.split("=", 1)[1]
        elif a.startswith("--report="): opts["report"] = a.split("=", 1)[1]
        else: safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts
def resolve_paths(opts: dict) -> None:
    global SRC_ROOT, JSONL, REPORT
    if opts.get("src"): SRC_ROOT = Path(opts["src"]).resolve()
    if opts.get("jsonl"): JSONL = Path(opts["jsonl"]).resolve()
    if opts.get("report"): REPORT = Path(opts["report"]).resolve()
def run_parse() -> int:
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists(): LOG.unlink()
    log("=== Capítulo 1 — Parser TEI ===")
    log(f"[CONFIG] src_root={SRC_ROOT}")
    log(f"[CONFIG] jsonl={JSONL}")
    log(f"[CONFIG] report={REPORT}")
    tei = find_tei()
    if tei is None:
        log(f"[ER] Nenhum .tei/.xml em {SRC_ROOT}")
        return 1
    log(f"Fonte: {tei} ({tei.stat().st_size} bytes)")
    errors: list[dict] = []
    samples_first: list[dict] = []
    samples_random_pool: list[dict] = []
    entries_total = 0
    entries_no_trans = 0
    entries_multi_in_sense = 0
    entries_multi_any = 0
    lemmas = set()
    trans_total = 0
    rng = random.Random(RANDOM_SEED)
    headwords_from_tei = None
    headwords_declared = HEADWORDS_DECLARED_FALLBACK
    JSONL.parent.mkdir(parents=True, exist_ok=True)
    with open(JSONL, "w", encoding="utf-8") as fout:
        try:
            context = ET.iterparse(str(tei), events=("end",))
            for _event, elem in context:
                if headwords_from_tei is None and lname(elem.tag) == "extent":
                    if elem.text:
                        m = re.search(r"(\d[\d,]*)\s+headwords?", elem.text, re.I)
                        if m:
                            headwords_from_tei = int(m.group(1).replace(",", ""))
                            headwords_declared = headwords_from_tei
                    elem.clear()
                    continue
                if lname(elem.tag) != "entry": continue
                entries_total += 1
                try: rec = parse_entry(elem)
                except Exception as e:
                    errors.append({
                        "index": entries_total - 1,
                        "exc_type": type(e).__name__,
                        "msg": str(e),
                    })
                    elem.clear()
                    continue
                if not rec["lemma"]:
                    errors.append({"index": entries_total - 1,
                                   "exc_type": "MissingLemma",
                                   "msg": "entry without <form><orth>"})
                    elem.clear()
                    continue
                lemmas.add(rec["lemma"])
                trans_count = len(rec["translations_flat"])
                trans_total += trans_count
                if trans_count == 0: entries_no_trans += 1
                if any(len(s["translations"]) > 1 for s in rec["senses"]): entries_multi_in_sense += 1
                if trans_count > 1: entries_multi_any += 1
                if len(samples_first) < N_FIRST_SAMPLES: samples_first.append(rec)
                else:
                    if len(samples_random_pool) < N_RANDOM_SAMPLES: samples_random_pool.append(rec)
                    else:
                        j = rng.randint(0, entries_total - 1)
                        if j < N_RANDOM_SAMPLES: samples_random_pool[j] = rec
                fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                elem.clear()
        except ET.ParseError as e:
            log(f"[ER] ParseError fatal: {e}")
            return 1
    elapsed = time.time() - start
    log(f"Entradas processadas: {entries_total}")
    log(f"Lemas únicos: {len(lemmas)}")
    log(f"Traduções totais: {trans_total}")
    log(f"Entradas sem tradução: {entries_no_trans}")
    log(f"Entradas com múltiplas traduções em uma sense: {entries_multi_in_sense}")
    log(f"Entradas com múltiplas traduções no total: {entries_multi_any}")
    log(f"Erros: {len(errors)}")
    divergence = (abs(entries_total - headwords_declared) / headwords_declared
                  if headwords_declared else 0.0)
    divergence_warn = (headwords_from_tei is not None
                       and divergence > DIVERGENCE_TOL)
    if divergence_warn:
        log(f"[WARN] Divergência de headwords: {divergence*100:.2f}% "
            f"({entries_total} vs {headwords_declared})")
    if entries_no_trans > 0: log(f"[WARN] {entries_no_trans} entradas sem tradução (esperado 0 pela sonda)")
    if entries_multi_in_sense > entries_multi_any: log(f"[WARN] multi_in_sense ({entries_multi_in_sense}) > multi_any ({entries_multi_any})")
    all_samples = samples_first + samples_random_pool
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "elapsed_s": round(elapsed, 3),
        "config": {
            "src_root": str(SRC_ROOT),
            "jsonl": str(JSONL),
            "report": str(REPORT),
        },
        "source_file": str(tei.relative_to(ROOT)),
        "source_bytes": tei.stat().st_size,
        "headwords_declared": headwords_declared,
        "headwords_source": ("tei_extent" if headwords_from_tei is not None
                             else "fallback_constant"),
        "entries_total": entries_total,
        "lemmas_unique": len(lemmas),
        "translations_total": trans_total,
        "entries_no_trans": entries_no_trans,
        "entries_multi_trans_in_sense": entries_multi_in_sense,
        "entries_multi_trans_any": entries_multi_any,
        "divergence_pct": round(divergence * 100, 4),
        "divergence_warn": divergence_warn,
        "jsonl_path": str(JSONL.relative_to(ROOT)),
        "jsonl_lines": entries_total,
        "errors": errors,
        "samples": all_samples,
        "observations": {
            "pron_present": any(s.get("pron") for s in all_samples),
            "namespace_stripped": True,
        },
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    log(f"[OK] Relatório: {REPORT}")
    log(f"[OK] JSONL: {JSONL} ({entries_total} linhas)")
    fails = validate_report_schema(report)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações:")
        for f in fails: safe_print(f"  - {f}")
        return 2
    return 0
def validate_report_schema(report: dict) -> list[str]:
    fails = []
    required = {
        "timestamp", "config", "source_file", "source_bytes",
        "headwords_declared", "headwords_source",
        "entries_total", "lemmas_unique", "translations_total",
        "divergence_pct", "jsonl_path", "jsonl_lines",
        "errors", "samples",
    }
    for k in required:
        if k not in report: fails.append(f"missing key: {k}")
    if report.get("headwords_source") not in ("tei_extent", "fallback_constant"): fails.append("headwords_source invalid")
    if report.get("entries_total", 0) <= 0: fails.append("entries_total must be > 0")
    if report.get("lemmas_unique", 0) > report.get("entries_total", 0): fails.append("lemmas_unique > entries_total")
    if report.get("entries_no_trans", 0) != 0: fails.append(f"entries_no_trans={report.get('entries_no_trans')} (esperado 0)")
    if not isinstance(report.get("errors"), list): fails.append("errors must be list")
    if len(report.get("samples", [])) != (N_FIRST_SAMPLES + N_RANDOM_SAMPLES):
        fails.append(f"samples count {len(report.get('samples', []))} != "
                     f"{N_FIRST_SAMPLES + N_RANDOM_SAMPLES}")
    if report.get("jsonl_lines", -1) != report.get("entries_total", -2): fails.append("jsonl_lines != entries_total")
    return fails
def check_jsonl(path: Path, expected_lines: int) -> list[str]:
    fails = []
    if not path.exists(): return [f"jsonl missing: {path}"]
    with open(path, "r", encoding="utf-8") as f:
        count = 0
        for line in f:
            count += 1
            if not line.strip():
                fails.append(f"empty line at {count}")
                break
    if count != expected_lines: fails.append(f"jsonl lines {count} != expected {expected_lines}")
    return fails
def check_log(log_path: Path, min_lines: int) -> list[str]:
    fails = []
    if not log_path.exists(): return [f"log missing: {log_path}"]
    text = log_path.read_text(encoding="utf-8", errors="replace")
    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) < min_lines: fails.append(f"log has {len(lines)} lines, expected >= {min_lines}")
    if "Traceback" in text: fails.append("log contains Traceback")
    if "[ER]" in text: fails.append("log contains [ER]")
    if "[OK]" not in text: fails.append("log missing [OK] marker")
    return fails
def run_selftest() -> int:
    safe_print("[SELFTEST] Validando extraction_report.json e records.jsonl...")
    if not REPORT.exists():
        safe_print(f"[SELFTEST FAIL] relatório ausente: {REPORT}")
        return 2
    try: report = json.loads(REPORT.read_text(encoding="utf-8"))
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] JSON inválido: {type(e).__name__}: {e}")
        return 2
    fails = validate_report_schema(report)
    fails += check_jsonl(JSONL, report.get("jsonl_lines", -1))
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails: safe_print(f"  - {f}")
        return 2
    safe_print(f"[SELFTEST OK] entries={report['entries_total']} "
               f"lemmas={report['lemmas_unique']} "
               f"trans={report['translations_total']} "
               f"jsonl={report['jsonl_lines']} "
               f"headwords_src={report['headwords_source']}")
    return 0
def main() -> int:
    opts = parse_args(sys.argv)
    resolve_paths(opts)
    if opts["selftest"]: return run_selftest()
    return run_parse()
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/02_normalize.py`
- **Complexity:** 68 | **Status:** stable
- **Functions:** safe_print, log, validate_utf8, normalize, normalize_translation, normalize_record, parse_args, resolve_paths, run_normalize, validate_report_schema, check_jsonl, check_log, check_baseline, run_selftest, main
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import json
import re
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"
DEFAULT_JSONL_IN = BUILD / "records.jsonl"
DEFAULT_JSONL_OUT = BUILD / "records_normalized.jsonl"
DEFAULT_REPORT = BUILD / "normalize_report.json"
DEFAULT_BASELINE = BUILD / "baseline.json"
JSONL_IN = DEFAULT_JSONL_IN
JSONL_OUT = DEFAULT_JSONL_OUT
REPORT = DEFAULT_REPORT
BASELINE = DEFAULT_BASELINE
LOG = LOG_DIR / "02_normalize.log"
PUNCT_ONLY_RE = re.compile(r"^[\W_]+$", re.UNICODE)
MULTI_WS_RE = re.compile(r"\s+", re.UNICODE)
MIN_LOG_LINES = 5
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    safe_print(line)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(line + "\n")
def validate_utf8(s: str) -> bool:
    try:
        s.encode("utf-8", errors="strict")
        return True
    except UnicodeEncodeError: return False
def normalize(s: str | None, strip_accents: bool = True) -> tuple[str | None, str | None]:
    if s is None: return None, "null"
    if not isinstance(s, str): return None, f"not_str:{type(s).__name__}"
    if not validate_utf8(s): return None, "invalid_utf8"
    t = MULTI_WS_RE.sub(" ", s.strip())
    if not t: return None, "empty"
    if PUNCT_ONLY_RE.match(t): return None, "punct_only"
    if strip_accents:
        nfkd = unicodedata.normalize("NFKD", t)
        stripped = "".join(c for c in nfkd if not unicodedata.combining(c))
    else: stripped = t
    stripped = MULTI_WS_RE.sub(" ", stripped.strip())
    if not stripped: return None, "empty_after_norm"
    return stripped, None
def normalize_translation(s: str | None) -> tuple[str | None, str | None]:
    norm, reason = normalize(s, strip_accents=True)
    if norm is None: return None, reason
    cf = norm.casefold()
    nfkd = unicodedata.normalize("NFKD", cf)
    stripped = "".join(c for c in nfkd if not unicodedata.combining(c))
    stripped = MULTI_WS_RE.sub(" ", stripped.strip())
    return (stripped or None), (None if stripped else "empty_after_norm")
def normalize_record(rec: dict, rejections: list[dict], idx: int,
                     strip_accents_lemma: bool = True) -> dict:
    out = dict(rec)
    out["lemma_norm"], reason = normalize(rec.get("lemma"),
                                          strip_accents=strip_accents_lemma)
    if reason:
        rejections.append({"index": idx, "field": "lemma",
                           "value": rec.get("lemma"), "reason": reason})
    out["pos_norm"] = rec.get("pos")
    new_senses = []
    for s in rec.get("senses", []):
        ns = dict(s)
        norms = []
        for j, t in enumerate(s.get("translations", [])):
            n, reason = normalize_translation(t)
            norms.append(n)
            if reason:
                rejections.append({"index": idx,
                                   "field": f"senses[{s.get('index')}].translations[{j}]",
                                   "value": t, "reason": reason})
        ns["translations_norm"] = norms
        new_senses.append(ns)
    out["senses"] = new_senses
    new_flat = []
    for j, tf in enumerate(rec.get("translations_flat", [])):
        nf = dict(tf)
        n, reason = normalize_translation(tf.get("text"))
        nf["norm"] = n
        if reason:
            rejections.append({"index": idx,
                               "field": f"translations_flat[{j}]",
                               "value": tf.get("text"), "reason": reason})
        new_flat.append(nf)
    out["translations_flat"] = new_flat
    return out
def parse_args(argv: list[str]) -> dict:
    opts = {
        "input": None, "output": None, "report": None, "baseline": None,
        "strip_accents_lemma": True,
        "selftest": False, "selftest_baseline": False,
    }
    for a in argv[1:]:
        if a == "--selftest": opts["selftest"] = True
        elif a == "--selftest-baseline": opts["selftest_baseline"] = True
        elif a.startswith("--input="): opts["input"] = a.split("=", 1)[1]
        elif a.startswith("--output="): opts["output"] = a.split("=", 1)[1]
        elif a.startswith("--report="): opts["report"] = a.split("=", 1)[1]
        elif a.startswith("--baseline="): opts["baseline"] = a.split("=", 1)[1]
        elif a.startswith("--strip-accents-lemma="):
            v = a.split("=", 1)[1].strip().lower()
            if v in ("true", "1", "yes"): opts["strip_accents_lemma"] = True
            elif v in ("false", "0", "no"): opts["strip_accents_lemma"] = False
            else: safe_print(f"[WARN] --strip-accents-lemma inválido: {v}; usando true")
        else: safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts
def resolve_paths(opts: dict) -> None:
    global JSONL_IN, JSONL_OUT, REPORT, BASELINE
    if opts.get("input"): JSONL_IN = Path(opts["input"]).resolve()
    if opts.get("output"): JSONL_OUT = Path(opts["output"]).resolve()
    if opts.get("report"): REPORT = Path(opts["report"]).resolve()
    if opts.get("baseline"): BASELINE = Path(opts["baseline"]).resolve()
def run_normalize(strip_accents_lemma: bool) -> int:
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists(): LOG.unlink()
    log("=== Capítulo 2 — Normalização ===")
    log(f"[CONFIG] input={JSONL_IN}")
    log(f"[CONFIG] output={JSONL_OUT}")
    log(f"[CONFIG] report={REPORT}")
    log(f"[CONFIG] baseline={BASELINE}")
    log(f"[CONFIG] strip_accents_lemma={strip_accents_lemma}")
    if not JSONL_IN.exists():
        log(f"[ER] JSONL de entrada ausente: {JSONL_IN}")
        return 1
    log(f"Entrada: {JSONL_IN}")
    records_in = 0
    records_out = 0
    rejected_records = []
    rejections_field = []
    lemmas_norm_set = set()
    trans_norm_total = 0
    trans_norm_null = 0
    JSONL_OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(JSONL_IN, "r", encoding="utf-8") as fin, \
         open(JSONL_OUT, "w", encoding="utf-8") as fout:
        for line in fin:
            if not line.strip(): continue
            records_in += 1
            idx = records_in - 1
            try: rec = json.loads(line)
            except json.JSONDecodeError as e:
                rejections_field.append({"index": idx, "field": "<line>",
                                         "value": line[:80], "reason": f"json:{e}"})
                continue
            try:
                nrec = normalize_record(rec, rejections_field, idx,
                                        strip_accents_lemma=strip_accents_lemma)
            except Exception as e:
                rejections_field.append({"index": idx, "field": "<record>",
                                         "value": rec.get("lemma"),
                                         "reason": f"exc:{type(e).__name__}:{e}"})
                continue
            if nrec.get("lemma_norm") is None:
                rejected_records.append({"index": idx, "lemma": rec.get("lemma"),
                                         "reason": "lemma_norm_null"})
            else: lemmas_norm_set.add(nrec["lemma_norm"])
            for tf in nrec.get("translations_flat", []):
                trans_norm_total += 1
                if tf.get("norm") is None: trans_norm_null += 1
            fout.write(json.dumps(nrec, ensure_ascii=False) + "\n")
            records_out += 1
    elapsed = time.time() - start
    log(f"Registros entrada: {records_in}")
    log(f"Registros saída:   {records_out}")
    log(f"Lemas norm únicos: {len(lemmas_norm_set)}")
    log(f"Traduções norm:    {trans_norm_total} (null={trans_norm_null})")
    log(f"Rejeições de campo: {len(rejections_field)}")
    log(f"Registros com lema rejeitado: {len(rejected_records)}")
    reject_rate = len(rejections_field) / max(trans_norm_total, 1)
    if reject_rate > 0.02:
        log(f"[WARN] taxa de rejeição de campo {reject_rate*100:.2f}% > 2% "
            f"— pausar para revisão humana (Plano B)")
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "elapsed_s": round(elapsed, 3),
        "config": {
            "input": str(JSONL_IN),
            "output": str(JSONL_OUT),
            "report": str(REPORT),
            "baseline": str(BASELINE),
            "strip_accents_lemma": strip_accents_lemma,
        },
        "input": str(JSONL_IN.relative_to(ROOT)),
        "output": str(JSONL_OUT.relative_to(ROOT)),
        "records_in": records_in,
        "records_out": records_out,
        "lemmas_norm_unique": len(lemmas_norm_set),
        "translations_norm_total": trans_norm_total,
        "translations_norm_null": trans_norm_null,
        "field_rejections": len(rejections_field),
        "field_rejection_rate": round(reject_rate, 4),
        "rejected_records": rejected_records[:100],
        "rejected_records_count": len(rejected_records),
        "rejections_sample": rejections_field[:200],
        "rules": {
            "lemma_norm_casefold": False,
            "lemma_norm_strip_accents": strip_accents_lemma,
            "translations_norm_casefold": True,
            "translations_norm_strip_accents": True,
            "multi_ws_collapsed": True,
            "pos_transformed": False,
            "pos_original_preserved": True,
            "pron_untouched": True,
        },
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    baseline = {
        "created": datetime.now(timezone.utc).isoformat(),
        "strip_accents_lemma": strip_accents_lemma,
        "records_in": records_in,
        "records_out": records_out,
        "lemmas_norm_unique": len(lemmas_norm_set),
        "translations_norm_total": trans_norm_total,
        "translations_norm_null": trans_norm_null,
    }
    if not BASELINE.exists():
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        BASELINE.write_text(json.dumps(baseline, indent=2), encoding="utf-8")
        log(f"[OK] Baseline criado: {BASELINE}")
    else: log(f"[INFO] Baseline existente preservado: {BASELINE}")
    log(f"[OK] Relatório: {REPORT}")
    log(f"[OK] JSONL normalizado: {JSONL_OUT} ({records_out} linhas)")
    fails = validate_report_schema(report)
    fails += check_jsonl(JSONL_OUT, records_out)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações:")
        for f in fails: safe_print(f"  - {f}")
        return 2
    return 0
def validate_report_schema(report: dict) -> list[str]:
    fails = []
    required = {"timestamp", "config", "records_in", "records_out",
                "lemmas_norm_unique", "translations_norm_total",
                "translations_norm_null", "field_rejections",
                "rejections_sample", "rules"}
    for k in required:
        if k not in report: fails.append(f"missing key: {k}")
    if report.get("records_in", 0) <= 0: fails.append("records_in must be > 0")
    if report.get("records_out", 0) > report.get("records_in", 0): fails.append("records_out > records_in")
    if report.get("lemmas_norm_unique", 0) > report.get("records_out", 0): fails.append("lemmas_norm_unique > records_out")
    if report.get("translations_norm_total", 0) <= 0: fails.append("translations_norm_total must be > 0")
    rules = report.get("rules", {})
    if rules.get("translations_norm_casefold") is not True: fails.append("rules.translations_norm_casefold must be True")
    if rules.get("lemma_norm_casefold") is not False: fails.append("rules.lemma_norm_casefold must be False")
    if not isinstance(rules.get("lemma_norm_strip_accents"), bool): fails.append("rules.lemma_norm_strip_accents must be bool")
    return fails
def check_jsonl(path: Path, expected_lines: int) -> list[str]:
    fails = []
    if not path.exists(): return [f"jsonl missing: {path}"]
    with open(path, "r", encoding="utf-8") as f:
        count = 0
        for line in f:
            count += 1
            if not line.strip():
                fails.append(f"empty line at {count}")
                break
    if count != expected_lines: fails.append(f"jsonl lines {count} != expected {expected_lines}")
    return fails
def check_log(log_path: Path, min_lines: int) -> list[str]:
    fails = []
    if not log_path.exists(): return [f"log missing: {log_path}"]
    text = log_path.read_text(encoding="utf-8", errors="replace")
    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) < min_lines: fails.append(f"log has {len(lines)} lines, expected >= {min_lines}")
    if "Traceback" in text: fails.append("log contains Traceback")
    if "[ER]" in text: fails.append("log contains [ER]")
    if "[OK]" not in text: fails.append("log missing [OK] marker")
    return fails
def check_baseline(report: dict) -> list[str]:
    fails = []
    if not BASELINE.exists():
        fails.append(f"baseline missing: {BASELINE}")
        return fails
    try: base = json.loads(BASELINE.read_text(encoding="utf-8"))
    except Exception as e: return [f"baseline json inválido: {type(e).__name__}: {e}"]
    for k in ("records_in", "records_out", "lemmas_norm_unique",
              "translations_norm_total", "translations_norm_null"):
        if base.get(k) != report.get(k): fails.append(f"baseline mismatch {k}: {report.get(k)} != {base.get(k)}")
    if base.get("strip_accents_lemma") != report.get("config", {}).get("strip_accents_lemma"):
        fails.append(f"baseline mismatch strip_accents_lemma: "
                     f"{report.get('config', {}).get('strip_accents_lemma')} "
                     f"!= {base.get('strip_accents_lemma')}")
    return fails
def run_selftest(baseline: bool = False) -> int:
    safe_print(f"[SELFTEST] Validando normalize_report.json e JSONL "
               f"{'(modo baseline)' if baseline else '(modo normal)'}...")
    if not REPORT.exists():
        safe_print(f"[SELFTEST FAIL] relatório ausente: {REPORT}")
        return 2
    try: report = json.loads(REPORT.read_text(encoding="utf-8"))
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] JSON inválido: {type(e).__name__}: {e}")
        return 2
    fails = validate_report_schema(report)
    fails += check_jsonl(JSONL_OUT, report.get("records_out", -1))
    fails += check_log(LOG, MIN_LOG_LINES)
    if baseline: fails += check_baseline(report)
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails: safe_print(f"  - {f}")
        return 2
    sa = report.get("config", {}).get("strip_accents_lemma")
    safe_print(f"[SELFTEST OK] in={report['records_in']} out={report['records_out']} "
               f"lemmas_norm={report['lemmas_norm_unique']} "
               f"trans_norm={report['translations_norm_total']} "
               f"null={report['translations_norm_null']} "
               f"strip_accents_lemma={sa}")
    return 0
def main() -> int:
    opts = parse_args(sys.argv)
    resolve_paths(opts)
    if opts["selftest"]: return run_selftest(baseline=False)
    if opts["selftest_baseline"]: return run_selftest(baseline=True)
    return run_normalize(opts["strip_accents_lemma"])
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/03_build_index.py`
- **Complexity:** 65 | **Status:** stable
- **Functions:** safe_print, log, sha256_file, source_name, connect, insert_meta, parse_args, resolve_paths, run_build, _flush, validate_report_schema, check_sqlite_integrity, check_log, check_baseline, run_selftest, main
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import hashlib
import json
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"
DEFAULT_JSONL_IN = BUILD / "records_normalized.jsonl"
DEFAULT_SQLITE = BUILD / "freedict_eng_por.sqlite"
DEFAULT_REPORT = BUILD / "index_report.json"
DEFAULT_BASELINE = BUILD / "baseline_index.json"
DEFAULT_TARBALL = ROOT / "freedict-eng-por-0.3.src.tar.xz"
DEFAULT_LANG_LEMMA = "en"
DEFAULT_LANG_TRANS = "pt"
JSONL_IN = DEFAULT_JSONL_IN
SQLITE = DEFAULT_SQLITE
REPORT = DEFAULT_REPORT
BASELINE = DEFAULT_BASELINE
TARBALL = DEFAULT_TARBALL
LANG_LEMMA = DEFAULT_LANG_LEMMA
LANG_TRANS = DEFAULT_LANG_TRANS
LOG = LOG_DIR / "03_build_index.log"
SCHEMA_VERSION = "1.0-fase1"
MIN_LOG_LINES = 5
DDL = """
CREATE TABLE meta (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
CREATE TABLE lemmas (
  id INTEGER PRIMARY KEY,
  lemma_raw TEXT NOT NULL,
  lemma_norm TEXT NOT NULL,
  lang TEXT NOT NULL DEFAULT 'en',
  pos_norm TEXT,
  pos_raw TEXT,
  pron TEXT,
  meta_json TEXT
);
CREATE INDEX idx_lemmas_norm ON lemmas(lemma_norm);
CREATE INDEX idx_lemmas_raw ON lemmas(lemma_raw);
CREATE TABLE senses (
  id INTEGER PRIMARY KEY,
  lemma_id INTEGER NOT NULL,
  sense_index INTEGER NOT NULL,
  sense_n TEXT,
  FOREIGN KEY (lemma_id) REFERENCES lemmas(id)
);
CREATE INDEX idx_senses_lemma ON senses(lemma_id);
CREATE TABLE translations (
  id INTEGER PRIMARY KEY,
  sense_id INTEGER NOT NULL,
  form TEXT NOT NULL,
  norm TEXT NOT NULL,
  lang TEXT NOT NULL DEFAULT 'pt',
  weight REAL NOT NULL DEFAULT 1.0,
  confidence REAL NOT NULL DEFAULT 1.0,
  source TEXT NOT NULL,
  FOREIGN KEY (sense_id) REFERENCES senses(id)
);
CREATE INDEX idx_trans_norm ON translations(norm);
CREATE INDEX idx_trans_sense ON translations(sense_id);
CREATE TABLE edges (
  id INTEGER PRIMARY KEY,
  src_lemma_id INTEGER NOT NULL,
  dst_text TEXT NOT NULL,
  dst_norm TEXT NOT NULL,
  type TEXT NOT NULL,
  weight REAL NOT NULL DEFAULT 1.0,
  confidence REAL NOT NULL DEFAULT 1.0,
  meta_json TEXT,
  FOREIGN KEY (src_lemma_id) REFERENCES lemmas(id)
);
CREATE INDEX idx_edges_src ON edges(src_lemma_id);
CREATE INDEX idx_edges_dst_norm ON edges(dst_norm);
CREATE INDEX idx_edges_type ON edges(type);
"""
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    safe_print(line)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(line + "\n")
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""): h.update(chunk)
    return h.hexdigest()
def source_name(tarball: Path) -> str:
    s = tarball.name
    for suf in (".src.tar.xz", ".src.tar.gz", ".tar.xz", ".tar.gz", ".tgz", ".zip"):
        if s.endswith(suf): return s[: -len(suf)]
    return tarball.stem
def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(SQLITE))
    conn.execute("PRAGMA foreign_keys = ON")
    try: conn.execute("PRAGMA journal_mode = WAL")
    except sqlite3.DatabaseError as e:
        log(f"[WARN] WAL indisponível ({e}); usando DELETE journal")
        conn.execute("PRAGMA journal_mode = DELETE")
    conn.execute("PRAGMA synchronous = NORMAL")
    return conn
def insert_meta(conn: sqlite3.Connection, items: dict) -> None:
    conn.executemany(
        "INSERT INTO meta(key, value) VALUES (?, ?)",
        [(k, str(v)) for k, v in items.items()],
    )
def parse_args(argv: list[str]) -> dict:
    opts = {
        "input": None, "db": None, "report": None, "baseline": None,
        "tarball": None, "lang_lemma": None, "lang_trans": None,
        "selftest": False, "selftest_baseline": False,
    }
    for a in argv[1:]:
        if a == "--selftest": opts["selftest"] = True
        elif a == "--selftest-baseline": opts["selftest_baseline"] = True
        elif a.startswith("--input="): opts["input"] = a.split("=", 1)[1]
        elif a.startswith("--db="): opts["db"] = a.split("=", 1)[1]
        elif a.startswith("--report="): opts["report"] = a.split("=", 1)[1]
        elif a.startswith("--baseline="): opts["baseline"] = a.split("=", 1)[1]
        elif a.startswith("--tarball="): opts["tarball"] = a.split("=", 1)[1]
        elif a.startswith("--lang-lemma="): opts["lang_lemma"] = a.split("=", 1)[1]
        elif a.startswith("--lang-trans="): opts["lang_trans"] = a.split("=", 1)[1]
        else: safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts
def resolve_paths(opts: dict) -> None:
    global JSONL_IN, SQLITE, REPORT, BASELINE, TARBALL, LANG_LEMMA, LANG_TRANS
    if opts.get("input"): JSONL_IN = Path(opts["input"]).resolve()
    if opts.get("db"): SQLITE = Path(opts["db"]).resolve()
    if opts.get("report"): REPORT = Path(opts["report"]).resolve()
    if opts.get("baseline"): BASELINE = Path(opts["baseline"]).resolve()
    if opts.get("tarball"): TARBALL = Path(opts["tarball"]).resolve()
    if opts.get("lang_lemma"): LANG_LEMMA = opts["lang_lemma"]
    if opts.get("lang_trans"): LANG_TRANS = opts["lang_trans"]
def run_build() -> int:
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists(): LOG.unlink()
    log("=== Capítulo 3 — Índice SQLite ===")
    log(f"[CONFIG] input={JSONL_IN}")
    log(f"[CONFIG] db={SQLITE}")
    log(f"[CONFIG] report={REPORT}")
    log(f"[CONFIG] baseline={BASELINE}")
    log(f"[CONFIG] tarball={TARBALL}")
    log(f"[CONFIG] lang_lemma={LANG_LEMMA} lang_trans={LANG_TRANS}")
    if not JSONL_IN.exists():
        log(f"[ER] JSONL de entrada ausente: {JSONL_IN}")
        return 1
    log(f"Entrada: {JSONL_IN}")
    log(f"Saída:   {SQLITE}")
    if SQLITE.exists():
        SQLITE.unlink()
        log("[INFO] SQLite antigo removido")
    tarball_hash = sha256_file(TARBALL) if TARBALL.exists() else None
    src_name = source_name(TARBALL)
    conn = connect()
    report = None
    try:
        conn.executescript(DDL)
        conn.commit()
        log("[OK] Schema criado")
        lemma_id = 0
        sense_id = 0
        trans_id = 0
        edge_id = 0
        records_in = 0
        lemmas_count = 0
        senses_count = 0
        translations_count = 0
        edges_count = 0
        lemma_norm_seen = {}  
        CHUNK = 5000
        batch_lemmas = []
        batch_senses = []
        batch_trans = []
        batch_edges = []
        with open(JSONL_IN, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip(): continue
                records_in += 1
                rec = json.loads(line)
                lemma_norm = rec.get("lemma_norm")
                if lemma_norm is None: continue
                lemma_id += 1
                lemmas_count += 1
                lemma_norm_seen.setdefault(lemma_norm, set()).add(rec.get("lemma", ""))
                batch_lemmas.append((
                    lemma_id, rec.get("lemma", ""), lemma_norm, LANG_LEMMA,
                    rec.get("pos_norm"),
                    rec.get("pos"),
                    rec.get("pron"),
                    None,
                ))
                for s in rec.get("senses", []):
                    sense_id += 1
                    senses_count += 1
                    batch_senses.append((
                        sense_id, lemma_id, s.get("index", 0), s.get("n"),
                    ))
                    trans_list = s.get("translations", [])
                    norm_list = s.get("translations_norm", [])
                    for j, raw_text in enumerate(trans_list):
                        norm_text = norm_list[j] if j < len(norm_list) else None
                        if norm_text is None: continue
                        trans_id += 1
                        translations_count += 1
                        batch_trans.append((
                            trans_id, sense_id, raw_text, norm_text,
                            LANG_TRANS, 1.0, 1.0, src_name,
                        ))
                        edge_id += 1
                        edges_count += 1
                        batch_edges.append((
                            edge_id, lemma_id, raw_text, norm_text,
                            "direct", 1.0, 1.0, None,
                        ))
                if lemmas_count % CHUNK == 0:
                    _flush(conn, batch_lemmas, batch_senses, batch_trans, batch_edges)
                    batch_lemmas.clear(); batch_senses.clear()
                    batch_trans.clear(); batch_edges.clear()
        _flush(conn, batch_lemmas, batch_senses, batch_trans, batch_edges)
        log(f"Registros lidos: {records_in}")
        log(f"lemmas: {lemmas_count}")
        log(f"senses: {senses_count}")
        log(f"translations: {translations_count}")
        log(f"edges: {edges_count}")
        collisions = sum(1 for raws in lemma_norm_seen.values() if len(raws) > 1)
        log(f"Colisões de lemma_norm: {collisions}")
        if collisions > 0: log(f"[WARN] collisions_count={collisions} (esperado 0 com P2 + strip_accents por idioma)")
        insert_meta(conn, {
            "schema_version": SCHEMA_VERSION,
            "source_tarball": TARBALL.name,
            "source_name": src_name,
            "source_sha256": tarball_hash or "unavailable",
            "source_bytes": TARBALL.stat().st_size if TARBALL.exists() else 0,
            "built_at": datetime.now(timezone.utc).isoformat(),
            "lemmas_count": lemmas_count,
            "senses_count": senses_count,
            "translations_count": translations_count,
            "edges_count": edges_count,
            "collisions_count": collisions,
            "phase": "fase1",
            "edge_types": "direct",
            "lang_lemma": LANG_LEMMA,
            "lang_trans": LANG_TRANS,
        })
        conn.commit()
        log("[OK] Meta gravada")
        elapsed = time.time() - start
        report = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "elapsed_s": round(elapsed, 3),
            "config": {
                "input": str(JSONL_IN),
                "db": str(SQLITE),
                "report": str(REPORT),
                "baseline": str(BASELINE),
                "tarball": str(TARBALL),
                "lang_lemma": LANG_LEMMA,
                "lang_trans": LANG_TRANS,
            },
            "input": str(JSONL_IN.relative_to(ROOT)),
            "output": str(SQLITE.relative_to(ROOT)),
            "sqlite_bytes": SQLITE.stat().st_size,
            "records_in": records_in,
            "lemmas_count": lemmas_count,
            "senses_count": senses_count,
            "translations_count": translations_count,
            "edges_count": edges_count,
            "collisions_count": collisions,
            "schema_version": SCHEMA_VERSION,
            "source_sha256": tarball_hash,
        }
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        log(f"[OK] Relatório: {REPORT}")
        baseline = {
            "created": datetime.now(timezone.utc).isoformat(),
            "lemmas_count": lemmas_count,
            "senses_count": senses_count,
            "translations_count": translations_count,
            "edges_count": edges_count,
            "collisions_count": collisions,
        }
        if not BASELINE.exists():
            BASELINE.parent.mkdir(parents=True, exist_ok=True)
            BASELINE.write_text(json.dumps(baseline, indent=2), encoding="utf-8")
            log(f"[OK] Baseline criado: {BASELINE}")
        else: log(f"[INFO] Baseline existente preservado: {BASELINE}")
    except Exception as e:
        log(f"[ER] Exceção durante build: {type(e).__name__}: {e}")
        try: conn.rollback()
        except Exception: pass
        return 1
    finally: conn.close()
    if report is None:
        log("[ER] report não gerado")
        return 1
    fails = validate_report_schema(report)
    fails += check_sqlite_integrity(SQLITE)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações:")
        for f in fails: safe_print(f"  - {f}")
        return 2
    return 0
def _flush(conn, lemmas, senses, trans, edges):
    if lemmas:
        conn.executemany(
            "INSERT INTO lemmas(id, lemma_raw, lemma_norm, lang, pos_norm, pos_raw, pron, meta_json) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", lemmas)
    if senses:
        conn.executemany(
            "INSERT INTO senses(id, lemma_id, sense_index, sense_n) "
            "VALUES (?, ?, ?, ?)", senses)
    if trans:
        conn.executemany(
            "INSERT INTO translations(id, sense_id, form, norm, lang, weight, confidence, source) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", trans)
    if edges:
        conn.executemany(
            "INSERT INTO edges(id, src_lemma_id, dst_text, dst_norm, type, weight, confidence, meta_json) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", edges)
    conn.commit()
def validate_report_schema(report: dict) -> list[str]:
    fails = []
    required = {"timestamp", "config", "input", "output", "sqlite_bytes",
                "records_in", "lemmas_count", "senses_count",
                "translations_count", "edges_count", "collisions_count",
                "schema_version", "source_sha256"}
    for k in required:
        if k not in report: fails.append(f"missing key: {k}")
    if report.get("lemmas_count", 0) <= 0: fails.append("lemmas_count must be > 0")
    if report.get("edges_count", 0) <= 0: fails.append("edges_count must be > 0")
    if report.get("translations_count", 0) != report.get("edges_count", 0): fails.append("translations_count != edges_count (fase 1: 1:1)")
    if report.get("collisions_count", 0) < 0: fails.append("collisions_count negativo")
    cfg = report.get("config", {})
    if not cfg.get("lang_lemma") or not cfg.get("lang_trans"): fails.append("config.lang_lemma/lang_trans ausentes")
    return fails
def check_sqlite_integrity(path: Path) -> list[str]:
    fails = []
    if not path.exists(): return [f"sqlite missing: {path}"]
    try:
        conn = sqlite3.connect(str(path))
        r = conn.execute("PRAGMA integrity_check").fetchone()
        if r[0] != "ok": fails.append(f"integrity_check: {r[0]}")
        for table in ("lemmas", "senses", "translations", "edges", "meta"):
            n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            if n == 0 and table != "meta": fails.append(f"table {table} empty")
        conn.close()
    except Exception as e: fails.append(f"sqlite open error: {type(e).__name__}: {e}")
    return fails
def check_log(log_path: Path, min_lines: int) -> list[str]:
    fails = []
    if not log_path.exists(): return [f"log missing: {log_path}"]
    text = log_path.read_text(encoding="utf-8", errors="replace")
    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) < min_lines: fails.append(f"log has {len(lines)} lines, expected >= {min_lines}")
    if "Traceback" in text: fails.append("log contains Traceback")
    if "[ER]" in text: fails.append("log contains [ER]")
    if "[OK]" not in text: fails.append("log missing [OK] marker")
    return fails
def check_baseline(report: dict) -> list[str]:
    fails = []
    if not BASELINE.exists(): return [f"baseline missing: {BASELINE}"]
    try: base = json.loads(BASELINE.read_text(encoding="utf-8"))
    except Exception as e: return [f"baseline json inválido: {type(e).__name__}: {e}"]
    for k in ("lemmas_count", "senses_count", "translations_count",
              "edges_count", "collisions_count"):
        if base.get(k) != report.get(k): fails.append(f"baseline mismatch {k}: {report.get(k)} != {base.get(k)}")
    return fails
def run_selftest(baseline: bool = False) -> int:
    safe_print(f"[SELFTEST] Validando index_report.json e SQLite "
               f"{'(modo baseline)' if baseline else '(modo normal)'}...")
    if not REPORT.exists():
        safe_print(f"[SELFTEST FAIL] relatório ausente: {REPORT}")
        return 2
    try: report = json.loads(REPORT.read_text(encoding="utf-8"))
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] JSON inválido: {type(e).__name__}: {e}")
        return 2
    fails = validate_report_schema(report)
    fails += check_sqlite_integrity(SQLITE)
    fails += check_log(LOG, MIN_LOG_LINES)
    if baseline: fails += check_baseline(report)
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails: safe_print(f"  - {f}")
        return 2
    cfg = report.get("config", {})
    safe_print(f"[SELFTEST OK] lemmas={report['lemmas_count']} "
               f"senses={report['senses_count']} "
               f"trans={report['translations_count']} "
               f"edges={report['edges_count']} "
               f"collisions={report['collisions_count']} "
               f"lang={cfg.get('lang_lemma')}/{cfg.get('lang_trans')} "
               f"sqlite={report['sqlite_bytes']}B")
    return 0
def main() -> int:
    opts = parse_args(sys.argv)
    resolve_paths(opts)
    if opts["selftest"]: return run_selftest(baseline=False)
    if opts["selftest_baseline"]: return run_selftest(baseline=True)
    return run_build()
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/04_validate_anchors.py`
- **Complexity:** 60 | **Status:** stable
- **Functions:** safe_print, log, parse_args, resolve_paths, load_anchors, fetch_hit, fetch_near_miss, run_validate, validate_report_schema, check_log, check_baseline, run_selftest, main
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import json
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"
DEFAULT_SQLITE = BUILD / "freedict_eng_por.sqlite"
DEFAULT_ANCHORS = ROOT / "scripts" / "anchors_en.json"
DEFAULT_REPORT = BUILD / "anchors_report.json"
DEFAULT_BASELINE = BUILD / "baseline_anchors.json"
SQLITE = DEFAULT_SQLITE
ANCHORS_PATH = DEFAULT_ANCHORS
REPORT = DEFAULT_REPORT
BASELINE = DEFAULT_BASELINE
LOG = LOG_DIR / "04_validate_anchors.log"
ANCHORS: list[str] = []
NEAR_MISS_LIMIT = 5
THRESHOLD_PCT = 80
VALID_STATUSES = {"hit", "near_miss", "miss"}
MIN_LOG_LINES = 5
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    safe_print(line)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(line + "\n")
def parse_args(argv: list[str]) -> dict:
    opts = {"db": None, "anchors": None, "report": None, "baseline": None,
            "selftest": False, "selftest_baseline": False}
    for a in argv[1:]:
        if a == "--selftest": opts["selftest"] = True
        elif a == "--selftest-baseline": opts["selftest_baseline"] = True
        elif a.startswith("--db="): opts["db"] = a.split("=", 1)[1]
        elif a.startswith("--anchors="): opts["anchors"] = a.split("=", 1)[1]
        elif a.startswith("--report="): opts["report"] = a.split("=", 1)[1]
        elif a.startswith("--baseline="): opts["baseline"] = a.split("=", 1)[1]
        else: safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts
def resolve_paths(opts: dict) -> None:
    global SQLITE, ANCHORS_PATH, REPORT, BASELINE
    if opts.get("db"): SQLITE = Path(opts["db"]).resolve()
    if opts.get("anchors"): ANCHORS_PATH = Path(opts["anchors"]).resolve()
    if opts.get("report"): REPORT = Path(opts["report"]).resolve()
    if opts.get("baseline"): BASELINE = Path(opts["baseline"]).resolve()
def load_anchors(path: Path) -> list[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    anchors = data.get("anchors")
    if not isinstance(anchors, list) or not anchors: raise ValueError(f"anchors.json inválido: {path}")
    return [str(a) for a in anchors]
def fetch_hit(conn: sqlite3.Connection, anchor_norm: str) -> list[dict]:
    rows = conn.execute(
        "SELECT id, lemma_raw, lemma_norm, pos_norm, pron "
        "FROM lemmas WHERE lemma_norm = ?", (anchor_norm,)
    ).fetchall()
    out = []
    for r in rows:
        lemma_id = r[0]
        trans = conn.execute(
            "SELECT e.dst_text, e.dst_norm "
            "FROM edges e WHERE e.src_lemma_id = ? AND e.type = 'direct' "
            "ORDER BY e.id", (lemma_id,)
        ).fetchall()
        out.append({
            "lemma_raw": r[1],
            "lemma_norm": r[2],
            "pos": r[3],
            "pron": r[4],
            "translations": [{"text": t[0], "norm": t[1]} for t in trans],
        })
    return out
def fetch_near_miss(conn: sqlite3.Connection, anchor_norm: str) -> list[dict]:
    rows = conn.execute(
        "SELECT id, lemma_raw, lemma_norm FROM lemmas "
        "WHERE lemma_norm LIKE ? AND lemma_norm != ? "
        "ORDER BY length(lemma_norm), lemma_norm LIMIT ?",
        (anchor_norm + "%", anchor_norm, NEAR_MISS_LIMIT)
    ).fetchall()
    mode = "prefix"
    if not rows:
        rows = conn.execute(
            "SELECT id, lemma_raw, lemma_norm FROM lemmas "
            "WHERE lemma_norm LIKE ? AND lemma_norm != ? "
            "ORDER BY length(lemma_norm), lemma_norm LIMIT ?",
            ("%" + anchor_norm + "%", anchor_norm, NEAR_MISS_LIMIT)
        ).fetchall()
        mode = "substring"
    out = []
    for r in rows:
        lemma_id, raw, norm = r[0], r[1], r[2]
        trans = conn.execute(
            "SELECT dst_text, dst_norm FROM edges "
            "WHERE src_lemma_id = ? AND type = 'direct' "
            "ORDER BY id LIMIT 5", (lemma_id,)
        ).fetchall()
        out.append({
            "lemma_raw": raw,
            "lemma_norm": norm,
            "translations": [{"text": t[0], "norm": t[1]} for t in trans],
        })
    return [{"mode": mode, "matches": out}] if out else []
def run_validate() -> int:
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists(): LOG.unlink()
    log("=== Capítulo 4 — Validação por âncoras ===")
    log(f"[CONFIG] db={SQLITE}")
    log(f"[CONFIG] anchors={ANCHORS_PATH}")
    log(f"[CONFIG] report={REPORT}")
    log(f"[CONFIG] baseline={BASELINE}")
    log(f"[CONFIG] anchors_count={len(ANCHORS)}")
    log(f"[CONFIG] threshold={THRESHOLD_PCT}%")
    if not SQLITE.exists():
        log(f"[ER] SQLite ausente: {SQLITE}")
        return 1
    if not ANCHORS:
        log("[ER] lista de âncoras vazia")
        return 1
    log(f"Fonte: {SQLITE}")
    conn = sqlite3.connect(str(SQLITE))
    try:
        results = []
        hits = near = misses = 0
        for a in ANCHORS:
            try: hit_rows = fetch_hit(conn, a)
            except sqlite3.Error as e:
                log(f"[WARN] erro ao consultar '{a}': {e}")
                hit_rows = []
            hit_rows_with_trans = [h for h in hit_rows if h.get("translations")]
            if hit_rows_with_trans:
                hits += 1
                results.append({"anchor": a, "status": "hit",
                                "lemmas": hit_rows_with_trans})
                n_trans = sum(len(h["translations"]) for h in hit_rows_with_trans)
                log(f"  {a:<10} hit   ({len(hit_rows_with_trans)} lema(s), {n_trans} trad.)")
                continue
            try: nm = fetch_near_miss(conn, a)
            except sqlite3.Error as e:
                log(f"[WARN] erro near_miss '{a}': {e}")
                nm = []
            if nm:
                near += 1
                results.append({"anchor": a, "status": "near_miss",
                                "near_miss": nm})
                log(f"  {a:<10} near  ({len(nm[0]['matches'])} match(es) "
                    f"modo={nm[0]['mode']})")
            else:
                misses += 1
                results.append({"anchor": a, "status": "miss"})
                log(f"  {a:<10} MISS")
    finally: conn.close()
    total = len(ANCHORS)
    hit_pct = (hits / total) * 100
    threshold_ok = hit_pct >= THRESHOLD_PCT
    fase1_ok = threshold_ok and misses == 0
    debt = [r["anchor"] for r in results if r["status"] != "hit"]
    blocking_debt = [r["anchor"] for r in results if r["status"] == "miss"]
    optional_debt = [r["anchor"] for r in results if r["status"] == "near_miss"]
    log(f"Hits: {hits}/{total} ({hit_pct:.1f}%) | near: {near} | miss: {misses}")
    if misses > 0:
        log(f"[ER] {misses} âncora(s) MISS — bloqueio até investigação (Q102): "
            f"{blocking_debt}")
    if not threshold_ok: log(f"[WARN] hit_pct {hit_pct:.1f}% < threshold {THRESHOLD_PCT}%")
    if fase1_ok:
        log("[OK] fase1_ok=true")
        if optional_debt: log(f"[INFO] Dívida OPCIONAL (near_miss): {optional_debt}")
    elapsed = time.time() - start
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "elapsed_s": round(elapsed, 3),
        "config": {
            "db": str(SQLITE),
            "anchors": str(ANCHORS_PATH),
            "report": str(REPORT),
            "baseline": str(BASELINE),
            "threshold_pct": THRESHOLD_PCT,
        },
        "anchors": results,
        "summary": {
            "total": total,
            "hits": hits,
            "near_misses": near,
            "misses": misses,
            "hit_pct": round(hit_pct, 2),
            "threshold_pct": THRESHOLD_PCT,
            "threshold_ok": threshold_ok,
            "fase1_ok": fase1_ok,
            "technical_debt": debt,
            "blocking_debt": blocking_debt,
            "optional_debt": optional_debt,
        },
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    log(f"[OK] Relatório: {REPORT}")
    baseline_data = {
        "created": datetime.now(timezone.utc).isoformat(),
        "hits": hits,
        "near_misses": near,
        "misses": misses,
        "hit_pct": round(hit_pct, 2),
        "fase1_ok": fase1_ok,
    }
    if not BASELINE.exists():
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        BASELINE.write_text(json.dumps(baseline_data, indent=2), encoding="utf-8")
        log(f"[OK] Baseline criado: {BASELINE}")
    else: log(f"[INFO] Baseline existente preservado: {BASELINE}")
    fails = validate_report_schema(report)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações:")
        for f in fails: safe_print(f"  - {f}")
        return 2
    if not fase1_ok:
        if misses > 0: safe_print(f"[FASE1 FAIL] {misses} miss(es) — investigar (Q102)")
        else: safe_print(f"[FASE1 FAIL] {hits}/{total} hits < {THRESHOLD_PCT}%")
        return 2
    return 0
def validate_report_schema(report: dict) -> list[str]:
    fails = []
    required = {"timestamp", "config", "anchors", "summary"}
    for k in required:
        if k not in report: fails.append(f"missing key: {k}")
    anchors = report.get("anchors", [])
    if len(anchors) != len(ANCHORS): fails.append(f"anchors count {len(anchors)} != {len(ANCHORS)}")
    for i, a in enumerate(anchors):
        if a.get("status") not in VALID_STATUSES: fails.append(f"anchors[{i}].status invalid: {a.get('status')}")
    s = report.get("summary", {})
    if s.get("hits", 0) + s.get("near_misses", 0) + s.get("misses", 0) != s.get("total", -1): fails.append("summary counters inconsistent")
    for k in ("fase1_ok", "threshold_ok"):
        if not isinstance(s.get(k), bool): fails.append(f"summary.{k} must be bool")
    for k in ("technical_debt", "blocking_debt", "optional_debt"):
        if not isinstance(s.get(k), list): fails.append(f"summary.{k} must be list")
    return fails
def check_log(log_path: Path, min_lines: int) -> list[str]:
    fails = []
    if not log_path.exists(): return [f"log missing: {log_path}"]
    text = log_path.read_text(encoding="utf-8", errors="replace")
    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) < min_lines: fails.append(f"log has {len(lines)} lines, expected >= {min_lines}")
    if "Traceback" in text: fails.append("log contains Traceback")
    if "[OK]" not in text and "[ER]" not in text: fails.append("log missing [OK] or [ER] marker")
    return fails
def check_baseline(report: dict) -> list[str]:
    fails = []
    if not BASELINE.exists(): return [f"baseline missing: {BASELINE}"]
    try: base = json.loads(BASELINE.read_text(encoding="utf-8"))
    except Exception as e: return [f"baseline json inválido: {type(e).__name__}: {e}"]
    s = report.get("summary", {})
    for k in ("hits", "near_misses", "misses", "hit_pct", "fase1_ok"):
        if base.get(k) != s.get(k): fails.append(f"baseline mismatch {k}: {s.get(k)} != {base.get(k)}")
    return fails
def run_selftest(baseline: bool = False) -> int:
    safe_print(f"[SELFTEST] Validando anchors_report.json e reconsultando SQLite "
               f"{'(modo baseline)' if baseline else '(modo normal)'}...")
    if not REPORT.exists():
        safe_print(f"[SELFTEST FAIL] relatório ausente: {REPORT}")
        return 2
    try: report = json.loads(REPORT.read_text(encoding="utf-8"))
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] JSON inválido: {type(e).__name__}: {e}")
        return 2
    fails = validate_report_schema(report)
    fails += check_log(LOG, MIN_LOG_LINES)
    if SQLITE.exists():
        try:
            conn = sqlite3.connect(str(SQLITE))
            try:
                for entry in report.get("anchors", []):
                    a = entry.get("anchor")
                    if not a: continue
                    hit_rows = fetch_hit(conn, a)
                    hit_rows_with_trans = [h for h in hit_rows if h.get("translations")]
                    if hit_rows_with_trans: reproduced = "hit"
                    elif fetch_near_miss(conn, a): reproduced = "near_miss"
                    else: reproduced = "miss"
                    if reproduced != entry.get("status"):
                        fails.append(
                            f"anchor '{a}': report={entry.get('status')} "
                            f"mas reconsulta={reproduced}")
            finally: conn.close()
        except sqlite3.Error as e: fails.append(f"reconsulta SQLite falhou: {e}")
    else: fails.append(f"SQLite ausente para reconsulta: {SQLITE}")
    if baseline: fails += check_baseline(report)
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails: safe_print(f"  - {f}")
        return 2
    s = report["summary"]
    safe_print(f"[SELFTEST OK] hits={s['hits']}/{s['total']} "
               f"({s['hit_pct']}%) near={s['near_misses']} miss={s['misses']} "
               f"fase1_ok={s['fase1_ok']} blocking={s['blocking_debt']} "
               f"optional={s['optional_debt']} (reconsulta SQLite OK)")
    return 0
def main() -> int:
    opts = parse_args(sys.argv)
    resolve_paths(opts)
    global ANCHORS
    try: ANCHORS = load_anchors(ANCHORS_PATH)
    except Exception as e:
        safe_print(f"[ER] falha ao carregar âncoras {ANCHORS_PATH}: "
                   f"{type(e).__name__}: {e}")
        return 1
    if opts["selftest"]: return run_selftest(baseline=False)
    if opts["selftest_baseline"]: return run_selftest(baseline=True)
    return run_validate()
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/05_build_lexical_graph.py`
- **Complexity:** 72 | **Status:** stable
- **Functions:** safe_print, log, parse_args, resolve_paths, read_lemmas, read_translations, lemma_id_map, build_graph, validate_report_schema, check_sqlite_integrity, check_log, check_baseline, run_selftest, main
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import json
import sqlite3
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LOG_DIR = BUILD / "logs"
DEFAULT_EN_DB = BUILD / "freedict_eng_por.sqlite"
DEFAULT_PT_DB = BUILD / "freedict_por_eng.sqlite"
DEFAULT_OUT = BUILD / "lexical_graph.sqlite"
DEFAULT_REPORT = BUILD / "lexical_graph_report.json"
DEFAULT_BASELINE = BUILD / "baseline_lexical_graph.json"
EN_DB = DEFAULT_EN_DB
PT_DB = DEFAULT_PT_DB
OUT = DEFAULT_OUT
REPORT = DEFAULT_REPORT
BASELINE = DEFAULT_BASELINE
LOG = LOG_DIR / "05_build_lexical_graph.log"
MAX_SYNONYMS = 20
SCHEMA_VERSION = "1.0-grafo-fase1"
MIN_LOG_LINES = 5
DDL = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE nodes (
  id INTEGER PRIMARY KEY,
  lemma_norm TEXT NOT NULL,
  lang TEXT NOT NULL,
  lemma_raw TEXT,
  pos_norm TEXT,
  source TEXT NOT NULL
);
CREATE INDEX idx_nodes_norm ON nodes(lemma_norm);
CREATE INDEX idx_nodes_lang ON nodes(lang);
CREATE UNIQUE INDEX idx_nodes_norm_lang ON nodes(lemma_norm, lang);
CREATE TABLE edges (
  id INTEGER PRIMARY KEY,
  src_id INTEGER NOT NULL,
  dst_id INTEGER NOT NULL,
  type TEXT NOT NULL,
  weight REAL NOT NULL DEFAULT 1.0,
  confidence REAL NOT NULL DEFAULT 1.0,
  meta_json TEXT,
  FOREIGN KEY (src_id) REFERENCES nodes(id),
  FOREIGN KEY (dst_id) REFERENCES nodes(id)
);
CREATE INDEX idx_edges_src ON edges(src_id);
CREATE INDEX idx_edges_dst ON edges(dst_id);
CREATE INDEX idx_edges_type ON edges(type);
CREATE UNIQUE INDEX idx_edges_unique ON edges(src_id, dst_id, type);
"""
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    safe_print(line)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(line + "\n")
def parse_args(argv: list[str]) -> dict:
    opts = {"en_db": None, "pt_db": None, "out": None, "report": None,
            "baseline": None, "max_synonyms": None,
            "selftest": False, "selftest_baseline": False}
    for a in argv[1:]:
        if a == "--selftest": opts["selftest"] = True
        elif a == "--selftest-baseline": opts["selftest_baseline"] = True
        elif a.startswith("--en-db="): opts["en_db"] = a.split("=", 1)[1]
        elif a.startswith("--pt-db="): opts["pt_db"] = a.split("=", 1)[1]
        elif a.startswith("--out="): opts["out"] = a.split("=", 1)[1]
        elif a.startswith("--report="): opts["report"] = a.split("=", 1)[1]
        elif a.startswith("--baseline="): opts["baseline"] = a.split("=", 1)[1]
        elif a.startswith("--max-synonyms="): opts["max_synonyms"] = a.split("=", 1)[1]
        else: safe_print(f"[WARN] arg desconhecido ignorado: {a}")
    return opts
def resolve_paths(opts: dict) -> None:
    global EN_DB, PT_DB, OUT, REPORT, BASELINE, MAX_SYNONYMS
    if opts.get("en_db"): EN_DB = Path(opts["en_db"]).resolve()
    if opts.get("pt_db"): PT_DB = Path(opts["pt_db"]).resolve()
    if opts.get("out"): OUT = Path(opts["out"]).resolve()
    if opts.get("report"): REPORT = Path(opts["report"]).resolve()
    if opts.get("baseline"): BASELINE = Path(opts["baseline"]).resolve()
    if opts.get("max_synonyms"):
        try: MAX_SYNONYMS = int(opts["max_synonyms"])
        except ValueError: safe_print(f"[WARN] --max-synonyms inválido; usando {MAX_SYNONYMS}")
def read_lemmas(db_path: Path) -> list[dict]:
    if not db_path.exists(): raise FileNotFoundError(f"SQLite ausente: {db_path}")
    conn = sqlite3.connect(str(db_path))
    try:
        rows = conn.execute(
            "SELECT lemma_norm, lemma_raw, pos_norm FROM lemmas ORDER BY id"
        ).fetchall()
        return [{"lemma_norm": r[0], "lemma_raw": r[1], "pos_norm": r[2]}
                for r in rows]
    finally: conn.close()
def read_translations(db_path: Path) -> list[tuple]:
    if not db_path.exists(): return []
    conn = sqlite3.connect(str(db_path))
    try:
        return conn.execute(
            "SELECT e.src_lemma_id, e.dst_norm FROM edges e WHERE e.type='direct'"
        ).fetchall()
    finally: conn.close()
def lemma_id_map(db_path: Path) -> dict[int, str]:
    conn = sqlite3.connect(str(db_path))
    try:
        return {r[0]: r[1] for r in conn.execute(
            "SELECT id, lemma_norm FROM lemmas").fetchall()}
    finally: conn.close()
def build_graph() -> int:
    start = time.time()
    BUILD.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if LOG.exists(): LOG.unlink()
    log("=== Capítulo 5 — Grafo léxico bilíngue ===")
    log(f"[CONFIG] en_db={EN_DB}")
    log(f"[CONFIG] pt_db={PT_DB}")
    log(f"[CONFIG] out={OUT}")
    log(f"[CONFIG] max_synonyms={MAX_SYNONYMS}")
    if not EN_DB.exists() or not PT_DB.exists():
        log(f"[ER] SQLite ausente: en={EN_DB.exists()} pt={PT_DB.exists()}")
        return 1
    en_lemmas = read_lemmas(EN_DB)
    pt_lemmas = read_lemmas(PT_DB)
    log(f"entries EN lidos: {len(en_lemmas)}")
    log(f"entries PT lidos: {len(pt_lemmas)}")
    en_norm_to_id = {}
    pt_norm_to_id = {}
    nodes = []
    node_id = 0
    en_dups = defaultdict(int)
    pt_dups = defaultdict(int)
    for l in en_lemmas:
        n = l["lemma_norm"]
        if n in en_norm_to_id:
            en_dups[n] += 1
            continue
        node_id += 1
        en_norm_to_id[n] = node_id
        nodes.append((node_id, n, "en", l["lemma_raw"], l["pos_norm"],
                      "freedict-eng-por-0.3"))
    for l in pt_lemmas:
        n = l["lemma_norm"]
        if n in pt_norm_to_id:
            pt_dups[n] += 1
            continue
        node_id += 1
        pt_norm_to_id[n] = node_id
        nodes.append((node_id, n, "pt", l["lemma_raw"], l["pos_norm"],
                      "freedict-por-eng-0.2"))
    log(f"nós (norm×lang): en={len(en_norm_to_id)} pt={len(pt_norm_to_id)} "
        f"total={len(nodes)}")
    if en_dups: log(f"[INFO] duplicatas EN agregadas: {dict(en_dups)}")
    if pt_dups: log(f"[INFO] duplicatas PT agregadas: {dict(pt_dups)}")
    en_id_to_norm = lemma_id_map(EN_DB)
    pt_id_to_norm = lemma_id_map(PT_DB)
    direct_edges = []
    en_trans_by_norm = defaultdict(set)
    pt_trans_by_norm = defaultdict(set)
    for lid, dst_norm in read_translations(EN_DB):
        norm_en = en_id_to_norm.get(lid)
        node_en = en_norm_to_id.get(norm_en)
        if node_en is None: continue
        en_trans_by_norm[dst_norm].add(node_en)
        node_pt = pt_norm_to_id.get(dst_norm)
        if node_pt is not None: direct_edges.append((node_en, node_pt))
    for lid, dst_norm in read_translations(PT_DB):
        norm_pt = pt_id_to_norm.get(lid)
        node_pt = pt_norm_to_id.get(norm_pt)
        if node_pt is None: continue
        pt_trans_by_norm[dst_norm].add(node_pt)
        node_en = en_norm_to_id.get(dst_norm)
        if node_en is not None: direct_edges.append((node_pt, node_en))
    direct_seen = set()
    direct_dedup = []
    for src, dst in direct_edges:
        key = (src, dst)
        if key in direct_seen: continue
        direct_seen.add(key)
        direct_dedup.append((src, dst, 1.0, None))
    direct_edges = direct_dedup
    log(f"arestas direct: {len(direct_edges)}")
    syn_pairs = defaultdict(set)  
    synonym_capped = 0
    for norm_pt, node_ids in en_trans_by_norm.items():
        ids = list(node_ids)
        if len(ids) > MAX_SYNONYMS:
            synonym_capped += 1
            ids = ids[:MAX_SYNONYMS]
        n = len(ids)
        if n < 2: continue
        for i in range(n):
            for j in range(i + 1, n): syn_pairs[(ids[i], ids[j])].add(norm_pt)
    for norm_en, node_ids in pt_trans_by_norm.items():
        ids = list(node_ids)
        if len(ids) > MAX_SYNONYMS:
            synonym_capped += 1
            ids = ids[:MAX_SYNONYMS]
        n = len(ids)
        if n < 2: continue
        for i in range(n):
            for j in range(i + 1, n): syn_pairs[(ids[i], ids[j])].add(norm_en)
    synonym_edges = []
    vias_total = 0
    for (src, dst), vias in syn_pairs.items():
        n_vias = len(vias)
        vias_total += n_vias
        synonym_edges.append((
            src, dst,
            float(n_vias),
            json.dumps({"vias": sorted(vias), "n_vias": n_vias}),
        ))
    vias_avg = round(vias_total / max(len(syn_pairs), 1), 2)
    log(f"arestas synonym: {len(synonym_edges)} (pares únicos; "
        f"vias total={vias_total}, média={vias_avg}; cortes={synonym_capped})")
    if OUT.exists(): OUT.unlink()
    conn = sqlite3.connect(str(OUT))
    try:
        conn.executescript(DDL)
        conn.executemany(
            "INSERT INTO nodes(id, lemma_norm, lang, lemma_raw, pos_norm, source) "
            "VALUES (?, ?, ?, ?, ?, ?)", nodes)
        conn.executemany(
            "INSERT INTO edges(src_id, dst_id, type, weight, confidence, meta_json) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            [(s, d, "direct", w, 1.0, m) for s, d, w, m in direct_edges] +
            [(s, d, "synonym", w, 1.0, m) for s, d, w, m in synonym_edges]
        )
        conn.executemany(
            "INSERT INTO meta(key, value) VALUES (?, ?)",
            [("schema_version", SCHEMA_VERSION),
             ("built_at", datetime.now(timezone.utc).isoformat()),
             ("nodes_count", len(nodes)),
             ("edges_direct", len(direct_edges)),
             ("edges_synonym", len(synonym_edges)),
             ("synonym_vias_total", vias_total),
             ("max_synonyms", MAX_SYNONYMS)])
        conn.commit()
    finally: conn.close()
    n_direct = len(direct_edges)
    n_syn = len(synonym_edges)
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "config": {"en_db": str(EN_DB), "pt_db": str(PT_DB),
                   "out": str(OUT), "report": str(REPORT),
                   "baseline": str(BASELINE), "max_synonyms": MAX_SYNONYMS},
        "entries_en": len(en_lemmas),
        "entries_pt": len(pt_lemmas),
        "nodes_en": len(en_norm_to_id),
        "nodes_pt": len(pt_norm_to_id),
        "nodes_total": len(nodes),
        "edges_direct": n_direct,
        "edges_synonym": n_syn,
        "edges_variant": 0,
        "edges_total": n_direct + n_syn,
        "synonym_capped_norms": synonym_capped,
        "synonym_vias_total": vias_total,
        "synonym_vias_avg": vias_avg,
        "en_dups_aggregated": dict(en_dups),
        "pt_dups_aggregated": dict(pt_dups),
        "schema_version": SCHEMA_VERSION,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False),
                      encoding="utf-8")
    baseline_data = {
        "created": datetime.now(timezone.utc).isoformat(),
        "nodes_en": len(en_norm_to_id),
        "nodes_pt": len(pt_norm_to_id),
        "nodes_total": len(nodes),
        "edges_direct": n_direct,
        "edges_synonym": n_syn,
        "edges_total": n_direct + n_syn,
        "synonym_vias_total": vias_total,
    }
    if not BASELINE.exists():
        BASELINE.write_text(json.dumps(baseline_data, indent=2), encoding="utf-8")
        log(f"[OK] Baseline criado: {BASELINE}")
    else: log(f"[INFO] Baseline existente preservado: {BASELINE}")
    log(f"nós: {len(nodes)} | direct: {n_direct} | synonym: {n_syn} | "
        f"vias_total: {vias_total}")
    log(f"[OK] Relatório: {REPORT}")
    log(f"[OK] Grafo: {OUT}")
    fails = validate_report_schema(report)
    fails += check_sqlite_integrity(OUT)
    fails += check_log(LOG, MIN_LOG_LINES)
    if fails:
        safe_print("[CONTRACT FAIL] violações:")
        for f in fails: safe_print(f"  - {f}")
        return 2
    return 0
def validate_report_schema(report: dict) -> list[str]:
    fails = []
    required = {"timestamp", "config", "nodes_en", "nodes_pt", "nodes_total",
                "edges_direct", "edges_synonym", "edges_variant",
                "edges_total", "synonym_vias_total", "synonym_vias_avg",
                "schema_version"}
    for k in required:
        if k not in report: fails.append(f"missing key: {k}")
    if report.get("nodes_total", 0) <= 0: fails.append("nodes_total must be > 0")
    if report.get("edges_total", 0) <= 0: fails.append("edges_total must be > 0")
    if report.get("edges_total") != report.get("edges_direct", 0) + \
                                 report.get("edges_synonym", 0) + \
                                 report.get("edges_variant", 0):
        fails.append("edges_total inconsistent")
    return fails
def check_sqlite_integrity(path: Path) -> list[str]:
    fails = []
    if not path.exists(): return [f"sqlite missing: {path}"]
    try:
        conn = sqlite3.connect(str(path))
        r = conn.execute("PRAGMA integrity_check").fetchone()
        if r[0] != "ok": fails.append(f"integrity_check: {r[0]}")
        for table in ("nodes", "edges", "meta"):
            n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            if n == 0: fails.append(f"table {table} empty")
        conn.close()
    except Exception as e: fails.append(f"sqlite open error: {type(e).__name__}: {e}")
    return fails
def check_log(log_path: Path, min_lines: int) -> list[str]:
    fails = []
    if not log_path.exists(): return [f"log missing: {log_path}"]
    text = log_path.read_text(encoding="utf-8", errors="replace")
    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) < min_lines: fails.append(f"log has {len(lines)} lines, expected >= {min_lines}")
    if "Traceback" in text: fails.append("log contains Traceback")
    if "[ER]" in text: fails.append("log contains [ER]")
    if "[OK]" not in text: fails.append("log missing [OK] marker")
    return fails
def check_baseline(report: dict) -> list[str]:
    fails = []
    if not BASELINE.exists(): return [f"baseline missing: {BASELINE}"]
    try: base = json.loads(BASELINE.read_text(encoding="utf-8"))
    except Exception as e: return [f"baseline json inválido: {type(e).__name__}: {e}"]
    for k in ("nodes_en", "nodes_pt", "nodes_total",
              "edges_direct", "edges_synonym", "edges_total",
              "synonym_vias_total"):
        if base.get(k) != report.get(k): fails.append(f"baseline mismatch {k}: {report.get(k)} != {base.get(k)}")
    return fails
def run_selftest(baseline: bool = False) -> int:
    safe_print(f"[SELFTEST] Validando lexical_graph_report.json e SQLite "
               f"{'(modo baseline)' if baseline else '(modo normal)'}...")
    if not REPORT.exists():
        safe_print(f"[SELFTEST FAIL] relatório ausente: {REPORT}")
        return 2
    try: report = json.loads(REPORT.read_text(encoding="utf-8"))
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] JSON inválido: {type(e).__name__}: {e}")
        return 2
    fails = validate_report_schema(report)
    fails += check_sqlite_integrity(OUT)
    fails += check_log(LOG, MIN_LOG_LINES)
    if baseline: fails += check_baseline(report)
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails: safe_print(f"  - {f}")
        return 2
    safe_print(f"[SELFTEST OK] nodes={report['nodes_total']} "
               f"direct={report['edges_direct']} "
               f"synonym={report['edges_synonym']} "
               f"vias={report['synonym_vias_total']} "
               f"total={report['edges_total']}")
    return 0
def main() -> int:
    opts = parse_args(sys.argv)
    resolve_paths(opts)
    if opts["selftest"]: return run_selftest(baseline=False)
    if opts["selftest_baseline"]: return run_selftest(baseline=True)
    return build_graph()
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/06_language_repository.py`
- **Complexity:** 23 | **Status:** stable
- **Functions:** safe_print, _db_path, _connect, _norm, translate, direct_edges, synonyms, search_in_graph, stats, _selftest, _demo_consult, main

```python
# -*- coding: utf-8 -*-
import json
import sqlite3
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone
ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
EN_DB = BUILD / "freedict_eng_por.sqlite"
PT_DB = BUILD / "freedict_por_eng.sqlite"
GRAPH_DB = BUILD / "lexical_graph.sqlite"
MIN_LOG_LINES = 5
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def _db_path(lang_pair: str) -> Path:
    if lang_pair == "en-pt": return EN_DB
    if lang_pair == "pt-en": return PT_DB
    raise ValueError(f"lang_pair inválido: {lang_pair} (use 'en-pt' ou 'pt-en')")
def _connect(path: Path) -> sqlite3.Connection:
    if not path.exists(): raise FileNotFoundError(f"SQLite ausente: {path}")
    return sqlite3.connect(str(path))
def _norm(s: str) -> str: return " ".join(s.strip().split()).casefold()
def translate(word: str, src_lang: str = "en", dst_lang: str = "pt") -> list[dict]:
    lp = f"{src_lang}-{dst_lang}"
    db = _db_path(lp)
    w = _norm(word)
    conn = _connect(db)
    try:
        rows = conn.execute(
            "SELECT l.id, l.lemma_raw, l.lemma_norm, l.pos_norm, l.pron, "
            "       s.sense_index, s.sense_n, t.form, t.norm "
            "FROM lemmas l "
            "JOIN senses s ON s.lemma_id = l.id "
            "JOIN translations t ON t.sense_id = s.id "
            "WHERE l.lemma_norm = ? "
            "ORDER BY l.id, s.id, t.id", (w,)
        ).fetchall()
        out = []
        for r in rows:
            out.append({
                "lemma_raw": r[1],
                "lemma_norm": r[2],
                "pos": r[3],
                "pron": r[4],
                "sense_index": r[5],
                "sense_n": r[6],
                "text": r[7],
                "norm": r[8],
            })
        return out
    finally: conn.close()
def direct_edges(word: str, src_lang: str = "en") -> list[dict]:
    w = _norm(word)
    conn = _connect(GRAPH_DB)
    try:
        rows = conn.execute(
            "SELECT n2.id, n2.lemma_norm, n2.lang, n2.lemma_raw, e.weight, "
            "       e.confidence, e.meta_json "
            "FROM nodes n1 "
            "JOIN edges e ON e.src_id = n1.id "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE n1.lemma_norm = ? AND n1.lang = ? AND e.type = 'direct' "
            "ORDER BY e.weight DESC", (w, src_lang)
        ).fetchall()
        return [{"id": r[0], "lemma_norm": r[1], "lang": r[2],
                 "lemma_raw": r[3], "weight": r[4], "confidence": r[5],
                 "meta": json.loads(r[6]) if r[6] else None}
                for r in rows]
    finally: conn.close()
def synonyms(word: str, lang: str = "en") -> list[dict]:
    w = _norm(word)
    conn = _connect(GRAPH_DB)
    try:
        rows = conn.execute(
            "SELECT n2.id, n2.lemma_norm, n2.lemma_raw, e.weight, e.meta_json "
            "FROM nodes n1 "
            "JOIN edges e ON e.src_id = n1.id "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE n1.lemma_norm = ? AND n1.lang = ? AND e.type = 'synonym' "
            "ORDER BY e.weight DESC, n2.lemma_norm", (w, lang)
        ).fetchall()
        return [{"id": r[0], "lemma_norm": r[1], "lemma_raw": r[2],
                 "weight": r[3],
                 "vias": json.loads(r[4]).get("vias") if r[4] else None}
                for r in rows]
    finally: conn.close()
def search_in_graph(query: str, limit: int = 20) -> list[dict]:
    q = query.strip().lower()
    if not q: return []
    conn = _connect(GRAPH_DB)
    try:
        rows = conn.execute(
            "SELECT id, lemma_norm, lang, lemma_raw, pos_norm "
            "FROM nodes WHERE lemma_norm LIKE ? "
            "ORDER BY length(lemma_norm), lemma_norm LIMIT ?",
            (q + "%", limit)
        ).fetchall()
        if not rows:
            rows = conn.execute(
                "SELECT id, lemma_norm, lang, lemma_raw, pos_norm "
                "FROM nodes WHERE lemma_norm LIKE ? "
                "ORDER BY length(lemma_norm), lemma_norm LIMIT ?",
                ("%" + q + "%", limit)
            ).fetchall()
        return [{"id": r[0], "lemma_norm": r[1], "lang": r[2],
                 "lemma_raw": r[3], "pos": r[4]} for r in rows]
    finally: conn.close()
def stats() -> dict:
    out = {}
    for name, path in [("en-pt", EN_DB), ("pt-en", PT_DB), ("graph", GRAPH_DB)]:
        if not path.exists():
            out[name] = {"exists": False}
            continue
        conn = _connect(path)
        try:
            if name == "graph":
                nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
                edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
                by_type = dict(conn.execute(
                    "SELECT type, COUNT(*) FROM edges GROUP BY type").fetchall())
                out[name] = {"exists": True, "nodes": nodes, "edges": edges,
                             "by_type": by_type}
            else:
                lemmas = conn.execute("SELECT COUNT(*) FROM lemmas").fetchone()[0]
                trans = conn.execute(
                    "SELECT COUNT(*) FROM translations").fetchone()[0]
                out[name] = {"exists": True, "lemmas": lemmas,
                             "translations": trans}
        finally: conn.close()
    return out
def _selftest() -> int:
    safe_print("[SELFTEST] Validando SQLites e API...")
    fails = []
    for name, path in [("en-pt", EN_DB), ("pt-en", PT_DB), ("graph", GRAPH_DB)]:
        if not path.exists():
            fails.append(f"SQLite ausente: {path}")
            continue
        conn = _connect(path)
        try:
            r = conn.execute("PRAGMA integrity_check").fetchone()
            if r[0] != "ok": fails.append(f"{name}: integrity_check={r[0]}")
        finally: conn.close()
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails: safe_print(f"  - {f}")
        return 2
    st = stats()
    safe_print(f"[SELFTEST OK] stats: {st}")
    try:
        r = translate("house", "en", "pt")
        safe_print(f"  translate('house') = {len(r)} traduções")
        if not r: fails.append("translate('house') vazio")
        r = direct_edges("house", "en")
        safe_print(f"  direct_edges('house') = {len(r)} arestas")
        r = synonyms("house", "en")
        safe_print(f"  synonyms('house') = {len(r)} arestas")
        r = search_in_graph("hou")
        safe_print(f"  search_in_graph('hou') = {len(r)} resultados")
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] erro na API: {type(e).__name__}: {e}")
        return 2
    if fails:
        for f in fails: safe_print(f"  - {f}")
        return 2
    return 0
def _demo_consult(query: str = "asyncio") -> int:
    safe_print(f"[DEMO] consult search '{query}' + tradução")
    try:
        r = subprocess.run(
            ["doxoade", "consult", "search", query, "--md"],
            capture_output=True, text=True, timeout=60,
        )
    except FileNotFoundError:
        safe_print("[ER] 'doxoade' não encontrado no PATH")
        return 1
    except Exception as e:
        safe_print(f"[ER] subprocess: {type(e).__name__}: {e}")
        return 1
    if r.returncode != 0:
        safe_print(f"[ER] consult search exit={r.returncode}")
        safe_print(r.stderr[:500])
        return 1
    out = r.stdout
    safe_print(f"[DEMO] {len(out)} bytes de saída do consult")
    import re
    words = sorted(set(re.findall(r"[A-Za-z][a-z]{3,}", out)))
    safe_print(f"[DEMO] {len(words)} palavras candidatas; traduzindo até 10")
    for w in words[:10]:
        tr = translate(w, "en", "pt")
        if tr: safe_print(f"  {w} -> {tr[0]['text']} ({len(tr)} trad.)")
    return 0
def main() -> int:
    if "--selftest" in sys.argv: return _selftest()
    if "--demo-consult" in sys.argv:
        q = sys.argv[sys.argv.index("--demo-consult") + 1] if \
            len(sys.argv) > sys.argv.index("--demo-consult") + 1 else "asyncio"
        return _demo_consult(q)
    safe_print("Uso: 06_language_repository.py --selftest | --demo-consult [query]")
    return 1
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/07_inference.py`
- **Complexity:** 21 | **Status:** stable
- **Functions:** safe_print, _norm, _connect, _node_id, synonyms_strong, translate_with_inference, semantic_field, stats, _selftest, main

```python
# -*- coding: utf-8 -*-
import json
import sqlite3
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
GRAPH_DB = BUILD / "lexical_graph.sqlite"
EN_DB = BUILD / "freedict_eng_por.sqlite"
PT_DB = BUILD / "freedict_por_eng.sqlite"
DEFAULT_MIN_WEIGHT = 2
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def _norm(s: str) -> str: return " ".join(s.strip().split()).casefold()
def _connect(path: Path) -> sqlite3.Connection:
    if not path.exists(): raise FileNotFoundError(f"SQLite ausente: {path}")
    return sqlite3.connect(str(path))
def _node_id(conn, word: str, lang: str) -> int | None:
    r = conn.execute(
        "SELECT id FROM nodes WHERE lemma_norm = ? AND lang = ?",
        (_norm(word), lang)
    ).fetchone()
    return r[0] if r else None
def synonyms_strong(word: str, lang: str = "en",
                    min_weight: int = DEFAULT_MIN_WEIGHT) -> list[dict]:
    conn = _connect(GRAPH_DB)
    try:
        nid = _node_id(conn, word, lang)
        if nid is None: return []
        rows = conn.execute(
            "SELECT n2.lemma_norm, n2.lemma_raw, e.weight, e.meta_json "
            "FROM edges e JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE e.src_id = ? AND e.type = 'synonym' AND e.weight >= ? "
            "ORDER BY e.weight DESC, n2.lemma_norm",
            (nid, min_weight)
        ).fetchall()
        out = []
        for r in rows:
            vias = json.loads(r[3]).get("vias", []) if r[3] else []
            out.append({"lemma_norm": r[0], "lemma_raw": r[1],
                        "weight": r[2], "vias": vias})
        return out
    finally: conn.close()
def translate_with_inference(word: str, src_lang: str = "en",
                              dst_lang: str = "pt") -> dict:
    w = _norm(word)
    conn_g = _connect(GRAPH_DB)
    try:
        nid = _node_id(conn_g, w, src_lang)
        if nid is None:
            return {"word": word, "source": "miss",
                    "translations": [], "via": []}
        direct = conn_g.execute(
            "SELECT n2.lemma_norm, e.weight FROM edges e "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE e.src_id = ? AND e.type = 'direct' "
            "ORDER BY e.weight DESC", (nid,)
        ).fetchall()
        if direct:
            return {"word": word, "source": "direct",
                    "translations": [{"text": r[0], "via": None}
                                     for r in direct],
                    "via": []}
        syns = conn_g.execute(
            "SELECT n2.id, n2.lemma_norm, e.weight FROM edges e "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE e.src_id = ? AND e.type = 'synonym' "
            "ORDER BY e.weight DESC", (nid,)
        ).fetchall()
        out_trans = []
        vias = []
        seen = set()
        for syn_id, syn_norm, syn_w in syns:
            d = conn_g.execute(
                "SELECT n3.lemma_norm FROM edges e2 "
                "JOIN nodes n3 ON n3.id = e2.dst_id "
                "WHERE e2.src_id = ? AND e2.type = 'direct'", (syn_id,)
            ).fetchall()
            for (t,) in d:
                key = (t, syn_norm)
                if key in seen: continue
                seen.add(key)
                out_trans.append({"text": t, "via": syn_norm})
            if d: vias.append(syn_norm)
        return {"word": word, "source": "via_synonym",
                "translations": out_trans, "via": vias}
    finally: conn_g.close()
def semantic_field(word: str, src_lang: str = "en",
                   dst_lang: str = "pt") -> dict:
    w = _norm(word)
    conn = _connect(GRAPH_DB)
    try:
        nid = _node_id(conn, w, src_lang)
        if nid is None: return {"word": word, "field_pt": [], "back_en": []}
        pts = conn.execute(
            "SELECT n2.lemma_norm FROM edges e "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE e.src_id = ? AND e.type = 'direct'", (nid,)
        ).fetchall()
        field_pt = [r[0] for r in pts]
        back = set()
        for pt in field_pt:
            rows = conn.execute(
                "SELECT n3.lemma_norm FROM edges e2 "
                "JOIN nodes n2 ON n2.id = e2.src_id "
                "JOIN nodes n3 ON n3.id = e2.dst_id "
                "WHERE n2.lemma_norm = ? AND n2.lang = ? AND e2.type = 'direct'",
                (pt, dst_lang)
            ).fetchall()
            for r in rows: back.add(r[0])
        return {"word": word, "field_pt": field_pt,
                "back_en": sorted(back)}
    finally: conn.close()
def stats() -> dict:
    if not GRAPH_DB.exists(): return {"exists": False}
    conn = _connect(GRAPH_DB)
    try:
        nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        strong = conn.execute(
            "SELECT COUNT(*) FROM edges WHERE type='synonym' AND weight >= ?",
            (DEFAULT_MIN_WEIGHT,)).fetchone()[0]
        return {"exists": True, "nodes": nodes, "edges": edges,
                "strong_synonyms": strong,
                "default_min_weight": DEFAULT_MIN_WEIGHT}
    finally: conn.close()
def _selftest() -> int:
    safe_print("[SELFTEST] Validando 07_inference...")
    if not GRAPH_DB.exists():
        safe_print(f"[SELFTEST FAIL] grafo ausente: {GRAPH_DB}")
        return 2
    fails = []
    try:
        s = synonyms_strong("house", "en", 1)
        safe_print(f"  synonyms_strong('house', min=1) = {len(s)}")
        if not s: fails.append("house sem sinônimos (min=1)")
        t = translate_with_inference("house", "en", "pt")
        safe_print(f"  translate_with_inference('house') source={t['source']} "
                   f"trans={len(t['translations'])}")
        if t["source"] != "direct": fails.append("house deveria ser direct")
        f = semantic_field("house", "en", "pt")
        safe_print(f"  semantic_field('house') field_pt={f['field_pt']} "
                   f"back_en={f['back_en']}")
        if not f["field_pt"]: fails.append("house sem field_pt")
    except Exception as e:
        safe_print(f"[SELFTEST FAIL] {type(e).__name__}: {e}")
        return 2
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for x in fails: safe_print(f"  - {x}")
        return 2
    safe_print("[SELFTEST OK]")
    return 0
def main() -> int:
    if "--selftest" in sys.argv: return _selftest()
    safe_print("Uso: 07_inference.py --selftest")
    return 1
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/08_fetch_tatoeba.py`
- **Complexity:** 19 | **Status:** stable
- **Functions:** safe_print, sha256_file, download_zip, extract_tsv, write_license_and_attribution, _selftest, main

```python
# -*- coding: utf-8 -*-
import hashlib
import json
import sys
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "tatoeba_en_pt"
TSV = DATA_DIR / "sentences.tsv"
ZIP = DATA_DIR / "por-eng.zip"
META = DATA_DIR / "download_meta.json"
LICENSE = DATA_DIR / "LICENSE.md"
ATTRIBUTION = DATA_DIR / "ATTRIBUTION.md"
URL = "https://www.manythings.org/anki/por-eng.zip"
LICENSE_TEXT = """
Este corpus é derivado do **Tatoeba** (https://tatoeba.org), distribuído sob
**Creative Commons Attribution 2.0 France (CC-BY 2.0 FR)**.
Texto completo: https://creativecommons.org/licenses/by/2.0/fr/legalcode
**Resumo:**
- Pode copiar, distribuir, exibir, executar e criar obras derivadas.
- **Atribuição obrigatória** ao Tatoeba como fonte.
- Sem restrições adicionais sobre a obra derivada.
**Uso neste projeto:** treinar modelos de desambiguação (pesquisa). Não é
redistribuído como parte do Doxoade.
**Fonte:** Tatoeba (https://tatoeba.org), via manythings.org/anki
**Licença:** CC-BY 2.0 FR
**Data de acesso:** {date}
**URL:** {url}
**SHA-256:** {sha256}
**Agradecimento formal (ProDeNov 6.1.7):** Agradecemos à comunidade Tatoeba
pela disponibilização deste corpus sob licença permissiva.
"""
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""): h.update(chunk)
    return h.hexdigest()
def download_zip() -> bool:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if ZIP.exists() and not ("--force" in sys.argv):
        safe_print(f"[INFO] ZIP já existe: {ZIP} ({ZIP.stat().st_size} bytes)")
        return True
    safe_print(f"[INFO] Baixando {URL} ...")
    headers = {
        "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/125.0.0.0 Safari/537.36")
    }
    try:
        req = urllib.request.Request(URL, headers=headers)
        with urllib.request.urlopen(req, timeout=60) as resp, \
             open(ZIP, "wb") as out:
            import shutil
            shutil.copyfileobj(resp, out)
        safe_print(f"[OK] Baixado: {ZIP} ({ZIP.stat().st_size} bytes)")
        return True
    except Exception as e:
        safe_print(f"[ER] Falha no download: {type(e).__name__}: {e}")
        return False
def extract_tsv() -> bool:
    if TSV.exists() and not ("--force" in sys.argv):
        safe_print(f"[INFO] TSV já existe: {TSV} ({TSV.stat().st_size} bytes)")
        return True
    if not ZIP.exists(): return False
    try:
        with zipfile.ZipFile(ZIP) as zf:
            names = zf.namelist()
            safe_print(f"[INFO] Conteúdo do ZIP: {names}")
            candidates = [n for n in names if n.endswith(".txt")]
            txt = None
            for c in candidates:
                if c.lower() == "por.txt":
                    txt = c
                    break
            if txt is None:
                for c in candidates:
                    if not c.startswith("_"):
                        txt = c
                        break
            if txt is None and candidates: txt = candidates[0]
            with zf.open(txt) as src, open(TSV, "wb") as dst: dst.write(src.read())
        safe_print(f"[OK] TSV extraído: {TSV} ({TSV.stat().st_size} bytes)")
        return True
    except Exception as e:
        safe_print(f"[ER] Falha na extração: {type(e).__name__}: {e}")
        return False
def write_license_and_attribution() -> None:
    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sha = sha256_file(TSV) if TSV.exists() else "unknown"
    LICENSE.write_text(LICENSE_TEXT, encoding="utf-8")
    ATTRIBUTION.write_text(
        ATTRIBUTION_TEXT.format(date=date, url=URL, sha256=sha),
        encoding="utf-8",
    )
    meta = {
        "source": "Tatoeba via manythings.org/anki",
        "url": URL,
        "license": "CC-BY 2.0 FR",
        "accessed_at": datetime.now(timezone.utc).isoformat(),
        "sha256": sha,
        "bytes": TSV.stat().st_size if TSV.exists() else 0,
    }
    META.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    safe_print("[OK] LICENSE.md, ATTRIBUTION.md, download_meta.json")
def _selftest() -> int:
    safe_print("[SELFTEST] Validando corpus...")
    fails = []
    for p in (TSV, LICENSE, ATTRIBUTION, META):
        if not p.exists(): fails.append(f"arquivo ausente: {p}")
    if TSV.exists() and TSV.stat().st_size == 0: fails.append("TSV vazio")
    if fails:
        safe_print(f"[SELFTEST FAIL] {len(fails)} falha(s):")
        for f in fails: safe_print(f"  - {f}")
        return 2
    safe_print(f"[SELFTEST OK] TSV={TSV.stat().st_size}B, licença presente")
    return 0
def main() -> int:
    if "--selftest" in sys.argv: return _selftest()
    if not download_zip(): return 1
    if not extract_tsv(): return 1
    write_license_and_attribution()
    return _selftest()
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/09_extract_disambig_pairs.py`
- **Complexity:** 25 | **Status:** stable
- **Functions:** safe_print, tokenize, is_verb_pt, is_noun_pt, translate_cached, parse_line, process_chunk, progress_bar, main

```python
# -*- coding: utf-8 -*-
import json
import os
import re
import sys
import time
from multiprocessing import Pool, cpu_count
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "tatoeba_en_pt"
TSV = DATA / "sentences.tsv"
OUT = DATA / "disambig_pairs.jsonl"
sys.path.insert(0, str(ROOT / "scripts"))
from importlib import import_module
repo = import_module("06_language_repository")
TOKEN_RE = re.compile(r"[A-Za-zÀ-ÿ]+(?:'[A-Za-zÀ-ÿ]+)?")
VERB_SUFFIXES_PT = ("ar", "er", "ir")
NOUN_SUFFIXES_PT = ("ção", "são", "dade", "mento", "agem", "ura", "eza", "ice", "ismo")
_TRANS_CACHE: dict[str, list[dict]] = {}
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def tokenize(s: str) -> list[str]: return TOKEN_RE.findall(s.lower())
def is_verb_pt(word: str) -> bool: return word.endswith(VERB_SUFFIXES_PT)
def is_noun_pt(word: str) -> bool: return any(word.endswith(s) for s in NOUN_SUFFIXES_PT)
def translate_cached(w: str) -> list[dict]:
    if w not in _TRANS_CACHE:
        try: _TRANS_CACHE[w] = repo.translate(w, "en", "pt")
        except Exception: _TRANS_CACHE[w] = []
    return _TRANS_CACHE[w]
def parse_line(line: str) -> tuple[str, str] | None:
    parts = [p.strip() for p in line.rstrip("\n").split("\t")]
    if len(parts) >= 3:
        if parts[0].isdigit(): return parts[1], parts[2]
        return parts[0], parts[1]
    if len(parts) == 2: return parts[0], parts[1]
    return None
def process_chunk(chunk: list[str]) -> list[dict]:
    out = []
    for line in chunk:
        parsed = parse_line(line)
        if parsed is None: continue
        en_sent, pt_sent = parsed
        en_tokens = tokenize(en_sent)
        pt_tokens = tokenize(pt_sent)
        if not en_tokens or not pt_tokens: continue
        m, n = len(en_tokens), len(pt_tokens)
        for i, w in enumerate(en_tokens):
            tr = translate_cached(w)
            if not tr: continue
            cands = {t["text"].lower() for t in tr}
            present = [c for c in cands if c in pt_tokens]
            if not present: continue
            expected_pos = int(i / max(m, 1) * n)
            near = [c for c in present
                    if any(abs(pt_tokens.index(c) - expected_pos) <= 2
                           for _ in [0] if c in pt_tokens)]
            if len(near) > 1:
                if w.endswith(("ing", "ed")): near = [c for c in near if is_verb_pt(c)]
                elif is_noun_pt(w): near = [c for c in near if not is_verb_pt(c)]
            if len(near) == 1: chosen = near[0]
            elif len(present) == 1: chosen = present[0]
            else: continue
            prev = en_tokens[i - 1] if i > 0 else "<s>"
            nxt = en_tokens[i + 1] if i + 1 < m else "</s>"
            out.append({
                "word": w, "prev": prev, "next": nxt,
                "translation": chosen,
                "en_sent": en_sent, "pt_sent": pt_sent,
            })
    return out
def progress_bar(done: int, total: int, elapsed: float) -> str:
    if total <= 0: return f"[{done}] {elapsed:.1f}s"
    pct = done / total * 100
    width = 30
    filled = int(width * done / total)
    bar = "█" * filled + "░" * (width - filled)
    rate = done / elapsed if elapsed > 0 else 0
    eta = (total - done) / rate if rate > 0 else 0
    return f"[{bar}] {pct:5.1f}% ({done}/{total}) {rate:.0f}/s ETA {eta:.0f}s"
def main() -> int:
    if not TSV.exists():
        safe_print(f"[ER] TSV ausente: {TSV}")
        return 1
    total_lines = sum(1 for _ in open(TSV, "r", encoding="utf-8", errors="replace"))
    safe_print(f"[INFO] TSV: {total_lines} linhas")
    CHUNK = 500
    import os
    workers = max(1, (os.cpu_count() or 2) * 2)  
    safe_print(f"[INFO] {workers} workers, chunks de {CHUNK}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    done = 0
    total_pairs = 0
    start = time.time()
    last_update = start
    with open(OUT, "w", encoding="utf-8") as fout, \
         open(TSV, "r", encoding="utf-8", errors="replace") as fin, \
         Pool(processes=workers) as pool:
        try:
            while True:
                chunk = []
                for _ in range(CHUNK):
                    line = fin.readline()
                    if not line: break
                    chunk.append(line)
                if not chunk: break
                sub = max(1, len(chunk) // workers)
                parts = [chunk[i:i + sub] for i in range(0, len(chunk), sub)]
                results = pool.map(process_chunk, parts)
                for batch in results:
                    for p in batch:
                        fout.write(json.dumps(p, ensure_ascii=False) + "\n")
                        total_pairs += 1
                done += len(chunk)
                now = time.time()
                if now - last_update >= 0.5 or done >= total_lines:
                    safe_print(progress_bar(done, total_lines, now - start))
                    last_update = now
        except KeyboardInterrupt: safe_print("\n[!] Interrompido pelo usuário — gravando o que já foi processado...")
        except Exception as e:
            safe_print(f"[ER] {type(e).__name__}: {e}")
            return 1
    elapsed = time.time() - start
    safe_print(f"\n[OK] {total_pairs} pares extraídos em {elapsed:.1f}s")
    safe_print(f"[OK] {OUT}")
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/10_train_disambig.py`
- **Complexity:** 18 | **Status:** stable
- **Functions:** safe_print, progress, run_baseline, build_lr_sample, build_features, run_lr, run_tree_models, main

```python
# -*- coding: utf-8 -*-
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PAIRS = ROOT / "data" / "tatoeba_en_pt" / "disambig_pairs.jsonl"
OUT = ROOT / "build" / "disambig_benchmark.json"
LR_MODEL_PATH = ROOT / "build" / "disambig_lr_model.json"
sys.path.insert(0, str(ROOT / "scripts"))
from importlib import import_module
repo = import_module("06_language_repository")
import numpy as np
sys.path.insert(0, str(ROOT.parents[1]))
from doxoade.research.machine_learning.ml_core.from_scratch.logistic_regression import LogisticRegression
from doxoade.research.machine_learning.ml_core.from_scratch.decision_tree import DecisionTreeClassifier
from doxoade.research.machine_learning.ml_core.from_scratch.random_forest import RandomForestClassifier
ARTICLES = {"the", "a", "an"}
PREPS = {"in", "on", "at", "of", "for", "with", "by", "from", "to"}
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def progress(done, total, elapsed, label=""):
    pct = done / max(total, 1) * 100
    width = 30
    filled = int(width * done / max(total, 1))
    bar = "█" * filled + "░" * (width - filled)
    rate = done / elapsed if elapsed > 0 else 0
    eta = (total - done) / rate if rate > 0 else 0
    safe_print(f"[{label} {bar}] {pct:5.1f}% ({done}/{total}) {rate:.0f}/s ETA {eta:.0f}s")
def run_baseline(pairs):
    t0 = time.time()
    correct = 0
    total = len(pairs)
    for i, p in enumerate(pairs):
        tr = repo.translate(p["word"], "en", "pt")
        if tr and tr[0]["text"].lower() == p["translation"]: correct += 1
        if (i + 1) % 5000 == 0 or i + 1 == total: progress(i + 1, total, time.time() - t0, "baseline")
    safe_print("")
    return correct / max(total, 1)
def build_lr_sample(pairs, sample_size=5000, seed=42):
    random.seed(seed)
    ambig = []
    word_first = {}
    for p in pairs:
        w = p["word"]
        if w not in word_first:
            tr = repo.translate(w, "en", "pt")
            if tr and len({t["text"].lower() for t in tr}) > 1: word_first[w] = tr[0]["text"].lower()
            else: word_first[w] = None
        if word_first[w] is not None: ambig.append(p)
    random.shuffle(ambig)
    pos, neg = [], []
    for p in ambig:
        label = 0 if p["translation"] == word_first[p["word"]] else 1
        (pos if label == 1 else neg).append((p, label))
        if len(pos) >= sample_size // 2 and len(neg) >= sample_size // 2: break
    sample = pos[:sample_size // 2] + neg[:sample_size // 2]
    random.shuffle(sample)
    return sample, word_first
def build_features(sample, top_word=1000, top_prev=200, top_next=200):
    w_counter = Counter(p["word"] for p, _ in sample)
    p_counter = Counter(p["prev"] for p, _ in sample)
    n_counter = Counter(p["next"] for p, _ in sample)
    words = [w for w, _ in w_counter.most_common(top_word)]
    prevs = [x for x, _ in p_counter.most_common(top_prev)]
    nexts = [x for x, _ in n_counter.most_common(top_next)]
    w_idx = {w: i for i, w in enumerate(words)}
    p_idx = {x: i for i, x in enumerate(prevs)}
    n_idx = {x: i for i, x in enumerate(nexts)}
    n_feat = len(words) + len(prevs) + len(nexts) + 7
    X = np.zeros((len(sample), n_feat))
    for i, (p, _) in enumerate(sample):
        w = p["word"]
        if w in w_idx: X[i, w_idx[w]] = 1.0
        if p["prev"] in p_idx: X[i, len(words) + p_idx[p["prev"]]] = 1.0
        if p["next"] in n_idx: X[i, len(words) + len(prevs) + n_idx[p["next"]]] = 1.0
        base = len(words) + len(prevs) + len(nexts)
        X[i, base + 0] = 1.0 if p["prev"] == "to" else 0.0
        X[i, base + 1] = 1.0 if p["prev"] in ARTICLES else 0.0
        X[i, base + 2] = 1.0 if p["prev"] in PREPS else 0.0
        X[i, base + 3] = 1.0 if w.endswith("ing") else 0.0
        X[i, base + 4] = 1.0 if w.endswith("ed") else 0.0
        X[i, base + 5] = 1.0 if w.endswith("s") else 0.0
        X[i, base + 6] = 1.0 if p["next"] == "" else 0.0
    return X, n_feat, words, prevs, nexts
def run_lr(pairs, sample_size=5000, seed=42):
    sample, word_first = build_lr_sample(pairs, sample_size, seed)
    safe_print(f"[INFO] LR amostra: {len(sample)}")
    X, n_feat, words, prevs, nexts = build_features(sample)
    y = np.array([label for _, label in sample])
    split = int(len(sample) * 0.8)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]
    try:
        lr = LogisticRegression(learning_rate=0.1, n_iterations=500)
        lr.fit(X_train, y_train)
        train_acc = float(np.mean(lr.predict(X_train) == y_train))
        test_acc = float(np.mean(lr.predict(X_test) == y_test))
        model_data = {
            "weights": lr.weights.tolist(),
            "bias": float(lr.bias),
            "word_vocab": {w: i for i, w in enumerate(words)},
            "prev_vocab": {x: i for i, x in enumerate(prevs)},
            "next_vocab": {x: i for i, x in enumerate(nexts)},
            "n_features": n_feat,
            "word_first": word_first,
        }
        LR_MODEL_PATH.write_text(json.dumps(model_data, ensure_ascii=False), encoding="utf-8")
        return {"train": train_acc, "test": test_acc}
    except Exception as e:
        safe_print(f"[WARN] LR falhou: {e}")
        return None
def run_tree_models(pairs, sample_size=5000, seed=42):
    sample, _ = build_lr_sample(pairs, sample_size, seed)
    safe_print(f"[INFO] Tree amostra: {len(sample)}")
    X, n_feat, _, _, _ = build_features(sample)
    trans_idx = {}
    y = []
    for p, _ in sample:
        if p["translation"] not in trans_idx: trans_idx[p["translation"]] = len(trans_idx)
        y.append(trans_idx[p["translation"]])
    y = np.array(y)
    split = int(len(sample) * 0.8)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]
    out = {}
    for name, cls, kwargs in [
        ("decision_tree", DecisionTreeClassifier, {"max_depth": 10}),
        ("random_forest", RandomForestClassifier, {"n_estimators": 20, "max_depth": 10}),
    ]:
        try:
            model = cls(random_state=seed, **kwargs)
            model.fit(X_train, y_train)
            acc = float(np.mean(model.predict(X_test) == y_test))
            out[name] = acc
        except Exception as e:
            safe_print(f"[WARN] {name} falhou: {e}")
            out[name] = None
    return out
def main() -> int:
    if not PAIRS.exists():
        safe_print(f"[ER] pairs ausente: {PAIRS}")
        return 1
    t0 = time.time()
    safe_print(f"[INFO] Carregando {PAIRS} ...")
    pairs = [json.loads(l) for l in PAIRS.read_text(encoding="utf-8").splitlines() if l.strip()]
    safe_print(f"[INFO] {len(pairs)} pares em {time.time()-t0:.1f}s")
    base_acc = run_baseline(pairs)
    lr_result = run_lr(pairs)
    tree_result = run_tree_models(pairs)
    lr_train = lr_result["train"] if lr_result else None
    lr_test = lr_result["test"] if lr_result else None
    result = {
        "pairs_total": len(pairs),
        "baseline_accuracy": round(base_acc, 4),
        "logistic_regression_train_accuracy": round(lr_train, 4) if lr_train is not None else None,
        "logistic_regression_test_accuracy": round(lr_test, 4) if lr_test is not None else None,
        "decision_tree_test_accuracy": round(tree_result["decision_tree"], 4) if tree_result["decision_tree"] is not None else None,
        "random_forest_test_accuracy": round(tree_result["random_forest"], 4) if tree_result["random_forest"] is not None else None,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    safe_print(f"[RESULT] baseline={base_acc:.4f} | "
               f"LR-train={lr_train} | LR-test={lr_test} | "
               f"DT={result['decision_tree_test_accuracy']} | "
               f"RF={result['random_forest_test_accuracy']}")
    safe_print(f"[OK] {OUT}")
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/_probe_alignment_quality.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** safe_print, main

```python
# -*- coding: utf-8 -*-
import json
import random
import sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PAIRS = ROOT / "data" / "tatoeba_en_pt" / "disambig_pairs.jsonl"
sys.path.insert(0, str(ROOT / "scripts"))
from importlib import import_module
repo = import_module("06_language_repository")
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def main() -> int:
    if not PAIRS.exists():
        safe_print(f"[ER] pairs ausente: {PAIRS}")
        return 1
    pairs = [json.loads(l) for l in PAIRS.read_text(encoding="utf-8").splitlines() if l.strip()]
    safe_print(f"[INFO] {len(pairs)} pares")
    same_as_first = 0
    ambiguous = 0
    trans_counter = Counter()
    for p in pairs:
        tr = repo.translate(p["word"], "en", "pt")
        if not tr: continue
        first = tr[0]["text"].lower()
        if p["translation"] == first: same_as_first += 1
        if len({t["text"].lower() for t in tr}) > 1: ambiguous += 1
        trans_counter[p["translation"]] += 1
    total = len(pairs)
    safe_print(f"\n=== 1) Tradução escolhida == 1ª do dicionário ===")
    safe_print(f"  {same_as_first}/{total} = {same_as_first/total*100:.1f}%")
    safe_print(f"  (se ~= baseline 56.8%, o alinhamento só confirma o baseline)")
    safe_print(f"\n=== 2) Pares com palavra ambígua (>1 tradução) ===")
    safe_print(f"  {ambiguous}/{total} = {ambiguous/total*100:.1f}%")
    safe_print(f"\n=== 3) Top 15 traduções mais frequentes ===")
    for t, c in trans_counter.most_common(15): safe_print(f"  {t!r}: {c} ({c/total*100:.1f}%)")
    safe_print(f"\n=== 4) Amostra de 20 pares (aleatória) ===")
    random.seed(42)
    sample = random.sample(pairs, min(20, len(pairs)))
    for i, p in enumerate(sample):
        tr = repo.translate(p["word"], "en", "pt")
        cands = [t["text"] for t in tr] if tr else []
        safe_print(f"  [{i+1}] word={p['word']!r} escolhida={p['translation']!r} "
                   f"cands={cands[:5]}")
        safe_print(f"       en: {p['en_sent'][:80]}")
        safe_print(f"       pt: {p['pt_sent'][:80]}")
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Poseidon] `doxoade/research/language/scripts/_probe_collisions.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** main

```python
# -*- coding: utf-8 -*-
import json
import sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
JSONL = ROOT / "build" / "records_normalized.jsonl"
def main() -> int:
    if not JSONL.exists():
        print(f"[ER] ausente: {JSONL}")
        return 1
    norm_to_raws = defaultdict(set)
    raw_to_count = defaultdict(int)
    records = 0
    with open(JSONL, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            records += 1
            rec = json.loads(line)
            raw = rec.get("lemma")
            norm = rec.get("lemma_norm")
            if norm is None: continue
            norm_to_raws[norm].add(raw)
            raw_to_count[raw] += 1
    dup_raws = {k: v for k, v in raw_to_count.items() if v > 1}
    collisions = {k: v for k, v in norm_to_raws.items() if len(v) > 1}
    print(f"records              : {records}")
    print(f"lemma_raw uniques    : {len(raw_to_count)}")
    print(f"lemma_norm uniques   : {len(norm_to_raws)}")
    print(f"lemma_raw duplicados : {len(dup_raws)}")
    for k, v in dup_raws.items(): print(f"  raw dup: {k!r} x{v}")
    print(f"colisões de norm     : {len(collisions)}")
    for k, v in sorted(collisions.items()): print(f"  norm={k!r} -> raws={sorted(v)}")
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/_probe_inference.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** safe_print, q1_strong_synonyms, q2_indirect_translation, q3_weight_dist, q4_clusters, q5_triangle, main

```python
# -*- coding: utf-8 -*-
import json
import sqlite3
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
GRAPH = ROOT / "build" / "lexical_graph.sqlite"
EN_DB = ROOT / "build" / "freedict_eng_por.sqlite"
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def q1_strong_synonyms(conn, limit=20):
    safe_print("\n=== Q1: Sinônimos fortes (weight > 1) ===")
    rows = conn.execute(
        "SELECT n1.lemma_norm, n2.lemma_norm, e.weight, e.meta_json "
        "FROM edges e "
        "JOIN nodes n1 ON n1.id = e.src_id "
        "JOIN nodes n2 ON n2.id = e.dst_id "
        "WHERE e.type = 'synonym' AND e.weight > 1 "
        "ORDER BY e.weight DESC, n1.lemma_norm, n2.lemma_norm "
        "LIMIT ?", (limit,)
    ).fetchall()
    safe_print(f"total com weight>1 (limit {limit}): {len(rows)}")
    for r in rows:
        vias = json.loads(r[3]).get("vias", []) if r[3] else []
        safe_print(f"  {r[0]} <-> {r[1]}  weight={r[2]:.0f}  vias={vias}")
def q2_indirect_translation(conn, en_conn, limit=20):
    safe_print("\n=== Q2: Tradução indireta (EN sem tradução direta, via sinônimo) ===")
    rows = conn.execute(
        "SELECT n.id, n.lemma_norm "
        "FROM nodes n "
        "WHERE n.lang = 'en' "
        "AND NOT EXISTS (SELECT 1 FROM edges e WHERE e.src_id = n.id AND e.type='direct') "
        "AND EXISTS (SELECT 1 FROM edges e WHERE e.src_id = n.id AND e.type='synonym') "
        "ORDER BY n.lemma_norm LIMIT ?", (limit,)
    ).fetchall()
    safe_print(f"EN sem direct mas com synonym (limit {limit}): {len(rows)}")
    for r in rows[:limit]:
        node_id, norm = r
        syn_rows = conn.execute(
            "SELECT n2.lemma_norm, n2.id FROM edges e "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE e.src_id = ? AND e.type='synonym' "
            "AND EXISTS (SELECT 1 FROM edges e2 WHERE e2.src_id = n2.id AND e2.type='direct') "
            "ORDER BY e.weight DESC LIMIT 3", (node_id,)
        ).fetchall()
        if not syn_rows: continue
        syn_norm, syn_id = syn_rows[0][0], syn_rows[0][1]
        trans = conn.execute(
            "SELECT n3.lemma_norm FROM edges e3 "
            "JOIN nodes n3 ON n3.id = e3.dst_id "
            "WHERE e3.src_id = ? AND e3.type='direct' LIMIT 3", (syn_id,)
        ).fetchall()
        trans_list = [t[0] for t in trans]
        safe_print(f"  {norm} -> via {syn_norm} -> {trans_list}")
def q3_weight_dist(conn):
    safe_print("\n=== Q3: Distribuição de weight dos synonym ===")
    rows = conn.execute(
        "SELECT weight, COUNT(*) FROM edges WHERE type='synonym' "
        "GROUP BY weight ORDER BY weight"
    ).fetchall()
    for w, c in rows: safe_print(f"  weight={w:.0f}: {c} pares")
def q4_clusters(conn, limit=10):
    safe_print(f"\n=== Q4: Clusters (norm PT com mais parceiros EN), top {limit} ===")
    rows = conn.execute(
        "SELECT n2.lemma_norm, COUNT(*) as c "
        "FROM edges e JOIN nodes n2 ON n2.id = e.src_id "
        "WHERE e.type='synonym' AND n2.lang='en' "
        "GROUP BY n2.lemma_norm ORDER BY c DESC LIMIT ?", (limit,)
    ).fetchall()
    for norm, c in rows: safe_print(f"  {norm}: {c} sinônimos")
def q5_triangle(conn, words=("house", "home", "water", "book", "run")):
    safe_print(f"\n=== Q5: Triângulos (EN→PT→EN) para {words} ===")
    for w in words:
        rows = conn.execute(
            "SELECT n2.lemma_norm FROM edges e "
            "JOIN nodes n1 ON n1.id = e.src_id "
            "JOIN nodes n2 ON n2.id = e.dst_id "
            "WHERE n1.lemma_norm = ? AND n1.lang = 'en' AND e.type='direct'", (w,)
        ).fetchall()
        pt_words = [r[0] for r in rows]
        back = []
        for pt in pt_words[:5]:
            r2 = conn.execute(
                "SELECT n3.lemma_norm FROM edges e2 "
                "JOIN nodes n2 ON n2.id = e2.src_id "
                "JOIN nodes n3 ON n3.id = e2.dst_id "
                "WHERE n2.lemma_norm = ? AND n2.lang = 'pt' AND e2.type='direct'", (pt,)
            ).fetchall()
            back.extend(x[0] for x in r2)
        back = sorted(set(back))
        safe_print(f"  {w} -> PT {pt_words} -> EN {back}")
def main() -> int:
    if not GRAPH.exists():
        safe_print(f"[ER] grafo ausente: {GRAPH}")
        return 1
    conn = sqlite3.connect(str(GRAPH))
    try:
        q1_strong_synonyms(conn)
        q2_indirect_translation(conn, None)
        q3_weight_dist(conn)
        q4_clusters(conn)
        q5_triangle(conn)
    finally: conn.close()
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Poseidon] `doxoade/research/language/scripts/_probe_lr_generalization.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** safe_print, main

```python
# -*- coding: utf-8 -*-
import json
import random
import sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PAIRS = ROOT / "data" / "tatoeba_en_pt" / "disambig_pairs.jsonl"
sys.path.insert(0, str(ROOT / "scripts"))
from importlib import import_module
repo = import_module("06_language_repository")
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def main() -> int:
    if not PAIRS.exists():
        safe_print(f"[ER] pairs ausente: {PAIRS}")
        return 1
    pairs = [json.loads(l) for l in PAIRS.read_text(encoding="utf-8").splitlines() if l.strip()]
    safe_print(f"[INFO] {len(pairs)} pares")
    random.seed(42)
    ambig = []
    word_first = {}
    for p in pairs:
        w = p["word"]
        if w not in word_first:
            tr = repo.translate(w, "en", "pt")
            if tr and len({t["text"].lower() for t in tr}) > 1: word_first[w] = tr[0]["text"].lower()
            else: word_first[w] = None
        if word_first[w] is not None: ambig.append(p)
    random.shuffle(ambig)
    pos, neg = [], []
    for p in ambig:
        label = 0 if p["translation"] == word_first[p["word"]] else 1
        (pos if label == 1 else neg).append((p, label))
        if len(pos) >= 10000 and len(neg) >= 10000: break
    sample = pos[:10000] + neg[:10000]
    random.shuffle(sample)
    split = int(len(sample) * 0.8)
    train, test = sample[:split], sample[split:]
    train_ctx = Counter((p["word"], p["prev"], p["next"]) for p, _ in train)
    test_ctx = Counter((p["word"], p["prev"], p["next"]) for p, _ in test)
    total_test = len(test)
    seen = sum(1 for ctx, c in test_ctx.items() if ctx in train_ctx for _ in range(c))
    unseen = total_test - seen
    safe_print(f"\n=== 1) Contextos (word, prev, next) ===")
    safe_print(f"  treino: {len(train)} pares, {len(train_ctx)} contextos únicos")
    safe_print(f"  teste: {len(test)} pares, {len(test_ctx)} contextos únicos")
    safe_print(f"  contextos do teste VISTOS no treino: {seen}/{total_test} "
               f"({seen/total_test*100:.1f}%)")
    safe_print(f"  contextos do teste NOVOS: {unseen}/{total_test} "
               f"({unseen/total_test*100:.1f}%)")
    train_word = Counter(p["word"] for p, _ in train)
    seen_w = sum(1 for p, _ in test if p["word"] in train_word)
    safe_print(f"\n=== 2) Só word ===")
    safe_print(f"  palavras do teste VISTAS no treino: {seen_w}/{total_test} "
               f"({seen_w/total_test*100:.1f}%)")
    freq = Counter(train_ctx.values())
    safe_print(f"\n=== 3) Frequência dos contextos no treino ===")
    for k in sorted(freq)[:10]: safe_print(f"  {k}x: {freq[k]} contextos")
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Dionísio] `doxoade/research/language/scripts/_probe_multi_trans.py`
- **Complexity:** 13 | **Status:** stable
- **Functions:** lname, main

```python
# -*- coding: utf-8 -*-
import sys, xml.etree.ElementTree as ET
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = ROOT / "build" / "src"
def lname(tag): return tag.split("}")[-1] if "}" in tag else tag
def main():
    teis = sorted(SRC_ROOT.rglob("*.tei"))
    if not teis: print("[ER] sem tei"); return 1
    tei = max(teis, key=lambda p: p.stat().st_size)
    multi_any = 0      
    multi_in_sense = 0 
    multi_multi_sense = 0  
    only_multi_sense = 0   
    for _e, elem in ET.iterparse(str(tei), events=("end",)):
        if lname(elem.tag) != "entry": continue
        per_sense = []
        for s in elem:
            if lname(s.tag) != "sense": continue
            c = 0
            for cit in s:
                if lname(cit.tag) == "cit" and cit.get("type") == "trans":
                    for q in cit:
                        if lname(q.tag) == "quote" and (q.text or "").strip(): c += 1
            per_sense.append(c)
        total = sum(per_sense)
        if total > 1:
            multi_any += 1
            if any(c > 1 for c in per_sense): multi_in_sense += 1
            if len([c for c in per_sense if c > 0]) > 1 and all(c <= 1 for c in per_sense):
                multi_multi_sense += 1
                only_multi_sense += 1
        elem.clear()
    print(f"multi_any          (>1 no total)          : {multi_any}")
    print(f"multi_in_sense     (>1 em uma sense)      : {multi_in_sense}")
    print(f"only_multi_sense   (só múltiplas senses)  : {only_multi_sense}")
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/_probe_pos_case.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** main

```python
# -*- coding: utf-8 -*-
import json
import sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
JSONL = ROOT / "build" / "records_normalized.jsonl"
def main() -> int:
    if not JSONL.exists():
        print(f"[ER] ausente: {JSONL}")
        return 1
    pos_raw_counter = Counter()
    pos_norm_counter = Counter()
    case_change = Counter()  
    records = 0
    with_pos = 0
    with open(JSONL, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            records += 1
            rec = json.loads(line)
            raw = rec.get("pos")
            norm = rec.get("pos_norm")
            if raw is None: continue
            with_pos += 1
            pos_raw_counter[raw] += 1
            pos_norm_counter[norm] += 1
            if raw != norm: case_change[(raw, norm)] += 1
    print(f"records            : {records}")
    print(f"com pos            : {with_pos} ({with_pos/max(records,1)*100:.1f}%)")
    print(f"pos_raw distintos  : {len(pos_raw_counter)}")
    print(f"pos_norm distintos : {len(pos_norm_counter)}")
    print(f"pares raw!=norm    : {len(case_change)}")
    if case_change:
        print("  exemplos raw -> norm (não-triviais):")
        for (raw, norm), n in case_change.most_common(20): print(f"    {raw!r} -> {norm!r} x{n}")
    print("pos_raw mais comuns (top 15):")
    for k, v in pos_raw_counter.most_common(15): print(f"  {k!r:<20} x{v}")
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/_probe_pos_disambig.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** safe_print, main
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
EN_DB = ROOT / "build" / "freedict_eng_por.sqlite"
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def main() -> int:
    if not EN_DB.exists():
        safe_print(f"[ER] ausente: {EN_DB}")
        return 1
    conn = sqlite3.connect(str(EN_DB))
    try:
        total = conn.execute("SELECT COUNT(*) FROM lemmas").fetchone()[0]
        with_pos = conn.execute(
            "SELECT COUNT(*) FROM lemmas WHERE pos_norm IS NOT NULL").fetchone()[0]
        safe_print(f"=== 1) Cobertura POS ===")
        safe_print(f"lemas EN: {total}, com pos: {with_pos} "
                   f"({with_pos/total*100:.1f}%)")
        safe_print(f"\n=== 2) Palavras ambíguas (vários POS) ===")
        rows = conn.execute(
            "SELECT lemma_norm, COUNT(DISTINCT pos_norm) as n_pos, "
            "       COUNT(DISTINCT t.norm) as n_trans "
            "FROM lemmas l "
            "LEFT JOIN senses s ON s.lemma_id = l.id "
            "LEFT JOIN translations t ON t.sense_id = s.id "
            "WHERE l.pos_norm IS NOT NULL "
            "GROUP BY lemma_norm HAVING n_pos > 1 "
            "ORDER BY n_trans DESC LIMIT 20"
        ).fetchall()
        safe_print(f"lemas com >1 POS: {len(rows)} (top 20 por traduções)")
        for r in rows: safe_print(f"  {r[0]}: {r[1]} POS, {r[2]} traduções")
        safe_print(f"\n=== 2b) Detalhe POS×tradução (amostras) ===")
        for w in ["walk", "house", "light", "book", "run", "water", "love"]:
            r = conn.execute(
                "SELECT l.pos_norm, s.id, s.sense_n, t.form "
                "FROM lemmas l JOIN senses s ON s.lemma_id = l.id "
                "JOIN translations t ON t.sense_id = s.id "
                "WHERE l.lemma_norm = ? ORDER BY s.id, t.id", (w,)
            ).fetchall()
            if not r:
                safe_print(f"  {w}: (miss)")
                continue
            by_pos = defaultdict(list)
            for pos, sid, sn, form in r: by_pos[pos or "<no_pos>"].append(form)
            safe_print(f"  {w}:")
            for pos, forms in by_pos.items(): safe_print(f"    pos={pos!r}: {forms[:6]}")
        safe_print(f"\n=== 3) Cobertura POS em tokens de frase ===")
        for phrase in ["joe walk to your mother house",
                       "the book is on the table",
                       "i love to run in the park"]:
            tokens = phrase.split()
            covered = 0
            for t in tokens:
                r = conn.execute(
                    "SELECT pos_norm FROM lemmas WHERE lemma_norm = ?",
                    (t.lower(),)).fetchall()
                if r and any(x[0] for x in r): covered += 1
            safe_print(f"  '{phrase}': {covered}/{len(tokens)} tokens com pos")
        safe_print(f"\n=== 4) Co-ocorrência POS prev→cur (top) ===")
        for w in ["the", "a", "to", "of", "in", "on", "is", "are"]:
            r = conn.execute(
                "SELECT pos_norm FROM lemmas WHERE lemma_norm = ?",
                (w,)).fetchall()
            safe_print(f"  '{w}' -> {r}")
    finally: conn.close()
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/research/language/scripts/_probe_pt_anchor_miss.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** strip_accents, probe, main

```python
# -*- coding: utf-8 -*-
import sqlite3
import sys
import unicodedata
from pathlib import Path
def strip_accents(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(c for c in nfkd if not unicodedata.combining(c))
def probe(conn, anchor: str) -> dict:
    out = {"anchor": anchor, "variants": {}}
    out["variants"]["exact"] = conn.execute(
        "SELECT lemma_raw, lemma_norm FROM lemmas WHERE lemma_norm = ?",
        (anchor,)).fetchall()
    out["variants"]["casefold"] = conn.execute(
        "SELECT lemma_raw, lemma_norm FROM lemmas WHERE LOWER(lemma_norm) = LOWER(?)",
        (anchor,)).fetchall()
    no_accent = strip_accents(anchor)
    if no_accent != anchor:
        out["variants"]["no_accent"] = conn.execute(
            "SELECT lemma_raw, lemma_norm FROM lemmas WHERE lemma_norm = ?",
            (no_accent,)).fetchall()
    out["variants"]["prefix"] = conn.execute(
        "SELECT lemma_raw, lemma_norm FROM lemmas WHERE lemma_norm LIKE ? LIMIT 10",
        (anchor + "%",)).fetchall()
    out["variants"]["substring"] = conn.execute(
        "SELECT lemma_raw, lemma_norm FROM lemmas WHERE lemma_norm LIKE ? LIMIT 10",
        ("%" + anchor + "%",)).fetchall()
    return out
def main() -> int:
    if len(sys.argv) < 3:
        print("uso: _probe_pt_anchor_miss.py <sqlite> <anchor1> [<anchor2> ...]")
        return 1
    sqlite_path = Path(sys.argv[1])
    anchors = sys.argv[2:]
    if not sqlite_path.exists():
        print(f"[ER] sqlite ausente: {sqlite_path}")
        return 1
    conn = sqlite3.connect(str(sqlite_path))
    try:
        for a in anchors:
            print(f"\n=== anchor={a!r} ===")
            r = probe(conn, a)
            for name, rows in r["variants"].items():
                if rows:
                    print(f"  {name}: {len(rows)} match(es)")
                    for raw, norm in rows: print(f"    raw={raw!r} norm={norm!r}")
                else: print(f"  {name}: 0")
    finally: conn.close()
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Poseidon] `doxoade/research/language/scripts/_probe_pt_collisions.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** main

```python
import json
import sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
JSONL = ROOT / "build" / "records_normalized_por_eng.jsonl"
def main() -> int:
    if not JSONL.exists():
        print(f"[ER] ausente: {JSONL}")
        return 1
    norm_to_raws = defaultdict(set)
    records = 0
    with open(JSONL, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            records += 1
            rec = json.loads(line)
            raw = rec.get("lemma")
            norm = rec.get("lemma_norm")
            if norm is None: continue
            norm_to_raws[norm].add(raw)
    collisions = {k: sorted(v) for k, v in norm_to_raws.items() if len(v) > 1}
    print(f"records           : {records}")
    print(f"lemma_raw uniques : {sum(len(v) for v in norm_to_raws.values())}")
    print(f"lemma_norm uniques: {len(norm_to_raws)}")
    print(f"colisões          : {len(collisions)}")
    print()
    for norm, raws in sorted(collisions.items()):
        print(f"  norm={norm!r}")
        for r in raws: print(f"    raw={r!r}")
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Dionísio] `doxoade/research/language/scripts/_probe_tei_structure.py`
- **Complexity:** 28 | **Status:** stable
- **Functions:** find_tei, safe_print, log, lname, main
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = ROOT / "build" / "src"
LOG = ROOT / "build" / "logs" / "_probe_tei.log"
def find_tei() -> Path | None:
    candidates = sorted(SRC_ROOT.rglob("*.tei")) + sorted(SRC_ROOT.rglob("*.xml"))
    if not candidates: return None
    teis = [p for p in candidates if p.suffix.lower() == ".tei"]
    pool = teis or candidates
    return max(pool, key=lambda p: p.stat().st_size)
def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try: print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception: print(msg.encode("ascii", errors="replace").decode("ascii"))
def log(msg: str) -> None:
    safe_print(msg)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(msg + "\n")
def lname(tag: str) -> str:
    return tag.split("}")[-1] if "}" in tag else tag
def main() -> int:
    tei = find_tei()
    if tei is None:
        safe_print(f"[ER] Nenhum .tei/.xml encontrado em {SRC_ROOT}")
        return 1
    TEI = tei
    log(f"[PROBE] Arquivo: {TEI} ({TEI.stat().st_size} bytes)")
    if not TEI.exists():
        safe_print(f"[ER] TEI não encontrado: {TEI}")
        return 1
    if LOG.exists(): LOG.unlink()
    log(f"[PROBE] Arquivo: {TEI} ({TEI.stat().st_size} bytes)")
    entries_total = 0
    lemmas = set()
    cit_types = Counter()
    forms_kinds = Counter()
    entries_with_pos = 0
    entries_with_gen = 0
    entries_no_trans = 0
    entries_with_multiple_trans = 0
    samples = []
    context = ET.iterparse(str(TEI), events=("end",))
    for _event, elem in context:
        if lname(elem.tag) != "entry": continue
        entries_total += 1
        lemma = None
        for form in elem.iter():
            if lname(form.tag) == "form":
                orth = next((c for c in form if lname(c.tag) == "orth"), None)
                if orth is not None and orth.text:
                    lemma = orth.text.strip()
                    forms_kinds[lname(form.tag)] += 1
                    break
        if lemma: lemmas.add(lemma)
        has_pos = False
        has_gen = False
        for g in elem.iter():
            if lname(g.tag) == "gramGrp":
                if any(lname(c.tag) == "pos" for c in g): has_pos = True
                if any(lname(c.tag) == "gen" for c in g): has_gen = True
        if has_pos: entries_with_pos += 1
        if has_gen: entries_with_gen += 1
        trans_quotes = []
        for cit in elem.iter():
            if lname(cit.tag) == "cit":
                ctype = cit.get("type", "<none>")
                cit_types[ctype] += 1
                if ctype == "trans":
                    for q in cit.iter():
                        if lname(q.tag) == "quote" and q.text: trans_quotes.append(q.text.strip())
        if not trans_quotes: entries_no_trans += 1
        elif len(trans_quotes) > 1: entries_with_multiple_trans += 1
        if len(samples) < 3:
            raw = ET.tostring(elem, encoding="unicode")
            samples.append(raw)
        elem.clear()
    log("")
    log("=== RESUMO ===")
    log(f"entries_total          : {entries_total}")
    log(f"lemmas_unique          : {len(lemmas)}")
    log(f"entries_with_pos       : {entries_with_pos}")
    log(f"entries_with_gen       : {entries_with_gen}")
    log(f"entries_no_trans       : {entries_no_trans}")
    log(f"entries_multiple_trans : {entries_with_multiple_trans}")
    log("")
    log("cit types (contagem):")
    for k, v in cit_types.most_common(): log(f"  {k:<15} : {v}")
    log("")
    log("form kinds (contagem):")
    for k, v in forms_kinds.most_common(): log(f"  {k:<15} : {v}")
    log("")
    log("=== 3 ENTRADAS DE AMOSTRA (raw) ===")
    for i, s in enumerate(samples, 1):
        log(f"--- amostra {i} ---")
        log(s)
        log("")
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Poseidon] `doxoade/research/language/scripts/_regression_check.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** run_case, main

```python
# -*- coding: utf-8 -*-
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
PY = sys.executable
CASES = [
    ("cap0 eng-por selftest", "00_probe_and_extract.py",
     ["--selftest"]),
    ("cap0 por-eng selftest", "00_probe_and_extract.py",
     ["--report=build/probe_report_por_eng.json", "--selftest"]),
    ("cap1 eng-por selftest", "01_parse_source.py", ["--selftest"]),
    ("cap1 por-eng selftest", "01_parse_source.py",
     ["--src=build/src/por-eng", "--jsonl=build/records_por_eng.jsonl",
      "--report=build/extraction_report_por_eng.json", "--selftest"]),
    ("cap2 eng-por selftest", "02_normalize.py", ["--selftest"]),
    ("cap2 eng-por selftest-baseline", "02_normalize.py", ["--selftest-baseline"]),
    ("cap2 por-eng selftest", "02_normalize.py",
     ["--input=build/records_por_eng.jsonl",
      "--output=build/records_normalized_por_eng.jsonl",
      "--report=build/normalize_report_por_eng.json",
      "--baseline=build/baseline_por_eng.json",
      "--strip-accents-lemma=false", "--selftest"]),
    ("cap2 por-eng selftest-baseline", "02_normalize.py",
     ["--input=build/records_por_eng.jsonl",
      "--output=build/records_normalized_por_eng.jsonl",
      "--report=build/normalize_report_por_eng.json",
      "--baseline=build/baseline_por_eng.json",
      "--strip-accents-lemma=false", "--selftest-baseline"]),
    ("cap3 eng-por selftest", "03_build_index.py", ["--selftest"]),
    ("cap3 eng-por selftest-baseline", "03_build_index.py", ["--selftest-baseline"]),
    ("cap3 por-eng selftest", "03_build_index.py",
     ["--input=build/records_normalized_por_eng.jsonl",
      "--db=build/freedict_por_eng.sqlite",
      "--report=build/index_report_por_eng.json",
      "--baseline=build/baseline_index_por_eng.json",
      "--tarball=freedict-por-eng-0.2.src.tar.xz",
      "--lang-lemma=pt", "--lang-trans=en", "--selftest"]),
    ("cap3 por-eng selftest-baseline", "03_build_index.py",
     ["--input=build/records_normalized_por_eng.jsonl",
      "--db=build/freedict_por_eng.sqlite",
      "--report=build/index_report_por_eng.json",
      "--baseline=build/baseline_index_por_eng.json",
      "--tarball=freedict-por-eng-0.2.src.tar.xz",
      "--lang-lemma=pt", "--lang-trans=en", "--selftest-baseline"]),
    ("cap4 eng-por selftest", "04_validate_anchors.py", ["--selftest"]),
    ("cap4 eng-por selftest-baseline", "04_validate_anchors.py", ["--selftest-baseline"]),
    ("cap4 por-eng selftest", "04_validate_anchors.py",
     ["--db=build/freedict_por_eng.sqlite",
      "--anchors=scripts/anchors_pt.json",
      "--report=build/anchors_report_por_eng.json",
      "--baseline=build/baseline_anchors_por_eng.json", "--selftest"]),
    ("cap4 por-eng selftest-baseline", "04_validate_anchors.py",
     ["--db=build/freedict_por_eng.sqlite",
      "--anchors=scripts/anchors_pt.json",
      "--report=build/anchors_report_por_eng.json",
      "--baseline=build/baseline_anchors_por_eng.json",
      "--selftest-baseline"]),
]
def run_case(label: str, script: str, args: list[str]) -> tuple[str, int, str, str]:
    cmd = [PY, str(SCRIPTS / script)] + args
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    return label, r.returncode, r.stdout, r.stderr
def main() -> int:
    print(f"== Regressão cruzada — {len(CASES)} casos ==")
    fails = []
    for label, script, args in CASES:
        _, code, stdout, stderr = run_case(label, script, args)
        status = "OK" if code == 0 else f"FAIL(exit={code})"
        print(f"  [{status}] {label}")
        if code != 0: fails.append((label, code, stdout, stderr))
    print()
    if fails:
        print(f"[FAIL] {len(fails)}/{len(CASES)} falharam:")
        for label, code, stdout, stderr in fails:
            print(f"\n--- {label} (exit={code}) ---")
            if stdout.strip():
                print("[stdout]")
                print(stdout)
            if stderr.strip():
                print("[stderr]")
                print(stderr)
        return 1
    print(f"[OK] {len(CASES)}/{len(CASES)} passaram")
    return 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Dionísio] `doxoade/research/language/scripts/intern_registry.md`
- **Complexity:** 27 | **Status:** stable_md
- **Functions:** Intern Registry — language/, 2026.12.08 — E08 — DeprecationWarning tarfile.extractall (Python 3.14), 2026.12.08 — E09 — Mojibake no console Windows ao exibir log UTF-8, 2026.12.08 — E11 — Layout duplicado do tarball FreeDict, 2026.12.08 — E12 — Pronúncia IPA presente no TEI, 2026.12.08 — E13 — Ambiguidade da métrica "entradas com múltiplas traduções", 2026.12.08 — E14 — Patch de sanity check fora de escopo (UnboundLocalError), 2026.12.08 — Capítulo 1: Parser TEI (FECHADO), 2026.12.08 — N2 — pos lowercase (decisão reversível), 2026.12.08 — PENDENTE Cap 3 — Colisão de lemma_norm (15772 → 15770), 2026.12.08 — E15 — Inferência errada de colisões no Cap 2, 2026.12.08 — E15 — Collisions_count contado errado no Cap 3, 2026.12.08 — E16 — Reversão de casefold em lemma_norm (P2), 2026.12.08 — N2 (fechado) — pos lowercase revertido, E16 — Status, N2 — Status (fechado), 2026.12.08 — Q44 — Selftest passivo (Caps 0–3) vs ativo (Cap 4+), 2026.12.09 — E25 — Variável do iterparse não inicializada (UnboundLocalError), 2026.12.09 — E21 — Colisões de lemma_norm em PT (54) vs EN (0), 2026.12.09 — E21 (em revisão) — Colisões de lemma_norm em PT (53)

```markdown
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
```

### ⚡ [Poseidon] `doxoade/research/machine_learning/ml_core/from_scratch/decision_tree.py`
- **Complexity:** 33 | **Status:** stable
- **Functions:** gini_impurity, information_gain, mse_reduction, __init__, is_leaf, __init__, fit, _build_tree, _find_best_split, _create_leaf, predict, _predict_single, score, get_params, __init__, fit, _build_tree, _find_best_split, predict, _predict_single, score, get_params

```python
import numpy as np
from typing import Optional, Tuple, Union
from collections import Counter
class Node:
    def __init__(self, feature_idx: Optional[int] = None, threshold: Optional[float] = None,
                 left: Optional['Node'] = None, right: Optional['Node'] = None,
                 value: Optional[Union[float, int]] = None, reduction: float = 0.0):
        self.feature_idx = feature_idx
        self.threshold = threshold
        self.left = left
        self.right = right
        self.value = value
        self.reduction = reduction
    def is_leaf(self) -> bool: return self.value is not None
def gini_impurity(y: np.ndarray) -> float:
    if len(y) == 0: return 0.0
    _, counts = np.unique(y, return_counts=True)
    probabilities = counts / len(y)
    return 1.0 - np.sum(probabilities ** 2)
def information_gain(y: np.ndarray, y_left: np.ndarray, y_right: np.ndarray) -> float:
    n = len(y)
    if n == 0: return 0.0
    parent_gini = gini_impurity(y)
    n_left, n_right = len(y_left), len(y_right)
    if n_left == 0 or n_right == 0: return 0.0
    weighted_child_gini = (n_left / n) * gini_impurity(y_left) + (n_right / n) * gini_impurity(y_right)
    return parent_gini - weighted_child_gini
def mse_reduction(y: np.ndarray, y_left: np.ndarray, y_right: np.ndarray) -> float:
    n = len(y)
    if n == 0: return 0.0
    parent_mse = np.var(y) if len(y) > 0 else 0.0
    n_left, n_right = len(y_left), len(y_right)
    if n_left == 0 or n_right == 0: return 0.0
    left_mse = np.var(y_left) if len(y_left) > 0 else 0.0
    right_mse = np.var(y_right) if len(y_right) > 0 else 0.0
    weighted_child_mse = (n_left / n) * left_mse + (n_right / n) * right_mse
    return parent_mse - weighted_child_mse
class DecisionTreeClassifier:
    def __init__(self, max_depth: Optional[int] = None, min_samples_split: int = 2,
                 min_impurity_decrease: float = 0.0, random_state: Optional[int] = None):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.random_state = random_state
        self.root = None
        self.n_classes = None
        self.n_features = None
        self.tree_depth = 0
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'DecisionTreeClassifier':
        X = np.array(X, dtype=float)
        y = np.array(y)
        if X.shape[0] != y.shape[0]: raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        self.n_features = X.shape[1]
        self.n_classes = len(np.unique(y))
        self.tree_depth = 0
        if self.random_state is not None: np.random.seed(self.random_state)
        self.root = self._build_tree(X, y, depth=0)
        return self
    def _build_tree(self, X: np.ndarray, y: np.ndarray, depth: int) -> Node:
        n_samples, n_features = X.shape
        if (self.max_depth is not None and depth >= self.max_depth) or \
           n_samples < self.min_samples_split or \
           len(np.unique(y)) == 1:
            return self._create_leaf(y)
        best_feature, best_threshold, best_reduction = self._find_best_split(X, y)
        if best_feature is None or best_reduction < self.min_impurity_decrease: return self._create_leaf(y)
        left_mask = X[:, best_feature] <= best_threshold
        right_mask = ~left_mask
        X_left, y_left = X[left_mask], y[left_mask]
        X_right, y_right = X[right_mask], y[right_mask]
        if len(y_left) == 0 or len(y_right) == 0: return self._create_leaf(y)
        left_child = self._build_tree(X_left, y_left, depth + 1)
        right_child = self._build_tree(X_right, y_right, depth + 1)
        self.tree_depth = max(self.tree_depth, depth + 1)
        return Node(
            feature_idx=best_feature,
            threshold=best_threshold,
            left=left_child,
            right=right_child,
            reduction=best_reduction
        )
    def _find_best_split(self, X: np.ndarray, y: np.ndarray) -> Tuple[Optional[int], Optional[float], float]:
        best_feature = None
        best_threshold = None
        best_reduction = -1.0  
        n_samples, n_features = X.shape
        for feature_idx in range(n_features):
            unique_values = np.unique(X[:, feature_idx])
            if len(unique_values) > 1: thresholds = (unique_values[:-1] + unique_values[1:]) / 2.0
            else: continue
            if len(thresholds) > 20: thresholds = np.percentile(thresholds, np.linspace(10, 90, 20))
            for threshold in thresholds:
                left_mask = X[:, feature_idx] <= threshold
                right_mask = ~left_mask
                y_left, y_right = y[left_mask], y[right_mask]
                if len(y_left) == 0 or len(y_right) == 0: continue
                reduction = information_gain(y, y_left, y_right)
                if reduction >= best_reduction:
                    best_feature = feature_idx
                    best_threshold = threshold
                    best_reduction = reduction
        return best_feature, best_threshold, best_reduction
    def _create_leaf(self, y: np.ndarray) -> Node:
        counter = Counter(y)
        most_common = counter.most_common(1)[0][0]
        return Node(value=most_common)
    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.root is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X, dtype=float)
        return np.array([self._predict_single(x, self.root) for x in X])
    def _predict_single(self, x: np.ndarray, node: Node) -> Union[int, float]:
        if node.is_leaf(): return node.value
        if x[node.feature_idx] <= node.threshold: return self._predict_single(x, node.left)
        else: return self._predict_single(x, node.right)
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        return np.mean(predictions == y)
    def get_params(self) -> dict:
        return {
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'min_impurity_decrease': self.min_impurity_decrease,
            'n_classes': self.n_classes,
            'n_features': self.n_features,
            'tree_depth': self.tree_depth
        }
class DecisionTreeRegressor:
    def __init__(self, max_depth: Optional[int] = None, min_samples_split: int = 2,
                 min_impurity_decrease: float = 0.0, random_state: Optional[int] = None):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.random_state = random_state
        self.root = None
        self.n_features = None
        self.tree_depth = 0
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'DecisionTreeRegressor':
        X = np.array(X, dtype=float)
        y = np.array(y, dtype=float)
        if X.shape[0] != y.shape[0]: raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        self.n_features = X.shape[1]
        self.tree_depth = 0
        if self.random_state is not None: np.random.seed(self.random_state)
        self.root = self._build_tree(X, y, depth=0)
        return self
    def _build_tree(self, X: np.ndarray, y: np.ndarray, depth: int) -> Node:
        n_samples, n_features = X.shape
        if (self.max_depth is not None and depth >= self.max_depth) or \
           n_samples < self.min_samples_split or \
           np.var(y) < 1e-10:
            return Node(value=np.mean(y))
        best_feature, best_threshold, best_reduction = self._find_best_split(X, y)
        if best_feature is None or best_reduction < self.min_impurity_decrease: return Node(value=np.mean(y))
        left_mask = X[:, best_feature] <= best_threshold
        right_mask = ~left_mask
        X_left, y_left = X[left_mask], y[left_mask]
        X_right, y_right = X[right_mask], y[right_mask]
        if len(y_left) == 0 or len(y_right) == 0: return Node(value=np.mean(y))
        left_child = self._build_tree(X_left, y_left, depth + 1)
        right_child = self._build_tree(X_right, y_right, depth + 1)
        self.tree_depth = max(self.tree_depth, depth + 1)
        return Node(
            feature_idx=best_feature,
            threshold=best_threshold,
            left=left_child,
            right=right_child,
            reduction=best_reduction
        )
    def _find_best_split(self, X: np.ndarray, y: np.ndarray) -> Tuple[Optional[int], Optional[float], float]:
        best_feature = None
        best_threshold = None
        best_reduction = 0.0
        n_samples, n_features = X.shape
        for feature_idx in range(n_features):
            thresholds = np.unique(X[:, feature_idx])
            if len(thresholds) > 20: thresholds = np.percentile(X[:, feature_idx], np.linspace(10, 90, 20))
            for threshold in thresholds:
                left_mask = X[:, feature_idx] <= threshold
                right_mask = ~left_mask
                y_left, y_right = y[left_mask], y[right_mask]
                if len(y_left) == 0 or len(y_right) == 0: continue
                reduction = mse_reduction(y, y_left, y_right)
                if reduction > best_reduction:
                    best_feature = feature_idx
                    best_threshold = threshold
                    best_reduction = reduction
        return best_feature, best_threshold, best_reduction
    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.root is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X, dtype=float)
        return np.array([self._predict_single(x, self.root) for x in X])
    def _predict_single(self, x: np.ndarray, node: Node) -> float:
        if node.is_leaf(): return node.value
        if x[node.feature_idx] <= node.threshold: return self._predict_single(x, node.left)
        else: return self._predict_single(x, node.right)
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        ss_res = np.sum((y - predictions) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    def get_params(self) -> dict:
        return {
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'min_impurity_decrease': self.min_impurity_decrease,
            'n_features': self.n_features,
            'tree_depth': self.tree_depth
        }
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do Decision Tree...")
    print("\n[TESTE 1] Classificação XOR (não-linear)")
    try:
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([0, 1, 1, 0])
        tree = DecisionTreeClassifier(max_depth=3, random_state=42)
        tree.fit(X, y)
        predictions = tree.predict(X)
        accuracy = tree.score(X, y)
        print(f"  Predições: {predictions}")
        print(f"  Esperado:  {y}")
        print(f"  Acurácia: {accuracy*100:.1f}%")
        print(f"  Profundidade da árvore: {tree.tree_depth}")
        assert accuracy >= 0.75, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        print("[OK] Teste 1 passou (XOR resolvido)")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 2] Classificação linear (2 classes gaussianas)")
    try:
        np.random.seed(42)
        X0 = np.random.randn(50, 2) + np.array([-2, -2])
        y0 = np.zeros(50)
        X1 = np.random.randn(50, 2) + np.array([2, 2])
        y1 = np.ones(50)
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        tree = DecisionTreeClassifier(max_depth=5, random_state=42)
        tree.fit(X_train, y_train)
        accuracy = tree.score(X_train, y_train)
        print(f"  Acurácia: {accuracy*100:.1f}%")
        print(f"  Profundidade da árvore: {tree.tree_depth}")
        assert accuracy >= 0.95, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        print("[OK] Teste 2 passou")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 3] Regressão (função linear y = 2x + noise)")
    try:
        np.random.seed(42)
        X_train = np.random.rand(100, 1) * 10
        y_train = 2 * X_train.flatten() + np.random.randn(100) * 0.5
        tree = DecisionTreeRegressor(max_depth=5, random_state=42)
        tree.fit(X_train, y_train)
        X_test = np.array([[1.0], [5.0], [9.0]])
        y_test = np.array([2.0, 10.0, 18.0])
        predictions = tree.predict(X_test)
        r2 = tree.score(X_test, y_test)
        print(f"  Predições: {predictions}")
        print(f"  Esperado:  {y_test}")
        print(f"  R² score: {r2:.4f}")
        print(f"  Profundidade da árvore: {tree.tree_depth}")
        assert r2 > 0.5, f"[ER] R² muito baixo: {r2:.4f}"
        print("[OK] Teste 3 passou")
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 4] Validação de parâmetros")
    try:
        tree = DecisionTreeClassifier(max_depth=0)
        tree.fit(np.array([[1, 2], [3, 4]]), np.array([0, 1]))
        assert tree.tree_depth == 0, f"[ER] tree_depth deveria ser 0, foi {tree.tree_depth}"
        print("[OK] Teste 4 passou (validações funcionando)")
    except Exception as e: print(f"[FALHA] Teste 4: {e}")
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Poseidon] `doxoade/research/machine_learning/ml_core/from_scratch/logistic_regression.py`
- **Complexity:** 14 | **Status:** stable
- **Functions:** sigmoid, cross_entropy_loss, __init__, fit, predict_proba, predict, accuracy, coefficients, decision_boundary
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import numpy as np
from typing import Optional, Tuple
def sigmoid(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, -500, 500)
    return 1.0 / (1.0 + np.exp(-x))
def cross_entropy_loss(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    eps = 1e-15
    y_pred = np.clip(y_pred, eps, 1 - eps)
    return -np.mean(y_true * np.log(y_pred) + (1 - y_true) * np.log(1 - y_pred))
class LogisticRegression:
    def __init__(self, learning_rate: float = 0.01, n_iterations: int = 1000, 
                 tol: float = 1e-6, fit_intercept: bool = True, 
                 random_state: Optional[int] = None):
        if learning_rate <= 0: raise ValueError(f"learning_rate deve ser > 0, recebido: {learning_rate}")
        if n_iterations < 1: raise ValueError(f"n_iterations deve ser >= 1, recebido: {n_iterations}")
        self.learning_rate = learning_rate
        self.n_iterations = n_iterations
        self.tol = tol
        self.fit_intercept = fit_intercept
        self.random_state = random_state
        self.weights = None
        self.bias = None
        self.loss_history = []
        self.n_features = None
    def fit(self, X: np.ndarray, y: np.ndarray, verbose: bool = False) -> 'LogisticRegression':
        X = np.array(X, dtype=float)
        y = np.array(y, dtype=float).flatten()
        if X.shape[0] != y.shape[0]: raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        unique_classes = np.unique(y)
        if not np.array_equal(unique_classes, [0, 1]): raise ValueError(f"y deve conter apenas 0 e 1, encontrado: {unique_classes}")
        n_samples, n_features = X.shape
        self.n_features = n_features
        if self.random_state is not None: np.random.seed(self.random_state)
        self.weights = np.zeros(n_features)
        self.bias = 0.0
        self.loss_history = []
        prev_loss = float('inf')
        for i in range(self.n_iterations):
            z = np.dot(X, self.weights) + self.bias
            y_pred = sigmoid(z)
            loss = cross_entropy_loss(y, y_pred)
            self.loss_history.append(loss)
            if abs(prev_loss - loss) < self.tol and i > 10:
                if verbose: print(f"[INFO] Convergiu na iteração {i} (loss: {loss:.6f})")
                break
            prev_loss = loss
            error = y_pred - y
            grad_w = np.dot(X.T, error) / n_samples
            grad_b = np.mean(error) if self.fit_intercept else 0.0
            self.weights -= self.learning_rate * grad_w
            self.bias -= self.learning_rate * grad_b
            if verbose and i % 100 == 0: print(f"Iteration {i}/{self.n_iterations} - loss: {loss:.6f}")
        return self
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.weights is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X, dtype=float)
        z = np.dot(X, self.weights) + self.bias
        return sigmoid(z)
    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        probas = self.predict_proba(X)
        return (probas >= threshold).astype(int)
    def accuracy(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        return np.mean(predictions == y)
    def coefficients(self) -> dict:
        if self.weights is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        return {
            'weights': self.weights.copy(),
            'bias': self.bias,
            'n_features': self.n_features
        }
    def decision_boundary(self, X_range: Tuple[float, float], n_points: int = 100) -> np.ndarray:
        if self.n_features != 2: raise ValueError("decision_boundary só funciona para 2 features")
        if self.weights[1] == 0: raise ValueError("Peso da feature 1 é zero, fronteira indefinida")
        x_values = np.linspace(X_range[0], X_range[1], n_points)
        y_values = -(self.weights[0] * x_values + self.bias) / self.weights[1]
        return np.column_stack([x_values, y_values])
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do LogisticRegression...")
    print("\n[TESTE 1] Classificação linear (2 classes gaussianas)")
    try:
        np.random.seed(42)
        X0 = np.random.randn(50, 2) + np.array([-2, -2])
        y0 = np.zeros(50)
        X1 = np.random.randn(50, 2) + np.array([2, 2])
        y1 = np.ones(50)
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        model = LogisticRegression(learning_rate=0.1, n_iterations=1000, random_state=42)
        model.fit(X_train, y_train)
        accuracy = model.accuracy(X_train, y_train)
        final_loss = model.loss_history[-1]
        print(f"  Acurácia: {accuracy*100:.1f}%")
        print(f"  Loss final: {final_loss:.6f}")
        print(f"  Coeficientes: w={model.weights}, b={model.bias:.4f}")
        assert accuracy >= 0.95, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        assert final_loss < 0.5, f"[ER] Loss muito alto: {final_loss:.6f}"
        print("[OK] Teste 1 passou")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 2] Validação de parâmetros")
    try:
        try:
            LogisticRegression(learning_rate=-0.1)
            print("[FALHA] Teste 2: Deveria lançar ValueError para lr negativo")
        except ValueError: pass
        try:
            model = LogisticRegression()
            model.fit(np.array([[1], [2]]), np.array([0, 2]))
            print("[FALHA] Teste 2: Deveria lançar ValueError para y com classe 2")
        except ValueError: pass
        print("[OK] Teste 2 passou (validações funcionando)")
    except Exception as e: print(f"[FALHA] Teste 2: {e}")
    print("\n[TESTE 3] Predict_proba")
    try:
        np.random.seed(42)
        X = np.random.randn(100, 2)
        y = (X[:, 0] + X[:, 1] > 0).astype(int)
        model = LogisticRegression(learning_rate=0.1, n_iterations=500, random_state=42)
        model.fit(X, y)
        probas = model.predict_proba(X)
        assert probas.shape == (100,), f"[ER] Shape errado: {probas.shape}"
        assert np.all((probas >= 0) & (probas <= 1)), "[ER] Probabilidades fora de [0, 1]"
        print(f"  Probabilidades: min={probas.min():.3f}, max={probas.max():.3f}, mean={probas.mean():.3f}")
        print("[OK] Teste 3 passou")
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
        import traceback
        traceback.print_exc()
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/random_forest.py`
- **Complexity:** 15 | **Status:** stable
- **Functions:** __init__, _get_n_features_split, fit, predict, score, get_params, __init__, fit, predict, score, get_params

```python
import sys
import numpy as np
from pathlib import Path
from typing import Optional, List
from collections import Counter
_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path: sys.path.insert(0, str(_project_root))
from ml_core.from_scratch.decision_tree import DecisionTreeClassifier, DecisionTreeRegressor
class RandomForestClassifier:
    def __init__(self, n_estimators: int = 10, max_depth: Optional[int] = None,
                 min_samples_split: int = 2, min_impurity_decrease: float = 0.0,
                 max_features: Optional[str] = "sqrt", random_state: Optional[int] = None):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.max_features = max_features
        self.random_state = random_state
        self.trees: List[DecisionTreeClassifier] = []
        self.n_classes = None
        self.n_features = None
    def _get_n_features_split(self, n_features: int) -> int:
        if self.max_features == "sqrt": return int(np.sqrt(n_features))
        elif self.max_features == "log2": return int(np.log2(n_features))
        elif isinstance(self.max_features, int): return self.max_features
        elif isinstance(self.max_features, float): return int(self.max_features * n_features)
        return n_features
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'RandomForestClassifier':
        X = np.array(X, dtype=float)
        y = np.array(y)
        n_samples, n_features = X.shape
        self.n_features = n_features
        self.n_classes = len(np.unique(y))
        self.trees = []
        if self.random_state is not None: np.random.seed(self.random_state)
        n_features_split = self._get_n_features_split(n_features)
        for i in range(self.n_estimators):
            bootstrap_idx = np.random.choice(n_samples, size=n_samples, replace=True)
            X_bootstrap = X[bootstrap_idx]
            y_bootstrap = y[bootstrap_idx]
            tree = DecisionTreeClassifier(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                min_impurity_decrease=self.min_impurity_decrease,
                random_state=self.random_state + i if self.random_state is not None else None
            )
            tree.fit(X_bootstrap, y_bootstrap)
            self.trees.append(tree)
        return self
    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.trees: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X, dtype=float)
        n_samples = X.shape[0]
        predictions = np.zeros((n_samples, self.n_estimators))
        for i, tree in enumerate(self.trees): predictions[:, i] = tree.predict(X)
        final_predictions = np.zeros(n_samples)
        for i in range(n_samples):
            tree_preds = predictions[i, :]
            most_common = Counter(tree_preds).most_common(1)[0][0]
            final_predictions[i] = most_common
        return final_predictions
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        return np.mean(predictions == y)
    def get_params(self) -> dict:
        return {
            'n_estimators': self.n_estimators,
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'n_classes': self.n_classes,
            'n_features': self.n_features
        }
class RandomForestRegressor:
    def __init__(self, n_estimators: int = 10, max_depth: Optional[int] = None,
                 min_samples_split: int = 2, min_impurity_decrease: float = 0.0,
                 random_state: Optional[int] = None):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.random_state = random_state
        self.trees: List[DecisionTreeRegressor] = []
        self.n_features = None
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'RandomForestRegressor':
        X = np.array(X, dtype=float)
        y = np.array(y, dtype=float)
        n_samples, n_features = X.shape
        self.n_features = n_features
        self.trees = []
        if self.random_state is not None: np.random.seed(self.random_state)
        for i in range(self.n_estimators):
            bootstrap_idx = np.random.choice(n_samples, size=n_samples, replace=True)
            X_bootstrap = X[bootstrap_idx]
            y_bootstrap = y[bootstrap_idx]
            tree = DecisionTreeRegressor(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                min_impurity_decrease=self.min_impurity_decrease,
                random_state=self.random_state + i if self.random_state is not None else None
            )
            tree.fit(X_bootstrap, y_bootstrap)
            self.trees.append(tree)
        return self
    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.trees: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X, dtype=float)
        n_samples = X.shape[0]
        predictions = np.zeros((n_samples, self.n_estimators))
        for i, tree in enumerate(self.trees): predictions[:, i] = tree.predict(X)
        return np.mean(predictions, axis=1)
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        ss_res = np.sum((y - predictions) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    def get_params(self) -> dict:
        return {
            'n_estimators': self.n_estimators,
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'n_features': self.n_features
        }
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do Random Forest...")
    print("\n[TESTE 1] Classificação: Árvore Única vs Random Forest")
    try:
        np.random.seed(42)
        X0 = np.random.randn(50, 5) + np.array([-2, -2, 0, 0, 0])
        y0 = np.zeros(50)
        X1 = np.random.randn(50, 5) + np.array([2, 2, 0, 0, 0])
        y1 = np.ones(50)
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        tree = DecisionTreeClassifier(max_depth=5, random_state=42)
        tree.fit(X_train, y_train)
        tree_acc = tree.score(X_train, y_train)
        rf = RandomForestClassifier(n_estimators=10, max_depth=5, random_state=42)
        rf.fit(X_train, y_train)
        rf_acc = rf.score(X_train, y_train)
        print(f"  Acurácia Árvore Única: {tree_acc*100:.1f}%")
        print(f"  Acurácia Random Forest: {rf_acc*100:.1f}%")
        assert rf_acc >= 0.95, f"[ER] Acurácia do RF muito baixa: {rf_acc*100:.1f}%"
        print("[OK] Teste 1 passou (Random Forest funcional)")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 2] Regressão: Random Forest Regressor")
    try:
        np.random.seed(42)
        X_train = np.random.rand(100, 2) * 10
        y_train = X_train[:, 0]**2 + X_train[:, 1] + np.random.randn(100) * 0.5
        X_test = np.array([[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]])
        y_test = np.array([2.0, 6.0, 12.0]) 
        rf_reg = RandomForestRegressor(n_estimators=10, max_depth=5, random_state=42)
        rf_reg.fit(X_train, y_train)
        predictions = rf_reg.predict(X_test)
        r2 = rf_reg.score(X_test, y_test)
        print(f"  Predições: {np.round(predictions, 2)}")
        print(f"  Esperado:  {y_test}")
        print(f"  R² score: {r2:.4f}")
        assert r2 > 0.5, f"[ER] R² muito baixo: {r2:.4f}"
        print("[OK] Teste 2 passou")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 3] Validação de parâmetros")
    try:
        rf = RandomForestClassifier(n_estimators=5, max_depth=3)
        params = rf.get_params()
        assert params['n_estimators'] == 5, "[ER] n_estimators incorreto"
        assert params['max_depth'] == 3, "[ER] max_depth incorreto"
        print("[OK] Teste 3 passou (get_params funcional)")
    except Exception as e: print(f"[FALHA] Teste 3: {e}")
    print("\n[INFO] Todos os testes inline concluídos.")
```
