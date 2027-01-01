# Softmax Otimizado em C

Implementação de softmax causal otimizado em C para acelerar o NanoGPT.

## Compilação

```bash
python build.py
```

Ou manualmente:

**Linux/Mac:**
```bash
gcc -shared -fPIC -O3 -o libsoftmax.so softmax.c -lm
```

**Windows (GCC):**
```bash
gcc -shared -O3 -o softmax.dll softmax.c -lm
```

**Windows (MSVC):**
```bash
cl /O2 /LD /Fesoftmax.dll softmax.c
```

## Uso

```python
from doxoade.research.machine_learning.ml_core.from_scratch.c_softmax.softmax_wrapper import (
    softmax_causal_forward,
    softmax_causal_backward
)

# Forward
output = softmax_causal_forward(scores, mask)

# Backward
grad_scores = softmax_causal_backward(grad_output, output)
```

## Performance Esperada

- Speedup de 2-5x em relação ao NumPy
- Depende do tamanho do batch e sequência
- Mais efetivo em sequências longas (T > 64)

## Fallback

Se a biblioteca C não estiver disponível, o wrapper usa automaticamente a implementação NumPy.
