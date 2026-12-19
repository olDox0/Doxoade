# 📜 Manual de Transição: Ecossistema ML Doxoade & Protocolo Lázaro

**Para:** Sucessor do Desenvolvimento (olDox222)  
**Data:** 20 de Dezembro de 2026  
**Status da Fase:** 4 (Consolidação e Otimização)  
**Localização:** `doxoade/research/machine_learning/`

---

## 1. Visão Geral do Ecossistema

O Doxoade não é apenas um CLI; é um organismo vivo composto por subsistemas autônomos (Deuses). A camada de Machine Learning foi construída **from scratch** (sem sklearn/torch) para garantir independência, performance e compreensão profunda da matemática.

### Arquitetura Principal
*   **Lázaro (`rescue.py`):** O médico de plantão. Diagnostica crashes em tempo real usando um classificador híbrido (Regras + ML).
*   **Timeline (`tml_engine`):** O historiador. Rastreia 38K+ comandos, identificando padrões temporais e anomalias.
*   **Hades (`core_database`):** A memória persistente. Banco SQLite com schemas evolutivos (v1 a v135).

---

## 2. Inventário de Algoritmos (Fases 1-3)

Temos **22 algoritmos** implementados do zero. Todos possuem CLI próprio (`ml_cmd/`) e self-tests.

| Categoria | Algoritmo | Status | Melhor Métrica | Uso Prático no Doxoade |
|-----------|-----------|--------|----------------|------------------------|
| **Redes Neurais** | SimpleMLP | ✅ | 100% (XOR) | Classificação de severidade |
| | micrograd | ✅ | 100% (Python puro) | Didático/Autodiff |
| **Vizinhos** | KNN | ✅ | 77.5% class / R²=0.92 reg | Sugestão de comandos (Zeus) |
| **Clustering** | K-Means | ✅ | 3 clusters | Agrupamento de logs (Hades) |
| | DBSCAN | ✅ | 90% score, 19 outliers | Detecção de anomalias |
| **Lineares** | Logistic Regression | ✅ | 97.5% | Baseline de classificação |
| | Regressão Linear | ✅ | R²=0.9991 | Predição de recursos |
| | LDA | ✅ | 99.33% acurácia | Redução dimensional supervisionada |
| **Árvores** | Decision Tree | ✅ | 100% XOR / R²=0.99 | Diagnóstico interpretável |
| | Random Forest | ✅ | R²=0.9930 | Ensemble robusto |
| | Gradient Boosting | ✅ | R²=0.9995 | Alta precisão (offline) |
| **NLP/Seq** | TF-IDF + Similaridade | ✅ | 88.8% acurácia | Busca semântica |
| | Markov Chains | ✅ | 73.79% Top-3 | Autocomplete inteligente |
| **Outros** | PCA | ✅ | 99.99% var. | Compressão de features |
| | SVM | ✅ | 100% (Linear) | Classificação de margem |
| | Perceptron | ✅ | 100% (linear) | Base histórica |
| | Naive Bayes | ✅ | 100% (gaussiano) | Classificação probabilística |

---

## 3. O Protocolo Lázaro (Integração ML)

O Lázaro usa uma arquitetura de **3 camadas** para diagnosticar erros:

1.  **Camada 1 (Regras Hardcoded):** 17 padrões conhecidos (ex: `SyntaxError`, `ModuleNotFoundError`). Confiança ~0.95.
2.  **Camada 2 (ML Fallback):** TF-IDF + KNN treinado em 8.215 mensagens do `knowledge_lexicon`. Confiança ~0.75.
3.  **Camada 3 (Fallback Legacy):** `_LAUDOS` originais do sistema.

### 💡 A Dívida Técnica Resolvida (Snippets)
Antes, o Lázaro dava o diagnóstico mas não a cura. 
*   **Problema:** 95.8% dos registros em `knowledge_lexicon` tinham `snippet_fixed` nulo.
*   **Solução:** Script de migração (`migrate_snippets_filtered.py`) que vinculou 22 soluções reais da tabela `solutions` ao lexicon, extraindo diffs e snippets.
*   **Resultado:** O Lázaro agora sugere correções baseadas em diffs reais do Git.

---

## 4. Análise Temporal (Timeline)

Analisamos 38.362 comandos. Insights chave:
*   **Pico Noturno:** 40% dos comandos ocorrem entre 19h e 02h.
*   **Domingo Produtivo:** Maior volume (6.188 cmds) mas também maior taxa de erro (3.6%).
*   **Correlação de Erros:** Picos de erro (ex: Maio 9.6%) estão ligados a sistemas complexos (`vulcan`, `metal_build`), não a bugs do core.

---

## 5. Guia de Sobrevivência (Comandos Úteis)

### Testar Algoritmos
```bash
cd doxoade/research/machine_learning
python ml_cmd/[nome_do_algo]_cli.py self-test
python ml_cmd/[nome_do_algo]_cli.py demo
```

### Diagnosticar Snippets
```bash
python ml_experiments/diagnose_snippets.py
python ml_experiments/migrate_snippets_filtered.py --execute
```

### Analisar Timeline
```bash
doxoade timeline heatmap --scale day
doxoade timeline cmd-history --limit 20
```

---

## 6. Próximos Passos (Fase 4)

1.  **Integrar Markov Chains no CLI:** Criar `doxoade timeline suggest` para autocomplete preditivo.
2.  **Otimizar Gradient Boosting:** Implementar *Early Stopping* para reduzir tempo de treino de 9s para <2s.
3.  **Refinar Extração de Snippets:** Os 323 registros "vazios" precisam de um parser de diff mais robusto (capturar remoções/modificações, não apenas adições).
4.  **Testes de Carga:** Validar que a adição de ML não degrada o tempo de resposta do CLI (<30ms).

---

## 7. Lições Aprendidas (Não ignore isso!)

*   **Contexto é Rei:** Taxa de erro bruta sem contexto leva a conclusões erradas. Sempre correlacione com o projeto/comando.
*   **Simplicidade Vence:** Markov-1 superou Markov-2/3 devido à esparsidade dos dados.
*   **Híbrido é Robusto:** Regras hardcoded + ML cobre mais casos que cada um isolado.
*   **Dados Reais Validam Hipóteses:** Picos de erro = trabalho em sistemas complexos, não necessariamente falha de qualidade.

---


