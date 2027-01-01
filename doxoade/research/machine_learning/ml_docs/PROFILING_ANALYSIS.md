# Análise de Profiling do NanoGPT em NumPy

**Data:** 2027-01-01  
**Status:** Análise completa, otimizações priorizadas

---

## 📊 Resultados do Profiling

**Configuração testada:**
- n_layer=4, n_head=4, n_embd=64
- batch_size=4, block_size=64
- 20 passos de treino (forward + backward + optimizer)
- **Tempo total: 16.43 segundos**

---

## 🎯 Top 5 Gargalos por Tempo Cumulativo

| Rank | Função | Tempo (s) | % Total | Categoria |
|------|--------|-----------|---------|-----------|
| 1 | **mlp_forward** | 5.405 | 32.9% | Forward |
| 2 | **attention_forward** | 3.127 | 19.0% | Forward |
| 3 | **mlp_backward** | 2.757 | 16.8% | Backward |
| 4 | **attention_backward** | 2.331 | 14.2% | Backward |
| 5 | **linear_backward** | 2.145 | 13.1% | Backward |

**Total forward+backward:** ~15.7s (95.5% do tempo total)  
**Optimizer (AdamW):** 0.85s (5.2%)  
**LayerNorm:** 0.37s (2.3%)

---

## 🔍 Análise Detalhada

### 1. MLP Forward (5.4s - 32.9%)

**O que faz:**
- Linear expansion (n_embd → 4*n_embd)
- GELU activation (função transcendentais: tanh, x³, etc.)
- Linear projection (4*n_embd → n_embd)

**Por que é lento:**
- **GELU é caro:** `0.5 * x * (1 + tanh(sqrt(2/π) * (x + 0.044715 * x³)))`
- Funções transcendentais (tanh, sqrt, pow) são computacionalmente intensivas
- Chamado 80 vezes (4 layers × 20 steps)

**Soluções propostas:**
1. **Aproximação mais rápida do GELU:**
   ```python
   # Versão atual (lenta)
   gelu(x) = 0.5 * x * (1 + tanh(sqrt(2/π) * (x + 0.044715 * x³)))
   
   # Aproximação rápida (SiLU/Swish)
   gelu_approx(x) = x * sigmoid(x)  # 3-5x mais rápido
   ```

2. **Delegação para C:**
   - Implementar GELU em C puro com SIMD (SSE/AVX)
   - Speedup esperado: 5-10x

3. **Vetorização melhorada:**
   - Usar `np.where` para evitar branches
   - Pré-calcular constantes

---

### 2. Attention Forward (3.1s - 19.0%)

**O que faz:**
- Projeção Q, K, V (3 matmuls)
- Multi-head reshape e transpose
- Attention scores (Q @ K^T / sqrt(d_k))
- Softmax causal
- Attention output (att @ V)
- Re-assembly dos heads
- Projeção de saída

**Por que é lento:**
- **Matmul é caro:** 3 projeções + 2 matmuls de atenção
- **Softmax causal:** exp, max, sum (funções transcendentais)
- **Transpose/reshape:** cópias de memória
- Chamado 80 vezes (4 layers × 20 steps)

**Soluções propostas:**
1. **Softmax otimizado em C:**
   - Implementar softmax causal com SIMD
   - Speedup esperado: 3-5x

2. **Evitar transposes desnecessários:**
   - Reorganizar layout de memória
   - Usar views em vez de cópias

3. **Flash Attention (futura otimização):**
   - Algoritmo que reduz uso de memória
   - Speedup esperado: 2-4x em sequências longas

---

### 3. MLP Backward (2.8s - 16.8%)

**O que faz:**
- Backward do linear projection
- Backward do GELU (derivada complexa)
- Backward do linear expansion

**Por que é lento:**
- **GELU backward é ainda mais caro:** derivada envolve tanh, sech², etc.
- Matmul transpostos
- Chamado 80 vezes

**Soluções propostas:**
1. **GELU backward aproximado:**
   - Usar derivada da aproximação SiLU
   - Speedup esperado: 3-5x

2. **Delegação para C:**
   - Mesmo speedup do forward (5-10x)

---

### 4. Attention Backward (2.3s - 14.2%)

**O que faz:**
- Backward da projeção de saída
- Backward do re-assembly
- Backward de att @ V
- Backward do softmax causal
- Backward de Q @ K^T
- Backward do reshape/transpose
- Backward das projeções Q, K, V

**Por que é lento:**
- Muitos matmuls transpostos
- Softmax backward (derivada complexa)
- Chamado 80 vezes

**Soluções propostas:**
1. **Softmax backward em C:**
   - Speedup esperado: 3-5x

2. **Reutilização de buffers:**
   - Evitar alocação de memória a cada passo
   - Memory pool para tensores intermediários

---

### 5. Linear Backward (2.1s - 13.1%)

**O que faz:**
- Backward de matmul (grad_W = x.T @ grad_y)
- Backward de bias (grad_b = sum(grad_y))
- Backward de input (grad_x = grad_y @ W.T)

**Por que é lento:**
- Matmul transpostos
- Chamado 160 vezes (2 lineares por MLP × 4 layers × 20 steps)

**Soluções propostas:**
1. **Delegação para BLAS:**
   - NumPy já usa BLAS, mas pode não ser otimizado
   - Verificar se OpenBLAS/MKL está instalado

2. **Fusão de operações:**
   - Combinar múltiplos lineares em um único matmul
   - Reduzir overhead de chamadas

---

## 🚀 Plano de Otimização Priorizado

### Prioridade 1: GELU (Impacto: 32.9% do tempo)

**Ação:** Implementar aproximação SiLU e delegação para C

```python
# Versão 1: Aproximação SiLU (3-5x mais rápido)
def gelu_approx(x):
    return x * (1.0 / (1.0 + np.exp(-x)))

# Versão 2: Delegação para C (5-10x mais rápido)
# Implementar em C com SIMD
```

**Speedup esperado:** 3-10x  
**Tempo economizado:** 4-5s por 20 steps

---

### Prioridade 2: Softmax Causal (Impacto: ~10% do tempo)

**Ação:** Implementar em C com SIMD

```c
// softmax_causal.c
void softmax_causal(float* scores, float* mask, float* output, 
                    int B, int T, int V) {
    // Implementação com SIMD (SSE/AVX)
    // Speedup esperado: 3-5x
}
```

**Speedup esperado:** 3-5x  
**Tempo economizado:** 0.5-1s por 20 steps

---

### Prioridade 3: Memory Pool (Impacto: ~5% do tempo)

**Ação:** Reutilizar buffers de memória

```python
class MemoryPool:
    def __init__(self):
        self.buffers = {}
    
    def get_buffer(self, shape, dtype):
        key = (shape, dtype)
        if key not in self.buffers:
            self.buffers[key] = np.empty(shape, dtype=dtype)
        return self.buffers[key]
```

**Speedup esperado:** 1.5-2x  
**Tempo economizado:** 0.5-1s por 20 steps

---

### Prioridade 4: BLAS Otimizado (Impacto: ~5% do tempo)

**Ação:** Verificar e configurar BLAS

```bash
# Verificar se NumPy está usando OpenBLAS/MKL
python -c "import numpy; numpy.show_config()"
```

**Speedup esperado:** 1.2-1.5x  
**Tempo economizado:** 0.3-0.5s por 20 steps

---

## 📈 Speedup Total Esperado

| Otimização | Speedup | Tempo Economizado |
|------------|---------|-------------------|
| GELU aproximado | 3-5x | 4-5s |
| Softmax em C | 3-5x | 0.5-1s |
| Memory Pool | 1.5-2x | 0.5-1s |
| BLAS otimizado | 1.2-1.5x | 0.3-0.5s |
| **Total** | **2-3x** | **5-7s** |

**Tempo atual:** 16.4s por 20 steps  
**Tempo esperado:** 5-8s por 20 steps  
**Speedup total:** 2-3x

---

## 🎯 Próximos Passos

1. **Implementar GELU aproximado (SiLU)**
   - Testar impacto na qualidade do modelo
   - Medir speedup real

2. **Implementar Softmax em C**
   - Usar ctypes ou cffi
   - Integrar com pipeline existente

3. **Implementar Memory Pool**
   - Identificar buffers reutilizáveis
   - Medir redução de alocações

4. **Re-profile após otimizações**
   - Validar speedup
   - Identificar novos gargalos

---

## 💡 Conclusão

O profiling revelou que **95% do tempo está em forward+backward**, com MLP e Attention sendo os maiores gargalos. As otimizações propostas (GELU aproximado, Softmax em C, Memory Pool) podem reduzir o tempo total em **2-3x**, tornando o treino em NumPy puro viável para datasets maiores.

**Prioridade máxima:** Implementar GELU aproximado (SiLU) - impacto de 32.9% no tempo total.

---

**Fim do Documento**
