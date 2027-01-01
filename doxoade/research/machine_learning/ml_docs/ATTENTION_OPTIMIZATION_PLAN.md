# Plano de Otimizacao do Attention

**Data:** 2027-01-01  
**Status:** Profiling completo, plano definido

---

## 📊 Situacao Atual (apos otimizar GELU)

Com GELU SIGMOID_FAST ja integrado, o novo cenario e:

| Componente | Tempo (ms) | % do Total |
|------------|-----------|-----------|
| **Attention** | **40.80** | **75.5%** |
| GELU (fast) | 5.14 | 9.5% |
| Linear | 5.46 | 10.1% |
| LayerNorm | 2.63 | 4.9% |
| **TOTAL** | **54.03** | **100%** |

**Conclusao:** Attention e agora **75% do tempo total**. Qualquer otimizacao aqui tem impacto massivo.

---

## 🔍 Analise do Attention (40.80ms)

### Forward (20.72ms):
- 3 matmuls (Q, K, V projections)
- 2 matmuls (attention scores, output)
- Softmax causal (exp, max, sum)
- Transposes e reshapes (4 operacoes)

### Backward (20.09ms):
- 5 matmuls transpostos
- Softmax backward
- Transposes e reshapes (6 operacoes)

### Gargalos Identificados:
1. **Transposes/Reshapes**: 10 operacoes no total (forward + backward)
2. **Softmax**: exp, max, sum em tensores 4D
3. **Alocacoes**: novos arrays a cada passo
4. **Matmuls pequenos**: head_dim=16, batch pequeno

---

## 🎯 Plano de Otimizacao (3 Fases)

### Fase 1: Memory Pool no Attention (BAIXO ESFORCO)
**Objetivo:** Eliminar alocacoes repetidas de q, k, v, scores, att  
**Speedup esperado:** 1.3-1.5x  
**Tempo estimado:** 1-2 horas

### Fase 2: Reduzir Transposes (MEDIO ESFORCO)
**Objetivo:** Manter layout (B, n_head, T, head_dim) do inicio ao fim  
**Speedup esperado:** 1.2-1.5x  
**Tempo estimado:** 3-4 horas

### Fase 3: Softmax em C com SIMD (ALTO ESFORCO)
**Objetivo:** Delegar operacoes transcendentais para C  
**Speedup esperado:** 2-3x  
**Tempo estimado:** 1-2 dias

---

## 📈 Roadmap de Impacto

| Fase | Speedup | Tempo Novo | Esforco |
|------|---------|-----------|---------|
| Baseline (atual) | 1.0x | 40.80ms | - |
| Fase 1 (Memory Pool) | 1.4x | 29.14ms | 1-2h |
| Fase 2 (Reduzir Transposes) | 1.7x | 24.00ms | 3-4h |
| Fase 3 (Softmax em C) | 2.5x | 16.32ms | 1-2 dias |

**Speedup total esperado no Attention:** 2.5x  
**Impacto no treino completo:** 54.03ms → 29.55ms = **1.83x mais rapido**

---

## 🚀 Proximo Passo Imediato

Implementar **Fase 1: Memory Pool no Attention** e medir o speedup real.

Se o speedup for significativo (>1.3x), partir para Fase 2.  
Se nao, partir direto para Fase 3 (Softmax em C).

---

**Fim do Documento**
