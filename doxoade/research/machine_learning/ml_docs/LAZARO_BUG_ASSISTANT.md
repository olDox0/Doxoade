# Lázaro Bug Assistant v3.1 - Documentação de Produção

**Data**: 2026.12.20
**Status**: ✅ Production-Ready
**Arquitetura**: Sistema Híbrido de 4 Camadas

---

## 🎯 Visão Geral

O Lázaro Bug Assistant é o sistema de diagnóstico híbrido do Doxoade que combina **regras hardcoded**, **ML (Multinomial NB)**, **busca em bugs reais (BugsInPy)** e **sugestão de comandos (Ask Engine)** para diagnosticar erros em runtime.

### Filosofia
> "O ML não substitui as regras; as regras não substituem o ML. O híbrido é robusto."

---

## 🏗️ Arquitetura de 4 Camadas

```
Erro em Runtime
    ↓
[Camada 1] Regras Hardcoded (17 padrões regex)
    - Confiança: ~0.95
    - Latência: <1ms
    - Ex: ModuleNotFoundError, KeyError, SyntaxError
    ↓ (se falhar ou confiança < 0.85)
[Camada 2] Multinomial NB + TF-IDF
    - Treinado em 7.637 mensagens do knowledge_lexicon
    - Confiança: ~0.80
    - Latência: ~50ms
    ↓ (se confiança < 0.60)
[Camada 3] BugsInPy Matcher
    - 495 bugs reais de projetos Python públicos
    - Similaridade de cosseno vetorial
    - Confiança: ~0.70
    ↓ (se confiança < 0.35)
[Camada 4] Ask Engine
    - Sugere comandos Doxoade relacionados
    - Integra com busca semântica
    - Confiança: ~0.60
```

---

## 📊 Dados de Treinamento

| Fonte | Volume | Uso |
|-------|--------|-----|
| `knowledge_lexicon` | 7.637 mensagens | Camada 2 (MNB) |
| `bugsnpy_knowledge.jsonl` | 495 bugs reais | Camada 3 (BugsInPy) |
| Regras hardcoded | 17 padrões | Camada 1 |
| `_lazy_map` do CLI | 102 comandos | Camada 4 (Ask Engine) |

### Cobertura de Snippets
- **Lexicon interno**: 321/7637 (4.2%) com snippet
- **BugsInPy**: 495 bugs com patch de correção real
- **Total efetivo**: ~800 snippets de correção disponíveis

---

## 🚀 Performance

| Operação | Tempo | Observação |
|----------|-------|------------|
| Inicialização (1ª vez) | ~32s | Treinamento completo |
| Inicialização (cache) | ~2.2s | **14.5x speedup** |
| Diagnóstico (rule) | <1ms | Camada 1 |
| Diagnóstico (MNB) | ~50ms | Camada 2 |
| Diagnóstico (BugsInPy) | ~100ms | Camada 3 |
| Diagnóstico total | <200ms | Meta: <300ms |

---

## 🧪 Casos de Uso Reais

### Caso 1: Erro de Import (Regra Hardcoded)
```
Query: "ModuleNotFoundError: No module named 'requests'"
→ Categoria: IMPORT (conf=0.95, fonte=rule)
→ Sugestão: "Verificar se o módulo está instalado (pip install)"
→ Comandos: check --fix, install, mirror
```

### Caso 2: Erro de Nome (Multinomial NB)
```
Query: "undefined name 'calcular_total'"
→ Categoria: RUNTIME-RISK (conf=0.80, fonte=mnb)
→ Sugestão: "Verificar se a variável foi declarada"
→ Comandos: check, check --fix, mirror
```

### Caso 3: Erro de Valor (Regra + BugsInPy)
```
Query: "ValueError: cannot reindex from a duplicate axis"
→ Categoria: RUNTIME-RISK (conf=0.85, fonte=rule)
→ Snippet: [extraído do BugsInPy se disponível]
→ Comandos: check, check --fix
```

### Caso 4: Erro de Sintaxe (Regra + Ask Engine)
```
Query: "SyntaxError: invalid syntax at line 10"
→ Categoria: SYNTAX (conf=0.95, fonte=rule)
→ Comandos: check --fix, check -fs syntax, release
```

---

## 🔧 API de Uso

### Python
```python
from doxoade.commands.lazarus_systems.bug_assistant import LazaroBugAssistant

assistant = LazaroBugAssistant()
assistant.initialize()

result = assistant.diagnose(
    error_msg="ModuleNotFoundError: No module named 'requests'",
    error_type="ModuleNotFoundError"
)

print(result.category)        # "IMPORT"
print(result.confidence)      # 0.95
print(result.source)          # "rule"
print(result.diagnosis)       # "Módulo não encontrado no ambiente"
print(result.suggestion)      # "Verificar se o módulo está instalado..."
print(result.related_commands) # ['check --fix', 'install', 'mirror']
```

### CLI
```bash
# Diagnóstico manual
doxoade bug-assistant diagnose "ModuleNotFoundError: No module named 'requests'"

# Estatísticas do sistema
doxoade bug-assistant stats

# Auto-testes
doxoade bug-assistant test
```

---

## 📈 Métricas de Qualidade

### Acurácia por Camada
| Camada | Acurácia | Latência | Caso Ideal |
|--------|----------|----------|------------|
| Regras | 100% | <1ms | Erros padrão Python |
| MNB | 80% | ~50ms | Mensagens do lexicon |
| BugsInPy | 70% | ~100ms | Bugs de terceiros |
| Ask Engine | 60% | ~50ms | Sugestão de comandos |

### Acurácia Geral (Testes Reais)
- **Erros padrão Python**: 100% (5/5)
- **Erros do lexicon**: 80%+ (MNB)
- **Bugs de terceiros**: 70%+ (BugsInPy)
- **Erros desconhecidos**: Fallback para `UNKNOWN`

---

## 🛡️ Robustez

### Tratamento de Falhas
- **Lexicon vazio**: Sistema funciona apenas com regras hardcoded
- **Cache corrompido**: Retreino automático
- **BugsInPy ausente**: Sistema degrada para 3 camadas
- **Ask Engine indisponível**: Sistema continua sem sugestões

### Limites de Confiança
- Regras: ≥ 0.85 (prioridade máxima)
- MNB: ≥ 0.60 (aceitável)
- BugsInPy: ≥ 0.35 (mínimo)
- Fallback: < 0.35 → `UNKNOWN`

---

## 🔄 Integração com Subsistemas

| Subsistema | Integração | Status |
|------------|------------|--------|
| **Lázaro (rescue.py)** | Hook automático em crashes | 🟡 Pendente |
| **Typhon** | Classificação de severidade | 🟢 Pronto |
| **Hades** | Agrupamento de logs | 🟢 Pronto |
| **Zeus** | Sugestão de comandos | 🟢 Pronto |
| **Horus** | Detecção de anomalias | 🟢 Pronto |

---

## 📚 Próximos Passos

### Curto Prazo (Fase 5C/5D)
1. **Integrar com rescue.py** (hook automático em crashes)
2. **Expandir cobertura de snippets** (de 4.2% para >30%)
3. **Adicionar comandos manuais** (`doxoade ask --bug "<erro>"`)

### Médio Prazo (Fase 6)
4. **Integrar grafo léxico** (lexical_graph.sqlite) para expansão semântica
5. **Adicionar contexto temporal** (priorizar comandos usados recentemente)
6. **Machine Learning para ranking** (personalizar por histórico)

### Longo Prazo (Fase 7+)
7. **Deep Learning** (CNN para análise de código, RNN para sequências)
8. **Otimização com Vulcan** (compilar para C/Cython, 10-50x speedup)
9. **Deploy em edge devices** (Raspberry Pi, embedded)

---

## 🎓 Lições Aprendidas

1. **Híbrido é Robusto**: Regras + ML + BugsInPy cobre mais casos que cada um isolado
2. **Cache é Essencial**: 14.5x speedup com cache de modelos treinados
3. **Prioridade de Camadas**: Regras hardcoded devem ter prioridade sobre ML
4. **Dados Reais Validam**: BugsInPy adiciona contexto real ao diagnóstico
5. **Thresholds Dinâmicos**: Ajustar confiança baseado no melhor match

---

## 📖 Referências

- **BugsInPy**: https://github.com/soarsmu/BugsInPy (MIT License)
- **knowledge_lexicon**: 7.637 mensagens do Doxoade
- **Multinomial NB**: Implementação própria em `ml_core/from_scratch/naive_bayes_multinomial.py`
- **Ask Engine**: Sistema de busca semântica em `doxoade/commands/ask_systems/ask_engine.py`

---

**Última atualização**: 2026.12.20
**Status**: ✅ Production-Ready
