# Plano de Experimentação — Macrothon DSL

**Local:** `doxoade\research\macrothon_exp\`
**Abordagem:** iterativa, cada fase gera um artefato testável antes de avançar.

## Estrutura da pasta

```
doxoade/research/macrothon_exp/
├── README.md                 # objetivos e decisões
├── cases/                    # casos reais de teste
│   ├── simple/
│   │   └── diff.py           # caso simples (3 funções)
│   └── complex/
│       └── check.py          # caso complexo (hub + 20 submódulos)
├── expected/                 # .macrothon esperado para cada caso
│   ├── diff.macrothon
│   └── check.macrothon
├── src/
│   ├── extractor.py          # AST Python → .macrothon
│   ├── parser.py             # .macrothon → estrutura interna
│   ├── validator.py          # compara DSL vs AST real
│   └── dsl.py                # gramática/constantes
├── tests/
│   ├── test_extractor.py
│   ├── test_parser.py
│   └── test_validator.py
└── reports/                  # saídas das experimentações
```

## Fases de Experimentação

### **Fase 1 — Extrator AST (Python → .macrothon)**
- **Entrada:** `diff.py`
- **Saída:** `diff.macrothon` no formato proposto
- **Teste:** comparar saída com `expected/diff.macrothon`
- **Critério de sucesso:** gera `DEF`, `CONTRACT`, `CALL` corretos para as 3 funções
- **Cobertura AST:** `FunctionDef`, `arguments`, `Call`, `ImportFrom`

### **Fase 2 — Parser DSL (.macrothon → estrutura)**
- **Entrada:** `diff.macrothon`
- **Saída:** dicionário/objeto com funções, contratos, chamadas
- **Teste:** round-trip — `parser(extractor(diff.py))` deve preservar a estrutura
- **Critério de sucesso:** parseia indentação, tipos opcionais, aninhamento de `CALL`

### **Fase 3 — Validador de Conformidade**
- **Entrada:** `.macrothon` + AST do `.py` correspondente
- **Saída:** relatório de violações (arg faltando, tipo incompatível, CALL inexistente)
- **Teste:** injetar violação artificial no `.macrothon` e detectar
- **Critério de sucesso:** detecta ≥ 3 tipos de violação (assinatura, tipo, chamada órfã)

### **Fase 4 — Caso Complexo (`check.py`)**
- **Entrada:** `check.py` + seus submódulos
- **Desafio:** imports internos (`from .check_systems...`), funções privadas, `**kwargs`
- **Teste:** gerar `check.macrothon` e validar contra todos os módulos envolvidos
- **Critério de sucesso:** mapeia o hub `check()` e seus 7+ chamadores internos

### **Fase 5 — Detecção de Falhas Pré-Runtime**
- **Cenário:** modificar contrato de `_run_legacy_audit` sem atualizar `diff()`
- **Teste:** validador deve apontar a incompatibilidade
- **Critério:** relatório legível apontando função, arg e linha

## Casos de Teste Concretos

| # | Cenário | Entrada | Resultado Esperado |
|---|---------|---------|---------------------|
| T1 | Extração simples | `diff.py` | 3 `DEF`, contratos corretos |
| T2 | Round-trip | `diff.py` → `.macrothon` → dict | Estrutura preservada |
| T3 | Tipo opcional | `rel_path` vs `rel_path: str` | Ambos parseados |
| T4 | CALL aninhado | `diff` chama `_run_legacy_audit` | Hierarquia mantida |
| T5 | Violação de arg | `.macrothon` com arg inexistente | Alerta gerado |
| T6 | Hub complexo | `check.py` | Mapeia 7+ chamadas internas |
| T7 | Import interno | `from .check_systems...` | Rastreado como contrato de inclusão |

## Dúvidas Antes de Executar

1. **Direção do fluxo:** o `.macrothon` é **espelho** (AST gera, você lê) ou **fonte de verdade** (você edita, AST se adapta)? Isso muda a Fase 3 completamente.
2. **Tipos:** no seu exemplo você misturou `rel_path` e `rel_path: str`. Regra final: **opcionais** ou **obrigatórios**?
3. **`**kwargs`:** no `check.py` tem `**kwargs`. No DSL, expandimos para os args reais ou deixamos como `**kwargs`?
4. **Imports internos:** devem aparecer como bloco `IMPORT` no `.macrothon` ou ficamos só no `DEF/CONTRACT/CALL`?

Responda essas 4 e eu começo pela **Fase 1** escrevendo o extrator sobre `diff.py`.
