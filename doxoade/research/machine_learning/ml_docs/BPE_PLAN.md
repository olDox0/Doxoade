# Planejamento: BPE (Byte-Pair Encoding) para NanoGPT

**Data:** 2027-01-01  
**Status:** 📋 PLANEJADO  
**Autor:** Dionisio (Lab ML)  
**Contexto:** Sucessor da Fase 8 — resolver problema de representação na raiz

---

## 🎯 Problema que o BPE Resolve

### Diagnóstico da Fase 8

Com tokenização em nível de caractere, o NanoGPT:
- Gasta capacidade aprendendo a montar letras em palavras
- Sequências longas (ex: "amor" = 4 tokens) reduzem o contexto efetivo
- Não captura unidades semânticas ("amor" deveria ser 1 token, não 4)
- Vocabulário é fixo (57 caracteres) — não escala para novos domínios

### O que o BPE Oferece

| Característica | Char-level | BPE |
|----------------|-----------|-----|
| Tokens por palavra | 4-10 | 1-3 |
| Vocabulário | 57 fixo | 5k-50k expansível |
| Contexto efetivo | Curto | 4x maior |
| Unidades semânticas | Nenhuma | Parcial |
| OOV (out-of-vocab) | Nunca | Raro (fallback a bytes) |

**Ganho esperado:** Redução de 3-4x no comprimento da sequência = 3-4x mais contexto efetivo.

---

## 📚 Fundamentos do BPE

### Algoritmo (Sennrich et al., 2015)

```
1. Iniciar com vocabulário de caracteres únicos
2. Contar frequência de todos os pares de símbolos adjacentes
3. Fundir o par mais frequente em um novo símbolo
4. Repetir até atingir tamanho de vocabulário alvo
```

### Exemplo Prático

**Texto de treino:** "low low low low lower lower newest widest newest"

**Iteração 1:** Par mais frequente = `('l', 'o')` → funde para `lo`  
**Iteração 2:** Par mais frequente = `('lo', 'w')` → funde para `low`  
**Iteração 3:** Par mais frequente = `('e', 'r')` → funde para `er`  
**Iteração 4:** Par mais frequente = `('low', 'er')` → funde para `lower`

**Resultado:** "lower" vira 1 token em vez de 5 caracteres.

---

## 🏗️ Arquitetura Proposta

### Módulo `bpe_tokenizer.py`

```
doxoade/research/machine_learning/ml_core/from_scratch/
└── bpe_tokenizer.py
    ├── BPETokenizer (classe)
    │   ├── train(corpus, vocab_size)
    │   ├── encode(text) → List[int]
    │   ├── decode(tokens) → str
    │   ├── save(path)
    │   └── load(path)
    └── utilitários
        ├── count_pairs()
        ├── merge_pairs()
        └── build_vocab()
```

### Integração com NanoGPT

```python
# Antes (char-level)
vocab_size = 57
tok_emb = model.wte[idx]  # idx são IDs de caracteres

# Depois (BPE)
vocab_size = 5000  # expansível
tok_emb = model.wte[idx]  # idx são IDs de subpalavras
```

**Impacto:** Aumentar `vocab_size` de 57 para 5000 aumenta os embeddings de `57×64=3648` para `5000×64=320000` parâmetros. **Solução:** manter `n_embd=64` e usar vocabulário menor (2000-3000 tokens) para ambiente limitado.

---

## 📋 Tasklist de Implementação

### Fase 9.A — Implementação do BPE (1-2 dias)

| # | Tarefa | Critério de Sucesso |
|---|--------|---------------------|
| A1 | Implementar `BPETokenizer.train()` | Treina em corpus Shakespeare (2039 tokens) |
| A2 | Implementar `encode()` e `decode()` | Round-trip perfeito: `decode(encode(text)) == text` |
| A3 | Testar em Shakespeare | Vocab size 500-1000, compressão >2x |
| A4 | Persistência (save/load) | JSON ou pickle com vocabulário + merges |
| A5 | Self-test | Contrato: vocab_size, merges_count, sample encodes |

### Fase 9.B — Integração com NanoGPT (1 dia)

| # | Tarefa | Critério de Sucesso |
|---|--------|---------------------|
| B1 | Ajustar `vocab_size` no `NanoGPTConfig` | Aceita vocab_size dinâmico |
| B2 | Retreinar com tokens BPE | Loss converge em <500 steps |
| B3 | Comparar com baseline char-level | Compressão >2x, loss similar ou melhor |
| B4 | Teste de geração | Texto gerado é coerente (validação visual) |

### Fase 9.C — Validação com Dados Reais (1 dia)

| # | Tarefa | Critério de Sucesso |
|---|--------|---------------------|
| C1 | Treinar BPE em Shakespeare completo | Vocab 500-1000 tokens |
| C2 | Treinar NanoGPT com BPE | 500-1000 steps |
| C3 | Gerar texto | Comparar qualidade vs char-level |
| C4 | Métricas | Entropia, vocab richness, diálogos |

### Fase 9.D — Integração com Grafo Léxico (opcional, 1 dia)

| # | Tarefa | Critério de Sucesso |
|---|--------|---------------------|
| D1 | Mapear tokens BPE para lemas do SQLite | Cobertura >80% |
| D2 | Usar grafo para validar geração | Reranking de hipóteses |
| D3 | Sistema híbrido final | BPE gera + grafo valida |

---

## 🎯 Hipóteses a Validar

### H1: BPE melhora compressão
- **Esperado:** 3-4x menos tokens por palavra
- **Métrica:** `len(encode(text)) / len(text)` < 0.33

### H2: BPE melhora qualidade de geração
- **Esperado:** Texto gerado mais coerente
- **Métrica:** Entropia 3.5-4.5 bits, diálogos >2 por amostra

### H3: BPE acelera convergência
- **Esperado:** Loss final menor em mesmo número de steps
- **Métrica:** Loss <2.5 em 500 steps (vs 3.2 do char-level)

### H4: BPE preservaFew-Shot Learning
- **Esperado:** Modelo ainda aprende com poucos dados
- **Métrica:** Loss <3.0 com 500 tokens de treino

---

## ⚠️ Riscos e Mitigações

### R1: Vocabulário muito grande estoura RAM
- **Mitigação:** Limitar vocab_size a 2000-3000 tokens
- **Fallback:** Se RAM estourar, reduzir para 1000

### R2: BPE não captura semântica de palavras raras
- **Mitigação:** Usar merges com frequência mínima
- **Fallback:** Palavras OOV caem para caracteres individuais

### R3: Treino do BPE é lento em corpus grande
- **Mitigação:** Usar `collections.Counter` eficiente
- **Fallback:** Amostragem do corpus (10k tokens)

### R4: Integração com pipeline existente quebra
- **Mitigação:** Manter `NanoGPTDataLoader` compatível
- **Fallback:** Dual-mode (char-level + BPE) via flag

---

## 📊 Métricas de Sucesso da Fase 9

| Métrica | Baseline (char) | Alvo (BPE) |
|---------|----------------|------------|
| Compressão | 1.0x | >2.5x |
| Loss final (500 steps) | 3.2 | <2.5 |
| Tempo/step | 416ms | <500ms |
| Entropia da geração | 3.8 bits | 3.5-4.5 bits |
| Diálogos/amostra | 0.8 | >1.5 |
| RAM peak | 55MB | <70MB |

---

## 🔗 Dependências

### Externas
- Nenhuma (stdlib Python apenas)

### Internas
- `NanoGPTConfig` — ajustar `vocab_size`
- `NanoGPTDataLoader` — integrar com BPE
- Pipeline estável (`test_nano_gpt_stable.py`) — base de comparação

---

## 📚 Referências

1. **Sennrich et al., 2015** — "Neural Machine Translation of Rare Words with Subword Units"
2. **GPT-2/3** — usam BPE com vocab 50k
3. **nanoGPT (Karpathy)** — char-level baseline
4. **HuggingFace tokenizers** — implementação de referência (Rust)

---

## 🚦 Critérios de Go/No-Go

### Go (prosseguir com BPE)
- ✅ Fase 9.A.1-A.5 passam
- ✅ Compressão >2x em Shakespeare
- ✅ Round-trip encode/decode perfeito

### No-Go (abortar BPE)
- ❌ Compressão <1.5x
- ❌ Round-trip falha em >1% dos casos
- ❌ RAM >100MB com vocab 2000

---

## 📝 Ordem de Execução Sugerida

```
[1] Implementar BPETokenizer básico (A1-A2)
    ↓
[2] Treinar em Shakespeare (A3)
    ↓
[3] Validar compressão e round-trip (A4-A5)
    ↓
[4] Integrar com NanoGPT (B1-B2)
    ↓
[5] Comparar com baseline char-level (B3-B4)
    ↓
[6] Se promissor, validar com dados reais (C1-C4)
    ↓
[7] Opcional: integrar com grafo léxico (D1-D3)
```

---

**Fim do Documento**
