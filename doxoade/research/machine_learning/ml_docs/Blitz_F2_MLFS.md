## 📋 BLITZPLAN REVISADO — Fase 2: Expansão do Ecossistema ML From Scratch

**Documento:** `doxoade/research/machine_learning/ml_docs/Blitz_F2_MLFS.md`
**Conformidade:** `ProDeNov.md` (Itens 1.0 a 1.4, 2.1, 5.6 e 6.1)
**Subsistemas:** `Dionísio` (Laboratório ML) / `Atena` (Arquitetura) / `Hefesto` (Engenharia) / `Thoth` (Lógica)
**Data:** 13/12/2026

---

## 📊 0. Status da Fase 1 — Consolidação

| # | Componente | Status | Métrica | Local |
|---|------------|--------|---------|-------|
| 1 | SimpleMLP | ✅ | 100% (XOR) | `ml_core/from_scratch/multilayer_perceptron.py` |
| 2 | KNN | ✅ | 66.7% (clusters) | `ml_core/from_scratch/k_nearest_neighbors.py` |
| 3 | K-Means | ✅ | 3 clusters | `ml_core/from_scratch/k_means.py` |
| 4 | Logistic Regression | ✅ | 100% (linear) | `ml_core/from_scratch/logistic_regression.py` |
| 5 | PCA | ✅ | 99.99% var. | `ml_core/from_scratch/pca.py` |
| 6 | Pipeline Unificado | ✅ | PCA→KNN 100% | `ml_core/pipeline.py` |
| 7 | CLI do Pipeline | ✅ | 5 comandos | `ml_cmd/pipeline_cli.py` |

**Totais**: 5 algoritmos + 1 pipeline + 6 CLIs + 2 docs (research_log, research_payback)

### Lições Aprendidas (Fase 1)

1. **Performance**: PCA tem overhead em datasets pequenos (< 200 amostras, 10D). Só compensa em alta dimensionalidade (> 50D) ou datasets grandes (> 1000 amostras).
2. **API unificada**: Duck typing + introspecção via `inspect.signature()` permite combinar transformers supervisionados e não supervisionados no mesmo Pipeline.
3. **Estabilidade numérica**: Sigmoid requer `np.clip(x, -500, 500)` para evitar overflow.
4. **Introspecção**: `_extract_params()` via `vars(obj)` extrai parâmetros sklearn-like sem herança forçada.

---

## 1. Requisição da Fase 2 (W5H — ProDeNov §1.1)

| Pergunta | Definição |
|----------|-----------|
| **O quê?** | Expandir o ecossistema ML com algoritmos baseados em árvores (Decision Trees, Random Forest, Gradient Boosting) + autômato de autodiferenciação (micrograd) |
| **Onde?** | `ml_core/from_scratch/` (algoritmos), `ml_cmd/` (CLIs), `ml_core/pipeline.py` (integração) |
| **Quem?** | Subsistemas **Dionísio** (experimentação), **Atena** (arquitetura), **Thoth** (lógica simbólica das árvores) |
| **Quando?** | Após consolidação da Fase 1 (agora) |
| **Quanto?** | ~8h de implementação + testes |
| **Por quê?** | Árvores são complementares aos algoritmos lineares da Fase 1; micrograd é a base teórica para backpropagation atômico |
| **Consequências?** | Capacidade de resolver problemas não-lineares complexos sem redes neurais; base para ensemble methods |

---

## 2. Matriz de Contingência (ProDeNov §1.2.1)

**Plano A (Principal):**
- Implementar Decision Tree (CART) do zero em NumPy puro
- Evoluir para Random Forest (ensemble de árvores)
- Implementar Gradient Boosting (GBDT) como evolução natural
- Fechar com micrograd (Python puro, autodiferenciação)

**Plano B (Fallback):**
- Se Decision Tree for instável em datasets grandes, usar versão simplificada (ID3 em vez de CART)
- Se Gradient Boosting for muito lento, substituir por AdaBoost (mais simples)

**Plano C (Degradação):**
- Se os ensemble methods forem muito complexos, focar apenas em Decision Tree + micrograd
- Manter Phase 1 como baseline funcional

---

## 3. Arquitetura Proposta (ProDeNov §2.1)

```text
ml_core/
├── api.py                    # ✅ BaseEstimator (contrato)
├── pipeline.py               # ✅ Pipeline encadeável
├── metrics.py                # ✅ Métricas padronizadas
└── from_scratch/
    ├── multilayer_perceptron.py   # ✅ Fase 1
    ├── k_nearest_neighbors.py     # ✅ Fase 1
    ├── k_means.py                 # ✅ Fase 1
    ├── logistic_regression.py     # ✅ Fase 1
    ├── pca.py                     # ✅ Fase 1
    ├── decision_tree.py           # 🆕 Fase 2 (CART)
    ├── random_forest.py           # 🆕 Fase 2 (ensemble)
    ├── gradient_boosting.py       # 🆕 Fase 2 (GBDT)
    └── micrograd/                 # 🆕 Fase 2 (autodiff)
        ├── engine.py              # Value, autodiff
        └── nn.py                  # Module, Neuron, Layer, MLP

ml_cmd/
├── pipeline_cli.py           # ✅ Fase 1
├── decision_tree_cli.py      # 🆕 Fase 2
├── random_forest_cli.py      # 🆕 Fase 2
├── gradient_boosting_cli.py  # 🆕 Fase 2
└── micrograd_cli.py          # 🆕 Fase 2

ml_docs/
├── research_log.md           # ✅ Atualizado
├── research_payback.md       # ✅ Atualizado
└── Blitzplan_Fase2_ML_From_Scratch.md  # 🆕 Este documento
```

---

## 4. Tasklist de Implementação (ProDeNov §1.2)

### Fase 2A: Decision Tree (CART)
- [ ] **T1:** Criar `ml_core/from_scratch/decision_tree.py` com CART (Gini/Entropy)
- [ ] **T2:** Auto-testes inline (XOR, Iris sintético, regressão)
- [ ] **T3:** Criar `ml_cmd/decision_tree_cli.py` (test, inspect, visualize)
- [ ] **T4:** Integrar com Pipeline (PCA → DecisionTree)

### Fase 2B: Random Forest
- [ ] **T5:** Criar `ml_core/from_scratch/random_forest.py` (ensemble de árvores)
- [ ] **T6:** Auto-testes inline (comparação com árvore única)
- [ ] **T7:** Criar `ml_cmd/random_forest_cli.py`
- [ ] **T8:** Integrar com Pipeline (PCA → RandomForest)

### Fase 2C: Gradient Boosting
- [ ] **T9:** Criar `ml_core/from_scratch/gradient_boosting.py` (GBDT)
- [ ] **T10:** Auto-testes inline (comparação com RF)
- [ ] **T11:** Criar `ml_cmd/gradient_boosting_cli.py`

### Fase 2D: micrograd (Autodiferenciação)
- [ ] **T12:** Copiar `micrograd/engine.py` e `nn.py` para `ml_core/from_scratch/micrograd/`
- [ ] **T13:** Adaptar com docstrings ProDeNov e auto-testes
- [ ] **T14:** Criar `ml_cmd/micrograd_cli.py` (inspect, trace, train)
- [ ] **T15:** Comparar micrograd com SimpleMLP (mesma arquitetura, implementação diferente)

### Fase 2E: Consolidação
- [ ] **T16:** Atualizar `research_payback.md` com novos algoritmos
- [ ] **T17:** Criar `ml_cmd/pipeline_cli.py compare` expandido (incluindo árvores)
- [ ] **T18:** Benchmark comparativo (Fase 1 vs Fase 2)

---

## 5. Checklist de Regressão (ProDeNov §1.3)

- [ ] **C1:** Todos os 5 algoritmos da Fase 1 continuam passando nos auto-testes
- [ ] **C2:** Pipeline `PCA → DecisionTree` funciona (acurácia > 90% em XOR)
- [ ] **C3:** Pipeline `PCA → RandomForest` funciona (acurácia > 95% em clusters)
- [ ] **C4:** micrograd resolve XOR com 100% de acurácia
- [ ] **C5:** `doxoade mlearn` continua funcionando (integração CLI)
- [ ] **C6:** Nenhum algoritmo introduz dependências pesadas (> 40MB)

---

## 6. Integração com Doxoade

| Subsistema | Algoritmo | Aplicação |
|------------|-----------|-----------|
| **Hades** (logs) | Decision Tree | Classificação de severidade (INFO/WARN/ERRO) |
| **Horus** (telemetria) | Random Forest | Detecção de padrões anômalos |
| **Typhon** (diagnóstico) | Gradient Boosting | Diagnóstico automatizado de falhas |
| **Ganesha** (auditor) | micrograd | Melhoria no sistema de sugestão |
| **Zeus** (CLI) | Pipeline | Orquestração configurável |

---

## 7. Critérios de Sucesso

### Funcionalidade
- Decision Tree: acurácia ≥ 90% em XOR
- Random Forest: acurácia ≥ 95% em clusters sintéticos
- Gradient Boosting: MSE < 0.1 em regressão linear
- micrograd: 100% acurácia em XOR

### Performance
- Decision Tree: treino < 100ms (1000 amostras, 10 features)
- Random Forest: treino < 1s (10 árvores, 1000 amostras)
- Gradient Boosting: treino < 5s (100 estimadores, 1000 amostras)
- micrograd: forward+backward < 10ms (100 iterações)

### Qualidade de Código
- Todos os módulos têm auto-testes inline
- Docstrings ProDeNov 2.1 em todas as classes
- Zero dependências externas (exceto NumPy)
- Integração com Pipeline via duck typing

---

## 8. Riscos e Mitigações

| Risco | Probabilidade | Impacto | Mitigação |
|-------|---------------|---------|-----------|
| Decision Tree overfit | Alta | Médio | Implementar pruning + max_depth |
| Random Forest lento | Média | Alto | Limitar n_estimators + parallelização |
| Gradient Boosting instável | Média | Alto | Learning rate baixo + early stopping |
| micrograd incompatível | Baixa | Baixo | Usar como referência, não integração direta |

---

