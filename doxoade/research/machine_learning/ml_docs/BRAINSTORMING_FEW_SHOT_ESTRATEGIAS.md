# Brainstorming: Estratégias para Few-Shot Learning Eficiente

**Data:** 2027-01-01  
**Objetivo:** Aprender padrões de qualidade (diálogos, coerência) com 1/4 do volume de dados em ambiente limitado.

---

## 📊 Diagnóstico do Experimento 1

**Resultado:** Aumentar apenas o número de heads (4 → 8 → 13 → 16) **não melhorou** o few-shot learning.
- **4 heads** foi o melhor (33.85% redução de loss, 1.1 diálogos detectados).
- **13 heads** piorou a detecção de diálogos (0.0) e triplicou o tempo.
- **16 heads** com `n_embd=64` resultou em `head_dim=4`, causando colapso de representação (entropia artificialmente baixa, texto repetitivo).

**Conclusão:** Mais parâmetros/heads sem mudança na *forma* de aprender não resolve o problema. Precisamos de estratégias qualitativas, não apenas quantitativas.

---

## 💡 Eixo 1: Tokenização e Representação de Dados (Sua Ideia)

O gargalo atual é que o modelo gasta capacidade aprendendo a montar letras em palavras, em vez de aprender a estrutura do texto.

### 1.1 Tokenização Híbrida/Dinâmica (Prioridade Alta)
- **Ideia:** Em vez de character-level puro, usar um vocabulário expandido que inclua:
  - Caracteres individuais (para flexibilidade).
  - **Bigramas/Trigramas frequentes** (ex: "th", "ing", "ed", ": ", "\n\n").
  - **Tokens estruturais** (ex: um token único para "[FIM_DE_FALA]").
- **Benefício:** Reduz o comprimento da sequência em ~30-40%, permitindo que o modelo "veja" mais contexto com o mesmo `block_size`.
- **Implementação:** Scanner simples de frequência no dataset antes do treino para construir um vocabulário customizado de ~100-150 tokens.

### 1.2 Data Augmentation Estrutural
- **Ideia:** Se temos apenas 500 tokens, criar variações que preservam a *forma* mas mudam o *conteúdo*.
  - Ex: Trocar "ROMEO:" por "JULIET:" mantendo a mesma estrutura de resposta.
  - Ex: Inverter a ordem de linhas de diálogo independentes.
- **Benefício:** Aumenta o dataset efetivo sem coletar novos dados, forçando o modelo a aprender a *regra* em vez de memorizar o texto.

---

## 🧠 Eixo 2: Arquitetura e Especialização Real

Aumentar heads não funcionou porque todos os heads ainda competem pelo mesmo gradiente global.

### 2.1 Attention Masks Diferenciadas por Head (Prioridade Média)
- **Ideia:** Forçar especialização via máscara causal modificada.
  - **Heads 1-2 (Estrutura):** Máscara que dá peso extra a tokens de pontuação (".", ":", "\n").
  - **Heads 3-4 (Conteúdo):** Máscara causal padrão.
- **Benefício:** Garante que pelo menos alguns heads foquem na formatação, resolvendo o problema de "ruído estruturado".

### 2.2 Bottleneck de Informação (Information Bottleneck)
- **Ideia:** Reduzir drasticamente `n_embd` (ex: para 32) mas manter 4 heads. Isso força o modelo a aprender representações mais densas e essenciais, evitando overfitting em datasets pequenos.
- **Benefício:** Menos parâmetros = menos risco de memorizar ruído em few-shot.

---

## 🎯 Eixo 3: Estratégias de Treino e Loss

O modelo está otimizando para "prever o próximo caractere", mas nós queremos que ele aprenda "estrutura de diálogo".

### 3.1 Loss Estrutural Adicional (Prioridade Alta)
- **Ideia:** Adicionar um termo à função de loss que penaliza especificamente erros estruturais.
  - Ex: Se o token anterior era ":", penalizar fortemente se o próximo token não for maiúsculo ou espaço.
  - Ex: Penalizar sequências muito longas sem "\n".
- **Implementação:** `loss_total = loss_cross_entropy + lambda * loss_estrutural`
- **Benefício:** Guia o gradiente para priorizar padrões de formatação desde o step 1.

### 3.2 Curriculum Learning (Aprendizado Curricular)
- **Ideia:** Treinar em fases.
  - **Fase 1 (50 steps):** Treinar apenas para prever tokens de estrutura (":", "\n", ".", maiúsculas). Congelar pesos de conteúdo.
  - **Fase 2 (150 steps):** Descongelar tudo e treinar next-token prediction normal.
- **Benefício:** Estabelece a "espinha dorsal" estrutural antes de preencher com detalhes.

### 3.3 Gradient Accumulation
- **Ideia:** Acumular gradientes de 4 micro-batches antes de atualizar os pesos.
- **Benefício:** Simula um batch size de 16 sem aumentar o pico de RAM. Gradientes mais estáveis em datasets pequenos.

---

## ⚙️ Eixo 4: Otimizações de Sistema (Para viabilizar as ideias acima)

### 4.1 Validação em Tempo Real (Early Stopping)
- **Ideia:** Calcular a loss no `val.bin` a cada 10 steps.
- **Benefício:** Detectar overfitting precoce (quando train loss cai mas val loss sobe), permitindo parar o treino no ponto ótimo de generalização.

### 4.2 Checkpointing Automático
- **Ideia:** Salvar os pesos do modelo (`np.savez`) a cada 50 steps.
- **Benefício:** Permite retomar treinos longos ou testar diferentes configurações de geração a partir do mesmo ponto de treino, sem recomeçar do zero.

---

## 🚀 Plano de Ação Sugerido (Próximos 3 Passos)

Com base no custo-benefício para nosso ambiente limitado:

1. **Passo 1 (Imediato): Implementar Tokenização Híbrida Simples**
   - Criar um script que identifica os 20 bigramas mais comuns no Shakespeare e os trata como tokens únicos.
   - Retreinar o baseline (4 heads) com esse novo vocabulário.
   - *Hipótese:* A entropia vai subir e a coerência visual vai melhorar drasticamente.

2. **Passo 2 (Curto Prazo): Adicionar Loss Estrutural**
   - Modificar a função de loss para dar peso 5x a erros após ":" ou "\n".
   - *Hipótese:* O modelo aprenderá a formatar diálogos corretamente em menos de 100 steps.

3. **Passo 3 (Médio Prazo): Gradient Accumulation + Validação**
   - Implementar acumulação de gradientes para estabilizar o treino.
   - Adicionar monitoramento de validation loss para early stopping.

---

## 📝 Notas sobre Ideias Descartadas (Por Agora)

- **MoE (Mixture of Experts):** Muito complexo para implementar em NumPy puro neste estágio.
- **Flash Attention:** O ganho seria apenas de velocidade, não de qualidade de aprendizado few-shot.
- **Aumentar `n_layer` para >4:** Já vimos que mais parâmetros sem mudança qualitativa leva a overfitting rápido em 500 tokens.

---

**Próxima Decisão:** Qual desses eixos faz mais sentido atacarmos primeiro? Recomendo fortemente o **Passo 1 (Tokenização Híbrida)**, pois ataca a raiz do problema de "gastar capacidade aprendendo letras".
