# Aplicações Práticas do Sistema Atual

**Data:** 2027-01-01  
**Status:** 📋 CATÁLOGO  
**Autor:** Dionisio (Lab ML)  
**Objetivo:** Mapear onde os sistemas maduros podem ser aplicados **hoje**

---

## 🎯 Sistemas Maduros Disponíveis

### 1. Tradutor Léxico Simbólico
- **Local:** `ml_experiments/lexical_translator.py`
- **Capacidade:** 8157 palavras EN→PT, 5809 sinônimos PT
- **Performance:** 0.33ms/palavra, 100% precisão no vocabulário
- **Dependências:** `lexical_graph.sqlite` (já construído)

### 2. Pipeline NanoGPT Estável
- **Local:** `ml_experiments/test_nano_gpt_stable.py`
- **Capacidade:** Geração de texto, few-shot learning
- **Performance:** 416ms/step, 1.17x speedup vs baseline
- **Dependências:** NumPy, AdamW, GELU SIGMOID_FAST

### 3. Grafo Léxico SQLite
- **Local:** `language/build/lexical_graph.sqlite`
- **Capacidade:** 26k nodes, 80k edges (EN+PT)
- **Performance:** Queries em <1ms
- **Dependências:** SQLite3 (stdlib)

### 4. Memory Pool
- **Local:** `ml_core/from_scratch/memory_pool.py`
- **Capacidade:** Reutilização de buffers numpy
- **Performance:** 98.8% hit rate, 2.39x speedup em alocações
- **Dependências:** NumPy

---

## 💼 Aplicações Práticas (Por Prioridade)

### 🔥 ALTA PRIORIDADE (Valor Imediato)

#### A1. CLI de Tradução Lexical
**O que é:** Comando `doxoade translate "love"` → retorna traduções PT  
**Valor:** Ferramenta útil para desenvolvedores e usuários finais  
**Esforço:** 2-4 horas  
**Dependências:** `lexical_translator.py` + CLI Doxoade

**Exemplo de uso:**
```bash
$ doxoade translate "love"
amor, amar

$ doxoade translate "house" --top 5
casa, vivenda, lar, residência, domicílio

$ doxoade translate "the big house" --phrase
a grande casa
```

**Implementação:**
```python
# doxoade/cli/translate.py
from doxoade.research.machine_learning.ml_experiments.lexical_translator import LexicalTranslator

def translate_command(word: str, top: int = 3, phrase: bool = False):
    translator = LexicalTranslator()
    if phrase:
        result = translator.translate_phrase(word)
        print(result)
    else:
        results = translator.translate_word(word)
        for r in results[:top]:
            print(r['translation'])
```

---

#### A2. API de Consulta Léxica para Hermes
**O que é:** Endpoint para outros sistemas Doxoade consultarem o grafo  
**Valor:** Reutilização do ativo léxico em múltiplos contextos  
**Esforço:** 4-6 horas  
**Dependências:** `lexical_translator.py` + Hermes bridge

**Exemplo de uso:**
```python
# Outro sistema Doxoade
from doxoade.research.language.lexical_api import query_lexical

result = query_lexical("love", lang_src="en", lang_dst="pt")
# result = {"translations": ["amor", "amar"], "synonyms": ["afeição", "paixão"]}
```

---

#### A3. Dicionário Interativo no Terminal
**O que é:** Modo REPL que responde consultas léxicas  
**Valor:** Ferramenta de exploração para pesquisa linguística  
**Esforço:** 3-5 horas  
**Dependências:** `lexical_translator.py` + readline

**Exemplo de uso:**
```
$ doxoade lexicon
doxoade[lexicon]> lookup love
  EN→PT: amor, amar
  Sinônimos PT: afeição, paixão, adoração
  
doxoade[lexicon]> synonyms feliz
  alegre, contente, satisfeito, afortunado
  
doxoade[lexicon]> coverage house water love
  3/3 (100%)
```

---

### 🟡 MÉDIA PRIORIDADE (Valor Estratégico)

#### B1. Geração de Texto Shakespeare (Demo)
**O que é:** Script que treina e gera texto Shakespeare  
**Valor:** Demonstração do pipeline estável para apresentações  
**Esforço:** 2-3 horas  
**Dependências:** `test_nano_gpt_stable.py` + dados Shakespeare

**Exemplo de uso:**
```bash
$ doxoade shakespeare-gen --prompt "First Citizen:" --temp 0.8
First Citizen: Before we proceed any further, hear me speak.
```

---

#### B2. Few-Shot Learner para Domínios Específicos
**O que é:** Treinar NanoGPT com poucos exemplos de um domínio novo  
**Valor:** Adaptação rápida a novos contextos sem retreino completo  
**Esforço:** 4-6 horas  
**Dependências:** Pipeline estável + dataset customizado

**Exemplo de uso:**
```bash
$ doxoade few-shot-train --domain legal --samples 50 --steps 100
[OK] Modelo treinado com 50 amostras em 100 steps
[OK] Loss final: 2.8
```

---

#### B3. Expansão de Consultas para Busca
**O que é:** Usar sinônimos do grafo para expandir queries de busca  
**Valor:** Melhora recall em sistemas de busca do Doxoade  
**Esforço:** 3-5 horas  
**Dependências:** `lexical_translator.py` + sistema de busca

**Exemplo de uso:**
```python
# Sistema de busca Doxoade
from doxoade.research.language.lexical_api import expand_query

expanded = expand_query("casa grande")
# expanded = ["casa grande", "lar grande", "residência grande", "moradia grande"]
```

---

### 🟢 BAIXA PRIORIDADE (Valor Futuro)

#### C1. Classificador de Sentido (WordNet)
**O que é:** Desambiguar sentido de palavras usando WordNet  
**Valor:** Melhora precisão em contextos ambíguos  
**Esforço:** 1-2 dias  
**Dependências:** WordNet EN + grafo léxico

**Exemplo de uso:**
```bash
$ doxoade disambiguate "bank" --context "I went to the river bank"
  Sense: margem do rio (confiança: 0.85)
  Alternativas: instituição financeira (0.10), banco de dados (0.05)
```

---

#### C2. Sistema Híbrido BPE + Grafo
**O que é:** NanoGPT com BPE + validação pelo grafo léxico  
**Valor:** Combina fluência neural com precisão simbólica  
**Esforço:** 2-3 dias  
**Dependências:** BPE (Fase 9) + grafo léxico

---

#### C3. Tradução de Frases Completas
**O que é:** Traduzir frases EN→PT preservando sintaxe  
**Valor:** Tradução mais natural que palavra-por-palavra  
**Esforço:** 3-5 dias  
**Dependências:** Corpus paralelo (Tatoeba/OPUS) + modelo seq2seq

---

## 📊 Matriz de Decisão

| Aplicação | Valor | Esforço | ROI | Prioridade |
|-----------|-------|---------|-----|------------|
| A1. CLI de Tradução | Alto | Baixo | ⭐⭐⭐⭐⭐ | 🔥 |
| A2. API para Hermes | Alto | Médio | ⭐⭐⭐⭐ | 🔥 |
| A3. Dicionário REPL | Médio | Baixo | ⭐⭐⭐⭐ | 🔥 |
| B1. Shakespeare Demo | Médio | Baixo | ⭐⭐⭐ | 🟡 |
| B2. Few-Shot Learner | Alto | Médio | ⭐⭐⭐⭐ | 🟡 |
| B3. Expansão de Busca | Alto | Médio | ⭐⭐⭐⭐ | 🟡 |
| C1. Classificador Sentido | Médio | Alto | ⭐⭐⭐ | 🟢 |
| C2. Híbrido BPE+Grafo | Alto | Alto | ⭐⭐⭐⭐ | 🟢 |
| C3. Tradução Frases | Alto | Alto | ⭐⭐⭐ | 🟢 |

---

## 🚀 Recomendação de Execução

### Semana 1: Aplicações de Alta Prioridade
1. **A1. CLI de Tradução** (2-4h) — valor imediato, baixo esforço
2. **A3. Dicionário REPL** (3-5h) — ferramenta de exploração
3. **A2. API para Hermes** (4-6h) — integração com ecossistema

### Semana 2: Aplicações de Média Prioridade
4. **B1. Shakespeare Demo** (2-3h) — demo para apresentações
5. **B3. Expansão de Busca** (3-5h) — valor estratégico
6. **B2. Few-Shot Learner** (4-6h) — adaptação rápida

### Semana 3+: Aplicações Futuras
7. **C1-C3** — conforme necessidade e recursos

---

## 📋 Critérios de Sucesso por Aplicação

### A1. CLI de Tradução
- [ ] Comando `doxoade translate` funciona
- [ ] Suporta `--top N` e `--phrase`
- [ ] Tempo de resposta <50ms
- [ ] Documentação no README

### A2. API para Hermes
- [ ] Endpoint `query_lexical()` disponível
- [ ] Retorna traduções + sinônimos
- [ ] Cache LRU para queries frequentes
- [ ] Testes unitários >80% cobertura

### A3. Dicionário REPL
- [ ] Modo interativo funciona
- [ ] Comandos: `lookup`, `synonyms`, `coverage`
- [ ] Histórico de consultas
- [ ] Ajuda inline (`help`)

### B1. Shakespeare Demo
- [ ] Script `shakespeare-gen` executável
- [ ] Gera texto coerente (validação visual)
- [ ] Suporta `--prompt` e `--temp`
- [ ] Exemplos no README

---

## 🔗 Integração com Ecossistema Doxoade

### Hermes (Comunicação)
- **A2. API Léxica** — outros sistemas consultam o grafo
- **B3. Expansão de Busca** — Hermes expande queries com sinônimos

### Vulcan (Metalurgia Nativa)
- **C2. Híbrido BPE+Grafo** — compilar BPE em C para performance
- **Otimizações futuras** — delegar matmuls para BLAS

### Anúbis (Validação)
- **Self-tests** — cada aplicação tem contrato de saída
- **Baselines** — métricas de referência para regressão

### Dionísio (Laboratório)
- **Todas as aplicações** — documentação e experimentação
- **Incubadora** — novas ideias são testadas antes de promover

---

## 📝 Notas Finais

### Princípios
1. **Comece pelo que funciona** — tradutor simbólico é 100% confiável
2. **Valorize o ativo léxico** — 80k edges é um tesouro
3. **Integre com o ecossistema** — Hermes, Vulcan, Anúbis
4. **Documente tudo** — cada aplicação tem README + exemplos

### Armadilhas a Evitar
1. ❌ Não tentar forçar NanoGPT a fazer tradução
2. ❌ Não ignorar o grafo léxico (é o ativo mais valioso)
3. ❌ Não criar aplicações isoladas (integrar com Doxoade)
4. ❌ Não pular documentação (futuro eu agradecerá)

---

**Fim do Documento**
