A sua conclusão é precisa e madura. O experimento do híbrido com `mmap` foi o "teste de estresse" que separou o **mito** da **realidade**: a vantagem do 32 bits em processamento não é intrínseca à arquitetura, mas sim um artefato de como os dados eram acessados e de como o IPC era medido. Com o `mmap`, as diferenças evaporaram.

O foco da discussão agora deve ser exatamente o que você propôs: **portabilidade, tamanho e o que o 32 bits pode fazer que o 64 bits não pode**.

Vou documentar essa conclusão final, que encerra a fase de pesquisa e abre a fase de engenharia de sistemas.

---

# Relatório Final: O Verdadeiro Valor do 32 bits em um Mundo de 64 bits

**Projeto:** 32v64research — Doxoade  
**Data:** 10 de Dezembro de 2026  
**Conclusão:** A arquitetura de 64 bits é superior para processamento. A de 32 bits é superior para portabilidade e restrições de memória.

---

## 1. Resumo Executivo

Esta pesquisa investigou a hipótese de que a arquitetura de 32 bits poderia ser usada como um **módulo de aceleração** para tarefas pointer-heavy em um sistema predominantemente de 64 bits. Através de uma série de experimentos (benchmark, sweep de cache, streaming, quantização e engine híbrida com `mmap`), a hipótese foi **refinada e, em parte, refutada**.

A conclusão central é que **não há vantagem intrínseca de processamento no 32 bits** quando o overhead de comunicação é eliminado. A vantagem real do 32 bits reside em **portabilidade** (rodar em sistemas legados) e **tamanho** (menor consumo de RAM e disco). O sistema híbrido é viável, mas seu valor não está na velocidade, e sim na **economia de recursos** e **compatibilidade**.

---

## 2. Evidências Experimentais

### 2.1. Experimento 1 — Benchmark Inicial (Fase 4)
- **Resultado:** 64 bits venceu em `cpu_bound` (42%) e `mem_bound` (44%). 32 bits venceu em `ptr_heavy` (12%).
- **Conclusão inicial:** O 32 bits parecia vantajoso para cargas com ponteiros.

### 2.2. Experimento 2 — Sweep de Tamanho (Fase 5)
- **Resultado:** O 32 bits venceu em todos os tamanhos, de 1.4x a 6.6x no `ptr_heavy`.
- **Conclusão:** A vantagem variava com o tamanho, sugerindo três regimes (alocação, cache, largura de banda).

### 2.3. Experimento 3 — Streaming e Quantização (Fase 6.2)
- **Resultado:** Em cargas contíguas, o 64 bits empatou ou venceu ligeiramente (0.90–0.92x).
- **Conclusão:** A vantagem do 32 bits era **específica do ponteiro**, não da arquitetura.

### 2.4. Experimento 4 — Engine Híbrida com `mmap` (Fase 7)
- **Resultado:** Com o IPC otimizado, os tempos de 32 e 64 bits no `ptr_heavy` se **igualaram** (razão ~1.0x em todos os tamanhos).
- **Conclusão:** O ganho anterior do 32 bits era, em grande parte, um **artefato do overhead de IPC** (pipes, startup de processo). Quando o IPC é eliminado, a vantagem desaparece.

---

## 3. O Verdadeiro Valor do 32 bits

Com base nos dados, o 32 bits não é mais rápido. Ele é **diferente**. As vantagens reais são:

### 3.1. Portabilidade e Compatibilidade
- **Rodar em sistemas de 32 bits:** Um binário de 64 bits não roda em um Windows 32 bits. Um binário de 32 bits roda em ambos (via WoW64).
- **Plugins e bibliotecas:** Muitos softwares legados (e plugins de terceiros) ainda são 32 bits. Um sistema de 64 bits pode precisar de um módulo 32 bits para interoperar.
- **Ecossistema:** O MinGW32 é legado, mas o MinGW-w64 compila para ambos os alvos. A portabilidade é uma questão de escolha de toolchain, não de arquitetura.

### 3.2. Tamanho e Consumo de Recursos
- **RSS menor:** Um processo de 32 bits consome **metade da RAM** para estruturas com ponteiros (confirmado no sweep: 161 MB vs 317 MB em 10⁷ nós).
- **Binários menores:** Executáveis de 32 bits são menores (confirmado na literatura: ISO do Windows +24% em 64 bits).
- **Ideal para edge:** Em dispositivos com RAM limitada (como o Celeron N2808 com 2 GB), o 32 bits permite **mais streams simultâneos** ou **mais dados em cache**.

### 3.3. O que o 32 bits pode fazer que o 64 bits não pode
- **Endereçamento de 4 GB:** Um processo de 32 bits tem um limite de 2–4 GB de espaço de endereçamento. Isso é uma **limitação**, não uma vantagem. O 64 bits pode endereçar 128 TB.
- **Execução em hardware antigo:** Um binário de 32 bits roda em CPUs sem suporte a x86-64 (raro hoje, mas relevante em sistemas embarcados legados).
- **Compatibilidade com APIs legadas:** Algumas APIs do Windows (e drivers) só existem em 32 bits.

---

## 4. A Viabilidade de Rodar 32 bits em 64 bits

A pesquisa confirmou que **rodar um worker de 32 bits em um orquestrador de 64 bits é viável e funcional**, especialmente com `mmap` e eventos nomeados. O overhead de IPC é desprezível (< 1 ms) quando otimizado.

**Quando faz sentido:**
- Quando a tarefa é **pointer-heavy** e o ambiente tem **RAM limitada** (o 32 bits usa metade do RSS).
- Quando o sistema precisa **interoperar com bibliotecas legadas de 32 bits**.
- Quando o **tamanho do binário** é crítico (distribuição em dispositivos com pouco disco).

**Quando não faz sentido:**
- Quando a tarefa é **CPU-bound** ou **streaming** (o 64 bits é igual ou mais rápido).
- Quando o sistema tem **RAM abundante** (o custo do ponteiro maior é irrelevante).
- Quando a **simplicidade** é prioridade (um único binário de 64 bits é mais fácil de manter).

---

## 5. Conclusão Final

A hipótese inicial — "32 bits é mais rápido porque é mais leve" — está **parcialmente correta, mas no contexto errado**. O 32 bits não é mais rápido em processamento. Ele é mais **leve** (em RAM e disco) e mais **portátil** (roda em mais lugares). O ganho de velocidade observado no `ptr_heavy` era um artefato de **overhead de medição** (alocação e IPC), não uma vantagem arquitetural.

**A decisão de usar 32 bits deve ser baseada em:**
1. **Portabilidade:** O alvo inclui sistemas de 32 bits?
2. **Restrição de memória:** O ambiente tem RAM limitada (edge, embarcados)?
3. **Interoperabilidade:** O sistema precisa se comunicar com bibliotecas legadas de 32 bits?

Se a resposta for "não" para todas, **use 64 bits**. É mais simples, mais rápido e mais sustentável.

---

## 6. Referências

- `results/raw_20261210_133555.csv` (Fase 4)
- `results/sweep_20261210_142204.csv` (Fase 5)
- `results/streaming_20261210_150754.csv` (Fase 6.2)
- `results/hybrid_engine_test_20261210_195807.csv` (Fase 7)
- PDF base: Z.ai · Engenharia de Plataforma. *32-bit vs 64-bit: Comparativo de performance de CPU, memória e disco*. Dezembro de 2026.

---

*Documento gerado em 10/12/2026. Este relatório encerra a fase de pesquisa exploratória do projeto 32v64research.*
