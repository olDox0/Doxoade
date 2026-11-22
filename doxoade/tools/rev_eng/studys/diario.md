Agora vou atualizar o `diario.md` para registrar essas mudanças:

<function_calls>
<invoke name="write_file">
<parameter name="path">doxoade/tools/rev_eng/studys/rev_eng/diario.md</parameter>
<parameter name="content"># Diário do Projeto — doxreveng

## 2026-11-17 — Planejamento Estratégico

### Contexto
- Fases 1-5d concluídas (parser, disasm, CFG, functions, patterns, xref, dominators)
- Próximo passo: Fase 6 (Defaultier - pseudo-C pedagógico)
- Necessidade de planejamento geral antes de implementar

### Ações
1. Criado `00_roadmap.md` — planejamento geral do projeto
   - Visão geral das fases
   - Cronograma estimado (9 meses)
   - Riscos e mitigações
   - Próximos passos imediatos

2. Criado `09_estrategia_artificial.md` — estratégia de binários artificiais
   - Conceito e justificativa
   - Matriz de padrões (if/while/for/switch/nested/mixed/goto)
   - Workflow de desenvolvimento
   - Cronograma de implementação (5 meses)

### Decisões Estratégicas
1. **Foco em binários artificiais primeiro**
   - Previsibilidade e reprodutibilidade
   - Facilita debugging do Defaultier
   - Permite testes automatizados

2. **Defaultier como prioridade ALTA**
   - É o core do projeto
   - Depende das fases anteriores estarem sólidas
   - Estimativa: 2 meses de implementação

3. **Estratégia incremental**
   - Começar com padrões simples (if/while/for)
   - Adicionar complexidade gradualmente
   - Validar em binários de produção só no final

### Próximos Passos
1. Criar primeiros padrões artificiais (pattern_if.c, pattern_while.c, etc.)
2. Compilar variantes (-O0, -O2, -O2 -s)
3. Começar implementação do Defaultier
4. Validar em padrões básicos

### Observações
- Commit Alfa 2635 feito com sucesso
- 33 arquivos alterados, 2421 inserções, 2127 deleções
- Violations de contrato em mody_patch.py (MISSING_ARGS) — não bloqueante
- Auto-push para origin/main funcionou

---

## Histórico Anterior

### 2026-11-16 — Fase 5d (Dominators)
- Implementado Cooper-Harvey-Kennedy (2001)
- dom_compute: cálculo de dominador imediato
- dom_count_loops: detecção de loops naturais
- dom_extract_function: extração de sub-CFG por função
- Limitação identificada: CFG global não conecta funções via CALL
- Próximo passo: Defaultier (Fase 6)

### 2026-11-15 — Fase 5c (Xref)
- Implementado xref_build: banco de referências cruzadas
- Tipos: CALL, JMP, JCC, RIP-relative
- xref_print_target: quem referencia 0xX?
- Limites: strings não extraídas, CALLs indiretos via IAT

### 2026-11-14 — Fase 5b (Patterns)
- Implementado patterns_analyze: catálogo de padrões
- Detecção: fp, canary, tailcall, switch, leaf
- Limites corrigidos: canary_cb com gs:/fs:, detect_tailcall iterando todos os blocos

### 2026-11-13 — Fase 5a (Functions)
- Implementado functions_build: identificação de funções
- Call graph: quem chama quem
- Flags: fp, canary, tailcall, switch, leaf
- Limites: nomes sintéticos para funções anônimas

### 2026-11-12 — Fase 4 (CFG)
- Implementado cfg_build: blocos básicos + arestas
- Identificação de líderes (primeira instrução, alvos de jcc/jmp)
- cfg_print_text e cfg_print_dot: emissão do grafo
- Limites: código morto incluído, sem análise de alcance

### 2026-11-11 — Fase 3 (Disassembler)
- Implementado disasm_collect: lista linear de instruções
- Backend nativo (subconjunto x86/x86-64)
- Backend Capstone (completo)
- Anotação de símbolos (RIP-relative, jcc, call)
- Limites: saltos indiretos não resolvidos

### 2026-11-10 — Fase 2 (Parser PE)
- Implementado pe_parse: headers, seções, imports, símbolos
- Suporte a PE32 e PE32+
- Resolução de nomes longos via String Table
- Limites: ordinais não resolvidos, sem FirstThunk

### 2026-11-09 — Início do Projeto
- Estrutura básica do doxreveng
- file_reader: leitura de arquivos binários
- pre_ir: representação intermediária pré-análise
