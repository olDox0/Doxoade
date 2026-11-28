# 📜 BLITZPLAN — Bucket A Pedagógico (Camadas 1 e 2)

**Protocolo:** ProDeNov 1.2.1 | PASC-6.1 | W5H  
**Data:** 22/11/2026  
**Subsistemas:** Thoth (parsing) · Hades (FTS5) · Zeus (CLI)  
**Arquivo-alvo:** `doxoade/docs/Protocols/blitzplan_bucket_a_pedagogico.md`  
**Status:** 📋 RASCUNHO — aguardando validação para implementação da Camada 1

---

## 0. Diagnóstico W5H

| Pergunta | Definição Tática |
|:---|:---|
| **O quê?** | Criar 2 camadas pedagógicas de documentação C/Python: **Camada 1** (30 erros clássicos com sintoma/causa/correção) + **Camada 2** (15 categorias de diagnóstico agrupadas por sintoma). |
| **Onde?** | `doxoade/commands/consult_systems/converters/` (converters Python) + `~/.doxoade/consult/canonical/` (JSONL canônico). |
| **Por quê?** | O Bucket A original era só referência técnica (GCC/Clang docs). O dev precisa de **aprendizado prático** — não só "o que é `-Wimplicit-function-declaration`", mas "como diagnosticar e corrigir". |
| **Como?** | (1) Converter Python que gera JSONL canônico; (2) Ingestão via `doxoade consult ingest bucket_a_classic_errors`; (3) Indexação FTS5 automática. |
| **Quanto?** | ~105 KB total (60 KB Camada 1 + 45 KB Camada 2). Tempo de ingestão: ~2s. Zero dependências externas. |
| **Quem?** | Thoth (parsing dos converters) · Hades (FTS5) · Zeus (CLI `consult ingest`). |

---

## 1. Camada 1 — "Erros Clássicos" (30 documentos)

### 1.1 Formato Padrão de Cada Documento

```markdown
# Erro: "<mensagem exata do erro>"

## Sintoma
<mensagem de erro completa, com flags do compilador>

## Causa
<explicação concisa de por que o erro ocorre>

## Exemplo que GERA o erro
```c
// ❌ Código que produz o erro
<snippet de 5-10 linhas>
```

## Correção
```c
// ✅ Código corrigido
<snippet de 5-10 linhas>
```

## Prevenção
- <dica 1>
- <dica 2>
- <dica 3>

## Referência
- GCC: `<flag ou documentação>`
- Clang: `<diagnostic ID>`
- Consult: `<path de documento relacionado>`
```

### 1.2 Lista dos 30 Erros Clássicos

#### **Erros de Compilação C/C++ (15)**

| # | Erro | Categoria | Prioridade |
|:---|:---|:---|:---|
| 1 | `implicit declaration of function 'X'` | Declaração | 🔴 Alta |
| 2 | `undefined reference to 'X'` | Linker | 🔴 Alta |
| 3 | `multiple definition of 'X'` | Linker | 🟡 Média |
| 4 | `expected ';' before '}'` | Sintaxe | 🟢 Baixa |
| 5 | `expected ')' before 'X'` | Sintaxe | 🟢 Baixa |
| 6 | `incompatible pointer types` | Tipo | 🔴 Alta |
| 7 | `dereferencing pointer to incomplete type` | Ponteiro | 🔴 Alta |
| 8 | `assignment makes integer from pointer without a cast` | Tipo | 🟡 Média |
| 9 | `passing argument 'N' of 'X' makes pointer from integer` | Tipo | 🟡 Média |
| 10 | `control reaches end of non-void function` | Declaração | 🟡 Média |
| 11 | `unused variable 'X'` | Warning | 🟢 Baixa |
| 12 | `format '%d' expects argument of type 'int', but argument has type 'long'` | Tipo | 🟡 Média |
| 13 | `comparison between pointer and integer` | Tipo | 🔴 Alta |
| 14 | `array subscript is above array bounds` | Memória | 🔴 Alta |
| 15 | `stack smashing detected` | Segurança | 🔴 Alta |

#### **Erros de Linker (5)**

| # | Erro | Categoria | Prioridade |
|:---|:---|:---|:---|
| 16 | `undefined reference to 'main'` | Linker | 🔴 Alta |
| 17 | `cannot find -l<library>` | Linker | 🟡 Média |
| 18 | `relocation truncated to fit` | Linker | 🟢 Baixa |
| 19 | `duplicate symbol '_X'` | Linker | 🟡 Média |
| 20 | `section type conflict for 'X'` | Linker | 🟢 Baixa |

#### **Erros de Runtime C (5)**

| # | Erro | Categoria | Prioridade |
|:---|:---|:---|:---|
| 21 | `Segmentation fault (core dumped)` | Runtime | 🔴 Alta |
| 22 | `Bus error (core dumped)` | Runtime | 🟡 Média |
| 23 | `double free or corruption` | Memória | 🔴 Alta |
| 24 | `heap-buffer-overflow` (ASan) | Sanitizer | 🔴 Alta |
| 25 | `use-after-free` (ASan) | Sanitizer | 🔴 Alta |

#### **Erros Python Comuns (5)**

| # | Erro | Categoria | Prioridade |
|:---|:---|:---|:---|
| 26 | `ModuleNotFoundError: No module named 'X'` | Import | 🔴 Alta |
| 27 | `IndentationError: unexpected indent` | Sintaxe | 🟢 Baixa |
| 28 | `TypeError: 'NoneType' object is not subscriptable` | Tipo | 🔴 Alta |
| 29 | `FileNotFoundError: [Errno 2] No such file or directory` | IO | 🟡 Média |
| 30 | `SyntaxError: invalid syntax` | Sintaxe | 🟢 Baixa |

### 1.3 Exemplo Concreto (Erro #1)

```markdown
# Erro: "implicit declaration of function 'printf'"

## Sintoma
```
warning: implicit declaration of function 'printf' [-Wimplicit-function-declaration]
note: include '<stdio.h>' or provide a declaration of 'printf'
```

## Causa
Você usou `printf()` sem incluir `<stdio.h>`. O compilador não conhece a função e assume uma assinatura genérica (retorno `int`, argumentos desconhecidos), o que pode causar comportamento indefinido.

## Exemplo que GERA o erro
```c
// ❌ missing_include.c
int main() {
    printf("Hello, world!\n");  // printf não foi declarado
    return 0;
}
```

**Compilação:**
```bash
$ gcc -Wall -Wextra missing_include.c
missing_include.c: In function 'main':
missing_include.c:3:5: warning: implicit declaration of function 'printf' [-Wimplicit-function-declaration]
    3 |     printf("Hello, world!\n");
      |     ^~~~~~
```

## Correção
```c
// ✅ missing_include_fixed.c
#include <stdio.h>  // Adicione este header

int main() {
    printf("Hello, world!\n");
    return 0;
}
```

## Prevenção
- Sempre inclua os headers das funções que usar (`man 3 printf` mostra `#include <stdio.h>`)
- Use `-Wall -Wextra -Werror` para transformar warnings em erros
- No GCC 14+, `-Wimplicit-function-declaration` é **erro por padrão** (não warning)
- Use `clang-tidy` para detectar includes faltantes automaticamente

## Referência
- GCC: `-Wimplicit-function-declaration` (https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html)
- Clang: `err_implicit_function_declaration` (https://clang.llvm.org/docs/DiagnosticsReference.html)
- Consult: `c/gcc/porting/gcc-14` (mudança de warning → error)
```

### 1.4 Estratégia de Implementação

**Opção A: Gerar automaticamente a partir do GCC/Clang docs** (recomendada)
- Extrair diagnostics do `gcc.gnu.org` e `clang.llvm.org`
- Gerar exemplos mínimos com LLM local (ou manualmente para os 30)
- **Pró:** Rápido, consistente, cobre todos os diagnostics
- **Contra:** Exemplos podem ser genéricos demais

**Opção B: Escrever manualmente os 30 documentos**
- Baseado em experiência prática
- **Pró:** Exemplos realistas, dicas de prevenção práticas
- **Contra:** ~2h de trabalho manual

**Minha recomendação:** **Opção B** para os 15 erros C/C++ de alta prioridade (#1-#15), **Opção A** para os 15 restantes (linker/runtime/Python).

---

## 2. Camada 2 — "Diagnóstico por Sintoma" (15 documentos)

### 2.1 Formato Padrão de Cada Documento

```markdown
# Diagnóstico: "<categoria de sintoma>"

## O que significa
<explicação concisa da categoria>

## Causas comuns
1. <causa 1>
2. <causa 2>
3. <causa 3>

## Como diagnosticar
```bash
# Passo 1: <comando ou técnica>
<comando>

# Passo 2: <comando ou técnica>
<comando>
```

## Exemplos relacionados
- `<path de documento da Camada 1>`
- `<path de documento da Camada 1>`
- `<path de documento da Camada 1>`

## Referência completa
- GCC: `<link>`
- Clang: `<link>`
- Consult: `<path de documento de referência>`
```

### 2.2 Lista das 15 Categorias de Diagnóstico

| # | Categoria | Erros da Camada 1 Relacionados | Prioridade |
|:---|:---|:---|:---|
| 1 | **Erros de Declaração e Definição** | #1, #10, #16 | 🔴 Alta |
| 2 | **Erros de Tipo e Conversão** | #6, #8, #9, #12, #13, #28 | 🔴 Alta |
| 3 | **Erros de Memória e Ponteiros** | #7, #14, #21, #22, #23, #24, #25 | 🔴 Alta |
| 4 | **Erros de Linker** | #2, #3, #16, #17, #18, #19, #20 | 🔴 Alta |
| 5 | **Erros de Sintaxe** | #4, #5, #27, #30 | 🟢 Baixa |
| 6 | **Erros de Compilação GCC/Clang** | #1, #6, #11, #12 | 🟡 Média |
| 7 | **Erros de Porting entre Versões** | #15 (GCC 14) | 🟡 Média |
| 8 | **Erros de Runtime (SIGSEGV, SIGBUS)** | #21, #22 | 🔴 Alta |
| 9 | **Erros de Sanitizers (ASan, UBSan, TSan)** | #24, #25 | 🔴 Alta |
| 10 | **Erros de Build System (Make, CMake)** | #2, #17 | 🟡 Média |
| 11 | **Erros de Ambiente Virtual Python** | #26 | 🟡 Média |
| 12 | **Erros de Import e Módulo** | #26 | 🟡 Média |
| 13 | **Erros de Concorrência (threads, GIL)** | #25 (use-after-free em threads) | 🟡 Média |
| 14 | **Erros de Performance e Otimização** | #11 (unused variable) | 🟢 Baixa |
| 15 | **Erros de Segurança (buffer overflow, format string)** | #14, #15, #24 | 🔴 Alta |

### 2.3 Exemplo Concreto (Categoria #3)

```markdown
# Diagnóstico: "Erros de Memória e Ponteiros"

## O que significa
Erros relacionados a acesso inválido de memória: ponteiros nulos, dangling pointers, buffer overflows, use-after-free. São os erros mais difíceis de debugar em C/C++ porque o comportamento é indefinido (pode funcionar em alguns runs e falhar em outros).

## Causas comuns
1. **Dereferenciar ponteiro nulo:** `int *p = NULL; *p = 42;`
2. **Acessar array fora dos limites:** `int arr[10]; arr[10] = 42;` (índice 10 é inválido)
3. **Use-after-free:** `free(p); *p = 42;` (usar ponteiro após liberar)
4. **Double free:** `free(p); free(p);` (liberar mesma memória duas vezes)
5. **Buffer overflow:** `char buf[10]; strcpy(buf, "string muito longa");`

## Como diagnosticar

### Passo 1: Compile com sanitizers
```bash
# AddressSanitizer (ASan) — detecta buffer overflow, use-after-free, double free
gcc -fsanitize=address -g programa.c -o programa
./programa

# UndefinedBehaviorSanitizer (UBSan) — detecta comportamento indefinido
gcc -fsanitize=undefined -g programa.c -o programa
./programa

# ThreadSanitizer (TSan) — detecta race conditions
gcc -fsanitize=thread -g programa.c -o programa
./programa
```

### Passo 2: Use Valgrind (alternativa ao ASan)
```bash
valgrind --leak-check=full --show-leak-kinds=all ./programa
```

### Passo 3: Analise o stack trace
```
==12345==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x602000000010
    #0 0x401234 in main programa.c:10
    #1 0x7f1234567890 in __libc_start_main
```
- Linha 1: tipo do erro (`heap-buffer-overflow`)
- Linha 2: localização exata (`programa.c:10`)

## Exemplos relacionados
- `c/errors/classic/segmentation_fault` (Camada 1, #21)
- `c/errors/classic/double_free` (Camada 1, #23)
- `c/errors/classic/heap_buffer_overflow` (Camada 1, #24)
- `c/errors/classic/use_after_free` (Camada 1, #25)
- `c/errors/classic/array_subscript_above_bounds` (Camada 1, #14)

## Referência completa
- GCC: `-fsanitize=address,undefined,thread` (https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html)
- Clang: https://clang.llvm.org/docs/AddressSanitizer.html
- Valgrind: https://valgrind.org/docs/manual/quick-start.html
- Consult: `c/sanitizer/asan`, `c/sanitizer/ubsan`, `c/sanitizer/tsan`
```

---

## 3. Estrutura de Arquivos Proposta

```
doxoade/commands/consult_systems/converters/
├── bucket_a_classic_errors_converter.py    # Camada 1 (30 erros)
└── bucket_a_diagnosis_categories_converter.py  # Camada 2 (15 categorias)

~/.doxoade/consult/canonical/
├── bucket_a_classic_errors.jsonl           # ~60 KB
└── bucket_a_diagnosis_categories.jsonl     # ~45 KB
```

### 3.1 Schema JSONL (Camada 1)

```json
{
  "path": "c/errors/classic/implicit_declaration",
  "category": "c_errors_classic",
  "title": "Erro: implicit declaration of function 'printf'",
  "keywords": "implicit declaration function printf warning gcc clang",
  "content": "# Erro: \"implicit declaration of function 'printf'\"\n\n## Sintoma\n...\n\n## Causa\n...\n\n## Exemplo que GERA o erro\n...\n\n## Correção\n...\n\n## Prevenção\n...\n\n## Referência\n...",
  "tags": ["c", "gcc", "clang", "warning", "implicit-declaration"],
  "difficulty": "beginner",
  "related_paths": ["c/gcc/porting/gcc-14", "c/clang/diag/err_implicit_function_declaration"]
}
```

### 3.2 Schema JSONL (Camada 2)

```json
{
  "path": "c/diagnosis/memory_and_pointers",
  "category": "c_diagnosis",
  "title": "Diagnóstico: Erros de Memória e Ponteiros",
  "keywords": "memory pointer segmentation fault asan valgrind buffer overflow",
  "content": "# Diagnóstico: \"Erros de Memória e Ponteiros\"\n\n## O que significa\n...\n\n## Causas comuns\n...\n\n## Como diagnosticar\n...\n\n## Exemplos relacionados\n...\n\n## Referência completa\n...",
  "tags": ["c", "memory", "pointer", "asan", "valgrind"],
  "difficulty": "intermediate",
  "related_paths": ["c/errors/classic/segmentation_fault", "c/errors/classic/heap_buffer_overflow"]
}
```

---

## 4. Tasklist Detalhada

### Camada 1 — Erros Clássicos (30 documentos)

- [ ] **T1.1** Criar `bucket_a_classic_errors_converter.py` (estrutura base)
- [ ] **T1.2** Escrever manualmente os 15 erros C/C++ de alta prioridade (#1-#15)
- [ ] **T1.3** Gerar automaticamente os 5 erros de linker (#16-#20) a partir do GCC docs
- [ ] **T1.4** Gerar automaticamente os 5 erros de runtime (#21-#25) a partir do ASan docs
- [ ] **T1.5** Escrever manualmente os 5 erros Python (#26-#30)
- [ ] **T1.6** Testar ingestão: `doxoade consult ingest bucket_a_classic_errors`
- [ ] **T1.7** Validar busca: `doxoade consult search "implicit declaration"`

### Camada 2 — Diagnóstico por Sintoma (15 documentos)

- [ ] **T2.1** Criar `bucket_a_diagnosis_categories_converter.py` (estrutura base)
- [ ] **T2.2** Escrever manualmente as 5 categorias de alta prioridade (#1-#5)
- [ ] **T2.3** Gerar automaticamente as 10 categorias restantes (#6-#15)
- [ ] **T2.4** Testar ingestão: `doxoade consult ingest bucket_a_diagnosis`
- [ ] **T2.5** Validar busca: `doxoade consult search "memory pointer diagnosis"`

### Integração e Validação

- [ ] **T3.1** Adicionar ambos converters no `_get_converter_registry()` do `cmd_consult.py`
- [ ] **T3.2** Rebuild do grafo: `doxoade consult build-graph`
- [ ] **T3.3** Testar navegação: `doxoade consult map c/errors/classic`
- [ ] **T3.4** Testar autocomplete: `doxoade consult search --expand "segfault"`

---

## 5. Critérios de Aceite (DoD)

### Camada 1
- [ ] 30 documentos JSONL válidos
- [ ] Cada documento tem: sintoma, causa, exemplo de erro, correção, prevenção, referência
- [ ] Busca por mensagem exata retorna o documento correto (ex: `consult search "implicit declaration"`)
- [ ] Busca por categoria retorna múltiplos documentos (ex: `consult search "linker error"`)

### Camada 2
- [ ] 15 documentos JSONL válidos
- [ ] Cada documento tem: significado, causas comuns, como diagnosticar, exemplos relacionados, referência
- [ ] Links cruzados com Camada 1 funcionam (ex: `c/diagnosis/memory_and_pointers` → `c/errors/classic/segmentation_fault`)
- [ ] Busca por sintoma retorna a categoria correta (ex: `consult search "memory pointer"`)

### Integração
- [ ] `doxoade consult map c/errors/classic` mostra 30 nós
- [ ] `doxoade consult map c/diagnosis` mostra 15 nós
- [ ] `doxoade consult search --expand "segfault"` retorna documentos da Camada 1 e Camada 2
- [ ] Grafo de relações conecta documentos relacionados (ex: `segmentation_fault` ↔ `memory_and_pointers`)

---

## 6. Orçamento de Tamanho

| Componente | Tamanho Estimado |
|:---|:---|
| Camada 1 (30 docs × 2 KB) | ~60 KB |
| Camada 2 (15 docs × 3 KB) | ~45 KB |
| Converters Python (2 arquivos) | ~10 KB |
| **Total** | **~115 KB** |

**Status:** Dentro do orçamento de 10 MB para o Bucket A completo (Camada 3 terá ~10 MB de referência GCC/Clang).

---

## 7. Planos B / C

### Plano B (Camada 1)
Se escrever manualmente os 30 documentos levar muito tempo (>3h), gerar todos automaticamente a partir do GCC/Clang docs e revisar apenas os 10 de alta prioridade.

### Plano C (Camada 2)
Se as 15 categorias forem demais, consolidar em 8 categorias maiores:
1. Erros de Compilação
2. Erros de Linker
3. Erros de Memória
4. Erros de Sintaxe
5. Erros de Tipo
6. Erros de Runtime
7. Erros de Build System
8. Erros de Ambiente

---

## 8. Ordem de Execução

```
[FASE 1: Camada 1 — Erros Clássicos]
├── T1.1: Criar converter base
├── T1.2: Escrever 15 erros C/C++ manualmente
├── T1.3: Gerar 5 erros de linker automaticamente
├── T1.4: Gerar 5 erros de runtime automaticamente
├── T1.5: Escrever 5 erros Python manualmente
├── T1.6: Testar ingestão
└── T1.7: Validar busca

[FASE 2: Camada 2 — Diagnóstico por Sintoma]
├── T2.1: Criar converter base
├── T2.2: Escrever 5 categorias manualmente
├── T2.3: Gerar 10 categorias automaticamente
├── T2.4: Testar ingestão
└── T2.5: Validar busca

[FASE 3: Integração]
├── T3.1: Registrar converters
├── T3.2: Rebuild do grafo
├── T3.3: Testar navegação
└── T3.4: Testar autocomplete
```

---

## 9. Referências

- `blitzplan_doxly_v4.md` — plano Doxly V4 (Ctrl+F, Índice, Harvest)
- `blitz_err_fonts.md` — plano original de erros e fontes
- GCC Warning Options: https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html
- Clang Diagnostics: https://clang.llvm.org/docs/DiagnosticsReference.html
- ASan Documentation: https://clang.llvm.org/docs/AddressSanitizer.html

---

**Última atualização:** 22/11/2026  
**Responsável:** Victor Alexandre  
**Status:** 📋 RASCUNHO — aguardando validação para implementação da Camada 1

---

## 🎯 Próximo Passo

O rascunho está completo. Quer que eu:

1. **Comece a implementar a Camada 1** (criar o converter + escrever os 15 erros C/C++ manualmente)?
2. **Ajuste algo no rascunho** (ex: mudar a lista de erros, alterar o formato)?
3. **Avance direto para a Camada 2** (pular a Camada 1)?

**Minha recomendação:** Opção 1 — implementar a Camada 1 primeiro, porque é a base pedagógica e tem maior ROI imediato.
