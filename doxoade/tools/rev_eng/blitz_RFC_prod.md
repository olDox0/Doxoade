Essa conexão estratégica une duas frentes fundamentais do projeto.

---

### 1. Leitura Rápida da Varredura do `diagnose`

Antes de entrar na alocação da pesquisa, observe o que a varredura do `diagnose --auto` revelou:
1. **O bug do charmap foi erradicado:** Nenhuma exceção de codificação ocorreu no Windows.
2. **O problema real foi isolado:** `structure.c` foi identificado com precisão cirúrgica na Causa #1 (a definição na linha 171 chamando `is_loop_header`, `block_has_self_edge`, `structure_loop` e `arena_alloc` antes de suas declarações).
3. **O ruído nos outros 4 arquivos (`disasm.c`, `dominators.c`, `main.c`, `pre_ir.c`):** As funções apontadas (`snprintf`, `fprintf`, `fputc` e `dom_free`) são da **libc** ou de headers incluídos (`dominators.h`), não funções locais sem protótipo. Uma simples lista de exclusão de funções padrão da biblioteca C e de headers de interface reduzirá esses 4 arquivos para `✔ OK`, deixando apenas `structure.c` como anomalia verdadeira.

---

### 2. Por que Alocar `reveng` como Produção do `retro-forward`?

Na documentação da pesquisa (`blitz_plano_x00.md` e `BLITZPLAN_X03.md`), a busca central sempre foi por um **Objeto de Produção** que atendesse aos 6 critérios:
- **C1 (Real):** Problema autêntico, não brinquedo de laboratório.
- **C2 (Controlado):** Escopo delimitado e mensurável.
- **C3 (Domesticável):** Falsos positivos geram ajuste de regra, não reescrita do motor.
- **C4 (Reversível):** Leitura sem mutação destrutiva.
- **C5 (Observável):** W5 completo (quem, onde, o que, quando, por quê).
- **C6 (Pequeno/Escalável):** Cabe na memória de trabalho do desenvolvedor.

O `reveng` é o melhor objeto de produção para a pesquisa por duas razões estruturais:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   A PONTE SIMBIÓTICA (RFC ↔ REVENG)                    │
├───────────────────────────────────┬────────────────────────────────────┤
│ EIXO A: META-AUDITORIA DO CÓDIGO  │ EIXO B: O NÚCLEO DE DECOMPILAÇÃO   │
│ (A Pesquisa analisando o RevEng)  │ (A Pesquisa dentro do RevEng)      │
├───────────────────────────────────┼────────────────────────────────────┤
│ O motor de inferência (Q00–Q06)   │ Descompilar assembly para C é, por │
│ audita as fontes C de reveng:     │ definição, dedução simbólica:      │
│  - Ordem de declaração            │  - Fatos: nós, arestas, JCC, flags │
│  - Duplicações e acoplamentos     │  - Regras: if/else, loops, switch  │
│  - Smells e violações             │  - Retração: if/else vira switch   │
│  - Diagnóstico guiado de build    │  - Explain: why_not um loop virou  │
│                                   │    for canônico ou while           │
└───────────────────────────────────┴────────────────────────────────────┘
```

---

### 3. O Casamento Arquitetural: Onde o RFC Resolve os Gargalos do RevEng

No `reveng`, você atingiu exatamente os limites clássicos da **lógica procedural em C**:
- No `structure.c`, tentar reconhecer `if/else`, `while`, loops com múltiplos exits (`parse_args`) e jump tables de `switch` via procedural gera árvores de `if (blk->succ_count == 2)` repletas de condicionais frágeis e efeitos colaterais.
- Um pequeno ajuste em `structure_block` causa quebras de compilação, blocos duplicados ou supressão de ramos.

Já a pesquisa `retro_forward` possui comprovados:
1. **Unificação e Triplas (P20 / C3):** Representa fluxos como `(block_0, succ_true, block_1)` e `(block_9, idom, block_8)`.
2. **Prioridade e Conflito (P02 / C1):** Uma regra que detecta um padrão mais específico (ex: `R_switch_table`, prio 25) sobrepõe automaticamente uma cadeia genérica de `if/else` (prio 10).
3. **Retração Monótona (Q04 / Q05):** Permite emitir hipóteses padrão (ex: `structure=while`) que são retratadas se um latch com passo linear for comprovado (`structure=for`).
4. **Explicabilidade Nativa (P50 / C5):** Se o descompilador emitiu `goto` em vez de estruturar, `why_not(block_7, structured_while)` responde exatamente qual aresta violou o dominador, em vez de exigir logs ad-hoc no terminal.
5. **RuleTable Multi-Domínio (X01):** Um único motor de regras com `domain="c_audit"` para auditar os arquivos do projeto e `domain="decompilation"` para transformar o CFG do assembly em pseudo-C.

---

### 4. Plano Diretor: Alocando RFC na Produção do RevEng

#### Fase 1: Diagnóstico e Sanidade de Código (Eixo A — Imediato)
- Refinar o `diagnostic.py` usando as primitivas de `CSourceAuditor` e a biblioteca de regras do RFC.
- Configurar a lista de funções da libc (`stdio`, `stdlib`, `string`) para eliminar falsos positivos nos 4 arquivos saudáveis.
- Manter `structure.c` como o caso de auditoria ativo até a validação das regras.

#### Fase 2: Domínio `domain="decompilation"` no RuleTable (Eixo B)
- Exportar o CFG e dominadores do `doxreveng` (através do `--format json` que o `main.c` já emite parcialmente) em triplas de fatos:
  ```json
  [
    ["block_0", "succ_0", "block_1"],
    ["block_0", "succ_1", "block_2"],
    ["block_0", "cond_op", "jle"],
    ["block_8", "back_edge", "block_9"],
    ["block_9", "dominates", "block_8"]
  ]
  ```
- Criar a biblioteca de regras declarativas para estruturação de código:
  * `R_if_else`: 2 sucessores convergindo em join node comum.
  * `R_loop_while`: nó dominador com back-edge de retorno e um exit.
  * `R_loop_for`: loop com latch contendo incremento linear na variável de teste.
  * `R_switch`: nós com salto indexado ou jump table no `.rdata`.

#### Fase 3: Síntese de Pseudo-C via Rewrite Declarativo (C4 / P30b / P31)
- O motor de forward chaining consome os fatos do CFG, dispara as regras de estruturação, resolve conflitos por prioridade e emite a AST estruturada (`StmtNode`).
- Elimina a fragilidade procedural de `structure.c`: a lógica de descompilação passa a ser um conjunto de regras declarativas auditáveis, testadas via `doxoade retro-forward`.

---

### 5. Próximo Passo

Como o `RFC_llm.xml` já consolidou o estado de ambas as trilhas:
1. **Passo imediato no `diagnostic.py`:** Filtrar funções da libc para que o `--auto` valide `disasm.c`, `dominators.c`, `main.c` e `pre_ir.c` como limpos, mantendo o alerta focado em `structure.c`.
2. **Abrir o RFC-01 (RevEng Inference Spec):** Formalizar o schema de triplas que o `reveng` fornecerá para o motor de inferência operar sobre CFGs reais.

---

Para que a pesquisa de **Retro-Forward Chaining (RFC)** "se pague" e comprove utilidade real conforme estipulado no `blitz_plano_x00.md`, precisamos abandonar o confinamento sintético e usá-la para resolver as dores reais do ecossistema do Doxoade.

No projeto `reveng`, temos o cenário ideal: um compilador/descompilador que atingiu o teto da complexidade procedural em C.

Abaixo está o **Rascunho Técnico e Operacional das Fases 1 e 2**, delineado sob a disciplina ProDeNov/Nexus.

---

# PLANO DE EXECUÇÃO: RFC EM PRODUÇÃO (REVENG AS TESTBED)

## FASE 1: Saneamento e Auditoria Simbólica do Código C (Eixo A)

### 1.1 Diagnóstico do Estado Atual
Na última varredura do `diagnose --auto`, o auditor acusou 5 arquivos.
- **1 Anomalia Verdadeira:** `structure.c` (definição prematura de `structure_block` chamando dependências antes dos protótipos).
- **4 Falsos Positivos:** `disasm.c`, `dominators.c`, `main.c` e `pre_ir.c`. O motivo: o extrator atual não diferencia funções locais de **funções de biblioteca C padrão (libc)** (`snprintf`, `fprintf`, `fputc`) e de **funções exportadas em headers** (`dom_free` em `dominators.h`).

### 1.2 Implementação Imediata: Whitelist da LibC e Headers no `diagnostic.py`
Para que a Fase 1 atinja 100% de precisão antes de acoplar o motor RFC:
1. Cadastrar o conjunto de funções intrínsecas da libc (`stdio`, `stdlib`, `string`, etc.).
2. Adicionar resolução básica de headers `include/` do projeto para reconhecer símbolos exportados.

#### Patch de Ajuste em `doxoade/commands/reveng_sys/diagnostic.py`:
Adicionamos o conjunto de funções externas conhecidas:

```python
# Conjunto canônico de funções da biblioteca padrão C (C99/C11) e POSIX comuns
LIBC_BUILTINS = {
    # stdio
    "printf", "fprintf", "sprintf", "snprintf", "vprintf", "vfprintf", "vsprintf",
    "vsnprintf", "fputc", "fputs", "fgetc", "fgets", "putchar", "puts", "getchar",
    "fopen", "fclose", "fread", "fwrite", "fseek", "ftell", "rewind", "fflush",
    "sscanf", "scanf", "fscanf", "perror",
    # stdlib
    "malloc", "calloc", "realloc", "free", "abort", "exit", "atoi", "atol", "atoll",
    "strtol", "strtoll", "strtoul", "strtoull", "qsort", "bsearch", "rand", "srand",
    # string
    "memcpy", "memmove", "memset", "memcmp", "memchr", "strcpy", "strncpy",
    "strcat", "strncat", "strcmp", "strncmp", "strchr", "strrchr", "strstr",
    "strlen", "strdup", "strndup", "strtok",
    # ctype / outros
    "isdigit", "isalpha", "isspace", "isalnum", "toupper", "tolower",
}
```

E no método `audit_file` do `CSourceAuditor`, filtramos:
```python
if called_fn in LIBC_BUILTINS:
    continue  # Ignora funções da libc
```

### 1.3 Contrato de Aceite da Fase 1
- `doxoade reveng diagnose --auto` deve retornar:
  - `structure.c` $\to$ `❌ ANOMALIA` (isolado).
  - Todos os outros 17 arquivos de `src/` $\to$ `✔ OK`.
- O erro de `structure.c` permanece preservado até o momento do teste de fix.

---

## FASE 2: Domínio `decompilation` no RuleTable (Eixo B)

### 2.1 O Problema da Descompilação em C Procedural
No `structure.c` (atualmente com 928 linhas), o código tenta decidir imperativamente:
- "Se o bloco tem 2 sucessores, tente `structure_if`".
- "Mas se um sucessor tem back-edge para o header, talvez seja loop".
- "Mas se o loop tiver mais de 1 exit, marque como `unstructured`".
- "Mas se o latch tiver incremento linear, transforme em `for`".

Isso cria acoplamento spaghetti, ponteiros nulos e erros de colagem como o que quebrou a compilação.

### 2.2 A Abordagem RFC: Decompilação como Inferência Simbólica
Ao invés de procedural em C, a estruturação do código é delegada para o **Forward Chaining Engine** (P20/P21/Q04/X01).

```
                      PIPELINE FASE 2
                      
 [Binário x86]
       │
       ▼
 [doxreveng] ──► Parse PE, Disasm e DominatorTree
       │
       ▼
 [Exportador de Fatos] (Gera triplas do grafo de controle)
       │
       ▼
 [RFC RuleTable: domain="decompilation"]
       │
       ├── R_if_else      (Detecta bifurcação e ponto de merge)
       ├── R_while_loop   (Detecta ciclo dominado)
       ├── R_for_canonical(Detecta contador linear no latch -> RETRAI while)
       └── R_switch_table (Detecta salto indexado -> RETRAI cadeia if/else)
       │
       ▼
 [AST Estruturada em JSON] ──► Emissão limpa de Pseudo-C
```

### 2.3 Especificação das Triplas de Fatos do Grafo (CFG Facts)
O `doxreveng` exporta os blocos e dominadores em formato que o `TripleFact` / `Fact` consome:

| Sujeito | Predicado | Objeto | Descrição |
|---|---|---|---|
| `blk_0` | `succ_count` | `2` | Quantidade de sucessores |
| `blk_0` | `succ_0` | `blk_1` | Aresta de fallthrough |
| `blk_0` | `succ_1` | `blk_2` | Aresta de desvio (branch tomado) |
| `blk_0` | `cond_subj` | `eax` | Registrador/variável testada |
| `blk_0` | `cond_op` | `>=` | Operador relacional |
| `blk_0` | `cond_val` | `0` | Valor comparado |
| `blk_9` | `dominates` | `blk_8` | Relação de dominância do dominator tree |
| `blk_8` | `back_edge_to`| `blk_9` | Aresta de retorno (latch de loop) |
| `blk_8` | `increments` | `[local_i]` | Latch incrementa o contador |

### 2.4 Biblioteca de Regras do Domínio `decompilation`

Utilizando o motor com **Unificação (P20)**, **NAF (P21)** e **Retração por Prioridade (Q04)**:

```python
F = Var("F")
H = Var("H")
L = Var("L")
J = Var("J")

DECOMPILATION_RULES = [
    # 1. Regra Básica de If/Else (Prioridade 10)
    Rule(
        id="R_structure_if_else",
        conditions=(
            (F, "succ_count", "2"),
            (F, "has_join_block", J),
        ),
        conclusion=(F, "structure_type", "if_else"),
        priority=10
    ),

    # 2. Regra de Loop While (Prioridade 15)
    Rule(
        id="R_structure_while",
        conditions=(
            (H, "dominates", L),
            (L, "back_edge_to", H),
        ),
        conclusion=(H, "structure_type", "while_loop"),
        priority=15
    ),

    # 3. Regra de Loop For Canônico (Prioridade 25 - RETRAI while_loop!)
    # Se o latch possui um incremento linear da mesma variável que o header compara:
    Rule(
        id="R_structure_for_canonical",
        conditions=(
            (H, "dominates", L),
            (L, "back_edge_to", H),
            (L, "latch_increments_counter", "yes"),
        ),
        conclusion=(H, "structure_type", "canonical_for"),
        priority=25  # Prioridade 25 sobrepõe e retrai prioridade 15
    ),

    # 4. Regra de Switch Jump Table (Prioridade 30 - RETRAI if_else em cascata!)
    Rule(
        id="R_structure_switch",
        conditions=(
            (F, "has_jump_table", "yes"),
        ),
        conclusion=(F, "structure_type", "switch_jump_table"),
        priority=30
    ),
]
```

### 2.5 Por que isso prova a utilidade da pesquisa?
1. **Elimina Bugs de Ordenação em C:** O motor de inferência resolve conflitos por prioridade e gerencia a retração automaticamente.
2. **Explicabilidade Pronta (P50):** Se o descompilador emitiu `while` em vez de `for`, rodamos `why_not(loop_header, canonical_for)`. Ele aponta na hora:
   ```text
   Failed at condition: (L, latch_increments_counter, yes) -> Latch não incrementa contador.
   ```
3. **Generalização:** O mesmo `engine.py` de 300 linhas validado em P00–P70 passa a ser o núcleo que toma as decisões de descompilação de executáveis Windows reais.

---

### Próxima Ação

Se de acordo com este desenho:
1. **No Eixo A:** Aplico o filtro de builtins da libc no `diagnostic.py` para termos o relatório limpo no `--auto` (com apenas `structure.c` isolado).
2. **No Eixo B:** Criamos o primeiro fixture de teste de ponte entre `doxreveng` (emitindo CFG JSON) e o `retro_forward` estruturando os blocos.
