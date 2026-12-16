## 📋 BLITZ REVISADO: Fase 2 - Insights e Guia de Seleção

### 🎯 Filosofia: "Caminhar na Floresta, Depois Pavimentar"

Você está seguindo o princípio de **exploração antes de otimização**: primeiro construir uma base funcional completa (9 algoritmos), depois refinar (tuning, integração, produção). Isso é cientificamente sólido - permite entender o espaço de soluções antes de otimizar pontos específicos.

---

## 📊 Blitz Revisado: Fase 2 - Lições Aprendidas

### 1. Insights Teóricos Confirmados

**Classificação Linear (y = x0 + x1 > 0):**
- ✅ **LogReg venceu** (97.5%) - confirma teoria: modelos lineares são ideais para problemas lineares
- ❌ Ensembles (RF, GB) são overkill aqui - complexidade desnecessária
- 🏎️ KNN é o mais rápido (590ms) mas pior acurácia (77.5%)

**Regressão Não-Linear (y = x0² + x1):**
- 🥇 **Random Forest venceu** (R²=0.9930) - surpreendente!
- 🥈 Decision Tree (R²=0.9879) - melhor custo-benefício (1.4s vs 11.2s)
- 🥉 Gradient Boosting (R²=0.9716) - underfit com 20 estimadores

**Insight crítico**: GB precisa de tuning (mais estimadores, learning_rate menor) para superar RF. Com 100+ estimadores, provavelmente venceria.

### 2. Trade-offs Identificados

| Algoritmo | Velocidade | Acurácia | Interpretabilidade | Caso de Uso Ideal |
|-----------|------------|----------|-------------------|-------------------|
| **LogReg** | 🏎️ Rápido | ⭐⭐⭐⭐ | ✅ Alta (coeficientes) | Problemas lineares |
| **KNN** | 🏎️🏎️ Muito rápido | ⭐⭐ | ❌ Baixa | Baseline rápido |
| **Decision Tree** | 🚶 Médio | ⭐⭐⭐⭐ | ✅✅ Muito alta | Regras de decisão |
| **Random Forest** | 🐢 Lento | ⭐⭐⭐⭐⭐ | ❌ Baixa | Dados ruidosos |
| **Gradient Boosting** | 🐢🐢 Muito lento | ⭐⭐⭐⭐⭐ | ❌ Baixa | Máxima precisão |
| **SimpleMLP** | 🏎️ Rápido | ⭐⭐⭐⭐ | ❌ Baixa | Não-linear simples |

### 3. Lições de Implementação

1. **Thresholds intermediários em Decision Trees**: Sem isso, XOR não é resolvido (gain=0.0 bloqueia splits)
2. **Estabilidade numérica**: Sigmoid requer `np.clip(x, -500, 500)` para evitar overflow
3. **API unificada**: Duck typing + introspecção permite combinar transformers supervisionados e não supervisionados
4. **Bootstrap vs Boosting**: RF é paralelizável (rápido em clusters), GB é sequencial (mais preciso mas lento)

---

## 🗺️ Guia de Seleção de Algoritmos

### Decision Tree Mental: Qual algoritmo usar?

```
START: Qual é o seu problema?
│
├─📊 CLASSIFICAÇÃO
│  │
│  ├─ Dados lineares? (ex: spam vs não-spam baseado em palavras-chave)
│  │  └─ ✅ Logistic Regression (rápido, interpretável, ideal)
│  │
│  ├─ Dados não-lineares? (ex: XOR, padrões complexos)
│  │  │
│  │  ├─ Precisa de interpretabilidade? (ex: regras de negócio)
│  │  │  └─ ✅ Decision Tree (regras visuais, fácil de explicar)
│  │  │
│  │  ├─ Dados com ruído/outliers? (ex: logs, telemetria)
│  │  │  └─ ✅ Random Forest (robusto, reduz overfitting)
│  │  │
│  │  ├─ Precisa de máxima precisão? (ex: diagnóstico médico)
│  │  │  └─ ✅ Gradient Boosting (com tuning: 100+ estimadores, lr=0.01)
│  │  │
│  │  └─ Baseline rápido? (ex: prototipagem)
│  │     └─ ✅ KNN ou SimpleMLP (rápido, simples)
│  │
│  └─ Alta dimensionalidade? (ex: >100 features)
│     └─ ✅ PCA → qualquer classificador (reduz dimensionalidade primeiro)
│
├─📈 REGRESSÃO
│  │
│  ├─ Função linear? (ex: y = 2x + 3)
│  │  └─ ✅ Linear Regression (não implementado ainda, mas trivial)
│  │
│  ├─ Função não-linear? (ex: y = x² + sin(x))
│  │  │
│  │  ├─ Precisa de velocidade? (ex: tempo real)
│  │  │  └─ ✅ Decision Tree Regressor (rápido, R²=0.99)
│  │  │
│  │  ├─ Precisa de máxima precisão? (ex: previsão financeira)
│  │  │  └─ ✅ Random Forest ou Gradient Boosting (com tuning)
│  │  │
│  │  └─ Baseline rápido?
│  │     └─ ✅ KNN Regressor (mais rápido, R²=0.92)
│  │
│  └─ Alta dimensionalidade?
│     └─ ✅ PCA → qualquer regressor
│
├─🔍 CLUSTERING (não supervisionado)
│  │
│  ├─ Sabe o número de clusters? (ex: k=3)
│  │  └─ ✅ K-Means (simples, rápido)
│  │
│  ├─ Não sabe k?
│  │  └─ ✅ K-Means + Elbow Method (não implementado ainda)
│  │
│  └─ Clusters não-esféricos? (ex: anéis, formas complexas)
│     └─ ❌ K-Means não funciona (precisa de DBSCAN, não implementado)
│
└─📉 REDUÇÃO DE DIMENSIONALIDADE
   │
   ├─ Visualização 2D/3D?
   │  └─ ✅ PCA (linear, rápido)
   │
   ├─ Dados não-lineares?
   │  └─ ❌ PCA não funciona (precisa de t-SNE ou UMAP, não implementado)
   │
   └─ Pré-processamento para outros algoritmos?
      └─ ✅ PCA → KNN/K-Means (acelera 10-100x em alta dimensão)
```

### Casos de Uso no Doxoade

| Subsistema | Problema | Algoritmo Recomendado | Justificativa |
|------------|----------|----------------------|---------------|
| **Hades** (logs) | Classificar severidade (INFO/WARN/ERRO) | LogReg ou Decision Tree | Rápido, interpretável, dados semi-lineares |
| **Horus** (telemetria) | Detectar padrões anômalos | Random Forest | Robusto a ruído, dados complexos |
| **Typhon** (diagnóstico) | Diagnóstico automatizado | Gradient Boosting (tuned) | Máxima precisão, custo de erro alto |
| **Zeus** (CLI) | Sugerir comandos | KNN | Rápido, baseline, histórico de uso |
| **Ganesha** (auditor) | Classificar complexidade de código | Decision Tree | Interpretável, regras de decisão |
| **Chronos** (telemetria) | Prever tempo de execução | Random Forest Regressor | Captura não-linearidades |

---

