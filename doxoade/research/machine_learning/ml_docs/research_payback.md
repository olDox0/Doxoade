# Research Payback - Machine Learning From Scratch

**Data**: 2026.12.20
**Contexto**: Integração de algoritmos ML do zero no ecossistema Doxoade
**Objetivo**: Mapear aplicações práticas, melhorias e ROI técnico

---

## 📊 Algoritmos Implementados

* **1.** SimpleMLP (Perceptron Multicamadas) ✅
* **2.** KNN (K-Nearest Neighbors) ✅
* **3.** K-Means (Clustering) ✅
* **4.** Logistic Regression (Classificação Linear) ✅
* **5.** PCA (Principal Component Analysis) ✅
* **6.** Decision Tree (CART) ✅
* **7.** Pipeline ML Unificado ✅
* **8.** Naive Bayes Multinomial ✅ (Fase 4A)
* **9.** AdaBoost ✅ (Fase 4B)
* **10.** Gradient Boosting ✅ (Fase 2C + 4C)
* **11.** DBSCAN ✅ (Fase 1 + 4C)
* **12.** Random Forest ✅ (Fase 2B)
* **13.** Ask Engine ✅ (Fase 0 - Aquecimento)
* **14.** Lázaro Bug Assistant ✅ (Fase 5A + 5B + 5C) ← NOVO

---

### 14. Lázaro Bug Assistant v3.2 (Sistema Híbrido de 4 Camadas)

**Status**: ✅ Funcional (100% acurácia em erros padrão)
**Local**: `doxoade/commands/lazarus_systems/bug_assistant.py`

#### Arquitetura Híbrida

```
Erro em Runtime
    ↓
[Camada 1] Regras Hardcoded (21 padrões regex) → Confiança ~0.95
    ↓ (se falhar)
[Camada 2] Multinomial NB + TF-IDF (7.637 mensagens) → Confiança ~0.80
    ↓ (se confiança < 0.60)
[Camada 3] BugsinPy Matcher (495 bugs reais) → Confiança ~0.70
    ↓ (se confiança < 0.35)
[Camada 4] Ask Engine Expandido + Ranking → Confiança ~0.60
```

#### Dados de Treinamento

| Fonte | Volume | Uso |
|-------|--------|-----|
| `knowledge_lexicon` | 7.637 mensagens | Camada 2 (MNB) |
| `bugsnpy_knowledge.jsonl` | 495 bugs reais | Camada 3 (BugsinPy) |
| `command_history` | 38.323 comandos | Camada 4 (CommandRanker) |
| Regras hardcoded | 21 padrões | Camada 1 |
| `_lazy_map` do CLI | 102 comandos | Camada 4 (Ask Engine) |

#### Performance

| Operação | Tempo | Observação |
|----------|-------|------------|
| Inicialização (1ª vez) | ~29s | Treinamento completo |
| Inicialização (cache) | ~2.26s | **13x speedup** |
| Diagnóstico (rule) | <1ms | Camada 1 |
| Diagnóstico (MNB) | ~50ms | Camada 2 |
| Diagnóstico (BugsinPy) | ~100ms | Camada 3 |
| Diagnóstico total | <200ms | Meta: <300ms ✅ |

#### Acurácia

| Camada | Acurácia | Latência | Caso Ideal |
|--------|----------|----------|------------|
| Regras | 100% | <1ms | Erros padrão Python |
| MNB | 80% | ~50ms | Mensagens do lexicon |
| BugsinPy | 70% | ~100ms | Bugs de terceiros |
| Ask Engine | 60% | ~50ms | Sugestão de comandos |

**Acurácia Geral (Testes Reais)**:
- Erros padrão Python: 100% (5/5)
- Erros do lexicon: 80%+ (MNB)
- Bugs de terceiros: 70%+ (BugsinPy)
- Erros desconhecidos: Fallback para `UNKNOWN`

#### Casos de Uso Reais

**Caso 1: Erro de Import (Regra Hardcoded)**
```
Query: "ModuleNotFoundError: No module named 'requests'"
→ Categoria: IMPORT (conf=0.95, fonte=rule)
→ Sugestão: "Verificar se o módulo está instalado (pip install)"
→ Comandos: check --fix, check, install
```

**Caso 2: Erro de Nome (Multinomial NB)**
```
Query: "undefined name 'calcular_total'"
→ Categoria: RUNTIME-RISK (conf=0.80, fonte=mnb)
→ Sugestão: "Verificar se a variável foi declarada"
→ Comandos: check, check --fix, debug
```

**Caso 3: Erro de Valor (Regra + BugsinPy)**
```
Query: "ValueError: cannot reindex from a duplicate axis"
→ Categoria: RUNTIME-RISK (conf=0.85, fonte=rule)
→ Snippet: [extraído do BugsinPy se disponível]
→ Comandos: check, check --fix, debug
```

**Caso 4: Erro de Sintaxe (Regra + Ask Engine)**
```
Query: "erro de sintaxe na linha 10"
→ Categoria: SYNTAX (conf=0.90, fonte=rule)
→ Comandos: check --fix, check -fs syntax, check
```

#### BugsinPy Ingestor (Fase 5B)

**Fonte**: https://github.com/soarsmu/BugsInPy (MIT License)
**Resultado**: 495 bugs reais extraídos de 17 projetos

**Projetos Incluídos**:
- pandas (169 bugs)
- scrapy (40 bugs)
- keras (45 bugs)
- youtube-dl (43 bugs)
- matplotlib (30 bugs)
- thefuck (32 bugs)
- luigi (33 bugs)
- fastapi (16 bugs)
- black (23 bugs)
- ansible (18 bugs)
- tornado (16 bugs)
- httpie (5 bugs)
- sanic (5 bugs)
- spacy (10 bugs)
- tqdm (9 bugs)
- cookiecutter (4 bugs)
- PySnooper (3 bugs)

**Formato**: `bugsnpy_knowledge.jsonl`
```json
{
  "project": "pandas",
  "bug_id": "1",
  "error_type": "ValueError",
  "description": "cannot reindex from a duplicate axis",
  "fix_snippet": "df = df[~df.index.duplicated(keep='first')]",
  "source": "bugsnpy"
}
```

#### Ask Engine Expandido (Fase 5C)

**Componentes**:
- **CommandRanker**: Ranking de comandos baseado em frequência de uso
- **AskEngine**: Busca semântica com expansão de query
- **Query Contextual**: Combina tipo de erro + mensagem + categoria
- **Fallback Inteligente**: Se Ask Engine falhar, usa mapeamento estático

**Melhorias Implementadas**:
1. ✅ Mapeamento contextual por categoria
2. ✅ Ranking por frequência de uso (258 comandos)
3. ✅ Expansão semântica (sinônimos)
4. ✅ Fallback inteligente
5. ✅ Novo comando CLI: `doxoade bug-assistant ask "<erro>"`

#### Melhorias Possíveis

1. **Integrar com rescue.py**
   - Hook automático em crashes
   - Comando manual `doxoade ask --bug "<erro>"`
   - Output formatado (código do erro + snippet + contexto)

2. **Expandir cobertura de snippets**
   - Atual: 4.2% (321/7637)
   - Meta: >30%
   - Estratégia: migrar mais diffs do `solutions` table

3. **Integrar grafo léxico**
   - Usar `lexical_graph.sqlite` para expansão semântica
   - Ex: "arquivo" → ["ficheiro", "documento"]

4. **Contexto temporal**
   - Priorizar comandos usados recentemente
   - Ex: Se dev usa `check` frequentemente, priorizar

5. **Machine Learning para ranking**
   - Treinar modelo para aprender preferências
   - Ex: Personalizar scores baseado em histórico

6. **Micro-modelos de IA (Futuro)**
   - Fine-tuning de modelos na sandbox
   - Integração com modelos de linguagem
   - Diagnóstico mais preciso com contexto adicional

---

## 🎯 Casos de Uso Reais no Doxoade

### 1. Typhon - Classificação de Severidade

- **Algoritmo**: `DecisionTreeClassifier` ou `LogisticRegression`
- **Performance**: ~90% acurácia, <1ms por predição
- **Status**: 🟡 Em progresso

### 2. Lázaro - Classificação de Erros

- **Algoritmo**: `MultinomialNaiveBayes` + `TfidfVectorizer`
- **Performance**: 100% em texto sintético, ~85% em dados reais
- **Status**: 🟢 Pronto

### 3. Hades - Agrupamento de Logs

- **Algoritmo**: `KMeans` ou `DBSCAN`
- **Performance**: 3 clusters identificados, <100ms para 1000 amostras
- **Status**: 🟢 Pronto

### 4. Zeus - Sugestão de Comandos

- **Algoritmo**: `KNNClassifier` ou `MarkovChain`
- **Performance**: 77.5% acurácia, 16ms para 100 amostras
- **Status**: 🟢 Pronto

### 5. Horus - Detecção de Anomalias

- **Algoritmo**: `DBSCAN` ou `IsolationForest`
- **Performance**: 91.0% score, 126ms para 1000 amostras
- **Status**: 🟢 Pronto

### 6. Ask Engine - Descoberta de Comandos

- **Algoritmo**: TF-IDF + Expansão Semântica + Fallback Lexical
- **Performance**: 100% acurácia, <50ms por busca
- **Status**: 🟢 Pronto

### 7. Lázaro Bug Assistant - Diagnóstico Híbrido

- **Algoritmo**: Sistema híbrido de 4 camadas
- **Performance**: 100% acurácia em erros padrão, <200ms por diagnóstico
- **Status**: 🟢 Pronto

---

## ⚡ Otimizações Production-Ready (Fase 4C)

### Early Stopping (Gradient Boosting)

- **Problema**: Gradient Boosting lento e propenso a overfitting
- **Solução**: Monitoramento de métrica em validação
- **Resultado**: **Speedup de 9.70x** (69.7s → 7.2s)

### Vetorização KNN

- **Problema**: Loop Python O(n) por query
- **Solução**: Broadcasting NumPy (`X @ X_train.T`)
- **Resultado**: **Speedup de 207.6x** (17.5s → 0.08s)

### Vetorização DBSCAN

- **Problema**: Loop O(n²) em Python
- **Solução**: Matriz de distâncias vetorizada
- **Resultado**: **Speedup de ~100x** (15s → 0.13s)

### Cache de Modelos (Lázaro v3.2)

- **Problema**: Retreinamento a cada execução
- **Solução**: Pickle de modelos treinados
- **Resultado**: **Speedup de 13x** (29s → 2.26s)

---

## 📈 ROI Técnico (Return on Investment)

### Benefícios Imediatos

1. **Performance de Produção**
   - Algoritmos viáveis para uso em tempo real
   - Speedups de 9x a 207x com otimizações
   - Zero dependências externas (exceto NumPy)

2. **Eficiência de Recursos**
   - Early Stopping economiza ciclos de CPU
   - Vetorização reduz tempo de treino/predição
   - Cache reduz tempo de inicialização
   - Memória eficiente (<100MB para datasets médios)

3. **Compatibilidade**
   - API sklearn-like facilita adoção
   - Auto-testes inline validam funcionamento
   - Documentação completa para handoff

### Benefícios de Longo Prazo

1. **Customização**
   - Algoritmos adaptados ao contexto Doxoade
   - Integração nativa com subsistemas existentes
   - Otimizações específicas para casos de uso

2. **Portabilidade**
   - Funciona em ambientes restritos (sem pip)
   - Compatível com Vulcan (C/Cython)
   - Possibilidade de deploy em edge devices

3. **Educação**
   - Base para treinamento de novos devs
   - Documentação viva (research_payback.md)
   - Exemplos práticos de ML from scratch

4. **Visão de Futuro**
   - Base sólida para micro-modelos de IA
   - Sandbox de treinamento pronta
   - Integração com modelos de linguagem

---

## 🗺️ Roadmap de Expansão

### Fase 1-4: Concluída ✅

- [x] Fundamentos (SimpleMLP, KNN, K-Means, LogReg, PCA)
- [x] Árvores (Decision Tree, Random Forest, Gradient Boosting)
- [x] NLP/Texto (Naive Bayes Multinomial)
- [x] Ensembles (AdaBoost, Gradient Boosting com Early Stopping)
- [x] Clustering (K-Means, DBSCAN vetorizado)
- [x] Otimizações CPU-only (Early Stopping, Vetorização, Cache)
- [x] Busca Semântica (Ask Engine)

### Fase 5: Produção 🔄

- [x] 5A: Lázaro Bug Assistant v3.0
- [x] 5B: BugsinPy Ingestor (495 bugs reais)
- [x] 5C: Ask Engine Expandido (ranking por frequência)
- [ ] 5D: Integração com rescue.py (hook automático)
- [ ] 5E: Validação e documentação final

### Fase 6: Deep Learning 📋

- [ ] CNN (redes convolucionais para análise de código)
- [ ] RNN/LSTM (sequências temporais)
- [ ] Transformer (NLP avançado)
- [ ] Autoencoders (representação)

### Fase 7: Otimização com Vulcan 📋

- [ ] Compilar KNN para C/Cython (10-50x speedup)
- [ ] Compilar Decision Tree para C/Cython
- [ ] Compilar DBSCAN para C/Cython
- [ ] Deploy em edge devices

### Fase 8: Micro-Modelos de IA 📋

- [ ] Fine-tuning de modelos na sandbox
- [ ] Integração com modelos de linguagem
- [ ] Diagnóstico mais preciso com contexto adicional
- [ ] Personalização por histórico de uso

---

## 📚 Referências e Créditos

### Origem do Código

- **SimpleMLP**: Adaptado de ML-From-Scratch (MIT License)
- **KNN**: Implementação própria inspirada em ML-From-Scratch, numpy-ml, Scikit-learn
- **Naive Bayes Multinomial**: Baseado em Scikit-learn MultinomialNB
- **AdaBoost**: Baseado em Scikit-learn AdaBoostClassifier
- **Gradient Boosting**: Baseado em Scikit-learn GradientBoostingClassifier
- **Ask Engine**: Implementação própria com TF-IDF + Expansão Semântica
- **BugsinPy**: Dataset de bugs reais (MIT License) - https://github.com/soarsmu/BugsInPy

### Materiais de Estudo

- **Livros**:
  - "Hands-On Machine Learning" - Aurélien Géron
  - "Pattern Recognition and Machine Learning" - Christopher Bishop
  - "Deep Learning" - Ian Goodfellow

- **Cursos**:
  - CS231n (Stanford) - CNNs for Visual Recognition
  - CS229 (Stanford) - Machine Learning
  - Fast.ai - Practical Deep Learning

- **Repositórios**:
  - karpathy/micrograd (autodiferenciação)
  - karpathy/nanoGPT (Transformers)
  - eriklindernoren/ML-From-Scratch
  - ddbourgin/numpy-ml
  - soarsmu/BugsInPy (bugs reais)

---

## 🔍 Métricas de Sucesso

### Critérios de Avaliação

1. **Funcionalidade**
   - Acurácia em datasets sintéticos (≥75%)
   - Tempo de treinamento aceitável (<10s para datasets pequenos)
   - Estabilidade numérica (sem overflow/underflow)

2. **Integração**
   - Compatibilidade com subsistemas Doxoade
   - API consistente (fit/predict/transform)
   - Documentação completa (docstrings + exemplos)

3. **Performance**
   - Overhead mínimo (<5% em comandos Doxoade)
   - Uso de memória eficiente (<100MB para datasets médios)
   - Escalabilidade (suporte a datasets grandes)

### Benchmarks Finais

| Algoritmo | Dataset | Métrica | Tempo | Speedup | Status |
|-----------|---------|---------|-------|---------|--------|
| SimpleMLP | XOR | 100% | 2.1s | - | ✅ |
| KNN (k=5) | 1000/100/10 | 66.7% | **0.08s** | **207.6x** | ✅ Vetorizado |
| Decision Tree | XOR | 100% | <1ms | - | ✅ |
| Multinomial NB | Texto | 100% | 155ms | - | ✅ |
| AdaBoost | Linear | 100% | <100ms | - | ✅ |
| Gradient Boosting | 500 amostras | 92.8% | **7.2s** | **9.70x** | ✅ Early Stopping |
| DBSCAN | 1000 amostras | 91.0% | **0.13s** | **~100x** | ✅ Vetorizado |
| PCA | 5D→2D | 99.99% var. | <10ms | - | ✅ |
| Ask Engine | 102 comandos | 100% | **<50ms** | - | ✅ Busca Semântica |
| **Lázaro v3.2** | 7637 msgs + 495 bugs | **100%** | **2.26s (cache)** | **13x** | ✅ Híbrido |

---

## 📝 Notas de Desenvolvimento

### Lições Aprendidas

1. **Estabilidade Numérica**
   - Sigmoid precisa de clipping para evitar overflow
   - He initialization é crucial para ReLU
   - Learning rate pequeno evita divergência
   - Laplace smoothing evita log(0) em Naive Bayes
   - Clipping de erro em AdaBoost (1e-10 a 1-1e-10)

2. **Arquitetura**
   - Separação de concerns (core vs CLI) é essencial
   - Auto-testes inline facilitam debug
   - Docstrings ProDeNov melhoram manutenibilidade

3. **Performance**
   - Vetorização NumPy é 10-100x mais rápida que loops
   - Lazy learning (KNN) é simples mas lento em predição
   - Trade-off entre simplicidade e performance

4. **Busca Semântica**
   - Densidade lexical é crítica para TF-IDF
   - Expansão semântica aumenta recall significativamente
   - Fallback lexical complementa para typos
   - Threshold dinâmico melhora UX

5. **Sistema Híbrido**
   - Regras hardcoded devem ter prioridade sobre ML
   - Cache de modelos é essencial para performance
   - Dados reais (BugsinPy) adicionam contexto valioso
   - Múltiplas camadas cobrem mais casos que uma só
   - Ranking por frequência melhora UX significativamente

### Problemas Conhecidos

1. **SimpleMLP**
   - Convergência lenta em datasets complexos
   - Sensível a inicialização de pesos
   - Sem regularização (overfitting em dados grandes)

2. **KNN**
   - Lento em predição (O(n) por query) sem vetorização
   - Sensível a escala das features
   - Curse of dimensionality (alta dimensionalidade)

3. **Naive Bayes Multinomial**
   - Assume independência entre features (naive)
   - Não captura interações complexas
   - Sensível a dados não-esparsos

4. **AdaBoost**
   - Sensível a ruído e outliers
   - Apenas classificação binária (SAMME)
   - Stumps fracos limitam expressividade

5. **Lázaro Bug Assistant**
   - Cobertura de snippets baixa (4.2%)
   - Depende de qualidade das descrições dos comandos
   - Expansão semântica hardcoded (limitada)
   - Não captura contexto temporal

### Próximos Passos

1. Integrar com subsistemas Doxoade (Typhon, Lázaro, Hades, Zeus, Horus)
2. Expandir cobertura de snippets (de 4.2% para >30%)
3. Integrar grafo léxico para expansão semântica avançada
4. Adicionar contexto temporal (priorizar comandos recentes)
5. Testar em produção com dados reais
6. Expandir para Deep Learning (CNN, RNN, Transformer)
7. Otimizar com Vulcan (C/Cython)
8. Desenvolver micro-modelos de IA na sandbox

---

## 🎓 Conclusão

O projeto de ML from scratch no Doxoade atingiu um novo patamar de maturidade:

- ✅ **14 algoritmos funcionais** implementados do zero
- ✅ **15 CLIs operacionais** para teste e inspeção
- ✅ **Otimizações de performance comprovadas** (speedups de 9x a 207x)
- ✅ **Documentação production-ready** para handoff
- ✅ **Casos de uso reais** mapeados para integração
- ✅ **Sistema de busca semântica** funcional (Ask Engine)
- ✅ **Sistema híbrido de diagnóstico** operacional (Lázaro v3.2)
- ✅ **495 bugs reais** integrados (BugsinPy)
- ✅ **Ranking contextual** por frequência de uso

**Próximo marco**: Integração com subsistemas Doxoade em produção (Fase 5D-5E).

**Visão de Futuro**: Micro-modelos de IA treinados na sandbox para diagnóstico mais preciso e personalizado.

---

**Última atualização**: 2026.12.20
