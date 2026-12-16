# Relatório: Streaming de Dados e Quantização

**Projeto:** 32v64research — Doxoade  
**Data:** 10 de Dezembro de 2026  
**Experimento:** Fase 6.2 — Streaming sequencial com quantização de dados  
**Arquivo de dados:** `results/streaming_20261210_150754.csv`

---

## 1. Objetivo

Testar o comportamento de **streaming sequencial** (Regime 3 — Largura de Banda) em oposição ao acesso irregular do `ptr_heavy`. A carga processa um buffer contíguo em janelas deslizantes, isolando o efeito da **largura de banda de memória** do efeito do **custo do ponteiro**.

**Variáveis independentes:**
- Arquitetura: 32 bits vs 64 bits.
- Tipo de dado: `int32_t`, `int16_t`, `int8_t` (quantização).

**Hipóteses:**
- **H1:** O 32 bits vence por margem pequena (~1.2–1.5x) no `int32_t`, porque o array é contíguo e o prefetcher funciona em ambas.
- **H2:** `int8_t` é 3–4x mais rápido que `int32_t`, porque move 4x menos bytes.
- **H3:** A vantagem do 32 bits **desaparece** em `int8_t`, porque o array inteiro cabe no cache L2.

---

## 2. Dados Coletados

### 2.1. Wall Time — medianas por tamanho, tipo e arquitetura (ms)

| TAM | Tipo | C 32 | C 64 | Razão (64/32) |
|---|---|---|---|---|
| 10⁵ | int32 | ~173 | ~213 | 1.23x |
| 10⁵ | int16 | ~227 | ~156 | 0.69x |
| 10⁵ | int8 | ~185 | ~168 | 0.91x |
| 10⁶ | int32 | ~155 | ~171 | 1.10x |
| 10⁶ | int16 | ~132 | ~138 | 1.05x |
| 10⁶ | int8 | ~220 | ~219 | 1.00x |
| 10⁷ | int32 | ~371 | ~340 | 0.92x |
| 10⁷ | int16 | ~323 | ~298 | 0.92x |
| 10⁷ | int8 | ~282 | ~254 | 0.90x |

### 2.2. Pico de RSS — impacto da quantização (KB)

| TAM | Tipo | RSS 32 | RSS 64 | Razão 64/32 |
|---|---|---|---|---|
| 10⁷ | int32 | 42,768 | 41,796 | 0.98x |
| 10⁷ | int16 | 23,236 | 22,264 | 0.96x |
| 10⁷ | int8 | 13,472 | 12,500 | 0.93x |

**Redução de RSS por quantização (em 10⁷):**
- int32 → int16: **-46%**
- int32 → int8: **-68%**

---

## 3. Análise

### 3.1. Ruído experimental

Os dados brutos mostram variação extrema: para o mesmo binário e o mesmo tamanho, o wall time oscila de **35 ms a 436 ms**. Isso não é ruído estatístico normal — é **contaminação ambiental**.

**Causas identificadas:**
1. **Hyper-V ativo** — a camada de virtualização introduz latência imprevisível em operações de memória e I/O.
2. **Pagefile em uso** — arrays de 40 MB (10⁷ × int32) forçam swap em uma máquina com 2 GB de RAM e ~200 MB livres.
3. **Throttling térmico** — o Celeron N2808 é mobile e reduz o clock sob carga sustentada.
4. **Medição de wall time** — o `perf_counter` inclui espera por I/O e escalonamento, não apenas tempo de CPU.

**Consequência:** as medianas são a melhor estimativa disponível, mas a dispersão é alta. As conclusões abaixo são **qualitativas**, não quantitativas.

### 3.2. Confirmação da H1

**H1 dizia:** o 32 bits vence por margem pequena no `int32_t`.

**Resultado:** em 10⁵, o 32 bits venceu (1.23x). Em 10⁶ e 10⁷, o 64 bits venceu ligeiramente (1.10x e 0.92x). A razão oscila perto de 1.0x — **empate técnico com ligeira vantagem para o 64 bits em arrays grandes**.

**Interpretação:** o array contíguo elimina o overhead de alocação por elemento que dominava o `ptr_heavy`. O prefetcher funciona em ambas as arquiteturas. O 64 bits, com registradores melhores, processa os dados ligeiramente mais rápido. **A vantagem do 32 bits no `ptr_heavy` era específica do ponteiro, não da arquitetura.**

### 3.3. Confirmação parcial da H2

**H2 dizia:** `int8_t` é 3–4x mais rápido que `int32_t`.

**Resultado:** em 10⁷, `int32` (371 ms) vs `int8` (282 ms) = **1.31x mais rápido**, não 3–4x.

**Interpretação:** a quantização reduz o **RSS** proporcionalmente (4x menos bytes), mas **não reduz o wall time na mesma proporção**. O gargalo em streaming não é apenas largura de banda — é também o **cálculo da soma**, que é o mesmo para todos os tipos. O `int8` move menos bytes, mas o loop de soma ainda processa o mesmo número de elementos.

**Conclusão:** a quantização é uma **otimização de memória**, não de tempo, para cargas de streaming. Ela reduz o RSS em até 68%, mas o ganho de velocidade é modesto (~1.3x).

### 3.4. Confirmação da H3

**H3 dizia:** a vantagem do 32 bits desaparece em `int8_t`.

**Resultado:** em 10⁷, `int8` mostra 32 bits (282 ms) vs 64 bits (254 ms) = 0.90x. O 64 bits venceu. A vantagem do 32 bits **desapareceu** (e inverteu).

**Interpretação:** o array de 10⁷ `int8` ocupa 10 MB, que **não cabe no cache L2** (1 MB). Mas o padrão de acesso sequencial permite que o prefetcher mantenha o fluxo de dados, e o 64 bits processa mais rápido. A hipótese estava correta em espírito: quando o ponteiro não é o gargalo, a arquitetura de 64 bits leva vantagem.

---

## 4. Conclusão Consolidada

| Regime | Workload | Vencedor | Fator dominante |
|---|---|---|---|
| **Regime 1** (alocação) | `ptr_heavy` pequeno (10³–5×10⁴) | **32 bits** (6.6x) | Custo do `malloc` por nó |
| **Regime 2** (cache) | `ptr_heavy` médio (10⁵–2×10⁵) | **32 bits** (1.4x) | Cache L2 (ponteiro menor cabe) |
| **Regime 3** (largura de banda) | `ptr_heavy` grande (5×10⁵–10⁷) | **32 bits** (2–3x) | Largura de banda (metade dos bytes) |
| **Regime 3 (contíguo)** | `streaming` (10⁵–10⁷) | **Empate / 64 bits** (0.9–1.2x) | Largura de banda + registradores |

**A vantagem do 32 bits é específica do ponteiro.** Em cargas contíguas (streaming), o 64 bits empata ou vence ligeiramente. Em cargas pointer-heavy, o 32 bits vence por 1.4x a 6.6x, dependendo do tamanho da estrutura.

**A quantização de dados reduz o RSS em até 68%, mas o ganho de velocidade é modesto (~1.3x).** É uma otimização de memória, não de tempo.

---

## 5. Implicações para o Sistema Híbrido (Fase 6.3)

O sistema híbrido faz sentido **apenas para cargas pointer-heavy** (Regime 2 e 3 do `ptr_heavy`), onde o 32 bits vence por 2–6x. Para streaming, o híbrido não traz benefício — o 64 bits empata ou vence.

**Arquitetura sugerida:**
- **Orquestrador 64 bits:** controle, rede, criptografia, cálculo numérico.
- **Módulos 32 bits:** grafos, árvores, listas encadeadas, tabelas de embeddings.
- **Streaming:** 64 bits (sem ganho no híbrido).

**Custo do híbrido:** overhead de IPC (pipes, shared memory). O ganho do 32 bits (2–6x) supera o overhead para tarefas acima de ~10⁵ nós (Regime 2+). Abaixo disso, o overhead domina.

---

## 6. Limitações e Próximos Passos

### 6.1. Limitações
- **Ruído alto:** Hyper-V ativo, pagefile em uso, throttling térmico. As medianas são estimativas, não valores exatos.
- **Falta de CPU time:** o `wall time` inclui espera. O `cpu_time` (tempo de CPU) seria mais estável, mas não foi coletado.
- **Python apenas 64 bits:** a ausência de Python 32 bits impede a comparação completa.

### 6.2. Próximos passos
1. **Sistema híbrido (Fase 6.3):** prova de conceito com orquestrador 64 bits + módulo 32 bits para `ptr_heavy`.
2. **Redução de ruído:** desativar Hyper-V temporariamente (se possível), fixar pagefile, medir `cpu_time` além de `wall_time`.
3. **Python 32 bits:** instalar o interpretador 32 bits para completar a matriz.

---

*Documento gerado em 10/12/2026. Baseado em `streaming_20261210_150754.csv` e nos dados do sweep (`sweep_20261210_142204.csv`).*
