# greatest - A unit testing system for C

**Versão**: v1.5.0 (commit a71b9a6)  
**Fonte**: https://github.com/silentbicycle/greatest  
**Licença**: ISC (permissiva)

## Uso no Doxoade

O greatest é usado para testes unitários em C nativo (Metalcraft).

### Exemplo básico

```c
#include "greatest.h"

TEST exemplo_teste(void) {
    ASSERT(1 + 1 == 2);
    PASS();
}

SUITE(exemplo_suite) {
    RUN_TEST(exemplo_teste);
}

GREATEST_MAIN_DEFS();

int main(int argc, char **argv) {
    GREATEST_MAIN_BEGIN();
    RUN_SUITE(exemplo_suite);
    GREATEST_MAIN_END();
}
```

### Compilação com Metalcraft

```bash
doxoade metal build --target meu_teste
```

### Integração com Python

```python
import subprocess
result = subprocess.run(["./meu_teste"], capture_output=True)
assert result.returncode == 0
```

## Estrutura

```
thirdparty/greatest/
├── include/
│   └── greatest.h    ← Single-header (tudo incluído aqui)
└── README.md         ← Este arquivo
```

## Referências

- Documentação oficial: https://github.com/silentbicycle/greatest#readme
- Exemplos: https://github.com/silentbicycle/greatest/tree/master/examples
- Licença ISC: https://github.com/silentbicycle/greatest/blob/master/LICENSE

---
**Instalado automaticamente por**: `doxoade dependency install-greatest`
