# Relatório de Pesquisa: Híbridos de Arquitetura e a Parede de Memória Contextualizada

**Projeto:** 32v64research — Doxoade  
**Data:** 10 de Dezembro de 2026  
**Autor:** olDox222  
**Ambiente:** Intel Celeron N2808 (2C/2T, 1.58 GHz), 2 GB RAM, Windows 10 x64, Hyper-V Ativo.  

---

## 1. Resumo Executivo

O experimento inicial de comparação entre 32 e 64 bits no ambiente Celeron N2808 revelou que **não há um "vencedor" absoluto**. O desempenho é ditado pela relação entre a **carga de trabalho** (CPU-bound vs. Memory-bound) e o **tamanho da estrutura de dados** em relação à hierarquia de cache. 

O 64 bits dominou em processamento puro (ganho de ~42–44%), enquanto o 32 bits se mostrou superior em acesso irregular à memória (ganho de ~12% no `ptr_heavy`). Isso valida a hipótese de que a **teoria da parede de memória (*Memory Wall*) é absoluta quando contextualizada**: o custo do ponteiro maior no 64 bits aumenta o *footprint* e estoura o cache, penalizando cargas *pointer-heavy*. A conclusão é que sistemas modernos podem se beneficiar de **arquiteturas híbridas orientadas a contexto**.

---

## 2. Dados Coletados (Fase 4)

Os dados abaixo representam a mediana de 30 execuções (com 3 warm-ups descartados) para as cargas em linguagem C. O Python foi executado apenas em 64 bits devido à ausência do interpretador 32 bits no ambiente.

| Workload | C 32 bits (ms) | C 64 bits (ms) | Razão (64/32) | Arquitetura Vencedora |
| :--- | :--- | :--- | :--- | :--- |
| `cpu_bound` | 73.05 | 40.55 | **0.56x** | **64 bits** (~44% mais rápido) |
| `mem_bound` | 97.40 | 56.58 | **0.58x** | **64 bits** (~42% mais rápido) |
| `ptr_heavy` | 77.19 | 86.30 | **1.12x** | **32 bits** (~12% mais rápido) |

**Nota sobre Python 64 bits:** `cpu_bound` (6784 ms), `mem_bound` (3799 ms), `ptr_heavy` (757 ms). O custo do interpretador é duas ordens de grandeza superior ao C, mascarando a diferença arquitetural. A análise de arquitetura foca no C.

---

## 3. Análise Técnica: O Que Foi Mais Rápido e Por Quê

### 3.1. `cpu_bound` e `mem_bound`: A Vitória do 64 Bits
Nestas cargas, o 64 bits venceu de forma clara. A razão é estrutural:
- **Mais Registradores:** O x86-64 dobra o número de registradores de propósito geral (de 8 para 16). O compilador mantém mais variáveis na CPU, reduzindo *spills* (idas e vindas à pilha).
- **Aritmética Nativa:** Instruções de 64 bits processam mais dados por ciclo.
- **Acesso Contíguo:** Mesmo no `mem_bound`, o acesso sequencial à memória permite que o *hardware prefetcher* e a largura de banda atuem de forma eficiente. A CPU raramente fica ociosa.

### 3.2. `ptr_heavy`: A Parede de Memória e o Cache
Aqui a tendência se inverteu. O 32 bits foi mais rápido, e a explicação reside no conceito de *Memory Wall*:
- **Ponteiros Dobrados:** Em 64 bits, cada ponteiro ocupa 8 bytes. Em 32 bits, 4 bytes. Uma lista de 10⁵ nós ocupa **~1.6 MB em 64 bits** e **~0.8 MB em 32 bits**.
- **Estouro de Cache:** O Celeron N2808 possui um cache L2 de 1 MB. A lista de 10⁵ nós **cabe** no cache em 32 bits, mas **estoura** em 64 bits.
- **Consequência:** Em 64 bits, a CPU passa a maior parte do tempo esperando a memória RAM (latência de ~100 ns) em vez de processar. O ganho dos registradores extras não compensa a espera. Em 32 bits, a lista está no cache (latência de ~10 ns), e o processamento flui.

---

## 4. O Insight Fundamental: Arquitetura Orientada a Contexto

Os dados provam que **não é correto dizer que "32 bits é mais rápido" ou que "64 bits é mais rápido"**. O correto é dizer:

> *"O 64 bits é mais rápido para execução de código e fluxo de dados contíguo. O 32 bits é mais rápido para manipulação de estruturas de dados complexas em ambientes com cache limitado, devido ao seu menor footprint de ponteiros."*

Isso abre a porta para o conceito de **Sistemas Híbridos de Arquitetura**:
- **Núcleo do Sistema (64 bits):** Responsável pela lógica de controle, processamento de dados em lote, cálculos matemáticos e manipulação de grandes volumes de memória.
- **Módulos de Aceleração (32 bits):** Componentes específicos que lidam com grafos, árvores, listas encadeadas e estruturas de ponteiros densas, rodando como processos ou bibliotecas separadas, aproveitando a densidade de cache.

---

## 5. Próximos Passos: Aprofundamento Científico (Fase 5)

A Fase 5 deve transformar o *insight* em uma regra de engenharia, focando em três experimentos:

### 5.1. A Fronteira do Cache (Sweep de Tamanho)
- **Objetivo:** Encontrar o ponto exato (o "joelho" da curva) onde o 32 bits deixa de ser mais rápido no `ptr_heavy`.
- **Metodologia:** Variar o tamanho da lista (`M_NOS`) de 10³ a 10⁷ nós.
- **Hipótese:** O 32 bits será mais rápido até que a estrutura caiba no cache L2 (~128k nós em 32 bits). A partir daí, ambos terão *cache misses*, mas o 64 bits voltará a ser mais rápido por ter registradores melhores.

### 5.2. O Custo Real em Memória (RSS)
- **Objetivo:** Quantificar o "preço" do 64 bits em RAM.
- **Metodologia:** Medir o pico de RSS para cada tamanho de lista no `ptr_heavy` e comparar 32 vs 64 bits.
- **Hipótese:** O 64 bits consumirá quase o dobro de RAM para a mesma lista. Isso explica a falha de cache: mais dados para buscar na memória.

### 5.3. Isolamento do Python (Custo de Abstração)
- **Objetivo:** Entender se o Python 64 bits se comporta como "um C 64 bits lento" ou se o interpretador introduz um viés arquitetural.
- **Metodologia:** Comparar o `ptr_heavy` em Python com o equivalente em C, ambos em 64 bits. Medir a diferença de *wall time* e RSS.
- **Hipótese:** O interpretador Python anula a vantagem de cache, pois cada objeto Python tem um *overhead* de memória muito maior que o ponteiro do C.

---

## 6. Conclusão

A pesquisa deixa de ser uma disputa "32 vs 64" e se torna um estudo sobre **como a arquitetura interage com o padrão de acesso à memória**. O ambiente modesto (Celeron, 2 GB RAM) é o laboratório perfeito: ele amplifica o efeito da parede de memória, tornando o que seria uma diferença marginal em servidores (1–2%) em uma diferença visível de 12%.

---

## Referências
1.  **PDF Base:** Z.ai · Engenharia de Plataforma. *32-bit vs 64-bit: Comparativo de performance de CPU, memória e disco*. Dezembro de 2026.
2.  **Dados do Experimento:** `results/raw_20261210_133555.csv` e `results/report_20261210_133555.md`.
