# Mapeamento das 3 Marchas para Produção

**Data:** 2026-12-31  
**Status:** Conceito validado (implementação futura)

---

## 🎯 Mapeamento de Uso

| Marcha | Uso em Produção | Objetivo | Quando Usar |
|--------|----------------|----------|-------------|
| **LATESTE** | Latest do geral | Aprendizado amplo | Pré-treino, cobertura de padrões gerais |
| **DEFAULT** | Treinar falhas | Ajuste médio | Fine-tuning inicial, correção de erros comuns |
| **OVERDRIVE** | Falhas persistentes | Refinamento profundo | Casos difíceis, edge cases |

---

## 🔄 Estratégia de Cascata

```
┌─────────────────────────────────────────────────────────────┐
│  FASE 1: LATESTE (Latest do Geral)                          │
│  - Dados: Corpus diversificado (milhões de exemplos)       │
│  - Config: d_model grande, batch grande, learning rate alto │
│  - Objetivo: Cobrir padrões gerais da linguagem            │
│  - Duração: Rápido (throughput-first)                       │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  FASE 2: DEFAULT (Treinar Falhas)                           │
│  - Dados: Dataset de erros comuns (centenas de milhares)   │
│  - Config: d_model médio, batch médio, learning rate ajustado│
│  - Objetivo: Corrigir erros frequentes                      │
│  - Duração: Moderado (balanced)                             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  FASE 3: OVERDRIVE (Falhas Persistentes)                    │
│  - Dados: Casos difíceis (milhares de exemplos)            │
│  - Config: d_model ajustado, batch pequeno, learning rate baixo│
│  - Objetivo: Refinar edge cases, casos complexos           │
│  - Duração: Lento (quality-first)                           │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 Configurações Típicas

### LATESTE (Throughput-First)
```python
search_space = {
    'd_model': [128, 256, 512],
    'batch_size': [16, 32, 64],
    'n_layers': [4, 8],
}
quality_weight = 0.3  # 30% qualidade, 70% velocidade
```

### DEFAULT (Balanced)
```python
search_space = {
    'd_model': [64, 128],
    'batch_size': [4, 8],
    'n_layers': [2, 4],
}
quality_weight = 0.5  # 50% qualidade, 50% velocidade
```

### OVERDRIVE (Quality-First)
```python
search_space = {
    'd_model': [32, 64],
    'batch_size': [1, 2],
    'n_layers': [2],
}
quality_weight = 0.7  # 70% qualidade, 30% velocidade
```

---

## 🎓 Analogia Educacional

| Marcha | Analogia | Descrição |
|--------|----------|-----------|
| **LATESTE** | Ensino fundamental | Aprender o básico de tudo |
| **DEFAULT** | Ensino médio | Aprofundar em áreas específicas |
| **OVERDRIVE** | Pós-graduação | Especialização profunda |

---

## ⏰ Timeline de Implementação

- [x] **Fase 7:** Implementar AutoTuner com 3 marchas (concluído)
- [ ] **Fase 8:** Integrar com pipeline de treino real
- [ ] **Fase 9:** Validar em produção com dados reais
- [ ] **Fase 10:** Otimizar cascata de aprendizado

---

## 💡 Insights

1. **Não existe "melhor config" universal** - depende da fase de treino
2. **Cascata de aprendizado** é mais eficiente que treino único
3. **AutoTuner deve ser re-executado** em cada fase
4. **Qualidade vs Velocidade** é um trade-off dinâmico

---

**Fim do Documento**
