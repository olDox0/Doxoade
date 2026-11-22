# doxoade/tools/rev_eng/studys/rev_eng/00_plano.md

## Visão Geral

Motor de engenharia reversa pedagógica para Windows PE (32/64-bit).
Objetivo: transformar assembly em pseudo-C legível, enfatizando
estrutura de controle e padrões de código.

## Fases Implementadas

### Fase 1 — Parser PE ✅
- Headers DOS/COFF/Optional
- Section Table (nomes longos via String Table)
- Import Directory (PE32/PE32+)
- COFF Symbol Table
- **Limites**: ordinais não resolvidos, sem FirstThunk

### Fase 2 — Disassembler ✅
- Backend nativo (subconjunto x86/x86-64)
- Backend Capstone (completo)
- Anotação de símbolos (RIP-relative, jcc, call)
- **Limites**: saltos indiretos não resolvidos

### Fase 3 — CFG (Control Flow Graph) ✅
- Identificação de blocos básicos
- Arestas de sucessão (fallthrough, jcc, jmp, call)
- Predecessores
- **Limites**: código morto incluído, sem análise de alcance

### Fase 4 — Functions ✅
- Identificação por call targets + symbols
- Call graph (intra-módulo)
- Flags: fp, canary, tailcall, switch, leaf
- **Limites**: nomes sintéticos para funções anônimas

### Fase 5 — Análise Estrutural ✅
- **5a**: Functions + call graph
- **5b**: Pattern catalog (prologue, canary, tailcall, switch, leaf)
- **5c**: Xref database (quem referencia o quê)
- **5d**: Dominators + loops naturais
  - Cooper-Harvey-Kennedy (2001)
  - dom_extract_function (sub-CFG por função)
  - **Limitação**: CFG global não conecta funções via CALL

## Próximas Fases

### Fase 6 — Defaultier (Pseudo-C Pedagógico)
**Objetivo**: transformar CFG + dominadores em pseudo-C legível.

**Estratégia**:
1. Por função, extrair sub-CFG via `dom_extract_function`
2. Calcular dominadores do sub-CFG
3. Reconhecer estruturas de controle:
   - `if` (dominador + 2 sucessores)
   - `if/else` (merge point via idom)
   - `while` (back-edge onde header domina loop body)
   - `for` (while + contador)
   - `switch` (jump table detectada)
4. Emitir pseudo-C com indentação e comentários

**Desafios**:
- Goto elimination (estruturar código desestruturado)
- Recuperação de tipos (inferir int/ptr/struct)
- Nomes de variáveis (sintéticos ou via debug info)

**Prioridade**: ALTA — é o core do projeto.

### Fase 7 — Decompilador Avançado
**Objetivo**: pseudo-C mais próximo de C real.

**Estratégia**:
1. Análise de tipos (data flow analysis)
2. Recuperação de structs (agrupar campos acessados)
3. Inline de funções pequenas
4. Constant propagation

**Desafios**:
- Precisão vs. legibilidade
- Performance em binários grandes
- Lidar com otimizações agressivas (-O2/-O3)

**Prioridade**: MÉDIA — depende da Fase 6 estar sólida.

### Fase 8 — Interactive Explorer
**Objetivo**: TUI para navegar o decompiled output.

**Features**:
- Navegação por função (call graph)
- Highlight de referências cruzadas
- Edição manual de nomes/tipos
- Export para C real (compilável)

**Prioridade**: BAIXA — é polish, não core.

## Estratégia de Desenvolvimento

### Binários Artificiais vs. Produção
**Ver**: `09_estrategia_artificial.md`

### Testes
- **Degrau 0-2**: parser PE (binários próprios + Windows)
- **Degrau 3**: fuzz testing (truncamento)
- **Degrau 4**: símbolos (comparação com objdump)
- **Degrau 5a-5d**: functions, patterns, xref, dominators

### Métricas de Sucesso
- Parser: ≥90% dos campos batem com objdump
- Disasm: 100% das instruções decodificadas (Capstone)
- CFG: blocos básicos corretos (comparação manual)
- Defaultier: pseudo-C legível para funções simples

## Cronograma Estimado

| Fase | Duração | Status |
|------|---------|--------|
| 1-5  | 3 meses | ✅ Concluído |
| 6    | 2 meses | 🔜 Próxima |
| 7    | 3 meses | 📋 Planejado |
| 8    | 1 mês   | 📋 Planejado |

**Total**: ~9 meses (estimativa otimista)

## Riscos e Mitigações

### Risco 1: Complexidade do Defaultier
**Problema**: goto elimination é NP-hard em casos gerais.
**Mitigação**: focar em padrões comuns (if/while/for), aceitar goto em casos raros.

### Risco 2: Performance em binários grandes
**Problema**: análise de tipos é O(n²) no pior caso.
**Mitigação**: limitar profundidade de análise, usar heurísticas.

### Risco 3: Precisão vs. Legibilidade
**Problema**: pseudo-C muito preciso pode ser ilegível.
**Mitigação**: modo "pedagógico" (simples) vs. "preciso" (detalhado).

## Próximos Passos Imediatos

1. **Implementar Fase 6 (Defaultier)**
   - Começar com funções simples (leaf functions)
   - Adicionar suporte para if/else
   - Depois while/for
   - Por último switch

2. **Criar binários artificiais para teste**
   - Ver `09_estrategia_artificial.md`
   - Foco em padrões de controle (if/while/for/switch)

3. **Documentar cada fase**
   - Hipótese, método, resultado, limites
   - Seguir template dos degraus 0-5d

## Referências

- Cooper, Keith D., et al. "A simple, fast dominance algorithm." (2001)
- Mycroft, Hugh. "A decompiler for the 8086." (1984)
- Cifuentes, Cristina. "Reverse Compilation Techniques." (1994)
- Capstone Disassembly Engine: https://www.capstone-engine.org/

---

### 📋 Plano 1: Estratégia "Produção x Artificial" (A Base de Tudo)

O objetivo é deixar de "adivinhar" o que o compilador fez em binários complexos e passar a **validar contra uma verdade absoluta (ground truth)**.

1. **Criação do Laboratório (`doxoade/tools/rev_eng/tests/fixtures/patterns/`)**
   - Criar arquivos `.c` mínimos, cada um focado em **uma única estrutura de controle**.
   - Exemplos: `pattern_if.c`, `pattern_while.c`, `pattern_for.c`, `pattern_switch.c`, `pattern_nested.c`.
2. **Matriz de Compilação**
   - Cada padrão será compilado em 3 variantes via `metalcraft.toml`:
     - `O0` (Sem otimização: preserva a estrutura original, ideal para validar a lógica do Defaultier).
     - `O2` (Otimização padrão: introduz inlining, unrolling, registro reassignment).
     - `O2 -s` (Otimizado + stripped: simula o cenário real de produção).
3. **Workflow de Validação (TDD Reverso)**
   - Escrever o `pattern_X.c`.
   - Definir manualmente o "Pseudo-C Esperado" (`pattern_X_expected.md`).
   - Rodar `doxreveng` no binário gerado.
   - O teste passa se a saída do Defaultier bater (semanticamente) com o esperado.

---

### 📋 Plano 2: Fase 6 — O Defaultier (Pseudo-C Pedagógico)

O Defaultier não é um decompilador completo de produção (como Ghidra) neste momento. É um **tradutor pedagógico de CFG para Pseudo-C**, focado em legibilidade e estrutura.

**Passo 6.1: Isolamento por Função (Já temos a base)**
- Usar `dom_extract_function` (implementado na Fase 5d) para extrair o sub-CFG de uma única função, filtrando arestas que escapam do intervalo `[first, first+count)`.

**Passo 6.2: Reconhecimento de Estruturas (CFG → AST simplificada)**
- **`if / else`**: Identificar um nó com 2 sucessores que convergem para um único "merge node" (nó de pós-dominação).
- **`while / loop`**: Identificar *back-edges* (arestas onde o destino domina a origem, já calculado pelo `dom_count_loops`). O nó de destino é o cabeçalho do `while`.
- **`switch`**: Identificar nós com >2 sucessores ou padrões de jump table (detectados na Fase 5b).
- **Sequência linear**: Blocos com 1 predecessor e 1 sucessor viram statements sequenciais.

**Passo 6.3: Emissão de Pseudo-C**
- Percorrer a AST simplificada com indentação.
- Usar nomes sintéticos para variáveis locais (`var_1`, `var_2`) e argumentos (`arg_1`).
- Preservar chamadas de função conhecidas (via Symbol Table da Fase 4).
- *Fallback seguro*: Se uma estrutura for muito complexa (ex: `goto` ou switch otimizado), emitir o bloco com um comentário `/* DEFAULTIER_FALLBACK: estrutura não reconhecida */` e usar `goto` rotulado, em vez de falhar.

**Passo 6.4: Integração com `mody_noaux`**
- O Defaultier poderá ser invocado via CLI: `doxreveng defaultier <exe> --func <nome_ou_va>`.
- A saída pode ser alimentada de volta no `doxoade mody patch --noaux` para documentar ou refatorar trechos específicos.

---


