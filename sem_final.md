# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-02T02:50:10.661666+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 12
- **Files in Report:** 12
- **Avg Complexity:** 41.08
- **Debt Tags:** 0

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

### ⚡ [Anúbis] `doxoade/commands/intelligence_systems/blitz_updates.md`
- **Complexity:** 0 | **Status:** corrupt

````markdown
## 📌 Alinhamento Consolidado
### O que o `intelligence` **é** (papel canônico)
- **Relatório de sistema para LLMs.** Ele apresenta o Doxoade (e o projeto alvo) para um modelo de linguagem.
- **Análise técnica é secundária.** O valor está em: metadados, estrutura, glossário, visão geral, source quando pedido.
- **Heurística simples é aceitável.** O `god_assignment` é protocolo interno, não precisa ser "correto" semanticamente — precisa ser **consistente** e **explicado ao modelo**.
- **Não deve ignorar arquivos essenciais.** Binários (`.dll`, `.exe`) entram como metadados (existe/não existe, tamanho, hash). `.pyd`/`.so` são ignorados por ora. C/C++ fica como está (regex, sem AST). `tree-sitter` é futuro.
### O que **motivou** o aprimoramento (foco real)
1. **Explicar o Doxoade para o modelo.** O glossário de deuses existe, mas o modelo não sabe o que é o Doxoade, o ProDeNov, o Strap, o Typhon, o MPoT (defasado), o God protocol. Isso precisa ir no dossiê.
2. **Notificar funções sem `except` explicativo.** Detectar `try` sem `except` com mensagem útil, ou funções que fazem IO/parse sem tratamento. Isso é **débito técnico acionável** e pedagógico.
3. **Não ignorar arquivos essenciais.** Garantir que o pipeline não descarte arquivos que importam (build files, configs, etc.).
4. **Não ter dor de cabeça depois** quando for discutir o Tianzun (C++).
### O que **não** é escopo agora
- Parser C++ real / tree-sitter.
- Reuso de `check`/`security`/`deepcheck` (eles permanecem desacoplados).
- Grafo multi-linguagem.
- Paralelismo via multiprocessing — **mas** o Strap é a arquitetura canônica para streaming assíncrono, e o `intelligence` pode ser um **consumidor** dela no futuro. Por ora, sequencial e determinístico.
- Truncation verification mais robusta (a atual basta).
- Novos formatos de saída (XML é a escolha; markdown fica como possível futuro).
### MPoT
- **Defasado.** Não formalizar. O ProDeNov substitui.
- **Decisão:** manter o campo `mpot_violations` no XML por **compatibilidade** (não quebrar consumidores), mas **renomear semanticamente** no glossário para "débito legado (MPoT, substituído por ProDeNov)". Ou remover? — **pergunta abaixo**.
---
## ❓ Dúvidas remanescentes (curtas)
Antes de escrever o plano, preciso confirmar 4 pontos:
**D1. Remover ou manter `mpot_violations`?**
- (a) Manter o campo (compatibilidade), mas documentar no glossário como "legado MPoT".
- (b) Remover do XML.
- (c) Manter, mas **substituir a métrica** por uma aderente ao ProDeNov (ex: `prodenov_violations` contando: função >60 linhas, ausência de `except` explicativo, ausência de plano B em capítulo crítico).
**D2. "Função sem except explicativo" — qual o critério exato?**
Proponho 3 heurísticas combinadas (todas via AST, Python only por ora):
- **H1:** Função contém `try` cujo `except` tem corpo vazio, `pass`, ou só `raise` sem mensagem (`raise` nu, `raise e`, `raise Exception()`).
- **H2:** Função chama APIs de IO/parse reconhecidas (`open`, `json.load`, `ast.parse`, `subprocess.run`, `requests.*`, `os.*`, `sqlite3.*`) **fora** de qualquer `try`.
- **H3:** Função tem `except Exception` genérico **sem** `logger`/`print`/`raise` com contexto (ex: `except Exception: pass`).
Pergunta: **H1+H2+H3** é o critério? Ou só H1? Ou outro?
**D3. O glossário do Doxoade — o que incluir?**
Proponho uma seção `<doxoade_context>` no XML com:
- O que é o Doxoade (1 parágrafo).
- O que é o ProDeNov (1 parágrafo + link para o `.md`).
- Conceitos: Blitz, Strap, Typhon, God Protocol, Blacklist, DNA, Silo, Metalcraft, Vulcan.
- O que o `intelligence` **faz** e **não faz** (para o modelo não alucinar).
Pergunta: **isso é o suficiente?** Falta algum sistema que o modelo **precisa** saber para entender o dossiê?
**D4. "Não ignorar arquivos essenciais" — como garantir?**
Hoje o `intelligence` usa `get_ignore_spec` (respeita `.gitignore`, `intelligence.toml`, `pyproject.toml`). O risco é: um arquivo essencial (ex: `metalcraft.toml`, `Makefile`, `CMakeLists.txt`, `pyproject.toml`, `.env.example`) ser ignorado por regra genérica.
Proponho:
- **Whitelist de nomes essenciais** (nunca ignorar): `pyproject.toml`, `metalcraft.toml`, `intelligence.toml`, `Makefile`, `CMakeLists.txt`, `requirements*.txt`, `setup.py`, `Dockerfile`, `.env.example`, `README*`, `LICENSE*`, `*.dox`.
- **Auditoria de cobertura** já existe (`--analyze`), mas só reporta. Poderia **falhar** (exit≠0) se um arquivo essencial foi ignorado.
Pergunta: **whitelist fixa** é o caminho, ou você prefere que seja **configurável** em `intelligence.toml` (com um default sensato)?
---
## 🗺️ Plano de Aprimoramento (pré-aprovação, sujeito às respostas)
Seguindo ProDeNov (§1 planejamento, §2 placeholders, §5.6 roteiro):
### Capítulo 1 — Contexto Doxoade no XML (`<doxoade_context>`)
- **Objetivo:** o modelo entende o que é o Doxoade, o ProDeNov, o Strap, o God Protocol, e o papel do `intelligence`.
- **Arquivo:** `intelligence_utils.py` (nova função `get_doxoade_context()`), `intelligence.py` (`_save_llm_report` e `_save_qwen_report` incluem a seção).
- **Plano A:** seção fixa hardcoded (dict em `intelligence_utils.py`).
- **Plano B:** carregar de `doxoade/docs/Protocols/ProDeNov.md` (resumo + link) — se o arquivo existir no `CORE_ROOT`.
- **Validação:** XML gerado contém `<doxoade_context>` com ≥5 conceitos; modelo consegue responder "o que é o Strap?" lendo o dossiê.
### Capítulo 2 — Detecção de "except não explicativo" (Python)
- **Objetivo:** reportar funções com tratamento de exceção frágil (H1/H2/H3, conforme D2).
- **Arquivo:** `intelligence_utils.py` (`ChiefInsightVisitor` ganha `_analyze_except`), `intelligence_engine.py` (popula `data["error_handling_findings"]`), `intelligence.py` (serializa no XML).
- **Plano A:** AST-based (preciso, Python only).
- **Plano B:** regex fallback (se `ast.parse` falhar, não reporta — evita falso positivo).
- **Validação:** rodar no próprio Doxoade e no Tianzun; comparar contagem manual em 3 arquivos.
### Capítulo 3 — Garantia de cobertura (whitelist essencial)
- **Objetivo:** nenhum arquivo essencial é ignorado silenciosamente.
- **Arquivo:** `intelligence_utils.py` (`get_ignore_spec` ganha whitelist), `intelligence.py` (`_run_analyze_coverage` reporta "essenciais ignorados").
- **Plano A:** whitelist fixa + warn no `--analyze`.
- **Plano B:** whitelist configurável em `intelligence.toml` (`essential_files = [...]`).
- **Validação:** rodar `--analyze` no Tianzun; confirmar que `metalcraft.toml`, `pyproject.toml`, `requirements.txt` aparecem como "target" (não "ignored").
### Capítulo 4 — Correção do bug de CDATA
- **Objetivo:** corrigir `]]]]><![CDATA[></source_code>` → `]]></source_code>` (e o `safe_src.replace` correspondente).
- **Arquivo:** `intelligence.py` (`_save_llm_report`).
- **Plano A:** corrigir direto.
- **Plano B:** se houver motivo oculto (algum consumidor depende do formato atual), manter e documentar.
- **Validação:** `xmllint --noout` no XML gerado; parse com `xml.etree` sem erro.
### Capítulo 5 — `mpot_violations` (decisão D1)
- **Objetivo:** alinhar com ProDeNov.
- **Arquivo:** `intelligence.py` (serialização), `intelligence_utils.py` (glossário).
- **Plano A/B/C:** conforme D1.
---
## 📋 Alinhamento Consolidado (D1–D4)
| Item | Decisão |
|:---|:---|
| **D1** | Manter `mpot_violations` no XML (compatibilidade), mas **substituir a métrica** por `prodenov_violations` (opção **c**). O glossário documenta MPoT como "legado". |
| **D2** | Critério de "except não explicativo" = **H1** (função com `try` cujo `except` tem corpo vazio/`pass`/`raise` nu). H2 e H3 ficam para futuro. |
| **D3** | Sim, incluir `<doxoade_context>` com ProDeNov, Strap, Typhon, God Protocol, **Metalcraft** (relevante ao Tianzun), Vulcan, Silo, DNA. Fonte: `doxoade/docs/Protocols/ProDeNov.md` + `--help` do CLI. |
| **D4** | Whitelist fixa de arquivos essenciais (`pyproject.toml`, `metalcraft.toml`, `intelligence.toml`, `Makefile`, `CMakeLists.txt`, `requirements*.txt`, `setup.py`, `Dockerfile`, `.env.example`, `README*`, `LICENSE*`, `*.dox`). Configurável em `intelligence.toml` (opção `essential_files = [...]`). |
---
# 📜 BLITZPLAN — INTELIGÊNCIA v96 (Contexto Doxoade + Contratos)
**Documento:** `doxoade/docs/Blitzplans/blitzplan_intelligence_v96.md`  
**Protocolo:** ProDeNov v2.0 (§1.0–1.4, §2.1, §5.6)  
**Subsistemas:** Zeus (CLI) / Thoth (extração AST) / Atena (estratégia) / Hades (persistência de dossiê)  
**Foco:** Explicar o Doxoade ao LLM, notificar exceções frágeis (H1), garantir cobertura de arquivos essenciais.  
**Status:** Planejamento (nenhuma linha de código será escrita antes da aprovação).
---
## 1. Avaliação de Complexidade (ProDeNov §0)
* **0.0 Thirdparty:** Zero dependências novas. Tudo em stdlib (`ast`, `pathlib`, `json`, `tomllib`).
* **0.1 Devflow:** Baixo impacto. As mudanças são **aditivas** ao XML existente (novas tags), preservando compatibilidade com consumidores atuais.
* **0.2 Rabbit Hole:** Baixo. O parser Python já existe (`ast`); a extração de `--help` do CLI é via `subprocess` com timeout.
* **0.3 Sensibilidade:** Média. A geração de `<doxoade_context>` a partir do `--help` deve ser **cacheada** (o `--help` é estável, mas não deve rodar a cada arquivo).
* **0.4 Revisitar:** A estrutura `<doxoade_context>` deve ser extensível (novas chaves no TOML `doxoade_context`). A métrica `prodenov_violations` deve aceitar novos critérios no futuro (H2, H3) sem quebrar o schema.
* **0.5 Particularidade:** Nenhuma.
---
## 2. Matriz W5+2H (Diagnóstico)
| Eixo | Especificação |
|:---|:---|
| **O quê?** | Aprimorar o `intelligence` em 3 frentes: (1) `<doxoade_context>` no XML, (2) detecção H1 de `except` vazio (`prodenov_violations`), (3) whitelist de arquivos essenciais + auditoria em `--analyze`. |
| **Quem?** | Desenvolvedores e LLMs consumindo o dossiê. Zeus (CLI) orquestra, Thoth (AST) extrai, Atena (heurísticas) decide, Hades (XML) persiste. |
| **Onde?** | `doxoade/commands/intelligence_systems/intelligence.py` (CLI, XML), `intelligence_utils.py` (AST, glossário, whitelist), `intelligence_engine.py` (chamada), `intelligence.toml` (config). |
| **Quando?** | Em todo `doxoade intelligence .` e `doxoade intelligence --analyze`. |
| **Quanto?** | Impacto estimado: +5–10% no tempo de geração do XML (dado que o `<doxoade_context>` é gerado 1× e cacheado em memória). `--analyze` terá +3 verificações de cobertura. |
| **Por quê?** | O LLM não sabe o que é o Doxoade. O `except: pass` é um débito silencioso. Arquivos essenciais (ex.: `metalcraft.toml`) desaparecem do dossiê sem aviso. |
| **Origem** | Feedback do usuário após rodar `doxoade intelligence .` no projeto Tianzun e no Doxoade. |
| **Consequências** | Dossiê XML mais rico e autoexplicativo; XML ~5–15% maior; descoberta silenciosa de arquivos essenciais ignorados; melhor aderência ao ProDeNov. |
---
## 3. Planos de Contingência (ProDeNov §1.2.1)
### 🟢 Plano A (Principal — Aditivo + Cache + Config)
* `<doxoade_context>` montado a partir de um dict hardcoded (`get_doxoade_context()`) + override via `intelligence.toml` (seção `[doxoade_context]`).
* `prodenov_violations` = contagem H1 por arquivo, agregada no `<technical_debt>` (substituindo `mpot_violations`, mas mantendo `mpot_violations="0"` para compatibilidade).
* Whitelist de essenciais em `get_ignore_spec()` (nunca ignorados) + auditoria em `--analyze` (reporta "essenciais ignorados" e sai com código ≠ 0 se houver).
### 🟡 Plano B (Fallback — Config-Driven)
* Se `intelligence.toml` não existir ou estiver corrompido, o `<doxoade_context>` usa apenas o dict hardcoded.
* Se o `--help` do CLI falhar (timeout/erro), o `<doxoade_context>` omite a seção `<cli_commands>` e loga um `warning` no dossiê (sem quebrar a geração).
* Se a whitelist for removida do TOML, o default sensato (hardcoded) entra em vigor.
### 🔴 Plano C (Kill Switch)
* Variável de ambiente `DOXOADE_INTELLIGENCE_NO_CONTEXT=1` desativa a geração do `<doxoade_context>` (retorno ao comportamento v95.6).
* Variável `DOXOADE_INTELLIGENCE_NO_WHITELIST=1` desativa a whitelist (retorno ao comportamento estrito do `.gitignore`).
---
## 4. Estrutura de Arquivos (ProDeNov §2.1 — limite 50KB)
Nenhum arquivo novo. Apenas 4 arquivos existentes serão tocados:
| Arquivo | Tamanho est. após | Limite |
|:---|:---:|:---:|
| `intelligence_utils.py` | ~42 KB | < 50 KB ✅ |
| `intelligence.py` | ~38 KB | < 50 KB ✅ |
| `intelligence_engine.py` | ~18 KB | < 50 KB ✅ |
| `intelligence.toml` | ~3 KB | < 50 KB ✅ |
---
# 📖 CAPÍTULOS (Tasklist + Checklist + DoD)
## CAPÍTULO 1 — `<doxoade_context>` no XML
**Objetivo:** Explicar ao LLM o que é o Doxoade, o ProDeNov, o Strap, o Typhon, o Metalcraft, o Vulcan, o God Protocol, o Silo/DNA. Incluir o `--help` do CLI como `<cli_commands>`.
**Arquivos:** `intelligence_utils.py` (nova função `get_doxoade_context()`, `get_cli_help()`), `intelligence.py` (`_save_llm_report` insere a seção), `intelligence.toml` (seção `[doxoade_context]` opcional).
**Plano A:** dict hardcoded + override TOML + `--help` via `subprocess` cacheado.
**Plano B:** se o TOML existir mas estiver corrompido → dict hardcoded + warning no XML.
**Checklist:**
- [ ] `get_doxoade_context()` retorna dict com `what_is_doxoade`, `prodenov`, `strap`, `typhon`, `metalcraft`, `vulcan`, `god_protocol`, `silo_dna`, `cli_commands`.
- [ ] `--help` do CLI é extraído 1× e cacheado em memória (via `functools.lru_cache`).
- [ ] `<doxoade_context>` é emitido **antes** de `<god_glossary>` no XML (após `<focus_applied>`).
- [ ] Override via `intelligence.toml` (`[doxoade_context]`) funciona.
- [ ] `DOXOADE_INTELLIGENCE_NO_CONTEXT=1` desativa a seção.
**DoD:**
- Rodar `doxoade intelligence . --ai-export` e inspecionar `chief_dossier_llm.xml`.
- Verificar que `<doxoade_context>` contém as 9 chaves e que `<cli_commands>` lista ≥ 50 comandos do `--help`.
- Rodar com `intelligence.toml` modificado e confirmar override.
- Rodar com env var e confirmar ausência da seção.
- LLM (teste manual): "O que é o Metalcraft?" → resposta baseada no XML.
---
## CAPÍTULO 2 — Detecção de `except` Vazio (H1) → `prodenov_violations`
**Objetivo:** Detectar funções Python que têm `try/except` com `except` vazio (`pass`), `raise` nu, ou `raise Exception()` sem contexto. Reportar como `prodenov_violations`.
**Arquivos:** `intelligence_utils.py` (`ChiefInsightVisitor._analyze_except`), `intelligence_engine.py` (popula `data["prodenov_violations"]`), `intelligence.py` (XML).
**Plano A:** AST-based (preciso). Só Python.
**Plano B:** se `ast.parse` falhar (truncamento), não reportar (sem falso positivo).
**Checklist:**
- [ ] `_analyze_except(node)` em `ChiefInsightVisitor` detecta 3 padrões:
  - `except:` com `pass` (qualquer tipo).
  - `except Exception:` com `pass`.
  - `except Exception as e:` com `raise` nu (`raise`, `raise e`, `raise Exception()`).
- [ ] Cada ocorrência vira `{"line": N, "func": "<nome>", "pattern": "empty_pass|bare_raise|generic_raise"}`.
- [ ] `data["prodenov_violations"] = len(occurrences)`.
- [ ] XML: `<technical_debt tags="0" mpot_violations="0" prodenov_violations="N" />`.
- [ ] Glossário atualizado: MPoT = "legado (substituído por ProDeNov)".
**DoD:**
- Criar arquivo de teste `tests/fixtures/except_vazio.py` com 5 funções (2 vazias, 1 `raise` nu, 1 `raise Exception()`, 1 OK).
- Rodar `doxoade intelligence . --ai-export` e verificar `prodenov_violations="3"` para esse arquivo.
- Rodar no código do Doxoade e comparar contagem manual (esperado: dezenas de ocorrências, todas legítimas).
- Rodar no Tianzun (C++) e confirmar `prodenov_violations="0"` (não se aplica).
---
## CAPÍTULO 3 — Whitelist de Arquivos Essenciais + Auditoria `--analyze`
**Objetivo:** Nunca ignorar arquivos essenciais. Auditar via `--analyze` e reportar "essenciais ignorados".
**Arquivos:** `intelligence_utils.py` (`get_ignore_spec` ganha whitelist), `intelligence.py` (`_run_analyze_coverage` reporta).
**Plano A:** whitelist fixa hardcoded + configurável via `intelligence.toml` (`essential_files = [...]`).
**Plano B:** se TOML corrompido, usa whitelist hardcoded.
**Whitelist default:**
```
pyproject.toml, metalcraft.toml, intelligence.toml, Makefile, CMakeLists.txt,
requirements*.txt, setup.py, Dockerfile, .env.example, README*, LICENSE*, *.dox
```
**Checklist:**
- [ ] `get_ignore_spec(root, extra_patterns, essential_files)` retorna PathSpec **e** whitelist.
- [ ] Nenhum arquivo da whitelist é descartado por `ignore_spec.match_file()`.
- [ ] `_run_analyze_coverage` reporta "essenciais ignorados" (se algum foi ignorado por regra do `.gitignore`, warn; se foi ignorado por regra do próprio `intelligence.toml`, warn explícito).
- [ ] `--analyze` sai com código 1 se houver essencial ignorado.
- [ ] `DOXOADE_INTELLIGENCE_NO_WHITELIST=1` desativa a whitelist.
**DoD:**
- Rodar `doxoade intelligence . --analyze` no Tianzun e confirmar que `metalcraft.toml`, `pyproject.toml`, `requirements.txt` aparecem como "target" (não "ignored").
- Rodar no Doxoade e confirmar que `pyproject.toml`, `intelligence.toml`, `metalcraft.toml` não são ignorados.
- Adicionar `pyproject.toml` ao `intelligence.toml` (`ignore = ["pyproject.toml"]`) e confirmar que `--analyze` warn (essencial ignorado) e sai com código 1.
- Confirmar que `DOXOADE_INTELLIGENCE_NO_WHITELIST=1` restaura comportamento antigo.
---
## CAPÍTULO 4 — Correção do Bug de CDATA
**Objetivo:** Corrigir `]]]]><![CDATA[></source_code>` → `]]></source_code>` (bug visível no dossiê do Tianzun).
**Arquivos:** `intelligence.py` (`_save_llm_report`).
**Plano A:** corrigir direto.
**Plano B:** se algum consumidor depender do formato atual, manter e documentar (a confirmar).
**Checklist:**
- [ ] `safe_src.replace(']]]]><![CDATA[>', ']]]]]]><![CDATA[><![CDATA[>')` removido (era o bug).
- [ ] `lines.append('      ]]]]><![CDATA[></source_code>')` corrigido para `lines.append(']]></source_code>')` (com os espaços corretos).
- [ ] `xmllint --noout chief_dossier_llm.xml` roda sem erro.
- [ ] `python -c "import xml.etree.ElementTree as ET; ET.parse('chief_dossier_llm.xml')"` roda sem erro.
**DoD:**
- Rodar `doxoade intelligence . --ai-export`.
- Verificar com `xmllint` ou `ET.parse`.
- Comparar tamanho do XML antes/depois (esperado: ligeiramente menor, pois o bug adicionava bytes extras).
---
## CAPÍTULO 5 — `mpot_violations` → `prodenov_violations` (D1)
**Objetivo:** Substituir a métrica legada MPoT pela métrica ProDeNov. Manter `mpot_violations="0"` por compatibilidade.
**Arquivos:** `intelligence.py` (serialização), `intelligence_utils.py` (glossário).
**Checklist:**
- [ ] `<technical_debt tags="N" mpot_violations="0" prodenov_violations="M" />` (M = H1 do Capítulo 2).
- [ ] Glossário: adicionar nota "MPoT = legado (substituído por ProDeNov; mantido por compatibilidade)".
- [ ] `get_god_glossary()` ganha entrada `"prodenov"` com a descrição.
**DoD:**
- Confirmar que consumidores antigos (que leem `mpot_violations`) continuam funcionando (valor 0).
- Confirmar que `prodenov_violations` reflete a contagem real H1.
---
## 5. Roteiro de Implementação (RIT — ProDeNov §5.6)
**Ordem sugerida (do menor risco ao maior):**
```
Cap 4 (CDATA)  →  Cap 5 (mpot → prodenov)  →  Cap 3 (whitelist)  →  Cap 2 (H1)  →  Cap 1 (context)
```
**Por quê?**
- **Cap 4** é correção de bug isolada (5 min, baixo risco).
- **Cap 5** é mecânico (renomeação + glossário).
- **Cap 3** (whitelist) é independente e testável via `--analyze`.
- **Cap 2** (H1) depende de `ast` e alimenta o Cap 5.
- **Cap 1** (contexto) é o mais extenso (dict + TOML + CLI + cache) e beneficia-se dos outros prontos.
**Loop por capítulo (ProDeNov §5.6.2):**
1. Discussão (o que será feito, plano A/B).
2. Implementação (código + testes manuais).
3. Teste (rodar no Doxoade + Tianzun + fixtures).
4. Discussão/revisão (diff, regressões, manutenibilidade).
**Após Cap 1:** rodar `doxoade regret` (se existir) e `doxoade check .` no Doxoade para garantir que nada regrediu.
---
## 6. Checklist Final de Homologação (ProDeNov §5.6.4)
- [ ] `doxoade intelligence .` no **Doxoade** gera XML válido (xmllint) com `<doxoade_context>`, `prodenov_violations`, whitelist aplicada, CDATA correto.
- [ ] `doxoade intelligence .` no **Tianzun** gera XML válido com `<doxoade_context>` (incluindo Metalcraft) e `prodenov_violations="0"` (C++).
- [ ] `doxoade intelligence . --analyze` no **Tianzun** reporta que `metalcraft.toml`, `pyproject.toml`, `requirements.txt` são targets.
- [ ] `doxoade intelligence . --analyze` no **Doxoade** confirma que `pyproject.toml`, `intelligence.toml`, `metalcraft.toml` não são ignorados.
- [ ] `DOXOADE_INTELLIGENCE_NO_CONTEXT=1` restaura comportamento v95.6.
- [ ] `DOXOADE_INTELLIGENCE_NO_WHITELIST=1` restaura comportamento estrito.
- [ ] `doxoade check .` no Doxoade sem novas regressões.
- [ ] Diff revisado (ProDeNov §5.5).
---
````

### ⚡ [Dionísio] `doxoade/commands/intelligence_systems/graph_builder.py`
- **Complexity:** 49 | **Status:** stable
- **Functions:** get_module_path, extract_imports, build_project_graph, build_text_index, resolve_import, get_graph_neighbors
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import os
import ast
from pathlib import Path  
from doxoade.dnm import DNM
from doxoade.tools.hermes_systems.blacklist import is_blacklisted
def get_module_path(fil_pth, project_root):
    if os.path.isabs(fil_pth): rel = os.path.relpath(fil_pth, project_root)
    else: rel = fil_pth
    rel = rel.replace(os.sep, '/').replace('\\', '/')
    if rel.endswith('.py'): rel = rel[:-3]
    if rel.endswith('/__init__'): rel = rel[:-9]
    return rel.replace('/', '.')
def extract_imports(fil_pth):
    imp = set()
    try:
        with open(fil_pth, 'r', encoding='utf-8', errors='ignore') as f: ctn = f.read()
        tre = ast.parse(ctn)
        for node in ast.walk(tre):
            if isinstance(node, ast.Import):
                for alias in node.names: imports.add(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module: imports.add(node.module)
    except Exception: pass
    return imp
def build_project_graph(project_root, spc):
    mod_fil = {}
    fil_mod = {}
    fil0 = {}
    mod = {}
    nav = DNM(project_root)
    fil = nav.scan(extensions=[
        '.py', '.c', '.cpp', '.h', '.html', '.js', '.ts',
        '.md', '.txt', '.toml', '.json', '.css', '.lua' ])
    for f in fil:
        pth0 = os.path.relpath(f, project_root).replace('\\', '/')
        if ignore_spec.match_file(pth0): continue
        pth = get_module_path(f, project_root)
        mod_fil[pth] = pth0
        fil_mod[pth0] = pth
    for pth0, pth in file_to_module.items():
        f = os.path.join(project_root, pth0)
        imp = extract_imports(f)
        fil0[pth0] = imp
        for imp in imp:
            if imp not in mod: mod[imp] = set()
            mod[imp].add(pth0)
    return mod_fil, fil0, mod
def build_text_index(project_root, spc, tgt0):
    idx = {term: set() for term in tgt0}
    if not tgt0: return idx
    nav = DNM(project_root)
    fil = nav.scan(extensions=[
        '.py', '.c', '.cpp', '.h', '.html', '.js', '.ts',
        '.md', '.txt', '.toml', '.json', '.css', '.lua'  
    ])
    pth0 = Path(project_root).resolve()
    for f in fil:
        f = os.path.relpath(f, project_root).replace('\\', '/')
        if ignore_spec.match_file(f): continue
        try:
            pth = Path(f)
            if f_path.suffix == '.py':
                mod_nam = str(f_path.relative_to(pth0).with_suffix('')).replace(os.sep, '.')
                if is_blacklisted(mod_nam, pth0): continue
            if f_path.suffix.lower() in {'.pyd', '.so', '.dll', '.exe', '.o'}: continue
        except (ValueError, AttributeError): pass
        try:
            with open(f, 'r', encoding='utf-8', errors='ignore') as f:
                ctn = f.read()
                for term in tgt0:
                    if term in ctn: idx[term].add(f)
        except Exception: pass
    return idx
def resolve_import(imp, mod_fil):
    if imp in mod_fil: return mod_fil[imp]
    pkg = imp
    if pkg in mod_fil: return mod_fil[pkg]
    for mod, f in module_to_file.items():
        if mod == imp or mod.startswith(imp + '.'): return f
    return None
def get_graph_neighbors(initial_files_abs, project_root, spc, depth):
    if depth <= 0: return {}, []
    fil1 = set()
    for f in initial_files_abs:
        rel = os.path.relpath(f, project_root).replace('\\', '/')
        initial_files_rel.add(rel)
    mod_fil, fil0, mod = build_project_graph(
        project_root, spc
    )
    tgt0 = set()
    for f in fil1:
        pth = get_module_path(f, project_root)
        target_terms.add(f)                          
        target_terms.add(pth)                      
        target_terms.add(f_rel.replace('/', '.'))       
        bas = f_rel.rsplit('.', 1)[0] if '.' in f else f
        target_terms.add(bas)                          
        target_terms.add(base.replace('/', '.'))        
    idx = build_text_index(project_root, spc, tgt0)
    vis = set(fil1)
    cur = set(fil1)
    edg0 = {f: set() for f in fil1}
    for _ in range(depth):
        nex = set()
        for cur in cur:
            if cur not in edg0: edg0[cur] = set()
            if cur in fil0:
                for imp in fil0[cur]:
                    tgt = resolve_import(imp, mod_fil)
                    if tgt and tgt != cur and not ignore_spec.match_file(tgt):
                        edg0[cur].add(tgt)
                        if tgt not in vis:
                            next_level.add(tgt)
                            visited.add(tgt)
            cur0 = get_module_path(cur, project_root)
            mod = {cur0}
            if curr_mod.endswith('.__init__'): mod_variants.add(cur0[:-9])
            for mv in mod:
                if mv in mod:
                    for dep_file in mod[mv]:
                        if dep_file != cur and not ignore_spec.match_file(dep_file):
                            edg0[cur].add(dep_file)
                            if dep_file not in vis:
                                next_level.add(dep_file)
                                visited.add(dep_file)
            sea = {
                cur,
                cur0,
                curr.replace('/', '.'),
            }
            for term in sea:
                if term in idx:
                    for dep_file in idx[term]:
                        if dep_file != cur and not ignore_spec.match_file(dep_file):
                            edg0[cur].add(dep_file)
                            if dep_file not in vis:
                                next_level.add(dep_file)
                                visited.add(dep_file)
        cur = nex
        if not cur: break
    edg = {}
    for k, v in edges.items():
        if v:
            k0 = os.path.join(project_root, k)
            edg[k0] = sorted([os.path.join(project_root, x) for x in v])
    fil0 = vis - fil1
    fil = sorted([os.path.join(project_root, x) for x in fil0])
    return edg, fil
```

### ⚡ [Zeus] `doxoade/commands/intelligence_systems/intelligence.py`
- **Complexity:** 153 | **Status:** stable
- **Functions:** _md_fence, _md_path, intelligence, _run_dossier_scan, _save_report, _calculate_distribution, _save_md_report, _save_llm_report, _run_analyze_coverage, _strip_ansi, _clean_type, _extract_examples, _cmd_to_xml, generate_manifest, parse_args, _is_self_output
- **⚠️ Technical Debt:** 0 tags, 5 ProDeNov violations

````python
# -*- coding: utf-8 -*-
import os
import re
import sys
import json
import click
import traceback
import xml.etree.ElementTree as ET
from pathlib import Path
from rich.console import Console
from typing import Dict 
from doxoade.dnm import DNM
from doxoade.rescue import activate_protocol 
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.tools.filesystem import _find_project_root
from doxoade.commands.intelligence_systems.intelligence_utils import VALID_EXTS
from doxoade.commands.intelligence_systems.intelligence_audit import audit
from doxoade.commands.intelligence_systems.intelligence_truncation import verify_dossier_integrity
ANSI_ESCAPE = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
CONTEXT_SETTINGS = dict(help_option_names=['-h', '--help'], allow_interspersed_args=True)
VALID_EXTS = (
    '.py', '.c', '.cpp', '.h', '.hpp',
    '.html', '.css', '.js', '.jsx', '.ts', '.tsx',
    '.pyd', '.so', '.toml', '.md', '.s', '.asm',
    '.json', '.txt', '.lua',
)
MD_LANG = {
    '.py': 'python', '.lua': 'lua', '.c': 'c', '.h': 'c',
    '.cpp': 'cpp', '.hpp': 'cpp', '.js': 'javascript', '.jsx': 'jsx',
    '.ts': 'typescript', '.tsx': 'tsx', '.html': 'html', '.css': 'css',
    '.json': 'json', '.toml': 'toml', '.md': 'markdown',
    '.s': 'asm', '.asm': 'asm', '.txt': 'text',
}
def _md_fence(src: str) -> str:
    longest = max((len(m) for m in re.findall(r'`{3,}', src)), default=0)
    return '`' * max(3, longest + 1)
def _md_path(output_path: str) -> str:
    p = Path(output_path)
    if p.suffix.lower() in ('.json', '.xml'): return str(p.with_suffix('.md'))
    if p.suffix.lower() == '.md': return str(p)
    return str(p.with_name(p.name + '.md'))
class IntelligenceGroup(click.Group):
    def parse_args(self, ctx, args):
        first_pos = next((a for a in args if not a.startswith('-')), None)
        if first_pos and first_pos in self.commands:
            original_params = self.params
            original_interspersed = ctx.allow_interspersed_args
            self.params = [
                p for p in original_params
                if not (isinstance(p, click.Argument) and p.name == 'paths')
            ]
            ctx.allow_interspersed_args = False
            try: result = super().parse_args(ctx, args)
            finally:
                self.params = original_params
                ctx.allow_interspersed_args = original_interspersed
            ctx.params.setdefault('paths', ())
            return result
        return super().parse_args(ctx, args)
@click.group('intelligence', cls=IntelligenceGroup, invoke_without_command=True, context_settings=CONTEXT_SETTINGS)
@click.option('--docs',            '-d',  is_flag=True, help="Extrai docstrings.")
@click.option('--source',          '-s',  is_flag=True, help="Inclui código fonte.")
@click.option('--no-comments',     '-nc', is_flag=True, help="Remove comentários.")
@click.option('--no-spaces',       '-ns', is_flag=True, help="Remove linhas em branco (Token Saver).")
@click.option('--no-docstrings',   '-nd', is_flag=True, help="Exclui docstrings e blocos de comentários do relatório.")
@click.option('--clean-noise',     '-cn', is_flag=True, help="Remove ruído visual (separadores, comentários vazios, linhas em branco excessivas).")
@click.option('--compact-blocks',  '-cb', is_flag=True, help="Concatena instruções de linha única após ':' (Token/Space Saver).")
@click.option('--compact-imports', '-ci', is_flag=True, help="Concatena declarações consecutivas de 'import' na mesma linha (Token Saver).")
@click.option('--opt-val-semantic','-ovs', is_flag=True, help="Usa nomes semânticos de 3 letras (usr, cfg) em vez de v0, s0.")
@click.option('--minify-keys',     '-mk', is_flag=True, help="Minifica chaves do JSON de saída (ex: 'file' -> 'f') para economia extrema de tokens.")
@click.option('--level',           '-l',  default=None, type=int, help="Profundidade máxima de diretórios a inspecionar (ex: -l 1 apenas raiz, -l 2 raiz + 1 subnível).")  
@click.option('--concatenate',     '-c',  is_flag=True, help="Minifica o JSON.")
@click.option('--ai-export',       '-ai', is_flag=True, help="Gera XML para LLMs.")
@click.option('--md',              '-md', is_flag=True, help="Gera relatório em Markdown (.md) otimizado para LLMs, coexistindo com --ai-export.")
@click.option('--opt-val',         '-ov', is_flag=True, help="Gera relatório de variáveis candidatas a renomear (sonda).")
@click.option('--opt-val-apply',   '-ova', is_flag=True, help="Aplica renomeação de variáveis no source do dossiê (preserva arquivo real).")
@click.option('--output',          '-o',  default='chief_dossier.json', help="Saída do dossiê.")
@click.option('--focus',           '-f',  type=click.Choice(['vulcan', 'check', 'economic']))
@click.option('--exclude',         '-x',  multiple=True, help="Pastas ou arquivos a ignorar.")
@click.option('--ext-exclude',     '-xe', multiple=True, help="Extensões específicas a ignorar.")
@click.option('--analyze',         '-a',  is_flag=True, help="Auditoria de Cobertura.")
@click.option('--verbose',         '-v',  is_flag=True, help="Modo verboso.")
@click.option('--graph',           '-g',  is_flag=False, flag_value=1, default=0, type=int, help="Inclui arquivos relacionados (grafo de dependências). Nível de profundidade (padrão 1).")
@click.option('--manifest',        '-m',  is_flag=True, help="🦉 [THOTH] Gera o manifesto JSON de comandos para IAs (Tool Use).")
@click.argument('paths', nargs=-1, type=click.Path(exists=True), default=())
@click.pass_context
def intelligence(
    ctx, docs, source, no_comments, no_spaces, no_docstrings, level, compact_blocks,
    compact_imports, concatenate, ai_export, md, opt_val, opt_val_apply, opt_val_semantic, 
    minify_keys, clean_noise, output, focus, exclude, ext_exclude, analyze, verbose, 
    manifest, paths, graph
):
    _sonda_contrato = ctx.params['graph']
    if analyze:
        _run_analyze_coverage(paths, exclude, verbose, ext_exclude, level=level)
        return
    if manifest:
        generate_manifest()
        return
    if opt_val_semantic: opt_val = True
    if ctx.invoked_subcommand is None:
        scan_paths = paths if paths else ('.',)
        try:
            _run_dossier_scan(
                scan_paths=scan_paths, output=output, include_docs=docs, include_source=source,
                compact_imports=compact_imports, no_comments=no_comments, no_spaces=no_spaces,
                no_docstrings=no_docstrings, compact_blocks=compact_blocks, concat=concatenate,
                focus=focus, ai_export=ai_export, md_export=md, opt_val=opt_val, opt_val_apply=opt_val_apply,
                opt_val_semantic=opt_val_semantic, minify_keys=minify_keys, clean_noise=clean_noise,
                ctx=ctx, cli_excludes=exclude, ext_excludes=ext_exclude, graph_depth=graph, level=level,
            )
        except Exception:
            activate_protocol(traceback.format_exc())
            ctx.exit(1)
intelligence.add_command(audit)
def _run_dossier_scan(
    scan_paths, output, include_docs, include_source, compact_imports,
    no_comments, no_spaces, no_docstrings, compact_blocks, concat, focus,
    ai_export, md_export, opt_val, opt_val_apply, opt_val_semantic, minify_keys, clean_noise,
    ctx, cli_excludes, ext_excludes, graph_depth, level=None
):
    from doxoade.commands.intelligence_systems.intelligence_engine import analyze_file_chief
    from doxoade.commands.intelligence_systems.intelligence_utils import minify_code, get_ignore_spec 
    root = _find_project_root(os.getcwd())
    console = Console()
    extra_patterns = list(cli_excludes)
    if ext_excludes:
        for ext in ext_excludes:
            if not ext.startswith('.'): ext = '.' + ext
            extra_patterns.append(f"*{ext}")
    ignore_spec = get_ignore_spec(root, extra_patterns=extra_patterns)
    with ExecutionLogger('intelligence', root, ctx.params):
        console.print("[bold gold3]🔍 Doxoade Chief Insight v95.6 (Qwen Ready)[/bold gold3]")
        if level and level > 0: console.print(f"[bold cyan]📁 Filtro de Nível (--level): {level} nível(is) a partir do alvo[/bold cyan]")
        valid_exts = (
            '.py', '.c', '.cpp', '.h', '.hpp', '.html', '.css', '.js', '.jsx', '.ts', '.tsx',
            '.pyd', '.so', '.toml', '.md', '.s', '.json', '.txt', '.lua' 
        )
        all_files_raw = []
        for p in scan_paths:
            p_abs = os.path.abspath(p)
            if os.path.isfile(p_abs): all_files_raw.append(p_abs)
            else:
                nav = DNM(p_abs)
                scanned = nav.scan(extensions=list(valid_exts))
                if level and level > 0:
                    scanned = [
                        f for f in scanned
                        if len(Path(os.path.relpath(f, p_abs)).parts) <= level
                    ]
                all_files_raw.extend(scanned)
        unique_files = []
        for f in dict.fromkeys(all_files_raw):
            rel_path = os.path.relpath(f, root).replace('\\', '/')
            explicitly_requested = any(os.path.abspath(f) == os.path.abspath(p) for p in scan_paths if os.path.isfile(p))
            if explicitly_requested or not ignore_spec.match_file(rel_path): unique_files.append(f)
        neighbors_map = {}
        if graph_depth > 0:
            from doxoade.commands.intelligence_systems.graph_builder import get_graph_neighbors
            console.print(
                f"[bold cyan]🕸️  Construindo Grafo de Dependências "
                f"(Profundidade: {graph_depth})...[/bold cyan]"
            )
            try:
                neighbors_map, new_files = get_graph_neighbors(
                    unique_files, root, ignore_spec, graph_depth
                )
                if new_files:
                    console.print(
                        f"[bold green]   ↳ {len(new_files)} arquivo(s) "
                        f"relacionado(s) descoberto(s)[/bold green]"
                    )
                unique_files.extend(new_files)
                unique_files = list(dict.fromkeys(unique_files))
                output_abs = os.path.abspath(output)
                output_stem = Path(output).stem.lower()
                _OUTPUT_PATTERNS = (
                   '_llm.xml', '_llm.md', 'chief_dossier',
                   'doxoade_manifest', '.doxoade',
                )
                def _is_self_output(f_abs: str) -> bool:
                   f_abs_l = f_abs.lower()
                   if os.path.abspath(f_abs) == output_abs: return True
                   if any(f_abs_l.endswith(p) for p in _OUTPUT_PATTERNS): return True
                   if output_stem and Path(f_abs).stem.lower() == output_stem: return True
                   return False
                before = len(unique_files)
                unique_files = [f for f in unique_files if not _is_self_output(f)]
                excluded = before - len(unique_files)
                if excluded: console.print(f"[dim]   🛡 {excluded} arquivo(s) de saída auto-excluído(s) do grafo[/dim]")
            except Exception as e:
                console.print(f"[bold red]   ⚠ Grafo falhou: {e}[/bold red]")
                neighbors_map = {}
        dossier_files = []
        with click.progressbar(unique_files, label='[VULCAN:INTEL]') as bar:
            for f in bar:
                try:
                    res = analyze_file_chief(f, root, docs=include_docs, source=include_source, no_docstrings=no_docstrings)
                    if res and isinstance(res, dict) and 'size' in res:
                        if include_source and not res.get('source_minified') and not res.get('error'):
                            try:
                                with open(f, 'r', encoding='utf-8', errors='ignore') as _fb: _raw = _fb.read()
                                if _raw: res['source_minified'] = _raw
                            except Exception: pass
                        src = res.get('source_minified')
                        if src and (no_comments or no_spaces or no_docstrings or compact_blocks):
                            _minified = minify_code(
                                src, f, no_comments, no_spaces, 
                                no_docstrings=no_docstrings, 
                                compact_blocks=compact_blocks,
                                compact_imports=compact_imports,
                                clean_noise=clean_noise 
                            )
                            if _minified and _minified.strip(): res['source_minified'] = _minified
                        if graph_depth > 0 and f in neighbors_map:
                            res['graph_neighbors'] = [
                                os.path.relpath(x, root).replace('\\', '/') 
                                for x in neighbors_map[f]
                            ]
                        dossier_files.append(res)
                except Exception: continue
        optval_mapping = {}
        if opt_val or opt_val_apply:
            from doxoade.commands.intelligence_systems.intelligence_utils import VariableOptimizer
            toml_preserves = []
            intel_path = os.path.join(root, "intelligence.toml")
            if os.path.exists(intel_path):
                try:
                    import toml
                    toml_preserves = toml.load(intel_path).get("optval_preserve", [])
                except Exception as e: console.print(f"[yellow]⚠ intelligence.toml inválido: {e}[/yellow]")
            optval_report = []
            for f in unique_files:
                if not f.endswith('.py'): continue
                try:
                    with open(f, 'r', encoding='utf-8', errors='ignore') as fh: _src = fh.read()
                    rep = VariableOptimizer(
                        _src, os.path.relpath(f, root).replace('\\', '/'), toml_preserves,
                        semantic=opt_val_semantic  
                    ).get_report()
                except Exception as e:
                    console.print(f"[dim]   opt-val skip {os.path.basename(f)}: {e}[/dim]")
                    continue
                if rep['total']:
                    optval_report.append(rep)
                    for c in rep['candidates']: optval_mapping.setdefault(c['original'], c['suggested'])
            if opt_val:
                optval_output = (output[:-5] if output.endswith('.json') else output) + '.optval.json'
                with open(optval_output, 'w', encoding='utf-8', newline='\n') as fh: json.dump(optval_report, fh, indent=2, ensure_ascii=False)
                console.print(f"\n[bold cyan]🔍 Relatório Opt-Val: {optval_output}[/bold cyan]")
                console.print(f"   📊 {sum(r['total'] for r in optval_report)} candidatos em {len(optval_report)} arquivo(s)")
    if opt_val_semantic: opt_val = True
    if opt_val_apply and optval_mapping and include_source:
        import py_compile
        import tempfile
        from doxoade.commands.intelligence_systems.intelligence_utils import apply_variable_renaming
        console.print(f"\n[bold yellow]⚡ Aplicando renomeação em {len(optval_mapping)} variáveis...[/bold yellow]")
        renamed_count = 0
        fallback_count = 0
        for dossier_file in dossier_files:
            if not dossier_file.get('path', '').endswith('.py'): continue
            src = dossier_file.get('source_minified')
            if not src: continue
            renamed_src = apply_variable_renaming(src, optval_mapping)
            try:
                with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as tmp:
                    tmp.write(renamed_src)
                    tmp_path = tmp.name
                py_compile.compile(tmp_path, doraise=True)
                dossier_file['source_minified'] = renamed_src
                dossier_file['opt_val_applied'] = True
                renamed_count += 1
            except py_compile.PyCompileError:
                fallback_count += 1
            finally:
                try: os.unlink(tmp_path)
                except Exception: pass
        console.print(f"[bold green]✔ Renomeação aplicada: {renamed_count} arquivo(s)[/bold green]")
        if fallback_count > 0: console.print(f"[yellow]   ⚠ {fallback_count} arquivo(s) com fallback (minificação preservada)[/yellow]")
        if opt_val:
            optval_output = (output[:-5] if output.endswith('.json') else output) + '.optval.json'
            with open(optval_output, 'w', encoding='utf-8', newline='\n') as fh: json.dump(optval_report, fh, indent=2, ensure_ascii=False)
            console.print(f"\n[bold cyan]🔍 Relatório Opt-Val: {optval_output}[/bold cyan]")
            console.print(f"   📊 {sum(r['total'] for r in optval_report)} candidatos em {len(optval_report)} arquivo(s)")
    _save_report(
        dossier_files, output, root, concat, focus, ai_export, md_export,
        console, graph_depth, include_source, no_docstrings,
        optval_mapping=optval_mapping, minify_keys=minify_keys,
        suppress_mapping=opt_val_semantic,   
    )
def _save_report(files, output, root, concat, focus, ai_export, md_export, console,
                 graph_depth=0, include_source=False, no_docstrings=False,
                 optval_mapping=None, minify_keys=False, suppress_mapping=False):
    from datetime import datetime, timezone
    report_files = []
    economic_summary = {}
    report_type = "nexus_intelligence_report"
    if focus:
        report_type = f"{focus}_intelligence_report"
        console.print(f"[bold yellow]⚡ Gerando Relatório Focado: {focus.upper()}[/bold yellow]")
        total_complexity = 0
        total_debt_tags = 0
        total_mpot_violations = 0
        for f in files:
            include_file = True
            if focus == 'vulcan':
                god_assignment = f.get("god_assignment", "Unknown")
                complexity = f.get("complexity", 0)
                include_file = god_assignment in ["Anúbis", "Zeus", "Atena"] or complexity > 10
            elif focus == 'check':
                mpot_violations = f.get("mpot_4_violations", 0)
                debt_tags = f.get("debt_tags", [])
                complexity = f.get("complexity", 0)
                include_file = mpot_violations > 0 or len(debt_tags) > 0 or complexity > 15
            elif focus == 'economic': include_file = True
            if include_file:
                report_files.append(f)
                total_complexity += f.get("complexity", 0)
                total_debt_tags += len(f.get("debt_tags", []))
                total_mpot_violations += f.get("mpot_4_violations", 0)
        economic_summary = {
            "total_files_scanned": len(files),
            "total_files_in_report": len(report_files),
            "god_distribution_in_report": _calculate_distribution(report_files),
            "average_complexity_in_report": (total_complexity / len(report_files)) if report_files else 0,
            "total_debt_tags_in_report": total_debt_tags,
            "total_mpot_violations_in_report": total_mpot_violations
        }
        if focus == 'economic':
            summarized_report_files = []
            for f in report_files:
                summarized_report_files.append({
                    "path": f.get("path"),
                    "god_assignment": f.get("god_assignment"),
                    "status": f.get("status"),
                    "complexity": f.get("complexity", 0),
                    "functions_count": len(f.get("functions", [])),
                    "classes_count": len(f.get("classes", [])),
                    "docstring_intent": "N/A" if no_docstrings else f.get("docstring_intent", "N/A"),
                    "debt_tags_count": len(f.get("debt_tags", [])),
                    "mpot_violations_count": f.get("mpot_4_violations", 0)
                })
            report_files = summarized_report_files
    else:
        report_files = files
        total_complexity = sum(f.get("complexity", 0) for f in files)
        total_debt_tags = sum(len(f.get("debt_tags", [])) for f in files)
        total_mpot_violations = sum(f.get("mpot_4_violations", 0) for f in files)
        economic_summary = {
            "total_files_scanned": len(files),
            "total_files_in_report": len(files),
            "god_distribution_in_report": _calculate_distribution(files),
            "average_complexity_in_report": (total_complexity / len(files)) if files else 0,
            "total_debt_tags_in_report": total_debt_tags,
            "total_mpot_violations_in_report": total_mpot_violations
        }
    if graph_depth > 0:
        total_graph_edges = sum(len(f.get('graph_neighbors', [])) for f in files)
        economic_summary["total_graph_edges"] = total_graph_edges
        economic_summary["graph_depth"] = graph_depth
    from doxoade.commands.intelligence_systems.intelligence_utils import get_god_glossary
    report = {
        report_type: {
            "version": "2026.Chief.v2",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "target_project": os.path.basename(root),
            "token_optimization": "ENABLED" if concat else "DISABLED",
            "focus_applied": focus if focus else "NONE",
            "no_docstrings": no_docstrings
        },
        "god_glossary": get_god_glossary(),
        "economic_summary": economic_summary,
        "codebase_map": report_files
    }
    if optval_mapping and not suppress_mapping: report["optval_mapping"] = dict(sorted(optval_mapping.items()))
    if ai_export:
        ai_output = (output[:-5] if output.endswith('.json') else output) + "_llm.xml"
        _save_llm_report(report, ai_output, console, include_source=include_source, no_docstrings=no_docstrings)
    if md_export: _save_md_report(report, output, console, include_source=include_source, no_docstrings=no_docstrings)
    if not ai_export and not md_export:
        from doxoade.commands.intelligence_systems.intelligence_utils import minify_dict_keys, VariableOptimizer
        payload = minify_dict_keys(report, VariableOptimizer.KEY_MINIFY_MAP, active=minify_keys)
        with open(output, 'w', encoding='utf-8', newline='\n') as f: json.dump(payload, f, indent=None if concat else 2, ensure_ascii=False)
        console.print(f"\n[bold green]✅ Dossiê NEXUS Gerado: {output}[/bold green]")
def _calculate_distribution(files):
    dist = {}
    for f in files:
        g = f.get("god_assignment", "Unknown")
        dist[g] = dist.get(g, 0) + 1
    return dist
import tempfile
import shutil
def _save_md_report(report_data, output_path, console, include_source=False, no_docstrings=False):
    import sys
    lines = []
    meta = None
    for key in report_data.keys():
        if key.endswith("intelligence_report"):
            meta = report_data[key]
            break
    lines.append("
    if meta:
        lines.append(f"**Target:** `{meta.get('target_project')}`")
        lines.append(f"**Generated:** {meta.get('generated_at')}")
        lines.append(f"**Focus:** {meta.get('focus_applied') or 'NONE'}\n")
    mapping = report_data.get("optval_mapping", {})
    if mapping:
        lines.append("
        lines.append("| Original | Suggested |")
        lines.append("|:---|:---|")
        for orig, sug in mapping.items(): lines.append(f"| `{orig}` | `{sug}` |")
        lines.append("")
    eco = report_data.get("economic_summary", {})
    lines.append("
    lines.append(f"- **Files Scanned:** {eco.get('total_files_scanned', 0)}")
    lines.append(f"- **Files in Report:** {eco.get('total_files_in_report', 0)}")
    lines.append(f"- **Avg Complexity:** {eco.get('average_complexity_in_report', 0):.2f}")
    lines.append(f"- **Debt Tags:** {eco.get('total_debt_tags_in_report', 0)}")
    if "total_graph_edges" in eco: lines.append(f"- **Graph Edges:** {eco.get('total_graph_edges', 0)} (Depth: {eco.get('graph_depth', 0)})")
    lines.append("")
    glossary = report_data.get("god_glossary", {})
    if glossary:
        lines.append("
        for god, desc in glossary.items(): lines.append(f"- **{god}**: {desc}")
        lines.append("")
    lines.append("
    for f in report_data.get("codebase_map", []):
        path = f.get('path', 'unknown')
        god = f.get('god_assignment', 'Unknown')
        comp = f.get('complexity', 0)
        status = f.get('status', 'unknown')
        lines.append(f"
        lines.append(f"- **Complexity:** {comp} | **Status:** {status}")
        funcs = f.get('functions', [])
        if funcs:
            funcs_str = []
            for fn in funcs:
                if isinstance(fn, str): funcs_str.append(fn)
                elif isinstance(fn, dict): funcs_str.append(str(fn.get('name', 'unknown')))
                else: funcs_str.append(str(getattr(fn, 'name', fn)))
            lines.append(f"- **Functions:** {', '.join(funcs_str)}")
        debt = f.get('debt_tags_count', len(f.get('debt_tags', [])))
        mpot = f.get('mpot_violations_count', f.get('mpot_4_violations', 0))
        if debt > 0 or mpot > 0: lines.append(f"- **⚠️ Technical Debt:** {debt} tags, {mpot} ProDeNov violations")
        graph_n = f.get('graph_neighbors', [])
        if graph_n:
            lines.append("- **Graph Neighbors:**")
            for neighbor in graph_n: lines.append(f"  - `{neighbor}`")
        src = f.get('source_minified')
        if src and include_source:
            lang = MD_LANG.get(Path(path).suffix.lower(), '')
            fence = _md_fence(src)
            lines.append(f"\n{fence}{lang}")
            lines.append(src)
            lines.append(f"{fence}\n")
        else: lines.append("")
    md_output = _md_path(output_path)
    content = "\n".join(lines)
    try:
        with open(md_output, 'w', encoding='utf-8', newline='\n') as f: f.write(content)
    except Exception as e:
        console.print(f"[red]✘ Falha ao gerar MD: {e}[/red]")
        return
    console.print(f"\n[bold magenta]🤖 Dossiê Markdown Gerado: {md_output}[/bold magenta]")
def _save_llm_report(report_data, output_path, console, include_source=False, no_docstrings=False):
    lines = []
    meta = None
    for key in report_data.keys():
        if key.endswith("intelligence_report"):
            meta = report_data[key]
            break
    if meta:
        lines.append('<?xml version="1.0" encoding="UTF-8"?>')
        lines.append('<doxoade_nexus_report>')
        lines.append(f'  <target_project>{meta.get("target_project")}</target_project>')
        lines.append(f'  <generated_at>{meta.get("generated_at")}</generated_at>')
        lines.append(f'  <focus_applied>{meta.get("focus_applied")}</focus_applied>')
        eco = report_data.get("economic_summary", {})
        lines.append('  <project_summary>')
        lines.append(f'    <total_files_scanned>{eco.get("total_files_scanned", 0)}</total_files_scanned>')
        lines.append(f'    <total_files_in_report>{eco.get("total_files_in_report", 0)}</total_files_in_report>')
        lines.append(f'    <average_complexity>{eco.get("average_complexity_in_report", 0):.2f}</average_complexity>')
        lines.append(f'    <total_debt_tags>{eco.get("total_debt_tags_in_report", 0)}</total_debt_tags>')
        if "total_graph_edges" in eco:
            lines.append(f'    <total_graph_edges>{eco.get("total_graph_edges", 0)}</total_graph_edges>')
            lines.append(f'    <graph_depth>{eco.get("graph_depth", 0)}</graph_depth>')
        lines.append('    <god_distribution>')
        for god, count in eco.get("god_distribution_in_report", {}).items():
            safe_god = god.lower().replace('ú','u').replace('ã','a').replace('é','e').replace('í','i').replace('ó','o')
            lines.append(f'      <{safe_god}>{count}</{safe_god}>')
        lines.append('    </god_distribution>')
        lines.append('  </project_summary>')
        glossary = report_data.get("god_glossary", {})
        if glossary:
            lines.append('  <god_glossary>')
            for god, desc in glossary.items():
                safe_god = god.lower().replace('ú','u').replace('ã','a').replace('é','e').replace('í','i').replace('ó','o').replace(' ','_')
                import re as _re
                safe_god = _re.sub(r'[^a-z0-9_\-.]', '_', safe_god)
                import html
                desc_escaped = html.escape(desc)
                lines.append(f'    <{safe_god}>{desc_escaped}</{safe_god}>')
            lines.append('  </god_glossary>')
        lines.append('  <codebase_map>')
        for f in report_data.get("codebase_map", []):
            path = f.get('path', 'unknown')
            god = f.get('god_assignment', 'Unknown')
            comp = f.get('complexity', 0)
            status = f.get('status', 'unknown')
            lines.append(f'    <file path="{path}" role="{god}" complexity="{comp}" status="{status}">')
            classes = f.get('classes', [])
            if classes: lines.append(f'      <classes>{", ".join(str(c) for c in classes)}</classes>')
            funcs = f.get('functions', [])
            if funcs:
                if include_source or no_docstrings:
                    funcs_str = []
                    for fn in funcs:
                        if isinstance(fn, str):  funcs_str.append(fn)
                        elif isinstance(fn, dict):  funcs_str.append(str(fn.get('name', 'unknown')))
                        else:  funcs_str.append(str(getattr(fn, 'name', fn)))
                    lines.append(f'      <functions>{", ".join(funcs_str)}</functions>')
                else:
                    has_docs = any(isinstance(fn, dict) and fn.get('docstring') for fn in funcs)
                    if has_docs:
                        lines.append('      <functions>')
                        for fn in funcs:
                            if isinstance(fn, dict):
                                name = fn.get('name', 'unknown')
                                doc = fn.get('docstring', '')
                                import html
                                doc_escaped = html.escape(doc) if doc else ''
                                lines.append(f'        <function name="{name}">{doc_escaped}</function>')
                            else: lines.append(f'        <function name="{fn}"></function>')
                        lines.append('      </functions>')
                    else:
                        funcs_str = []
                        for fn in funcs:
                            if isinstance(fn, str): funcs_str.append(fn)
                            elif isinstance(fn, dict): funcs_str.append(str(fn.get('name', 'unknown')))
                            else: funcs_str.append(str(getattr(fn, 'name', fn)))
                        lines.append(f'      <functions>{", ".join(funcs_str)}</functions>')
            debt = f.get('debt_tags_count', len(f.get('debt_tags', [])))
            mpot = f.get('mpot_violations_count', f.get('mpot_4_violations', 0))
            if debt > 0 or mpot > 0: lines.append(f'      <technical_debt tags="{debt}" mpot_violations="{mpot}" />')
            graph_n = f.get('graph_neighbors', [])
            if graph_n:
                lines.append('      <graph_neighbors>')
                for neighbor in graph_n: lines.append(f'        <neighbor>{neighbor}</neighbor>')
                lines.append('      </graph_neighbors>')
            src = f.get('source_minified')
            trunc = f.get('source_truncated_at')
            if src:
                safe_src = src.replace(']]>', ']]]]><![CDATA[>')
                attr = f' truncated_at="{trunc}"' if trunc else ''
                lines.append(f'      <source_code{attr}><![CDATA[')
                for code_line in safe_src.splitlines(): lines.append(code_line)
                lines.append('      ]]></source_code>')
            lines.append('    </file>')
        lines.append('  </codebase_map>')
        lines.append('</doxoade_nexus_report>')
        with open(output_path, 'w', encoding='utf-8') as f: f.write("\n".join(lines))
        console.print(f"\n[bold magenta]🤖 Dossiê LLM-Ready Gerado: {output_path}[/bold magenta]")
        from doxoade.commands.intelligence_systems.intelligence_truncation import verify_dossier_integrity
        is_intact, msg = verify_dossier_integrity(output_path)
        if not is_intact: console.print(f"[bold red]⚠️ [ANÚBIS] {msg}[/bold red]")
        else:
            console.print(f"[bold green]✔ [MA'AT] Dossiê gravado com integridade validada. {msg}[/bold green]")
def _run_analyze_coverage(scan_paths, cli_excludes, verbose, ext_excludes, level):
    from doxoade.commands.intelligence_systems.intelligence_engine import analyze_file_chief
    from doxoade.commands.intelligence_systems.intelligence_utils import get_ignore_spec
    from rich.table import Table
    scan_paths = scan_paths if scan_paths else ('.',)
    root = _find_project_root(os.getcwd())
    extra_patterns = list(cli_excludes)
    if ext_excludes:
        for ext in ext_excludes:
            if not ext.startswith('.'): ext = '.' + ext
            extra_patterns.append(f"*{ext}")
    ignore_spec = get_ignore_spec(root, extra_patterns=extra_patterns)
    stats = {
        "raw": 0, "ignored": 0, "unsupported": 0, "target": 0,
        "success": 0, "failed": 0, "corrupt": 0,
        "with_source": 0,  
    }
    failures = []
    ignored_files = []
    unsupported_exts = {}  
    console = Console()
    console.print("\n[bold cyan]🔍 Iniciando Auditoria de Cobertura Nexus (PASC Compliance)...[/bold cyan]\n")
    all_files_raw = []
    for p in scan_paths:
        p_abs = os.path.abspath(p)
        if os.path.isfile(p_abs): all_files_raw.append(p_abs)
        else:
            nav = DNM(p_abs)
            scanned = nav.scan()
            if level and level > 0:
                scanned = [
                    f for f in scanned
                    if len(Path(os.path.relpath(f, p_abs)).parts) <= level
                ]
            all_files_raw.extend(scanned)
    with click.progressbar(all_files_raw, label='[AUDIT] Analisando codebase') as bar:
        for f_abs in bar:
            stats["raw"] += 1
            rel_path = os.path.relpath(f_abs, root).replace('\\', '/')
            if ignore_spec.match_file(rel_path):
                stats["ignored"] += 1
                if verbose: ignored_files.append(rel_path)
                continue
            if not f_abs.endswith(VALID_EXTS):
                stats["unsupported"] += 1
                ext = os.path.splitext(f_abs)[1].lower()
                if ext: unsupported_exts[ext] = unsupported_exts.get(ext, 0) + 1
                continue
            stats["target"] += 1
            try:
                res = analyze_file_chief(f_abs, root, source=True)  
                if res.get("source_minified"): stats["with_source"] += 1
                if res.get("error"):
                    stats["failed"] += 1
                    failures.append({"file": rel_path, "reason": res["error"]})
                elif res.get("status") == "corrupt":
                    stats["corrupt"] += 1
                    failures.append({"file": rel_path, "reason": "Syntax/Parse Error (AST failed)"})
                else: stats["success"] += 1
            except Exception as e:
                stats["failed"] += 1
                failures.append({"file": rel_path, "reason": str(e)})
    console.print("\n[bold green]✅ Auditoria Concluída.[/bold green]")
    table = Table(title="📊 Resumo de Cobertura e Integridade")
    table.add_column("Métrica", style="cyan")
    table.add_column("Total", justify="right", style="magenta")
    table.add_row("[cyan]Com Source (-s)[/cyan]", str(stats["with_source"]))
    table.add_row("Arquivos Brutos (DNM)", str(stats["raw"]))
    table.add_row("Ignorados (Blacklist)", str(stats["ignored"]))
    table.add_row("Extensão Não Suportada", str(stats["unsupported"]))
    table.add_row("Alvos Válidos", str(stats["target"]))
    table.add_row("[green]Parseados com Sucesso[/green]", str(stats["success"]))
    table.add_row("[red]Falha de Leitura/IO[/red]", str(stats["failed"]))
    table.add_row("[yellow]Código Corrompido (AST)[/yellow]", str(stats["corrupt"]))
    console.print(table)
    if unsupported_exts:
        console.print("\n[bold yellow]📦 Extensões Encontradas mas Não Suportadas pelo Motor Nexus:[/bold yellow]")
        ext_table = Table(show_header=True, header_style="bold yellow")
        ext_table.add_column("Extensão", style="cyan")
        ext_table.add_column("Quantidade", justify="right", style="magenta")
        sorted_exts = sorted(unsupported_exts.items(), key=lambda x: x[1], reverse=True)
        for ext, count in sorted_exts: ext_table.add_row(ext if ext else "[dim](sem extensão)[/dim]", str(count))
        console.print(ext_table)
        console.print("[dim]💡 Dica: Para adicionar suporte nativo, crie um analisador (ex: intelligence_java.py) e adicione a extensão em `VALID_EXTS` no `intelligence_engine.py` e aqui na auditoria.[/dim]")
    total_processed = stats["success"] + stats["failed"] + stats["corrupt"]
    if total_processed == stats["target"]: console.print("\n[bold green]🎯 VEREDICTO: 100% dos arquivos alvo foram processados pelo motor.[/bold green]")
    else: console.print("\n[bold red]⚠️ VEREDICTO: Houve perda de arquivos no pipeline de parsing![/bold red]")
    if verbose:
        if ignored_files:
            console.print(f"\n[bold yellow]📂 Arquivos Ignorados pela Blacklist ({len(ignored_files)}):[/bold yellow]")
            for f in ignored_files[:10]:  console.print(f"  [dim]- {f}[/dim]")
            if len(ignored_files) > 10: console.print(f"  [dim]... e mais {len(ignored_files) - 10} arquivos.[/dim]")
        if failures:
            console.print(f"\n[bold red]🐞 Arquivos com Falha de Parsing ({len(failures)}):[/bold red]")
            fail_table = Table(show_header=True, header_style="bold red")
            fail_table.add_column("Arquivo")
            fail_table.add_column("Motivo")
            for f in failures: fail_table.add_row(f["file"], f["reason"])
            console.print(fail_table)
def _strip_ansi(text: str) -> str: return ANSI_ESCAPE.sub('', text) if text else ""
def _clean_type(param_type) -> str:
    t = str(param_type)
    if "Path" in t: return "PATH"
    if "Choice" in t: return "CHOICE"
    if "Int" in t: return "INT"
    if "Float" in t: return "FLOAT"
    if "Bool" in t: return "BOOL"
    return ""  
def _extract_examples(help_text: str) -> list:
    if not help_text: return []
    clean = _strip_ansi(help_text)
    m = re.search(r'Exemplos?:\s*(.*?)(?:\n\n|\Z)', clean, re.DOTALL | re.IGNORECASE)
    if m: return [l.strip().lstrip('- ') for l in m.group(1).split('\n') if l.strip().startswith(('doxoade', '-'))]
    return []
def _cmd_to_xml(cmd, name: str) -> ET.Element:
    elem = ET.Element("cmd", name=name)
    desc = _strip_ansi(cmd.help or "").strip()
    if desc: elem.set("desc", desc)
    examples = _extract_examples(cmd.help)
    if examples:
        ex_elem = ET.SubElement(elem, "examples")
        ex_elem.text = " | ".join(examples)
    for param in cmd.params:
        if isinstance(param, click.Argument):
            attrs = {"name": param.name}
            t = _clean_type(param.type)
            if t: attrs["type"] = t
            if getattr(param, "required", False): attrs["req"] = "1"
            ET.SubElement(elem, "arg", **attrs)
    for param in cmd.params:
        if isinstance(param, click.Option):
            attrs = {"name": param.name}
            attrs["flags"] = ",".join(param.opts + param.secondary_opts)
            t = _clean_type(param.type)
            if t: attrs["type"] = t
            help_text = _strip_ansi(getattr(param, "help", None) or "").strip()
            if help_text: attrs["help"] = help_text
            if param.is_flag: attrs["flag"] = "1"
            if param.multiple: attrs["multi"] = "1"
            if getattr(param, "required", False): attrs["req"] = "1"
            if not param.is_flag and param.default is not None:
                d = str(param.default)
                if d not in ("Sentinel.UNSET", "None", "", "False"): attrs["default"] = d
            ET.SubElement(elem, "opt", **attrs)
    if isinstance(cmd, click.MultiCommand):
        ctx = click.Context(cmd)
        for sub_name in cmd.list_commands(ctx):
            sub_cmd = cmd.get_command(ctx, sub_name)
            if sub_cmd: elem.append(_cmd_to_xml(sub_cmd, sub_name))
    return elem
def generate_manifest():
    import shutil
    from doxoade.cli import cli
    ctx = click.Context(cli)
    root = ET.Element("doxoade")
    root.set("version", "85.1")
    root.set("mode", "dry-run")
    root.set("exec", "--run")
    desc_elem = ET.SubElement(root, "desc")
    desc_elem.text = _strip_ansi(cli.help or "").strip()
    for cmd_name in cli.list_commands(ctx):
        cmd = cli.get_command(ctx, cmd_name)
        if cmd: root.append(_cmd_to_xml(cmd, cmd_name))
    ET.indent(root, space="  ")
    xml_bytes = ET.tostring(root, encoding="unicode", xml_declaration=False)
    xml_str = '<?xml version="1.0" encoding="utf-8"?>\n' + xml_bytes
    out_path = (Path.cwd() / "doxoade_manifest_v2.xml").resolve()
    if out_path.is_dir():
        click.secho(f"⚠️ [ANÚBIS] '{out_path.name}' é um diretório corrompido. Removendo...", fg="yellow")
        shutil.rmtree(out_path)
    elif out_path.is_file():
        try: out_path.unlink() 
        except PermissionError:
            click.secho(f"⚠️ [ANÚBIS] Arquivo travado por outro programa. Feche-o (ex: Notepad++) e tente novamente.", fg="yellow")
            return
    try:
        out_path.write_text(xml_str, encoding="utf-8")
        cmd_count = len(list(root.iter("cmd")))
        line_count = xml_str.count('\n') + 1
        click.secho(f"✅ [THOTH] Manifesto gerado: {out_path}", fg="green", bold=True)
        click.secho(f"   📦 {cmd_count} comandos | {line_count} linhas | {len(xml_str)//1024}KB", fg="cyan")
    except OSError as e: raise RuntimeError(f"🚨 [ANÚBIS] Falha crítica ao gravar em '{out_path}'. Detalhes: {e}")
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação de intelligence...")
    print("\n[TESTE 1] _md_path - derivação de caminho")
    assert _md_path("test.json") == "test.md", "Falha em test.json -> test.md"
    assert _md_path("test.xml") == "test.md", "Falha em test.xml -> test.md"
    assert _md_path("test.md") == "test.md", "Falha em test.md -> test.md"
    assert _md_path("test") == "test.md", "Falha em test -> test.md"
    print("[OK] Teste 1 passou")
    print("\n[TESTE 2] _md_fence - fence dinâmico")
    test_src1 = "code without backticks"
    fence1 = _md_fence(test_src1)
    assert fence1 == "```", f"Esperado ```, got {fence1}"
    test_src2 = "code with ``` inside"
    fence2 = _md_fence(test_src2)
    assert len(fence2) == 4, f"Esperado fence de 4 crases, got {len(fence2)}"
    print("[OK] Teste 2 passou")
    print("\n[✔] Todos os testes de intelligence passaram!")
````

### ⚡ [Zeus] `doxoade/commands/intelligence_systems/intelligence_audit.py`
- **Complexity:** 60 | **Status:** stable
- **Functions:** _parse_dossier_md, _parse_dossier, _classify_diff, _diff_literal, _render_report, audit, _emit_exit_code, _norm_lines
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import difflib
from pathlib import Path
from typing import Dict, List, Optional
import click
import xml.etree.ElementTree as ET
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.filesystem import _find_project_root
def _parse_dossier_md(md_path: str) -> Dict:
    with open(md_path, "r", encoding="utf-8", errors="replace") as fh: raw = fh.read()
    if "
        raise click.ClickException(f"'{md_path}' não parece um dossiê Markdown.")
    files = []
    header_pattern = re.compile(r'^
    fence_pattern = re.compile(r'^(`{3,})(\w*)\n(.*?)^\1$', re.MULTILINE | re.DOTALL)
    headers = list(header_pattern.finditer(raw))
    for i, header_match in enumerate(headers):
        god = header_match.group(1)
        path = header_match.group(2)
        start_pos = header_match.end()
        end_pos = headers[i + 1].start() if i + 1 < len(headers) else len(raw)
        section = raw[start_pos:end_pos]
        fence_match = fence_pattern.search(section)
        source_raw = fence_match.group(3) if fence_match else None
        files.append({"path": path, "source_raw": source_raw, "god": god})
    return {"files": files}
def _parse_dossier(xml_path: str) -> Dict:
    with open(xml_path, "r", encoding="utf-8", errors="replace") as fh: raw = fh.read()
    if "<doxoade_nexus_report>" not in raw: raise click.ClickException(f"'{xml_path}' não parece um dossiê.")
    fixed = re.sub(r"<(/?)([a-z_][a-z0-9_]*)'([a-z0-9_\-.]*)\s*>", r"<\1\2_\3>", raw)
    fixed = fixed.replace(']]><![CDATA[>', ']]]]><![CDATA[>')
    try: root = ET.fromstring(fixed)
    except ET.ParseError as e:
        raise click.ClickException(
            f"XML inválido mesmo após correção inline: {e}. "
            f"O arquivo pode estar truncado ou corrompido."
        )
    files = []
    for file_elem in root.iter("file"):
        path = file_elem.get("path")
        src_elem = file_elem.find("source_code")
        source_raw = src_elem.text if src_elem is not None else None
        files.append({"path": path, "source_raw": source_raw})
    return {"files": files}
def _classify_diff(diff_lines: List[str]) -> Dict:
    whitespace = 0
    comments = 0
    code = 0
    for line in diff_lines:
        if not line.startswith(('+', '-')): continue
        if line.startswith(('+++', '---')): continue
        content = line[1:].strip()
        if not content:
            whitespace += 1
            continue
        if content.startswith(('//', '/*', '*/', '
            comments += 1
            continue
        if content.startswith('--'):
            comments += 1
            continue
        if content.startswith('<!--'):
            comments += 1
            continue
        code += 1
    if code > 0 and (whitespace > 0 or comments > 0):
        return {
            "type": "mixed",
            "real_divergence": True,
            "whitespace_count": whitespace,
            "comments_count": comments,
            "code_count": code,
        }
    if code > 0:
        return {
            "type": "code",
            "real_divergence": True,
            "whitespace_count": whitespace,
            "comments_count": comments,
            "code_count": code,
        }
    if comments > 0 and whitespace > 0:
        return {
            "type": "mixed",
            "real_divergence": False,
            "whitespace_count": whitespace,
            "comments_count": comments,
            "code_count": 0,
        }
    if comments > 0:
        return {
            "type": "comments",
            "real_divergence": False,
            "whitespace_count": whitespace,
            "comments_count": comments,
            "code_count": 0,
        }
    if whitespace > 0:
        return {
            "type": "whitespace",
            "real_divergence": False,
            "whitespace_count": whitespace,
            "comments_count": 0,
            "code_count": 0,
        }
    return {
        "type": "unknown",
        "real_divergence": False,
        "whitespace_count": 0,
        "comments_count": 0,
        "code_count": 0,
    }
def _diff_literal(xml_src: str, disk_src: str, path: str, context: int) -> Dict:
    def _norm_lines(text: str):
        if not text: return []
        return [line + "\n" for line in text.splitlines()]
    xml_lines = _norm_lines(xml_src)
    disk_lines = _norm_lines(disk_src)
    diff_lines = list(difflib.unified_diff(
        xml_lines, disk_lines,
        fromfile=f"XML:{path}",
        tofile=f"DISCO:{path}",
        n=context,
        lineterm="",
    ))
    ext = os.path.splitext(path)[1].lower()
    classification = _classify_diff(diff_lines)
    note = None
    if ext in ('.c', '.cpp', '.h', '.hpp', '.cc', '.cxx'):
        if classification["type"] == "whitespace": note = "C/C++: diferenças apenas de espaços/linhas em branco (minificação)."
        elif classification["type"] == "comments": note = "C/C++: diferenças apenas de comentários (minificação)."
        elif classification["type"] == "mixed" and not classification["real_divergence"]: note = "C/C++: diferenças de espaços e comentários (minificação)."
        elif classification["type"] == "mixed":
            note = (
                f"C/C++: ATENÇÃO — há diferenças de CÓDIGO "
                f"({classification['code_count']} linha(s)). "
                f"Pode ser divergência real, não só minificação."
            )
        elif classification["type"] == "code":
            note = (
                f"C/C++: ATENÇÃO — há {classification['code_count']} linha(s) "
                f"de CÓDIGO divergente. Investigar."
            )
    elif ext == '.py':
        if classification["real_divergence"]: note = None  
    elif ext in ('.md', '.toml', '.json', '.txt', '.yml', '.yaml'):
        if not classification["real_divergence"]: note = "Doc/config: diferenças de espaços/comentários (minificação)."
    elif ext in ('.js', '.jsx', '.ts', '.tsx', '.lua'):
        if not classification["real_divergence"]: note = f"{ext[1:].upper()}: diferenças de espaços/comentários (minificação)."
    return {
        "equal": not diff_lines,
        "diff_text": "\n".join(line.rstrip("\n") for line in diff_lines),
        "xml_lines": len(xml_lines),
        "disk_lines": len(disk_lines),
        "truncated": False,
        "shown": len(diff_lines),
        "note": note,
        "ext": ext,
        "classification": classification,
    }
def _render_report(report: Dict, console: Console, list_all: bool) -> None:
    src = report.get("source")
    if src is None: return
    console.print(f"\n[bold cyan]📄 DIFF LITERAL (Camada C1) — "
                  f"{len(src)} arquivo(s) comparado(s)[/bold cyan]")
    divergences = [d for d in src if not d["equal"]]
    if not divergences:
        console.print("   [green]✔ Nenhuma divergência literal.[/green]")
        return
    py_div = [d for d in divergences if d.get("ext") == ".py"]
    c_real = [d for d in divergences if d.get("ext") in ('.c', '.cpp', '.h', '.hpp', '.cc', '.cxx')
              and d.get("classification", {}).get("real_divergence")]
    c_minif = [d for d in divergences if d.get("ext") in ('.c', '.cpp', '.h', '.hpp', '.cc', '.cxx')
               and not d.get("classification", {}).get("real_divergence")]
    doc_div = [d for d in divergences if d.get("ext") in ('.md', '.toml', '.json', '.txt', '.yml', '.yaml')]
    other_div = [d for d in divergences if d not in py_div and d not in c_real and d not in c_minif and d not in doc_div]
    console.print(f"\n[bold]📊 Veredito por extensão:[/bold]")
    if py_div: console.print(f"   [red]🔴 {len(py_div)} arquivo(s) Python divergente(s)[/red]")
    if c_real: console.print(f"   [red]🔴 {len(c_real)} arquivo(s) C/C++ com CÓDIGO divergente[/red]")
    if c_minif: console.print(f"   [yellow]🟡 {len(c_minif)} arquivo(s) C/C++ divergente(s) (minificação)[/yellow]")
    if doc_div: console.print(f"   [dim]ℹ️ {len(doc_div)} arquivo(s) doc/config divergente(s) (minificação)[/dim]")
    if other_div: console.print(f"   [cyan]ℹ️ {len(other_div)} arquivo(s) outro(s) divergente(s)[/cyan]")
    for d in divergences:
        console.print(f"\n[bold]■ {d['path']}[/bold]")
        if d.get("note"): console.print(f"   [yellow]⚠️  {d['note']}[/yellow]")
        console.print(f"   xml={d['xml_lines']} linhas | disco={d['disk_lines']} linhas")
        if d.get("truncated"): console.print(f"   [dim](diff truncado em {d['shown']} linhas)[/dim]")
        console.print(d["diff_text"])
@click.command('audit')
@click.argument('xml_path', type=click.Path(exists=True, dir_okay=False))
@click.argument('file_path', type=click.Path(exists=True, dir_okay=False), required=False)
@click.option('-U', '--context', default=3, type=int,
              help='Linhas de contexto no unified diff (default: 3).')
@click.option('--only-diff', is_flag=True,
              help='Só mostra arquivos com divergência.')
@click.option('--summary', is_flag=True,
              help='Só mostra o resumo (sem diff).')
@click.option('--filter', 'filter_mode',
              type=click.Choice(['all', 'removed', 'added']), default='all',
              help='Filtra linhas do diff: all (default), removed (só -), added (só +).')
@click.option('--strict', is_flag=True,
              help='Exit 1 para QUALQUER divergência (não só Python/Código real).')
def audit(xml_path, file_path, context, only_diff, summary, filter_mode, strict):
    root = _find_project_root(os.getcwd())
    click.echo(Fore.CYAN + Style.BRIGHT + f'--- [AUDIT] {xml_path} vs disco ---')
    if xml_path.endswith('.md'): dossier = _parse_dossier_md(xml_path)
    else: dossier = _parse_dossier(xml_path)
    target_rel = None
    if file_path:
        target_abs = os.path.abspath(file_path)
        try: target_rel = os.path.relpath(target_abs, root).replace('\\', '/')
        except ValueError: target_rel = None
        click.echo(Fore.WHITE + f'  Filtro: {target_rel}')
    compared = 0
    diverged = 0
    for f in dossier["files"]:
        path = f["path"]
        if target_rel and path != target_rel: continue
        if f["source_raw"] is None: continue
        abs_path = os.path.join(root, path.replace("/", os.sep))
        if not os.path.exists(abs_path):
            click.echo(Fore.YELLOW + f'  ⚠ Fantasma: {path}')
            continue
        with open(abs_path, "r", encoding="utf-8", errors="ignore") as fh: disk_src = fh.read()
        result = _diff_literal(f["source_raw"], disk_src, path, context)
        compared += 1
        if result["equal"]:
            if not only_diff and not summary: click.echo(Fore.GREEN + f'  ✔ {path} (idêntico)')
        else:
            diverged += 1
            if summary:
                click.echo(Fore.YELLOW + f'  ✗ {path} (divergente)')
                continue
            click.echo(Fore.YELLOW + f'\n■ {path}')
            click.echo(Fore.WHITE + f'  xml={result["xml_lines"]} linhas | disco={result["disk_lines"]} linhas')
            for line in result["diff_text"].splitlines():
                if line.startswith('+'):
                    if filter_mode in ('all', 'added'): click.echo(Fore.GREEN + line)
                elif line.startswith('-'):
                    if filter_mode in ('all', 'removed'): click.echo(Fore.RED + line)
                else:
                    if filter_mode == 'all': click.echo(Style.DIM + line + Style.RESET_ALL)
    click.echo(Fore.CYAN + f'\n--- Resumo: {compared} comparados, {diverged} divergentes ---')
    if diverged > 0: raise SystemExit(1)
def _emit_exit_code(report: Dict, strict: bool = False) -> int:
    src = report.get("source") or []
    for d in src:
        if d["equal"]: continue
        ext = d.get("ext", "")
        classification = d.get("classification", {})
        if ext == ".py": return 1
        if ext in ('.c', '.cpp', '.h', '.hpp', '.cc', '.cxx') and classification.get("real_divergence"): return 1
        if strict: return 1
    return 0
```

### ⚡ [Anúbis] `doxoade/commands/intelligence_systems/intelligence_css.py`
- **Complexity:** 0 | **Status:** stable
- **Functions:** __init__, _parse, get_summary

```python
import re
class CSSSemanticAnalyzer:
    def __init__(self, ctn: str):
        self.content = ctn
        self.lines_of_code = 0
        self.rulesets = 0
        self.media_queries = 0
        self.important_tags = 0
        self.css_vars = 0
        self.complexity = 0
        self._parse()
    def _parse(self):
        try:
            self.lines_of_code = len(self.content.splitlines())
            ctn = re.sub('/\\*.*?\\*/', '', self.content, flags=re.DOTALL)
            self.media_queries = len(re.findall('@media\\s*[^{]+\\{', ctn, flags=re.IGNORECASE))
            self.rulesets = clean_content.count('{')
            self.important_tags = clean_content.count('!important')
            self.css_vars = len(re.findall('--[\\w-]+\\s*:', ctn))
            self.complexity = self.rulesets + self.important_tags * 2
        except Exception as e:
            from doxoade.tools.error_info import handle_error
            handle_error(e, context='CSSSemanticAnalyzer._parse', silent=True)
    def get_summary(self): return {'lines': self.lines_of_code, 'complexity': self.complexity, 'css_stats': {'rulesets': self.rulesets, 'media_queries': self.media_queries, 'important_tags': self.important_tags, 'css_variables': self.css_vars}}
```

### ⚡ [Dionísio] `doxoade/commands/intelligence_systems/intelligence_engine.py`
- **Complexity:** 35 | **Status:** stable
- **Functions:** analyze_file_chief, _get_safe_backups, _perform_triple_diff, _analyze_layer
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import os
import ast
from datetime import datetime
from doxoade.commands.intelligence_systems.intelligence_utils import (
    SemanticAnalyzer, CSemanticAnalyzer, HTMLSemanticAnalyzer,
    NexusThothMapper, ChiefInsightVisitor, find_debt_tags,
    TOMLSemanticAnalyzer, MDSemanticAnalyzer, AssemblySemanticAnalyzer,
    JSONSemanticAnalyzer, TXTSemanticAnalyzer 
)
from doxoade.commands.intelligence_systems.intelligence_css import CSSSemanticAnalyzer
from doxoade.commands.intelligence_systems.intelligence_js  import JSSemanticAnalyzer
from doxoade.commands.intelligence_systems.intelligence_lua import LuaSemanticAnalyzer
from doxoade.commands.intelligence_systems.intelligence_truncation import TruncationChecker
from doxoade.commands.intelligence_systems.intelligence_lua_truncation import analyze_lua_integrity
CRITICAL_THRESHOLD = datetime(2026, 2, 14, 21, 0, 0)
SOURCE_CHAR_LIMIT = int(os.environ.get("DOXOADE_SOURCE_LIMIT", "0"))  
def analyze_file_chief(fil_pth: str, project_root: str, doc=False, source=False, no_docstrings=False) -> dict:
    pth0 = os.path.relpath(fil_pth, project_root).replace('\\', '/')
    dat = {
        "path": pth0,
        "size": os.path.getsize(fil_pth),
        "god_assignment": "Unknown"
    }
    val = (
        '.py', '.c', '.cpp', '.h', '.hpp', '.html', '.css', 
        '.js', '.jsx', '.ts', '.tsx', '.pyd', '.so', '.toml', 
        '.md', '.s', '.asm', '.json', '.txt', '.lua'
    )
    if not file_path.endswith(val): return dat
    try:
        if file_path.endswith(('.pyd', '.so', '.dll', '.exe')):
            data.update({
                "status": "native_compiled",
                "complexity": 0,
                "god_assignment": "Vulcan",
                "binary_info": {
                    "last_modified": datetime.fromtimestamp(os.path.getmtime(fil_pth)).isoformat(),
                    "type": "Binary Executable/Library"
                }
            })
            return dat
        with open(fil_pth, 'r', encoding='utf-8', errors='ignore') as f: ctn = f.read()
        if file_path.endswith('.lua'): tru = analyze_lua_integrity(ctn)
        else: tru = TruncationChecker.analyze(fil_pth, ctn)
        if tru["status"] in ("truncated", "corrupt"):
            data.update({
                "status": tru["status"],
                "complexity": 0,
                "god_assignment": "Anúbis",
                "truncation_reason": tru["reason"],
                "mpot_4_violations": 0,
                "debt_tags": []
            })
            if source and ctn: dat["source_minified"] = ctn if SOURCE_CHAR_LIMIT == 0 else ctn[:SOURCE_CHAR_LIMIT]
            return dat            
        pyt = file_path.endswith('.py')
        htm = file_path.endswith('.html')
        css = file_path.endswith('.css')
        js = file_path.endswith(('.js', '.jsx', '.ts', '.tsx'))
        tom = file_path.endswith('.toml')
        md = file_path.endswith('.md')
        asm = file_path.endswith(('.s', '.asm'))
        jso = file_path.endswith('.json')
        txt = file_path.endswith('.txt')
        lua = file_path.endswith('.lua')
        if pyt:
            sem = SemanticAnalyzer(ctn, no_docstrings=no_docstrings)
            data.update(sem.get_summary())
            vis = ChiefInsightVisitor(no_docstrings=no_docstrings)
            if sem.tree: visitor.visit(sem.tree)
            all = visitor.stats["imports"]["stdlib"] + visitor.stats["imports"]["external"]
            dat["god_assignment"]    = NexusThothMapper.identify(pth0, all)
            dat["mpot_4_violations"] = visitor.stats["mpot_4_violations"]
            dat["debt_tags"]         = find_debt_tags(ctn)
            bac = _get_safe_backups(fil_pth)
            if bac: dat["archaeology_layers"] = _perform_triple_diff(ctn, bac)
        elif lua:
            sem8 = LuaSemanticAnalyzer(ctn)
            data.update(sem_lua.get_summary())
            dat["god_assignment"] = NexusThothMapper.identify(pth0, sem_lua.imports)
            dat["mpot_4_violations"] = 0
            dat["debt_tags"] = find_debt_tags(ctn)
        elif htm:
            sem7 = HTMLSemanticAnalyzer(ctn)
            data.update(sem_html.get_summary())
            dat["god_assignment"] = NexusThothMapper.identify(pth0, [])
            dat["mpot_4_violations"] = 0 
            dat["debt_tags"]         = find_debt_tags(ctn)
        elif css:
            sem6 = CSSSemanticAnalyzer(ctn)
            data.update(sem_css.get_summary())
            dat["god_assignment"] = NexusThothMapper.identify(pth0, [])
            dat["mpot_4_violations"] = 0 
            dat["debt_tags"]         = find_debt_tags(ctn) 
        elif js:
            sem5 = JSSemanticAnalyzer(ctn)
            data.update(sem_js.get_summary())
            dat["god_assignment"] = NexusThothMapper.identify(pth0, sem_js.imports)
            dat["mpot_4_violations"] = 0 
            dat["debt_tags"]         = find_debt_tags(ctn)
        elif tom:
            sem4 = TOMLSemanticAnalyzer(ctn)
            data.update(sem_toml.get_summary())
            dat["god_assignment"] = "Hades"
            dat["mpot_4_violations"] = 0
            dat["debt_tags"] = []
        elif md:
            sem3 = MDSemanticAnalyzer(ctn)
            data.update(sem_md.get_summary())
            dat["god_assignment"] = "Dionísio"
            dat["mpot_4_violations"] = 0
            dat["debt_tags"] = []
        elif asm:
            sem2 = AssemblySemanticAnalyzer(ctn)
            data.update(sem_asm.get_summary())
            dat["god_assignment"] = "Vulcan"
            dat["mpot_4_violations"] = 0
            dat["debt_tags"] = find_debt_tags(ctn)
        elif jso:
            sem1 = JSONSemanticAnalyzer(ctn)
            data.update(sem_json.get_summary())
            dat["god_assignment"] = "Hades"
            dat["mpot_4_violations"] = 0
            dat["debt_tags"] = []
        elif txt:
            sem0 = TXTSemanticAnalyzer(ctn)
            data.update(sem_txt.get_summary())
            dat["god_assignment"] = "Dionísio"
            dat["mpot_4_violations"] = 0
            dat["debt_tags"] = find_debt_tags(ctn)
        else: 
            sem = CSemanticAnalyzer(ctn, no_docstrings=no_docstrings)
            data.update(sem_c.get_summary())
            dat["god_assignment"] = NexusThothMapper.identify(pth0, sem_c.includes)
            dat["mpot_4_violations"] = 0
            dat["debt_tags"] = find_debt_tags(ctn)
        if source:
            src = ctn
            if no_docstrings:
                if pyt:
                    from doxoade.commands.intelligence_systems.intelligence_utils import strip_py_docstrings
                    src = strip_py_docstrings(src)
                elif file_path.endswith(('.c', '.cpp', '.h', '.hpp')): src = re.sub(r'/\*\*[\s\S]*?\*/', '', src)
                elif file_path.endswith('.lua'): src = re.sub(r'--\[\[[\s\S]*?\]\]', '', src)
            if SOURCE_CHAR_LIMIT > 0:
                dat["source_minified"] = src[:SOURCE_CHAR_LIMIT]
                if len(src) > SOURCE_CHAR_LIMIT: dat["source_truncated_at"] = SOURCE_CHAR_LIMIT
            else: dat["source_minified"] = src
    except Exception as e: dat["error"] = str(e)
    if source and "source_minified" not in dat:
        ctn = locals().get('content')
        if ctn: dat["source_minified"] = ctn
        else:
            try:
                with open(fil_pth, 'r', encoding='utf-8', errors='ignore') as _fb: var = _fb.read()
                if var: dat["source_minified"] = var
            except Exception: pass
    return dat
def _get_safe_backups(fil_pth, count=3):
    can = []
    pot = [fil_pth + ".bak"]
    npp = os.path.join(os.path.dirname(fil_pth), 'nppBackup')
    if os.path.exists(npp):
        bas = os.path.basename(fil_pth)
        potentials.extend([os.path.join(npp, f) for f in os.listdir(npp) if f.startswith(bas)])
    for p in pot:
        if os.path.exists(p):
            mti = datetime.fromtimestamp(os.path.getmtime(p))
            if mti < CRITICAL_THRESHOLD: candidates.append((mti, p))
    candidates.sort(key=lambda x: x[0], reverse=True)
    return [c[1] for c in can[:count]]
def _perform_triple_diff(current_code, backup_list):
    rpt =[]
    try:
        cur0 = ast.parse(current_code)
        cur = {n.name: ast.unparse(n) for n in ast.walk(cur0) if isinstance(n, ast.FunctionDef)}
        for i, b_path in enumerate(backup_list):
            lay = _analyze_layer(i + 1, b_path, cur)
            if lay: diff_report.append(lay)
    except (SyntaxError, IndentationError): pass 
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context="intelligence_engine._perform_triple_diff", silent=True)
    return rpt
def _analyze_layer(level, b_path, cur):
    try:
        with open(b_path, 'r', encoding='utf-8', errors='ignore') as f: b1 = f.read()
        b0 = ast.parse(b1)
        b = {n.name: ast.unparse(n) for n in ast.walk(b0) if isinstance(n, ast.FunctionDef)}
        mti = os.path.getmtime(b_path)
        rpt = {
            "layer": level,
            "date": datetime.fromtimestamp(mti).isoformat(),
            "lost_logic":[]
        }
        for nam, cod in b_funcs.items():
            if nam not in cur and not name.startswith('_'): rpt["lost_logic"].append({"function": nam, "raw_code": cod})
        return rpt if rpt["lost_logic"] else None
    except (SyntaxError, IndentationError):
        return None
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context="intelligence_engine._analyze_layer", silent=True)
        return None
```

### ⚡ [Anúbis] `doxoade/commands/intelligence_systems/intelligence_js.py`
- **Complexity:** 0 | **Status:** stable
- **Functions:** __init__, _parse, get_summary

```python
import re
class JSSemanticAnalyzer:
    def __init__(self, ctn: str):
        self.content = ctn
        self.lines_of_code = 0
        self.functions_count = 0
        self.async_functions = 0
        self.api_calls = 0
        self.dom_manipulations = 0
        self.complexity = 0
        self.imports = []
        self._parse()
    def _parse(self):
        try:
            self.lines_of_code = len(self.content.splitlines())
            ctn = re.sub('/\\*.*?\\*/', '', self.content, flags=re.DOTALL)
            ctn = re.sub('//.*', '', ctn)
            fun = len(re.findall('\\bfunction\\b', ctn))
            arr = len(re.findall('=>', ctn))
            self.functions_count = fun + arr
            self.async_functions = len(re.findall('\\b(async|await|Promise)\\b', ctn))
            self.api_calls = len(re.findall('\\b(fetch|axios|XMLHttpRequest)\\b', ctn))
            mtd = '\\b(getElementById|querySelector|querySelectorAll|addEventListener|createElement|appendChild)\\b'
            self.dom_manipulations = len(re.findall(mtd, ctn))
            flo = len(re.findall('\\b(if|for|while|switch|catch)\\b', ctn))
            imp = re.findall('import\\s+.*?\\s+from\\s+[\\\'"](.*?)[\\\'"]', ctn)
            req = re.findall('require\\([\\\'"](.*?)[\\\'"]\\)', ctn)
            self.imports = list(set(imp + req))
            self.complexity = flo + self.async_functions + self.functions_count // 2
        except Exception as e:
            from doxoade.tools.error_info import handle_error
            handle_error(e, context='JSSemanticAnalyzer._parse', silent=True)
    def get_summary(self): return {'lines': self.lines_of_code, 'complexity': self.complexity, 'js_stats': {'total_functions': self.functions_count, 'async_functions': self.async_functions, 'api_calls': self.api_calls, 'dom_manipulations': self.dom_manipulations, 'dependencies_count': len(self.imports)}}
```

### ⚡ [Anúbis] `doxoade/commands/intelligence_systems/intelligence_lua.py`
- **Complexity:** 1 | **Status:** stable
- **Functions:** __init__, _parse, get_summary

```python
# -*- coding: utf-8 -*-
import re
class LuaSemanticAnalyzer:
    def __init__(self, ctn: str):
        self.content = ctn
        self.lines_of_code = 0
        self.functions_count = 0
        self.local_functions = 0
        self.requires_count = 0
        self.metatable_ops = 0
        self.complexity = 0
        self.imports = []
        self.function_names = []
        self._parse()
    def _parse(self):
        try:
            self.lines_of_code = len(self.content.splitlines())
            ctn = re.sub(r'--\[\[.*?\]\]', '', self.content, flags=re.DOTALL)
            ctn = re.sub(r'--.*', '', ctn)
            pat = [
                r'\b(?:local\s+)?function\s+([\w\.\:]+)\s*\(',
                r'\b([\w\.\:]+)\s*=\s*function\s*\('
            ]
            nam = []
            for pat in pat: names.extend(re.findall(pat, ctn))
            self.function_names = sorted(list(set(nam)))
            self.functions_count = len(nam) or len(re.findall(r'\bfunction\b', ctn))
            self.local_functions = len(re.findall(r'\blocal\s+function\b', ctn))
            req = re.findall(r'\brequire\s*\(?\s*[\'"]([^\'"]+)[\'"]\s*\)?', ctn)
            self.imports = list(set(req))
            self.requires_count = len(self.imports)
            self.metatable_ops = len(re.findall(r'\b(setmetatable|getmetatable)\b', ctn))
            flo = len(re.findall(r'\b(if|elseif|for|while|repeat)\b', ctn))
            self.complexity = flo + (self.functions_count // 2) + self.metatable_ops
        except Exception as e:
            try:
                from doxoade.tools.error_info import handle_error
                handle_error(e, context='LuaSemanticAnalyzer._parse', silent=True)
            except Exception: pass
    def get_summary(self):
        return {
            'lines': self.lines_of_code,
            'complexity': self.complexity,
            'functions': self.function_names,
            'lua_stats': {
                'total_functions': self.functions_count,
                'local_functions': self.local_functions,
                'metatable_operations': self.metatable_ops,
                'dependencies_count': self.requires_count
            }
        }
```

### ⚡ [Poseidon] `doxoade/commands/intelligence_systems/intelligence_lua_truncation.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** _clean_lua, _has_unclosed_long_bracket, analyze_lua_integrity

```python
# -*- coding: utf-8 -*-
import re
_LUA_TOKEN_CLEANER = re.compile(
    r"--\[(=*)\[.*?\]\1\]|"       
    r"--[^\r\n]*|"                
    r"\[(=*)\[.*?\]\2\]|"         
    r'"(?:\\.|[^"\\])*"|'         
    r"'(?:\\.|[^'\\])*'",         
    re.DOTALL,
)
def _clean_lua(source: str) -> str: return _LUA_TOKEN_CLEANER.sub(" ", source)
def _has_unclosed_long_bracket(source: str) -> bool:
    opens  = re.findall(r"--?\[(=*)\[", source)   
    closes = re.findall(r"\](=*)\]", source)      
    open_levels  = [len(o) for o in opens]
    close_levels = [len(c) for c in closes]
    stack = []
    for lvl in open_levels: stack.append(lvl)
    for lvl in close_levels:
        if stack and stack[-1] == lvl: stack.pop()
    return len(stack) > 0
def analyze_lua_integrity(content: str) -> dict:
    if not content.strip(): return {"status": "truncated", "reason": "Arquivo Lua vazio"}
    if _has_unclosed_long_bracket(content): return {"status": "truncated", "reason": "Long string/comentário [[ ]] não fechado"}
    clean = _clean_lua(content)
    func_count   = len(re.findall(r"\bfunction\b", clean))
    then_count   = len(re.findall(r"\bthen\b", clean))
    elseif_count = len(re.findall(r"\belseif\b", clean))
    do_count     = len(re.findall(r"\bdo\b", clean))
    repeat_count = len(re.findall(r"\brepeat\b", clean))
    end_count    = len(re.findall(r"\bend\b", clean))
    until_count  = len(re.findall(r"\buntil\b", clean))
    opened = func_count + max(0, then_count - elseif_count) + do_count + repeat_count
    closed = end_count + until_count
    if opened > closed:
        return {
            "status": "truncated",
            "reason": f"Blocos abertos sem fechar: {opened} abertos vs {closed} fechados"
        }
    if closed > opened + 1:  
        return {
            "status": "corrupt",
            "reason": f"'end/until' órfãos: {closed} fechadores vs {opened} abridores"
        }
    last_line = ""
    for line in reversed(content.splitlines()):
        if line.strip():
            last_line = line.strip()
            break
    if last_line and last_line[-1] in ",=(+-*/%^
        return {"status": "truncated", "reason": f"Terminação abrupta: '{last_line[-30:]}'"}
    return {"status": "stable", "reason": "Lexer Lua: blocos balanceados"}
```

### ⚡ [Poseidon] `doxoade/commands/intelligence_systems/intelligence_truncation.py`
- **Complexity:** 15 | **Status:** stable
- **Functions:** verify_dossier_integrity, check_python, check_lua, check_c_cpp, analyze

```python
# -*- coding: utf-8 -*-
import os
import re
import ast
import json
class TruncationChecker:
    @staticmethod
    def check_python(cod: str) -> dict:
        try:
            ast.parse(cod)
            return {"status": "intact", "reason": None}
        except SyntaxError as e:
            msg = str(e).lower()
            if "unexpected eof" in msg or "unmatched" in msg or "was never closed" in msg: return {"status": "truncated", "reason": f"SyntaxError: {e.msg} at L{e.lineno}"}
            return {"status": "corrupt", "reason": f"SyntaxError: {e.msg} at L{e.lineno}"}
    @staticmethod
    def check_lua(cod: str) -> dict:
        cle = re.sub(r'--\[\[.*?\]\]', '', cod, flags=re.DOTALL)
        cle = re.sub(r'--.*', '', cle)
        ope = len(re.findall(r'\b(function|if|for|while)\b', cle))
        end = len(re.findall(r'\bend\b', cle))
        if ope > end: return {"status": "truncated", "reason": f"Missing {openers - ends} 'end' statement(s)"}
        return {"status": "intact", "reason": None}
    @staticmethod
    def check_c_cpp(cod: str) -> dict:
        cle = re.sub(r'/\*.*?\*/', '', cod, flags=re.DOTALL)
        cle = re.sub(r'//.*', '', cle)
        ope0 = clean.count('{')
        clo0 = clean.count('}')
        if ope0 > clo0:
            return {"status": "truncated", "reason": f"Missing {opens - closes} closing brace(s) '}}'"}
        return {"status": "intact", "reason": None}
    @classmethod
    def analyze(cls, fil_pth: str, cod: str) -> dict:
        ext = file_path.lower()
        if ext.endswith('.py'): return cls.check_python(cod)
        elif ext.endswith('.lua'): return cls.check_lua(cod)
        elif ext.endswith(('.c', '.cpp', '.h', '.hpp')): return cls.check_c_cpp(cod)
        sta = []
        map = {')': '(', ']': '[', '}': '{'}
        for char in cod:
            if char in "([{": stack.append(char)
            elif char in ")]}":
                if not sta or sta[-1] != map[char]: return {"status": "corrupt", "reason": f"Unmatched '{char}'"}
                stack.pop()
        if sta: return {"status": "truncated", "reason": f"Unclosed {len(stack)} bracket(s)"}
        return {"status": "intact", "reason": None}
def verify_dossier_integrity(output_path: str) -> tuple[bool, str]:
    if not os.path.exists(output_path): return False, "Arquivo de saída não encontrado."
    with open(output_path, 'r', encoding='utf-8') as f: ctn = f.read()
    if output_path.endswith('.xml'):
        if not content.strip().endswith('</doxoade_nexus_report>'): return False, "XML TRUNCADO: Falta a tag de fechamento </doxoade_nexus_report>."
    elif output_path.endswith('.json'):
        try: json.loads(ctn)
        except json.JSONDecodeError as e: return False, f"JSON TRUNCADO/CORROMPIDO: {e}"
    return True, "Integridade validada (Ma'at)."
```

### ⚡ [Hades] `doxoade/commands/intelligence_systems/intelligence_utils.py`
- **Complexity:** 149 | **Status:** stable
- **Functions:** compact_python_imports, inline_single_statement_blocks, strip_py_docstrings, clean_visual_noise, minify_code, get_ignore_spec, minify_dict_keys, apply_variable_renaming, analyze_document, find_debt_tags, _print_forensic, get_god_glossary, get_indent, has_balanced_delimiters, __init__, _collect_globals, _infer_type, _generate_short_name, _generate_semantic_name, _own_scope, visit_FunctionDef, get_report, save_string, save_attr, __init__, _detect_io_calls, _analyze_func, visit_FunctionDef, visit_AsyncFunctionDef, visit_ClassDef, visit_Import, visit_ImportFrom, _sort_import, __init__, get_map, _infer_role, get_summary, get_docstrings, identify, __init__, _parse, get_summary, get_docstrings, __init__, handle_starttag, __init__, _parse, get_summary, __init__, _parse, get_summary, __init__, _parse, get_summary, __init__, _parse, get_summary, __init__, _parse, get_summary, __init__, _parse, get_summary
- **⚠️ Technical Debt:** 0 tags, 3 ProDeNov violations

````python
# -*- coding: utf-8 -*-
import os, ast, re, sys, json
from typing import List, Dict, Any
from html.parser import HTMLParser
VALID_EXTS = (
    '.py', '.c', '.cpp', '.h', '.hpp',
    '.html', '.css', '.js', '.jsx', '.ts', '.tsx',
    '.pyd', '.so', '.toml', '.md', '.s', '.asm',
    '.json', '.txt', '.lua',
)
_PRESERVED_NAMES = {
    'i', 'j', 'k', 'x', 'y', 'z', '_',
    'self', 'cls', 'args', 'kwargs', 'ctx',
    '__all__', '__name__', '__file__', '__doc__', '__init__',
    'os', 'sys', 'ast', 'json', 're', 'time', 'pathlib', 'click', 'rich',
    'Path', 'Console', 'NodeVisitor', 'FunctionDef', 'ClassDef',
    'VALID_EXTS', 'IO_KEYWORDS', 'IO_MODULES', 'CORE_ROOT',
    'cleared_count',  
}
IO_KEYWORDS = {
    'open', 'read', 'write', 'load', 'dump', 'print', 'input', 'get', 'post','request'
}
IO_MODULES = {
    'os', 'sys', 'pathlib', 'shutil', 'subprocess', 'socket', 'requests', 'json', 'toml'
}
def compact_python_imports(code: str) -> str:
    lines = code.splitlines()
    if not lines: return code
    new_lines = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()
        if (stripped.startswith("import ") and 
            not stripped.startswith("import (") and 
            "
            ";" not in line):
            indent = line[:len(line) - len(stripped)]
            collected_imports = [stripped[len("import "):].strip()]
            j = i + 1
            while j < n:
                next_line = lines[j]
                next_stripped = next_line.strip()
                next_indent = next_line[:len(next_line) - len(next_stripped)]
                if (next_indent == indent and
                    next_stripped.startswith("import ") and
                    not next_stripped.startswith("import (") and
                    "
                    ";" not in next_line):
                    collected_imports.append(next_stripped[len("import "):].strip())
                    j += 1
                else: break
            if len(collected_imports) > 1:
                joined_items = ", ".join(collected_imports)
                new_lines.append(f"{indent}import {joined_items}")
                i = j
                continue
        elif (stripped.startswith("from ") and 
              " import " in stripped and 
              not stripped.endswith("(") and 
              "
              ";" not in line):
            indent = line[:len(line) - len(stripped)]
            match = re.match(r"^from\s+([\w\.]+)\s+import\s+(.+)$", stripped)
            if match:
                mod_name = match.group(1)
                first_items = match.group(2).strip()
                collected_from_items = [first_items]
                j = i + 1
                while j < n:
                    next_line = lines[j]
                    next_stripped = next_line.strip()
                    next_indent = next_line[:len(next_line) - len(next_stripped)]
                    if (next_indent == indent and
                        next_stripped.startswith(f"from {mod_name} import ") and
                        not next_stripped.endswith("(") and
                        "
                        ";" not in next_line):
                        next_match = re.match(rf"^from\s+{re.escape(mod_name)}\s+import\s+(.+)$", next_stripped)
                        if next_match:
                            collected_from_items.append(next_match.group(1).strip())
                            j += 1
                            continue
                    break
                if len(collected_from_items) > 1:
                    joined_from = ", ".join(collected_from_items)
                    new_lines.append(f"{indent}from {mod_name} import {joined_from}")
                    i = j
                    continue
        new_lines.append(line)
        i += 1
    return "\n".join(new_lines)
def inline_single_statement_blocks(code: str) -> str:
    lines = code.splitlines()
    if len(lines) < 2: return code
    def get_indent(line: str) -> int: return len(line) - len(line.lstrip())
    def has_balanced_delimiters(line: str) -> bool:
        parens = line.count('(') - line.count(')')
        brackets = line.count('[') - line.count(']')
        braces = line.count('{') - line.count('}')
        single_quotes = line.count("'") % 2
        double_quotes = line.count('"') % 2
        return parens == 0 and brackets == 0 and braces == 0 and single_quotes == 0 and double_quotes == 0
    BLOCK_KEYWORDS = (
        'if ', 'elif ', 'else:', 'while ', 'for ', 'with ',
        'try:', 'except', 'finally:', 'def ', 'class '
    )
    COMPOUND_START = (
        'if ', 'elif ', 'else:', 'while ', 'for ', 'with ',
        'try:', 'except', 'finally:', 'def ', 'class ', '@'
    )
    new_lines = []
    i = 0
    n = len(lines)
    while i < n:
        curr = lines[i]
        stripped_curr = curr.strip()
        is_block_header = (
            stripped_curr.endswith(':') and
            any(stripped_curr.startswith(kw) for kw in BLOCK_KEYWORDS) and
            '
        )
        if is_block_header and i + 1 < n:
            next_idx = i + 1
            while next_idx < n and not lines[next_idx].strip(): next_idx += 1
            if next_idx < n:
                nxt = lines[next_idx]
                stripped_nxt = nxt.strip()
                indent_curr = get_indent(curr)
                indent_nxt = get_indent(nxt)
                if indent_nxt > indent_curr:
                    is_simple_stmt = (
                        not stripped_nxt.endswith(':') and
                        not any(stripped_nxt.startswith(kw) for kw in COMPOUND_START) and
                        has_balanced_delimiters(stripped_nxt)
                    )
                    if is_simple_stmt:
                        after_idx = next_idx + 1
                        while after_idx < n and not lines[after_idx].strip(): after_idx += 1
                        is_single_body = (
                            after_idx >= n or
                            get_indent(lines[after_idx]) <= indent_curr
                        )
                        if is_single_body:
                            inlined = f"{curr} {stripped_nxt}"
                            new_lines.append(inlined)
                            i = next_idx + 1
                            continue
        new_lines.append(curr)
        i += 1
    return '\n'.join(new_lines)
def strip_py_docstrings(text: str) -> str:
    if not text: return text
    try:
        tree = ast.parse(text)
        lines = text.splitlines()
        spans_to_remove = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
                if not node.body: continue
                first = node.body[0]
                if isinstance(first, ast.Expr):
                    val = getattr(first, 'value', None)
                    is_str = False
                    if isinstance(val, ast.Constant) and isinstance(val.value, str): is_str = True
                    elif isinstance(val, ast.Str): is_str = True
                    if is_str:
                        start = getattr(first, 'lineno', None)
                        end = getattr(first, 'end_lineno', start)
                        if start is not None and end is not None:
                            needs_pass = len(node.body) == 1 and not isinstance(node, ast.Module)
                            indent = lines[start - 1][:len(lines[start - 1]) - len(lines[start - 1].lstrip())]
                            spans_to_remove.append((start - 1, end, needs_pass, indent))
        if spans_to_remove:
            spans_to_remove.sort(key=lambda x: x[0], reverse=True)
            for start, end, needs_pass, indent in spans_to_remove:
                if needs_pass: lines[start:end] = [f"{indent}pass"]
                else: del lines[start:end]
            text = '\n'.join(lines)
    except Exception: pass  
    pattern = r'(?m)^[ \t]*([ruRU]?("""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'))[ \t]*\n?'
    text = re.sub(pattern, '', text)
    return text
def clean_visual_noise(code: str) -> str:
    if not code: return code
    lines = code.splitlines()
    cleaned = []
    blank_count = 0
    for line in lines:
        stripped = line.strip()
        if stripped in ('
            continue
        if re.match(r'^[=\-\*
            continue
        if not stripped:
            blank_count += 1
            if blank_count <= 1: cleaned.append("")
            continue
        blank_count = 0
        cleaned.append(line) 
    return "\n".join(cleaned)
def minify_code(code: str, filename: str, no_comments: bool, no_spaces: bool, 
                no_docstrings: bool = False, compact_blocks: bool = False, 
                compact_imports: bool = False, clean_noise: bool = False) -> str:
    import re
    if no_docstrings:
        if filename.endswith('.py'): code = strip_py_docstrings(code)
        elif filename.endswith(('.c', '.cpp', '.h', '.hpp')): code = re.sub(r'/\*\*[\s\S]*?\*/', '', code)
        elif filename.endswith('.lua'): code = re.sub(r'--\[\[[\s\S]*?\]\]', '', code)
    if compact_imports and filename.endswith('.py'): code = compact_python_imports(code)
    if compact_blocks and filename.endswith('.py'): code = inline_single_statement_blocks(code)
    if clean_noise: code = clean_visual_noise(code)
    lines = code.splitlines()
    if not lines:  return code
    if lines and lines[0].startswith(("
        header = [lines[0]]
        body = lines[1:]
    else:
        header = []
        body = lines
    if no_comments:
        if filename.endswith('.py'): body = [re.sub(r'
        elif filename.endswith('.lua'):
            temp_body = '\n'.join(body)
            temp_body = re.sub(r'--\[(=*)\[.*?\]\1\]', '', temp_body, flags=re.DOTALL)
            temp_body = re.sub(r'--.*$', '', temp_body, flags=re.MULTILINE)
            body = temp_body.splitlines()
        elif filename.endswith(('.c', '.cpp', '.h', '.hpp', '.js', '.ts', '.jsx', '.tsx')):
            body = [re.sub(r'//.*$', '', line) for line in body]
            temp_body = '\n'.join(body)
            temp_body = re.sub(r'/\*.*?\*/', '', temp_body, flags=re.DOTALL)
            body = temp_body.splitlines()
        elif filename.endswith(('.html', '.css')):
            temp_body = '\n'.join(body)
            temp_body = re.sub(r'<!--.*?-->', '', temp_body, flags=re.DOTALL)
            temp_body = re.sub(r'/\*.*?\*/', '', temp_body, flags=re.DOTALL)
            body = temp_body.splitlines()
        elif filename.endswith('.s'): body = [re.sub(r';.*$', '', line) for line in body]
    if no_spaces: body = [l for l in body if l.strip()]
    else: body = [l.rstrip() for l in body]
    result = '\n'.join(header + body)
    if code and not result.strip(): return code
    return result
def get_ignore_spec(root: str, extra_patterns: list = None):
    import toml
    import pathspec
    patterns = [
        '.git/', '__pycache__/', 'venv/', '.venv/',
        '*.pyc', '.vscode/', '.idea/', 'dist/', 'build/',
        '*.bak', 'recovery_zone/', 'chief_dossier.json',
        'node_modules/', 'doxoade.egg-info/'
    ]
    intel_path = os.path.join(root, "intelligence.toml")
    if os.path.exists(intel_path):
        try:
            config = toml.load(intel_path)
            intel_patterns = config.get("ignore", [])
            if intel_patterns: patterns.extend(intel_patterns)
        except Exception as e: _print_forensic("load_intelligence_toml", e)
    pyproject_path = os.path.join(root, "pyproject.toml")
    if os.path.exists(pyproject_path):
        try:
            import tomllib
            with open(pyproject_path, "rb") as f: data = tomllib.load(f)
        except ImportError:
            try: data = toml.load(pyproject_path)
            except Exception: data = {}
        except Exception: data = {}
        if data:
            pyproject_patterns = (
                (data.get("tool", {}) or {})
                .get("doxoade", {})
                .get("ignore", [])
            )
            if pyproject_patterns: patterns.extend(pyproject_patterns)
    if extra_patterns: patterns.extend(extra_patterns)
    return pathspec.PathSpec.from_lines('gitwildmatch', patterns)
class VariableOptimizer(ast.NodeVisitor):
    _PRESERVED_NAMES = {
        'i', 'j', 'k', 'x', 'y', 'z', '_',
        'self', 'cls', 'args', 'kwargs', 'ctx',
        '__all__', '__name__', '__file__', '__doc__', '__init__',
        'os', 'sys', 'ast', 'json', 're', 'time', 'pathlib', 'click', 'rich',
        'Path', 'Console', 'NodeVisitor', 'FunctionDef', 'ClassDef',
        'VALID_EXTS', 'IO_KEYWORDS', 'IO_MODULES', 'CORE_ROOT',
    }
    TYPE_PREFIX = {
        'str': 's', 'int': 'n', 'float': 'n', 'list': 'lst',
        'dict': 'd', 'bool': 'b', 'function': 'fn', 'None': 'v',
    }
    KEY_MINIFY_MAP = {
        'file': 'f', 'function': 'fn', 'line': 'ln', 'original': 'orig',
        'suggested': 'sug', 'type': 't', 'candidates': 'cands', 'total': 'tot',
        'error': 'err', 'source': 'src', 'path': 'p', 'name': 'n', 'value': 'v',
        'key': 'k', 'data': 'd', 'result': 'res', 'status': 'st', 'complexity': 'cmp',
        'god_assignment': 'god', 'debt_tags': 'debt', 'mpot_violations': 'mpot',
        'prodenov_violations': 'pdv', 'graph_neighbors': 'gn', 'source_minified': 'src_min',
    }
    SEMANTIC_ABBREVIATIONS = {
        'user': 'usr', 'config': 'cfg', 'index': 'idx', 'result': 'res',
        'data': 'dat', 'file': 'fil', 'path': 'pth', 'name': 'nam',
        'value': 'val', 'count': 'cnt', 'temp': 'tmp', 'message': 'msg',
        'error': 'err', 'response': 'rsp', 'request': 'req', 'source': 'src',
        'target': 'tgt', 'output': 'out', 'input': 'inp', 'buffer': 'buf',
        'content': 'ctn', 'context': 'ctx', 'current': 'cur', 'previous': 'prv',
        'total': 'tot', 'average': 'avg', 'length': 'len', 'position': 'pos',
        'location': 'loc', 'address': 'adr', 'number': 'num', 'status': 'sta',
        'array': 'arr', 'list': 'lst', 'dictionary': 'dic', 'object': 'obj',
        'function': 'fnc', 'method': 'mtd', 'class': 'cls', 'variable': 'var',
        'constant': 'cst', 'parameter': 'par', 'argument': 'arg', 'property': 'prp',
        'attribute': 'att', 'element': 'elm', 'item': 'itm', 'entry': 'ent',
        'record': 'rec', 'document': 'doc', 'report': 'rpt', 'summary': 'sum',
        'module': 'mod', 'command': 'cmd', 'option': 'opt', 'flag': 'flg',
        'token': 'tok', 'mapping': 'map', 'pattern': 'pat', 'spec': 'spc',
    }
    _TYPE_PATTERN_ABBREVS = {'dat', 'dic', 'lst', 'arr', 'obj', 'var', 'str', 'num', 'bol'}
    def __init__(self, source_code: str, filename: str, toml_preserves: list = None, semantic: bool = False):
        self.source = source_code
        self.filename = filename
        self.candidates = []
        self.global_vars = set()
        self.semantic = semantic  
        self.preserved = set(self._PRESERVED_NAMES)
        if toml_preserves: self.preserved.update(toml_preserves)
        try:
            self.tree = ast.parse(source_code)
            self._collect_globals()
            self.visit(self.tree)
        except SyntaxError: self.tree = None
    def _collect_globals(self):
        if not self.tree: return
        for node in ast.iter_child_nodes(self.tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    for n in ast.walk(t):
                        if isinstance(n, ast.Name): self.global_vars.add(n.id)
            elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
                if isinstance(node.target, ast.Name): self.global_vars.add(node.target.id)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                for a in node.names: self.global_vars.add(a.asname or a.name.split('.')[0])
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): self.global_vars.add(node.name)
        for node in ast.walk(self.tree):
            if isinstance(node, (ast.Global, ast.Nonlocal)):
                for name in node.names: self.global_vars.add(name)
    def _infer_type(self, node) -> str:
        if isinstance(node, ast.Constant):
            v = node.value
            if isinstance(v, bool): return 'bool'
            if isinstance(v, str): return 'str'
            if isinstance(v, int): return 'int'
            if isinstance(v, float): return 'float'
        if isinstance(node, ast.List): return 'list'
        if isinstance(node, ast.Dict): return 'dict'
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in ('str', 'int', 'float', 'list', 'dict', 'bool'): return node.func.id
        return 'None'
    def _generate_short_name(self, var_name: str, var_type: str, counter: dict) -> str:
        prefix = self.TYPE_PREFIX.get(var_type, 'v')
        idx = counter.get(prefix, 0)
        counter[prefix] = idx + 1
        return f"{prefix}{idx}"
    def _generate_semantic_name(self, var_name: str, var_type: str, used_names: set) -> str:
        lower_name = var_name.lower()
        matches = []
        for pattern, abbrev in self.SEMANTIC_ABBREVIATIONS.items():
            pos = lower_name.find(pattern)
            if pos >= 0: matches.append((pos, abbrev))
        if matches:
            matches.sort(key=lambda x: x[0])
            seen = set()
            ordered = []
            for _, abbrev in matches:
                if abbrev not in seen:
                    seen.add(abbrev)
                    ordered.append(abbrev)
            if len(ordered) > 1:
                non_type = [a for a in ordered if a not in self._TYPE_PATTERN_ABBREVS]
                if non_type: ordered = non_type
            base = '_'.join(ordered)
        else:
            clean = re.sub(r'^(get_|set_|is_|has_|to_|from_)', '', lower_name)
            parts = re.split(r'[_\-]', clean)
            base = parts[0][:3] if parts and parts[0] else 'var'
            if not base.isidentifier(): base = 'var'
        candidate = base
        if candidate in used_names:
            for i in range(100):
                alt = f"{base}{i}"
                if alt not in used_names:
                    candidate = alt
                    break
        return candidate
    def _own_scope(self, node):
        stack = list(node.body)
        while stack:
            cur = stack.pop()
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)): continue
            yield cur
            stack.extend(ast.iter_child_nodes(cur))
    def visit_FunctionDef(self, node):
        a = node.args
        params = {x.arg for x in a.args + a.kwonlyargs + a.posonlyargs}
        if a.vararg: params.add(a.vararg.arg)
        if a.kwarg: params.add(a.kwarg.arg)
        counter, seen = {}, {}
        for child in self._own_scope(node):
            if not isinstance(child, ast.Assign): continue
            for target in child.targets:
                if not isinstance(target, ast.Name): continue
                name = target.id
                if (name in self.preserved or name in params or 
                    name in self.global_vars or name in seen):
                    continue
                vtype = self._infer_type(child.value)
                if self.semantic:
                    used = set(seen.values()) | self.global_vars | self.preserved
                    short = self._generate_semantic_name(name, vtype, used)
                else: short = self._generate_short_name(name, vtype, counter)
                seen[name] = short
                if len(short) >= len(name): continue
                seen[name] = short
                self.candidates.append({
                    'file': self.filename, 'function': node.name,
                    'line': child.lineno, 'original': name,
                    'suggested': short, 'type': vtype,
                })
        self.generic_visit(node)
    visit_AsyncFunctionDef = visit_FunctionDef
    def get_report(self) -> dict:
        return {
            'file': self.filename,
            'candidates': self.candidates,
            'total': len(self.candidates),
        }
def minify_dict_keys(obj, key_map: dict, active: bool = True):
    if not active: return obj
    if isinstance(obj, dict): return {key_map.get(k, k): minify_dict_keys(v, key_map, active) for k, v in obj.items()}
    elif isinstance(obj, list): return [minify_dict_keys(item, key_map, active) for item in obj]
    return obj
def apply_variable_renaming(source_code: str, mapping: dict) -> str:
    if not mapping: return source_code
    protected = []
    def save_string(m):
        protected.append(m.group(0))
        return f"__STR_{len(protected)-1}__"
    str_pattern = re.compile(
        r'(?i)(?:[frb]?"""[\s\S]*?"""|[frb]?\'\'\'[\s\S]*?\'\'\'|'
        r'[frb]?"(?:\\.|[^"\\])*"|[frb]?\'(?:\\.|[^\'\\])*\')'
    )
    code = str_pattern.sub(save_string, source_code)
    def save_attr(m):
        protected.append(m.group(0))
        return f"__ATTR_{len(protected)-1}__"
    attr_pattern = re.compile(r'\.([a-zA-Z_]\w*)')
    code = attr_pattern.sub(save_attr, code)
    sorted_items = sorted(mapping.items(), key=lambda x: len(x[0]), reverse=True)
    for original, suggested in sorted_items:
        pattern = r'\b' + re.escape(original) + r'\b'
        code = re.sub(pattern, suggested, code)
    for i in range(len(protected) - 1, -1, -1):
        p = protected[i]
        code = code.replace(f"__STR_{i}__", p).replace(f"__ATTR_{i}__", p)
    return code
class ChiefInsightVisitor(ast.NodeVisitor):
    def __init__(self, no_docstrings: bool = False):
        self.no_docstrings = no_docstrings
        self.stats = {
            "classes":      [], "functions": [], 
            "imports":      {"stdlib": [], "external": []},
            "complexities": [], "mpot_4_violations": 0, "docstrings": {}
        }
    def _detect_io_calls(self, node: ast.AST) -> List[str]:
        io_found = set()
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                if isinstance(child.func, ast.Name) and child.func.id in IO_KEYWORDS: io_found.add(child.func.id)
                elif isinstance(child.func, ast.Attribute):
                    if isinstance(child.func.value, ast.Name) and child.func.value.id in IO_MODULES: io_found.add(f"{child.func.value.id}.{child.func.attr}")
        return list(io_found)
    def _analyze_func(self, node):
        line_count = (node.end_lineno - node.lineno) if node.end_lineno else 0
        if line_count > 60: self.stats["mpot_4_violations"] += 1
        complexity = 1 + sum(1 for child in ast.walk(node) if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler, ast.With)))
        self.stats["complexities"].append(complexity)
        self.stats["functions"].append({
            "name":      node.name, 
            "lines":     line_count, 
            "complexity":complexity, 
            "args":      len(node.args.args),
            "io_flow":   self._detect_io_calls(node) 
        })
    def visit_FunctionDef(self, node):
        if not self.no_docstrings:
            doc = ast.get_docstring(node) or ""
            if doc: self.stats["docstrings"][node.name] = doc
        self._analyze_func(node)
        self.generic_visit(node)
        self.generic_visit(node)
    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self._analyze_func(node)
        self.generic_visit(node)
    def visit_ClassDef(self, node):
        methods = [n.name for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        self.stats['classes'].append({'name': node.name, 'methods_count': len(methods)})
        self.generic_visit(node)
    def visit_Import(self, node):
        for alias in node.names: self._sort_import(alias.name)
    def visit_ImportFrom(self, node):
        if node.module: self._sort_import(node.module)
    def _sort_import(self, name):
        root_mod = name.split('.')[0]
        if root_mod in sys.builtin_module_names or root_mod in ['os', 'sys', 'ast', 'json', 're', 'time']: self.stats["imports"]["stdlib"].append(name)
        else: self.stats["imports"]["external"].append(name)
def analyze_document(file_path: str, ext: str) -> Dict[str, Any]:
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            if ext == '.json':
                data = json.loads(content)
                return {"doc_type": "structured_data", "keys": list(data.keys())[:20], "raw": data if len(content) < 5000 else "truncated"}
            elif ext == '.md':
                headers = re.findall(r'^
                return {"doc_type": "markdown", "headers": headers[:10], "brief": content[:500]}
    except Exception as e:
        from traceback import print_tb as exc_trace
        _, exc_obj, exc_tb = sys.exc_info()
        print(f"\033[31m ■ Exception type: {e} . . .  ■ Exception value: {'\n  >>>   '.join(str(exc_obj).split('\''))}\n")
        exc_trace(exc_tb)
        return {"error": str(e)}
    return {}
def find_debt_tags(content: str) -> List[Dict[str, Any]]:
    debt = []
    patterns = r'
    for i, line in enumerate(content.splitlines(), 1):
        m = re.search(patterns, line, re.IGNORECASE)
        if m: debt.append({"line": i, "tag": m.group(1).upper(), "msg": m.group(2).strip()})
    return debt
def _print_forensic(func_name: str, e: Exception):
    import os as _dox_os
    _, _, exc_tb = sys.exc_info()
    f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1] if exc_tb else "unknown"
    line_n = exc_tb.tb_lineno if exc_tb else 0
    print(f"\033[1;34m\n[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: {func_name}\033[0m")
    print(f"\033[31m    ■ Type: {type(e).__name__} | Value: {e}\033[0m")
def get_god_glossary():
    return {
        "Zeus": "⚡ Kernel / Orquestrador / Root. Controla permissões e roteamento (CLI, __main__).",
        "Hera": "🦚 Consistência / Contratos / Estado. Mantém a integridade de dados inter-sistemas.",
        "Poseidon": "🌊 Streams / I/O / Caos controlável. Lida com I/O de arquivos e redes.",
        "Hades": "💀 Persistência / Arquivamento. Armazena histórico e logs profundos (banco de dados, cache).",
        "Atena": "🦉 Estratégia / Arquitetura. Define design patterns e lógica de análise profunda.",
        "Ares": "⚔️ Força Bruta / Hack. Ofensiva, scripts rígidos e de execução agressiva (segurança, check).",
        "Apolo": "☀️ Ordem / Código Limpo. Responsável por UI/UX clara no terminal (display, telemetry).",
        "Ártemis": "🏹 Ferramentas Autônomas. Espírito original do Doxoade, independência e precisão.",
        "Hefesto": "🔨 Construção / Engenharia. Build systems, compilação C/Cython (Vulcan).",
        "Hermes": "🪽 Comunicação. APIs, bridges inter-sistemas (integração, middlewares).",
        "Dionísio": "🍷 Caos Criativo. Prototipagem, laboratórios de experimentação, documentação.",
        "Rá": "☀️ Loop Principal. Fonte de energia, clock do sistema.",
        "Osíris": "🌱 Persistência e Renascimento. Snapshots e recovery.",
        "Ísis": "✨ Integração. Magia de juntar partes quebradas (Middlewares).",
        "Hórus": "🦅 Observabilidade. O olho que tudo vê (Telemetria, Chronos).",
        "Ma'at": "⚖️ Ordem e Invariantes. O que nunca pode quebrar (Asserções, auditoria).",
        "Anúbis": "🐺 Validação e Auditoria. O juiz que decide o que passa ou morre (check, security).",
        "Thoth": "📖 Linguagem e Lógica. AST Parsers, Inteligência Simbólica.",
        "Set": "🏜️ Entropia. Falhas esperadas, inputs maliciosos. O sistema maduro espera por Set.",
        "Vulcan": "🔥 Metalurgia Nativa. Compilação C/Cython de alta performance."
    }
class SemanticAnalyzer:
    def __init__(self, code, no_docstrings: bool = False):
        self.code = code
        self.no_docstrings = no_docstrings
        try: self.tree = ast.parse(code)
        except Exception:
            self.tree = None
            import sys as _dox_sys, os as _dox_os
            exc_obj, exc_tb = _dox_sys.exc_info() 
            f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_n = exc_tb.tb_lineno
            print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: __init__\033[0m")
            print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
            self.tree = None
    def get_map(self):
        if not self.tree: return {"role": "CORRUPT_SOURCE"}
        imports = [n.names[0].name for n in ast.walk(self.tree) if isinstance(n, ast.Import)]
        return {
            "role":             self._infer_role(imports),
            "classes":          [n.name for n in ast.walk(self.tree) if isinstance(n, ast.ClassDef)],
            "exported_symbols": [n.name for n in ast.walk(self.tree) if isinstance(n, ast.FunctionDef) if not n.name.startswith('_')],
            "complexity_index":  len([n for n in ast.walk(self.tree) if isinstance(n, (ast.If, ast.For, ast.While))])
        }
    def _infer_role(self, imports):
        if 'click'   in imports: return "ZEUS_CLI"
        if 'socket'  in imports  or 'requests' in imports: return "POSEIDON_NET"
        if 'sqlite3' in imports: return "HADES_DB"
        return "GENERIC_LOGIC"
    def get_summary(self):
        if not self.tree:  return {"status": "corrupt", "classes": [], "functions": [], "complexity": 0}
        funcs = []
        for n in ast.walk(self.tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if self.no_docstrings: doc_preview = ""
                else:
                    doc = ast.get_docstring(n)
                    doc_preview = doc.split('\n')[0] if doc else ""
                funcs.append({
                    "name": n.name,
                    "docstring": doc_preview
                })
        return {
            "status": "stable",
            "classes":    [n.name for n in ast.walk(self.tree) if isinstance(n, ast.ClassDef)],
            "functions":  funcs,
            "complexity":  len([n for n in ast.walk(self.tree) if isinstance(n, (ast.If, ast.For, ast.While))])
        }
    def get_docstrings(self):
        if self.no_docstrings: return {}
        docs = {}
        blocks = re.findall(r'/\*\*?(.*?)\*/', self.code, re.DOTALL)
        if blocks: docs["c_cpp_comments"] = {"intent": "Extracted block comments", "full_doc": "\n".join(blocks[:3])}
        return docs
class NexusThothMapper:
    GOD_MAP = {
        "Zeus":    {"keywords":["cli",   "main",        "orchestrator"],"imports":["click", "getopt.h", "argparse.hpp"]},
        "Poseidon":{"keywords":["stream","socket",      "io", "flow"  ],"imports":["asyncio","socket", "sys/socket.h", "curl/curl.h", "arpa/inet.h"]},
        "Hades":   {"keywords":["db",    "storage",     "cache"       ],"imports":["sqlite3","json", "sqlite3.h", "mysql.h", "pqxx"]},
        "Atena":   {"keywords":["logic", "architecture","nexus"       ],"imports": ["abc", "memory", "algorithm", "vector"]},
        "Anúbis":  {"keywords": ["check", "security",    "audit"       ],"imports":["hashlib", "re", "openssl/sha.h", "openssl/md5.h", "regex.h"]}
    }
    @classmethod
    def identify(cls, file_path, imports):
        name = file_path.lower()
        for god, criteria in cls.GOD_MAP.items():
            if any(k in name for k in criteria["keywords"]) or \
               any(imp in imports for imp in criteria["imports"]):
                return god
        return "Dionísio"
class CSemanticAnalyzer:
    def __init__(self, code, no_docstrings: bool = False):
        self.code = code
        self.no_docstrings = no_docstrings
        self.classes = []
        self.functions = []
        self.includes = []
        self.complexity = 1
        self._parse()
    def _parse(self):
        self.includes = re.findall(r'
        self.classes = re.findall(r'\b(?:class|struct)\s+([a-zA-Z_][a-zA-Z0-9_]*)\b', self.code)
        func_pattern = r'\b[a-zA-Z_][a-zA-Z0-9_*:&<>\s]+\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\([^;]*\)\s*\{'
        funcs = re.findall(func_pattern, self.code)
        reserved = {'if', 'for', 'while', 'switch', 'catch', 'return'}
        self.functions = list(set([f for f in funcs if f not in reserved]))
        logic_branches = re.findall(r'\b(?:if|for|while|catch|case)\b', self.code)
        self.complexity = len(logic_branches) + 1
    def get_summary(self):
        return {
            "status": "stable_c_cpp",
            "classes": self.classes,
            "functions": self.functions,
            "complexity": self.complexity
        }
    def get_docstrings(self):
        docs = {}
        blocks = re.findall(r'/\*\*?(.*?)\*/', self.code, re.DOTALL)
        if blocks: docs["c_cpp_comments"] = {"intent": "Extracted block comments", "full_doc": "\n".join(blocks[:3])}
        return docs
class _HTMLStatsParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}
        self.scripts = 0
        self.styles = 0
        self.complexity = 0
    def handle_starttag(self, tag, attrs):
        self.complexity += 1
        self.tags[tag] = self.tags.get(tag, 0) + 1
        if tag == 'script': self.scripts += 1
        elif tag == 'style': self.styles += 1
class HTMLSemanticAnalyzer:
    def __init__(self, content: str):
        self.content = content
        self.parser = _HTMLStatsParser()
        self.lines_of_code = 0
        self._parse()
    def _parse(self):
        try:
            self.lines_of_code = len(self.content.splitlines())
            self.parser.feed(self.content)
        except Exception as e:
            from doxoade.tools.error_info import handle_error
            handle_error(e, context="HTMLSemanticAnalyzer._parse", silent=True)
    def get_summary(self):
        top_tags = dict(sorted(self.parser.tags.items(), key=lambda item: item[1], reverse=True)[:5])
        return {
            "lines": self.lines_of_code,
            "complexity": self.parser.complexity,  
            "html_stats": {
                "unique_tags": len(self.parser.tags),
                "embedded_scripts": self.parser.scripts,
                "embedded_styles": self.parser.styles,
                "top_tags": top_tags
            }
        }
class TOMLSemanticAnalyzer:
    def __init__(self, content: str):
        self.content = content
        self.sections = []
        self.keys = []
        self._parse()
    def _parse(self):
        try:
            import toml
            data = toml.loads(self.content)
            for k, v in data.items():
                if isinstance(v, dict): self.sections.append(k)
                else: self.keys.append(k)
        except Exception:
            self.sections = re.findall(r'^\s*\[([^\]]+)\]', self.content, re.MULTILINE)
    def get_summary(self):
        return {
            "status": "stable_toml",
            "classes": self.sections,      
            "functions": self.keys,        
            "complexity": len(self.sections) + len(self.keys)
        }
class MDSemanticAnalyzer:
    def __init__(self, content: str):
        self.content = content
        self.headers = []
        self.code_blocks = 0
        self._parse()
    def _parse(self):
        self.headers = re.findall(r'^
        self.code_blocks = len(re.findall(r'^```', self.content, re.MULTILINE)) // 2
    def get_summary(self):
        return {
            "status": "stable_md",
            "classes": [],
            "functions": self.headers[:20], 
            "complexity": len(self.headers) + self.code_blocks,
            "doc_stats": {
                "total_headers": len(self.headers),
                "embedded_code_blocks": self.code_blocks
            }
        }
class AssemblySemanticAnalyzer:
    def __init__(self, content: str):
        self.content = content
        self.labels = []     
        self.includes = []   
        self._parse()
    def _parse(self):
        self.labels = len(re.findall(r'^[a-zA-Z_\.]\w*:', clean_content, re.MULTILINE))
        self.sections = len(re.findall(r'^\s*(section|SEGMENT)\b', clean_content, re.MULTILINE | re.IGNORECASE))
        self.globals = len(re.findall(r'^\s*(global|GLOBAL|extern|EXTERN)\b', clean_content, re.MULTILINE | re.IGNORECASE))
        self.includes = re.findall(r'(?:\.include|\.import)\s+["<]([^">]+)[">]', self.content)
    def get_summary(self):
        branches = re.findall(r'\b(?:j[a-z]{1,3}|call|loop|jmp)\b', self.content, re.IGNORECASE)
        return {
            "status": "stable_asm",
            "classes": [],
            "functions": self.labels,
            "complexity": len(branches) + 1,
            "asm_stats": {
                "total_labels": len(self.labels),
                "branch_instructions": len(branches)
            }
        }
class JSONSemanticAnalyzer:
    def __init__(self, content: str):
        self.content = content
        self.keys = []
        self.type = "unknown"
        self._parse()
    def _parse(self):
        try:
            import json
            data = json.loads(self.content)
            if isinstance(data, dict):
                self.type = "object"
                self.keys = list(data.keys())[:30] 
            elif isinstance(data, list):
                self.type = "array"
                self.keys = [f"item_{i}" for i in range(min(len(data), 5))]
        except Exception: self.type = "malformed"
    def get_summary(self):
        return {
            "status": "stable_json",
            "classes": [],
            "functions": self.keys,
            "complexity": len(self.keys),
            "json_stats": {"type": self.type, "top_level_keys": len(self.keys)}
        }
class TXTSemanticAnalyzer:
    def __init__(self, content: str):
        self.content = content
        self.lines = 0
        self.words = 0
        self._parse()
    def _parse(self):
        self.lines = len(self.content.splitlines())
        self.words = len(self.content.split())
    def get_summary(self):
        return {
            "status": "stable_txt",
            "classes": [],
            "functions": [],
            "complexity": 1,
            "txt_stats": {"lines": self.lines, "words": self.words}
        }
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação de intelligence_utils...")
    print("\n[TESTE 1] apply_variable_renaming - renomeação básica")
    test_code = """
def foo():
    user_data = "test"
    config_dict = {"key": "value"}
    return user_data, config_dict
def test():
    data = 1
    user_data = 2
    return data, user_data
def test_func():
    my_var = 10
    another_var = "hello"
    return my_var, another_var
def process():
    user_data = "john"
    config_dict = {"key": 1}
    error_message = "fail"
    return user_data, config_dict, error_message
def f():
    rel = 1
    nav = 2
    return rel + nav
"""
    opt5 = VariableOptimizer(test_code5, "t.py", semantic=True)
    rep5 = opt5.get_report()
    assert rep5['total'] == 0, f"Esperado 0 candidatos (no-ops filtrados), got {rep5['total']}"
    print("[OK] Teste 5 passou")
    print("\n[✔] Todos os testes de intelligence_utils passaram!")
````

### ⚡ [Anúbis] `doxoade/commands/intelligence_systems/recovery_engine.py`
- **Complexity:** 21 | **Status:** stable
- **Functions:** run_recovery_mission
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import os
import re
import shutil
from datetime import datetime
def run_recovery_mission(project_dir: str, output_dir: str, limit_date: str = None, limit_time: str = None):
    pth = os.path.abspath(project_dir)
    fil0 = set()
    for roo, dirs, fil in os.walk(pth):
        if any(x in roo for x in ['.git', 'venv', 'recovery_zone', '__pycache__']):
            dirs[:] = []
            continue
        for f in fil: project_files.add(f.lower())
    if limit_date:
        try:
            par = re.split(r'[.\-]', limit_date)
            y, m, d = int(par[0]), int(par[1]), int(par[2])
            hh, mm = (int(limit_time[:2]), int(limit_time[2:])) if limit_time else (23, 59)
            tgt = datetime(y, m, d, hh, mm, 0)
        except Exception: return (False, 'Formato inválido. Use -d YYYY.MM.DD -t HHMM')
    else: tgt = datetime(2026, 2, 20, 0, 0, 0)
    loc = [pth] 
    if os.name == 'nt':
        search_locations.append(os.path.expandvars(r'%APPDATA%\Notepad++\backup'))
        npp = r'C:\Program Files\Notepad++\backup'
        if os.path.exists(npp): search_locations.append(npp)
    lat = {}
    re0 = re.compile(r'(.+?)(?:\.|@)(\d{4}-\d{2}-\d{2}_\d{6})(?:\.bak)?$')
    for loc in loc:
        if not os.path.exists(loc): continue
        for roo, _, fil in os.walk(loc):
            if 'recovery_zone' in roo: continue
            for f in fil:
                f = f.lower()
                fil_pth = os.path.join(roo, f)
                fil = None
                nam1 = None
                mat = re_timestamp.match(f)
                if mat:
                    nam1 = match.group(1)
                    try: fil = datetime.strptime(match.group(2), '%Y-%m-%d_%H%M%S')
                    except ValueError: pass
                if not fil and f_lower.endswith('.bak'):
                    nam1 = f[:-4] 
                    fil = datetime.fromtimestamp(os.path.getmtime(fil_pth))
                if nam1:
                    nam0 = os.path.basename(nam1).lower()
                    if nam0 in fil0:
                        if fil <= tgt:
                            if nam0 not in lat or fil > lat[nam0][0]: lat[nam0] = (fil, fil_pth)
    if not lat: return (False, f'Nenhum backup de arquivos do projeto encontrado antes de {target_limit.strftime("%d/%m %H:%M")}.')
    os.makedirs(output_dir, exist_ok=True)
    for name_lower, (dt, pth) in latest_matches.items():
        des = os.path.join(output_dir, os.path.basename(pth).split('.')[0] + os.path.splitext(os.path.basename(pth).replace('.bak',''))[1])
        nam = "recovered_file"
        for p_file in fil0:
            if p_file == name_lower:
                nam = p_file
                break
        shutil.copy2(pth, os.path.join(output_dir, nam))
    return (True, f'Sucesso! {len(latest_matches)} arquivos resgatados em "{output_dir}".')
```
