# Análise: Treino de Modelos From Scratch

**Data:** 2027-01-01  
**Status:** Diagnóstico inicial completo

---

## 🔍 Diagnóstico do Problema

### Sintomas Observados

1. **Loss reduz bem** (82.86% em 50 steps)
2. **Geração ruim**: tokens repetitivos ('|||||', '         ', 'acracora')
3. **Distribuição uniforme**: top-5 probs entre 0.05-0.15 (modelo sem confiança)
4. **Loop de repetição**: modelo entra em ciclo depois de alguns tokens

### Causas Raiz Prováveis

#### 1. Overfitting em Dataset Pequeno
- **Dataset:** 2984 pares (após expansão com sinônimos)
- **Modelo:** 0.199M parâmetros
- **Ratio:** ~67 pares por parâmetro (muito baixo)
- **Problema:** Modelo memoriza padrões específicos em vez de aprender regras gerais

#### 2. Falta de Regularização
- **Weight decay:** 0.1 (pode não ser suficiente)
- **Dropout:** não implementado
- **Label smoothing:** não implementado
- **Gradient clipping:** não implementado

#### 3. Arquitetura Subótima para Few-Shot
- **4 layers, 4 heads, 64 embd:** pode ser grande demais para 2984 pares
- **Sem pré-treino:** modelo parte do zero (random init)
- **Sem transfer learning:** não aproveita conhecimento linguístico prévio

#### 4. Formato de Treino Problemático
- **Formato:** `en|pt.` (caractere por caractere)
- **Problema:** Modelo precisa aprender:
  - Quando parar de gerar EN
  - Quando começar PT
  - Quando parar PT (EOS)
- **Complexidade:** 3 transições em sequência curta

---

## 📚 Fundamentos: Treino From Scratch

### O Que Significa "From Scratch"

Treinar um modelo **from scratch** significa:
- Inicializar pesos aleatoriamente (random init)
- Treinar apenas nos dados disponíveis
- Não usar pré-treino em corpus grande
- Não usar transfer learning

### Quando Funciona

✅ **Funciona bem quando:**
- Dataset grande (>100k exemplos)
- Modelo pequeno (ratio exemplos/parâmetros > 1000)
- Tarefa simples (classificação, regressão)
- Tempo de treino ilimitado

### Quando Falha

❌ **Falha quando:**
- Dataset pequeno (<10k exemplos)
- Modelo grande (ratio < 100)
- Tarefa complexa (geração de sequência)
- Tempo de treino limitado

---

## 🎯 Estratégias para Few-Shot Learning

### 1. Regularização Agressiva

**Objetivo:** Evitar overfitting em dataset pequeno

**Técnicas:**
- **Dropout:** 0.3-0.5 em todas as camadas
- **Weight decay:** 0.5-1.0 (mais forte)
- **Label smoothing:** 0.1 (suaviza targets)
- **Gradient clipping:** max_norm=1.0 (evita exploding gradients)

**Implementação:**
```python
# Dropout
class TransformerBlock:
    def __init__(self, dropout=0.3):
        self.dropout = dropout
    
    def forward(self, x):
        x = self.attention(x)
        x = np.random.binomial(1, 1-self.dropout, x.shape) * x / (1-self.dropout)
        # ...
```

### 2. Arquitetura Menor

**Objetivo:** Reduzir capacidade do modelo para evitar memorização

**Configuração recomendada:**
- **Layers:** 2 (em vez de 4)
- **Heads:** 2 (em vez de 4)
- **Embd:** 32 (em vez de 64)
- **Parâmetros:** ~0.05M (em vez de 0.2M)

**Ratio esperado:** 2984 / 50000 = ~60 pares por parâmetro (ainda baixo, mas melhor)

### 3. Data Augmentation

**Objetivo:** Aumentar dataset artificialmente

**Técnicas:**
- **Back-translation:** EN→PT→EN (cria variações)
- **Synonym replacement:** Trocar palavras por sinônimos
- **Random deletion:** Remover palavras aleatoriamente
- **Random swap:** Trocar ordem de palavras

**Implementação:**
```python
def augment_pair(en, pt, n_aug=3):
    augmented = [(en, pt)]
    for _ in range(n_aug):
        # Synonym replacement em PT
        pt_aug = replace_with_synonyms(pt)
        augmented.append((en, pt_aug))
    return augmented
```

### 4. Format Simplification

**Objetivo:** Reduzir complexidade da tarefa

**Formato atual:** `en|pt.`
**Formato proposto:** `en|pt` (sem EOS, usar max_length)

**Benefício:** Modelo foca em mapear EN→PT, não em aprender quando parar

### 5. Teacher Forcing com Decay

**Objetivo:** Ajudar modelo nos primeiros steps

**Técnica:**
- **Steps 0-100:** 100% teacher forcing (usar ground truth)
- **Steps 100-200:** 75% teacher forcing
- **Steps 200+:** 50% teacher forcing

**Benefício:** Modelo aprende padrões básicos antes de generalizar

---

## 🔬 Plano de Investigação

### Fase 1: Diagnóstico Detalhado (1 dia)

1. **Analisar loss curves**
   - Plotar train loss vs val loss
   - Identificar ponto de overfitting
   - Verificar se há divergência precoce

2. **Analisar gradientes**
   - Verificar magnitude dos gradientes
   - Identificar exploding/vanishing gradients
   - Verificar distribuição por camada

3. **Analisar ativações**
   - Verificar se há dead neurons
   - Identificar saturação de ativações
   - Verificar distribuição por camada

### Fase 2: Regularização (2 dias)

1. **Implementar dropout**
   - Testar dropout=0.1, 0.3, 0.5
   - Medir impacto em val loss
   - Identificar valor ótimo

2. **Ajustar weight decay**
   - Testar wd=0.1, 0.5, 1.0
   - Medir impacto em generalização
   - Identificar valor ótimo

3. **Implementar label smoothing**
   - Testar smoothing=0.05, 0.1, 0.2
   - Medir impacto em calibração
   - Identificar valor ótimo

### Fase 3: Arquitetura (2 dias)

1. **Testar modelos menores**
   - 2 layers, 2 heads, 32 embd
   - 2 layers, 4 heads, 32 embd
   - 3 layers, 2 heads, 48 embd

2. **Comparar performance**
   - Medir val loss
   - Medir tempo de treino
   - Identificar melhor trade-off

3. **Analisar capacidade**
   - Verificar se modelo menor generaliza melhor
   - Identificar ponto ótimo de capacidade

### Fase 4: Data Augmentation (2 dias)

1. **Implementar synonym replacement**
   - Usar grafo léxico para sinônimos
   - Gerar 3x mais dados
   - Medir impacto em val loss

2. **Implementar back-translation**
   - Treinar modelo PT→EN
   - Usar para gerar variações EN
   - Medir impacto em generalização

3. **Combinar técnicas**
   - Synonym + back-translation
   - Medir impacto combinado
   - Identificar melhor estratégia

### Fase 5: Formato e Treino (2 dias)

1. **Simplificar formato**
   - Remover EOS token
   - Usar max_length fixo
   - Medir impacto em convergência

2. **Implementar teacher forcing**
   - Decay de 100% para 50%
   - Medir impacto em estabilidade
   - Identificar schedule ótimo

3. **Ajustar learning rate**
   - Testar lr=0.0005, 0.001, 0.002
   - Implementar warmup
   - Identificar valor ótimo

---

## 📊 Métricas de Sucesso

### Quantitativas

1. **Val loss:** < 1.5 (atual: 0.78, mas geração ruim)
2. **BLEU score:** > 0.3 (tradução automática)
3. **Acurácia:** > 60% (traduções corretas)
4. **Tempo de treino:** < 10 minutos (500 steps)

### Qualitativas

1. **Geração coerente:** PT faz sentido semanticamente
2. **Sem repetição:** Modelo não entra em loop
3. **Diversidade:** Gera variações válidas
4. **Generalização:** Funciona em palavras não vistas

---

## 🎓 Lições Aprendidas

### 1. Loss ≠ Qualidade de Geração
- Modelo pode ter loss baixo mas gerar lixo
- Sempre validar com geração manual
- Loss é necessário mas não suficiente

### 2. Few-Shot é Difícil
- Modelos grandes overfit rapidamente
- Regularização é essencial
- Data augmentation ajuda muito

### 3. Formato Importa
- Formato complexo = tarefa complexa
- Simplificar formato ajuda convergência
- EOS tokens são difíceis de aprender

### 4. Diagnóstico é Crucial
- Sem profiling, não sabemos onde está o problema
- Analisar gradientes, ativações, loss curves
- Dados guiam decisões, não intuição

---

## 🚀 Próximos Passos

### Imediato (hoje)
1. **Implementar dropout** (0.3)
2. **Reduzir modelo** (2 layers, 2 heads, 32 embd)
3. **Simplificar formato** (remover EOS)

### Curto prazo (2-3 dias)
4. **Implementar data augmentation** (synonym replacement)
5. **Ajustar learning rate** (warmup + decay)
6. **Validar com BLEU score**

### Médio prazo (1 semana)
7. **Implementar teacher forcing**
8. **Testar back-translation**
9. **Otimizar hiperparâmetros**

---

## 💡 Conclusão

Treinar modelos from scratch em few-shot é **desafiador mas possível**. O problema atual não é o modelo em si, mas a **falta de regularização e data augmentation**.

Com as técnicas corretas (dropout, modelo menor, data augmentation), esperamos:
- **Reduzir overfitting**
- **Melhorar generalização**
- **Gerar traduções coerentes**

O grafo léxico é um **ativo valioso** que podemos usar para data augmentation (sinônimos, back-translation).

**Princípio:** "Em few-shot, regularização > capacidade do modelo."

---

**Fim do Documento**
