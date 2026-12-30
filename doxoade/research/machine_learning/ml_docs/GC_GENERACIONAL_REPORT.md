# Relatório: Garbage Collector Generacional para Doxoade

**Data:** 2026-12-28  
**Autor:** Dionísio (Lab ML) + Atena (Arquitetura)  
**Status:** Relatório teórico (sem implementação)

---

## 1. Introdução

Este documento apresenta conceitos de Garbage Collection (GC) generacional e avalia sua aplicabilidade ao sistema Doxoade, especialmente para edge computing (Amaranth N2808) e ORN (streaming em tempo real).

**Objetivo:** Documentar conceitos para futuras implementações, sem comprometer o desenvolvimento atual.

---

## 2. Conceitos Fundamentais

### 2.1. Hipótese Generacional

> "A maioria dos objetos morre jovem."

Esta é a base do GC generacional:
- **Young Generation**: Objetos recém-criados (alta taxa de mortalidade)
- **Old Generation**: Objetos que sobreviveram a múltiplas coletas (baixa taxa de mortalidade)

### 2.2. Algoritmos de Coleta

#### Mark-and-Sweep
1. **Mark**: Percorre todas as raízes e marca objetos alcançáveis
2. **Sweep**: Libera objetos não marcados
3. **Problema**: Pausas longas (stop-the-world)

#### Copying Collection
1. Divide memória em dois semi-espaços (From/To)
2. Copia objetos vivos de From para To
3. Inverte papéis
4. **Vantagem**: Sem fragmentação
5. **Problema**: Dobra uso de memória

#### Generational Collection
1. Objetos novos vão para Young Generation
2. Após sobreviver N coletas, promovem para Old Generation
3. Coleta Young com frequência (rápida)
4. Coleta Old raramente (lenta)
5. **Vantagem**: Minimiza pausas

---

## 3. GC do Python (CPython)

### 3.1. Arquitetura

CPython usa **reference counting + GC generacional**:

```
Reference Counting:
  - Cada objeto tem contador de referências
  - Quando refcount == 0, objeto é liberado imediatamente
  - Problema: Ciclos de referência não são liberados

GC Generacional:
  - Detecta e libera ciclos de referência
  - 3 gerações (0, 1, 2)
  - Geração 0: coletada a cada 700 alocações
  - Geração 1: coletada a cada 10 coletas da geração 0
  - Geração 2: coletada a cada 10 coletas da geração 1
```

### 3.2. Limitações para Edge Computing

1. **Pausas Imprevisíveis**: GC pode pausar execução a qualquer momento
2. **Overhead de Reference Counting**: Cada atribuição incrementa/decrementa refcount
3. **Fragmentação**: Reference counting não compacta memória
4. **GIL Contention**: GC pode competir com threads por GIL

### 3.3. Impacto no Doxoade

**Cenário 1: Treino de ML**
- Alocações frequentes de arrays numpy
- GC do Python pode pausar durante forward/backward
- Overhead de reference counting em loops críticos

**Cenário 2: Inferência em Tempo Real**
- Latência deve ser < 100ms
- Pausa de GC pode violar SLA
- Imprevisibilidade inaceitável

**Cenário 3: ORN (Streaming)**
- Processamento contínuo de áudio/vídeo
- GC pode causar glitches no stream
- Necessidade de GC sem pausas

---

## 4. Proposta de GC Customizado para Doxoade

### 4.1. Requisitos

1. **Previsibilidade**: Pausas máximas de 1ms
2. **Baixo Overhead**: < 5% do tempo de CPU
3. **Thread-Safe**: Suporte a múltiplas threads
4. **Integração com Python**: Wrapper ctypes eficiente
5. **Específico por Domínio**: Diferentes estratégias para ML, ORN, etc.

### 4.2. Arquitetura Proposta

```
┌─────────────────────────────────────────────────────────────┐
│  GC Generacional Customizado                                │
├─────────────────────────────────────────────────────────────┤
│  Young Gen (Arena 1): 16MB                                  │
│    - Objetos recém-criados                                  │
│    - Coleta a cada 1ms ou 1000 alocações                    │
│    - Promove para Old Gen se sobreviver 5 coletas           │
│                                                             │
│  Old Gen (Arena 2): 64MB                                    │
│    - Objetos de longa duração                               │
│    - Coleta a cada 100ms ou 10000 alocações                 │
│    - Compactação periódica (evita fragmentação)             │
│                                                             │
│  GC Thread:                                                 │
│    - Thread dedicado para coleta                            │
│    - Sincronização com threads de aplicação                 │
│    - Pausas curtas (safe points)                            │
└─────────────────────────────────────────────────────────────┘
```

### 4.3. Estratégias por Domínio

#### ML Training
- **Young Gen**: Buffers temporários (gradientes, ativações)
- **Old Gen**: Pesos do modelo, dados de treino
- **Estratégia**: Coleta agressiva de Young Gen (zero-copy)

#### ORN Streaming
- **Young Gen**: Buffers de áudio/vídeo
- **Old Gen**: Modelos carregados, configurações
- **Estratégia**: GC sem pausas (lock-free ring buffers)

#### Hermes (Log Assíncrono)
- **Young Gen**: Entradas de log
- **Old Gen**: none (descarte após processamento)
- **Estratégia**: Ring buffer SPSC (já implementado)

---

## 5. Comparação com Soluções Existentes

| Solução | Vantagens | Desvantagens | Aplicabilidade |
|---------|-----------|--------------|----------------|
| **GC do Python** | Integrado, fácil | Pausas imprevisíveis, overhead | Baixa |
| **Boehm GC** | Conservador, fácil de usar | Overhead, não otimizado para domínios | Média |
| **GC Customizado** | Otimizado para domínio, previsível | Complexo de implementar, requer manutenção | Alta |

---

## 6. Roadmap de Implementação

### Fase 1: GC de Buffers para ML (Concluída)
- Arena de memória pré-alocada
- Contagem de referência manual
- Zero overhead de alocação
- **Status:** ✅ Implementado

### Fase 2: GC Generacional para Objetos Python (Futura)
- Young/Old generation
- Thread dedicado para coleta
- Integração com ctypes
- **Status:** ⏳ Planejamento

### Fase 3: GC para ORN (Streaming em Tempo Real)
- Lock-free ring buffers
- Zero pausas
- Integração com Hermes
- **Status:** ⏳ Planejamento

---

## 7. Lições Aprendidas

1. **GC específico > GC genérico**: Soluções customizadas para domínios específicos superam soluções genéricas em performance e previsibilidade.

2. **Memory Arena é a base**: Antes de implementar GC complexo, dominar arenas de memória é essencial.

3. **Contagem de referência é suficiente para muitos casos**: Para buffers de ML, refcount manual é mais eficiente que GC automático.

4. **Thread dedicado para GC**: Separar coleta em thread dedicado evita pausas na thread principal.

5. **Lock-free é crítico para streaming**: Em ORN, qualquer lock pode causar glitches. Ring buffers SPSC são essenciais.

---

## 8. Recomendações

1. **Curto Prazo**: Consolidar GC de buffers para ML (Fase 1)
2. **Médio Prazo**: Implementar GC generacional para objetos Python (Fase 2)
3. **Longo Prazo**: Desenvolver GC lock-free para ORN (Fase 3)

**Prioridade**: Focar em Fase 1 antes de avançar para fases mais complexas.

---

## 9. Referências

1. **The Garbage Collection Handbook** - Jones, Hosking, Moss
2. **CPython GC Documentation** - https://docs.python.org/3/c-api/gcsupport.html
3. **Boehm GC** - https://www.hboehm.info/gc/
4. **Lock-Free Ring Buffers** - https://www.linuxjournal.com/content/lock-free-multi-producer-multi-consumer-queue-ring-buffer

---

## 10. Conclusão

O GC generacional é uma técnica poderosa, mas sua implementação deve ser guiada por requisitos específicos do domínio. Para o Doxoade, a estratégia incremental (Fase 1 → Fase 2 → Fase 3) permite validar conceitos antes de comprometer recursos com implementações complexas.

**Próximo passo**: Consolidar Fase 1 (GC de buffers para ML) e medir impacto real no benchmark.

---

**Fim do Relatório**
