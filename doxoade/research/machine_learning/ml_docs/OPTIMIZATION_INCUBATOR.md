# Incubadora de Otimizações

**Data:** 2027-01-01  
**Status:** Ideias em incubação para futuro desenvolvimento

---

## 🎯 Filosofia

Em ambiente limitado (edge computing, N2808), otimizações são críticas. Mas nem toda otimização está madura o suficiente para produção. A solução é **incubar** ideias em paralelo, mantendo a versão estável para uso imediato.

### Princípios
1. **Versão estável** = produção (416ms, sem bugs)
2. **Versões experimentais** = incubação (testes isolados, sem integrar)
3. **Promoção** = quando experimento provar ganho >10% sem bugs
4. **Rejeição** = quando experimento não trouxer ganho real após múltiplas tentativas

---

## 🧪 Experimentos em Incubação

### 1. Softmax C (Status: Em Pausa)

**Objetivo:** Acelerar softmax causal com C puro  
**Benchmark isolado:** 1.68-2.38x mais rápido  
**Problema encontrado:** Overhead de ctypes (0.33ms/chamada) + NaN nos gradientes  
**Próxima tentativa:** pybind11 (menos overhead) ou Cython

**Arquivos:**
- `doxoade/research/machine_learning/ml_core/from_scratch/c_softmax/softmax.c`
- `doxoade/research/machine_learning/ml_core/from_scratch/c_softmax/softmax_wrapper.py`
- `doxoade/research/machine_learning/ml_experiments/test_softmax_c.py`

**Lições aprendidas:**
- ctypes tem overhead significativo para chamadas frequentes
- Memory Pool compartilhado não funciona com múltiplos blocks
- Sempre medir no contexto real, não isolado

**Próximos passos:**
- [ ] Testar pybind11 (menos overhead que ctypes)
- [ ] Implementar em Cython (compilação direta)
- [ ] Otimizar código C (SIMD, vectorization)

---

### 2. Flash Attention (Status: Não Iniciado)

**Objetivo:** Reduzir memória O(T²) para O(T) + acelerar  
**Referência:** Dao et al., 2022  
**Ganho esperado:** 2-4x speedup + redução de memória

**Próximos passos:**
- [ ] Estudar algoritmo Flash Attention
- [ ] Implementar versão simplificada em NumPy
- [ ] Benchmark vs atenção padrão
- [ ] Se promissor, implementar em C

---

### 3. LayerNorm Otimizado (Status: Não Iniciado)

**Objetivo:** Fusão de operações para reduzir overhead  
**Ganho esperado:** 1.5-2x speedup

**Próximos passos:**
- [ ] Identificar operações que podem ser fundidas
- [ ] Implementar versão fundida em NumPy
- [ ] Benchmark vs LayerNorm padrão
- [ ] Se promissor, implementar em C

---

### 4. Gradient Accumulation (Status: Não Iniciado)

**Objetivo:** Simular batch maior sem aumentar RAM  
**Ganho esperado:** Melhor convergência, mesmo tempo

**Próximos passos:**
- [ ] Implementar acumulação de gradientes
- [ ] Testar com diferentes accumulation steps
- [ ] Validar convergência vs batch size real

---

### 5. Mixed Precision (Status: Não Iniciado)

**Objetivo:** Usar float16/bfloat16 para acelerar  
**Ganho esperado:** 1.5-2x speedup + redução de memória

**Próximos passos:**
- [ ] Testar float16 em NumPy (se suportado)
- [ ] Identificar operações que precisam float32
- [ ] Implementar mixed precision training
- [ ] Validar estabilidade numérica

---

## 📊 Critérios de Promoção

Um experimento é **promovido** para produção quando:
1. ✅ Ganho >10% no pipeline completo
2. ✅ Sem NaN/Inf em 100+ steps
3. ✅ Hit rate do Memory Pool >95%
4. ✅ RAM não aumenta >20%
5. ✅ Código é mantível e documentado

Um experimento é **rejeitado** quando:
1. ❌ Ganho <5% após 3 tentativas
2. ❌ Introduz bugs recorrentes
3. ❌ Complexidade > ganho
4. ❌ Não é mantível

---

## 🔄 Ciclo de Vida

```
Ideia → Experimento Isolado → Benchmark → Integração Parcial → Teste Completo → Promoção/Rejeição
```

### Exemplo: Softmax C
```
1. Ideia: "Softmax em C pode ser mais rápido"
2. Experimento isolado: ✅ 1.68-2.38x mais rápido
3. Benchmark: ✅ Confirmado
4. Integração parcial: ❌ NaN nos gradientes
5. Tentativa 2 (buffers separados): ❌ Performance pior
6. Status: Em pausa (aguardando pybind11 ou Cython)
```

---

## 📝 Como Adicionar Novo Experimento

1. Criar branch ou pasta experimental
2. Implementar em isolamento (sem afetar versão estável)
3. Benchmark isolado vs baseline
4. Se promissor, integrar parcialmente
5. Teste completo (100+ steps)
6. Documentar resultados
7. Decidir: promover, pausar ou rejeitar

---

## 🎯 Próximos Passos (Decisão do Usuário)

O usuário sugeriu duas direções:

### Opção A: Aprendizado Mais Eficiente
- Few-shot learning (aprender com menos amostras)
- Data augmentation (aumentar dataset sinteticamente)
- Transfer learning (usar pesos pré-treinados)
- Meta-learning (aprender a aprender)

### Opção B: Testar Ideias do Brainstorming
- Tokenização BPE (subword-level)
- Composição dinâmica (agrupar padrões)
- Alfabetos alternativos (hex, base64)
- Tokenização inteligente (estilo Gemini)

**Decisão:** Aguardando input do usuário sobre qual direção seguir.

---

**Fim do Documento**
