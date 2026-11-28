# `doxoade/tools/rev_eng/dirty.md`

Segue o arquivo pronto pra colar. Estilo "caderno de dev" — registro do que funciona hoje, não do que *deveria* funcionar. É de propósito `dirty`: é canhoto, não README.

````markdown
# dirty.md — caderno de campo do `doxreveng`

> Anotações **cruas** de comandos que funcionam hoje.
> Não é doc oficial. Não é bonito. É o que sobra quando a gente esquece.
> Atualize sempre que descobrir um flag nova ou um caso de uso novo.

Última revisão: 2026-11-18 (Defaultier básico funcionando — goto explícito + condição real)

---

## 0. Build

O binário sai em `doxoade/tools/rev_eng/bin/doxreveng.exe`.

```bash
# build normal (usa o orquestrador de fundição)
doxoade metal build --target doxreveng

# quando precisar rebuildar o Capstone junto (backend alternativo)
# (hoje não está no build padrão — ver `include/decoder_backend.h`)
#   -DHAVE_CAPSTONE
```

Saída típica (última run, ~28s):

```
[*] Fundição Alvo: doxreveng
  ⚡ [BYPASS] Sotéria desativada.
  ✔ Fundição concluída com sucesso: doxreveng.exe
[metal_build] ✔ Sucesso em 27.703s
```

**Gotcha:** o `doxreveng.exe` **não está no PATH**. Use caminho relativo:

```bash
doxoade\tools\rev_eng\bin\doxreveng.exe ...
```

(ou adiciona `doxoade\tools\rev_eng\bin` no `%PATH%` uma vez e esquece)

---

## 1. Comandos que existem hoje

### `defaultier` — descompilar uma função (ou todas)

Sintaxe:

```bash
doxreveng.exe defaultier <binário> [--func <nome>] [--comments] [--raw]
```

Flags (ver `include/defaultier.h::DefaultierOptions`):

| Flag         | O que faz |
|--------------|-----------|
| `--func N`   | descompila só a função chamada `N` (por nome do símbolo) |
| `--comments` | inclui um `/* 0x...: mnemônico op_str */` por instrução |
| `--raw`      | fallback bruto (ainda não plugado — TODO) |

#### Exemplos reais (usados no desenvolvimento do Defaultier)

```bash
# decompila a função `classify` do binário `pattern_if_O0.exe`
bin\doxreveng.exe defaultier tests\fixtures\patterns\pattern_if_O0.exe --func classify

# mesma coisa, com rastro de cada instrução em comentário
bin\doxreveng.exe defaultier tests\fixtures\patterns\pattern_if_O0.exe --func classify --comments

# loop while simples
bin\doxreveng.exe defaultier tests\fixtures\patterns\pattern_while_O0.exe --func loop_simple

# loop do/while (o JCC dá "loop back" pro próprio bloco — self-loop)
bin\doxreveng.exe defaultier tests\fixtures\patterns\pattern_while_O0.exe --func loop_do_while
```

#### Saída esperada (pós-patch de 2026-11-18)

```c
/* classify @ 0x1400013b1 */
int32_t classify(void)
{
  block_0: /* 0x1400013b1 */
    /* 0x1400013b1: push rbp */
    /* 0x1400013b2: mov rbp, rsp */
    ...
    /* 0x1400013bc: cmp dword ptr [rbp + 0x10], 0 */
    /* 0x1400013c0: jle 0x1400013cb */
    if (dword ptr [rbp + 0x10] <= 0) goto block_2; else goto block_1;
  ...
}
```

**Regra do CFG (importante, já mordeu uma vez):**

- `succ_idx[0]` = **fallthrough** (próximo bloco em ordem de bytes)
- `succ_idx[1]` = **alvo do JCC** (o que a instrução desvia de fato)

Por isso o emissor escreve `if (cond) goto <succ[1]>; else goto <succ[0]>;`.
Se inverter, todos os `if/while` ficam com semântica trocada (bug corrigido).

---

### `doctor` — bateria de testes internos

```bash
bin\doxreveng.exe doctor <binário-alvo>
```

Roda `[BUILD]`, `[FILE READER]`, `[PE PARSER]`, `[DECODER]`, `[CFG]`,
`[SYMBOLS]`, `[FUNCTIONS]`, `[PATTERNS]`, `[XREF]`.
Ideal pra colar num binário qualquer e ver o que quebra antes de abrir o `defaultier`.

**Gotcha:** `[PATTERNS]` exige `HAVE_CAPSTONE`; sem isso ele cai em `WARN` e não falha o teste (de propósito).

---

### `preflight` — checagem mínima antes de operação

```bash
bin\doxreveng.exe preflight <binário> <operaçao>
```

Assinatura em `include/doctor.h::preflight_run`. Ainda embrionário — serve pra
recusar binário obviamente inválido antes do disasm.

---

## 2. Fluxo de teste que usamos pra desenvolver

Ordem recomendada (peguei no tranco):

1. **Construir o binário de padrão** (a partir dos `.c` de `tests/fixtures/patterns/`):
   ```bash
   doxoade metal build --target pattern_if_O0
   doxoade metal build --target pattern_if_O2
   doxoade metal build --target pattern_if_O2_s
   ```
2. **Doctor rápido** pra ver se o parser PE/CFG aceita o fixture:
   ```bash
   bin\doxreveng.exe doctor tests\fixtures\patterns\pattern_if_O0.exe
   ```
3. **Defaultier** na função alvo, primeiro sem `--comments`, depois com.
4. **Comparar com o gabarito** (`pattern_*_expected.c` — ver `09_estrategia_artificial.md`).

Prioridade de fixtures (do doc de estratégia):

| Padrão    | -O0 | -O2 | -O2 -s | Prioridade |
|-----------|-----|-----|--------|------------|
| if        | ✅  | ✅  | ✅     | ALTA       |
| while     | ✅  | ✅  | ✅     | ALTA       |
| for       | ✅  | ✅  | ✅     | ALTA       |
| switch    | ✅  | ✅  | ✅     | ALTA       |
| nested    | ✅  | ✅  | ✅     | MÉDIA      |
| mixed     | ✅  | ✅  | ✅     | MÉDIA      |
| goto      | ✅  | ⚠️  | ⚠️     | BAIXA      |
| recursive | ✅  | ✅  | ✅     | MÉDIA      |
| fallthrough| ✅ | ⚠️  | ⚠️     | BAIXA      |

---

## 3. Estrutura do projeto (mapa rápido pra novato)

```
doxoade/tools/rev_eng/
├── bin/
│   └── doxreveng.exe           ← o binário. NÃO está no PATH.
├── include/                    ← headers (1 por módulo)
│   ├── file_reader.h           ← leitura mmap/read do arquivo
│   ├── pe_parser.h             ← parse do PE (sections, imports, symbols) → PreIR
│   ├── pre_ir.h                ← IR intermediária entre parser e disasm
│   ├── decoder.h               ← DecodedInsn (decode "nativo")
│   ├── decoder_backend.h       ← DecodeMode + backend Nativo vs Capstone
│   ├── disasm.h                ← InsnList, disasm_collect, disasm_range
│   ├── cfg.h                   ← BasicBlock, CFG, cfg_build
│   ├── dominators.h            ← DominatorTree, dom_compute
│   ├── functions.h             ← FunctionEntry, FunctionList (detecção)
│   ├── patterns.h              ← flags (FP, CANARY, TAILCALL, SWITCH, LEAF)
│   ├── xref.h                  ← cross-references (calls, jmps, rip-rel)
│   ├── defaultier.h            ← o descompilador
│   └── doctor.h                ← testes internos + preflight
├── src/
│   └── (implementações correspondentes)
├── tests/
│   └── fixtures/patterns/      ← os .c e .exe (padrões artificiais)
└── dirty.md                    ← você está aqui
```

Pipeline de uma invocação `defaultier`:

```
file_reader_open → pe_parse (→ PreIR) → disasm_collect (→ InsnList)
  → cfg_build (→ CFG) → functions_build (→ FunctionList)
  → dom_compute (DominatorTree) → defaultier_decompile_function
```

---

## 4. Pegadinhas conhecidas (coisas que já quebraram uma vez)

- **`succ[0]` vs `succ[1]`**: ver seção 1. Inverter quebra todo `if`.
- **`fe->name` pode ser NULL**: em binário stripped. `strcmp` sem checar = crash. Já corrigido em `defaultier_run`.
- **`-O2 -s` (stripped)**: símbolos somem, então `--func <nome>` só funciona se o nome aparecer na tabela de import/export ou em strings. Sem símbolo, chame sem `--func` (decompila todas).
- **`decoder_backend.c` sem `#include <stdlib.h>`**: `strtoull` quebra em GCC/Clang modernos (`-Werror=implicit-function-declaration`). Não quebra em MSVC, então passa despercebido.
- **`disasm.c::fmt_operands` recebe `fr` e não usa**: gera `-Wunused-parameter`. Adicionar `(void)fr;` ou remover o parâmetro.
- **`cfg_build` ignora salto pra meio de bloco**: se um `JCC/JMP` cair em offset no meio de um bloco, `find_block_by_start` retorna -1 e a aresta some. TODO: usar busca por `[start_va, end_va)`.

---

## 5. TODO curto (o que está no forno)

- [ ] `--raw` de verdade no defaultier (hoje é flag morta).
- [ ] `structure.c`: reconstruir `if/while/for/switch` a partir do `DominatorTree`
       (hoje o output é CFG cru com `goto`, semanticamente correto mas feio).
- [ ] Renomear `arg0` / `local_0` a partir de `[rbp+0x10]` / `[rbp-4]`.
- [ ] `doxreveng default <binário>` como atalho do `defaultier` (mencionado no
       `09_estrategia_artificial.md`).
- [ ] Cobertura de teste automatizado: rodar os 4 fixtures e comparar com `*_expected.c`.

---

## 6. Referência cruzada

- Estratégia de binários artificiais: `tests/fixtures/patterns/` +
  `doxoade/tools/rev_eng/09_estrategia_artificial.md` (na raiz de `rev_eng`,
  não em `src/`).
- Convenção de "deuses" do projeto (Zeus/Poseidon/Hades/...): ver
  `reveng_llm.xml` no mesmo diretório.

---

> Se você é novo aqui: rode **`bin\doxreveng.exe doctor <algum.exe>`** primeiro.
> Se o `doctor` passa, o `defaultier` provavelmente também. Se falha, a mensagem
> `[FAIL]` do doctor já te diz qual módulo quebrou.
````

---

## Por que `dirty.md` e não README

- **README** promete contrato. `dirty.md` documenta *o que a gente fez*.
- Aceita `TODO`, aceita "isso quebrou uma vez", aceita link morto.
- Quando um comando virar estável, ele **promove** pra README (ou pra um `--help` decente). O `dirty.md` fica como rascunho eterno.
- Convenção comum em projetos de RE (radare2 tem `doc/`, Ghidra tem `docs/` mas o pessoal vive em gists — `dirty.md` é a versão gist versionada).

---

## Comandos usados no desenvolvimento

doxoade metal build --target doxreveng
doxoade intelligence -ai -s -nd -ns -nc doxoade\tools\rev_eng\ -g -o reveng

---

# dirty.md — caderno de campo do `doxreveng`
> Anotações **cruas** de comandos que funcionam hoje.
> Não é doc oficial. Não é bonito. É o que sobra quando a gente esquece.
> Atualize sempre que descobrir um flag nova ou um caso de uso novo.

Última revisão: 2026-11-19 (Defaultier estruturado funcionando — `--structured` reconstrói if/while a partir do DominatorTree)

---

## 0. Build

O binário sai em `doxoade/tools/rev_eng/bin/doxreveng.exe`.

```bash
# build normal (usa o orquestrador de fundição)
doxoade metal build --target doxreveng

# quando precisar rebuildar o Capstone junto (backend alternativo)
# (hoje não está no build padrão — ver `include/decoder_backend.h`)
#   -DHAVE_CAPSTONE
```

Saída típica (última run, ~32s):
```
[*] Fundição Alvo: doxreveng
⚡ [BYPASS] Sotéria desativada.
✔ Fundição concluída com sucesso: doxreveng.exe
[metal_build] ✔ Sucesso em 32.875s
```

**Gotcha:** o `doxreveng.exe` **não está no PATH**. Use caminho relativo:
```bash
doxoade\tools\rev_eng\bin\doxreveng.exe ...
```
(ou adiciona `doxoade\tools\rev_eng\bin` no `%PATH%` uma vez e esquece)

---

## 1. Comandos que existem hoje

### `defaultier` — descompilar uma função (ou todas)

Sintaxe:
```bash
doxreveng.exe defaultier <binário> [--func <nome>] [--comments] [--structured]
```

Flags (ver `include/defaultier.h::DefaultierOptions`):

| Flag             | O que faz |
|------------------|-----------|
| `--func N`       | descompila só a função chamada `N` (por nome do símbolo ou `0xVA`) |
| `--comments`     | inclui um `/* 0x...: mnemônico op_str */` por instrução |
| `--structured`   | **ativo desde 2026-11-19**: usa o `structure.c` para reconstruir `if/else` e `while` a partir do DominatorTree, em vez de emitir `goto` cru |

#### Exemplos reais (usados no desenvolvimento do Defaultier)

```bash
# decompila a função `classify` do binário `pattern_if_O0.exe`
bin\doxreveng.exe defaultier tests\fixtures\patterns\pattern_if_O0.exe --func classify

# mesma coisa, com rastro de cada instrução em comentário
bin\doxreveng.exe defaultier tests\fixtures\patterns\pattern_if_O0.exe --func classify --comments

# loop while simples
bin\doxreveng.exe defaultier tests\fixtures\patterns\pattern_while_O0.exe --func loop_simple

# loop do/while (o JCC dá "loop back" pro próprio bloco — self-loop)
bin\doxreveng.exe defaultier tests\fixtures\patterns\pattern_while_O0.exe --func loop_do_while

# 🚀 NOVO: modo estruturado (reconstrói if/while)
bin\doxreveng.exe defaultier degrau0_O0_g.exe --func process --structured
bin\doxreveng.exe defaultier degrau0_O0_g.exe --func parse_args --structured
```

#### Saída esperada — modo goto (padrão, semanticamente correto)

```c
/* parse_args @ 0x1400013b1 */
int32_t parse_args(void)
{
  block_0: /* 0x1400013b1 */
    /* 0x1400013b1: push rbp */
    ...
  block_9: /* 0x14000144e */
    /* 0x14000144e: mov eax, dword ptr [rbp - 4] */
    /* 0x140001451: cmp eax, dword ptr [rbp + 0x10] */
    /* 0x140001454: jl 0x1400013d7 */
    if (eax < dword ptr [rbp + 0x10]) goto block_1; else goto block_10;
  ...
  block_8: /* 0x14000144a */
    /* 0x14000144a: add dword ptr [rbp - 4], 1 */
    goto block_9;
  ...
}
```

#### Saída esperada — modo `--structured` (legível, mas com limites)

```c
/* process @ 0x14000145d (structured) */
int32_t process(void)
{
    /* block_0 */
    /* 0x14000145d: push rbp */
    ...
    if (qword ptr [rbp - 0x18] != 0) {
        /* block_4 */
        ...
        if (dword ptr [rbp + 0x10] == 2) {
            /* block_12 */
            ...
        } else {
            if (dword ptr [rbp + 0x10] > 2) {
            } else {
                if (dword ptr [rbp + 0x10] == 0) {
                    /* block_10 */
                    ...
                } else {
                    if (dword ptr [rbp + 0x10] == 1) {
                        /* block_11 */
                        ...
                    }
                }
            }
        }
    } else {
        /* block_3 */
        ...
    }
}
```

**O switch do `process` virou cascata de `if/else` aninhados** — isso é correto para `-O0`, porque o GCC não gera jump table nesse modo. Com `-O2`, o `patterns.c` deveria detectar a jump table e o `structure.c` poderia emitir um `switch` real (TODO).

#### ⚠️ Limites conhecidos do modo `--structured`

Testado em `parse_args` (loop com `return -1` dentro + `i++` no final):

```c
while (eax < dword ptr [rbp + 0x10]) {
    ...
    if (eax != 0) {
    } else {
        /* block_3 */ *mode = 1;
        /* block_8 */ i++;   // ← ERRADO! está dentro do else
    }
    ...
    return 0;                // ← ERRADO! dentro do loop
}
```

O `structure.c` **não lida bem** com:
- **Loops com múltiplos exits** (`break`, `return` dentro do corpo)
- **Incremento de loop** fora do body principal (padrão `for` clássico)
- **Early returns** que escapam do loop

**Regra prática:**
- Modo goto (padrão): **100% semanticamente correto**, feio
- Modo `--structured`: **legível para if/while simples**, impreciso em loops complexos

Use `--structured` para **visualização rápida**. Use o modo padrão para **análise precisa**.

---

### `doctor` — bateria de testes internos

```bash
bin\doxreveng.exe doctor <binário-alvo>
```

Roda `[BUILD]`, `[FILE READER]`, `[PE PARSER]`, `[DECODER]`, `[CFG]`,
`[SYMBOLS]`, `[FUNCTIONS]`, `[PATTERNS]`, `[XREF]`, `[DOMINATORS]`.

Ideal pra colar num binário qualquer e ver o que quebra antes de abrir o `defaultier`.

**Gotcha:** `[PATTERNS]` exige `HAVE_CAPSTONE`; sem isso ele cai em `WARN` e não falha o teste (de propósito).

**Saída típica do `degrau0_O0_g.exe`:**
```
[FUNCTIONS] 150 funções identificadas (32 chamadas externas)
[PATTERNS]  150 funções analisadas
            fp=4 canary=1 tail=10 switch=0 leaf=72
[XREF]      1465 referências
            calls=269 jmps=299 jccs=641 rips=256 abs=0
[DOMINATORS] 1/1653 blocos alcançáveis
             15 loop(s) detectado(s)
```

---

### `preflight` — checagem mínima antes de operação

```bash
bin\doxreveng.exe preflight <binário> <operaçao>
```

Assinatura em `include/doctor.h::preflight_run`. Ainda embrionário — serve pra
recusar binário obviamente inválido antes do disasm.

---

## 2. Fluxo de teste que usamos pra desenvolver

Ordem recomendada (peguei no tranco):

1. **Construir o binário de padrão** (a partir dos `.c` de `tests/fixtures/patterns/`):
```bash
doxoade metal build --target pattern_if_O0
doxoade metal build --target pattern_if_O2
doxoade metal build --target pattern_if_O2_s
```

2. **Doctor rápido** pra ver se o parser PE/CFG aceita o fixture:
```bash
bin\doxreveng.exe doctor tests\fixtures\patterns\pattern_if_O0.exe
```

3. **Defaultier** na função alvo, primeiro sem `--structured`, depois com.

4. **Comparar com o gabarito** (`pattern_*_expected.c` — ver `09_estrategia_artificial.md`).

Prioridade de fixtures (do doc de estratégia):

| Padrão    | -O0 | -O2 | -O2 -s | Prioridade |
|-----------|-----|-----|--------|------------|
| if        | ✅  | ✅  | ✅     | ALTA       |
| while     | ✅  | ✅  | ✅     | ALTA       |
| for       | ✅  | ✅  | ✅     | ALTA       |
| switch    | ✅  | ✅  | ✅     | ALTA       |
| nested    | ✅  | ✅  | ✅     | MÉDIA      |
| mixed     | ✅  | ✅  | ✅     | MÉDIA      |
| goto      | ✅  | ⚠️  | ⚠️     | BAIXA      |
| recursive | ✅  | ✅  | ✅     | MÉDIA      |
| fallthrough| ✅ | ⚠️  | ⚠️     | BAIXA      |

---

## 3. Estrutura do projeto (mapa rápido pra novato)

```
doxoade/tools/rev_eng/
├── bin/
│   └── doxreveng.exe           ← o binário. NÃO está no PATH.
├── include/                    ← headers (1 por módulo)
│   ├── file_reader.h           ← leitura mmap/read do arquivo
│   ├── pe_parser.h             ← parse do PE (sections, imports, symbols) → PreIR
│   ├── pre_ir.h                ← IR intermediária entre parser e disasm
│   ├── decoder.h               ← DecodedInsn (decode "nativo")
│   ├── decoder_backend.h       ← DecodeMode + backend Nativo vs Capstone
│   ├── disasm.h                ← InsnList, disasm_collect, disasm_range
│   ├── cfg.h                   ← BasicBlock, CFG, cfg_build
│   ├── dominators.h            ← DominatorTree, dom_compute
│   ├── functions.h             ← FunctionEntry, FunctionList (detecção)
│   ├── patterns.h              ← flags (FP, CANARY, TAILCALL, SWITCH, LEAF)
│   ├── xref.h                  ← cross-references (calls, jmps, rip-rel)
│   ├── defaultier.h            ← o descompilador (goto + structured)
│   ├── structure.h             ← AST simplificada (if/while/do-while)
│   └── doctor.h                ← testes internos + preflight
├── src/
│   └── (implementações correspondentes, incluindo structure.c)
├── tests/
│   └── fixtures/patterns/      ← os .c e .exe (padrões artificiais)
└── dirty.md                    ← você está aqui
```

Pipeline de uma invocação `defaultier`:
```
file_reader_open → pe_parse (→ PreIR) → disasm_collect (→ InsnList)
→ cfg_build (→ CFG) → functions_build (→ FunctionList)
→ dom_extract_function (sub-CFG por função)
→ dom_compute (DominatorTree)
→ defaultier_decompile_function
   └── se --structured: structure_build (→ StructuredFunc) → emit_stmt
   └── senão: emissão direta com goto
```

---

## 4. Pegadinhas conhecidas (coisas que já quebraram uma vez)

- **`succ[0]` vs `succ[1]`**: ver seção 1. Inverter quebra todo `if`.
- **`fe->name` pode ser NULL**: em binário stripped. `strcmp` sem checar = crash. Já corrigido em `defaultier_run`.
- **`-O2 -s` (stripped)**: símbolos somem, então `--func <nome>` só funciona se o nome aparecer na tabela de import/export ou em strings. Sem símbolo, chame sem `--func` (decompila todas).
- **`decoder_backend.c` sem `#include <stdlib.h>`**: `strtoull` quebra em GCC/Clang modernos (`-Werror=implicit-function-declaration`). Não quebra em MSVC, então passa despercebido.
- **`disasm.c::fmt_operands` recebe `fr` e não usa**: gera `-Wunused-parameter`. Adicionar `(void)fr;` ou remover o parâmetro.
- **`cfg_build` ignora salto pra meio de bloco**: se um `JCC/JMP` cair em offset no meio de um bloco, `find_block_by_start` retorna -1 e a aresta some. TODO: usar busca por `[start_va, end_va)`.
- **`structure.c` e loops com múltiplos exits**: o `find_join` calcula o merge point de um `if`, mas não identifica `break`/`return` dentro do loop. Resultado: o body do `while` inclui código que deveria estar fora. **Use o modo goto pra análise precisa de loops complexos.**
- **`structure.c` e `switch`**: ainda não reconhece jump tables. O `switch` do `process` vira cascata de `if/else` (correto semanticamente em `-O0`, mas feio). TODO: integrar com `patterns.c` (FUNC_FLAG_SWITCH).

---

## 5. TODO curto (o que está no forno)

- [ ] `--raw` de verdade no defaultier (hoje é flag morta).
- [ ] `structure.c`: reconhecer `switch` a partir de jump tables (integrar com `FUNC_FLAG_SWITCH`).
- [ ] `structure.c`: loops com múltiplos exits (break/return dentro do corpo).
- [ ] Renomear `arg0` / `local_0` a partir de `[rbp+0x10]` / `[rbp-4]`.
- [ ] `doxreveng default <binário>` como atalho do `defaultier` (mencionado no `09_estrategia_artificial.md`).
- [ ] Cobertura de teste automatizado: rodar os 4 fixtures e comparar com `*_expected.c`.
- [ ] `structure.c`: detectar `for` canônico (while + contador linear) e emitir `for (init; cond; step)`.

---

## 6. Referência cruzada

- Estratégia de binários artificiais: `tests/fixtures/patterns/` + `doxoade/tools/rev_eng/09_estrategia_artificial.md` (na raiz de `rev_eng`, não em `src/`).
- Convenção de "deuses" do projeto (Zeus/Poseidon/Hades/...): ver `reveng_llm.xml` no mesmo diretório.
- **Plano geral do projeto**: `studys/rev_eng/00_plano.md` (Fases 1-5 concluídas, Fase 6 em andamento, 7-8 planejadas).

---

> Se você é novo aqui: rode **`bin\doxreveng.exe doctor <algum.exe>`** primeiro.
> Se o `doctor` passa, o `defaultier` provavelmente também. Se falha, a mensagem
> `[FAIL]` do doctor já te diz qual módulo quebrou.
>
> Para visualização rápida, use `--structured`. Para análise precisa, use o modo padrão (goto).

---

## 2026-11-19 — Fase 6: Defaultier estruturado (if/while) funcionando

**Contexto:** Fase 5 (CFG + dominadores + patterns + xref) fechada. Faltava provar
que o `DominatorTree` era *útil* — não só um número bonito no `doctor`.

### O que aconteceu

- `18:59` — fundição OK (`28.281s`). `doctor` no `degrau0_O0_g.exe`: todos os testes passam.
  - 6239 instruções / 1648 blocos / 2089 arestas
  - 150 funções (32 externas), 950 símbolos
  - patterns: `fp=4 canary=1 tail=10 switch=0 leaf=72`
  - xrefs: 1465 (`calls=269 jmps=299 jccs=641 rips=256`)
  - **15 loops detectados** ← este número era a aposta da Fase 5
- `19:0x` — `defaultier --func process` (modo goto): output completo, semanticamente fiel.
- `19:16` — fundição com o desvio `opts->structured_mode` ligado (`32.875s`).
- `19:1x` — `defaultier --func process --structured`: **if/else aninhados corretos**.
- `19:2x` — `defaultier --func parse_args --structured`: **while detectado**, mas semântica quebrada.

###Resultado: o que o `structure.c` provou

| Caso | Fixture / função | Estrutura esperada | Saiu? |
|------|------------------|--------------------|-------|
| if/else encadeado | `process` | cascata de if/else | ✅ correto |
| if dentro de if | `process` | aninhamento | ✅ correto |
| while (header com JCC pra frente) | `parse_args` | `while (cond) { }` | ✅ forma correta |
| loop com early return | `parse_args` | return -1 fora do body | ❌ engolido pelo loop |
| incremento de `for` | `parse_args` | `i++` no fim da iteração | ❌ caiu dentro de um `else` |

**Diagnóstico do bug do `parse_args`:** o cálculo de join point não distingue
*merge interno ao loop* de *exit do loop*. Os blocos `block_7` (return -1) e
`block_10` (return 0) são exits; `block_8` (`add [rbp-4], 1`) é o latch/back-edge.
O estruturador tratou todos como corpo linear.

### Decisão de projeto (importante)

O modo goto **não é um fallback vergonhoso**, é o modo *correto*.
O `--structured` é um **facilitador de visualização**, não um descompilador confiável.
Isso está alinhado com o propósito original do Defaultier: ser lente, não oráculo.

Frase que resume o dia: *"o goto é feio e verdadeiro; o structured é bonito e às vezes mente."*

### Surpresas

1. **`switch` em `-O0` não gera jump table.** O `process` tem `switch(mode)` no C,
   mas o GCC -O0 emite cadeia de `cmp`/`je`. Então `switch=0` no `doctor` está
   **certo**, não é bug do `patterns.c`. O estruturador devolver if/else é fiel
   ao binário, não ao fonte. Bom lembrete: *decompilar ≠ recuperar o fonte*.
2. **`_matherr` cuspiu 6 vezes o mesmo `block_0`.** O `jmp rax` (jump table
   indirect) faz o emitter entrar em loop de repetição. Bug de emissão, não de CFG.
   Anotado no TODO.
3. **`main` e `__main` repetem o `block_0` no fim.** Mesmo sintoma, mesma causa raiz
   provável: iteração sobre blocos sem marcar visitado quando há tail/indirect.

### Artefatos

- `dirty.md` revisado (flags, trade-offs, pegadinhas novas).
- `09_fase6_defaultier.md` criado (documento da fase).

### Próximo (ordem decidida: C → D → A → B)

- **D**: renomeação `arg_N` / `local_N` a partir de `[rbp±off]`.
- **A**: fixtures artificiais (`pattern_if/while/for/switch`) + gabaritos.
- **B**: `structure.c` — exits múltiplos, `for` canônico, jump table.

---

## 2026-11-19 — Etapa B: Melhorias no structure.c (em andamento)

### Contexto
Após validar os fixtures artificiais (Etapa A), atacamos as limitações do `structure.c`:
1. Loops com múltiplos exits (early returns, breaks)
2. Detecção de `for` canônico
3. Reconhecimento de `switch` via jump tables

### O que aconteceu

**Teste 1: Detecção de `for` canônico** ✅
- Implementada heurística: se o último bloco do corpo do loop contém `inc`/`add`/`dec` e pula de volta pro header, marca como `is_for`.
- Output do `report --structured`:
  ```c
  while (dword ptr [rbp - 4] <= 2) { /* for-like pattern */
      /* body */
      add dword ptr [local_1], 1
  }
  ```
- **Status:** Funcionando. O comentário `/* for-like pattern */` aparece corretamente.

**Teste 2: Loops com múltiplos exits** ❌
- Implementada função `is_loop_exit_block` para detectar quando um bloco dentro do loop tem sucessores fora dele.
- Output do `parse_args --structured`:
  ```c
  while (eax < dword ptr [rbp + 0x10]) {
      /* body */
      return 0;  // ← ERRADO! ainda dentro do loop
  }
  ```
- **Diagnóstico:** A lógica de `is_loop_exit_block` não está identificando corretamente os exits. O `return 0` (block_10) e `return -1` (block_7) deveriam estar fora do loop.
- **Causa raiz:** A verificação `!dom_dominates(dt, h, s)` não é suficiente. Precisa verificar **cada sucessor individualmente** e retornar exit se **qualquer** sucessor estiver fora do loop.
- **Correção aplicada:** Nova versão de `is_loop_exit_block` que itera sobre todos os sucessores e retorna 1 se qualquer um não for dominado pelo header.

### Próximos passos

1. **Validar correção do `is_loop_exit_block`** — rodar `parse_args --structured` novamente.
2. **Reconhecimento de `switch` via jump tables** — integrar com `FUNC_FLAG_SWITCH`.
3. **Preparar base para conversão assembly→C robusta** (Fase 7):
   - Análise de tipos (data flow)
   - Recuperação de structs
   - Constant propagation

---

- **Modo goto é semanticamente correto** (desde 2026-11-19, após B4).
  O bug de iteração além de `rpo[count]` foi corrigido. Cada bloco é emitido
  exatamente 1×. O modo goto é a referência de verdade.
- **Modo `--structured` com fallback honesto** (desde 2026-11-19, após B0).
  Se o estruturador não reconhece o padrão, emite `/* DEFAULTIER_FALLBACK: <motivo> */`
  seguido do corpo goto. Nunca mais saída vazia.


---

```bash
:: Opção 1: Caminho relativo com .\
.\doxoade\tools\rev_eng\bin\doxreveng.exe defaultier doxoade\tools\rev_eng\exp\fixtures\hostname.exe --func 0x140001008 --structured

:: Opção 2: Caminho absoluto
doxoade\tools\rev_eng\bin\doxreveng.exe defaultier doxoade\tools\rev_eng\exp\fixtures\hostname.exe --func 0x140001008 --structured

:: Opção 3: Setar variável BIN corretamente
set BIN=doxoade\tools\rev_eng\bin\doxreveng.exe
%BIN% defaultier doxoade\tools\rev_eng\exp\fixtures\hostname.exe --func 0x140001008 --structured

:: 1. hostname.exe - condição de flag (jns)
.\doxoade\tools\rev_eng\bin\doxreveng.exe defaultier doxoade\tools\rev_eng\exp\fixtures\hostname.exe --func 0x140001008 --structured
:: 2. pattern_if_O0.exe - regressão (não pode mudar)
.\doxoade\tools\rev_eng\bin\doxreveng.exe defaultier doxoade\tools\rev_eng\exp\fixtures\patterns\pattern_if_O0.exe --func classify --structured
:: 3. pattern_for_O0.exe - regressão (não pode mudar)
.\doxoade\tools\rev_eng\bin\doxreveng.exe defaultier doxoade\tools\rev_eng\exp\fixtures\patterns\pattern_for_O0.exe --func for_canonical --structured
```

# dirty.md — estado vigente

Última revisão: 2026-11-23

> Este arquivo é caderno de campo. Pode conter histórico duplicado abaixo.
> O bloco acima é a verdade operacional mais recente.

## Build

```bat
doxoade metal build --target doxreveng
```

Binário real:

```bat
.\doxoade\tools\rev_eng\bin\doxreveng.exe
```

**Gotcha Windows CMD:** não use `#` como comentário. Use `::`.

**Gotcha shell:** use barras invertidas ou `.\` para executar binário local.
Evite:

```bat
doxoade/tools/rev_eng/bin/doxreveng.exe ...
```

Prefira:

```bat
.\doxoade\tools\rev_eng\bin\doxreveng.exe ...
```

---

## Defaultier — comandos úteis

```bat
set BIN=.\doxoade\tools\rev_eng\bin\doxreveng.exe
set FX=doxoade\tools\rev_eng\exp\fixtures\degrau0_O0_g.exe

%BIN% defaultier %FX% --func process
%BIN% defaultier %FX% --func process --structured
%BIN% defaultier %FX% --func parse_args --structured
```

### Modo goto

- É o modo de referência.
- Após B4, não deve duplicar blocos alcançáveis.
- Usa `arg_N` / `local_N` quando reconhece `[rbp±off]`.

### Modo `--structured`

- Se reconhece o padrão, emite `if`, `while`, `do while` ou `for` placeholder.
- Se não reconhece, emite:

```c
/* DEFAULTIER_FALLBACK: motivo */
```

e cai no modo goto.

**Nunca deve retornar só os `#include`.**

---

## Estado das features

| Feature | Estado |
|---|---|
| `arg_N` / `local_N` | DONE |
| fallback honesto do structured | DONE |
| blocos duplicados no goto | DONE |
| `for (/* init */; cond; /* step */)` | DONE |
| `jns/js` com sujeito correto | DONE |
| `call` como condição falsa | DONE |
| switch jump table | TODO |
| break/return em loops | TODO |
| validação semântica dos fixtures | TODO |

---

## Testes reais que passaram

### Condição de flag em Windows real

```bat
.\doxoade\tools\rev_eng\bin\doxreveng.exe defaultier doxoade\tools\rev_eng\exp\fixtures\hostname.exe --func 0x140001008 --structured
```

Trecho esperado:

```c
if (eax >= 0) {
```

### Regressão artificial: if

```bat
.\doxoade\tools\rev_eng\bin\doxreveng.exe defaultier doxoade\tools\rev_eng\exp\fixtures\patterns\pattern_if_O0.exe --func classify --structured
```

Trecho esperado:

```c
if (dword ptr [rbp + 0x10] <= 0) {
```

### Regressão artificial: for placeholder

```bat
.\doxoade\tools\rev_eng\bin\doxreveng.exe defaultier doxoade\tools\rev_eng\exp\fixtures\patterns\pattern_for_O0.exe --func for_canonical --structured
```

Trecho esperado:

```c
for (/* init */; eax < dword ptr [rbp + 0x10]; /* step */) {
```

---

## Ciclo de teste adotado

```text
feature -> artificial -> real -> problemas reais -> correção -> regressão
```

Binários reais atuais:

```bat
.\doxoade\tools\rev_eng\bin\doxreveng.exe defaultier doxoade\tools\rev_eng\exp\fixtures\hostname.exe --structured
.\doxoade\tools\rev_eng\bin\doxreveng.exe defaultier doxoade\tools\rev_eng\exp\fixtures\where32.exe --structured
```

**Cuidado:** esses dumps podem ter milhares de linhas. Para análise dirigida, use `--func 0xVA`.

---

## Problemas reais conhecidos

### `where32.exe`: dados como código

`sub_401000` parece começar em dados/tabela, não função real.
Sintoma:

```c
add byte ptr [eax], al
add byte ptr [eax], al
...
```

Registrado como P3 no `taskier.md`.

### Output grande

Binários reais geram muitas funções. Usar filtro por VA ou função.
Registrado como P4.

---

## Nota técnica importante: CALL não seta flags

Durante P1, o problema era `jns`.
O caso real observado tinha:

```asm
test eax, eax
jns ...
```

O debug confirmou `FS_TEST`.

Portanto:
- `jns` virou `eax >= 0`;
- sujeito veio do primeiro operando de `test`;
- não afirmar que `call` seta flags em x86.

Se houver heurística `FS_CALL`, ela deve ser documentada como inferência de retorno, não como verdade arquitetural.
