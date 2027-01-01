# Lições Aprendidas: STRAP (Streaming, Assíncrono, Pitstop)

**Data:** 2026-12-29  
**Autor:** Dionísio (Lab ML) + Hefesto (Metalcraft)  
**Status:** Consolidado (investigação em andamento)

---

## 1. Objetivo Original

Criar uma arquitetura Producer/Consumer com Ring Buffer SPSC para:
- Eliminar overhead do wrapper Python-C no GRU backward
- Permitir pipeline contínuo (forward em Python, backward em C)
- Espelhar padrões de Pipeline Parallelism de LLMs (GPipe, PipeDream)

---

## 2. O Que Funcionou

### 2.1. Threading Básico (Windows)
- ✅ `_beginthreadex` funciona corretamente
- ✅ `atomic_load`/`atomic_store` com `InterlockedCompareExchange` funciona
- ✅ Ring buffer SPSC com `head`/`tail` voláteis funciona
- ✅ Sincronização producer/consumer via `consumer_ready` funciona

### 2.2. Padrão Arquitetural
- ✅ Producer/Consumer com backpressure funciona
- ✅ Ring buffer com 16 slots é suficiente para micro-batching
- ✅ Logs assíncronos via buffer circular funcionam

---

## 3. O Que NÃO Funcionou (e Por Quê)

### 3.1. Workspace Inline na Struct (Stack Overflow)

**Problema:**
```c
typedef struct {
    float grad_z[STRAP_MAX_BATCH * STRAP_MAX_HIDDEN];  // 64 * 256 = 16KB
    float dW_z[(STRAP_MAX_INPUT + STRAP_MAX_HIDDEN) * STRAP_MAX_HIDDEN];  // 768 * 256 = 192KB
    // ... total ~500KB inline na struct
} GRUWorkspace;
```

**Causa:** Struct global de ~500KB causa stack overflow em algumas configurações.

**Solução:** Workspace alocado via `malloc` (não inline).

**Lição:** 
> "Em C, structs globais muito grandes (>100KB) podem causar stack overflow. Use `malloc` para buffers grandes."

---

### 3.2. `calloc`/`free` Dentro do Consumer Thread

**Problema:**
```c
static void consumer_backward(GRUTask* task) {
    float* dW_z_local = calloc(concat_dim * H, sizeof(float));  // ← CRASH!
    // ...
    free(dW_z_local);
}
```

**Causa:** `calloc`/`free` dentro de thread consumer conflita com o alocador de memória quando há múltiplas threads.

**Solução:** Workspace pré-alocado + `memset` (zero-initialization sem alocação).

**Lição:**
> "Evite `malloc`/`free` dentro de threads de processamento. Pré-aloque buffers e reutilize com `memset`."

---

### 3.3. Bug Matemático com Dimensões Grandes

**Problema:**
```
dW_z[0] = 253536619230852128545783861477376.000000  ← Valor absurdo
```

**Causa:** Inicialização incompleta do workspace com dimensões grandes (B=8, I=32, H=64).

**Validação Cruzada:**
- ✅ Python puro = `gru_backward_optimized.dll` (valores corretos: `dW_z[0]=0.000500`)
- ❌ STRAP C = valores absurdos

**Conclusão:** Bug estava especificamente no código C do STRAP, não na matemática geral.

**Lição:**
> "Sempre valide numericamente com dados de referência. Bugs de inicialização só aparecem com dimensões grandes."

---

### 3.4. Access Violation na Delegação via Function Pointer (v3)

**Problema:**
```
TAG_MOTIVO: CRITICAL_HARDWARE_EXCEPTION
TAG_MOTIVO_HEX: 0xc0000005 (Access Violation)
TAG_FRAME: 0 | consumer_thread | gru_strap_v3.c:131
```

**Causa Provável:** Problema de ABI (Application Binary Interface) entre DLLs.

- `GRUDims` é uma struct com 3 ints (12 bytes)
- No Windows x64, structs pequenas são passadas por valor em registradores
- A assinatura da função pode estar sendo interpretada diferentemente entre o chamador (STRAP v3) e o chamado (gru_backward_optimized.dll)
- Isso causa corrupção de stack → Access Violation

**Solução Proposta:** Usar Python threading + ctypes (elimina problema de ABI entre DLLs).

**Lição:**
> "Evite function pointers entre DLLs com structs como parâmetros. Use wrappers com tipos primitivos ou delegue para linguagens de mais alto nível (Python + ctypes)."

---

## 4. Padrões Reutilizáveis para Edge Computing

### 4.1. Producer/Consumer com Backpressure
```python
# Python: queue.Queue com maxsize (backpressure automático)
from queue import Queue
task_queue = Queue(maxsize=16)

# Producer
task_queue.put(task)  # Bloqueia se queue cheia

# Consumer
task = task_queue.get()  # Bloqueia se queue vazia
```

**Aplicação em Transformers:**
- Micro-batch scheduling (GPipe, PipeDream)
- KV Cache streaming
- Pipeline Parallelism

### 4.2. Workspace Pré-alocado
```c
// ❌ ERRADO: calloc/free dentro do loop
float* buffer = calloc(size, sizeof(float));
// ...
free(buffer);

// ✅ CORRETO: workspace pré-alocado + memset
static float workspace[MAX_SIZE];
memset(workspace, 0, size * sizeof(float));
```

**Aplicação em Transformers:**
- KV Cache arena (pré-alocar blocos)
- Activation memory (reutilizar buffers)
- Gradient accumulation (workspace fixo)

### 4.3. Validação Numérica Cruzada
```python
# Sempre comparar com referência validada
python_result = backward_numpy(...)
c_result = backward_c(...)
assert np.allclose(python_result, c_result, atol=1e-6)
```

**Aplicação em Transformers:**
- Validar attention scores
- Validar KV Cache
- Validar gradientes de múltiplas camadas

---

## 5. Próximos Passos

### 5.1. STRAP em Python Puro (Estratégia Atual)
- Usar `threading.Thread` (Python) para consumer
- Usar `queue.Queue` (Python) para ring buffer (thread-safe nativo)
- Usar `ctypes` para chamar `gru_backward_optimized.dll`
- **Vantagem:** Elimina problema de ABI entre DLLs

### 5.2. Benchmark Comparativo
- NumPy puro vs C otimizado vs STRAP Python
- Medir throughput, latência, RAM
- Validar equivalência numérica (< 1e-6)

### 5.3. Integração com Treino
- Substituir `gru_c_optimized.py` por `gru_strap_python.py`
- Medir speedup real no treino completo
- Validar estabilidade em 1000+ batches

---

## 6. Conclusão

O STRAP em C puro apresentou múltiplos bugs críticos:
1. Stack overflow (workspace inline)
2. Conflito de alocador (calloc/free em thread)
3. Bug matemático (inicialização incompleta)
4. Access Violation (ABI entre DLLs)

**Mudança de estratégia:** STRAP em Python puro (threading + queue + ctypes) é pragmaticamente mais seguro e mantém o mesmo padrão arquitetural.

**Filosofia Doxoade:**
> "Desistir não é opção. Mudar de estratégia é engenharia. Em produção, problemas de threading vão acontecer - precisamos saber diagnosticar e resolver."

---

**Fim do Documento**
