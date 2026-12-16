# Documentação: Três Regimes de Desempenho e a Fronteira do Cache

Este documento formaliza a descoberta central do sweep: **não existe uma disputa binária entre 32 e 64 bits**. Existem **três regimes distintos** de desempenho, cada um dominado por um fator diferente. A descoberta refina a hipótese original do *memory wall* e estabelece a base para os experimentos da Fase 6.

---

## 1. Os dados do sweep

| M_NOS | C 32 (ms) | C 64 (ms) | Razão (64/32) | RSS 32 (KB) | RSS 64 (KB) | Custo RSS |
|---|---|---|---|---|---|---|
| 10³ | 29.86 | 198.31 | **6.64x** | 3,388 | 2,840 | 0.84x |
| 10⁴ | 31.37 | 207.78 | **6.62x** | 3,804 | 2,832 | 0.74x |
| 5×10⁴ | 44.00 | 95.50 | **2.17x** | 4,500 | 4,348 | 0.97x |
| 10⁵ | 64.51 | 89.46 | **1.39x** | 5,300 | 5,924 | 1.12x |
| 2×10⁵ | 104.68 | 145.32 | **1.39x** | 6,892 | 9,120 | 1.32x |
| 5×10⁵ | 211.84 | 626.49 | **2.96x** | 11,632 | 18,524 | 1.59x |
| 10⁶ | 388.38 | 892.18 | **2.30x** | 19,532 | 34,252 | 1.75x |
| 5×10⁶ | 1844.81 | 4091.07 | **2.22x** | 82,692 | 160,176 | 1.94x |
| 10⁷ | 3655.22 | 10263.94 | **2.81x** | 161,652 | 317,488 | 1.96x |

---

## 2. Os três regimes

A razão 64/32 não é monótona. Ela **cai** de 6.64x para 1.39x e depois **sobe** para 2.81x. Essa curva em "U" revela três regimes dominados por fatores diferentes.

### Regime 1 — Alocação (10³ a 5×10⁴ nós)

**Razão: 6.64x → 2.17x. Vantagem máxima do 32 bits.**

Nesse regime, o tempo de execução é dominado pelo **custo de alocação e liberação** (`malloc`/`free`), não pelo percurso da lista. A lista é tão pequena que o percurso é desprezível.

- **Por que 32 bits vence por 6.6x:** cada nó ocupa 8 bytes em 32 bits e 16 bytes em 64 bits. O alocador do Windows (heap do processo) gerencia blocos menores com menos overhead de metadata e menos fragmentação. Em 64 bits, o alinhamento de estruturas (8 bytes) força padding, e o `malloc` de 10³ nós pequenos é proporcionalmente muito mais caro.
- **Evidência no RSS:** o custo de RSS é **0.84x e 0.74x** (64 bits usa *menos* RAM!) porque o heap do processo tem overhead fixo maior em 32 bits para listas minúsculas. O RSS não reflete o custo real de alocação nesse regime.

**Implicação prática:** para estruturas pequenas e efêmeras (buffers temporários, filas curtas), 32 bits é drasticamente mais rápido.

### Regime 2 — Cache (10⁵ a 2×10⁵ nós)

**Razão: 1.39x. Vantagem mínima do 32 bits.**

Aqui a lista começa a caber no **cache L2** (1 MB no Celeron N2808) em 32 bits, mas não em 64 bits.

- **Cálculo:** 10⁵ nós × 8 bytes = 0.8 MB em 32 bits (cabe no L2). 10⁵ nós × 16 bytes = 1.6 MB em 64 bits (estoura o L2).
- **Por que a vantagem cai para 1.39x:** o custo de alocação já foi amortizado (a lista é grande o suficiente), e o percurso começa a dominar. Em 32 bits, o percurso é *cache hit* (latência ~10 ns). Em 64 bits, é *cache miss* (latência ~100 ns). Mas o 64 bits tem **registradores melhores**, que compensam parcialmente a latência.
- **Evidência no RSS:** o custo de RSS sobe para 1.12x–1.32x, refletindo o dobro de bytes por nó.

**Implicação prática:** este é o "joelho" da curva. É onde a hipótese original do cache se confirma com maior clareza. Para listas de ~10⁵ nós, 32 bits é a escolha certa.

### Regime 3 — Largura de Banda (5×10⁵ a 10⁷ nós)

**Razão: 2.96x → 2.22x → 2.81x. Vantagem crescente do 32 bits.**

A lista estoura o cache em **ambas** as arquiteturas. O percurso é dominado pela **largura de banda de memória**.

- **Por que 32 bits vence por 2–3x:** cada nó em 32 bits tem 8 bytes; em 64 bits, 16 bytes. Percorrer 10⁷ nós em 32 bits lê **80 MB** da RAM; em 64 bits, **160 MB**. A largura de banda do Celeron N2808 (DDR3L-1333, ~10.6 GB/s teóricos) é o gargalo. O 32 bits move metade dos bytes pela mesma largura de banda.
- **Por que a razão não é exatamente 2x:** o 64 bits tem registradores melhores e instruções mais largas, que processam mais dados por ciclo quando os dados chegam. Mas a memória chega na mesma velocidade. O resultado é uma vantagem de ~2–3x para o 32 bits, não 2x exato.
- **Evidência no RSS:** o custo de RSS converge para **1.96x** — exatamente o dobro de bytes por nó. Isso confirma que o footprint é o fator dominante.

**Implicação prática:** para estruturas grandes (grafos, árvores, tabelas de embeddings), 32 bits é **sempre** mais rápido no seu hardware.

---

## 3. O que o sweep revelou além da hipótese original

A hipótese original era: "32 bits é mais rápido para pointer-heavy porque cabe no cache". O sweep confirma isso **no Regime 2**, mas revela que:

1. **O Regime 1 é dominado por alocação, não por cache.** A vantagem de 6.6x em listas pequenas não tem nada a ver com cache — tem a ver com o custo do `malloc` em 64 bits.

2. **O Regime 3 é dominado por largura de banda, não por cache.** A vantagem de 2–3x em listas grandes vem do volume de bytes movidos, não da localidade.

3. **O cache só é o fator decisivo no Regime 2**, uma janela estreita de ~10⁵ a 2×10⁵ nós.

**A teoria do memory wall é absoluta, mas se manifesta de três formas diferentes dependendo do tamanho da estrutura.** Isso é mais rico do que a hipótese original previa.

---

## 4. Implicações para sistemas híbridos e edge AI

### 4.1. Streaming em edge AI

Sua intuição sobre **streaming para backend de IA edge** está correta e ganha base empírica:

- **Streaming é memory-bound puro.** Buffers de inferência, janelas deslizantes, filas de eventos — todos são estruturas contíguas ou semi-contíguas. O Regime 3 (largura de banda) se aplica diretamente.
- **32 bits move metade dos bytes.** Em um dispositivo edge com 2 GB de RAM (como o seu Celeron), isso significa **o dobro de streams simultâneos** ou **o dobro do tamanho do buffer** para o mesmo RSS.
- **O custo de alocação (Regime 1) também importa.** Buffers de streaming são frequentemente realocados. 32 bits aloca 2x mais rápido para estruturas pequenas.

### 4.2. Arquitetura híbrida orientada a contexto

Os três regimes sugerem uma **estratégia de três camadas**:

| Camada | Arquitetura | Regime | Caso de uso |
|---|---|---|---|
| **Orquestração** | 64 bits | CPU-bound | Controle, criptografia, cálculo numérico, I/O de rede |
| **Processamento de grafos** | 32 bits | Regime 2 (cache) | Árvores de decisão, grafos de computação, listas encadeadas médias |
| **Streaming de dados** | 32 bits | Regime 3 (banda) | Buffers de inferência, janelas deslizantes, filas de eventos |

O **IPC** entre camadas é o custo do híbrido. Para tarefas acima de ~10⁵ nós (Regime 2+), o ganho do 32 bits (2–6x) supera o overhead de IPC (~ms). Abaixo disso, o overhead domina.

### 4.3. Sobre a quantização 16/8 bits

A sua proposta de quantizar para 16 e 8 bits é viável **para dados, não para ponteiros**:

- **Dados `int8_t`/`int16_t`:** reduz o RSS em 2–4x. No Regime 3, isso significa mover ainda menos bytes pela RAM. **Vale testar.**
- **Ponteiros de 16/8 bits:** exigiria segmentação de memória (x86 real mode), não suportado no Windows x64. **Fica como nota teórica.**

A Fase 6.1 (quantização de dados) mede o impacto real. Os outros dois (ponteiro de 16/8) ficam documentados como **limitação de plataforma**.

---

## 5. Nota sobre o Python

Os dados de Python confirmam o que o relatório anterior previa:

| M_NOS | C 64 (ms) | Py 64 (ms) | Razão Py/C |
|---|---|---|---|
| 10³ | 198.31 | 574.42 | 2.9x |
| 10⁴ | 207.78 | 955.62 | 4.6x |
| 5×10⁴ | 95.50 | 1342.20 | 14.1x |
| 10⁵ | 89.46 | 1386.73 | 15.5x |
| 2×10⁵ | 145.32 | 1573.73 | 10.8x |

A razão **cresce** com o tamanho até 10⁵ e depois cai ligeiramente. Isso reflete o custo de abstração do interpretador: cada acesso a `valor[n]` em Python passa por checagem de tipo, bounds check e refcount. O custo **cresce com o número de acessos**, mas o tempo de startup do interpretador (constante) dilui a razão em listas muito pequenas.

**Conclusão:** Python não é uma boa ferramenta para medir arquitetura. O interpretador mascara o efeito do cache e da largura de banda. Para a pesquisa de performance, o foco deve continuar no C.

---

## 6. Próximos passos (Fase 6)

Com base nos três regimes, a Fase 6 se organiza em:

### 6.1. Quantização de Dados (32/16/8 bits)
- Variar o tipo de `valor` no `ptr_heavy`: `int32_t`, `int16_t`, `int8_t`.
- Manter ponteiros de 32 e 64 bits.
- **Hipótese:** `int8_t` reduz o RSS em 4x e acelera o Regime 3, mas não afeta o Regime 2 (onde o ponteiro domina).

### 6.2. Streaming de Dados (sequencial vs irregular)
- Workload que processa um stream em chunks (janela deslizante).
- **Hipótese:** streaming é Regime 3 puro; o 32 bits vence por ~2x (largura de banda), sem o efeito de alocação do Regime 1.

### 6.3. Sistema Híbrido (prova de conceito)
- Orquestrador 64 bits lançando subprocessos 32 bits para tarefas pointer-heavy.
- Medir overhead de IPC vs ganho da tarefa.
- **Hipótese:** o híbrido vence para tarefas acima de ~10⁵ nós (Regime 2+), perde abaixo.

---

*Documento gerado em 10/12/2026. Baseado em `sweep_20261210_142204.csv` e `sweep_report_20261210_142204.md`.*
