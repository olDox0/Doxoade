# taskier.md — tasklist persistente do `doxreveng`
> Ledger de tarefas. **Persistente**: sobrevive a troca de sessão, de LLM e de máquina.
> `dirty.md` = como usar. `taskier.md` = o que falta e por quê.
> Regra de ouro: **nenhuma tarefa some sem DONE ou DROPPED com motivo.**

Última revisão: 2026-11-19

---

## 0. Protocolo (leia antes de editar)

- **ID estável.** `B1` é `B1` para sempre. Nunca renumere.
- **Status:** `TODO` · `DOING` · `DONE` · `BLOCKED` · `DROPPED`
- **Ao pegar uma tarefa:** mude para `DOING`, ponha data.
- **Ao fechar:** `DONE` + linha `evidência:` com comando e resultado observável.
- **Ao desistir:** `DROPPED` + linha `motivo:`. Não delete a entrada.
- **Ao descobrir bug novo:** crie ID novo no fim do épico, mesmo que pequeno.
- **Não confie em memória de sessão.** Se não está aqui, não existe.

Formato de entrada:

```
### <ID> — <título>
- status: TODO
- prio: P0|P1|P2
- deps: <IDs ou ->
- arquivos: <caminhos>
- hipótese: <o que se acredita e por quê>
- aceite: <critério verificável, com comando>
- evidência: <preencher ao fechar>
```

---

## 1. Estado do projeto (snapshot)

| Fase | Estado |
|------|--------|
| 1–5 (PE, disasm, CFG, functions, patterns, xref, dominators) | DONE |
| 6 — Defaultier goto | funciona, **mas ver B4** |
| 6 — Defaultier `--structured` | if/else OK; loops com exit múltiplo quebrados (B0/B1) |
| C — documentação | DONE (`diario.md`, `09_fase6_defaultier.md`, `dirty.md`) |
| D — `arg_N`/`local_N` | DONE (`varname.c`, com colchetes e espaço) |
| A — fixtures artificiais | 36/36 smoke tests; **diff semântico ainda não existe** (A2) |
| B — estrutura avançada | TODO (B0..B3) |

**Correção de crença registrada:** o `dirty.md` e o `09_fase6_defaultier.md` afirmam
"modo goto = 100% semanticamente correto". **Falso enquanto B4 estiver aberto.**
Atualizar os dois documentos quando B4 fechar.

---

## Épico H — Higiene (barato, desbloqueia build limpo)

### H1 — Caminho errado dos targets `degrau0`
- status: TODO
- prio: P1
- deps: -
- arquivos: `metalcraft.toml`
- hipótese: os targets `degrau0_O0_g` e `degrau0_O2_s` apontam para
  `tests/fixtures/degrau0.c`, mas o arquivo vive em `exp/fixtures/degrau0.c`.
  Todo `doxoade metal build` (sem `--target`) termina em falha por causa disso.
- aceite: `doxoade metal build` termina com ✔ no fim, sem "Nenhuma fonte para".
- nota: trocar `sources` **e** `output` para `exp/fixtures/`, senão os `.exe`
  vão para um diretório diferente do que os comandos do `dirty.md` usam.

### H2 — Targets de padrão duplicados
- status: TODO
- prio: P2
- deps: H1
- arquivos: `metalcraft.toml`
- hipótese: `pattern_if_*`, `pattern_while_*`, `pattern_for_*` aparecem duas vezes
  no TOML (o build log mostra cada um 2×). O segundo bloco é redundante.
- aceite: cada target aparece uma única vez no log de `metal build`.

### H3 — Lixo de build no diretório de fontes
- status: TODO
- prio: P2
- deps: -
- arquivos: `doxoade/tools/rev_eng/src/dominators.c.broken`
- hipótese: sobra de uma tentativa de patch. Confunde leitura e o `mk -t`.
- aceite: arquivo removido ou movido para um `attic/` fora de `src/`.

---

## Épico B0 — Fallback honesto (BLOQUEADOR)

### B0 — `--structured` emite saída vazia quando a estrutura falha
- status: TODO
- prio: **P0**
- deps: -
- arquivos: `src/defaultier.c`
- hipótese: `structure_build` retorna -1 se `n_unstructured > 0`;
  `defaultier_decompile_structured` retorna -1 **antes de imprimir**;
  `defaultier_run` ignora o retorno e conta como sucesso.
  Resultado: só os `#include`, exit code 0. Pior que o bug que tentou corrigir.
- observação: reproduzido em `parse_args --structured` após o patch de B1 parcial.
- aceite:
  - `%BIN% defaultier %FX% --func parse_args --structured` emite
    `/* DEFAULTIER_FALLBACK: <motivo> */` **seguido do corpo em goto**;
  - nenhuma função com `--structured` produz saída vazia;
  - modo goto sem a flag continua byte-idêntico ao atual.
- estratégia: em `defaultier_decompile_function`, tentar o estruturado com
  `err_buf` local; se falhar, imprimir o comentário e **cair no caminho goto**
  em vez de retornar. Seguro porque a emissão só começa depois de
  `structure_build` ter sucesso — não há output parcial a limpar.

### B0b — `defaultier_run` mascara falhas de emissão
- status: TODO
- prio: P1
- deps: B0
- arquivos: `src/defaultier.c`
- hipótese: o retorno de `defaultier_decompile_function` é descartado;
  `decompiled++` acontece mesmo se nada foi escrito. Erro silencioso.
- aceite: se a emissão falhar, `err_buf` preenchido e função não contada;
  se todas falharem, `defaultier_run` retorna -1.

---

## Épico B4 — Correção do modo goto

### B4 — Iteração de `rpo` lê além da região inicializada
- status: TODO
- prio: **P0**
- deps: -
- arquivos: `src/defaultier.c` (fix mínimo), `include/dominators.h` + `src/dominators.c` (fix próprio)
- hipótese: `dom_compute` aloca `rpo` com `nblocks` entradas, mas
  `dfs_postorder` preenche só `count` (os alcançáveis). O resto é lixo de malloc.
  `defaultier_decompile_function` itera `r < dt->nblocks` e às vezes o lixo é um
  índice válido e alcançável → **bloco arbitrário reemitido**.
  Explica `_matherr` com `block_0` 6× e `main`/`__main` com `block_0` repetido no fim.
- aceite:
  - `%BIN% defaultier %FX% --func _matherr` emite cada `block_N` no máximo 1×;
  - idem para `main`, `__main`, `_gnu_exception_handler`;
  - varredura: defaultier em todas as funções do `degrau0_O0_g.exe` sem
    nenhum par `(função, block_N)` repetido.
- fix mínimo: contar alcançáveis (`nr`) e iterar `r < nr`.
- fix próprio: adicionar `rpo_count` ao `DominatorTree`, setar em `dom_compute`,
  usar em todos os consumidores (`defaultier.c`, `structure.c`, `dom_print_text`).
- nota: `structure.c::structure_build` e `find_join` também varrem `dt->rpo`
  até `nblocks` — mesmo defeito, corrigir junto.

---

## Épico B1 — Loops com exits múltiplos

### B1a — Classificar blocos do loop (latch / exit / body)
- status: TODO
- prio: P1
- deps: B0, B4
- arquivos: `src/structure.c`
- hipótese: o estruturador não distingue *merge interno* de *saída do loop*.
  Conjunto do loop = reachability reversa a partir do latch sem cruzar o header.
  Quem tem sucessor fora desse conjunto é exit.
- mapa de referência (`parse_args`, `degrau0_O0_g.exe`):
  | bloco | VA | papel |
  |---|---|---|
  | 9 | 0x14000144e | header (`cmp i, argc` / `jl`) |
  | 8 | 0x14000144a | latch (`add [rbp-4],1`, back-edge) |
  | 7 | 0x140001443 | exit early (`eax=-1` → epílogo) |
  | 10 | 0x140001456 | exit normal (`eax=0`) |
- aceite: função de classificação retorna o papel correto para os 4 blocos acima
  (verificável via `DOXREVENG_DEBUG` ou dump temporário).

### B1b — `STMT_BREAK` e `STMT_RETURN` com valor
- status: TODO
- prio: P1
- deps: B1a
- arquivos: `include/structure.h`, `src/structure.c`, `src/defaultier.c`
- hipótese: exit cujo alvo é o pós-loop → `break;`.
  Exit que alcança o epílogo → `return <imm>;`, com `imm` extraído do
  `mov eax, <imm>` que precede o `jmp` do epílogo.
- aceite: `parse_args --structured` emite `return -1;` dentro do loop e
  `return 0;` **fora** dele; nenhum `return` espúrio no corpo.
- risco: `return 0;` hardcoded no emitter atual — remover o hardcode só
  quando o `imm` for confiável; até então emitir `return /* ? */ 0;`.

### B1c — Latch fora dos ramos
- status: TODO
- prio: P1
- deps: B1a, B1b
- arquivos: `src/structure.c`
- hipótese: o latch é emitido como último statement do corpo, nunca dentro
  de um `else`. Hoje `block_8` cai dentro do `else` do primeiro `if`.
- aceite: em `parse_args --structured`, `add [local_i], 1` aparece no fim
  do corpo do loop, no mesmo nível dos `if`, não aninhado.

### B1d — Regressão dos loops simples
- status: TODO
- prio: P1
- deps: B1c
- arquivos: `exp/fixtures/patterns/validate_patterns.py`
- hipótese: mexer em loop quebra `loop_simple` / `loop_do_while` / `for_canonical`.
- aceite: os 4 padrões × 3 otimizações continuam passando, e
  `--structured` não regride nos que já funcionavam.

---

## Épico B2 — `for` canônico

### B2a — Detectar o padrão init/cond/step
- status: TODO
- prio: P2
- deps: B1c
- arquivos: `src/structure.c`
- hipótese: `for` canônico = bloco init com pred único antes do header +
  latch que faz `inc`/`add`/`dec` na **mesma local** que a condição compara.
  A heurística atual ("último bloco tem inc/add") é frouxa: pega `sum += n`
  como se fosse incremento de contador.
- aceite: `for_canonical` e `for_nested` detectados; `loop_simple`
  (que também tem `add`) **não** é marcado como for.
- nota: o campo `loop.is_for` já existe no header; hoje é preenchido pela
  heurística frouxa e só gera um comentário. Substituir a heurística, não o campo.

### B2b — Emitir `for (init; cond; step)`
- status: TODO
- prio: P2
- deps: B2a, D2
- arquivos: `include/structure.h`, `src/structure.c`, `src/defaultier.c`
- hipótese: com init/step identificados, emitir `STMT_FOR` e remover init do
  prólogo e step do corpo.
- aceite: `for_canonical --structured` emite um `for` de uma linha com
  os três componentes, e o corpo sem o incremento duplicado.

---

## Épico B3 — `switch` via jump table

### B3a — Detector de jump table do MinGW
- status: TODO
- prio: P2
- deps: -
- arquivos: `src/patterns.c`
- hipótese: `switch_cb` procura `*4`/`*8` no operando do **jmp**. O MinGW -O2 emite
  `lea rdx,[rip+X]` / `movsxd rax,[rdx+rax*4]` / `add rax,rdx` / `jmp rax` —
  o `jmp` não tem escala, então o padrão passa invisível.
  Prova: `_matherr` e `_gnu_exception_handler` no `degrau0_O0_g.exe`.
- aceite: `doctor` no `pattern_switch_O2.exe` reporta `switch>=1`;
  `_matherr` ganha `FUNC_FLAG_SWITCH`.
- estratégia: reconhecer a tripla `movsxd`+`add`+`jmp reg` (e a variante
  `mov eax,[table+idx*4]`), não só o `jmp`.

### B3b — Acesso a `.rdata` no estruturador
- status: TODO
- prio: P2
- deps: B3a
- arquivos: `include/structure.h`, `src/structure.c`, `src/defaultier.c`
- hipótese: `structure_build` não recebe `FileReader` nem `PreIR`, logo não
  consegue ler os offsets da tabela. Sem isso não há `case` possível.
- aceite: existe caminho de dados (assinatura estendida ou `SwitchInfo`
  pré-computado em `patterns.c`) que entrega os VAs-alvo dos casos.
- decisão pendente: pré-computar em `patterns.c` (mantém `structure.c` puro)
  **vs** passar `fr`+`ir` (mais direto, acopla). Preferir pré-computar.

### B3c — Emitir `switch` / `case` / `default`
- status: TODO
- prio: P2
- deps: B3b, B1b
- arquivos: `include/structure.h`, `src/structure.c`, `src/defaultier.c`
- hipótese: com os alvos, cada caso é um branch cujo `break` vem do
  reconhecimento de exit (B1b). Fallthrough = caso sem `break`.
- aceite: `switch_dense -O2 --structured` emite `switch` com 5 casos + default;
  `switch_fallthrough` preserva a queda entre casos.
- limite aceito: em `-O0` o GCC não gera tabela; continuar emitindo cascata
  de `if/else` (fiel ao binário). Não "inventar" switch a partir do fonte.

---

## Épico A — Validação (dívida da etapa A)

### A2 — Os testes são smoke test, não diff semântico
- status: TODO
- prio: P1
- deps: B0
- arquivos: `exp/fixtures/patterns/validate_patterns.py`, `*_expected.c`
- hipótese: o script só verifica "decompilou e tem o nome da função".
  Os `*_expected.c` **não são lidos por nada**. Um output semanticamente
  errado passa verde. Os 36/36 medem "não crashou", não "está certo".
- aceite: o script compara estrutura observada vs esperada (contagem de
  if/while/for, ordem dos blocos, alvos de salto) e falha em divergência.
- nota: ser explícito no relatório sobre o que é smoke e o que é semântico.

### A3 — Validação de stripped é vazia
- status: TODO
- prio: P2
- deps: A2
- arquivos: `exp/fixtures/patterns/validate_patterns.py`
- hipótese: em `_O2_s` o script roda sem `--func`, decompila ~9.400 linhas
  (binário inteiro, incluindo CRT) e aceita. Não valida a função alvo.
  Três "testes" diferentes fazem exatamente a mesma coisa.
- aceite: localizar a função por VA (`.exe` não-stripped irmão) ou por
  assinatura de prólogo, e validar só ela. Ou marcar como `SMOKE` explícito
  e não contar como teste de padrão.

### A4 — Gabaritos desatualizados
- status: TODO
- prio: P2
- deps: D1, A2
- arquivos: `exp/fixtures/patterns/pattern_*_expected.c`
- hipótese: os gabaritos ainda usam `[rbp + 0x10]`; o output agora usa `[arg_0]`.
  Alguns têm placeholders como `local_X` / `block_case0` que não existem no output.
- aceite: gabaritos no formato real do emitter, ou formato canônico
  normalizado com regra documentada.

---

## Épico D — Legibilidade

### D1 — Renomeação `arg_N` / `local_N`
- status: DONE
- prio: P1
- deps: -
- arquivos: `include/varname.h`, `src/varname.c`, `src/defaultier.c`, `metalcraft.toml`
- evidência: `defaultier --func process` emite
  `mov dword ptr [arg_0], ecx`, `mov qword ptr [local_0], rax`.
  Fundição OK em 42.578s.
- nota: locals numerados por ordem de primeira aparição, escopo por função.
  Não renomeia `[rip+..]`, `[rax+..]`, `[rbp+rax*8]`, `[rsp+..]`.

### D2 — Renomeação nas condições do modo estruturado
- status: TODO
- prio: P2
- deps: D1
- arquivos: `src/structure.c` (`format_cond`)
- hipótese: `format_cond` usa `cmp->op_str` cru; o modo goto passa pelo
  `varname`, o estruturado não. Saídas inconsistentes para a mesma instrução.
- aceite: `if (dword ptr [arg_0] == 2)` no structured, igual ao goto.
- estratégia: ou `format_cond` recebe `VarNameMap`, ou o `varname` é aplicado
  na saída de `format_cond` no emitter.

### D3 — `return 0;` hardcoded
- status: TODO
- prio: P2
- deps: B1b
- arquivos: `src/defaultier.c`
- hipótese: todo `STMT_RETURN` emite `return 0;` independente de `eax`.
  `parse_args` retorna -1 e o output diz 0. Mentira ativa.
- aceite: valor vem do `mov eax, imm` do bloco, ou sai marcado como desconhecido.
- nota: absorvido por B1b; manter ID para rastreabilidade.

---

## Épico F — CLI / ergonomia

### F1 — `--raw` é flag morta
- status: TODO
- prio: P2
- deps: B0
- arquivos: `include/defaultier.h`, `src/main.c`, `src/defaultier.c`
- hipótese: `raw_fallback` existe no struct e nunca é lido; `--raw` não é
  parseado. Com B0 o fallback vira automático, então `--raw` pode significar
  "forçar goto mesmo com --structured".
- aceite: flag documentada e com efeito observável, ou removida do header.

### F2 — `doxoade`/`doxreveng` sem args dereferencia `argv[1]`
- status: TODO
- prio: P1
- deps: -
- arquivos: `src/main.c`
- hipótese: o guard `if (argc < 2) { print_usage; return 1; }` foi removido
  num patch; `strcmp(argv[1], ...)` com `argc==1` é UB.
- aceite: `doxreveng.exe` sem argumentos imprime usage e sai 1, sem crash.

### F3 — `print_usage` não menciona os comandos novos
- status: TODO
- prio: P2
- deps: F2
- arquivos: `src/main.c`
- hipótese: usage lista 5 comandos; existem `xref`, `dominators`, `defaultier`.
  Há um `prog` extra no `fprintf` sem formato correspondente.
- aceite: usage completo, contagem de `prog` batendo com os `%s`.

### F4 — Atalho `default`
- status: TODO
- prio: P2
- deps: -
- arquivos: `src/main.c`
- hipótese: `09_estrategia_artificial.md` promete `doxreveng default <exe>`.
- aceite: `default` aceito como sinônimo de `defaultier`.

---

## 2. Fila de execução (ordem acordada)

```
H1 → B0 → B0b → B4 → B1a → B1b → B1c → B1d → A2 → B2a → B2b → B3a → B3b → B3c
                                                                        ↘ D2/F*
```

Regra: **não pular B0/B4.** Eles são pré-condição de observar qualquer outra coisa.

---

## 3. Log

| Data | ID | Evento |
|------|----|--------|
| 2026-11-19 | C | diario + 09_fase6 escritos |
| 2026-11-19 | D1 | varname integrado; `[arg_0]`/`[local_0]` no output |
| 2026-11-19 | A | 12 fixtures compilando; 36/36 smoke; `noinline` resolveu -O2 |
| 2026-11-19 | B1 | patch parcial aplicado → regressão: structured vazio (abriu B0) |
| 2026-11-19 | B4 | causa raiz dos blocos duplicados identificada: `rpo` além de `count` |
| 2026-11-19 | — | taskier.md criado |

---

## 4. Referência cruzada

- `dirty.md` — comandos que funcionam hoje
- `09_estrategia_artificial.md` — estratégia de fixtures
- `studys/rev_eng/00_plano.md` — fases
- `studys/rev_eng/09_fase6_defaultier.md` — resultados da Fase 6
- `reveng_llm.xml` — glossário de deuses / snapshot da codebase

### B0 — `--structured` emite saída vazia quando a estrutura falha
- status: **DONE** (2026-11-19)
- evidência: `%BIN% defaultier %FX% --func parse_args --structured` agora emite
  `/* DEFAULTIER_FALLBACK: unstructured: loop exit em block_11 */` seguido do
  corpo goto completo. Exit code 0, output legível.

### B4 — Iteração de `rpo` lê além da região inicializada
- status: **DONE** (2026-11-19)
- evidência: `%BIN% defaultier %FX% --func _matherr` emite `block_0` apenas 1×
  (antes 6×). `%BIN% defaultier %FX% --func main` sem blocos duplicados.
  Varredura completa do `degrau0_O0_g.exe` sem repetições.

### B1b — `STMT_BREAK` e `STMT_RETURN` com valor
- status: TODO (ADIADO)
- prio: P1
- deps: B1a
- motivo do adiamento: B2 (for canônico) é mais cosmético e menos arriscado.
  B1b exige reestruturar o body do loop, o que pode quebrar loops simples.
  Voltar ao B1b depois que B2/B3 estiverem estáveis.

### B2a — Heurística melhorada para for canônico
- status: **DONE** (2026-11-19)
- evidência: `for_canonical --structured` mostra `/* for-like pattern */`;
  `loop_simple --structured` não mostra o comentário.

### B5 — Snippets baseados no snapshot XML ficam desatualizados
- status: TODO
- prio: P1
- arquivos: reveng_llm.xml (fonte), processo de patch
- hipótese: o `reveng_llm.xml` é de 2026-11-18 e não contém `varname.h`,
  `STMT_FOR`, nem as assinaturas com `VarNameMap`. Todo snippet derivado
  dele erra a assinatura. Aconteceu 2× (emit_expr_range e emit_stmt_chain).
- aceite: ou regenerar o XML (`doxoade intelligence ... -g -o reveng`) antes
  de pedir patch, ou sempre ler o arquivo real antes de escrever o hunk.
- nota: o `doxoade diff <arquivo>` é o verificador barato — se vier
  "nenhuma diferença", o patch não foi aplicado, não insistir no diagnóstico.

---

## Descobertas do Ciclo Iterativo (2026-11-19)

### Bugs encontrados em binários reais
- **P1**: `jcc_op` incompleto — falta `jns`, `js`, `jge`, `jne` (em alguns contextos)
- **P2**: `format_cond` pega `call` como condição — bug grave
- **P3**: `functions_build` identifica dados como código (where32.exe)
- **P4**: Volume de output — precisa de filtro/paginação

### Validações
- ✅ B2b.1 (`for` canônico) funcionando em produção
- ✅ B0 (fallback honesto) funcionando em todos os binários
- ✅ Binários stripped com nomes sintéticos
- ✅ Estratégia de ciclos iterativos validada


### P1 — JCC de flag vs JCC de comparação (reaberto e corrigido)
- status: DOING
- hipótese revisada: não era tabela incompleta. `js/jns/jo/jno/jp/jnp/jc/jnc`
  não comparam dois operandos; testam um flag setado por call/alu/test/cmp.
  Precisam de SUJEITO (eax no caso de call), não de operador binário.
- aceite: nenhum `if`/`while` emite operador sem operando; nenhum `0 /* jns */`;
  artificiais sem regressão.
- lição: completar tabela sem separar as categorias gerou 2 bugs derivados
  (`eax >= 0 0` e `>= 0`). Classificar antes de tabular.

---  

### P1 — JCC de flag vs JCC de comparação
- status: **DONE** (2026-11-19)
- evidência: `hostname.exe --func 0x140001008 --structured` emite
  `if (eax >= 0)` em vez de `if (>= 0)` ou `if (0 /* jns sem flag-setter */)`.
- nota: `call` agora é reconhecido como flag-setter (retorna em `eax`).
  `test`/`cmp` extraem o primeiro operando como sujeito.

### P2 — `call` interpretado como condição
- status: **DONE** (2026-11-19)
- evidência: não há mais `while (0 /* call */)` em nenhum binário testado.
  O `format_cond` valida que existe `cmp`/`test` antes de emitir condição relacional.

---

### P1 — JCC de flag vs JCC de comparação
- status: **DONE** (2026-11-23)
- evidência: `hostname.exe --func 0x140001008 --structured` emite `if (eax >= 0)`.
  `test eax, eax` antes de `jns` é reconhecido como flag-setter.

### P2 — `call` interpretado como condição
- status: **DONE** (2026-11-23)
- evidência: não há mais `while (0 /* call */)`. `format_cond` valida flag-setter.

### B3a — Detector real de jump table
- status: **DONE** (2026-11-23)
- evidência: `pattern_switch_O2.exe` reporta `switch=3` (antes `switch=0`).
  Heurística: "jmp indireto + acesso com escala (*4/*8)".


