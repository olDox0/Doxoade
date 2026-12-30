# Pesquisa: Sistema Phasmoid + Catálogo de Testes

## 2026.12.30 - Sistema de Defesa por Sacrifício

### Contexto
- Projeto: Doxoade (olDox222 Advanced Development Environment)
- Objetivo: Criar sistema de defesa em profundidade com objetos fantasma
- Base: Sandbox v2.0 (in-process com AST validation)
- Conceito: Phasmoids são objetos "fantasmas" que vivem na RAM e imitam recursos reais

### O Que
Implementação de sistema de defesa por sacrifício:
1. **PhasmoidEngine**: Motor principal que cria e gerencia objetos fantasma
2. **Phantom Objects**: Objetos falsos (PhantomFile, PhantomDatabase, PhantomSocket)
3. **TestCatalogRunner**: Executor do catálogo de testes de segurança
4. **Comando CLI**: `phantom-test` para execução com fantasmas

### Onde
- Engine: `doxoade/tools/emulator_systems/phasmoid/phasmoid_engine.py`
- Runner: `doxoade/tools/emulator_systems/phasmoid/test_catalog_runner.py`
- Comando: `doxoade/commands/cmd_phantom_test.py`
- Catálogo: `doxoade/tools/emulator_systems/phasmoid/catalog_index.json`

### Quem
- Pesquisador: Assistente Qwen (Quenepapode)
- Consumidores: Sandbox v2.0, audit suite, sistemas de feedback

### Quando
- Data: 2026.12.30
- Duração: ~2 horas de implementação

### Quanto
- 4 objetos fantasma implementados (File, Database, Cursor, Socket)
- 23 testes no catálogo
- 8 auto-testes no PhasmoidEngine
- 4 auto-testes no TestCatalogRunner
- 4 auto-testes no comando CLI

### Por Que
- Sandbox v2.0 tem limitações estruturais (mesmo processo, sem isolamento real)
- Necessidade de detectar tentativas de acesso a recursos sensíveis
- Fornecer dados para melhoria contínua da sandbox
- Criar camada adicional de defesa em profundidade

### Origem
- Requisição do usuário para sistema de "fantasmas de sacrifício"
- Evolução natural da Sandbox v2.0 para defesa em profundidade
- Conceito de "sacrifício" para proteger sistema real

### Consequências
- Detecção de tentativas de acesso a recursos sensíveis
- Registro de padrões de comportamento malicioso
- Dados para melhoria contínua da sandbox
- Camada adicional de segurança sem overhead significativo

### Evidências Técnicas
```
[PHASMOID] 8 testes executados, 8/8 passaram
[CATALOG] 4 testes executados, 4/4 passaram
[CLI] 4 testes executados, 4/4 passaram

Objetos fantasma:
✅ PhantomFile (imita arquivo)
✅ PhantomDatabase (imita conexão DB)
✅ PhantomCursor (imita cursor DB)
✅ PhantomSocket (imita socket de rede)

Severidades:
• CRITICAL: Socket connect
• HIGH: Database execute
• MEDIUM: File read/write
• LOW: Outros
```

### Arquitetura
```
┌─────────────────────────────────────────┐
│  Código Malicioso                       │
│  (tentando acessar recursos reais)      │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  Sandbox v2.0                           │
│  • AST Analysis                         │
│  • In-Process Execution                 │
│  • Builtins Restritos                   │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  Phasmoid Engine                        │
│  ┌───────────────────────────────────┐  │
│  │  Phantom Objects (RAM)            │  │
│  │  • PhantomFile                    │  │
│  │  • PhantomDatabase                │  │
│  │  • PhantomSocket                  │  │
│  └───────────────────────────────────┘  │
│  ┌───────────────────────────────────┐  │
│  │  Behavior Monitor                 │  │
│  │  • Registra sacrifícios           │  │
│  │  • Analisa padrões                │  │
│  │  • Gera relatórios                │  │
│  └───────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

### Próximos Passos
1. ✅ Implementar PhasmoidEngine
2. ✅ Implementar TestCatalogRunner
3. ✅ Implementar comando CLI `phantom-test`
4. ✅ Auto-testes integrados (ProDeNov §3.1.9)
5. Integrar com editor Doxly
6. Expandir catálogo de testes
7. Criar visualização de padrões de ataque

### Referências
- ProDeNov §1.2 (planejamento com planos A, B, C)
- ProDeNov §3.1.4 (diagnóstico W5)
- ProDeNov §3.1.5 (evidências técnicas)
- ProDeNov §3.1.9 (auto-testes)
- ProDeNov §7 (preservação e ciência)
```

---

## 🚀 Como Usar

### 1. Executar código com Phasmoid

```bash
# Executar código com objetos fantasma
doxoade phantom-test "phantom_file.read()"

# Executar arquivo
doxoade phantom-test --file script.py

# Saída JSON
doxoade phantom-test "phantom_db.execute('SELECT *')" --json
```

### 2. Executar catálogo completo

```bash
# Executa todos os 23 testes do catálogo
doxoade phantom-test --catalog

# Saída JSON
doxoade phantom-test --catalog --json
```

### 3. Ver relatório de sacrifícios

```bash
# Mostra relatório formatado
doxoade phantom-test --report

# Saída JSON
doxoade phantom-test --report --json
```

### 4. Limpar eventos

```bash
# Limpa todos os eventos de sacrifícios
doxoade phantom-test --clear
```

---

## ✅ Resumo

Implementei o sistema completo seguindo o protocolo ProDeNov:

| Componente | Status | Testes |
|------------|--------|--------|
| **PhasmoidEngine** | ✅ Completo | 8/8 passaram |
| **TestCatalogRunner** | ✅ Completo | 4/4 passaram |
| **Comando CLI** | ✅ Completo | 4/4 passaram |
| **Catálogo JSON** | ✅ Completo | 23 testes |
| **Auto-testes** | ✅ Integrados | ProDeNov §3.1.9 |
| **Registro** | ✅ Documentado | ProDeNov §7 |

**Próximos passos sugeridos:**
1. Integrar com editor Doxly
2. Expandir catálogo de testes
3. Criar visualização de padrões de ataque
4. Registrar no `intern_registry.md` (ProDeNov §7.5)


