# -*- coding: utf-8 -*-
"""
Bucket A — Camada 1: Erros Clássicos (30 documentos pedagógicos).

Gera documentos com formato fixo:
  Sintoma → Causa → Exemplo que gera erro → Correção → Prevenção → Referência

Fase 0 do Blitzplan (Boost Pedagógico).
Compliance: ProDeNov 1.2.1 | PASC-6.1 | stdlib only.
"""
from __future__ import annotations
import os
import sys
from pathlib import Path
from typing import List, Dict, Any

# Fallback de import
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)

try:
    from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError):
    from base_converter import BaseCanonicalConverter


# ─── BASE DE CONHECIMENTO: 30 erros clássicos ────────────────────────────────
CLASSIC_ERRORS: List[Dict[str, Any]] = [
    # ═══════════════════════════════════════════════════════════════════════
    # ERROS DE COMPILAÇÃO C/C++ (15)
    # ═══════════════════════════════════════════════════════════════════════
    {
        "path": "c/errors/classic/implicit_declaration",
        "title": "Erro: implicit declaration of function 'printf'",
        "category": "c_errors_classic",
        "difficulty": "beginner",
        "tags": ["c", "gcc", "clang", "warning", "implicit-declaration"],
        "content": """# Erro: "implicit declaration of function 'printf'"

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
    printf("Hello, world!\\n");  // printf não foi declarado
    return 0;
}
```

**Compilação:**
```bash
$ gcc -Wall -Wextra missing_include.c
missing_include.c: In function 'main':
missing_include.c:3:5: warning: implicit declaration of function 'printf'
```

## Correção
```c
// ✅ missing_include_fixed.c
#include <stdio.h>  // Adicione este header

int main() {
    printf("Hello, world!\\n");
    return 0;
}
```

## Prevenção
- Sempre inclua os headers das funções que usar (`man 3 printf` mostra `#include <stdio.h>`)
- Use `-Wall -Wextra -Werror` para transformar warnings em erros
- No GCC 14+, `-Wimplicit-function-declaration` é **erro por padrão** (não warning)
- Use `clang-tidy` para detectar includes faltantes automaticamente

## Referência
- GCC: `-Wimplicit-function-declaration`
- Clang: `err_implicit_function_declaration`
- Consult: `c/gcc/porting/gcc-14` (mudança de warning → error)
"""
    },
    {
        "path": "c/errors/classic/undefined_reference",
        "title": "Erro: undefined reference to 'foo'",
        "category": "c_errors_classic",
        "difficulty": "beginner",
        "tags": ["c", "linker", "undefined-reference"],
        "content": """# Erro: "undefined reference to 'foo'"

## Sintoma
```
/usr/bin/ld: main.o: in function `main':
main.c:(.text+0x15): undefined reference to `foo'
collect2: error: ld returned 1 exit status
```

## Causa
O linker não encontrou a implementação da função `foo`. O código compilou (declarou `foo`), mas não linkou (não achou o `.o` ou `.a`/`.so` com a definição).

## Exemplo que GERA o erro
```c
// main.c
extern int foo(int x);  // declaração OK
int main() { return foo(42); }  // linker não acha foo()
```

```bash
$ gcc main.c -o main
/usr/bin/ld: undefined reference to `foo'
```

## Correção
```bash
# Opção 1: Compile e linke o arquivo que contém foo()
gcc main.c foo.c -o main

# Opção 2: Linke contra a biblioteca
gcc main.c -lfoo -o main

# Opção 3: Use -L para especificar o diretório da biblioteca
gcc main.c -L/path/to/lib -lfoo -o main
```

## Prevenção
- Sempre compile todos os `.c` do projeto juntos: `gcc *.c -o app`
- Use Makefiles ou CMake para gerenciar dependências
- Verifique `nm libfoo.a | grep foo` para confirmar que o símbolo existe
- Em C++, cuidado com `extern "C"` para interoperabilidade C/C++

## Referência
- GCC: Link Options (`-l`, `-L`)
- Consult: `c/linker/basics`
"""
    },
    {
        "path": "c/errors/classic/multiple_definition",
        "title": "Erro: multiple definition of 'foo'",
        "category": "c_errors_classic",
        "difficulty": "intermediate",
        "tags": ["c", "linker", "multiple-definition", "odr"],
        "content": """# Erro: "multiple definition of 'foo'"

## Sintoma
```
/usr/bin/ld: foo.o:(.bss+0x0): multiple definition of `foo';
main.o:(.bss+0x0): first defined here
collect2: error: ld returned 1 exit status
```

## Causa
O símbolo `foo` foi definido mais de uma vez no programa final. Isso viola a **One Definition Rule (ODR)** do C. Geralmente acontece quando você define variáveis/funções em headers em vez de apenas declará-las.

## Exemplo que GERA o erro
```c
// ❌ config.h (ERRADO: define em header)
int global_counter = 0;
void helper() { /* ... */ }

// main.c
#include "config.h"

// utils.c
#include "config.h"  // segunda definição!
```

## Correção
```c
// ✅ config.h (use apenas declarações)
extern int global_counter;   // declaração, não definição
void helper(void);           // protótipo

// config.c (definição em UM único .c)
#include "config.h"
int global_counter = 0;
void helper(void) { /* ... */ }

// main.c e utils.c
#include "config.h"  // OK: só declarações
```

## Prevenção
- **Regra de ouro:** headers têm apenas **declarações** (`extern`, protótipos), nunca definições
- Use **include guards** (`#ifndef CONFIG_H`) para evitar inclusões duplas
- Use `#pragma once` como alternativa moderna
- Variáveis globais: defina em UM `.c`, declare `extern` no header
- Funções inline: use `static inline` ou `inline` (C99+)

## Referência
- C99 §6.9 (External definitions)
- Consult: `c/linker/basics`
"""
    },
    {
        "path": "c/errors/classic/expected_semicolon",
        "title": "Erro: expected ';' before '}'",
        "category": "c_errors_classic",
        "difficulty": "beginner",
        "tags": ["c", "syntax", "semicolon"],
        "content": """# Erro: "expected ';' before '}'"

## Sintoma
```
main.c:10:1: error: expected ';' before '}' token
   10 | }
      | ^
      | ;
```

## Causa
Faltou um ponto-e-vírgula no final de uma instrução anterior. O compilador só percebe no próximo token que não deveria estar ali (geralmente `}`).

## Exemplo que GERA o erro
```c
// ❌ missing_semicolon.c
int main() {
    int x = 5
    return 0;  // ← erro reportado AQUI, mas o problema está na linha anterior
}
```

## Correção
```c
// ✅ missing_semicolon_fixed.c
int main() {
    int x = 5;   // ← adicione o ;
    return 0;
}
```

## Prevenção
- Leia a linha **anterior** ao erro reportado
- Use um editor com **syntax highlighting** (erros de `;` ficam óbvios)
- Habilite `-Wall` — o GCC avisa sobre statements sem efeito
- Formate o código consistentemente (um statement por linha)

## Referência
- C99 §6.8 (Statements and blocks)
"""
    },
    {
        "path": "c/errors/classic/expected_parenthesis",
        "title": "Erro: expected ')' before 'X'",
        "category": "c_errors_classic",
        "difficulty": "beginner",
        "tags": ["c", "syntax", "parenthesis"],
        "content": """# Erro: "expected ')' before 'X'"

## Sintoma
```
main.c:5:20: error: expected ')' before 'x'
    5 |     if (x > 0 && y < 10 {
      |                    ^
      |                    )
```

## Causa
Faltou um parêntese de fechamento `)` em uma expressão (geralmente `if`, `while`, `for`, ou chamada de função).

## Exemplo que GERA o erro
```c
// ❌ missing_paren.c
int main() {
    int x = 5, y = 3;
    if (x > 0 && y < 10 {  // falta )
        return 1;
    }
    return 0;
}
```

## Correção
```c
// ✅ missing_paren_fixed.c
int main() {
    int x = 5, y = 3;
    if (x > 0 && y < 10) {  // adicione )
        return 1;
    }
    return 0;
}
```

## Prevenção
- Conte os parênteses: cada `(` deve ter um `)` correspondente
- Use editores com **bracket matching** (VS Code, Vim, Emacs, Doxly)
- Habilite `-Wall -Wextra` — warnings ajudam a localizar o problema
- Escreva código com poucos níveis de aninhamento (refatore funções longas)

## Referência
- C99 §6.5 (Expressions)
"""
    },
    {
        "path": "c/errors/classic/incompatible_pointer_types",
        "title": "Erro: incompatible pointer types",
        "category": "c_errors_classic",
        "difficulty": "intermediate",
        "tags": ["c", "pointer", "type", "warning"],
        "content": """# Erro: "incompatible pointer types"

## Sintoma
```
warning: incompatible pointer types passing 'char *' to parameter of type 'int *'
```

## Causa
Você passou um ponteiro de um tipo para uma função que espera ponteiro de outro tipo. Em C, `int*` e `char*` **não são compatíveis** (diferente de C++ que tem conversões implícitas limitadas).

## Exemplo que GERA o erro
```c
// ❌ bad_pointer.c
#include <stdio.h>

void print_int(int *p) {
    printf("%d\\n", *p);
}

int main() {
    char c = 'A';
    print_int(&c);  // ❌ char* ≠ int*
    return 0;
}
```

## Correção
```c
// ✅ bad_pointer_fixed.c
#include <stdio.h>

void print_int(int *p) {
    printf("%d\\n", *p);
}

int main() {
    int x = 65;
    print_int(&x);  // ✅ tipos compatíveis
    return 0;
}
```

## Prevenção
- Use `-Werror=incompatible-pointer-types` (GCC 14+ torna isso erro)
- Prefira `void*` para APIs genéricas (ex: `malloc`, `qsort`)
- Use casts explícitos apenas quando tiver certeza do layout de memória
- Habilite `-Wall -Wextra` para pegar conversões suspeitas

## Referência
- C99 §6.5.16.1 (Simple assignment — pointer constraints)
- GCC 14 porting guide: `-Wincompatible-pointer-types` virou erro
"""
    },
    {
        "path": "c/errors/classic/dereferencing_incomplete_type",
        "title": "Erro: dereferencing pointer to incomplete type",
        "category": "c_errors_classic",
        "difficulty": "intermediate",
        "tags": ["c", "pointer", "struct", "incomplete-type"],
        "content": """# Erro: "dereferencing pointer to incomplete type"

## Sintoma
```
error: dereferencing pointer to incomplete type 'struct Foo'
    p->x = 10;
    ^~
```

## Causa
Você tentou acessar um membro de uma `struct` cujo **layout completo** o compilador não conhece. Isso acontece quando você usa apenas uma **forward declaration** (`struct Foo;`) sem incluir o header que define os membros.

## Exemplo que GERA o erro
```c
// ❌ incomplete.c
struct Foo;  // forward declaration (só diz "existe")

void set_x(struct Foo *p) {
    p->x = 10;  // ❌ compilador não sabe que Foo tem membro 'x'
}
```

## Correção
```c
// ✅ incomplete_fixed.c
#include "foo.h"  // header que define struct Foo { int x; };

void set_x(struct Foo *p) {
    p->x = 10;  // ✅ layout completo conhecido
}
```

## Prevenção
- Sempre inclua o header que **define** a struct, não apenas forward declare
- Forward declarations servem apenas para **ponteiros opacos** (quando você não acessa membros)
- Padrão de biblioteca: header público com forward decl + header privado com definição
- Use `clangd` ou `ccls` para navegação de tipos em tempo real

## Referência
- C99 §6.7.2.3 (Tags — incomplete types)
- Consult: `c/types/struct_basics`
"""
    },
    {
        "path": "c/errors/classic/integer_from_pointer",
        "title": "Erro: assignment makes integer from pointer without a cast",
        "category": "c_errors_classic",
        "difficulty": "intermediate",
        "tags": ["c", "pointer", "integer", "cast"],
        "content": """# Erro: "assignment makes integer from pointer without a cast"

## Sintoma
```
warning: assignment makes integer from pointer without a cast [-Wint-conversion]
    int x = "hello";
        ^
```

## Causa
Você atribuiu um ponteiro (ex: string literal, endereço de variável) a uma variável inteira sem cast explícito. Em C moderno, isso é quase sempre um bug.

## Exemplo que GERA o erro
```c
// ❌ int_from_ptr.c
int main() {
    int x = "hello";      // ❌ char* → int
    int y = &x;           // ❌ int* → int
    return 0;
}
```

## Correção
```c
// ✅ int_from_ptr_fixed.c
int main() {
    const char *s = "hello";  // ✅ ponteiro para string
    int *p = NULL;            // ✅ ponteiro para int
    int x = 42;               // ✅ inteiro normal
    return 0;
}
```

## Prevenção
- Use `-Werror=int-conversion` para transformar em erro
- Em C, **strings são `char*`**, nunca `int`
- Se precisa do endereço numérico, use `(uintptr_t)` de `<stdint.h>`
- Habilite `-Wall -Wextra` — esse warning é quase sempre bug real

## Referência
- C99 §6.5.16.1 (Simple assignment constraints)
- `<stdint.h>`: `uintptr_t`, `intptr_t`
"""
    },
    {
        "path": "c/errors/classic/pointer_from_integer",
        "title": "Erro: passing argument makes pointer from integer",
        "category": "c_errors_classic",
        "difficulty": "intermediate",
        "tags": ["c", "pointer", "integer", "function-argument"],
        "content": """# Erro: "passing argument 'N' of 'foo' makes pointer from integer without a cast"

## Sintoma
```
warning: passing argument 1 of 'printf' makes pointer from integer without a cast
    printf(42);
           ^~
```

## Causa
Você passou um inteiro onde a função espera um ponteiro. O caso mais comum: usar `printf(x)` em vez de `printf("%d", x)`.

## Exemplo que GERA o erro
```c
// ❌ ptr_from_int.c
#include <stdio.h>

int main() {
    int x = 42;
    printf(x);       // ❌ printf espera const char*, não int
    strlen(100);     // ❌ strlen espera const char*
    return 0;
}
```

## Correção
```c
// ✅ ptr_from_int_fixed.c
#include <stdio.h>
#include <string.h>

int main() {
    int x = 42;
    printf("%d", x);          // ✅ format string + argumento
    char buf[10];
    snprintf(buf, sizeof(buf), "%d", x);
    size_t len = strlen(buf); // ✅ ponteiro correto
    return 0;
}
```

## Prevenção
- Use `-Wformat` (incluído em `-Wall`) para validar `printf`/`scanf`
- Nunca passe inteiros diretamente para funções que esperam `char*`
- Use `snprintf` em vez de `sprintf` para evitar buffer overflow
- Habilite `-Wformat-security` para pegar `printf(user_input)`

## Referência
- C99 §7.19.6.1 (The fprintf function)
- `man 3 printf`, `man 3 strlen`
"""
    },
    {
        "path": "c/errors/classic/control_reaches_end_nonvoid",
        "title": "Erro: control reaches end of non-void function",
        "category": "c_errors_classic",
        "difficulty": "beginner",
        "tags": ["c", "function", "return", "warning"],
        "content": """# Erro: "control reaches end of non-void function"

## Sintoma
```
warning: control reaches end of non-void function [-Wreturn-type]
```

## Causa
Uma função declarada com tipo de retorno (ex: `int foo()`) pode terminar sem executar um `return`. O valor retornado é **indefinido** — pode ser lixo da pilha.

## Exemplo que GERA o erro
```c
// ❌ no_return.c
int is_positive(int x) {
    if (x > 0) {
        return 1;
    }
    // ❌ e se x <= 0? nenhum return!
}

int main() {
    int r = is_positive(-5);  // valor indefinido!
    return 0;
}
```

## Correção
```c
// ✅ no_return_fixed.c
int is_positive(int x) {
    if (x > 0) {
        return 1;
    }
    return 0;  // ✅ caminho explícito para todos os casos
}
```

## Prevenção
- Use `-Werror=return-type` (GCC já inclui em `-Wall`)
- Sempre tenha um `return` no final da função, mesmo que seja `return 0;`
- Para funções `void`, não precisa de `return` (mas `return;` é válido)
- Use `[[noreturn]]` (C23) ou `__attribute__((noreturn))` para funções que nunca retornam (ex: `exit()`)

## Referência
- C99 §6.9.1 (Function definitions)
- GCC: `-Wreturn-type`
"""
    },
    {
        "path": "c/errors/classic/unused_variable",
        "title": "Warning: unused variable 'x'",
        "category": "c_errors_classic",
        "difficulty": "beginner",
        "tags": ["c", "warning", "unused", "cleanup"],
        "content": """# Warning: "unused variable 'x'"

## Sintoma
```
warning: unused variable 'x' [-Wunused-variable]
    int x = 42;
        ^
```

## Causa
Você declarou uma variável local mas nunca a usou. Não é erro de compilação, mas indica código morto ou esquecimento.

## Exemplo que GERA o warning
```c
// ❌ unused.c
int main() {
    int x = 42;      // warning: unused variable
    int y = x + 1;   // OK: y é usado
    return y;
}
```

## Correção
```c
// ✅ unused_fixed.c
int main() {
    // Opção 1: remova a variável
    int y = 42 + 1;
    return y;

    // Opção 2: use a variável
    // int x = 42;
    // printf("%d", x);
    // return 0;
}
```

## Prevenção
- Use `-Werror=unused-variable` para transformar em erro em CI
- Variáveis intencionalmente não usadas: `(void)x;` para silenciar
- Em loops: `for (int i = 0; i < n; i++)` — `i` é usado, OK
- Use `clang-tidy` com `readability-unused-alias-decls`

## Referência
- GCC: `-Wunused-variable`, `-Wunused-but-set-variable`
- Clang: `-Wunused-variable`
"""
    },
    {
        "path": "c/errors/classic/format_type_mismatch",
        "title": "Erro: format '%d' expects 'int' but argument has type 'long'",
        "category": "c_errors_classic",
        "difficulty": "intermediate",
        "tags": ["c", "printf", "format", "type-mismatch"],
        "content": """# Erro: "format '%d' expects argument of type 'int', but argument has type 'long'"

## Sintoma
```
warning: format '%d' expects argument of type 'int', but argument 2 has type 'long int' [-Wformat=]
    printf("%d", big_number);
            ~^   ~~~~~~~~~~
            %ld
```

## Causa
O especificador de formato do `printf`/`scanf` não bate com o tipo real do argumento. Isso pode causar **leitura de lixo** ou **crash** em arquiteturas onde `int` e `long` têm tamanhos diferentes (ex: Windows 64-bit).

## Exemplo que GERA o erro
```c
// ❌ format_mismatch.c
#include <stdio.h>

int main() {
    long big = 1000000000L;
    printf("%d\\n", big);     // ❌ %d espera int, big é long
    
    size_t n = 100;
    printf("%d\\n", n);       // ❌ %d espera int, n é size_t (unsigned long)
    return 0;
}
```

## Correção
```c
// ✅ format_mismatch_fixed.c
#include <stdio.h>
#include <inttypes.h>

int main() {
    long big = 1000000000L;
    printf("%ld\\n", big);    // ✅ %ld para long
    
    size_t n = 100;
    printf("%zu\\n", n);      // ✅ %zu para size_t
    
    int64_t x = INT64_C(9999999999);
    printf("%" PRId64 "\\n", x);  // ✅ portátil para int64_t
    return 0;
}
```

## Tabela de especificadores comuns
| Tipo | Especificador |
|------|--------------|
| `int` | `%d` |
| `long` | `%ld` |
| `long long` | `%lld` |
| `unsigned int` | `%u` |
| `size_t` | `%zu` |
| `int64_t` | `%" PRId64 "` |
| `double` | `%f` ou `%g` |
| `char*` | `%s` |

## Prevenção
- Use `-Wformat` (incluído em `-Wall`)
- Use `-Wformat=2` para checks mais rigorosos
- Para tipos de `<stdint.h>`, use macros de `<inttypes.h>` (`PRId64`, `PRIu32`, etc.)
- Em C++, prefira `std::cout` ou `fmt::format` (type-safe)

## Referência
- C99 §7.19.6.1 (The fprintf function)
- `man 3 printf`
"""
    },
    {
        "path": "c/errors/classic/pointer_integer_comparison",
        "title": "Erro: comparison between pointer and integer",
        "category": "c_errors_classic",
        "difficulty": "intermediate",
        "tags": ["c", "pointer", "comparison", "null"],
        "content": """# Erro: "comparison between pointer and integer"

## Sintoma
```
warning: comparison between pointer and integer
    if (ptr == 0) { ... }
              ^
```

## Causa
Você comparou um ponteiro com um inteiro não-nulo. Comparar com `0` ou `NULL` é válido, mas comparar com outros inteiros (ex: `1`, `-1`) quase sempre é bug.

## Exemplo que GERA o erro
```c
// ❌ ptr_int_cmp.c
#include <stdio.h>

int main() {
    char *p = "hello";
    if (p == 1) {        // ❌ ponteiro vs inteiro não-nulo
        printf("impossível\\n");
    }
    return 0;
}
```

## Correção
```c
// ✅ ptr_int_cmp_fixed.c
#include <stdio.h>

int main() {
    char *p = "hello";
    if (p == NULL) {     // ✅ ponteiro vs NULL (0)
        printf("nulo\\n");
    }
    if (p != NULL) {     // ✅ também válido
        printf("%s\\n", p);
    }
    return 0;
}
```

## Prevenção
- Compare ponteiros apenas com `NULL` ou outros ponteiros
- Use `-Werror=pointer-integer-compare` em CI
- Em C23, `NULL` é `nullptr` (type-safe)
- Nunca use `if (p == 0)` — prefira `if (p == NULL)` ou `if (!p)`

## Referência
- C99 §6.5.9 (Equality operators)
- C23: `nullptr` keyword
"""
    },
    {
        "path": "c/errors/classic/array_subscript_out_of_bounds",
        "title": "Erro: array subscript is above array bounds",
        "category": "c_errors_classic",
        "difficulty": "intermediate",
        "tags": ["c", "array", "bounds", "buffer-overflow"],
        "content": """# Erro: "array subscript is above array bounds"

## Sintoma
```
warning: array subscript 10 is above array bounds of 'int[10]' [-Warray-bounds]
    arr[10] = 42;
    ~~~~^~~~
```

## Causa
Você acessou um array fora dos limites válidos. Arrays em C vão de `0` a `N-1`. Acessar índice `N` ou maior é **comportamento indefinido** — pode corromper memória, causar crash, ou "funcionar" silenciosamente.

## Exemplo que GERA o erro
```c
// ❌ out_of_bounds.c
int main() {
    int arr[10];
    for (int i = 0; i <= 10; i++) {  // ❌ i vai até 10, mas arr[10] não existe
        arr[i] = i;
    }
    return 0;
}
```

## Correção
```c
// ✅ out_of_bounds_fixed.c
#define N 10
int main() {
    int arr[N];
    for (int i = 0; i < N; i++) {  // ✅ i vai de 0 a 9
        arr[i] = i;
    }
    return 0;
}
```

## Prevenção
- Use `< N` em vez de `<= N` em loops sobre arrays
- Compile com `-fsanitize=address` (ASan) para detectar em runtime
- Use `sizeof(arr)/sizeof(arr[0])` para tamanho dinâmico
- Em C++, prefira `std::array` ou `std::vector` com `.at()` (lança exceção)
- Use `clang-tidy` com `cert-arr39-c` (array bounds)

## Referência
- C99 §6.5.2.1 (Array subscripting)
- ASan: https://clang.llvm.org/docs/AddressSanitizer.html
"""
    },
    {
        "path": "c/errors/classic/stack_smashing",
        "title": "Erro: stack smashing detected (buffer overflow)",
        "category": "c_errors_classic",
        "difficulty": "advanced",
        "tags": ["c", "security", "buffer-overflow", "stack-protector"],
        "content": """# Erro: "*** stack smashing detected ***: terminated"

## Sintoma
```
*** stack smashing detected ***: terminated
Aborted (core dumped)
```

## Causa
Um **buffer overflow** escreveu além dos limites de um array na pilha, corrompendo o **stack canary** (valor de proteção inserido pelo compilador). Quando a função retorna, o canary está diferente → aborta para evitar exploração.

## Exemplo que GERA o erro
```c
// ❌ stack_smash.c
#include <string.h>

void vulnerable(const char *input) {
    char buf[16];
    strcpy(buf, input);  // ❌ se input > 15 chars, overflow!
}

int main(int argc, char **argv) {
    vulnerable(argv[1]);  // passe string longa
    return 0;
}
```

```bash
$ gcc -fstack-protector-strong stack_smash.c -o ss
$ ./ss "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
*** stack smashing detected ***: terminated
```

## Correção
```c
// ✅ stack_smash_fixed.c
#include <string.h>
#include <stdio.h>

void safe(const char *input) {
    char buf[16];
    strncpy(buf, input, sizeof(buf) - 1);  // ✅ limita cópia
    buf[sizeof(buf) - 1] = '\\0';           // ✅ null-termina
}

int main(int argc, char **argv) {
    if (argc > 1) safe(argv[1]);
    return 0;
}
```

## Prevenção
- **Nunca** use `strcpy`, `sprintf`, `strcat` — use `strncpy`, `snprintf`, `strncat`
- Compile com `-fstack-protector-strong` (padrão no GCC moderno)
- Use `-fsanitize=address` em desenvolvimento
- Use `strlcpy` (BSD) ou `strcpy_s` (C11 Annex K) quando disponível
- Em C++, use `std::string` e `std::vector`

## Referência
- GCC: `-fstack-protector`, `-fstack-protector-strong`, `-fstack-protector-all`
- OWASP: Buffer Overflow
- Consult: `c/sanitizer/asan`
"""
    },
    # ═══════════════════════════════════════════════════════════════════════
    # ERROS DE LINKER (5)
    # ═══════════════════════════════════════════════════════════════════════
    {
        "path": "c/errors/linker/undefined_reference_main",
        "title": "Erro: undefined reference to 'main'",
        "category": "c_errors_linker",
        "difficulty": "beginner",
        "tags": ["c", "linker", "main", "entry-point"],
        "content": """# Erro: "undefined reference to 'main'"

## Sintoma
```
/usr/lib/gcc/x86_64-linux-gnu/13/../../../x86_64-linux-gnu/Scrt1.o: in function `_start':
(.text+0x1b): undefined reference to `main'
collect2: error: ld returned 1 exit status
```

## Causa
O linker não encontrou a função `main()`, que é o ponto de entrada padrão de programas C. Você provavelmente compilou apenas bibliotecas ou esqueceu o arquivo com `main()`.

## Exemplo que GERA o erro
```c
// utils.c (sem main!)
int add(int a, int b) { return a + b; }
```

```bash
$ gcc utils.c -o app
/usr/bin/ld: undefined reference to `main'
```

## Correção
```c
// main.c
int add(int a, int b);  // ou #include "utils.h"

int main() {
    return add(2, 3);
}
```

```bash
$ gcc main.c utils.c -o app   # ✅ compile todos os .c
```

## Prevenção
- Sempre tenha UM arquivo com `int main()` no executável final
- Para bibliotecas: compile com `-c` (gera `.o`, não tenta linkar)
  ```bash
  gcc -c utils.c -o utils.o   # ✅ só compila
  gcc main.c utils.o -o app   # ✅ linka depois
  ```
- Para shared libraries: use `-shared -fPIC`
- Verifique `nm app.o | grep ' T main'` para confirmar símbolo

## Referência
- C99 §5.1.2.2.1 (Program startup — `main` function)
- `man gcc` (Link Options)
"""
    },
    {
        "path": "c/errors/linker/cannot_find_library",
        "title": "Erro: cannot find -lfoo",
        "category": "c_errors_linker",
        "difficulty": "intermediate",
        "tags": ["c", "linker", "library", "ld"],
        "content": """# Erro: "cannot find -lfoo"

## Sintoma
```
/usr/bin/ld: cannot find -lfoo: No such file or directory
collect2: error: ld returned 1 exit status
```

## Causa
O linker não encontrou a biblioteca `libfoo.so` ou `libfoo.a` nos diretórios de busca padrão.

## Exemplo que GERA o erro
```bash
$ gcc main.c -lfoo -o app
/usr/bin/ld: cannot find -lfoo
```

## Correção
```bash
# Opção 1: Instale a biblioteca (ex: Ubuntu)
sudo apt install libfoo-dev

# Opção 2: Especifique o diretório com -L
gcc main.c -L/path/to/lib -lfoo -o app

# Opção 3: Use caminho absoluto
gcc main.c /path/to/libfoo.so -o app

# Opção 4: Adicione ao LD_LIBRARY_PATH (runtime)
export LD_LIBRARY_PATH=/path/to/lib:$LD_LIBRARY_PATH
```

## Prevenção
- Use `pkg-config --libs foo` para flags corretas
- Em CMake: `find_package(Foo REQUIRED)` + `target_link_libraries(app Foo::Foo)`
- Verifique `ldconfig -p | grep foo` para bibliotecas instaladas
- Para bibliotecas locais, use `-Wl,-rpath,/path/to/lib` (embed path no executável)

## Referência
- `man ld` (Linker)
- `man pkg-config`
- CMake: `target_link_libraries`
"""
    },
    {
        "path": "c/errors/linker/relocation_truncated",
        "title": "Erro: relocation truncated to fit",
        "category": "c_errors_linker",
        "difficulty": "advanced",
        "tags": ["c", "linker", "relocation", "large-code"],
        "content": """# Erro: "relocation truncated to fit: R_X86_64_32 against `.data'"

## Sintoma
```
/usr/bin/ld: main.o: relocation R_X86_64_32 against `.data' can not be used when making a PIE object; recompile with -fPIE
```

## Causa
O código é muito grande ou usa muitos símbolos globais, e o modelo de relocação padrão (32-bit offsets) não comporta. Comum em kernels, drivers, ou programas com muitos dados globais.

## Correção
```bash
# Opção 1: Compile com -fPIC -fPIE (Position Independent Code)
gcc -fPIC -fPIE main.c -o main

# Opção 2: Use modelo de código grande (x86-64)
gcc -mcmodel=large main.c -o main

# Opção 3: Para kernels/modules
gcc -fno-pie -no-pie main.c -o main
```

## Prevenção
- Para bibliotecas compartilhadas: sempre `-fPIC`
- Para executáveis modernos: `-fPIE -pie` (padrão no GCC recente)
- Evite muitos símbolos globais — use `static` para escopo de arquivo
- Em projetos grandes, use CMake com `POSITION_INDEPENDENT_CODE ON`

## Referência
- GCC: `-fPIC`, `-fPIE`, `-mcmodel=`
- `man gcc` (Code Gen Options)
"""
    },
    {
        "path": "c/errors/linker/duplicate_symbol",
        "title": "Erro: duplicate symbol '_foo'",
        "category": "c_errors_linker",
        "difficulty": "intermediate",
        "tags": ["c", "linker", "duplicate", "odr"],
        "content": """# Erro: "duplicate symbol '_foo'"

## Sintoma
```
duplicate symbol '_foo' in:
    main.o
    utils.o
ld: 1 duplicate symbol for architecture x86_64
```

## Causa
O símbolo `foo` foi definido em mais de um arquivo objeto. Geralmente acontece quando você **define** (não apenas declara) uma variável ou função em um header incluído por múltiplos `.c`.

## Exemplo que GERA o erro
```c
// ❌ config.h
int global_config = 42;  // definição em header!

// main.c
#include "config.h"

// utils.c
#include "config.h"  // segunda definição!
```

## Correção
```c
// ✅ config.h
extern int global_config;  // apenas declaração

// config.c
#include "config.h"
int global_config = 42;    // única definição

// main.c e utils.c
#include "config.h"  // OK
```

## Prevenção
- Headers: apenas **declarações** (`extern`, protótipos), nunca definições
- Use **include guards** (`#ifndef CONFIG_H`)
- Variáveis globais: defina em UM `.c`, declare `extern` no header
- Funções pequenas em headers: use `static inline`
- C23: `constexpr` para constantes em headers

## Referência
- C99 §6.9 (External definitions)
- One Definition Rule (ODR)
"""
    },
    {
        "path": "c/errors/linker/section_type_conflict",
        "title": "Erro: section type conflict for 'foo'",
        "category": "c_errors_linker",
        "difficulty": "advanced",
        "tags": ["c", "linker", "section", "attribute"],
        "content": """# Erro: "section type conflict for 'foo'"

## Sintoma
```
error: foo causes a section type conflict with bar
```

## Causa
Dois símbolos com **atributos de seção** incompatíveis foram colocados na mesma seção. Comum com `__attribute__((section("...")))` ou `#pragma GCC section`.

## Exemplo que GERA o erro
```c
// ❌ section_conflict.c
__attribute__((section(".data"))) int x = 1;
__attribute__((section(".data"))) const int y = 2;  // const vai para .rodata!
```

## Correção
```c
// ✅ section_conflict_fixed.c
__attribute__((section(".my_data"))) int x = 1;
__attribute__((section(".my_rodata"))) const int y = 2;
```

## Prevenção
- Não misture dados mutáveis e `const` na mesma seção customizada
- Use seções separadas para `.data`, `.rodata`, `.bss`
- Em embedded: consulte o linker script do seu target
- Evite `__attribute__((section))` a menos que necessário (ex: drivers, kernels)

## Referência
- GCC: `__attribute__((section("name")))`
- Linker scripts: `man ld`
"""
    },
    # ═══════════════════════════════════════════════════════════════════════
    # ERROS DE RUNTIME C (5)
    # ═══════════════════════════════════════════════════════════════════════
    {
        "path": "c/errors/runtime/segmentation_fault",
        "title": "Erro: Segmentation fault (core dumped)",
        "category": "c_errors_runtime",
        "difficulty": "intermediate",
        "tags": ["c", "runtime", "segfault", "memory", "pointer"],
        "content": """# Erro: "Segmentation fault (core dumped)"

## Sintoma
```
Segmentation fault (core dumped)
```

## Causa
O programa acessou memória que não lhe pertence. Causas comuns:
1. **Dereferenciar ponteiro nulo:** `int *p = NULL; *p = 42;`
2. **Acessar array fora dos limites:** `int arr[10]; arr[10] = 42;`
3. **Use-after-free:** `free(p); *p = 42;`
4. **Stack overflow:** recursão infinita
5. **Double free:** `free(p); free(p);`

## Exemplo que GERA o erro
```c
// ❌ segfault.c
#include <stdlib.h>

int main() {
    int *p = NULL;
    *p = 42;  // ❌ dereferência de NULL
    return 0;
}
```

## Como diagnosticar

### Passo 1: Compile com debug symbols
```bash
gcc -g -fsanitize=address segfault.c -o segfault
./segfault
```

ASan vai mostrar exatamente onde ocorreu o acesso inválido:
```
ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000
    #0 0x401134 in main segfault.c:5
```

### Passo 2: Use GDB
```bash
gcc -g segfault.c -o segfault
gdb ./segfault
(gdb) run
Program received signal SIGSEGV, Segmentation fault.
(gdb) backtrace
#0  0x0000000000401134 in main () at segfault.c:5
(gdb) print p
$1 = (int *) 0x0
```

### Passo 3: Valgrind (alternativa ao ASan)
```bash
valgrind --leak-check=full ./segfault
```

## Correção
```c
// ✅ segfault_fixed.c
#include <stdlib.h>
#include <stdio.h>

int main() {
    int *p = malloc(sizeof(int));
    if (p == NULL) {
        fprintf(stderr, "malloc failed\\n");
        return 1;
    }
    *p = 42;  // ✅ p é válido
    printf("%d\\n", *p);
    free(p);
    return 0;
}
```

## Prevenção
- Sempre verifique retorno de `malloc`/`calloc`
- Compile com `-fsanitize=address` em desenvolvimento
- Use `-g` para debug symbols
- Inicialize ponteiros com `NULL`
- Após `free(p)`, faça `p = NULL;`
- Use `clang-tidy` com `null-dereference` checks

## Referência
- ASan: https://clang.llvm.org/docs/AddressSanitizer.html
- GDB: `man gdb`
- Valgrind: https://valgrind.org/docs/manual/quick-start.html
"""
    },
    {
        "path": "c/errors/runtime/bus_error",
        "title": "Erro: Bus error (core dumped)",
        "category": "c_errors_runtime",
        "difficulty": "advanced",
        "tags": ["c", "runtime", "bus-error", "alignment", "mmap"],
        "content": """# Erro: "Bus error (core dumped)"

## Sintoma
```
Bus error (core dumped)
```

## Causa
Acesso a memória com **alinhamento inválido** ou mmap de arquivo maior que o disco. Menos comum que segfault, mas indica problemas específicos:
1. **Acesso desalinhado:** `int *p = (int*)(char_ptr + 1); *p = 42;` (em arquiteturas que exigem alinhamento, ex: ARM, SPARC)
2. **mmap de arquivo truncado:** mapeou região além do tamanho real do arquivo
3. **Acesso a memória não-mapeada:** similar a segfault, mas em regiões específicas

## Exemplo que GERA o erro
```c
// ❌ bus_error.c (em ARM/SPARC)
#include <stdint.h>

int main() {
    char buf[10];
    int *p = (int*)(buf + 1);  // desalinhado!
    *p = 42;                   // Bus error em arquiteturas strict
    return 0;
}
```

## Correção
```c
// ✅ bus_error_fixed.c
#include <stdint.h>
#include <string.h>

int main() {
    char buf[10];
    int value = 42;
    memcpy(buf + 1, &value, sizeof(int));  // ✅ copia byte-a-byte
    return 0;
}
```

## Prevenção
- Use `memcpy` para copiar dados entre buffers desalinhados
- Em ARM: compile com `-munaligned-access` (permite acessos desalinhados, mas lentos)
- Para mmap: verifique tamanho do arquivo antes de mapear
- Use `-fsanitize=address` para detectar acessos inválidos

## Referência
- POSIX: `SIGBUS` signal
- ARM: Alignment faults
"""
    },
    {
        "path": "c/errors/runtime/double_free",
        "title": "Erro: double free or corruption",
        "category": "c_errors_runtime",
        "difficulty": "advanced",
        "tags": ["c", "runtime", "double-free", "memory", "asan"],
        "content": """# Erro: "double free or corruption (!prev)"

## Sintoma
```
free(): double free detected in tcache 2
Aborted (core dumped)
```

## Causa
Você chamou `free()` duas vezes no mesmo ponteiro. O segundo `free` corrompe o heap porque o bloco já foi devolvido ao allocator.

## Exemplo que GERA o erro
```c
// ❌ double_free.c
#include <stdlib.h>

int main() {
    int *p = malloc(sizeof(int));
    *p = 42;
    free(p);
    free(p);  // ❌ segunda vez!
    return 0;
}
```

## Correção
```c
// ✅ double_free_fixed.c
#include <stdlib.h>

int main() {
    int *p = malloc(sizeof(int));
    *p = 42;
    free(p);
    p = NULL;  // ✅ evita double free acidental
    // free(p);  // free(NULL) é seguro (no-op)
    return 0;
}
```

## Como diagnosticar
```bash
gcc -fsanitize=address double_free.c -o df
./df
```

ASan reporta:
```
ERROR: AddressSanitizer: attempting double-free on 0x602000000010
    #0 0x7f... in free
    #1 0x401134 in main double_free.c:7
```

## Prevenção
- Após `free(p)`, sempre faça `p = NULL;`
- Use `-fsanitize=address` em desenvolvimento
- Em C++, prefira smart pointers (`std::unique_ptr`, `std::shared_ptr`)
- Use Valgrind: `valgrind --tool=memcheck ./app`
- Regra: **quem aloca, quem libera** — documente ownership

## Referência
- ASan: https://clang.llvm.org/docs/AddressSanitizer.html
- Valgrind: https://valgrind.org/docs/manual/mc-manual.html
"""
    },
    {
        "path": "c/errors/runtime/heap_buffer_overflow",
        "title": "Erro: heap-buffer-overflow (ASan)",
        "category": "c_errors_runtime",
        "difficulty": "advanced",
        "tags": ["c", "runtime", "asan", "heap", "buffer-overflow"],
        "content": """# Erro: "heap-buffer-overflow" (detectado por ASan)

## Sintoma
```
==12345==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x602000000010
    #0 0x401234 in main program.c:10
```

## Causa
Você escreveu ou leu além dos limites de um buffer alocado no heap (`malloc`/`calloc`/`realloc`). Diferente de stack overflow, este é no heap.

## Exemplo que GERA o erro
```c
// ❌ heap_overflow.c
#include <stdlib.h>
#include <string.h>

int main() {
    char *buf = malloc(10);
    strcpy(buf, "string muito longa que estoura o buffer");  // ❌ overflow!
    free(buf);
    return 0;
}
```

## Como diagnosticar
```bash
gcc -fsanitize=address -g heap_overflow.c -o ho
./ho
```

Saída do ASan:
```
ERROR: AddressSanitizer: heap-buffer-overflow on address 0x602000000010
READ of size 37 at 0x602000000010 thread T0
    #0 0x7f... in __interceptor_strcpy
    #1 0x401134 in main heap_overflow.c:6
```

## Correção
```c
// ✅ heap_overflow_fixed.c
#include <stdlib.h>
#include <string.h>
#include <stdio.h>

int main() {
    const char *src = "string muito longa";
    size_t len = strlen(src) + 1;
    char *buf = malloc(len);  // ✅ aloca tamanho correto
    if (buf) {
        strncpy(buf, src, len);
        buf[len - 1] = '\\0';
        printf("%s\\n", buf);
        free(buf);
    }
    return 0;
}
```

## Prevenção
- Sempre aloque `strlen(s) + 1` para strings (inclui `\\0`)
- Use `strncpy` ou `strlcpy` em vez de `strcpy`
- Compile com `-fsanitize=address` em desenvolvimento
- Em C++, use `std::string` e `std::vector`
- Use `clang-tidy` com `cert-str34-c` (string null termination)

## Referência
- ASan: https://clang.llvm.org/docs/AddressSanitizer.html
- `man 3 strncpy`, `man 3 strlcpy`
"""
    },
    {
        "path": "c/errors/runtime/use_after_free",
        "title": "Erro: use-after-free (ASan)",
        "category": "c_errors_runtime",
        "difficulty": "advanced",
        "tags": ["c", "runtime", "asan", "use-after-free", "dangling-pointer"],
        "content": """# Erro: "use-after-free" (detectado por ASan)

## Sintoma
```
==12345==ERROR: AddressSanitizer: heap-use-after-free on address 0x602000000010
    #0 0x401234 in main program.c:12
```

## Causa
Você acessou (leu ou escreveu) memória após ter chamado `free()` nela. O ponteiro agora é **dangling** — aponta para memória que pode ter sido reutilizada.

## Exemplo que GERA o erro
```c
// ❌ use_after_free.c
#include <stdlib.h>
#include <stdio.h>

int main() {
    int *p = malloc(sizeof(int));
    *p = 42;
    free(p);
    printf("%d\\n", *p);  // ❌ use-after-free!
    return 0;
}
```

## Como diagnosticar
```bash
gcc -fsanitize=address -g use_after_free.c -o uaf
./uaf
```

Saída do ASan:
```
ERROR: AddressSanitizer: heap-use-after-free on address 0x602000000010
READ of size 4 at 0x602000000010 thread T0
    #0 0x401134 in main use_after_free.c:8
```

## Correção
```c
// ✅ use_after_free_fixed.c
#include <stdlib.h>
#include <stdio.h>

int main() {
    int *p = malloc(sizeof(int));
    *p = 42;
    printf("%d\\n", *p);  // ✅ usa ANTES de liberar
    free(p);
    p = NULL;  // ✅ evita uso acidental depois
    return 0;
}
```

## Prevenção
- **Ordem correta:** use → libere → NULL
- Após `free(p)`, sempre `p = NULL;`
- Use `-fsanitize=address` em desenvolvimento
- Em C++, use `std::unique_ptr` (libera automaticamente)
- Regra de ownership: documente quem é dono do ponteiro
- Use `clang-tidy` com `cert-env33-c` (dangling pointers)

## Referência
- ASan: https://clang.llvm.org/docs/AddressSanitizer.html
- CWE-416: Use After Free (https://cwe.mitre.org/data/definitions/416.html)
"""
    },
    # ═══════════════════════════════════════════════════════════════════════
    # ERROS PYTHON COMUNS (5)
    # ═══════════════════════════════════════════════════════════════════════
    {
        "path": "python/errors/classic/module_not_found",
        "title": "Erro: ModuleNotFoundError: No module named 'X'",
        "category": "python_errors_classic",
        "difficulty": "beginner",
        "tags": ["python", "import", "module", "pip"],
        "content": """# Erro: "ModuleNotFoundError: No module named 'X'"

## Sintoma
```
Traceback (most recent call last):
  File "app.py", line 1, in <module>
    import requests
ModuleNotFoundError: No module named 'requests'
```

## Causa
O módulo `X` não está instalado no ambiente Python atual, ou o `sys.path` não inclui o diretório onde ele está.

## Exemplo que GERA o erro
```python
# ❌ missing_module.py
import requests  # ModuleNotFoundError se não instalado

response = requests.get("https://example.com")
```

## Correção
```bash
# Opção 1: Instale o pacote
pip install requests

# Opção 2: Se usa venv, ative primeiro
source venv/bin/activate  # Linux/Mac
venv\\Scripts\\activate   # Windows
pip install requests

# Opção 3: Verifique qual Python está rodando
which python   # Linux/Mac
where python   # Windows
python -m pip install requests
```

```python
# ✅ missing_module_fixed.py
import requests  # após pip install

response = requests.get("https://example.com")
print(response.status_code)
```

## Prevenção
- Use `requirements.txt` ou `pyproject.toml` para dependências
- Sempre use virtual environments (`venv`, `conda`, `poetry`)
- Verifique `pip list` para ver pacotes instalados
- Em scripts: `python -m pip install -r requirements.txt`
- Confirme que está usando o Python do venv: `which python` deve mostrar `.../venv/bin/python`

## Diagnóstico rápido
```bash
python -c "import sys; print(sys.executable)"  # qual Python?
python -m pip list  # pacotes instalados
python -c "import requests"  # testa import
```

## Referência
- PEP 394 (The `python` Command on Unix-Like Systems)
- `pip install` documentation
- Consult: `python/basic/30_days/day_23_virtual_environment`
"""
    },
    {
        "path": "python/errors/classic/indentation_error",
        "title": "Erro: IndentationError: unexpected indent",
        "category": "python_errors_classic",
        "difficulty": "beginner",
        "tags": ["python", "syntax", "indentation", "whitespace"],
        "content": """# Erro: "IndentationError: unexpected indent"

## Sintoma
```
  File "app.py", line 5
    print(x)
    ^
IndentationError: unexpected indent
```

## Causa
Python usa indentação para definir blocos (em vez de `{}`). Misturar tabs e espaços, ou indentar onde não deve, causa este erro.

## Exemplo que GERA o erro
```python
# ❌ bad_indent.py
def hello():
    print("hello")
      print("world")  # ❌ indentação extra inesperada
```

Ou misturar tabs e espaços:
```python
# ❌ mixed_indent.py
def hello():
\\tprint("hello")    # tab
    print("world")   # 4 espaços
```

## Correção
```python
# ✅ good_indent.py
def hello():
    print("hello")
    print("world")  # mesma indentação
```

## Prevenção
- Use **4 espaços** (padrão PEP 8), nunca tabs
- Configure seu editor para inserir espaços ao pressionar Tab
- No VS Code: `"editor.insertSpaces": true`, `"editor.tabSize": 4`
- No Vim: `set expandtab tabstop=4 shiftwidth=4`
- Use `python -m py_compile app.py` para verificar sintaxe antes de rodar
- Use `black` ou `ruff format` para formatar automaticamente

## Ferramentas
```bash
# Verificar indentação
python -m py_compile app.py

# Formatar automaticamente
pip install black
black app.py

# Lint
pip install ruff
ruff check app.py
```

## Referência
- PEP 8 (Style Guide — Indentation)
- Python docs: Indentation
"""
    },
    {
        "path": "python/errors/classic/none_type_not_subscriptable",
        "title": "Erro: TypeError: 'NoneType' object is not subscriptable",
        "category": "python_errors_classic",
        "difficulty": "intermediate",
        "tags": ["python", "type", "none", "subscript"],
        "content": """# Erro: "TypeError: 'NoneType' object is not subscriptable"

## Sintoma
```
Traceback (most recent call last):
  File "app.py", line 3, in <module>
    print(result[0])
TypeError: 'NoneType' object is not subscriptable
```

## Causa
Você tentou usar `[]` (subscript) em uma variável que é `None`. Geralmente acontece quando uma função não retorna nada (retorna `None` implicitamente) e você tenta indexar o resultado.

## Exemplo que GERA o erro
```python
# ❌ none_subscript.py
def get_items():
    items = [1, 2, 3]
    # esqueceu o return!

result = get_items()
print(result[0])  # ❌ result é None
```

## Correção
```python
# ✅ none_subscript_fixed.py
def get_items():
    items = [1, 2, 3]
    return items  # ✅ retorna a lista

result = get_items()
if result is not None:  # ✅ check defensivo
    print(result[0])
else:
    print("Nenhum item encontrado")
```

## Casos comuns
```python
# 1. list.sort() retorna None (ordena in-place)
arr = [3, 1, 2]
sorted_arr = arr.sort()  # ❌ sorted_arr é None
# ✅ Use: arr.sort() ou sorted_arr = sorted(arr)

# 2. dict.get() com chave ausente retorna None
d = {"a": 1}
print(d["b"][0])  # ❌ d["b"] é None

# 3. re.match() retorna None se não achar
import re
m = re.match(r"\\d+", "abc")
print(m.group(0))  # ❌ m é None
```

## Prevenção
- Sempre verifique `if result is not None:` antes de subscript
- Use `result or default` para valores fallback
- Funções devem sempre ter `return` explícito
- Use type hints: `def get_items() -> list[int]:`
- Use `mypy` para detectar `None` em tempo de tipo

## Referência
- Python docs: None
- PEP 484 (Type Hints)
"""
    },
    {
        "path": "python/errors/classic/file_not_found",
        "title": "Erro: FileNotFoundError: [Errno 2] No such file or directory",
        "category": "python_errors_classic",
        "difficulty": "beginner",
        "tags": ["python", "io", "file", "path"],
        "content": """# Erro: "FileNotFoundError: [Errno 2] No such file or directory: 'data.txt'"

## Sintoma
```
Traceback (most recent call last):
  File "app.py", line 2, in <module>
    with open("data.txt") as f:
FileNotFoundError: [Errno 2] No such file or directory: 'data.txt'
```

## Causa
O arquivo não existe no caminho especificado, ou o caminho está relativo ao diretório errado (o CWD do processo, não do script).

## Exemplo que GERA o erro
```python
# ❌ file_not_found.py
with open("data.txt") as f:  # ❌ arquivo não existe
    content = f.read()
```

## Correção
```python
# ✅ file_not_found_fixed.py
from pathlib import Path

# Opção 1: Verifique se existe antes
path = Path("data.txt")
if path.exists():
    content = path.read_text()
else:
    print(f"Arquivo não encontrado: {path.absolute()}")

# Opção 2: Use caminho absoluto baseado no script
script_dir = Path(__file__).parent
data_path = script_dir / "data.txt"
content = data_path.read_text()

# Opção 3: Crie o arquivo se não existir
path = Path("data.txt")
path.touch(exist_ok=True)  # cria vazio se não existir
```

## Diagnóstico
```python
import os
print("CWD:", os.getcwd())  # onde o Python está rodando?
print("Existe?", os.path.exists("data.txt"))
print("Lista:", os.listdir("."))  # o que tem no diretório?
```

## Prevenção
- Use `Path(__file__).parent / "data.txt"` para caminhos relativos ao script
- Sempre verifique `path.exists()` antes de abrir
- Use `try/except FileNotFoundError` para tratamento gracioso
- Em projetos: use `pyproject.toml` com `package-data` para incluir arquivos
- Documente onde os arquivos de entrada devem estar

## Referência
- Python docs: `pathlib.Path`
- Python docs: `os.path`
"""
    },
    {
        "path": "python/errors/classic/syntax_error",
        "title": "Erro: SyntaxError: invalid syntax",
        "category": "python_errors_classic",
        "difficulty": "beginner",
        "tags": ["python", "syntax", "parse"],
        "content": """# Erro: "SyntaxError: invalid syntax"

## Sintoma
```
  File "app.py", line 5
    if x = 10:
         ^
SyntaxError: invalid syntax
```

## Causa
O código viola a gramática do Python. O `^` aponta para onde o parser **parou**, mas o erro real pode estar na linha anterior (ex: parêntese não fechado).

## Erros comuns

### 1. `=` em vez de `==`
```python
# ❌
if x = 10:
# ✅
if x == 10:
```

### 2. Parêntese/colchete/chave não fechado
```python
# ❌
print("hello"
# ✅
print("hello")
```

### 3. Vírgula faltando em lista/dict
```python
# ❌
items = [1 2 3]
# ✅
items = [1, 2, 3]
```

### 4. Palavra-chave como nome de variável
```python
# ❌
class = "Python"  # class é reservada
# ✅
class_name = "Python"
```

### 5. Indentação após `:`
```python
# ❌
def hello():
print("hello")  # falta indent
# ✅
def hello():
    print("hello")
```

## Prevenção
- Use um editor com **syntax highlighting** (erros ficam visíveis)
- Use `python -m py_compile app.py` para verificar antes de rodar
- Use `ruff check` ou `flake8` para linting
- Python 3.10+ tem mensagens de erro muito melhores — atualize!
- Palavras reservadas: `import keyword; print(keyword.kwlist)`

## Ferramentas
```bash
# Verificar sintaxe
python -m py_compile app.py

# Lint moderno
pip install ruff
ruff check app.py

# Formatar
pip install black
black app.py
```

## Referência
- Python docs: Lexical analysis
- PEP 8 (Style Guide)
- `keyword.kwlist`
"""
    },
]


class BucketAClassicErrorsConverter(BaseCanonicalConverter):
    """
    Converter para a Camada 1 do Bucket A: 30 erros clássicos pedagógicos.
    
    Fonte: Conteúdo original baseado em experiência prática + documentação GCC/Clang/Python.
    Formato: Sintoma → Causa → Exemplo → Correção → Prevenção → Referência.
    """

    category = "bucket_a_classic_errors"
    canonical_filename = "bucket_a_classic_errors.jsonl"

    def __init__(self):
        self.output_dir = Path.home() / ".doxoade" / "consult" / "canonical"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.output_path = self.output_dir / self.canonical_filename

    def _extract_keywords(self, title: str, content: str) -> str:
        """Extrai palavras-chave do título e conteúdo para o FTS5."""
        import re
        text = (title + " " + content[:500]).lower()
        stopwords = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at", "to",
            "for", "of", "with", "by", "from", "is", "are", "was", "were",
            "be", "been", "being", "have", "has", "had", "do", "does", "did",
            "will", "would", "could", "should", "may", "might", "must",
            "can", "this", "that", "these", "those", "it", "its", "error",
            "erro", "warning", "aviso", "sintoma", "causa", "correção",
        }
        words = re.findall(r"\b[a-z_][a-z0-9_]{2,}\b", text)
        keywords = [w for w in words if w not in stopwords]
        seen = set()
        unique = []
        for kw in keywords:
            if kw not in seen:
                seen.add(kw)
                unique.append(kw)
        return " ".join(unique[:15])

    def convert(self, force: bool = False) -> Path:
        """Gera o JSONL canônico com os 30 erros clássicos."""
        if self.output_path.exists() and not force:
            print(f"📦 {self.canonical_filename} já existe, pulando geração.")
            return self.output_path

        print(f"\n[*] 📝 Gerando {len(CLASSIC_ERRORS)} erros clássicos pedagógicos...")

        import json
        records = []
        for err in CLASSIC_ERRORS:
            # Formato compatível com canonical_db.py
            record = {
                "uid": err["path"],
                "path": err["path"],
                "category": err["category"],
                "title": err["title"],
                "keywords": self._extract_keywords(err["title"], err["content"]),
                "content": err["content"].strip(),
            }
            records.append(record)
            print(f"  ✔ [OK] {err['title'][:60]}... ({len(err['content'])} bytes)")

        with open(self.output_path, "w", encoding="utf-8") as f:
            for record in records:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")

        print(f"\n[*] Total: {len(records)} erros clássicos gerados.")
        print(f"[*] Arquivo salvo: {self.output_path}")

        return self.output_path

    def _extract_keywords(self, title: str, content: str) -> str:
        """Extrai palavras-chave do título e conteúdo para o FTS5 (retorna string)."""
        import re
        text = (title + " " + content[:500]).lower()
        stopwords = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at", "to",
            "for", "of", "with", "by", "from", "is", "are", "was", "were",
            "be", "been", "being", "have", "has", "had", "do", "does", "did",
            "will", "would", "could", "should", "may", "might", "must",
            "can", "this", "that", "these", "those", "it", "its", "error",
            "erro", "warning", "aviso", "sintoma", "causa", "correção",
        }
        words = re.findall(r"\b[a-z_][a-z0-9_]{2,}\b", text)
        keywords = [w for w in words if w not in stopwords]
        seen = set()
        unique = []
        for kw in keywords:
            if kw not in seen:
                seen.add(kw)
                unique.append(kw)
        # Retorna como STRING separada por espaços, não como lista!
        return " ".join(unique[:15])

    def _find_related(self, path: str, tags: list) -> list:
        """Encontra paths relacionados baseado em tags compartilhadas."""
        related = []
        for err in CLASSIC_ERRORS:
            if err["path"] == path:
                continue
            shared = set(err.get("tags", [])) & set(tags)
            if len(shared) >= 2:
                related.append(err["path"])
        return related[:5]


def run_converter():
    BucketAClassicErrorsConverter().convert()


if __name__ == "__main__":
    run_converter()
