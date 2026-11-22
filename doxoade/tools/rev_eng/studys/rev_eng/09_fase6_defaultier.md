# Fase 6 — Defaultier: do CFG ao pseudo-C

Status: **funcional com limites conhecidos** (2026-11-19)
Pré-requisito: Fase 5 (CFG, DominatorTree, FunctionList, patterns, xref)

---

## 1. Propósito (leia isto antes de reclamar do output)

O Defaultier **não é um descompilador de produção**. Ele existe para três coisas:

1. **Provar que o pipeline é coerente.** Se `cfg_build` ou `dom_compute` estiverem
   errados, o pseudo-C sai absurdo. O Defaultier é o teste de ponta-a-ponta do motor.
2. **Ser lente de inspeção.** Um humano olha o output e entende a estrutura de
   controle do binário sem ler 400 linhas de assembly.
3. **Ser o gabarito comparável.** Nos fixtures artificiais, sabemos o C original.
   O Defaultier nos dá algo pra diffar contra ele.

Non-goals desta fase: recuperar tipos, nomes reais de variáveis, structs,
expressões idiomáticas, ou código recompilável.

---

## 2. Os dois modos

### 2.1 Modo goto (padrão)

Emissão direta: um label por bloco básico, um comentário por instrução,
e o terminador do bloco vira `if (...) goto X; else goto Y;` ou `goto X;`.

- **Semântica: preservada.** É uma transcrição 1:1 do CFG.
- **Legibilidade: média.** Mas os labels são estáveis (`block_N`), então dá pra
  seguir o fluxo com o olho.
- **Quando usar:** sempre que a precisão importar. É o modo de referência.

### 2.2 Modo `--structured`

Constrói uma árvore de statements a partir do DominatorTree e emite C aninhado.

- **Semântica: preservada apenas nos padrões reconhecidos.**
- **Legibilidade: alta.**
- **Quando usar:** leitura rápida de funções com if/while simples.

**Contrato do modo estruturado:** ele *nunca* deve inventar estrutura. Se não
reconhecer o padrão, deve cair no goto com um comentário
`/* DEFAULTIER_FALLBACK: <motivo> */`. Hoje ele às vezes estrutura *demais*
(ver §4.2) — isso é um bug, não uma feature.

---

## 3. Pipeline

```
file_reader_open
  └─ pe_parse            → PreIR (sections, imports, symbols)
      └─ disasm_collect  → InsnList
          └─ cfg_build   → CFG (BasicBlock + arestas)
              └─ functions_build       → FunctionList
                  └─ dom_extract_function  → sub-CFG da função
                      └─ dom_compute       → DominatorTree
                          └─ defaultier_decompile_function
                              ├─ structured_mode ? → estrutura → emit recursivo
                              └─ senão             → emit linear com goto
```

O ponto de decisão fica logo após a validação de ponteiros nulos, antes de
qualquer `fprintf`. Assim o modo goto permanece intocado quando a flag está
desligada — regressão zero no caminho antigo.

---

## 4. Resultados experimentais

Binário: `exp/fixtures/degrau0_O0_g.exe` (MinGW GCC 13.2.0, `-O0`, com símbolos).

### 4.1 `process` — if/else ✅

O C original tem `switch(mode)` com 4 casos. Em `-O0` o GCC emite cadeia de
`cmp`/`je`, **sem jump table**. O Defaultier estruturado devolveu:

```c
if (dword ptr [rbp + 0x10] == 2) {
    ...
} else {
    if (dword ptr [rbp + 0x10] > 2) {
    } else {
        if (dword ptr [rbp + 0x10] == 0) { ... }
        else {
            if (dword ptr [rbp + 0x10] == 1) { ... }
            else { ... }
        }
    }
}
```

**Isto está correto.** É fiel ao binário. Não é fiel ao fonte, e não precisa ser.
Lição: o alvo da comparação é o *binário*, não o `.c` que o gerou.

Observado: o bloco `>` (default, `return -1`) saiu vazio `{ }` mas o corpo apareceu
depois, no nível do pai. Indica que o join point daquele ramo específico foi
calculado um nível acima. Cosmético neste caso, mesma raiz do bug de §4.2.

### 4.2 `parse_args` — while com exits múltiplos ❌

C original (simplificado):

```c
for (int i = 1; i < argc; i++) {
    if      (strcmp(argv[i], "-v") == 0) *mode = MODE_VERBOSE;
    else if (strcmp(argv[i], "-q") == 0) *mode = MODE_QUIET;
    else                                  return -1;
}
return 0;
```

Mapa real dos blocos (extraído do modo goto):

| Bloco | VA | Papel |
|-------|-----|-------|
| 0 | 0x1400013b1 | prólogo, `*mode=0`, `i=1`, jmp pro header |
| 9 | 0x14000144e | **header**: `cmp i, argc` / `jl` |
| 1 | 0x1400013d7 | `strcmp(argv[i], "-v")` |
| 2 | 0x1400013fd | `test eax,eax` / `jne` |
| 3 | 0x140001401 | `*mode = 1` |
| 4 | 0x14000140d | `strcmp(argv[i], "-q")` |
| 5 | 0x140001433 | `test eax,eax` / `jne` |
| 6 | 0x140001437 | `*mode = 2` |
| 7 | 0x140001443 | **exit**: `eax = -1`, jmp epílogo |
| 8 | 0x14000144a | **latch**: `i++`, back-edge pro 9 |
| 10 | 0x140001456 | **exit normal**: `eax = 0` |
| 11 | 0x14000145b | epílogo |

O estruturador acertou o `while (i < argc)` e a forma geral, mas:

- colocou o latch (`block_8`) dentro do `else` do primeiro `if`;
- engoliu `block_7` (return -1) e `block_10` (return 0) no corpo do loop.

**Causa raiz:** o cálculo de join point usa "primeiro ponto de convergência"
sem classificar os sucessores como *interno ao loop* / *exit do loop* / *latch*.
Num loop com early return, o conjunto de exits não é unitário, e o algoritmo
atual assume que é.

**Correção prevista (Fase B):** antes de estruturar o corpo, particionar os
blocos do loop em:
- `latch` — tem back-edge pro header (aqui, `block_8`);
- `exits` — alcançam o epílogo sem passar pelo header (`block_7`, `block_10`);
- `body` — o resto.

Emitir exits como `break` / `return` explícitos e o latch no fim do corpo.
Só depois disso tentar reconhecer `for` canônico.

### 4.3 Bugs de emissão observados (independentes do estruturador)

- `_matherr`: `block_0` repetido 6× no output. Tem `jmp rax` (indirect).
- `main`, `__main`: `block_0` repetido no fim.

Hipótese: o iterador de blocos não marca visitado quando o terminador é
indirect/tail, e reprocessa. **Verificar antes de culpar o `structure.c`** —
acontece no modo goto também, logo é do emitter ou do `dom_extract_function`.

---

## 5. Critérios de aceitação da Fase 6

| # | Critério | Estado |
|---|----------|--------|
| 1 | Modo goto preserva todos os blocos e arestas do sub-CFG | ✅ |
| 2 | Modo goto não crasha em símbolo NULL (stripped) | ✅ |
| 3 | if/else simples estrutura corretamente | ✅ |
| 4 | if/else aninhado estrutura corretamente | ✅ (com cosmético pendente) |
| 5 | while simples estrutura corretamente | ✅ |
| 6 | loop com exit múltiplo estrutura corretamente | ❌ (Fase B) |
| 7 | estruturador cai em fallback quando não reconhece | ⚠️ parcial |
| 8 | nenhum bloco emitido em duplicata | ❌ (§4.3) |

**Fase 6 considerada entregue em 6/8.** Os itens 6 e 8 são carried-over
explícitos, não bloqueiam o avanço para D/A.

---

## 6. Como reproduzir

```bash
doxoade metal build --target doxreveng

set BIN=doxoade\tools\rev_eng\bin\doxreveng.exe
set FX=doxoade\tools\rev_eng\exp\fixtures\degrau0_O0_g.exe

%BIN% doctor %FX%
%BIN% defaultier %FX% --func process
%BIN% defaultier %FX% --func process --structured
%BIN% defaultier %FX% --func parse_args
%BIN% defaultier %FX% --func parse_args --structured
```

Regra de bolso: **diffar sempre o `--structured` contra o goto da mesma função.**
Se as duas versões não descrevem o mesmo fluxo, o structured mentiu.

---

## 7. Carry-over

- → **D**: `arg_N` / `local_N` a partir de `[rbp±off]`.
- → **A**: fixtures `pattern_if/while/for/switch` em `-O0/-O2/-O2 -s` + gabaritos.
- → **B**: exits múltiplos, `for` canônico, jump table via `FUNC_FLAG_SWITCH`.
- → bug de emissão duplicada (§4.3) — investigar junto com B.
