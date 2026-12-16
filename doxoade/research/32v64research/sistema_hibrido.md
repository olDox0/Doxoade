# Relatório Final: Arquitetura Híbrida Orientada a Contexto
**Projeto:** 32v64research — Doxoade  
**Data:** 10 de Dezembro de 2026  
**Autor:** olDox222  
**Ambiente:** Intel Celeron N2808 (2C/2T, 1.58 GHz), 2 GB RAM, Windows 10 x64, Hyper-V Ativo.

---

## 1. Resumo Executivo

Esta pesquisa investigou se a arquitetura de 32 bits pode ser usada como **módulo de aceleração** em sistemas predominantemente de 64 bits. A hipótese inicial — "32 bits é mais rápido porque é mais leve" — foi refinada e contextualizada através de três experimentos controlados:

1. **Sweep de Tamanho (`ptr_heavy`):** A vantagem do 32 bits varia de **1.4x a 6.6x**, dependendo do tamanho da estrutura de dados.
2. **Streaming Sequencial (`streaming`):** Em cargas contíguas, o **64 bits empata ou vence ligeiramente**. A vantagem do 32 bits é **específica do ponteiro**, não da arquitetura.
3. **Sistema Híbrido (`hybrid_orchestrator`):** O ganho do worker de 32 bits (**1.58x em 10⁷ nós**) **supera o custo de IPC** (comunicação entre processos). O híbrido é **viável e benéfico**.

**Conclusão central:** A arquitetura híbrida orientada a contexto é uma estratégia válida. O 64 bits deve ser o núcleo (controle, processamento contíguo, criptografia), e o 32 bits deve ser usado como **módulo de aceleração** para tarefas *pointer-heavy* (grafos, árvores, tabelas de embeddings).

---

## 2. Fundamentação Teórica

### 2.1. A Parede de Memória (*Memory Wall*)

A *memory wall* descreve a disparidade crescente entre a velocidade da CPU e a latência da memória. Quando a carga de trabalho depende de acessos irregulares (como percorrer uma lista encadeada), o desempenho é ditado pela eficiência com que os dados chegam à CPU, não pela capacidade de processamento bruto.

**O mecanismo no contexto 32 vs 64 bits:**
- Em 64 bits, cada ponteiro ocupa 8 bytes. Em 32 bits, 4 bytes.
- Para o mesmo número de nós, a versão de 64 bits ocupa **o dobro de memória** para armazenar a estrutura de encadeamento.
- Consequentemente, menos nós cabem no cache L1/L2. A CPU fica esperando a memória principal.

### 2.2. Os Três Regimes de Desempenho

Os dados do sweep revelaram que a razão 64/32 **não é monótona**. Ela forma uma curva em "U" com três regimes distintos:

| Regime | Faixa (nós) | Fator dominante | Vantagem do 32 bits |
| :--- | :--- | :--- | :--- |
| **1. Alocação** | 10³ – 5×10⁴ | `malloc`/`free` | **6.6x** (blocos menores) |
| **2. Cache** | 10⁵ – 2×10⁵ | Cache L2 (1 MB) | **1.4x** (lista cabe no cache) |
| **3. Largura de Banda** | 5×10⁵ – 10⁷ | Largura de banda da RAM | **2–3x** (metade dos bytes) |

**Insight:** A teoria da *memory wall* é absoluta, mas se manifesta de três formas diferentes dependendo do tamanho da estrutura.

---

## 3. Experimentos

### 3.1. Experimento 1 — Sweep de Tamanho (`ptr_heavy`)

**Objetivo:** Encontrar o ponto de cruzamento onde o 32 bits deixa de ser mais rápido.

**Metodologia:** Varrer tamanhos de 10³ a 10⁷ nós, medir wall time e RSS em 32 e 64 bits.

**Resultados (medianas):**

| M_NOS | C 32 (ms) | C 64 (ms) | Razão (64/32) | RSS 32 (KB) | RSS 64 (KB) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 10³ | 29.86 | 198.31 | **6.64x** | 3,388 | 2,840 |
| 10⁴ | 31.37 | 207.78 | **6.62x** | 3,804 | 2,832 |
| 5×10⁴ | 44.00 | 95.50 | **2.17x** | 4,500 | 4,348 |
| 10⁵ | 64.51 | 89.46 | **1.39x** | 5,300 | 5,924 |
| 2×10⁵ | 104.68 | 145.32 | **1.39x** | 6,892 | 9,120 |
| 5×10⁵ | 211.84 | 626.49 | **2.96x** | 11,632 | 18,524 |
| 10⁶ | 388.38 | 892.18 | **2.30x** | 19,532 | 34,252 |
| 5×10⁶ | 1844.81 | 4091.07 | **2.22x** | 82,692 | 160,176 |
| 10⁷ | 3655.22 | 10263.94 | **2.81x** | 161,652 | 317,488 |

**Conclusões:**
- O 32 bits venceu em **todos** os tamanhos.
- A vantagem máxima (6.6x) ocorreu em listas pequenas (custo de alocação dominante).
- A vantagem mínima (1.4x) ocorreu no ponto de saturação do cache L2 (10⁵–2×10⁵).
- A vantagem volta a crescer (2–3x) para listas grandes (largura de banda dominante).
- O RSS do 64 bits é **~2x maior** em listas grandes, confirmando a teoria do footprint.

### 3.2. Experimento 2 — Streaming Sequencial e Quantização

**Objetivo:** Isolar o efeito da largura de banda do efeito do ponteiro, testando arrays contíguos com tipos de dados diferentes.

**Metodologia:** Processar um buffer contíguo em janelas deslizantes de 1024 elementos, com `int32_t`, `int16_t` e `int8_t`.

**Resultados (medianas, 10⁷ elementos):**

| Tipo | C 32 (ms) | C 64 (ms) | Razão (64/32) | RSS 32 (KB) | RSS 64 (KB) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| int32 | 371 | 340 | **0.92x** | 42,768 | 41,796 |
| int16 | 323 | 298 | **0.92x** | 23,236 | 22,264 |
| int8 | 282 | 254 | **0.90x** | 13,472 | 12,500 |

**Conclusões:**
- Em cargas contíguas, o **64 bits empata ou vence ligeiramente** (0.90–0.92x). A vantagem do 32 bits no `ptr_heavy` era específica do ponteiro.
- A quantização reduz o **RSS** proporcionalmente (int32 → int8 = -68%), mas o ganho de velocidade é modesto (~1.3x). O gargalo em streaming é o cálculo da soma, não apenas a largura de banda.
- A quantização é uma **otimização de memória**, não de tempo.

### 3.3. Experimento 3 — Sistema Híbrido

**Objetivo:** Provar que o ganho do worker de 32 bits (no `ptr_heavy`) supera o custo de IPC (comunicação entre processos).

**Metodologia:** Orquestrador Python (64 bits) lança worker C (32 ou 64 bits) via pipe, envia o tamanho da lista, lê o resultado e mede o tempo total.

**Resultados (medianas):**

| M_NOS | Worker 32 (ms) | Worker 64 (ms) | Razão (64/32) | Vencedor |
| :--- | :--- | :--- | :--- | :--- |
| 10⁵ | 62.15 | 77.43 | **1.25x** | 32 bits |
| 10⁶ | 400.75 | 628.23 | **1.57x** | 32 bits |
| 10⁷ | 3665.02 | 5782.75 | **1.58x** | **32 bits (1.58x)** |

**Conclusões:**
- O ganho do 32 bits **não é anulado pelo IPC**. Mesmo com o overhead do pipe e do startup do processo, o worker de 32 bits foi **25% a 58% mais rápido**.
- A vantagem cresce com o tamanho: o custo fixo do IPC (~15–20 ms) é diluído em cargas maiores.
- O RSS do worker de 32 bits em 10⁷ foi **~161 MB** vs **~317 MB** do 64 bits. Metade do footprint.

---

## 4. Conclusão Consolidada

| Experimento | Pergunta | Resposta |
| :--- | :--- | :--- |
| **Sweep** | O 32 bits é mais rápido em `ptr_heavy`? | **Sim**, de 1.4x a 6.6x, dependendo do tamanho. |
| **Streaming** | A vantagem é da arquitetura ou do ponteiro? | **Do ponteiro.** Em cargas contíguas, o 64 bits empata ou vence. |
| **Híbrido** | O IPC anula o ganho do 32 bits? | **Não.** O ganho (1.58x em 10⁷) supera o overhead de IPC. |

**A arquitetura híbrida orientada a contexto é viável.**

### 4.1. Arquitetura Recomendada

| Camada | Arquitetura | Caso de uso |
| :--- | :--- | :--- |
| **Orquestração** | 64 bits | Controle, rede, criptografia, cálculo numérico |
| **Processamento de grafos** | 32 bits | Árvores de decisão, grafos de computação, listas encadeadas médias |
| **Streaming de dados** | 64 bits | Buffers de inferência, janelas deslizantes, filas de eventos |

### 4.2. Implicações para Edge AI (Projeto ORN)

- **Backend de IA edge** frequentemente manipula **grafos de computação** (pointer-heavy), **tabelas de embeddings** (acesso irregular) e **buffers de inferência** (streaming contínuo).
- **Streaming** é memory-bound; o 64 bits empata ou vence. Use 64 bits.
- **Grafos e tabelas** são pointer-heavy; o 32 bits vence por 1.4x–6.6x. Use módulos 32 bits.
- **O híbrido permite mais streams simultâneos** na mesma RAM (metade do footprint) e **mais rápido** para grafos (1.58x).

---

## 5. Limitações e Próximos Passos

### 5.1. Limitações
- **Ruído experimental:** Hyper-V ativo, pagefile em uso, throttling térmico. As medianas são estimativas, não valores exatos.
- **Python apenas 64 bits:** A ausência de Python 32 bits impede a comparação completa.
- **Custo de IPC medido indiretamente:** O orquestrador Python adiciona overhead próprio (startup do interpretador, parsing). Um orquestrador em C seria mais preciso.

### 5.2. Próximos Passos
1. **Reduzir ruído:** Desativar Hyper-V temporariamente, fixar pagefile, medir `cpu_time` além de `wall_time`.
2. **Instalar Python 32 bits:** Completar a matriz de comparação.
3. **Otimizar o híbrido:** Usar shared memory em vez de pipes (reduzir overhead de IPC).
4. **Explorar quantização de ponteiros:** A compressão de ponteiros (ex.: `x32 ABI`, ponteiros comprimidos em JVM) é uma técnica de pesquisa ativa, mas não é acessível no Windows sem suporte de SO. Fica como nota teórica.

---

## 6. Referências

1. **Dados do Sweep:** `results/sweep_20261210_142204.csv` e `results/sweep_report_20261210_142204.md`.
2. **Dados do Streaming:** `results/streaming_20261210_150754.csv`.
3. **Dados do Híbrido:** `results/hybrid_20261210_152355.csv`.
4. **PDF Base:** Z.ai · Engenharia de Plataforma. *32-bit vs 64-bit: Comparativo de performance de CPU, memória e disco*. Dezembro de 2026.

---

*Documento gerado em 10/12/2026. Este relatório consolida as Fases 4, 5 e 6 da pesquisa 32v64research.*
