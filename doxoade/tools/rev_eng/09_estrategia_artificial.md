## Conceito

**Binários artificiais**: executáveis compilados de código-fonte próprio,
com padrões de controle deliberados (if/while/for/switch).

**Binários de produção**: executáveis reais (Windows, Linux, etc.).

## Por que usar binários artificiais?

### 1. Previsibilidade
- Sabemos exatamente qual estrutura de controle foi compilada
- Podemos comparar o assembly gerado com o pseudo-C esperado
- Facilita debugging do Defaultier

### 2. Isolamento de padrões
- Cada binário testa UMA estrutura (if, while, for, switch)
- Evita confusão com múltiplos padrões simultâneos
- Permite testar casos edge (nested loops, gotos, etc.)

### 3. Reprodutibilidade
- Mesmo código-fonte → mesmo assembly (com mesmo compilador/flags)
- Facilita comparação entre versões do doxreveng
- Testes automatizados podem verificar output esperado

### 4. Progressão didática
- Começamos com padrões simples (if/else)
- Adicionamos complexidade gradualmente (nested, mixed)
- Cada degrau testa UMA coisa nova

## Estratégia de Implementação

### Fase A: Padrões Básicos
Criar binários com UMA estrutura de controle cada:

```c
// pattern_if.c
int pattern_if(int x) {
    if (x > 0) return 1;
    return 0;
}
```

```c
// pattern_while.c
int pattern_while(int n) {
    int sum = 0;
    while (n > 0) {
        sum += n;
        n--;
    }
    return sum;
}
```

```c
// pattern_for.c
int pattern_for(int n) {
    int sum = 0;
    for (int i = 0; i < n; i++) {
        sum += i;
    }
    return sum;
}
```

```c
// pattern_switch.c
int pattern_switch(int x) {
    switch (x) {
        case 0: return 10;
        case 1: return 20;
        case 2: return 30;
        default: return -1;
    }
}
```

**Compilar com**:
- `-O0` (sem otimização, estrutura clara)
- `-O2` (com otimização, estrutura pode mudar)
- `-O2 -s` (otimizado + stripped, cenário realista)

### Fase B: Padrões Combinados
Misturar estruturas:

```c
// pattern_nested.c
int pattern_nested(int n) {
    int sum = 0;
    for (int i = 0; i < n; i++) {
        if (i % 2 == 0) {
            sum += i;
        } else {
            sum -= i;
        }
    }
    return sum;
}
```

```c
// pattern_mixed.c
int pattern_mixed(int x, int y) {
    int result = 0;
    while (x > 0) {
        switch (x % 3) {
            case 0: result += y; break;
            case 1: result -= y; break;
            case 2: result *= y; break;
        }
        x--;
    }
    return result;
}
```

### Fase C: Casos Edge
Testar limites do Defaultier:

```c
// pattern_goto.c
int pattern_goto(int x) {
    int result = 0;
start:
    if (x <= 0) goto end;
    result += x;
    x--;
    goto start;
end:
    return result;
}
```

```c
// pattern_recursive.c
int pattern_recursive(int n) {
    if (n <= 1) return 1;
    return n * pattern_recursive(n - 1);
}
```

```c
// pattern_switch_fallthrough.c
int pattern_switch_fallthrough(int x) {
    int result = 0;
    switch (x) {
        case 0: result += 10;
        case 1: result += 20;
        case 2: result += 30; break;
        default: result = -1;
    }
    return result;
}
```

## Matriz de Testes

| Padrão | -O0 | -O2 | -O2 -s | Prioridade |
|--------|-----|-----|--------|------------|
| if     | ✅  | ✅  | ✅     | ALTA       |
| while  | ✅  | ✅  | ✅     | ALTA       |
| for    | ✅  | ✅  | ✅     | ALTA       |
| switch | ✅  | ✅  | ✅     | ALTA       |
| nested | ✅  | ✅  | ✅     | MÉDIA      |
| mixed  | ✅  | ✅  | ✅     | MÉDIA      |
| goto   | ✅  | ⚠️  | ⚠️     | BAIXA      |
| recursive | ✅ | ✅ | ✅   | MÉDIA      |
| fallthrough | ✅ | ⚠️ | ⚠️ | BAIXA      |

**Legenda**:
- ✅: padrão preservado pelo compilador
- ⚠️: padrão pode ser otimizado/transformado

## Workflow de Desenvolvimento

### 1. Criar padrão
```bash
cd doxoade/tools/rev_eng/tests/fixtures/patterns/
vim pattern_if.c
```

### 2. Compilar variantes
```bash
doxoade metal build --target pattern_if_O0
doxoade metal build --target pattern_if_O2
doxoade metal build --target pattern_if_O2_s
```

### 3. Analisar com doxreveng
```bash
doxreveng pattern_if_O0.exe > pattern_if_O0.json
doxreveng pattern_if_O2.exe > pattern_if_O2.json
```

### 4. Comparar com gabarito
```bash
# Gabarito: pseudo-C esperado
cat pattern_if_expected.c
```

### 5. Validar Defaultier
```bash
# (futuro) doxreveng default pattern_if_O0.exe
# Comparar output com pattern_if_expected.c
```

## Vantagens sobre binários de produção

### 1. Debugging facilitado
- Sabemos exatamente qual código gerou qual assembly
- Podemos adicionar `printf` para rastrear execução
- Facilita identificar bugs no Defaultier

### 2. Testes automatizados
- Podemos criar testes unitários para cada padrão
- CI/CD pode validar que o Defaultier funciona
- Regressões são detectadas imediatamente

### 3. Documentação viva
- Cada padrão é um exemplo de como o Defaultier funciona
- Novos desenvolvedores podem entender o sistema rapidamente
- Facilita onboarding

## Quando usar binários de produção?

### 1. Validação final
- Depois que o Defaultier funciona em padrões artificiais
- Testar em binários reais (Windows, Linux)
- Validar que o sistema escala

### 2. Casos edge reais
- Binários com otimizações agressivas (-O3)
- Código com inline assembly
- Binários com anti-debugging

### 3. Benchmarking
- Medir performance em binários grandes
- Comparar com ferramentas comerciais (IDA, Ghidra)

## Cronograma

### Mês 1: Padrões básicos
- Criar 10 padrões (if, while, for, switch, etc.)
- Compilar variantes (-O0, -O2, -O2 -s)
- Validar que o parser/disasm/CFG funciona

### Mês 2: Defaultier básico
- Implementar reconhecimento de if/else
- Implementar reconhecimento de while/for
- Validar em padrões básicos

### Mês 3: Padrões combinados
- Criar 10 padrões combinados (nested, mixed)
- Implementar reconhecimento de estruturas aninhadas
- Validar em padrões combinados

### Mês 4: Casos edge
- Criar 5 casos edge (goto, recursive, fallthrough)
- Implementar fallback para casos não estruturáveis
- Validar em casos edge

### Mês 5: Binários de produção
- Testar em Windows executables
- Comparar com IDA/Ghidra
- Documentar limitações

## Conclusão

Binários artificiais são **essenciais** para o desenvolvimento do Defaultier:
- Facilitam debugging
- Permitem testes automatizados
- Servem como documentação viva

Binários de produção são **complementares**:
- Validam que o sistema escala
- Testam casos edge reais
- Comparam com ferramentas comerciais
