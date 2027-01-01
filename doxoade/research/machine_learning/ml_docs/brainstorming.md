# Brainstorming: Tokenização Avançada e Otimização de Vocabulário

**Data:** 2027-01-01  
**Status:** Ideias registradas para estudo pós-Fase 8 (após validação do pipeline atual).

---

## 🧠 1. Agrupamento vs. Decomposição (Teoria das Palavras)
- **Problema atual:** O modelo character-level (ex: Shakespeare com 57 tokens) exige que o modelo aprenda a montar palavras letra por letra, o que consome muitos passos de treino e contexto.
- **Hipótese:** Conjuntos maiores de unidades semânticas (palavras, subpalavras, morfemas) aceleram drasticamente a convergência e a generalização.
- **Ação futura:** Migrar do tokenizador character-level para **BPE (Byte-Pair Encoding)** ou **WordPiece** (ex: biblioteca `tiktoken` ou `tokenizers` da Hugging Face).

## 🧩 2. Composição Dinâmica e Padrões
- **Conceito:** Em vez de tokenizar rigidamente caractere por caractere, o sistema deve reconhecer padrões e agrupá-los dinamicamente.
- **Exemplo prático:** 
  - "1234" não deve ser tokenizado como `['1', '2', '3', '4']`, mas sim como um único token numérico ou um padrão específico.
  - "1235" recebe uma representação diferente, preservando a precisão matemática/lógica sem gastar 4 passos de sequência.
- **Benefício:** Reduz o `block_size` efetivo, permitindo que o modelo "enxergue" mais longe no contexto com a mesma janela de atenção.

## 🔣 3. Alfabetos Alternativos e Expandidos
- **Ideia:** Explorar bases numéricas ou alfabéticas estruturadas para representação de dados.
- **Exemplos:**
  - **Hexadecimal/Base64:** Para representação compacta de dados binários ou hashes.
  - **Alfabeto estruturado (0-9, a-z, A-Z, símbolos):** Um vocabulário de ~90-100 caracteres bem definidos pode ser mais eficiente que o ASCII completo (256), eliminando caracteres de controle inúteis e agrupando case-sensitive de forma inteligente.
- **Objetivo:** Elevar o nível de precisão sem aumentar exponencialmente a dimensionalidade do embedding (`vocab_size`).

## 🤖 4. Tokenização Inteligente (Estilo Gemini / Modelos Multimodais)
- **Conceito:** O tokenizador não é um dicionário estático, mas um pré-processador que adapta a granularidade com base no tipo de dado.
- **Aplicação:** 
  - Texto natural: Tokenização por subpalavras (BPE).
  - Código/Comandos: Tokenização por AST (Abstract Syntax Tree) ou palavras-chave exatas.
  - Números/Dados estruturados: Tokenização numérica direta ou científica.
- **Desafio:** Implementar um "router" de tokenização que decida a melhor estratégia antes de alimentar o NanoGPT.

---

## 📌 Próximos Passos (Quando retomar este tópico)
1. Implementar um data loader que aceite `tiktoken` (GPT-4o encoding) ou BPE customizado.
2. Comparar a curva de aprendizado (loss vs. iterações) entre character-level e subword-level no mesmo dataset.
3. Testar a hipótese da "composição dinâmica" criando um tokenizador híbrido (regras regex para números + BPE para texto).

---
*Nota: Estas ideias são cruciais para a escalabilidade do sistema em produção, mas o foco atual é validar o pipeline de treino, backward pass e AutoTuner com o dataset character-level existente.*
