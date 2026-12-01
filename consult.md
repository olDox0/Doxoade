# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-01T03:32:29.406206+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 59
- **Files in Report:** 59
- **Avg Complexity:** 18.75
- **Debt Tags:** 1

## 🏛️ God Glossary

- **Zeus**: ⚡ Kernel / Orquestrador / Root. Controla permissões e roteamento (CLI, __main__).
- **Hera**: 🦚 Consistência / Contratos / Estado. Mantém a integridade de dados inter-sistemas.
- **Poseidon**: 🌊 Streams / I/O / Caos controlável. Lida com I/O de arquivos e redes.
- **Hades**: 💀 Persistência / Arquivamento. Armazena histórico e logs profundos (banco de dados, cache).
- **Atena**: 🦉 Estratégia / Arquitetura. Define design patterns e lógica de análise profunda.
- **Ares**: ⚔️ Força Bruta / Hack. Ofensiva, scripts rígidos e de execução agressiva (segurança, check).
- **Apolo**: ☀️ Ordem / Código Limpo. Responsável por UI/UX clara no terminal (display, telemetry).
- **Ártemis**: 🏹 Ferramentas Autônomas. Espírito original do Doxoade, independência e precisão.
- **Hefesto**: 🔨 Construção / Engenharia. Build systems, compilação C/Cython (Vulcan).
- **Hermes**: 🪽 Comunicação. APIs, bridges inter-sistemas (integração, middlewares).
- **Dionísio**: 🍷 Caos Criativo. Prototipagem, laboratórios de experimentação, documentação.
- **Rá**: ☀️ Loop Principal. Fonte de energia, clock do sistema.
- **Osíris**: 🌱 Persistência e Renascimento. Snapshots e recovery.
- **Ísis**: ✨ Integração. Magia de juntar partes quebradas (Middlewares).
- **Hórus**: 🦅 Observabilidade. O olho que tudo vê (Telemetria, Chronos).
- **Ma'at**: ⚖️ Ordem e Invariantes. O que nunca pode quebrar (Asserções, auditoria).
- **Anúbis**: 🐺 Validação e Auditoria. O juiz que decide o que passa ou morre (check, security).
- **Thoth**: 📖 Linguagem e Lógica. AST Parsers, Inteligência Simbólica.
- **Set**: 🏜️ Entropia. Falhas esperadas, inputs maliciosos. O sistema maduro espera por Set.
- **Vulcan**: 🔥 Metalurgia Nativa. Compilação C/Cython de alta performance.

## 🗺️ Codebase Map

### ⚡ [Dionísio] `doxoade/commands/consult_systems/Blitz_font_expansion.md`
- **Complexity:** 39 | **Status:** stable_md
- **Functions:** 📋 BLITZPLAN — Indexação Soberana: Núcleo Python (Fase 1), 1. Diagnóstico Forense & W5H (ProDeNov §1.1), 2. O Que (What — O Corpus de Conhecimento Python), 3. Onde (Where — Topologia e Armazenamento), 4. Como (How — Pipeline de Ingestão), 5. Por Quê (Why — Vantagens Táticas Desta Abordagem), 6. Plano de Ação em 3 Fases (Tasklist), 1. Fontes Essenciais (O "Contrato" da Linguagem), Fonte 1.1: Documentação Oficial CPython (Stdlib + Language Reference), Fonte 1.2: Python Cheatsheet Completo (`gto76/python-cheatsheet`), 2. Fontes Práticas de Engenharia (O "Como Implementar"), Fonte 2.1: TheAlgorithms / Python (Seleção Cirúrgica), 3. Fontes Opcionais / Para Avaliarmos, Opção A: Documentação de Bibliotecas do Ecossistema Doxoade, Opção B: PEPs Fundamentais (Python Enhancement Proposals), 4. O que Recomendo Descartar na Fase 1 (Evitar Inchaço), Proposta de Fechamento da Lista (Fase 1), Fase 1: Chunker de Markdown e Ingestão do Cheatsheet (Fonte 1.2), Fase 2: Coleta e Parser de Código Python Puro (TheAlgorithms), Fase 3: Orquestração e Presets no CLI (`cmd_consult.py`)

````markdown
# 📋 BLITZPLAN — Indexação Soberana: Núcleo Python (Fase 1)
**Documento:** `doxoade/docs/Blitzplans/Blitzplan_Consult_Python_v1.md`  
**Conformidade:** `ProDeNov.md` (Itens 1.0 a 1.4, 2.1 e 5.6)  
**Subsistemas:** `Thoth` (Conhecimento e AST) / `Hades` (Persistência FTS5) / `Zeus` (Orquestração CLI)  
**Foco:** **Exclusivamente Python** (Standard Library, Sintaxe, Algoritmos e Idiomas)  
**Status do Doxly:** **Congelado** (o motor de busca e os docks `.lua` permanecem 100% intactos).
---
## 1. Diagnóstico Forense & W5H (ProDeNov §1.1)
| Pergunta | Definição Tática |
| :--- | :--- |
| **O quê? (What)** | Ingestão e indexação offline de um corpus Python de alta precisão (Docs oficiais da Stdlib + Algoritmos canônicos + Cheatsheet de sintaxe moderna). |
| **Onde? (Where)** | No banco SQLite existente `~/.doxoade/consult_docs_fts5.db` na tabela `docs_fts`, consumido pelo CLI `doxoade consult` e renderizado no Doxly/Lite XL sem alterações no frontend. |
| **Por quê? (Why)** | O Python é a espinha dorsal do Doxoade e das ferramentas do desenvolvedor. Validar o pipeline de busca apenas com Python primeiro evita ruído de múltiplos schemas (C, Asm) e garante que o banco fique leve (< 100MB) e ultra-rápido em máquinas modestas. |
| **Como? (How)** | Via ingestão direta de fontes estruturadas (HTML higienizado da documentação oficial e Markdown fatiado), usando streaming HTTP/disco sem clonar históricos `.git`. |
| **Quanto? (Cost/Impact)** | **Espaço em disco:** < 80MB (banco final FTS5 compactado).<br>**RAM em pico de ingestão:** < 120MB (em lotes de 1.000 transações WAL).<br>**Tempo de consulta:** < 15ms por termo. |
| **Quem? (Who)** | Subsistema `Hades` (gravação em lote) e `Thoth` (tokenização e higienização de texto). |
---
## 2. O Que (What — O Corpus de Conhecimento Python)
Para a Fase 1, limitamos a base em **3 camadas complementares**, eliminando redundâncias:
```
┌────────────────────────────────────────────────────────────────────────┐
│                      CORPUS PYTHON FASE 1 (< 80MB)                     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
         ┌──────────────────────────┼──────────────────────────┐
         ▼                          ▼                          ▼
┌──────────────────┐      ┌──────────────────┐       ┌──────────────────┐
│  CAMADA 1: STDLIB│      │CAMADA 2: SYNTAX  │       │CAMADA 3: ALGO    │
│  (Contrato Oficial)     │ (Cheatsheet/Guia)│       │ (Como Implementar)
├──────────────────┤      ├──────────────────┤       ├──────────────────┤
│ • Biblioteca CPython    │ • python-cheatsheet      │ • TheAlgorithms  │
│ • Built-ins & Tipos     │ • Idiomas Python 3.12+   │   (Python puro)  │
│ • asyncio, socket, os   │ • Type Hints, Decors,    │ • Estruturas de  │
│ • ctypes, sys, gc       │   Context Managers       │   dados e grafos │
└──────────────────┘      └──────────────────┘       └──────────────────┘
```
1. **Camada 1 — Referência Oficial CPython (Stdlib & Built-ins):**
   * *Origem:* Pacote oficial HTML compactado do CPython (apenas as seções `library/`, `reference/` e `c-api/` básica).
   * *Propósito:* Resposta definitiva sobre argumentos de funções, exceções lançadas e comportamento nativo.
2. **Camada 2 — Dicionário de Sintaxe Rápida (Python Cheatsheet):**
   * *Origem:* Repositório `gto76/python-cheatsheet` (Markdown).
   * *Propósito:* Snippets rápidos e práticos para consulta imediata no painel lateral do Doxly durante a codificação.
3. **Camada 3 — Algoritmos Canônicos (TheAlgorithms/Python):**
   * *Origem:* Seleção cirúrgica de `sorts/`, `data_structures/`, `searches/` e `maths/`.
   * *Propósito:* Exemplos reais de implementação para consulta de lógica pura sem internet.
---
## 3. Onde (Where — Topologia e Armazenamento)
* **Diretório Temporário de Extração:**  
  `~/.doxoade/consult/cache/python/` (usado apenas durante o download/descompactação e purgado logo em seguida).
* **Banco de Dados FTS5 (Persistência Hades):**  
  `~/.doxoade/consult_docs_fts5.db`  
  * Tabela virtual FTS5: `docs_fts(path UNINDEXED, title, content, tokenize='porter unicode61')`
* **Padronização da Coluna `path`:**  
  Para manter o resultado limpo no dock do Doxly, cada registro seguirá uma URI semântica:
  * `python/stdlib/asyncio.events`
  * `python/syntax/context_managers`
  * `python/algo/data_structures/binary_tree`
---
## 4. Como (How — Pipeline de Ingestão)
Para evitar consumo excessivo de memória RAM em máquinas como o Celeron N2808:
1. **Download em Stream (Zero Git Clone):**
   * Em vez de `git clone` (que baixa centenas de megabytes de `.git`), o sistema fará o download do arquivo `.zip`/tarball do release limpo ou via API direta do GitHub/Python.org.
2. **Parser Incremental de Chunks:**
   * Páginas HTML gigantescas (como `asyncio.html`) não são jogadas como um bloco monolítico.
   * O parser fatia por cabeçalhos `<h1>`, `<h2>` e blocos `<dl><dt>` (definições de funções/classes). Cada função vira um documento autônomo no FTS5.
   * *Benefício no Doxly:* Quando você pesquisar `create_task`, o snippet mostrará exatamente a assinatura de `asyncio.create_task()` e sua descrição, e não uma página genérica de 200KB.
3. **Comando de Invocação:**
   Criaremos uma receita de ingestão acionável em uma única linha:
   ```bash
   doxoade consult ingest --preset python-core
   ```
---
## 5. Por Quê (Why — Vantagens Táticas Desta Abordagem)
1. **Anti-Fragmentação:** Começar por C ou Assembly agora forçaria a lidar com manpages do GCC, headers POSIX e sintaxes de compilador antes de consolidar a granularidade do banco.
2. **Impacto Imediato no Doxly:** O desenvolvedor ganha instantaneamente um "Copilot Offline" para Python: abriu o Doxly, apertou a tecla de busca do dock, e a biblioteca inteira do Python 3.12 está disponível com busca instantânea.
3. **Blindagem de Memória:** Mantém a promessa do ProDeNov de rodar com conforto em 4GB de RAM sem concorrer com a execução dos scripts.
---
## 6. Plano de Ação em 3 Fases (Tasklist)
```
[Fase 1: Coleta & Higienização]
   ├── T1.1: Baixar e extrair o HTML da documentação oficial Python (stdlib) sem o .git.
   ├── T1.2: Baixar os Markdowns do python-cheatsheet e pastas selecionadas do TheAlgorithms.
   └── T1.3: Higienizar tags HTML e converter tabelas para texto limpo/Markdown.
[Fase 2: Fatiamento & Ingestão no Hades]
   ├── T2.1: Implementar o chunker por símbolo (fatiar por classe/função).
   ├── T2.2: Gravar no SQLite em lotes de 1.000 entradas com PRAGMA synchronous = OFF temporário.
   └── T2.3: Executar 'optimize' no índice FTS5 ao final do processo.
[Fase 3: Teste de Fogo no Terminal e no Doxly]
   ├── T3.1: Teste CLI: 'doxoade consult search "socket non-blocking"'.
   ├── T3.2: Teste CLI: 'doxoade consult read python/stdlib/json'.
   └── T3.3: Abrir o Doxly e verificar a renderização visual nos docks Lua (08_pot_panel e 18_search_results_dock).
```
---
### 1. Fontes Essenciais (O "Contrato" da Linguagem)
#### Fonte 1.1: Documentação Oficial CPython (Stdlib + Language Reference)
* **O que extrair:**
  * `Doc/library/*.html` (Toda a biblioteca padrão: `asyncio`, `socket`, `ctypes`, `threading`, `multiprocessing`, `sqlite3`, `struct`, `os`, `sys`, etc.).
  * `Doc/reference/*.html` (Modelo de dados, métodos mágicos dunder `__enter__`, `__exit__`, `__getitem__`, execução de bytecode).
* **Por que é vital:** É a fonte primária e incontestável para quem está criando ferramentas de sistema (como o próprio Doxoade).
* **Tamanho bruto:** ~15 MB compactado (.zip) / ~45 MB HTML puro.
* **Tamanho no FTS5:** ~25 a 30 MB (após remover cabeçalhos/rodapés/tags visuais e fatiar por função).
* **Como obter sem Git:** Download direto do arquivo HTML distribuído oficialmente pela PSF:
  `https://docs.python.org/3/archives/python-3.12.8-docs-html.zip` (ou versão estável alvo).
---
#### Fonte 1.2: Python Cheatsheet Completo (`gto76/python-cheatsheet`)
* **O que extrair:** O arquivo único em Markdown com cheatsheet abrangente cobrindo:
  * Geradores, Decorators, Context Managers, Metaclasses.
  * Regex avançado, Manipulação de Bytes (`bytes`, `bytearray`, `memoryview`).
  * `dataclasses`, `typing` (Generics, TypeVar, Protocol), `itertools`, `functools`.
* **Por que é vital:** Dá respostas instantâneas de 3 a 10 linhas. Se você estiver no Doxly e esquecer como tipar um `@contextmanager` ou como usar `struct.unpack`, a resposta vem no primeiro snippet sem você ter que ler 3 páginas de documentação.
* **Tamanho bruto:** ~250 KB (Markdown puro).
* **Tamanho no FTS5:** ~300 KB.
* **Como obter:** Raw direto do GitHub via HTTP GET.
---
### 2. Fontes Práticas de Engenharia (O "Como Implementar")
#### Fonte 2.1: TheAlgorithms / Python (Seleção Cirúrgica)
* **O que extrair:** **Apenas** os diretórios de estruturas e algoritmos fundamentais:
  * `data_structures/` (Árvores AVL/B-Tree, Heap/Priority Queue, Ring Buffer, Trie, Grafos).
  * `searches/` e `sorts/` (Busca binária, ordenações fundamentais).
  * `ciphers/` e `hashes/` (Lógicas de checksum, sha256 puro, xor).
* **Por que é vital:** No desenvolvimento offline de ferramentas ou compiladores, muitas vezes você precisa implementar uma fila circular com lock ou uma árvore de busca sem poder rodar `pip install`.
* **Tamanho bruto:** ~4 MB (somente os arquivos `.py` dessas pastas, sem históricos e sem testes pesados).
* **Tamanho no FTS5:** ~5 MB (código limpo com docstrings).
* **Como obter:** Download do ZIP da tag principal do repositório, filtrando apenas as pastas de interesse durante a extração.
---
### 3. Fontes Opcionais / Para Avaliarmos
#### Opção A: Documentação de Bibliotecas do Ecossistema Doxoade
O Doxoade usa fortemente três bibliotecas externas fundamentais em seu ecossistema:
1. `Click` (CLI / Argument parsing).
2. `Rich` (Renderização de terminal, tabelas, progress bars).
3. `Pytest` (Testes e assertivas).
> **Pergunta:** Vale a pena incluir a documentação de referência dessas 3 bibliotecas já nesta Fase 1, ou mantemos estritamente a biblioteca padrão do Python?
> *Impacto:* Acrescentaria apenas ~5 a 8 MB ao banco.
#### Opção B: PEPs Fundamentais (Python Enhancement Proposals)
Não baixar todas as 700 PEPs, mas incluir apenas as que definem a arquitetura do Python moderno:
* PEP 8 (Style Guide), PEP 257 (Docstrings).
* PEP 484 / 526 / 544 (Type Hints & Protocols).
* PEP 572 (Assignment Expressions `:=`).
* PEP 634 / 635 / 636 (Structural Pattern Matching).
---
### 4. O que Recomendo Descartar na Fase 1 (Evitar Inchaço)
1. **Livros para Iniciantes ("A Byte of Python", "Automate the Boring Stuff"):**
   * *Motivo:* Focam em conceitos elementares (*o que é print*, *o que é if/else*), que geram falso-positivos em buscas avançadas e não agregam valor a quem está arquitetando sistemas.
2. **CodeSearchNet / The Stack:**
   * *Motivo:* São datasets na casa de gigabytes/terabytes voltados para treinar redes neurais do zero. Tentar colocar isso no SQLite FTS5 de uma máquina modesta vai travar a indexação e estourar o disco.
3. **PEPs históricas ou rejeitadas:**
   * *Motivo:* Discussões de 2003 sobre sintaxes obsoletas que só ocupam espaço.
---
### Proposta de Fechamento da Lista (Fase 1)
Se você concordar, nosso "pacote ouro" da Fase 1 terá:
| # | Fonte | Formato de Origem | Volume FTS5 Estimado |
|---|---|---|---|
| **1** | **CPython 3.12+ Stdlib & Reference** | HTML Oficial (Docs PSF) | ~30 MB |
| **2** | **Python Cheatsheet** | Markdown | ~0.3 MB |
| **3** | **TheAlgorithms (Estruturas & Algoritmos Core)** | Arquivos `.py` selecionados | ~5 MB |
| **4** | *(Opcional)* **Click + Rich Docs** | HTML/Markdown | ~5 MB |
| **Total** | | | **~35 a 40 MB** |
---
### Fase 1: Chunker de Markdown e Ingestão do Cheatsheet (Fonte 1.2)
O objetivo desta fase é ensinar o `consult` a fatiar documentos Markdown estruturados.
* **O que construir:**
  * Um parser de seções Markdown no `dataset_ingestor.py` que reconhece cabeçalhos (`#`, `##`, `###`).
  * Em vez de tentar ler JSON, ele detecta se a fonte é `.md` ou Markdown.
  * Cada tópico do cheatsheet (ex: *Decorators*, *Generators*, *Itertools*, *Dataclasses*, *Context Managers*) se torna um registro independente no `docs_fts`.
* **Identificação na busca:**
  * `path`: `python/cheatsheet/<secao>` (ex: `python/cheatsheet/context_managers`)
  * `title`: `Python Cheatsheet — Context Managers`
  * `content`: o código e explicação do bloco.
* **Critério de Sucesso:**
  * Executar `doxoade consult ingest cheatsheet`.
  * Rodar `doxoade consult search "lru_cache"` ou `"dataclass"` e ver o snippet pronto com exemplo.
---
### Fase 2: Coleta e Parser de Código Python Puro (TheAlgorithms)
O objetivo desta fase é ingerir implementações canônicas de algoritmos sem clonar o repositório Git inteiro.
* **O que construir:**
  * Um extrator de arquivos `.py` direcionado (via download de arquivo ZIP do branch principal ou tarball).
  * Filtro estrito de pastas para não inchar o banco:
    * `data_structures/` (árvores, heaps, filas, grafos, buffers).
    * `searches/` e `sorts/` (busca binária, ordenações clássicas).
    * `ciphers/` e `hashes/` (implementações puras de hashing/criptografia).
  * Um parser de módulos `.py` que extrai:
    * O nome do arquivo/módulo como título.
    * A docstring do topo como resumo.
    * As funções/classes com suas assinaturas e lógica.
* **Identificação na busca:**
  * `path`: `python/algorithms/data_structures/trie`
  * `title`: `Algoritmo: Trie (Prefix Tree)`
* **Critério de Sucesso:**
  * Executar `doxoade consult ingest algorithms`.
  * Rodar `doxoade consult search "binary search tree"` e ver a implementação funcional.
---
### Fase 3: Orquestração e Presets no CLI (`cmd_consult.py`)
Unificar o pipeline para que o desenvolvedor (ou uma nova máquina clonada) sincronize tudo com facilidade.
* **Comandos integrados:**
  ```bash
  # Ingestão granular
  doxoade consult ingest cheatsheet
  doxoade consult ingest algorithms
  # Ingestão de todo o pacote da Fase 1
  doxoade consult ingest --preset python-core
  ```
* **Otimização Hades ao final:**
  * Disparo automático de `INSERT INTO docs_fts(docs_fts) VALUES('optimize');` para compactar os segmentos FTS5 e reconstruir os índices WAL.
---
### Fase 4: Teste de Integridade & Validação Doxly (Zero Impacto Visual)
Garantir que a ingestão não quebre a experiência do Doxly/Lite XL:
1. **Validação do Output Lua:**
   * Testar `doxoade consult search --lua "asyncio"` e verificar se o JSON/Lua gerado bate perfeitamente com o esperado pelo `18_search_results_dock.lua`.
2. **Validação do Output Markdown:**
   * Testar `doxoade consult search --md "binary search"` e verificar o layout do `08_pot_panel.lua`.
3. **Telemetria com o ShadowProfiler:**
   * Executar com `-P` (`doxoade consult search -P "heap"`) para garantir que o consumo de memória durante as buscas permaneça em patamares baixos (< 25MB) e tempo de busca < 10ms.
---
# 📜 RIT — REGISTRO DE INTENÇÃO TÉCNICA
**Identificador:** `RIT-CONSULT-001`  
**Título:** Motor de Chunking Markdown & Ingestão do Cheatsheet Python  
**Fase:** 1 de 4 (Corpus Soberano Python)  
**Data:** 15/10/2026  
**Subsistemas:** `Thoth` (Chunking & Parsing Semântico) / `Hades` (Persistência FTS5) / `Zeus` (CLI)  
**Conformidade:** `ProDeNov.md` (§1.1, §1.2, §2.1) — Limite de RAM < 120MB, Zero dependências externas  
---
### 1. Diagnóstico da Falha & Motivação
#### Estado Atual
O subsistema `consult` possui o comando `doxoade consult ingest cheatsheet` mapeado para a URL do repositório `gto76/python-cheatsheet` (`README.md`). Contudo, o método `_process_and_index()` em `dataset_ingestor.py` foi construído com a premissa exclusiva de arquivos **JSONL**:
```python
# Trecho atual de dataset_ingestor.py:
for line_num, line in enumerate(f, 1):
    try:
        data = json.loads(line)  # <-- FALHA CRÍTICA: Arquivo .md gera JSONDecodeError em 100% das linhas!
```
#### Consequência
Qualquer tentativa de ingerir documentação em Markdown resulta em `JSONDecodeError` contínuo, descartando todo o conteúdo e deixando o banco vazio (`0 registros adicionados, N linhas inválidas ignoradas`).
---
### 2. Escopo da Intervenção
#### O que ENTRA no escopo:
1. **Detecção Inteligente de Formato:** O `dataset_ingestor.py` identificará se a fonte é **JSONL** (legado mantido) ou **Markdown** (`.md` ou cabeçalhos `#`).
2. **Parser Semântico de Markdown por Chunks:**
   * Fatiamento por cabeçalhos de níveis 2 e 3 (`##` e `###`).
   * Manutenção de blocos de código (` ```python ... ``` `) íntegros dentro de cada seção correspondente.
   * Geração de slugs limpos para a coluna `path` (ex: `python/cheatsheet/context_managers`).
3. **Padronização de Títulos e Metadados:**
   * Título composto: `Python Cheatsheet — <Nome da Seção>`.
4. **Persistência Hades Otimizada:**
   * Gravação em lote (*batch insert*) com transação atômica.
   * Execução de `optimize` no índice FTS5 ao término da ingestão.
#### O que NÃO ENTRA no escopo:
* Alterações no frontend Lua do Doxly (`08_pot_panel.lua` e `18_search_results_dock.lua` permanecem congelados).
* Ingestão de repositórios de algoritmos em C ou `.py` (reservado para a Fase 2 - TheAlgorithms).
* Instalação de bibliotecas externas (parsers como `markdown2` ou `mistune` são **proibidos**; usaremos regex puro da biblioteca padrão).
---
### 3. Design da Arquitetura & Algoritmo Proposto
#### Fluxo do Pipeline (Fase 1):
```
┌───────────────────────────────┐
│  Fonte (Local ou HTTP Stream) │ ➔ https://raw.githubusercontent.com/.../README.md
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│     Format Detector & Read    │ ➔ Identifica se é JSONL ou Markdown
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│      Markdown Chunker         │ ➔ Fatia em seções (H2 / H3)
│   (Regex / State-Machine)     │   Preserva fences ```code```
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│   Tuplas (path, title, body)  │ ➔ path: "python/cheatsheet/regex"
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│  Hades Batch Ingest (FTS5)    │ ➔ docs_fts (INSERT em lote) + PRAGMA WAL
└───────────────────────────────┘
```
#### Regras do Algoritmo de Fatiamento (Chunker):
* **Início de Chunk:** Ocorre ao encontrar `^#{1,3}\s+(.+)`.
* **Slugificação:** O título da seção é convertido para minúsculas, caracteres especiais removidos e espaços substituídos por underscores (ex: `## Context Manager` ➔ `context_manager`).
* **Conteúdo Mínimo:** Seções vazias ou sumários (índices com links do tipo `[TOC]`) são descartados para não sujar o banco de busca.
* **Corpo do Documento:** Contém a explicação teórica daquela seção acompanhada de seus blocos de código de exemplo intactos.
---
### 4. Arquivos Impactados
| Arquivo | Ação | Responsabilidade |
| :--- | :--- | :--- |
| `doxoade/commands/consult_systems/dataset_ingestor.py` | **Refatoração** | Adicionar `_is_markdown()`, `_chunk_markdown()` e bifurcar o processamento no `_process_and_index()`. |
| `doxoade/commands/consult_systems/cmd_consult.py` | **Ajuste Menor** | Garantir que o comando `ingest` aceite presets de forma transparente e acione o profiler de telemetria. |
---
### 5. Critérios de Aceite & Checklist de Homologação (DoD)
- [ ] **CA-1 (Zero Erro de Sintaxe):** O `dataset_ingestor.py` processa o arquivo `README.md` completo do Cheatsheet sem disparar `JSONDecodeError`.
- [ ] **CA-2 (Densidade de Dados):** O banco `consult_docs_fts5.db` recebe entre **30 e 60 seções atômicas** de alta qualidade.
- [ ] **CA-3 (Qualidade de Busca):**
  * `doxoade consult search "dataclass"` retorna o bloco de Dataclasses com snippet de código funcional.
  * `doxoade consult search "lru_cache"` retorna o bloco de Memoization/Decorators.
- [ ] **CA-4 (Compatibilidade Doxly):**
  * `doxoade consult search --lua "context manager"` gera tabela Lua sintaticamente válida.
  * `doxoade consult search --md "decorators"` gera Markdown renderizável no painel lateral.
- [ ] **CA-5 (Anti-Inchaço):** O arquivo de banco não deve crescer mais do que **2 MB** após esta fase.
---
### A Prioridade é o python basico, assim erros comuns de syntax e contratos são resolvidos pelo usuario ou pelo brunnr
- Cat 1. python basico
  * A Byte of Python  * 
  * Automate the Boring Stuff  * 
  * PY4E  * 
  * DevDocs Scraped Reference  * 
  * TheAlgorithms  * 
  * https://github.com/asabeneh/30-days-of-python  * 
- Cat 2. desenvolvimento python avançado
  * Python Design Patterns  * 
  * PEP  * 
  * Cosmic python  * 
  * 30 Seconds of Python  * 
  * Python std libs  * 
  * Typeshed Stdlib Stubs  * 
- Cat 3. automação
  * Click  * 
  * Rich  * 
  * Pytest  * 
  * Unittest  * 
- Cat 4. Outrem
  * https://github.com/Asabeneh/10-days-of-git-and-github  * 
  * https://github.com/fernandofeltrin/PYTHON  * 
---
Sistema de render de markdown e PDF para o litexl.
fontes que podem ser procesadas.
https://github.com/EbookFoundation/free-programming-books/blob/main/books/free-programming-books-pt_BR.md#python
https://github.com/vinta/awesome-python/tree/master
---
dados uteis:
batch(windows)
bash/shell
engenharia reversa
lua
computação e eng. sistemas
https://github.com/codecrafters-io/build-your-own-x
https://github.com/trekhleb/
````

### ⚡ [Dionísio] `doxoade/commands/consult_systems/answer_composer.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** __init__, detect_intent, select_fragments, compose, render_markdown

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
from typing import List, Dict, Optional, Tuple
from pathlib import Path
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
class AnswerComposer:
    INTENT_DEFINITION = "definition"      
    INTENT_EXAMPLE = "example"            
    INTENT_COMPARISON = "comparison"      
    INTENT_TROUBLESHOOT = "troubleshoot"  
    INTENT_EXPLORATION = "exploration"    
    INTENT_MARKERS: Dict[str, List[str]] = {
        INTENT_DEFINITION: ['o que é', 'o que sao', 'what is', 'define', 'definição', 'conceito'],
        INTENT_EXAMPLE: ['como usar', 'como fazer', 'how to', 'exemplo', 'example', 'snippet', 'uso'],
        INTENT_COMPARISON: [' vs ', 'versus', 'diferença', 'difference', 'comparar', 'ou '],
        INTENT_TROUBLESHOOT: ['erro', 'error', 'por que', 'why', 'traceback', 'exception', 'falha', 'bug'],
        INTENT_EXPLORATION: ['aprender', 'learn', 'guia', 'guide', 'tutorial', 'introdução'],
    }
    def __init__(self):
        self.intent: str = self.INTENT_EXPLORATION
        self.level: str = 'intermediate'
    def detect_intent(self, query: str) -> str:
        raise NotImplementedError(
            "AnswerComposer.detect_intent() será implementado na Fase 6 do Consult 2.0"
        )
    def select_fragments(self, fts_results: List[Tuple[str, str, str]],
                         intent: str, limit: int = 5) -> List[Dict[str, str]]:
        raise NotImplementedError(
            "AnswerComposer.select_fragments() será implementado na Fase 6"
        )
    def compose(self, query: str,
                fts_results: List[Tuple[str, str, str]],
                related_docs: Optional[List[Tuple[str, float]]] = None) -> Dict[str, any]:
        raise NotImplementedError(
            "AnswerComposer.compose() será implementado na Fase 6 do Consult 2.0"
        )
    def render_markdown(self, answer: Dict[str, any]) -> str:
        raise NotImplementedError(
            "AnswerComposer.render_markdown() será implementado na Fase 6"
        )
if __name__ == "__main__":
    print("🧠 AnswerComposer — Placeholder da Fase 6")
    print("=" * 60)
    composer = AnswerComposer()
    print("✓ AnswerComposer instanciado com sucesso")
    print(f"  Intenções reconhecidas: {len(composer.INTENT_MARKERS)}")
    try:
        composer.detect_intent("como usar decorador")
        print("✗ detect_intent() deveria levantar NotImplementedError")
    except NotImplementedError: print("✓ detect_intent() levanta NotImplementedError conforme esperado")
    try:
        composer.compose("async", [])
        print("✗ compose() deveria levantar NotImplementedError")
    except NotImplementedError: print("✓ compose() levanta NotImplementedError conforme esperado")
    print("=" * 60)
    print("🟡 Placeholder funcional — aguardando implementação na Fase 6")
```

### ⚡ [Dionísio] `doxoade/commands/consult_systems/blitz_err_fonts.md`
- **Complexity:** 30 | **Status:** stable_md
- **Functions:** 📜 BLITZPLAN — EXPANSÃO DO CONSULT (ERROS + VERSÕES) E CTROL+F NO LEITOR, 1. Diagnóstico W5H, 2. Estado Atual vs. Lacunas (verificado no código), 3. Fontes Propostas (4 buckets, priorizadas por ROI), 🟥 BUCKET A — Diagnóstico C (o que estava em branco) — **prioridade máxima**, 🟧 BUCKET B — Diagnóstico Python (erros + versões), 🟨 BUCKET C — Sanitizers e UB (análise de runtime C), 🟩 BUCKET D — Fundamento C (para fechar o ciclo), 4. Plano Técnico — Implementação, 4.1 Ajustes cirúrgicos (10 min, sem novo converter), 4.2 Novos converters (5 arquivos), 4.3 Integração com `cmd_ingest`, 5. Plano Ctrl+F no Leitor de Docs (`08_pot_panel.lua`), 5.1 Diagnóstico, 5.2 Estratégia — Mini-search local (Plano A), 5.3 Fallback (Plano B) — se o cálculo de offset der erro, 5.4 Plano C — desistir do mini-search se `< 30ms` não bater, 6. Budget de Tamanho e Priorização, 6.1 DB projetado pós-Fase 2, 6.2 Priorização sugerida

````markdown
# 📜 BLITZPLAN — EXPANSÃO DO CONSULT (ERROS + VERSÕES) E CTROL+F NO LEITOR
**Protocolo:** ProDeNov 1.2.1 | PASC-6.1 | W5H
**Subsistemas:** Thoth (chunking) · Hades (FTS5) · Anúbis (auditoria de fontes) · Apolo (UI do reader)
**Foco:** (1) Ingestão de fontes práticas de **erros comuns Python/C** e **mudanças entre versões**; (2) corrigir **Ctrl+F** no `ConsultDocReaderView` (`08_pot_panel.lua`).
---
## 1. Diagnóstico W5H
| Pergunta | Definição Tática |
|:---|:---|
| **O quê?** | Adicionar ~8 fontes de alta densidade em erros/versões (Python + C) ao FTS5 existente, sem inflar o banco. Corrigir busca interna no leitor de docs (Ctrl+F/F3 hoje é no-op). |
| **Onde?** | `doxoade/commands/consult_systems/converters/` (novos converters), `cmd_consult.py` (registry), `doc_indexer.py` (prioridades), `template/08_pot_panel.lua` (Ctrl+F). |
| **Por quê?** | Hoje você pesquisa **contrato de linguagem** (cheatsheet, PEPs, livros), mas **não** pesquisa "por que `-Werror=implicit-function-declaration` virou erro no GCC 14", "o que o 3.12 removeu", "como diagnosticar `double free`". O `consult` não é útil para **resolver** — só para **aprender**. |
| **Como?** | Novos converters seguindo `BaseCanonicalConverter`. Chunker Markdown/HTML reaproveitando o que já existe (`cheatsheet_converter` e `doc_indexer.html_to_markdown`). Paths semânticos com versão embutida (`c/gcc/porting/gcc-14`, `python/whatsnew/3.12`). |
| **Quanto?** | **+~15 MB** no DB (de ~35 para ~50 MB). Ingestão < 5 min. RAM pico < 80 MB. |
| **Quem?** | Thoth (chunker) · Hades (FTS5 batch) · Anúbis (validação de amostras por query) · Apolo (Ctrl+F). |
---
## 2. Estado Atual vs. Lacunas (verificado no código)
**Já existe (14 fontes):** cheatsheet · byte_of_python · 30days · py4e · the_algorithms · automate · peps · cosmic · patterns · typeshed · automation · git · 30seconds · ecosystem
**Já indexado mas DEPRIORIZADO** (via `doc_indexer.py: CASE WHEN`):
- `whatsnew/%` → prioridade **9** (a mais baixa) — mas é *exatamente* o que você quer
- `deprecations.html` → cai em `ELSE 5`
- `library/exceptions.html` → já entra por `library/%`
**Faltando por completo:**
- ❌ Nenhum material sobre **C** no DB
- ❌ Nenhuma **referência de diagnóstico de compilador** (GCC/Clang)
- ❌ Nenhuma referência cruzada de **porting entre versões** (GCC, Python)
- ❌ Nenhuma referência de **linters/tipos** (mypy, ruff)
---
## 3. Fontes Propostas (4 buckets, priorizadas por ROI)
### 🟥 BUCKET A — Diagnóstico C (o que estava em branco) — **prioridade máxima**
| # | Fonte | URL / origem | Formato | Chunking | Volume DB |
|:-:|:--|:--|:-:|:--|:-:|
| A1 | **Clang Diagnostics Reference** | `raw.githubusercontent.com/llvm/llvm-project/main/clang/docs/DiagnosticsReference.md` | MD único (~500 KB) | por `### ` (cada `-Wxxx`) | ~700 KB |
| A2 | **GCC Diagnostics** (subset) | `gcc.gnu.org/onlinedocs/gcc-XX/gcc-html.tar.gz` → filtrar `Diagnostics.html`, `Invoking-GCC.html`, `Warning-Options.html` | HTML | por `<h3>`/`<h4>` | ~2.5 MB |
| A3 | **GCC Porting per version** | `gcc.gnu.org/gcc-XX/changes.html` + `gcc-XX/porting_to.html` (13, 14, 15, 16, 17 se houver) | HTML | 1 doc por versão | ~400 KB |
| A4 | **cppreference C** | `github.com/PeterFeicht/cppreference-doc` (zip HTML, ou scrape `en/c/` via sitemap) | HTML | por página | ~6 MB |
**Uso típico pós-ingestão:**
- `consult search "implicit function declaration"` → A1 + A3 + A4
- `consult search "undefined reference to"` → A1 (linker) + A4
- `consult read c/gcc/porting/gcc-14` → toda a página "Porting to GCC 14"
- `consult search "strict aliasing gcc 13 vs 17"` → A3 (13, 14, 15, 16, 17 lado a lado)
### 🟧 BUCKET B — Diagnóstico Python (erros + versões)
| # | Fonte | Origem | Formato | Chunking | Volume |
|:-:|:--|:--|:-:|:--|:-:|
| B1 | **What's New 3.10–3.14** | CPython docs zip (`whatsnew/N.N.html`) — **já no DB, só boost de prioridade** | HTML | já fatiado | 0 KB novo |
| B2 | **Deprecations** | `docs.python.org/3/deprecations/` — idem boost | HTML | já fatiado | 0 KB novo |
| B3 | **PEPs version-related** (extensão) | Adicionar: **3151** (OS exceptions), **3155** (qualnames em traceback), **657** (fine-grained traceback), **654** (traceback exception groups), **678** (PEP em warning), **691** (JSON in pyproject) | HTML | já existe o converter | ~250 KB |
| B4 | **mypy error code list** | `mypy.readthedocs.io/en/stable/error_code_list.html` + `error_code_list2.html` | HTML | por `##` | ~400 KB |
| B5 | **Ruff rules index** | `docs.astral.sh/ruff/rules/` — ~700 regras, 1 página cada | HTML | por página | ~3 MB |
| B6 | **pyupgrade README + 2to3** | `github.com/asottile/pyupgrade` README.md + `docs.python.org/3/library/2to3.html` | MD/HTML | 2 docs | ~150 KB |
**Uso típico:**
- `consult search "deprecation distutils 3.12"` → B1
- `consult search "AttributeError NoneType object has no attribute"` → B1 + B4
- `consult search "TID ruff"` → B5
- `consult search "PEP 657 traceback"` → B3
### 🟨 BUCKET C — Sanitizers e UB (análise de runtime C)
| # | Fonte | Origem | Formato | Volume |
|:-:|:--|:--|:-:|:-:|
| C1 | **UBSan** | `clang.llvm.org/docs/UndefinedBehaviorSanitizer.html` | HTML 1pg | ~100 KB |
| C2 | **ASan** | `clang.llvm.org/docs/AddressSanitizer.html` | HTML 1pg | ~100 KB |
| C3 | **MSan** | `clang.llvm.org/docs/MemorySanitizer.html` | HTML 1pg | ~80 KB |
**Uso:** `consult search "heap-use-after-free asan"`, `consult search "double free asan"`.
### 🟩 BUCKET D — Fundamento C (para fechar o ciclo)
| # | Fonte | Origem | Formato | Volume |
|:-:|:--|:--|:-:|:-:|
| D1 | **Modern C** (Jens Gustedt, free) | `icube.u-strasbg.fr/~jgustedt/modern-c/modern-c.pdf` (ou `hal.science/hal-02383654`) | PDF → md | ~1 MB (chunk por capítulo) |
| D2 | **C Standard drafts** (opcional) | N2176 (C17), N3096 (C23 draft) — `open-std.org/jtc1/sc22/wg14/www/docs/` | PDF | ~500 KB (só notas de mudança) |
---
## 4. Plano Técnico — Implementação
### 4.1 Ajustes cirúrgicos (10 min, sem novo converter)
**`doc_indexer.py` — subir prioridade de versão/deprecação:**
```python
-- ANTES:
WHEN path LIKE 'whatsnew/%' THEN 9
WHEN path LIKE 'using/%'    THEN 8
-- DEPOIS (versão vira prioridade 2, igual a tutorial/library):
WHEN path LIKE 'whatsnew/%'            THEN 2
WHEN path LIKE 'deprecations%'         THEN 2
WHEN path LIKE 'reference/%'           THEN 2
```
**`cmd_consult.py::_get_converter_registry()`** — só adicionar entradas conforme converters forem criados.
**`peps_converter.py::PEPS`** — adicionar as 6 PEPs (3151, 3155, 657, 654, 678, 691).
### 4.2 Novos converters (5 arquivos)
Todos seguem o padrão `BaseCanonicalConverter`. Paths propostos:
```
c/clang/diag/<flag_name>            (A1 chunkado por ###)
c/gcc/manual/<secao>                (A2)
c/gcc/porting/gcc-13                (A3, um doc por versão)
c/gcc/porting/gcc-14
c/gcc/porting/gcc-15
c/gcc/porting/gcc-16
c/gcc/porting/gcc-17
c/cppreference/<area>/<symbol>      (A4)
c/sanitizer/ubsan                   (C1)
c/sanitizer/asan                    (C2)
c/sanitizer/msan                    (C3)
c/books/modern_c/<chapter>          (D1)
python/mypy/codes/<code>            (B4)
python/ruff/rules/<code>            (B5)
python/migration/pyupgrade          (B6)
python/migration/2to3               (B6)
```
Cada converter precisa:
1. `category = "c_diagnostics"` (ou `"c_cppreference"`, `"python_linters"` etc.)
2. `canonical_filename = "<name>.jsonl"`
3. Implementar `convert(self, source_url=None) -> Path`
4. Extrair `keywords` (reutiliza `BaseCanonicalConverter.extract_keywords`)
**Destaques de implementação:**
- **A1 (Clang DiagnosticsReference)** — o mais fácil e mais valioso. Um único GET de `raw.githubusercontent.com`. Chunking por `### `:
  ```python
  # Cada seção começa com "### -W<flag>" ou "### -W<flag><sub>"
  # O título é a flag; o corpo é a explicação + exemplos.
  # Path: c/clang/diag/Wimplicit_function_declaration
  ```
  Volume estimado de chunks: ~400 (todas as flags de C e C++). Filtrar `C++ only` para ficar em ~250 chunks.
- **A3 (GCC Porting)** — ouro para sua dúvida direta "gcc 13 vs 17". Cada `porting_to.html` tem seções `## C language issues` com bullets curtos e diretos. Chunking 1 doc por versão (não por seção) — porque a comparação entre versões fica trivial:
  ```python
  # Path: c/gcc/porting/gcc-13  (title: "Porting to GCC 13 - Issues")
  # Path: c/gcc/porting/gcc-14  (title: "Porting to GCC 14 - Issues")
  # search "implicit function declaration" → retorna gcc-13 e gcc-14
  ```
  Se o `porting_to.html` de uma versão não existir (13 tem; 14 tem; 15 começou a ter), fallback para `changes.html` filtrado (só a seção "Caveats/Porting").
- **A4 (cppreference)** — tenta o `cppreference-doc` zip primeiro (offline); se estiver desatualizado ou ausente, Plano B é scrape via sitemap. **Filtrar só `en/c/`** (não `en/cpp/`) para poupar volume.
- **A2 (GCC manual)** — do tarball `gcc-XX.Y.Z/gcc-html.tar.gz` (~3 MB), extrair **apenas**:
  ```
  Invoking-GCC.html
  Warning-Options.html
  Diagnostics.html
  Optimize-Options.html    (só -O/-fanalyzer)
  Analyzer-Options.html    (-fanalyzer)
  ```
  Ignorar o resto (o manual completo é ~15 MB e 90% irrelevante).
- **B4 (mypy) / B5 (ruff)** — ambos são estáveis, HTML estruturado. B5 é grande (700 páginas) mas trivial por página; ~3 MB.
- **D1 (Modern C)** — PDF difícil de converter; **Plano B** é o HTML mirror de `icube.u-strasbg.fr` ou `inria.hal.science`. Se PDF for a única via, usar `pdftotext` via subprocess (não é dependência Python; é binário do sistema). Alternativa: descartar D1 na Fase 1 e reaproveitar `cppreference`.
### 4.3 Integração com `cmd_ingest`
Após criar os converters, `doxoade consult ingest all` já os pega. Para granularidade:
```bash
doxoade consult ingest clang_diag
doxoade consult ingest gcc_porting
doxoade consult ingest gcc_manual
doxoade consult ingest cppreference
doxoade consult ingest sanitizers
doxoade consult ingest ruff
doxoade consult ingest mypy
```
Cada um é idempotente (o `_ingest_one` já faz `db.ingest_jsonl`).
---
## 5. Plano Ctrl+F no Leitor de Docs (`08_pot_panel.lua`)
### 5.1 Diagnóstico
O `Ctrl+F` global está bound a `find-replace:find`, que roda em `core.docview` e depende de `core.active_view.doc`. Mas o **`ConsultDocReaderView`** (e o **`ConsultSearchView`**) são `View:extend()`, **não** `DocView:extend()`. Portanto:
- Não têm `doc` → `find-replace:find` silenciosamente não faz nada
- O texto é renderizado linha a linha via `draw_text_safe` dentro de `:draw()` → não há buffer para o `find-replace` varrer
**Resultado:** Ctrl+F "não aplica" — nada acontece (exatamente o sintoma que você relatou).
### 5.2 Estratégia — Mini-search local (Plano A)
Não converter para `DocView` (perderia a renderização markdown/box da árvore do FTS5). Em vez disso:
1. **Adicionar estado no `ConsultDocReaderView`:**
   ```lua
   self.search_query = ""
   self.search_matches = {}         -- [line_idx, ...]
   self.search_match_positions = {} -- [line_idx] = { {s,e}, {s,e}, ... }
   self.search_current = 0
   self.search_active = false
   ```
2. **Três métodos:**
   ```lua
   function ConsultDocReaderView:perform_search(query)   -- popula matches + scroll_to_line(first)
   function ConsultDocReaderView:search_next()           -- avança current + scroll_to_line
   function ConsultDocReaderView:search_prev()           -- volta current + scroll_to_line
   function ConsultDocReaderView:clear_search()          -- reseta estado
   ```
   Reaproveita `self:scroll_to_line()` (herdado de `View`).
3. **Highlight no `:draw()`** — depois do clip_rect e antes do loop de desenho das linhas, para cada `line_idx` com matches:
   ```lua
   if self.search_active and self.search_match_positions[line_idx] then
     for _, span in ipairs(self.search_match_positions[line_idx]) do
       local rx = self:get_col_x_offset(line_idx, span[1])  -- se disponível, senão approx
       draw_rect_safe(x + 18 + rx, cur_y, span[2]-span[1]+1 * char_w, self.line_h,
                      { 250, 204, 21, 90 })
     end
   end
   ```
   *`get_col_x_offset` provavelmente não existe em `View` (é de `DocView`). Plano B: usar `font:get_width(line:sub(1, start-1))` para calcular offset em pixels, já que o texto é renderizado com um `code_font` só.*
4. **Barra visual** — quando `search_active`, desenhar um overlay compacto no header_h:
   ```
   ┌──────────────────────────────────────────────────┐
   │ ⬅ Voltar │ [raw] │ [copiar] │ 🔍 dataclass  (3/17) [x] │
   └──────────────────────────────────────────────────┘
   ```
   O "(3/17)" mostra `search_current / #search_matches`.
5. **Dispatcher universal de Ctrl+F** — resolve o conflito com `find-replace:find` sem hack:
   ```lua
   command.add(nil, {
     ["doxoade:universal-find"] = function()
       local v = core.active_view
       if v and v.is and v:is(ConsultDocReaderView) then
         core.command_view:enter("🔍 Buscar neste documento:", {
           text = v.search_query or "",
           submit = function(text) v:perform_search(text) end
         })
       else
         command.perform("find-replace:find")
       end
     end,
     ["doxoade:universal-find-next"] = function()
       local v = core.active_view
       if v and v.is and v:is(ConsultDocReaderView) then
         v:search_next()
       else
         command.perform("find-replace:repeat-find")
       end
     end,
     ["doxoade:universal-find-prev"] = function()
       local v = core.active_view
       if v and v:is and v:is(ConsultDocReaderView) then
         v:search_prev()
       else
         command.perform("find-replace:previous-find")
       end
     end,
   })
   keymap.add {
     ["ctrl+f"] = "doxoade:universal-find",   -- sobrescreve o global (via overwrite=true)
     ["f3"]     = "doxoade:universal-find-next",
     ["shift+f3"] = "doxoade:universal-find-prev",
     ["escape"] = "doxoade:consult-search-clear",
   }, true  -- segundo argumento de keymap.add força overwrite
   ```
   *Nota: `keymap.add(map, true)` — o segundo arg é `overwrite`, conforme documentação do Lite XL. Já é usado em `100_keymap_manager.lua`.*
6. **Um detalhe de UX**: ao fechar a busca com `Escape`, limpar `search_active` e chamar `core.redraw = true`.
7. **Aplicar o mesmo padrão ao `ConsultSearchView`** (a lista de resultados) — é útil quando há 25 cards e você quer filtrar por "asyncio". Mesmo código, ~20 linhas a mais.
### 5.3 Fallback (Plano B) — se o cálculo de offset der erro
Se `get_col_x_offset` não existir em `View`, computar o offset usando a mesma métrica do render:
```lua
local font = style.code_font or style.font
local prefix_w = font:get_width(line_text:sub(1, span[1]-1))
local match_w = font:get_width(line_text:sub(span[1], span[2]))
draw_rect_safe(x + 18 + prefix_w, cur_y, match_w, self.line_h, { 250, 204, 21, 90 })
```
### 5.4 Plano C — desistir do mini-search se `< 30ms` não bater
Se o regex `find(lower_q, start, true)` em docs longos (> 5.000 linhas, raro no consult) causar lag, fazer a busca em `core.add_thread()` e mostrar spinner no header até completar. Idempotente, não muda UX.
---
## 6. Budget de Tamanho e Priorização
### 6.1 DB projetado pós-Fase 2
| Categoria | Volume |
|:--|:--:|
| Existente (14 fontes) | ~35 MB |
| Bucket A (C diag + porting + cppreference) | ~9.5 MB |
| Bucket B (mypy + ruff + pyupgrade + PEPs) | ~3.8 MB |
| Bucket C (sanitizers) | ~280 KB |
| Bucket D (Modern C — opcional) | ~1 MB |
| **Total** | **~50 MB** ✅ |
Bem dentro do limite de 80 MB que você mesmo definiu no `Blitzplan_Consult_Python_v1.md` para a Fase 1.
### 6.2 Priorização sugerida
| Fase | Entrega | Tempo | Valor |
|:--:|:--|:--:|:--:|
| **0** | Boost `whatsnew`/`deprecations` no `doc_indexer.py` + 6 PEPs no `peps_converter.py` | 10 min | ⭐⭐⭐⭐⭐ |
| **1** | `clang_diag_converter.py` (A1) + `gcc_porting_converter.py` (A3) | 40 min | ⭐⭐⭐⭐⭐ |
| **2** | `gcc_manual_converter.py` (A2) | 30 min | ⭐⭐⭐⭐ |
| **3** | `ctrl+f` no leitor + `Ctrl+F` dispatcher | 25 min | ⭐⭐⭐⭐⭐ |
| **4** | `cppreference_converter.py` (A4) | 1h | ⭐⭐⭐⭐ |
| **5** | `sanitizers_converter.py` (C) | 15 min | ⭐⭐⭐ |
| **6** | `ruff_converter.py` + `mypy_converter.py` (B4/B5) | 30 min | ⭐⭐⭐ |
| **7** | `modern_c_converter.py` (D1) — só se PDF→md funcionar limpo | 40 min | ⭐⭐ |
**Recomendação forte:** Fases 0, 1 e 3 primeiro — são as de maior ROI imediato e cobrem "gcc 13 vs 17" e "ctrl+f" diretamente.
---
## 7. Tasklist Detalhada (DoD por fase)
### Fase 0 — Ajustes cirúrgicos
- [ ] `doc_indexer.py`: boost de `whatsnew/%`, `deprecations%`, `reference/%` para prioridade 2
- [ ] `peps_converter.py`: adicionar PEPs 3151, 3155, 657, 654, 678, 691 à lista `PEPS`
- [ ] `doxoade consult ingest peps` (reingest só dos PEPs — DB mantém os outros)
- [ ] Verificar: `consult search "deprecation 3.12"` retorna resultado top-5 de `whatsnew/`
### Fase 1 — Clang + GCC Porting
- [ ] Criar `converters/clang_diag_converter.py` (chunk por `### `)
- [ ] Criar `converters/gcc_porting_converter.py` (loop de 13–17, tolerante a ausentes)
- [ ] Registrar no `_get_converter_registry()`
- [ ] `doxoade consult ingest clang_diag && doxoade consult ingest gcc_porting`
- [ ] **DoD verificável:**
  - `consult search "implicit function declaration"` → pelo menos 1 hit de `c/gcc/porting/gcc-14`
  - `consult search "undefined reference to"` → hit de `c/clang/diag` + `c/cppreference` (quando A4 entrar)
  - `consult read c/gcc/porting/gcc-14` → markdown renderiza no Doxly
### Fase 3 — Ctrl+F no reader
- [ ] Adicionar campos de search no `ConsultDocReaderView:new`
- [ ] Adicionar `perform_search`, `search_next`, `search_prev`, `clear_search`
- [ ] Adicionar highlight no `:draw()` (offset por `font:get_width` do prefixo)
- [ ] Adicionar mini-bar no header com `(N/M)` e `[x]`
- [ ] Registrar `doxoade:universal-find` (dispatcher Ctrl+F) + F3/Shift+F3
- [ ] Aplicar o mesmo padrão ao `ConsultSearchView`
- [ ] **DoD verificável:**
  - Abrir um doc no reader (`consult read python/peps/pep_0008`)
  - Pressionar `Ctrl+F` → prompt abre → digitar `indent` → **scroll para primeira linha e highlight visível**
  - `F3` → próximo match com scroll
  - `Escape` → highlights somem
  - Em editor normal (`.py` aberto), `Ctrl+F` continua abrindo `find-replace:find` normalmente
### Fase 2/4/5/6/7 — conforme prioridade
---
## 8. Planos B / C
- **Plano B (Clang):** se o arquivo MD for renomeado no upstream (`DiagnosticsReference.md` → outra estrutura), fallback é scrape `clang.llvm.org/docs/DiagnosticsReference.html` (mesmo conteúdo).
- **Plano B (cppreference):** se o zip oficial não vier, usar sitemap `cppreference.com/sitemap.xml` filtrado por `en/c/`.
- **Plano B (GCC tarball):** se o `gcc-html.tar.gz` for grande demais para stream em Celeron N2808, baixar e extrair seletivamente via `tarfile.open(..., 'r|gz')` com filter por membro.
- **Plano C (Ctrl+F):** se `View` não expuser nada útil para calcular offset, renderizar highlight como **barra lateral no gutter** (retângulo de 3px à esquerda da linha) em vez de highlight in-line — mais simples, menos pixels calculados, ainda identifica visualmente.
- **Plano C (DB > 80 MB):** se estourar, cortar A4 (cppreference) para apenas `en/c/language/` e `en/c/types/` (sem `en/c/preprocessor/`).
---
````

### ⚡ [Dionísio] `doxoade/commands/consult_systems/blitz_expasion.md`
- **Complexity:** 42 | **Status:** stable_md
- **Functions:** 📋 BLITZPLAN CONSOLIDADO — Consult 2.0 (5 Fases), 🎯 Visão Geral do Ciclo, 🔷 FASE 1 — Aprimoramento de Busca (3-4 dias), Objetivo, Arquivos Impactados, Tasklist, Critérios de Aceite (DoD), 🔷 FASE 2 — Algoritmo de Suporte (Grafo de Relações) (5-6 dias), Objetivo, Arquivos Impactados, Algoritmo Proposto (3 Camadas), Para cada documento, extrai keywords, Constrói matriz de co-ocorrência: quantas vezes termo A e B aparecem juntos, Salva em SQLite: relation_graph(term_a, term_b, weight), Para cada par de docs, calcula: |keywords_A ∩ keywords_B| / |keywords_A ∪ keywords_B|, Salva: doc_relations(path_a, path_b, similarity), Threshold: só salva se similarity > 0.3, Extrai os 500 termos mais frequentes do corpus, Constrói trie de prefixos: "async" → ["asyncio", "async_def", "async_await"], Permite autocomplete e expansão hierárquica

````markdown
# 📋 BLITZPLAN CONSOLIDADO — Consult 2.0 (5 Fases)
**Protocolo:** ProDeNov 1.2.1 | **Data:** 21/11/2026  
**Subsistemas:** Thoth (parsing) · Hades (FTS5 + grafo) · Apolo (CLI) · Zeus (orquestração)  
**Princípio:** Zero IA externa · Zero dependências pesadas · 100% offline · <80MB RAM pico
---
## 🎯 Visão Geral do Ciclo
```
[FASE 1] Busca Inteligente  →  [FASE 2] Grafo de Relações  →  [FASE 3] Expansão de Fontes
      ↓                              ↓                                ↓
   TESTE                          TESTE                            TESTE
      ↓                              ↓                                ↓
[FASE 4] Polish + QoL  →  [FASE 5] Integração com IDE (Victor apresenta)
```
---
## 🔷 FASE 1 — Aprimoramento de Busca (3-4 dias)
### Objetivo
Transformar a busca FTS5 bruta em um motor contextual que entende intenção, expande queries e prioriza por relevância semântica (sem embeddings pesados).
### Arquivos Impactados
| Arquivo | Ação |
|---|---|
| `consult_systems/query_expander.py` | 🆕 Expansão de queries com sinônimos Python |
| `consult_systems/doc_indexer.py` | 🔧 Re-ranking contextual + metadados |
| `consult_systems/cmd_consult.py` | 🔧 Novas flags: `--expand`, `--strict`, `--related` |
| `~/.doxoade/consult_docs_fts5.db` | 🔧 Schema: adicionar `tags`, `difficulty`, `related_paths` |
### Tasklist
- [ ] **T1.1** Criar `query_expander.py` com dicionário de sinônimos Python (async/await/coroutine, decorator/@/wrapper, etc.)
- [ ] **T1.2** Adicionar campos `tags TEXT`, `difficulty TEXT`, `related_paths TEXT` na tabela `docs`
- [ ] **T1.3** Implementar `DifficultyClassifier` automático (beginner/intermediate/advanced baseado em indicadores)
- [ ] **T1.4** Re-ranking em `doc_indexer.py`: combinar FTS5 rank + boost por categoria + penalidade por boilerplate
- [ ] **T1.5** Adicionar flags `--expand` (expande termos), `--strict` (sem expansão), `--related` (mostra docs relacionados) no CLI
- [ ] **T1.6** Script de migração para popular `tags` e `difficulty` em documentos existentes
### Critérios de Aceite (DoD)
- ✅ Busca por "como usar async" retorna documentos de asyncio + exemplos práticos (top-5)
- ✅ Busca por "decorator" retorna PEP 318 + cheatsheet + exemplos do TheAlgorithms
- ✅ Tempo de busca < 50ms (Celeron N2808)
- ✅ `--expand` adiciona 30-50% mais resultados relevantes
- ✅ `--strict` mantém comportamento atual (FTS5 puro)
---
## 🔷 FASE 2 — Algoritmo de Suporte (Grafo de Relações) (5-6 dias)
### Objetivo
Construir um grafo de co-ocorrência e taxonomia automática que organiza os resultados em árvores de relação (word-tree), sem IA, usando apenas estatística de termos e estrutura de paths.
### Arquivos Impactados
| Arquivo | Ação |
|---|---|
| `consult_systems/relation_graph.py` | 🆕 Motor de grafo (co-ocorrência + Jaccard) |
| `consult_systems/taxonomy_builder.py` | 🆕 Constrói taxonomia automática a partir de paths |
| `consult_systems/doc_indexer.py` | 🔧 Integra grafo no `search()` |
| `consult_systems/cmd_consult.py` | 🔧 Novo comando: `doxoade consult graph <term>` |
### Algoritmo Proposto (3 Camadas)
**Camada 1: Grafo de Co-ocorrência**
```python
# Para cada documento, extrai keywords
# Constrói matriz de co-ocorrência: quantas vezes termo A e B aparecem juntos
# Salva em SQLite: relation_graph(term_a, term_b, weight)
```
**Camada 2: Similaridade Jaccard entre Documentos**
```python
# Para cada par de docs, calcula: |keywords_A ∩ keywords_B| / |keywords_A ∪ keywords_B|
# Salva: doc_relations(path_a, path_b, similarity)
# Threshold: só salva se similarity > 0.3
```
**Camada 3: Word-Tree (Árvore de Prefixos)**
```python
# Extrai os 500 termos mais frequentes do corpus
# Constrói trie de prefixos: "async" → ["asyncio", "async_def", "async_await"]
# Permite autocomplete e expansão hierárquica
```
### Tasklist
- [ ] **T2.1** Criar `relation_graph.py`: extrai keywords de todos os docs, constrói matriz de co-ocorrência
- [ ] **T2.2** Criar tabela `relation_graph(term_a, term_b, weight)` no SQLite
- [ ] **T2.3** Criar `taxonomy_builder.py`: analisa paths e constrói taxonomia (python/basic → python/advanced)
- [ ] **T2.4** Criar tabela `doc_relations(path_a, path_b, similarity)` com índice Jaccard
- [ ] **T2.5** Implementar word-tree: trie de prefixos dos 500 termos mais frequentes
- [ ] **T2.6** Integrar grafo no `search()`: após buscar FTS5, enriquece com `related_docs` (top-5 por Jaccard)
- [ ] **T2.7** Criar comando `doxoade consult graph <term>`: mostra grafo de relações de um termo
- [ ] **T2.8** Script de build inicial do grafo (rodar uma vez após ingestão)
### Critérios de Aceite (DoD)
- ✅ `consult search "asyncio"` retorna top-5 + 3 docs relacionados (via Jaccard)
- ✅ `consult graph "decorator"` mostra: termos co-ocorrentes + docs relacionados + taxonomia
- ✅ Word-tree permite autocomplete: "dec" → ["decorator", "decorators", "decoration"]
- ✅ Grafo construído em < 2min para 2000 docs
- ✅ Tamanho do grafo em disco < 5MB
---
## 🔷 FASE 3 — Expansão de Fontes (4-5 dias)
### Objetivo
Adicionar fontes de Python avançado + Sistemas (C, assembly, OS, engenharia reversa) + metodologias de P&D.
### Fontes Priorizadas
**Python (Cat 2 - Avançado)**
- [ ] Effective Python (Brett Slatkin) - 90 dicas práticas
- [ ] Fluent Python (Luciano Ramalho) - capítulos selecionados
- [ ] Python Cookbook (David Beazley) - receitas avançadas
- [ ] Real Python tutorials (seleção de 50 artigos)
**Sistemas (Cat 4 - Outrem)**
- [ ] The C Programming Language (K&R) - capítulos essenciais
- [ ] Linux System Programming (Robert Love) - excerpts
- [ ] x86 Assembly Guide (seleção)
- [ ] Batch/PowerShell scripting (Microsoft Docs)
- [ ] Bash/Shell scripting (GNU)
- [ ] Lua 5.4 Reference Manual
- [ ] Engenharia Reversa prática (seleção de artigos)
**P&D (Metodologia)**
- [ ] How to Solve It (Polya) - resolução de problemas
- [ ] The Pragmatic Programmer (excerpts)
- [ ] Clean Code (Robert Martin) - princípios
- [ ] Design Patterns (GoF) - já temos, mas expandir exemplos
### Arquivos Impactados
| Arquivo | Ação |
|---|---|
| `converters/effective_python_converter.py` | 🆕 |
| `converters/fluent_python_converter.py` | 🆕 |
| `converters/c_kr_converter.py` | 🆕 |
| `converters/linux_sysprog_converter.py` | 🆕 |
| `converters/assembly_x86_converter.py` | 🆕 |
| `converters/lua_reference_converter.py` | 🆕 |
| `cmd_consult.py` | 🔧 Registrar novos converters |
### Tasklist
- [ ] **T3.1** Criar `effective_python_converter.py` (90 dicas, ~300KB)
- [ ] **T3.2** Criar `fluent_python_converter.py` (capítulos selecionados, ~2MB)
- [ ] **T3.3** Criar `c_kr_converter.py` (K&R capítulos essenciais, ~1MB)
- [ ] **T3.4** Criar `linux_sysprog_converter.py` (excerpts, ~1.5MB)
- [ ] **T3.5** Criar `assembly_x86_converter.py` (guia selecionado, ~800KB)
- [ ] **T3.6** Criar `lua_reference_converter.py` (manual completo, ~1MB)
- [ ] **T3.7** Criar `methodology_converter.py` (Polya + Pragmatic + Clean Code, ~500KB)
- [ ] **T3.8** Registrar todos no `_get_converter_registry()`
- [ ] **T3.9** Testar ingestão: `doxoade consult ingest all` completa em < 10min
### Critérios de Aceite (DoD)
- ✅ +1500 novos documentos indexados
- ✅ Banco final < 60MB
- ✅ Busca por "pointer in C" retorna K&R + Linux SysProg
- ✅ Busca por "x86 mov instruction" retorna assembly guide
- ✅ Busca por "problem solving" retorna Polya + Pragmatic Programmer
---
## 🔷 FASE 4 — Revisão e QoL (2-3 dias)
### Objetivo
Polish final: UX, performance, documentação, testes de regressão.
### Tasklist
- [ ] **T4.1** Otimizar queries SQLite: adicionar índices em `category`, `difficulty`, `tags`
- [ ] **T4.2** Adicionar cache LRU para buscas frequentes (últimas 50 queries)
- [ ] **T4.3** Melhorar output do CLI: cores, formatação, snippets mais legíveis
- [ ] **T4.4** Criar `doxoade consult stats`: mostra estatísticas do banco (total docs, categorias, tamanho)
- [ ] **T4.5** Documentar novo sistema no README (exemplos de uso, flags, arquitetura)
- [ ] **T4.6** Criar suite de testes: 20 queries canônicas com resultados esperados
- [ ] **T4.7** Teste de carga: 100 buscas consecutivas, medir tempo médio e pico de RAM
- [ ] **T4.8** Revisar todos os converters: garantir que nenhum quebra com URLs mudadas
### Critérios de Aceite (DoD)
- ✅ Tempo médio de busca < 30ms
- ✅ Pico de RAM < 80MB durante buscas
- ✅ Suite de testes passa 100% (20/20 queries canônicas)
- ✅ README atualizado com exemplos completos
- ✅ Zero erros de sintaxe ou imports em `doxoade panel --fast`
---
## 🔷 FASE 5 — Integração com IDE (Victor apresenta)
### Status
⏳ **Aguardando apresentação da IDE**
### Escopo Preliminar
- Integrar motor de busca do `consult` como backend da IDE
- Expor API Lua para o Doxly/Lite XL
- Renderizar resultados no dock lateral
- Ctrl+F no leitor de docs (já planejado no `blitz_err_fonts.md`)
### Dependências
- Victor apresenta a IDE
- Definimos os pontos de integração
- Criamos bridge Lua ↔ Python (via JSON ou subprocesso)
---
## 📊 Cronograma Consolidado
| Fase | Duração | Entregável Principal |
|---|---|---|
| **1. Busca Inteligente** | 3-4 dias | Query expander + re-ranking + metadados |
| **2. Grafo de Relações** | 5-6 dias | Co-ocorrência + Jaccard + word-tree |
| **3. Expansão de Fontes** | 4-5 dias | +1500 docs (Python avançado + Sistemas + P&D) |
| **4. Revisão e QoL** | 2-3 dias | Otimização + testes + documentação |
| **5. IDE Integration** | TBD | Aguardando apresentação |
**Total estimado:** 14-18 dias de trabalho focado
---
## 🎯 Próximo Passo
Quer que eu comece pela **FASE 1** (aprimoramento de busca)?
Se sim, posso:
1. Criar o `query_expander.py` com dicionário de sinônimos Python
2. Implementar o `DifficultyClassifier`
3. Adicionar as flags `--expand`, `--strict`, `--related` no CLI
Ou prefere revisar alguma fase antes de começar?
````

### ⚡ [Dionísio] `doxoade/commands/consult_systems/blitz_pedagogic_tree.md`
- **Complexity:** 68 | **Status:** stable_md
- **Functions:** 📜 BLITZPLAN — Mapa Pedagógico e Trilha de Evidência (Consult 2.0), 1. Diagnóstico Forense & W5H (ProDeNov §1.1, §3.1.4), 2. O Que: A Topologia do Mapa (ProDeNov §2.1.6.2), 3. Onde: Schema de Persistência (ProDeNov §2.1.3.1), 4. Matriz de Contingência (ProDeNov §1.2.1), 5. Tasklist Detalhada & DoD (ProDeNov §1.2, §5.6), 🔷 FASE 1: O Mapa Estático e a Auditoria (Tempo: ~2h), 🔷 FASE 2: Rastreamento de Evidência (Tempo: ~3h), 🔷 FASE 3: O Fio de Ariadne (Navegação) (Tempo: ~3h), 6. Regras de Ouro da Implementação (ProDeNov §3.1), Estratégia da Fase 0 (nova camada), 0. Diagnóstico W5H, 1. Topologia do Mapa, 2. Schema de Persistência, 3. Matriz de Contingência, 4. Tasklist por Fase, 🔷 FASE 0 — Placeholders & Fundação (Atual), 📊 O que foi feito, 🔷 FASE 1 — Mapa Estático + Auditoria (~2h), 🔷 FASE 2 — Rastreamento de Evidência (~3h)

````markdown
---
# 📜 BLITZPLAN — Mapa Pedagógico e Trilha de Evidência (Consult 2.0)
**Protocolo:** ProDeNov 1.2.1 | PASC-6.1 | W5H  
**Data:** 25/11/2026  
**Subsistemas:** `Thoth` (Lógica de Trilha) · `Hades` (Persistência de Eventos) · `Zeus` (CLI) · `Apolo` (Renderização)  
**Foco:** Transformar o acervo estático do `consult` em um mapa navegável de Vias e Domínios, com rastreamento de evidência real do desenvolvedor.  
**Status:** 📋 RASCUNHO ESTRUTURAL (Aguardando validação para Fase 1)
---
## 1. Diagnóstico Forense & W5H (ProDeNov §1.1, §3.1.4)
| Pergunta | Definição Tática |
| :--- | :--- |
| **O quê? (What)** | Criar uma camada de "Percurso Pedagógico" (Vias e Domínios) que organiza os documentos existentes em uma progressão lógica, rastreada por evidência de uso (busca, leitura, erro), não por autoavaliação. |
| **Onde? (Where)** | 1. Arquivo estático: `doxoade/docs/Protocols/skill_tree_map.json`.<br>2. Banco dinático leve: `~/.doxoade/consult_learn.db` (separado do FTS5 para evitar corrupção no `build-graph`). |
| **Por quê? (Why)** | O dev tem 6700+ documentos, mas não sabe "por onde começar" ou "o que falta". O sistema atual é um depósito (Hades), não um guia. Precisamos do "Fio de Ariadne" para evitar que o dev se perca no chão de fábrica. |
| **Como? (How)** | Triangulação de dados existentes (Path vs. Difficulty Classifier vs. Relation Graph) + Event Sourcing append-only (registrar `query`, `read`, `error`) + comando `consult next`. |
| **Quanto? (Cost/Impact)** | **Espaço:** < 2MB (JSON) + < 5MB (DB de eventos).<br>**Tempo de dev:** ~8h divididas em 3 fases.<br>**Performance:** Impacto zero na busca FTS5 atual. |
| **Quem? (Who)** | `Thoth` (valida pré-requisitos), `Hades` (grava eventos), `Zeus` (expõe CLI). |
---
## 2. O Que: A Topologia do Mapa (ProDeNov §2.1.6.2)
O mapa não substitui os paths existentes. Ele os **aponta**. Um nó de trilha agrupa 2 a 5 documentos do acervo sob um objetivo pedagógico.
*   **Via 0 (Fundamentos):** Variáveis, Operadores, Controle de Fluxo, Funções.
*   **Via 1 (Estruturas):** Listas, Dicionários, Tuplas, Sets.
*   **Via 2 (Algoritmos):** Busca, Ordenação, Recursão, Grafos.
*   **Via 3 (Paradigmas):** OOP, Funcional, Concorrência.
*   **Via 4 (Sistemas):** I/O, Rede, Processos, Interop C.
*   **Domínios (Horizontais):** Web, Embarcados (C), QA, Segurança.
*Exemplo de Nó:*
```json
{
  "id": "control_flow",
  "via": 0, "nivel": 0,
  "pre_requisitos": ["operators"],
  "libera": ["functions", "data_structures"],
  "docs_alvo": [
    {"path": "python/basic/py4e/ch03_conditional", "papel": "teoria"},
    {"path": "python/basic/30_days/day_09_conditionals", "papel": "pratica"},
    {"path": "c/errors/classic/missing_semicolon", "papel": "diagnostico"}
  ],
  "evidencia_sucesso": "Completar exercício de if/elif sem erros de sintaxe"
}
```
---
## 3. Onde: Schema de Persistência (ProDeNov §2.1.3.1)
Para garantir a **Separation of Concerns**, o estado do aprendiz fica isolado do acervo de leitura.
**Arquivo:** `~/.doxoade/consult_learn.db`
```sql
-- Tabela de Nós (Espelho leve do JSON para query rápida)
CREATE TABLE trail_node (
  id TEXT PRIMARY KEY,
  via INTEGER, nivel INTEGER,
  titulo TEXT, evidencia TEXT
);
-- Tabela de Eventos (Append-only, nunca mutável, derivamos o estado daqui)
CREATE TABLE learn_event (
  ts REAL DEFAULT (strftime('%s', 'now')),
  kind TEXT,          -- 'query', 'read', 'harvest', 'error'
  node_id TEXT,       -- O nó que o dev estava tentando acessar/aprender
  path TEXT,          -- O documento específico
  payload TEXT        -- Ex: o termo buscado ou a mensagem de erro
);
```
---
## 4. Matriz de Contingência (ProDeNov §1.2.1)
*   **Plano A (Ideal - Curadoria Híbrida):** Criar manualmente os ~40 nós da Via 0 e 1 no JSON (garante qualidade pedagógica máxima). Implementar o DB de eventos e o comando `consult next`.
*   **Plano B (Fallback Automático):** Se a curadoria manual for muito lenta, gerar os nós automaticamente varrendo os capítulos do `py4e` e `byte_of_python` (usando a ordem numérica dos paths como pré-requisito implícito). Usar o `relation_graph` (Jaccard) existente como sugestão de "próximo passo", sem criar o `consult_learn.db`.
*   **Plano C (Degradação Graciosa - Apenas Auditoria):** Se o tempo for crítico, implementar apenas o `doxoade consult audit`. Ele não cria trilha, mas aponta "ilhas" (docs sem links) e "mentiras" (path diz "basic", classifier diz "advanced"). Isso já melhora a navegação orgânica em 60%.
---
## 5. Tasklist Detalhada & DoD (ProDeNov §1.2, §5.6)
### 🔷 FASE 1: O Mapa Estático e a Auditoria (Tempo: ~2h)
*Foco: Ter a estrutura de dados pronta e limpar o terreno.*
- [ ] **T1.1:** Criar `doxoade/docs/Protocols/skill_tree_map.json` com as Vias 0 e 1 completas (Python básico).
  - *DoD:* Arquivo JSON válido, com pelo menos 15 nós, cada um apontando para paths reais que já existem no `consult_docs_fts5.db`.
- [ ] **T1.2:** Criar comando `doxoade consult audit --islands`.
  - *DoD:* Retorna lista de paths no FTS5 que não têm nenhuma aresta no `relation_graph` (grau 0).
- [ ] **T1.3:** Criar comando `doxoade consult audit --divergence`.
  - *DoD:* Compara `path` (ex: `basic`) com `difficulty` (ex: `advanced`) e lista divergências.
### 🔷 FASE 2: Rastreamento de Evidência (Tempo: ~3h)
*Foco: Começar a ouvir o que o dev faz, sem julgamentos.*
- [ ] **T2.1:** Criar script de inicialização `init_learn_db.py`.
  - *DoD:* Cria `~/.doxoade/consult_learn.db` com as tabelas `trail_node` e `learn_event`.
- [ ] **T2.2:** Injetar hooks de evento no `cmd_consult.py`.
  - *DoD:* Ao rodar `consult search`, grava evento `kind='query'`. Ao rodar `consult read`, grava `kind='read'`.
- [ ] **T2.3:** Integrar captura de erro (Typhon/Doxly).
  - *DoD:* Se o dev tentar rodar um código e falhar, o sistema sugere gravar um evento `kind='error'` com o traceback.
### 🔷 FASE 3: O Fio de Ariadne (Navegação) (Tempo: ~3h)
*Foco: Responder "Onde estou?" e "Para onde vou?".*
- [ ] **T3.1:** Criar comando `doxoade consult where`.
  - *DoD:* Deriva o estado atual a partir dos eventos. Ex: "Via 0, Nível 1. 3 nós concluídos. Lacuna detectada em 'loops'."
- [ ] **T3.2:** Criar comando `doxoade consult next`.
  - *DoD:* Retorna o próximo nó cujo `pre_requisitos` já foram satisfeitos pelos eventos do dev.
- [ ] **T3.3:** Criar comando `doxoade consult node <id> --docs`.
  - *DoD:* Lista os documentos (teoria, prática, erro) associados àquele nó específico.
---
## 6. Regras de Ouro da Implementação (ProDeNov §3.1)
1. **Zero Dependencies:** O parser do JSON e o SQLite são da stdlib. Nada de `pip install` novo.
2. **Append-Only:** A tabela `learn_event` nunca sofre `UPDATE` ou `DELETE`. O "nível" do dev é sempre uma *view* derivada dos eventos, nunca um campo salvo. Isso permite "rebobinar" ou auditar o progresso.
3. **Triangulação > Opinião:** Se o dev busca "asyncio" (Sinal 1), lê o doc (Sinal 2), mas comete erro de "indentation" (Sinal 3), o sistema não o empurra para a Via 3. Ele o puxa de volta para a Via 0. A evidência (erro) vence a intenção (busca).
4. **Arquivos < 50KB:** O `skill_tree_map.json` será dividido por Via se crescer demais (ex: `skill_tree_via_0.json`).
---
## Estratégia da Fase 0 (nova camada)
Criar 4 placeholders com interfaces públicas bem definidas, cada um com:
- Classe principal + métodos com assinaturas completas
- Docstrings explicando o que fará na implementação real
- `NotImplementedError` com mensagem clara da fase
- Teste básico no `__main__`
- Banco separado (`consult_learn.db`) conforme ProDeNov §2.1.3.1
Vamos lá.
<write_to_file>
<path>doxoade/docs/Protocols/blitzplan_consult_pedagogico.md</path>
<content># 📜 BLITZPLAN — Consult Pedagógico (Camada de Percurso)
**Protocolo:** ProDeNov 1.2.1 | PASC-6.1 | W5H
**Data:** 25/11/2026
**Subsistemas:** `Thoth` (Lógica de Trilha) · `Hades` (Persistência de Eventos) · `Zeus` (CLI) · `Anúbis` (Auditoria)
**Status:** 🟡 FASE 0 EM ANDAMENTO (Placeholders)
---
## 0. Diagnóstico W5H
| Pergunta | Definição Tática |
|:---|:---|
| **O quê?** | Criar camada de "Percurso Pedagógico" sobre o acervo FTS5 existente: Vias (progressão vertical) + Domínios (aplicação horizontal) + rastreamento de evidência real do dev (busca, leitura, erro). |
| **Onde?** | Banco separado `~/.doxoade/consult_learn.db` (sobrevive a `build-graph`). Arquivo estático `doxoade/docs/Protocols/skill_tree_map.json`. |
| **Por quê?** | O dev tem 6709 docs mas não sabe "por onde começar" nem "o que falta". O sistema atual é Hades (depósito), não um guia. Falta o "Fio de Ariadne". |
| **Como?** | Triangulação (Path × Difficulty × RelationGraph) + Event Sourcing append-only + comandos `where`/`next`/`audit`. |
| **Quanto?** | +<5MB em disco. ~8h de dev em 3 fases. Zero impacto na busca FTS5 existente. |
| **Quem?** | Thoth (pré-requisitos) · Hades (eventos) · Zeus (CLI) · Anúbis (auditoria). |
---
## 1. Topologia do Mapa
```
VIAS (Vertical — progressão)
├── Via 0: Fundamentos (Variáveis, Operadores, Fluxo, Funções)
├── Via 1: Estruturas de Dados (Listas, Dicts, Tuplas, Sets)
├── Via 2: Algoritmos (Busca, Ordenação, Recursão, Grafos)
├── Via 3: Paradigmas (OOP, Funcional, Concorrente)
├── Via 4: Sistemas (I/O, Rede, Processos, Interop C)
└── Via 5: Especialização (Domínios)
DOMÍNIOS (Horizontal — aplicação)
├── Web · Desktop · IA/ML · Cloud
├── Segurança · Rede · Embarcados (C)
├── Jogos · QA · Gestão
```
**Princípio:** Um nó de trilha aponta para N documentos do acervo. Path é endereço (Hades), trilha é percurso (camada nova). Ortogonais.
---
## 2. Schema de Persistência
**Arquivo:** `~/.doxoade/consult_learn.db` (separado do FTS5)
```sql
-- Espelho leve do JSON para query rápida
CREATE TABLE trail_node (
  id TEXT PRIMARY KEY,
  via INTEGER, nivel INTEGER,
  titulo TEXT, evidencia TEXT
);
-- Arestas do grafo pedagógico
CREATE TABLE trail_edge (
  de TEXT, para TEXT, tipo TEXT,
  PRIMARY KEY (de, para, tipo)
);
-- Associação nó ↔ documento do acervo
CREATE TABLE node_doc (
  node_id TEXT, path TEXT, papel TEXT,
  PRIMARY KEY (node_id, path)
);
-- Event sourcing append-only (NUNCA UPDATE/DELETE)
CREATE TABLE learn_event (
  ts REAL DEFAULT (strftime('%s','now')),
  kind TEXT,       -- 'query' | 'read' | 'harvest' | 'error' | 'audit_flag'
  node_id TEXT,
  path TEXT,
  payload TEXT
);
```
---
## 3. Matriz de Contingência
| Plano | Descrição | Quando usar |
|:---:|:---|:---|
| **A** | Curadoria manual dos ~40 nós da Via 0+1 no JSON + DB de eventos + `consult next` | Padrão — maior qualidade pedagógica |
| **B** | Gerar nós automaticamente dos capítulos PY4E/ByteOfPython (ordem numérica = pré-requisito implícito) | Se curadoria manual for lenta |
| **C** | Só `consult audit` (ilhas + divergência) — sem trilha | Se tempo for crítico |
---
## 4. Tasklist por Fase
### 🔷 FASE 0 — Placeholders & Fundação (Atual)
- [x] **T0.1** Criar `learn_map.py` — Motor da trilha (nós, arestas, pré-requisitos)
- [x] **T0.2** Criar `learn_events.py` — Event sourcing append-only
- [x] **T0.3** Criar `learn_audit.py` — Auditoria do acervo (divergência, ilhas, blobs)
- [x] **T0.4** Criar `learn_cli.py` — Comandos CLI (`where`, `next`, `audit`, `node`)
- [ ] **T0.5** Criar `skill_tree_map.json` com ~15 nós da Via 0 (Python básico)
- [ ] **T0.6** Testar imports e contratos entre módulos
**DoD Fase 0:**
- ✅ 4 placeholders criados com interfaces públicas
- ✅ Imports funcionam sem erro
- ✅ `NotImplementedError` com mensagens claras da fase
- ✅ Zero lógica real (apenas estrutura)
### 📊 O que foi feito
1. **Integração dos comandos pedagógicos no `cmd_consult.py`**
   - 5 novos comandos: `audit`, `where`, `next`, `node`, `activity`
   - Todos aparecem em `doxoade consult --help`
   - Tratamento gracioso de `NotImplementedError` (mostra aviso amarelo)
2. **Criação do `skill_tree_map.json`**
   - 15 nós pedagógicos organizados em 3 Vias:
     - **Via 0 (Fundamentos):** 4 nós — variáveis, operadores, controle de fluxo, funções
     - **Via 1 (Estruturas):** 4 nós — listas, dicionários, tuplas/sets, comprehensions
     - **Via 2 (Algoritmos):** 3 nós — algoritmos básicos, estruturas avançadas, recursão
   - Cada nó tem:
     - Pré-requisitos explícitos
     - Lista de documentos do acervo (com papel: teoria/pratica/referencia/implementacao)
     - Evidência de sucesso (o que o dev deve conseguir fazer)
     - Lista de nós que libera
3. **Validação completa**
   - Todos os placeholders funcionam
   - Comandos integrados e acessíveis via CLI
   - JSON válido e estruturado
### 🔷 FASE 1 — Mapa Estático + Auditoria (~2h)
- [ ] **T1.1** Implementar `LearnMap.load_from_json()` — lê `skill_tree_map.json`
- [ ] **T1.2** Implementar `LearnMap.get_next_nodes_for(events)` — pré-requisitos ok
- [ ] **T1.3** Implementar `LearnAudit.divergence()` — path vs difficulty
- [ ] **T1.4** Implementar `LearnAudit.islands()` — docs sem arestas no grafo
- [ ] **T1.5** Implementar `LearnAudit.blobs()` — docs > 8KB
- [ ] **T1.6** Criar `skill_tree_map.json` com 40 nós (Via 0 + 1)
- [ ] **T1.7** Integrar comandos no `cmd_consult.py`
**DoD Fase 1:**
- ✅ `consult audit --divergence` lista ≥10 docs com path mentindo
- ✅ `consult audit --islands` lista docs sem arestas
- ✅ `consult next` retorna nó com prereqs ok
- ✅ `consult node <id> --docs` lista docs do nó
### 🔷 FASE 2 — Rastreamento de Evidência (~3h)
- [ ] **T2.1** Implementar `LearnEvents.record(kind, node_id, path, payload)`
- [ ] **T2.2** Injetar hooks em `cmd_search` (evento `query`)
- [ ] **T2.3** Injetar hooks em `cmd_read` (evento `read`)
- [ ] **T2.4** Integrar captura de erro do Typhon (evento `error`)
- [ ] **T2.5** Implementar `LearnEvents.derive_state()` — estado atual do dev
**DoD Fase 2:**
- ✅ `consult search` grava evento `query`
- ✅ `consult read` grava evento `read`
- ✅ `consult where` deriva estado dos eventos
### 🔷 FASE 3 — Triangulação do Aprendiz (~3h)
- [ ] **T3.1** Implementar `LearnEvents.triangulate()` — busca vs leitura vs erro
- [ ] **T3.2** Sugerir nó anterior quando divergência detectada
- [ ] **T3.3** Comando `consult activity --7d` — timeline de eventos
**DoD Fase 3:**
- ✅ Dada divergência (busca asyncio, falha em indentação), sugere nó anterior correto
- ✅ Timeline de 7 dias renderizada
---
## 5. Comandos CLI Novos
```bash
# Auditoria do acervo
doxoade consult audit --divergence    # path vs difficulty
doxoade consult audit --islands       # docs sem arestas
doxoade consult audit --blob          # docs > 8KB
# Navegação pedagógica
doxoade consult where                 # "Via 0, Nível 1. 3 nós fechados"
doxoade consult next                  # próximo nó com prereqs ok
doxoade consult node <id> --docs      # docs do nó
doxoade consult activity --7d         # timeline de eventos
```
---
## 6. Regras de Ouro (ProDeNov §3.1)
1. **Zero Dependencies:** JSON + SQLite da stdlib. Nada de `pip install`.
2. **Append-Only:** `learn_event` nunca sofre UPDATE/DELETE. Estado é derivado.
3. **Triangulação > Opinião:** Erro real (Sinal 3) vence intenção de busca (Sinal 1).
4. **Banco separado:** `consult_learn.db` sobrevive a `build-graph` (que faz DROP TABLE).
5. **Arquivos < 50KB:** Cada placeholder < 15KB.
---
## 7. Orçamento
| Componente | Tamanho |
|:---|:---:|
| `learn_map.py` | ~12 KB |
| `learn_events.py` | ~10 KB |
| `learn_audit.py` | ~8 KB |
| `learn_cli.py` | ~10 KB |
| `skill_tree_map.json` | ~25 KB (40 nós) |
| `consult_learn.db` | < 5 MB |
| **Total** | **< 70 KB + 5 MB DB** |
---
## 8. Ordem de Execução
```
[FASE 0: Placeholders] ← ATUAL
├── T0.1: learn_map.py
├── T0.2: learn_events.py
├── T0.3: learn_audit.py
├── T0.4: learn_cli.py
├── T0.5: skill_tree_map.json (15 nós Via 0)
└── T0.6: Testar imports
[FASE 1: Mapa + Auditoria]
├── T1.1-T1.5: Implementar métodos reais
├── T1.6: Expandir JSON para 40 nós
└── T1.7: Integrar no cmd_consult.py
[FASE 2: Event Sourcing]
├── T2.1-T2.4: Hooks nos comandos existentes
└── T2.5: Derivação de estado
[FASE 3: Triangulação]
├── T3.1-T3.3: Sugestão inteligente de nó
└── T3.3: Timeline de atividade
```
---
## 9. Referências
- `blitz_expasion.md` — Consult 2.0 original (5 fases)
- `blitzplan_bucket_a_pedagogico.md` — Bucket A pedagógico (30 erros)
- `blitzplan_doxly_v4.md` — Doxly V4 (Ctrl+F, harvest)
- `ProDeNov.md` — protocolo de desenvolvimento
- `skill_tree_map.json` — mapa de Vias e Domínios (a ser criado)
---
## ✅ Fase 0 Concluída
Criei **5 arquivos** seguindo rigorosamente o ProDeNov:
### 📄 Documentos Criados
1. **`blitzplan_consult_pedagogico.md`** (~8 KB)
   - Blitzplan estendido com 3 fases detalhadas
   - W5H, matriz de contingência (Planos A/B/C), tasklist
   - Schema do banco separado, regras de ouro
2. **`learn_map.py`** (~12 KB)
   - Motor da trilha (Thoth)
   - 9 métodos públicos: `init_db`, `load_from_json`, `get_node`, `get_docs_for_node`, `get_prerequisites`, `get_next_nodes_for`, `get_all_nodes`, `validate_graph`, `render_tree`
   - Teste básico no `__main__`
3. **`learn_events.py`** (~10 KB)
   - Event sourcing do aprendiz (Hades)
   - 9 métodos públicos: `record`, `record_query`, `record_read`, `record_error`, `get_events`, `derive_state`, `triangulate`, `get_activity_timeline`, `count_events`, `clear_all`
   - Constantes de tipos de evento
   - Teste básico no `__main__`
4. **`learn_audit.py`** (~8 KB)
   - Auditoria do acervo (Anúbis)
   - 7 métodos públicos: `divergence`, `islands`, `blobs`, `orphan_keywords`, `stats`, `run_full_audit`, `render_report`
   - Triangulação de 3 sinais (path × difficulty × graph)
   - Teste básico no `__main__`
5. **`learn_cli.py`** (~10 KB)
   - Comandos CLI (Zeus)
   - 5 comandos: `audit`, `where`, `next`, `node`, `activity`
   - 6 funções de renderização com Rich
   - Função `register_learn_commands()` para integrar no `cmd_consult.py`
   - Teste básico no `__main__`
### 🎯 Princípios Respeitados
- ✅ **Zero Dependencies:** apenas stdlib + click + rich (já existentes)
- ✅ **Separação de Concerns:** cada módulo tem responsabilidade única
- ✅ **Banco separado:** `consult_learn.db` sobrevive a `build-graph`
- ✅ **Append-only:** eventos nunca são atualizados/deletados
- ✅ **Arquivos < 50KB:** todos entre 8-12 KB
- ✅ **Imports seguros:** try/except com fallback
- ✅ **Path relativo no topo:** conforme ProDeNov §2.1.1
- ✅ **Docstrings detalhados:** explicam o que cada método fará
- ✅ **NotImplementedError:** com mensagem clara da fase
- ✅ **Teste básico:** cada arquivo valida a si mesmo
### 📊 Status
```
FASE 0 — Placeholders ✅ CONCLUÍDA
├── T0.1 learn_map.py ✅
├── T0.2 learn_events.py ✅
├── T0.3 learn_audit.py ✅
├── T0.4 learn_cli.py ✅
├── T0.5 skill_tree_map.json ⏳ (próximo passo)
└── T0.6 Testar imports ⏳ (validar agora)
```
---
## ✅ Fase 1 — Implementação Completa
Reescrevi os 3 arquivos **completos** com todos os métodos implementados:
### 📄 Arquivos Corrigidos
1. **`learn_map.py`** (~12 KB) — Motor da Trilha
   - ✅ `init_db()` — Cria tabelas
   - ✅ `load_from_json()` — Carrega JSON e persiste no DB
   - ✅ `get_node()` — Retorna metadados de um nó
   - ✅ `get_docs_for_node()` — Lista documentos associados
   - ✅ `get_prerequisites()` — Lista pré-requisitos
   - ✅ `get_next_nodes_for()` — Calcula próximos nós elegíveis
   - ✅ `get_all_nodes()` — Lista todos os nós
   - ✅ `validate_graph()` — Valida integridade
   - ✅ `render_tree()` — Renderiza árvore em texto
2. **`learn_audit.py`** (~10 KB) — Auditoria do Acervo
   - ✅ `divergence()` — Detecta path vs difficulty divergentes
   - ✅ `islands()` — Detecta docs sem arestas no grafo
   - ✅ `blobs()` — Detecta docs > 8KB
   - ✅ `orphan_keywords()` — Detecta keywords com < 3 docs
   - ✅ `stats()` — Estatísticas gerais
   - ✅ `run_full_audit()` — Auditoria completa
   - ✅ `render_report()` — Renderiza relatório formatado
3. **`learn_cli.py`** (~10 KB) — Comandos CLI
   - ✅ `cmd_audit()` — Executa auditoria com flags
   - ✅ `cmd_where()` — Placeholder para Fase 2
   - ✅ `cmd_next()` — Sugere próximos nós
   - ✅ `cmd_node()` — Mostra detalhes de um nó
   - ✅ `cmd_activity()` — Placeholder para Fase 3
   - ✅ `render_divergence_table()` — Tabela Rich
   - ✅ `render_islands_table()` — Tabela Rich
   - ✅ `render_blobs_table()` — Tabela Rich
   - ✅ `render_next_nodes_table()` — Tabela Rich
---
# 📜 BLITZPLAN — `08_consult.lua`: Extração do Consult Studio para Módulo Independente
**Protocolo:** ProDeNov 1.2.1 | PASC-6.1 | W5H  
**Data:** 26/11/2026  
**Subsistemas:** `Apolo` (UI) · `Hermes` (Bridge Python↔Lua) · `Dionísio` (Doxly)  
**Arquivo-alvo:** `doxoade/commands/lite_xl_systems/template/08_consult.lua` (NOVO)  
**Arquivos impactados:** `08_pot_panel.lua` (refatoração), `08b_pot_panel_index_harvest.lua` (adaptação)  
**Status:** 📋 PLANEJAMENTO — aguardando validação para rascunho
---
## 0. Diagnóstico W5H
| Pergunta | Definição Tática |
|:---|:---|
| **O quê?** | Extrair toda a lógica do Consult Studio (busca, leitor, bridge, Ctrl+F, relacionados) do `08_pot_panel.lua` para um novo módulo `08_consult.lua`, deixando o pot panel focado apenas em scratchpad/dumppot/cheat sheet. |
| **Onde?** | Novo arquivo `template/08_consult.lua`. Refatoração cirúrgica em `08_pot_panel.lua`. Adaptação mínima em `08b_pot_panel_index_harvest.lua`. |
| **Por quê?** | O `08_pot_panel.lua` está com ~600+ linhas e misturando 3 responsabilidades distintas: (1) scratchpad persistente, (2) Consult Studio completo, (3) helpers compartilhados. Viola SoC (ProDeNov §2.1.6). Dificulta manutenção e impede evolução do Consult (autocomplete, harvest, taxonomia). |
| **Como?** | Extração por camadas: (1) criar `08_consult.lua` com as 2 views + bridge + comandos; (2) deixar no `08_pot_panel.lua` apenas helpers compartilhados + dumppot; (3) exportar views via `_G.DOXOADE_CONSULT_VIEWS` para manter compatibilidade com `08b`. |
| **Quanto?** | ~3-4h de trabalho. 3 arquivos impactados. Zero dependências externas. Cada arquivo < 50KB. |
| **Quem?** | `Apolo` (renderização das views) · `Hermes` (bridge Python) · `Ma'at` (validação de regressão). |
---
## 1. Análise do Estado Atual (Triangulação de Código)
### 1.1 O que está no `08_pot_panel.lua` hoje (~600 linhas)
| Bloco | Linhas aprox. | Responsabilidade | Deve migrar? |
|:---|:---:|:---|:---:|
| Helpers de path (`to_native_path`, `ensure_dir`, etc.) | ~40 | Infra compartilhada | ❌ FICA |
| `draw_rect_safe` / `draw_text_safe` | ~15 | Renderização segura | ❌ FICA (já duplicado no 13d) |
| `get_doxoade_python_exe` | ~30 | Bridge Python | ❌ FICA (usado por outros) |
| `parse_snippet_markers` / `draw_rich_snippet` | ~60 | Render FTS5 | ✅ MIGRA |
| Sintaxe Dumppot Markdown | ~20 | Scratchpad | ❌ FICA |
| Gestão do painel direito (`get_or_create_right_panel`, `open_in_right_panel`) | ~40 | Orquestração | ❌ FICA (compartilhado) |
| `ConsultSearchView` (classe completa) | ~120 | Busca | ✅ MIGRA |
| `ConsultDocReaderView` (com Ctrl+F) | ~200 | Leitor | ✅ MIGRA |
| `execute_docs_search_interactive` | ~60 | Orquestração de busca | ✅ MIGRA |
| `consult_bridge_call` + autocomplete/related | ~40 | Bridge Consult 2.0 | ✅ MIGRA |
| Comandos + keymaps | ~80 | Zeus | ✅ MIGRA |
**Resultado da extração:**
- `08_pot_panel.lua`: ~150 linhas (dumppot + cheat sheet + helpers)
- `08_consult.lua`: ~500 linhas (Consult Studio completo)
- `08b`: ~10 linhas de adaptação (apenas confirmar que `_G.DOXOADE_CONSULT_VIEWS` ainda existe)
### 1.2 Pontos Críticos de Compatibilidade
1. **`_G.DOXOADE_CONSULT_VIEWS`** — O `08b` depende disso. O novo módulo **deve** exportar no mesmo formato: `{ Search = ConsultSearchView, Reader = ConsultDocReaderView }`.
2. **`_G.DOXOADE_GET_PYTHON`** — O `08b` usa isso. Deve continuar sendo exportado pelo `08_pot_panel.lua` (onde `get_doxoade_python_exe` permanece).
3. **`open_in_right_panel`** — Função compartilhada. Deve ficar no `08_pot_panel.lua` e ser chamada pelo `08_consult.lua` via `_G` ou require.
4. **Ordem de carregamento** — O Lite XL carrega `08_*.lua` em ordem alfabética. `08_consult.lua` carrega **depois** de `08_pot_panel.lua` → OK, pois precisa dos helpers.
5. **`08b` carrega depois de `08_consult`** → OK, pois precisa das views exportadas.
---
## 2. Separação de Concerns (ProDeNov §2.1.6)
### Camada 1: `08_pot_panel.lua` (Scratchpad + Helpers)
- **Responsabilidade única:** Painel de notas persistentes (dumppot, cheat sheet, session log)
- **Exporta:** `open_in_right_panel`, `get_doxoade_python_exe`, `ensure_dir`, `to_native_path`
- **NÃO sabe:** Nada sobre Consult, FTS5, bridge Python
### Camada 2: `08_consult.lua` (Consult Studio)
- **Responsabilidade única:** Busca offline, leitura de docs, navegação pedagógica
- **Depende de:** `open_in_right_panel` (do 08_pot_panel)
- **Exporta:** `_G.DOXOADE_CONSULT_VIEWS` (Search + Reader)
- **Contém:**
  - `ConsultSearchView` (cards, hover, scrollbar, rich snippet)
  - `ConsultDocReaderView` (markdown, raw mode, seleção, Ctrl+F, relacionados)
  - `consult_bridge_call` + autocomplete + related_docs
  - `execute_docs_search_interactive` (orquestração)
  - Comandos: `doxoade:open-search-docs-hub`, `doxoade:consult-selection-or-word`, `doxoade:universal-find*`, `doxoade:consult-search-clear`
  - Keymaps: `F1`, `ctrl+alt+b`
### Camada 3: `08b_pot_panel_index_harvest.lua` (Índice + Colheita)
- **Responsabilidade única:** Chips "🗂️ Índice" e "🧾 Códigos" nos headers
- **Depende de:** `_G.DOXOADE_CONSULT_VIEWS` (do 08_consult)
- **Nenhuma mudança funcional** — apenas confirmar que o monkey-patch continua funcionando
---
## 3. Matriz de Contingência (ProDeNov §1.2.1)
### 🟢 Plano A (Principal — Recomendado)
**Extração completa com ponte mínima.**
- Criar `08_consult.lua` com ~500 linhas
- Reduzir `08_pot_panel.lua` para ~150 linhas
- Manter `_G.DOXOADE_CONSULT_VIEWS` e `_G.DOXOADE_GET_PYTHON`
- `08b` continua funcionando sem alterações
**Pré-requisito:** Ordem de carregamento alfabética do Lite XL (`08_` < `08b_` < `08_consult`... espera, `08_consult` viria **depois** de `08b` alfabeticamente). **PROBLEMA!**
**Solução:** Renomear para `08c_consult.lua` OU usar hook de inicialização tardia no `08b` (já existe — `core.add_thread` com 40 iterações de 0.1s).
**Decisão:** Manter nome `08_consult.lua` e confiar no retry loop do `08b` (já testado em produção).
### 🟡 Plano B (Fallback)
**Extração parcial — apenas as views.**
- Mover `ConsultSearchView` e `ConsultDocReaderView` para `08_consult.lua`
- Manter bridge, comandos e keymaps no `08_pot_panel.lua`
- Menos risco, mas não resolve o problema de SoC completamente
**Quando usar:** Se o Plano A quebrar o `08b` ou os keymaps.
### 🔴 Plano C (Degradação Graciosa)
**Não fazer a extração.**
- Manter tudo no `08_pot_panel.lua`
- Apenas reorganizar internamente (mover funções para o topo, agrupar por responsabilidade)
- Zero risco, zero ganho de SoC
**Quando usar:** Se o prazo for crítico (< 30min) ou se houver regressão nos Planos A/B.
---
## 4. Tasklist Detalhada (ProDeNov §1.2)
### 🔷 FASE 1 — Criação do `08_consult.lua` (~1h30)
- [ ] **T1.1** Criar arquivo `08_consult.lua` com cabeçalho ProDeNov (§2.1.1, §2.1.2)
  - **DoD:** Arquivo existe, tem docstring explicando responsabilidade única
- [ ] **T1.2** Mover imports e helpers de renderização (`draw_rect_safe`, `draw_text_safe`, `parse_snippet_markers`, `draw_rich_snippet`, `style_line_markdown`, `wrap_line`)
  - **DoD:** Helpers funcionam isoladamente
- [ ] **T1.3** Mover bridge Consult 2.0 (`consult_bridge_call`, `get_autocomplete_suggestions`, `get_related_docs`)
  - **DoD:** Bridge chama `consult_bridge.py` corretamente
- [ ] **T1.4** Mover `ConsultSearchView` (classe completa com `draw`, `on_mouse_moved`, `on_mouse_pressed`, `open_selected`)
  - **DoD:** Cards renderizam, hover funciona, clique abre doc
- [ ] **T1.5** Mover `ConsultDocReaderView` (classe completa com Ctrl+F, raw mode, seleção, relacionados)
  - **DoD:** Ctrl+F funciona, highlight visível, navegação F3/Shift+F3
- [ ] **T1.6** Mover `execute_docs_search_interactive` (orquestração)
  - **DoD:** Busca dispara subprocess Python e abre `ConsultSearchView`
- [ ] **T1.7** Mover comandos (`doxoade:open-search-docs-hub`, `doxoade:consult-selection-or-word`, `doxoade:universal-find*`, `doxoade:consult-search-clear`)
  - **DoD:** Comandos registrados no `command.add`
- [ ] **T1.8** Mover keymaps (`F1`, `ctrl+alt+b`)
  - **DoD:** Atalhos funcionam
- [ ] **T1.9** Exportar `_G.DOXOADE_CONSULT_VIEWS = { Search = ConsultSearchView, Reader = ConsultDocReaderView }`
  - **DoD:** `08b` consegue acessar as views
### 🔷 FASE 2 — Refatoração do `08_pot_panel.lua` (~45min)
- [ ] **T2.1** Remover blocos migrados (views, bridge, comandos, keymaps)
  - **DoD:** Arquivo reduzido para ~150 linhas
- [ ] **T2.2** Manter helpers compartilhados (`open_in_right_panel`, `get_doxoade_python_exe`, `ensure_dir`, `to_native_path`)
  - **DoD:** Funções ainda acessíveis via `_G` ou require
- [ ] **T2.3** Manter sintaxe Dumppot e gestão de scratchpad
  - **DoD:** `doxoade:open-pot-in-right-panel` ainda funciona
- [ ] **T2.4** Manter exportação `_G.DOXOADE_GET_PYTHON = get_doxoade_python_exe`
  - **DoD:** `08b` continua funcionando
### 🔷 FASE 3 — Validação de Regressão (~30min)
- [ ] **T3.1** Testar `doxoade:open-search-docs-hub` → busca → abre `ConsultSearchView`
  - **DoD:** Busca por "asyncio" retorna cards clicáveis
- [ ] **T3.2** Testar clique em card → abre `ConsultDocReaderView`
  - **DoD:** Documento renderiza com markdown formatado
- [ ] **T3.3** Testar Ctrl+F no reader
  - **DoD:** Highlight amarelo, F3/Shift+F3 navegam, Escape limpa
- [ ] **T3.4** Testar botão "🔗 Relacionados"
  - **DoD:** Panel lateral abre com docs similares
- [ ] **T3.5** Testar chips do `08b` ("🗂️ Índice", "🧾 Códigos")
  - **DoD:** Chips aparecem nos headers, clique funciona
- [ ] **T3.6** Testar `doxoade:open-pot-in-right-panel`
  - **DoD:** Dumppot abre normalmente (não quebrou)
- [ ] **T3.7** Validar tamanho dos arquivos
  - **DoD:** `08_pot_panel.lua` < 20KB, `08_consult.lua` < 30KB, `08b` < 10KB
### 🔷 FASE 4 — Documentação (~15min)
- [ ] **T4.1** Atualizar docstring do `08_pot_panel.lua` explicando a separação
- [ ] **T4.2** Adicionar comentário no `08_consult.lua` explicando dependência do `08_pot_panel`
- [ ] **T4.3** Registrar no `blitzplan_doxly_v4.md` que a Fase 1 foi executada
---
## 5. Orçamento de Tamanho
| Arquivo | Tamanho Atual | Tamanho Projetado | Limite |
|:---|:---:|:---:|:---:|
| `08_pot_panel.lua` | ~45 KB | ~15 KB | 50 KB ✅ |
| `08_consult.lua` | 0 KB | ~25 KB | 50 KB ✅ |
| `08b_pot_panel_index_harvest.lua` | ~8 KB | ~8 KB (inalterado) | 50 KB ✅ |
| **Total** | ~53 KB | ~48 KB | — |
**Ganho:** Redução de 5KB no total + SoC limpo.
---
## 6. Matriz de Riscos
| Risco | Probabilidade | Impacto | Mitigação |
|:---|:---:|:---:|:---|
| `08b` não encontra `_G.DOXOADE_CONSULT_VIEWS` (ordem de carregamento) | Média | Alto | `08b` já tem retry loop de 4s. Se falhar, Plano B. |
| `open_in_right_panel` não acessível pelo `08_consult` | Baixa | Alto | Exportar via `_G.DOXOADE_OPEN_RIGHT_PANEL` ou usar `require` relativo. |
| Keymaps conflitantes após migração | Baixa | Médio | Testar todos os atalhos na Fase 3. |
| `draw_rect_safe` duplicado (já existe no 13d) | Alta | Baixo | Manter duplicado — é intencional (blindagem). |
| `get_doxoade_python_exe` quebrar em outros módulos | Baixa | Alto | Manter no `08_pot_panel.lua` + exportar via `_G`. |
---
## 7. Ordem de Execução
```
[FASE 1: Criação do 08_consult.lua]
├── T1.1: Criar arquivo com cabeçalho
├── T1.2: Mover helpers de renderização
├── T1.3: Mover bridge Consult 2.0
├── T1.4: Mover ConsultSearchView
├── T1.5: Mover ConsultDocReaderView
├── T1.6: Mover execute_docs_search_interactive
├── T1.7: Mover comandos
├── T1.8: Mover keymaps
└── T1.9: Exportar _G.DOXOADE_CONSULT_VIEWS
[FASE 2: Refatoração do 08_pot_panel.lua]
├── T2.1: Remover blocos migrados
├── T2.2: Manter helpers compartilhados
├── T2.3: Manter Dumppot/scratchpad
└── T2.4: Manter _G.DOXOADE_GET_PYTHON
[FASE 3: Validação de Regressão]
├── T3.1-T3.7: Testes funcionais
└── T3.7: Validar tamanhos
[FASE 4: Documentação]
└── T4.1-T4.3: Atualizar docstrings e blitzplan
```
---
## 8. Planos B / C (Detalhados)
### Plano B — Extração Parcial
**Quando:** Se o Plano A quebrar o `08b` ou os keymaps.
**O que fazer:**
- Mover **apenas** `ConsultSearchView` e `ConsultDocReaderView` para `08_consult.lua`
- Manter bridge, comandos e keymaps no `08_pot_panel.lua`
- `08_pot_panel.lua` fica com ~350 linhas (ainda grande, mas melhor)
- `08_consult.lua` fica com ~250 linhas
**Trade-off:** SoC incompleto, mas zero risco de regressão no `08b`.
### Plano C — Apenas Reorganização Interna
**Quando:** Se o prazo for crítico (< 30min) ou se houver regressão nos Planos A/B.
**O que fazer:**
- Não criar `08_consult.lua`
- Apenas reorganizar o `08_pot_panel.lua` internamente:
  - Mover funções para o topo (helpers primeiro)
  - Agrupar por responsabilidade (comentários de seção)
  - Adicionar docstrings explicando cada bloco
- `08_pot_panel.lua` continua com ~45KB, mas mais legível
**Trade-off:** Zero ganho de SoC, mas zero risco.
---
## 9. Critérios de Aceite (DoD Geral)
- ✅ `08_consult.lua` criado com < 30KB
- ✅ `08_pot_panel.lua` reduzido para < 20KB
- ✅ `08b` continua funcionando sem alterações
- ✅ Todos os comandos do Consult registrados e funcionais
- ✅ Ctrl+F funciona no reader (highlight + navegação)
- ✅ Botão "🔗 Relacionados" abre panel lateral
- ✅ Chips do `08b` (Índice + Códigos) aparecem nos headers
- ✅ Dumppot/scratchpad continua funcionando
- ✅ Zero erros no log do Lite XL (`core.log` limpo)
- ✅ Keymaps funcionam (`F1`, `ctrl+alt+b`, `ctrl+f`, `F3`, `Shift+F3`, `Escape`)
---
## 10. Próximo Passo
O planejamento está completo. Para avançar para o **rascunho**, preciso que você valide:
1. **Plano A é aceitável?** (extração completa com retry loop do `08b`)
2. **Ou prefere Plano B?** (extração parcial, mais conservador)
3. **Alguma preocupação específica?** (ex: ordem de carregamento, keymaps, bridge)
Assim que você aprovar, eu gero o rascunho do `08_consult.lua` seguindo o ProDeNov §2.1 (cabeçalho, imports, esboço de funções, integração).
````

### ⚡ [Anúbis] `doxoade/commands/consult_systems/blitzplan_bucket_a_pedagogico.md`
- **Complexity:** 0 | **Status:** corrupt

````markdown
# 📜 BLITZPLAN — Bucket A Pedagógico (Camadas 1 e 2)
**Protocolo:** ProDeNov 1.2.1 | PASC-6.1 | W5H  
**Data:** 22/11/2026  
**Subsistemas:** Thoth (parsing) · Hades (FTS5) · Zeus (CLI)  
**Arquivo-alvo:** `doxoade/docs/Protocols/blitzplan_bucket_a_pedagogico.md`  
**Status:** 📋 RASCUNHO — aguardando validação para implementação da Camada 1
---
## 0. Diagnóstico W5H
| Pergunta | Definição Tática |
|:---|:---|
| **O quê?** | Criar 2 camadas pedagógicas de documentação C/Python: **Camada 1** (30 erros clássicos com sintoma/causa/correção) + **Camada 2** (15 categorias de diagnóstico agrupadas por sintoma). |
| **Onde?** | `doxoade/commands/consult_systems/converters/` (converters Python) + `~/.doxoade/consult/canonical/` (JSONL canônico). |
| **Por quê?** | O Bucket A original era só referência técnica (GCC/Clang docs). O dev precisa de **aprendizado prático** — não só "o que é `-Wimplicit-function-declaration`", mas "como diagnosticar e corrigir". |
| **Como?** | (1) Converter Python que gera JSONL canônico; (2) Ingestão via `doxoade consult ingest bucket_a_classic_errors`; (3) Indexação FTS5 automática. |
| **Quanto?** | ~105 KB total (60 KB Camada 1 + 45 KB Camada 2). Tempo de ingestão: ~2s. Zero dependências externas. |
| **Quem?** | Thoth (parsing dos converters) · Hades (FTS5) · Zeus (CLI `consult ingest`). |
---
## 1. Camada 1 — "Erros Clássicos" (30 documentos)
### 1.1 Formato Padrão de Cada Documento
```markdown
# Erro: "<mensagem exata do erro>"
## Sintoma
<mensagem de erro completa, com flags do compilador>
## Causa
<explicação concisa de por que o erro ocorre>
## Exemplo que GERA o erro
```c
// ❌ Código que produz o erro
<snippet de 5-10 linhas>
```
## Correção
```c
// ✅ Código corrigido
<snippet de 5-10 linhas>
```
## Prevenção
- <dica 1>
- <dica 2>
- <dica 3>
## Referência
- GCC: `<flag ou documentação>`
- Clang: `<diagnostic ID>`
- Consult: `<path de documento relacionado>`
```
### 1.2 Lista dos 30 Erros Clássicos
#### **Erros de Compilação C/C++ (15)**
| # | Erro | Categoria | Prioridade |
|:---|:---|:---|:---|
| 1 | `implicit declaration of function 'X'` | Declaração | 🔴 Alta |
| 2 | `undefined reference to 'X'` | Linker | 🔴 Alta |
| 3 | `multiple definition of 'X'` | Linker | 🟡 Média |
| 4 | `expected ';' before '}'` | Sintaxe | 🟢 Baixa |
| 5 | `expected ')' before 'X'` | Sintaxe | 🟢 Baixa |
| 6 | `incompatible pointer types` | Tipo | 🔴 Alta |
| 7 | `dereferencing pointer to incomplete type` | Ponteiro | 🔴 Alta |
| 8 | `assignment makes integer from pointer without a cast` | Tipo | 🟡 Média |
| 9 | `passing argument 'N' of 'X' makes pointer from integer` | Tipo | 🟡 Média |
| 10 | `control reaches end of non-void function` | Declaração | 🟡 Média |
| 11 | `unused variable 'X'` | Warning | 🟢 Baixa |
| 12 | `format '%d' expects argument of type 'int', but argument has type 'long'` | Tipo | 🟡 Média |
| 13 | `comparison between pointer and integer` | Tipo | 🔴 Alta |
| 14 | `array subscript is above array bounds` | Memória | 🔴 Alta |
| 15 | `stack smashing detected` | Segurança | 🔴 Alta |
#### **Erros de Linker (5)**
| # | Erro | Categoria | Prioridade |
|:---|:---|:---|:---|
| 16 | `undefined reference to 'main'` | Linker | 🔴 Alta |
| 17 | `cannot find -l<library>` | Linker | 🟡 Média |
| 18 | `relocation truncated to fit` | Linker | 🟢 Baixa |
| 19 | `duplicate symbol '_X'` | Linker | 🟡 Média |
| 20 | `section type conflict for 'X'` | Linker | 🟢 Baixa |
#### **Erros de Runtime C (5)**
| # | Erro | Categoria | Prioridade |
|:---|:---|:---|:---|
| 21 | `Segmentation fault (core dumped)` | Runtime | 🔴 Alta |
| 22 | `Bus error (core dumped)` | Runtime | 🟡 Média |
| 23 | `double free or corruption` | Memória | 🔴 Alta |
| 24 | `heap-buffer-overflow` (ASan) | Sanitizer | 🔴 Alta |
| 25 | `use-after-free` (ASan) | Sanitizer | 🔴 Alta |
#### **Erros Python Comuns (5)**
| # | Erro | Categoria | Prioridade |
|:---|:---|:---|:---|
| 26 | `ModuleNotFoundError: No module named 'X'` | Import | 🔴 Alta |
| 27 | `IndentationError: unexpected indent` | Sintaxe | 🟢 Baixa |
| 28 | `TypeError: 'NoneType' object is not subscriptable` | Tipo | 🔴 Alta |
| 29 | `FileNotFoundError: [Errno 2] No such file or directory` | IO | 🟡 Média |
| 30 | `SyntaxError: invalid syntax` | Sintaxe | 🟢 Baixa |
### 1.3 Exemplo Concreto (Erro #1)
```markdown
# Erro: "implicit declaration of function 'printf'"
## Sintoma
```
warning: implicit declaration of function 'printf' [-Wimplicit-function-declaration]
note: include '<stdio.h>' or provide a declaration of 'printf'
```
## Causa
Você usou `printf()` sem incluir `<stdio.h>`. O compilador não conhece a função e assume uma assinatura genérica (retorno `int`, argumentos desconhecidos), o que pode causar comportamento indefinido.
## Exemplo que GERA o erro
```c
// ❌ missing_include.c
int main() {
    printf("Hello, world!\n");  // printf não foi declarado
    return 0;
}
```
**Compilação:**
```bash
$ gcc -Wall -Wextra missing_include.c
missing_include.c: In function 'main':
missing_include.c:3:5: warning: implicit declaration of function 'printf' [-Wimplicit-function-declaration]
    3 |     printf("Hello, world!\n");
      |     ^~~~~~
```
## Correção
```c
// ✅ missing_include_fixed.c
#include <stdio.h>  // Adicione este header
int main() {
    printf("Hello, world!\n");
    return 0;
}
```
## Prevenção
- Sempre inclua os headers das funções que usar (`man 3 printf` mostra `#include <stdio.h>`)
- Use `-Wall -Wextra -Werror` para transformar warnings em erros
- No GCC 14+, `-Wimplicit-function-declaration` é **erro por padrão** (não warning)
- Use `clang-tidy` para detectar includes faltantes automaticamente
## Referência
- GCC: `-Wimplicit-function-declaration` (https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html)
- Clang: `err_implicit_function_declaration` (https://clang.llvm.org/docs/DiagnosticsReference.html)
- Consult: `c/gcc/porting/gcc-14` (mudança de warning → error)
```
### 1.4 Estratégia de Implementação
**Opção A: Gerar automaticamente a partir do GCC/Clang docs** (recomendada)
- Extrair diagnostics do `gcc.gnu.org` e `clang.llvm.org`
- Gerar exemplos mínimos com LLM local (ou manualmente para os 30)
- **Pró:** Rápido, consistente, cobre todos os diagnostics
- **Contra:** Exemplos podem ser genéricos demais
**Opção B: Escrever manualmente os 30 documentos**
- Baseado em experiência prática
- **Pró:** Exemplos realistas, dicas de prevenção práticas
- **Contra:** ~2h de trabalho manual
**Minha recomendação:** **Opção B** para os 15 erros C/C++ de alta prioridade (#1-#15), **Opção A** para os 15 restantes (linker/runtime/Python).
---
## 2. Camada 2 — "Diagnóstico por Sintoma" (15 documentos)
### 2.1 Formato Padrão de Cada Documento
```markdown
# Diagnóstico: "<categoria de sintoma>"
## O que significa
<explicação concisa da categoria>
## Causas comuns
1. <causa 1>
2. <causa 2>
3. <causa 3>
## Como diagnosticar
```bash
# Passo 1: <comando ou técnica>
<comando>
# Passo 2: <comando ou técnica>
<comando>
```
## Exemplos relacionados
- `<path de documento da Camada 1>`
- `<path de documento da Camada 1>`
- `<path de documento da Camada 1>`
## Referência completa
- GCC: `<link>`
- Clang: `<link>`
- Consult: `<path de documento de referência>`
```
### 2.2 Lista das 15 Categorias de Diagnóstico
| # | Categoria | Erros da Camada 1 Relacionados | Prioridade |
|:---|:---|:---|:---|
| 1 | **Erros de Declaração e Definição** | #1, #10, #16 | 🔴 Alta |
| 2 | **Erros de Tipo e Conversão** | #6, #8, #9, #12, #13, #28 | 🔴 Alta |
| 3 | **Erros de Memória e Ponteiros** | #7, #14, #21, #22, #23, #24, #25 | 🔴 Alta |
| 4 | **Erros de Linker** | #2, #3, #16, #17, #18, #19, #20 | 🔴 Alta |
| 5 | **Erros de Sintaxe** | #4, #5, #27, #30 | 🟢 Baixa |
| 6 | **Erros de Compilação GCC/Clang** | #1, #6, #11, #12 | 🟡 Média |
| 7 | **Erros de Porting entre Versões** | #15 (GCC 14) | 🟡 Média |
| 8 | **Erros de Runtime (SIGSEGV, SIGBUS)** | #21, #22 | 🔴 Alta |
| 9 | **Erros de Sanitizers (ASan, UBSan, TSan)** | #24, #25 | 🔴 Alta |
| 10 | **Erros de Build System (Make, CMake)** | #2, #17 | 🟡 Média |
| 11 | **Erros de Ambiente Virtual Python** | #26 | 🟡 Média |
| 12 | **Erros de Import e Módulo** | #26 | 🟡 Média |
| 13 | **Erros de Concorrência (threads, GIL)** | #25 (use-after-free em threads) | 🟡 Média |
| 14 | **Erros de Performance e Otimização** | #11 (unused variable) | 🟢 Baixa |
| 15 | **Erros de Segurança (buffer overflow, format string)** | #14, #15, #24 | 🔴 Alta |
### 2.3 Exemplo Concreto (Categoria #3)
```markdown
# Diagnóstico: "Erros de Memória e Ponteiros"
## O que significa
Erros relacionados a acesso inválido de memória: ponteiros nulos, dangling pointers, buffer overflows, use-after-free. São os erros mais difíceis de debugar em C/C++ porque o comportamento é indefinido (pode funcionar em alguns runs e falhar em outros).
## Causas comuns
1. **Dereferenciar ponteiro nulo:** `int *p = NULL; *p = 42;`
2. **Acessar array fora dos limites:** `int arr[10]; arr[10] = 42;` (índice 10 é inválido)
3. **Use-after-free:** `free(p); *p = 42;` (usar ponteiro após liberar)
4. **Double free:** `free(p); free(p);` (liberar mesma memória duas vezes)
5. **Buffer overflow:** `char buf[10]; strcpy(buf, "string muito longa");`
## Como diagnosticar
### Passo 1: Compile com sanitizers
```bash
# AddressSanitizer (ASan) — detecta buffer overflow, use-after-free, double free
gcc -fsanitize=address -g programa.c -o programa
./programa
# UndefinedBehaviorSanitizer (UBSan) — detecta comportamento indefinido
gcc -fsanitize=undefined -g programa.c -o programa
./programa
# ThreadSanitizer (TSan) — detecta race conditions
gcc -fsanitize=thread -g programa.c -o programa
./programa
```
### Passo 2: Use Valgrind (alternativa ao ASan)
```bash
valgrind --leak-check=full --show-leak-kinds=all ./programa
```
### Passo 3: Analise o stack trace
```
==12345==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x602000000010
    #0 0x401234 in main programa.c:10
    #1 0x7f1234567890 in __libc_start_main
```
- Linha 1: tipo do erro (`heap-buffer-overflow`)
- Linha 2: localização exata (`programa.c:10`)
## Exemplos relacionados
- `c/errors/classic/segmentation_fault` (Camada 1, #21)
- `c/errors/classic/double_free` (Camada 1, #23)
- `c/errors/classic/heap_buffer_overflow` (Camada 1, #24)
- `c/errors/classic/use_after_free` (Camada 1, #25)
- `c/errors/classic/array_subscript_above_bounds` (Camada 1, #14)
## Referência completa
- GCC: `-fsanitize=address,undefined,thread` (https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html)
- Clang: https://clang.llvm.org/docs/AddressSanitizer.html
- Valgrind: https://valgrind.org/docs/manual/quick-start.html
- Consult: `c/sanitizer/asan`, `c/sanitizer/ubsan`, `c/sanitizer/tsan`
```
---
## 3. Estrutura de Arquivos Proposta
```
doxoade/commands/consult_systems/converters/
├── bucket_a_classic_errors_converter.py    # Camada 1 (30 erros)
└── bucket_a_diagnosis_categories_converter.py  # Camada 2 (15 categorias)
~/.doxoade/consult/canonical/
├── bucket_a_classic_errors.jsonl           # ~60 KB
└── bucket_a_diagnosis_categories.jsonl     # ~45 KB
```
### 3.1 Schema JSONL (Camada 1)
```json
{
  "path": "c/errors/classic/implicit_declaration",
  "category": "c_errors_classic",
  "title": "Erro: implicit declaration of function 'printf'",
  "keywords": "implicit declaration function printf warning gcc clang",
  "content": "# Erro: \"implicit declaration of function 'printf'\"\n\n## Sintoma\n...\n\n## Causa\n...\n\n## Exemplo que GERA o erro\n...\n\n## Correção\n...\n\n## Prevenção\n...\n\n## Referência\n...",
  "tags": ["c", "gcc", "clang", "warning", "implicit-declaration"],
  "difficulty": "beginner",
  "related_paths": ["c/gcc/porting/gcc-14", "c/clang/diag/err_implicit_function_declaration"]
}
```
### 3.2 Schema JSONL (Camada 2)
```json
{
  "path": "c/diagnosis/memory_and_pointers",
  "category": "c_diagnosis",
  "title": "Diagnóstico: Erros de Memória e Ponteiros",
  "keywords": "memory pointer segmentation fault asan valgrind buffer overflow",
  "content": "# Diagnóstico: \"Erros de Memória e Ponteiros\"\n\n## O que significa\n...\n\n## Causas comuns\n...\n\n## Como diagnosticar\n...\n\n## Exemplos relacionados\n...\n\n## Referência completa\n...",
  "tags": ["c", "memory", "pointer", "asan", "valgrind"],
  "difficulty": "intermediate",
  "related_paths": ["c/errors/classic/segmentation_fault", "c/errors/classic/heap_buffer_overflow"]
}
```
---
## 4. Tasklist Detalhada
### Camada 1 — Erros Clássicos (30 documentos)
- [ ] **T1.1** Criar `bucket_a_classic_errors_converter.py` (estrutura base)
- [ ] **T1.2** Escrever manualmente os 15 erros C/C++ de alta prioridade (#1-#15)
- [ ] **T1.3** Gerar automaticamente os 5 erros de linker (#16-#20) a partir do GCC docs
- [ ] **T1.4** Gerar automaticamente os 5 erros de runtime (#21-#25) a partir do ASan docs
- [ ] **T1.5** Escrever manualmente os 5 erros Python (#26-#30)
- [ ] **T1.6** Testar ingestão: `doxoade consult ingest bucket_a_classic_errors`
- [ ] **T1.7** Validar busca: `doxoade consult search "implicit declaration"`
### Camada 2 — Diagnóstico por Sintoma (15 documentos)
- [ ] **T2.1** Criar `bucket_a_diagnosis_categories_converter.py` (estrutura base)
- [ ] **T2.2** Escrever manualmente as 5 categorias de alta prioridade (#1-#5)
- [ ] **T2.3** Gerar automaticamente as 10 categorias restantes (#6-#15)
- [ ] **T2.4** Testar ingestão: `doxoade consult ingest bucket_a_diagnosis`
- [ ] **T2.5** Validar busca: `doxoade consult search "memory pointer diagnosis"`
### Integração e Validação
- [ ] **T3.1** Adicionar ambos converters no `_get_converter_registry()` do `cmd_consult.py`
- [ ] **T3.2** Rebuild do grafo: `doxoade consult build-graph`
- [ ] **T3.3** Testar navegação: `doxoade consult map c/errors/classic`
- [ ] **T3.4** Testar autocomplete: `doxoade consult search --expand "segfault"`
---
## 5. Critérios de Aceite (DoD)
### Camada 1
- [ ] 30 documentos JSONL válidos
- [ ] Cada documento tem: sintoma, causa, exemplo de erro, correção, prevenção, referência
- [ ] Busca por mensagem exata retorna o documento correto (ex: `consult search "implicit declaration"`)
- [ ] Busca por categoria retorna múltiplos documentos (ex: `consult search "linker error"`)
### Camada 2
- [ ] 15 documentos JSONL válidos
- [ ] Cada documento tem: significado, causas comuns, como diagnosticar, exemplos relacionados, referência
- [ ] Links cruzados com Camada 1 funcionam (ex: `c/diagnosis/memory_and_pointers` → `c/errors/classic/segmentation_fault`)
- [ ] Busca por sintoma retorna a categoria correta (ex: `consult search "memory pointer"`)
### Integração
- [ ] `doxoade consult map c/errors/classic` mostra 30 nós
- [ ] `doxoade consult map c/diagnosis` mostra 15 nós
- [ ] `doxoade consult search --expand "segfault"` retorna documentos da Camada 1 e Camada 2
- [ ] Grafo de relações conecta documentos relacionados (ex: `segmentation_fault` ↔ `memory_and_pointers`)
---
## 6. Orçamento de Tamanho
| Componente | Tamanho Estimado |
|:---|:---|
| Camada 1 (30 docs × 2 KB) | ~60 KB |
| Camada 2 (15 docs × 3 KB) | ~45 KB |
| Converters Python (2 arquivos) | ~10 KB |
| **Total** | **~115 KB** |
**Status:** Dentro do orçamento de 10 MB para o Bucket A completo (Camada 3 terá ~10 MB de referência GCC/Clang).
---
## 7. Planos B / C
### Plano B (Camada 1)
Se escrever manualmente os 30 documentos levar muito tempo (>3h), gerar todos automaticamente a partir do GCC/Clang docs e revisar apenas os 10 de alta prioridade.
### Plano C (Camada 2)
Se as 15 categorias forem demais, consolidar em 8 categorias maiores:
1. Erros de Compilação
2. Erros de Linker
3. Erros de Memória
4. Erros de Sintaxe
5. Erros de Tipo
6. Erros de Runtime
7. Erros de Build System
8. Erros de Ambiente
---
## 8. Ordem de Execução
```
[FASE 1: Camada 1 — Erros Clássicos]
├── T1.1: Criar converter base
├── T1.2: Escrever 15 erros C/C++ manualmente
├── T1.3: Gerar 5 erros de linker automaticamente
├── T1.4: Gerar 5 erros de runtime automaticamente
├── T1.5: Escrever 5 erros Python manualmente
├── T1.6: Testar ingestão
└── T1.7: Validar busca
[FASE 2: Camada 2 — Diagnóstico por Sintoma]
├── T2.1: Criar converter base
├── T2.2: Escrever 5 categorias manualmente
├── T2.3: Gerar 10 categorias automaticamente
├── T2.4: Testar ingestão
└── T2.5: Validar busca
[FASE 3: Integração]
├── T3.1: Registrar converters
├── T3.2: Rebuild do grafo
├── T3.3: Testar navegação
└── T3.4: Testar autocomplete
```
---
## 9. Referências
- `blitzplan_doxly_v4.md` — plano Doxly V4 (Ctrl+F, Índice, Harvest)
- `blitz_err_fonts.md` — plano original de erros e fontes
- GCC Warning Options: https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html
- Clang Diagnostics: https://clang.llvm.org/docs/DiagnosticsReference.html
- ASan Documentation: https://clang.llvm.org/docs/AddressSanitizer.html
---
**Última atualização:** 22/11/2026  
**Responsável:** Victor Alexandre  
**Status:** 📋 RASCUNHO — aguardando validação para implementação da Camada 1
---
## 🎯 Próximo Passo
O rascunho está completo. Quer que eu:
1. **Comece a implementar a Camada 1** (criar o converter + escrever os 15 erros C/C++ manualmente)?
2. **Ajuste algo no rascunho** (ex: mudar a lista de erros, alterar o formato)?
3. **Avance direto para a Camada 2** (pular a Camada 1)?
**Minha recomendação:** Opção 1 — implementar a Camada 1 primeiro, porque é a base pedagógica e tem maior ROI imediato.
````

### ⚡ [Anúbis] `doxoade/commands/consult_systems/blitzplan_polish_v1.md`
- **Complexity:** 0 | **Status:** corrupt

````markdown
# 📜 BLITZPLAN — POLISH E EXPANSÃO DO CONSULT (FASE 5)
**Protocolo:** ProDeNov 1.2.1 | PASC-6.1
**Data:** 2026-10-21
**Subsistemas:** Thoth (parsing) / Hades (FTS5) / Apolo (CLI) / Dionísio (Doxly)
**Status:** 📋 Aguardando início
---
## 1. Contexto e Objetivos (W5)
- **O quê:** Resolver os 5 bugs conhecidos (P1–P5) e avaliar 3 expansões opcionais (30 Seconds of Python, PEPs históricas, DevDocs).
- **Quem:** Equipe Doxoade (dev + CI).
- **Onde:** `consult_systems/converters/`, `doc_indexer.py`, `README.md`.
- **Quando:** Após a consolidação do corpus atual (1685 docs).
- **Por quê:** O corpus está 100% funcional, mas há ruído visual (P1), imagens quebradas (P4) e inconsistências de URL (P2). O polish garante **UX consistente** para o `brunnr` e para o dev final.
- **Origem e Consequências:** Bugs surgiram durante a Fase 1–4 por limitações dos HTMLs originais (Furo, Sphinx) e por paths curtos do Git converter.
---
## 2. Taxonomia de Complexidade (Regra 0.0–0.4 ProDeNov)
| Vetor | Classificação | Mitigação |
|---|---|---|
| **0.0 Thirdparty** | Baixa | Apenas `re`/`ast` stdlib. Sem deps externas. |
| **0.1 Devflow** | Média | Cada patch testado isoladamente antes do próximo. |
| **0.2 Rabbit Hole** | Baixa | Polish é cirúrgico; expansão tem plano B. |
| **0.3 Sensibilidade** | Baixa | Nenhuma mudança no hotpath do Doxly. |
| **0.4 Revisitar** | Baixa | Documentação clara para retomada. |
---
## 3. Fases de Execução (Regra 1.2.1)
### 🧹 FASE 5.1 — Polish Cirúrgico (P1–P4)
**Ordem recomendada:** P2 → P4 → P1 → P3.
#### 🔹 P2 — Corrigir URLs do Rich (5 min)
- **Problema:** 4 páginas do Rich (`table.html`, `protocols.html`, `highlighter.html`, `json.html`) falharam no download.
- **Solução:** Ajustar `LIBRARIES["rich"]["pages"]` no `click_rich_pytest_converter.py` — as URLs corretas podem ser:
  - `table.html` → `tables.html`
  - `protocols.html` → `protocol.html`
  - `highlighter.html` → `highlighting.html`
  - `json.html` → `pretty.html#pretty-printing-json` (ou já coberto por `pretty`)
- **DoD:** `ingest automation` retorna `43/43 páginas`.
- **Plano B:** Se os URLs mudaram de novo, buscar o índice (`index.html`) e fazer crawl dinâmico dos `<a href>`.
#### 🔹 P4 — Imagens quebradas do Git (10 min)
- **Problema:** Docs do Git têm `![](./images/github-page.png)` que não renderiza no Doxly.
- **Solução:** No `_clean_markdown` do `git_github_converter.py`, remover as linhas de imagem:
  ```python
  text = re.sub(r'!\[[^\]]*\]\(\./images/[^)]+\)', '', text)
  ```
- **DoD:** `search "git push"` → snippet sem `![](./images/)`.
- **Plano B:** Manter as imagens (o Doxly 19a já tem handler de `[DOX-IMG]`, mas não de `![]()`).
#### 🔹 P1 — Menu Furo do Pytest (30 min)
- **Problema:** Docs do Pytest têm o menu "Skip to content / Light mode / Dark mode" no topo.
- **Solução:** Adicionar método `_clean_navigation_boilerplate` no `click_rich_pytest_converter.py`:
  ```python
  def _clean_navigation_boilerplate(self, md: str) -> str:
      # Remove menu do topo
      md = re.sub(
          r"(?is)^\s*(?:Menu|Expand|Light mode|Dark mode|Skip to content|"
          r"Auto light/dark[^\n]*|pytest documentation|Get Started|"
          r"How to invoke[^\n]*|How to write[^\n]*|How to use[^\n]*|"
          r"How to mark[^\n]*|How to parametrize[^\n]*|"
          r"How to run doctests[^\n]*|How to re-run[^\n]*)\s*\n",
          "", md, flags=re.IGNORECASE
      )
      # Remove "On this page" no final
      md = re.sub(r"(?is)\n(?:On this page|Previous|Copyright ©)[^\n]*\n.*$", "", md)
      return md.strip()
  ```
- **DoD:** `read python/automation/pytest/fixture` começa com `# Fixture Reference`, sem menu.
- **Plano B:** Se a limpeza regex apagar conteúdo válido, reverter para a versão anterior.
#### 🔹 P3 — PTY fallback (opcional, 1h)
- **Problema:** `pty_file_daemon.py` falha sem Admin.
- **Solução:** Já implementada nos patches anteriores (não aplicados). Aplicar apenas se o ambiente rodar sem Admin.
- **DoD:** `doxoade doxly deploy test` num terminal comum → abre `cmd.exe` elevado via UAC.
- **Plano B:** Manter produção sempre em Admin (atual) e documentar no README.
---
### 📈 FASE 5.2 — Expansão Opcional (Cat 5)
Avaliar 3 fontes complementares que **agregam valor sem inflar** o banco:
#### 🔹 Cat 5.1 — 30 Seconds of Python (opcional, 15 min)
- **Fonte:** `github.com/30-seconds/30-seconds-of-python` (arquivado em 2023).
- **Formato:** Markdown com snippets curtos (~150).
- **Ganho:** Snippets de 3-10 linhas para consulta rápida.
- **Converter:** Clone o ZIP e itere sobre `snippets/*.md`.
- **Impacto no banco:** +150 docs, +200 KB.
- **Decisão:** ✅ Se o usuário quiser snippets rápidos.
#### 🔹 Cat 5.2 — PEPs Históricas (opcional, 30 min)
- **Fonte:** `peps.python.org/pep-XXXX` (todas as PEPs Final).
- **Ganho:** Cobertura completa de tipagem, async, decorators.
- **Converter:** Lista fixa de 20–30 PEPs adicionais (PEP 3107, 3155, 435, 442, 492, 519, 526, 544, 585, 591, 593, 604, 612, 646, 647, 655, 673, 675, 695).
- **Impacto:** +30 docs, +600 KB.
- **Decisão:** ⏳ Só se o `brunnr` precisar de contratos históricos.
#### 🔹 Cat 5.3 — DevDocs Scraped Reference (opcional, 1h)
- **Fonte:** `devdocs.io` (HTML parseado).
- **Ganho:** Docs de bibliotecas de terceiros (requests, numpy, pandas, django).
- **Impacto:** +500 docs, +5 MB.
- **Decisão:** ❌ Fase 5.3 fica para depois do polish. Prioriza Cat 5.1.
---
### 🔧 FASE 5.3 — Melhoria de Infraestrutura (opcional)
#### 🔹 P6 — `run_read.py` inline vs `read_doc_as_markdown` (30 min)
- **Problema:** O `08_pot_panel.lua` tem 3 versões do `read_doc_as_markdown` (inline, `cmd_consult` e `doc_indexer`). Se divergirem, o Doxly quebra.
- **Solução:** Extrair a função para `doxoade/tools/consult_reader.py` e usar de todos os lugares.
- **Impacto:** Manutenção simplificada.
#### 🔹 P7 — Compressão dos `.jsonl` canônicos (1h)
- **Problema:** 12 arquivos em `~/.doxoade/consult/canonical/` somam ~15 MB.
- **Solução:** Aplicar `dict_learner.compress_file_for_backup` (já existe) com `zstd + dict`.
- **Impacto:** ~15 MB → ~3 MB. **Não afeta** o FTS5 (que já está descomprimido por design).
- **Decisão:** ⏳ Só se o disco ficar apertado.
---
## 4. Ordem de Execução Recomendada
```
[Fase 5.1 — Polish] → P2 → P4 → P1 → P3 (opcional)
                              │
                              ▼
[Fase 5.2 — Expansão] → Cat 5.1 (30s Python) → Cat 5.2 (PEPs) → Cat 5.3 (DevDocs)
                              │
                              ▼
[Fase 5.3 — Infra]    → P6 (refactor reader) → P7 (compressão)
                              │
                              ▼
[Fase 6 — Consolidação Final] → README v2 + docs oficiais
```
---
## 5. Matriz de Testes (DoD)
| ID | Teste | Comando | Esperado |
|---|---|---|---|
| **T-5.1.1** | Rich: 43 páginas | `doxoade consult ingest automation` | `43/43` |
| **T-5.1.2** | Git: sem imagens quebradas | `doxoade consult search "git push"` | Sem `![](./images/)` |
| **T-5.1.3** | Pytest: sem menu Furo | `doxoade consult read python/automation/pytest/fixture` | Começa com `# Fixture Reference` |
| **T-5.2.1** | 30s Python: 150 snippets | `doxoade consult ingest 30seconds` | `~150` docs |
| **T-5.3.1** | Reader refactor: Doxly abre | `doxoade doxly deploy test` + clicar card | Abre em ≤ 2s |
| **T-5.3.2** | Compressão: ~3 MB | `ls -la ~/.doxoade/consult/canonical/` | < 5 MB total |
---
## 6. Tasklist
### Fase 5.1 — Polish
- [ ] **P2:** Corrigir 4 URLs do Rich em `click_rich_pytest_converter.py`.
- [ ] **P4:** Remover `![]()` de imagens no `git_github_converter.py`.
- [ ] **P1:** Adicionar `_clean_navigation_boilerplate` em `click_rich_pytest_converter.py`.
- [ ] **P3:** (Opcional) Aplicar patches do PTY fallback.
### Fase 5.2 — Expansão (decidir o que incluir)
- [ ] **Cat 5.1:** `30_seconds_converter.py` — 30 Seconds of Python.
- [ ] **Cat 5.2:** Expandir `peps_converter.py` com 20–30 PEPs adicionais.
- [ ] **Cat 5.3:** `devdocs_converter.py` — DevDocs Scraped Reference (futuro).
### Fase 5.3 — Infra
- [ ] **P6:** Extrair `read_doc_as_markdown` para `doxoade/tools/consult_reader.py`.
- [ ] **P7:** Comprimir `.jsonl` com `dict_learner`.
### Fase 6 — Consolidação
- [ ] Atualizar README v2 com Cat 5.1/5.2 se aplicadas.
- [ ] Gerar `chief_dossier_consult.xml` (dossiê completo do subsistema).
- [ ] Documentar no `docs/Research/`.
---
## 7. Critérios de Aceite
- ✅ Zero timeout no Doxly ao abrir qualquer card (`[CONSULT READ] Sucesso em < 3000ms`).
- ✅ Zero menu Furo nos docs de Pytest.
- ✅ Zero imagem quebrada nos docs de Git.
- ✅ `ingest all` completa em < 10 min.
- ✅ Buscas com ranking curado (PEP/livro no top-3).
- ✅ Documentação atualizada (README + Blitzplan).
---
## 8. Referências
- `README.md` (este diretório) — estado atual consolidado.
- `Blitzplan_Consult_Python_v1.md` — plano original da Fase 1.
- `ProDeNov.md` — protocolo de desenvolvimento.
- `doxly_tree.py` — catálogo de falhas.
---
````

### ⚡ [Dionísio] `doxoade/commands/consult_systems/build_graph.py`
- **Complexity:** 21 | **Status:** stable
- **Functions:** build_all_graphs, main
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import time
from pathlib import Path
from typing import Optional
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
try:
    from .relation_graph import RelationGraph
    from .taxonomy_builder import TaxonomyBuilder
    from .word_tree import WordTree
except ImportError:
    from relation_graph import RelationGraph
    from taxonomy_builder import TaxonomyBuilder
    from word_tree import WordTree
def build_all_graphs(db_path: Optional[Path] = None,
                     docs_db_path: Optional[Path] = None,
                     min_similarity: float = 0.12,
                     verbose: bool = True) -> dict:
    if db_path is None: db_path = Path.home() / ".doxoade" / "consult_graph.db"
    if docs_db_path is None: docs_db_path = Path.home() / ".doxoade" / "consult_docs_fts5.db"
    stats = {
        'graph': {},
        'taxonomy': {},
        'word_tree': {},
        'total_time_ms': 0,
    }
    t0 = time.perf_counter()
    if verbose:
        print("=" * 70)
        print("🕸️  BUILD GRAPH — Construção do Grafo de Relações (Fase 2)")
        print("=" * 70)
        print(f"\n📂 Banco FTS5: {docs_db_path}")
        print(f"📂 Banco do grafo: {db_path}")
        print(f"📊 Limiar Jaccard: {min_similarity}")
    if verbose:
        print("\n" + "─" * 70)
        print("📊 [1/3] Construindo RelationGraph (co-ocorrência + Jaccard)...")
    try:
        graph = RelationGraph(db_path=db_path, docs_db_path=docs_db_path)
        graph_stats = graph.build_from_docs_db(min_similarity=min_similarity)
        stats['graph'] = graph_stats
        if verbose:
            print(f"   ✔ Docs processados: {graph_stats.get('docs', 0)}")
            print(f"   ✔ Termos únicos: {graph_stats.get('terms', 0)}")
            print(f"   ✔ Pares co-ocorrência: {graph_stats.get('cooc_pairs', 0)}")
            print(f"   ✔ Pares similaridade: {graph_stats.get('sim_pairs', 0)}")
    except Exception as e:
        if verbose: print(f"   ✖ Erro no RelationGraph: {e}")
        stats['graph'] = {'error': str(e)}
    if verbose:
        print("\n" + "─" * 70)
        print("🌳 [2/3] Construindo Taxonomia...")
    try:
        taxonomy = TaxonomyBuilder()
        taxonomy_data = taxonomy.build_from_docs_db(docs_db_path)
        root_categories = taxonomy.get_root_categories()
        total_nodes = len(taxonomy_data)
        stats['taxonomy'] = {
            'root_categories': root_categories,
            'total_nodes': total_nodes,
        }
        if verbose:
            print(f"   ✔ Categorias raiz: {root_categories}")
            print(f"   ✔ Total de nós: {total_nodes}")
            if root_categories:
                print("\n   🌲 Árvore (profundidade 2):")
                tree_str = taxonomy.render_tree(max_depth=2, prefix="   ")
                lines = tree_str.split('\n')[:30]
                for line in lines: print(line)
                if len(tree_str.split('\n')) > 30: print(f"   ... (mais {len(tree_str.split(chr(10))) - 30} linhas)")
    except Exception as e:
        if verbose: print(f"   ✖ Erro na Taxonomia: {e}")
        stats['taxonomy'] = {'error': str(e)}
    if verbose:
        print("\n" + "─" * 70)
        print("🌲 [3/3] Construindo WordTree (trie de prefixos)...")
    try:
        word_tree = WordTree()
        word_tree.build_from_graph_db(db_path)
        tree_stats = word_tree.get_stats()
        stats['word_tree'] = tree_stats
        if verbose:
            print(f"   ✔ Palavras na trie: {tree_stats.get('total_words', 0)}")
            test_prefixes = ["dec", "async", "gen", "ex", "fun"]
            print("\n   🔍 Teste de autocomplete:")
            for prefix in test_prefixes:
                completions = word_tree.autocomplete(prefix, limit=5)
                if completions: print(f"      '{prefix}' → {completions[:5]}")
    except Exception as e:
        if verbose: print(f"   ✖ Erro no WordTree: {e}")
        stats['word_tree'] = {'error': str(e)}
    total_time = (time.perf_counter() - t0) * 1000
    stats['total_time_ms'] = round(total_time, 2)
    if verbose:
        print("\n" + "=" * 70)
        print(f"✅ Build concluído em {total_time:.0f}ms")
        if db_path.exists():
            db_size_mb = db_path.stat().st_size / (1024 * 1024)
            print(f"📦 Tamanho do banco do grafo: {db_size_mb:.2f} MB")
        print("=" * 70)
    return stats
def main():
    import argparse
    parser = argparse.ArgumentParser(
        description="Constrói o grafo de relações do Consult 2.0"
    )
    parser.add_argument(
        "--min-similarity", "-s", type=float, default=0.12,
        help="Limiar mínimo de similaridade Jaccard (padrão: 0.12)"
    )
    parser.add_argument(
        "--quiet", "-q", action="store_true",
        help="Não imprime progresso"
    )
    args = parser.parse_args()
    stats = build_all_graphs(
        min_similarity=args.min_similarity,
        verbose=not args.quiet
    )
    has_error = any(
        'error' in stats.get(key, {})
        for key in ['graph', 'taxonomy', 'word_tree']
    )
    return 1 if has_error else 0
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/commands/consult_systems/canonical_db.py`
- **Complexity:** 17 | **Status:** stable
- **Functions:** run_ingest, __init__, get_connection, init_schema, ingest_jsonl, get_document, search

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import json
import sqlite3
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
class CanonicalDB:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or (Path.home() / ".doxoade" / "consult_docs_fts5.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
    def get_connection(self, bulk: bool = False) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0, isolation_level=None)
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA temp_store = MEMORY;")
        conn.execute("PRAGMA cache_size = -64000;")
        if bulk: conn.execute("PRAGMA synchronous = OFF;")
        else: conn.execute("PRAGMA synchronous = NORMAL;")
        return conn
    def init_schema(self):
        conn = self.get_connection(bulk=False)
        try:
            conn.execute("BEGIN IMMEDIATE;")
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='docs';")
            if cursor.fetchone():
                cursor.execute("PRAGMA table_info(docs);")
                cols = [r[1] for r in cursor.fetchall()]
                if "path" not in cols: conn.execute("DROP TABLE docs;")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS docs (
                    path TEXT PRIMARY KEY,
                    category TEXT,
                    title TEXT,
                    keywords TEXT,
                    content TEXT
                );
                CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(
                    path UNINDEXED,
                    title,
                    keywords,
                    content,
                    tokenize='porter unicode61'
                );
            SELECT 
                path,
                title,
                snippet(docs_fts, 3, '\x02', '\x03', '...', 18) as snippet
            FROM docs_fts
            WHERE docs_fts MATCH ?
            ORDER BY rank
            LIMIT ?;
        """
        try:
            cursor.execute(sql, (fts_query, limit))
            return cursor.fetchall()
        except sqlite3.OperationalError:
            try:
                cursor.execute(sql, (f'"{clean_q}"', limit))
                return cursor.fetchall()
            except Exception: return []
        finally: conn.close()
def run_ingest():
    canonical_file = Path.home() / ".doxoade" / "consult" / "canonical" / "python_cheatsheet.jsonl"
    if not canonical_file.exists():
        print(f"❌ Arquivo canônico não encontrado: {canonical_file}")
        sys.exit(1)
    print("[*] Ingerindo dataset canônico no Hades...")
    db = CanonicalDB()
    count = db.ingest_jsonl(canonical_file)
    print(f"✔ Sucesso: {count} registros indexados no banco relacional + FTS5!")
if __name__ == "__main__": run_ingest()
```

### ⚡ [Hades] `doxoade/commands/consult_systems/cheatsheet_converter.py`
- **Complexity:** 17 | **Status:** stable
- **Functions:** run_converter, __init__, _slugify, _extract_keywords, convert_text, process_url, convert, flush_buffer
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import json
import re
import urllib.request
from pathlib import Path
from typing import List, Dict, Any, Optional
DEFAULT_URL = "https://raw.githubusercontent.com/gto76/python-cheatsheet/main/README.md"
class CheatsheetConverter:
    category = "python_cheatsheet"
    canonical_filename = "python_cheatsheet.jsonl"
    def __init__(self, output_dir: Optional[Path] = None):
        self.output_dir = output_dir or (Path.home() / ".doxoade" / "consult" / "canonical")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.output_file = self.output_dir / "python_cheatsheet.jsonl"
    @staticmethod
    def _slugify(text: str) -> str:
        text = re.sub(r'^\d+[\.\)]\s*', '', text)
        text = re.sub(r'[^\w\s-]', '', text).strip().lower()
        return re.sub(r'[-\s]+', '_', text)
    @staticmethod
    def _extract_keywords(title: str, content: str) -> str:
        raw_words = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]{2,}\b', title)
        code_blocks = re.findall(r'```(?:python|py)?(.*?)```', content, re.DOTALL)
        for block in code_blocks:
            identifiers = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]{2,}\b', block)
            raw_words.extend(identifiers[:40])
        ignore = {'def', 'class', 'import', 'from', 'return', 'self', 'true', 'false', 'none', 'and', 'for', 'in', 'with', 'open'}
        unique = []
        for w in raw_words:
            wl = w.lower()
            if wl not in ignore and wl not in unique: unique.append(wl)
        return " ".join(unique[:50])
    def convert_text(self, markdown_text: str) -> List[Dict[str, Any]]:
        lines = markdown_text.splitlines()
        records: List[Dict[str, Any]] = []
        in_code_block = False
        current_h1 = "Python Cheatsheet"
        current_chapter = ""
        buffer: List[str] = []
        def flush_buffer():
            if not buffer: return
            body = "\n".join(buffer).strip()
            buffer.clear()
            if len(body) < 50 or (body.count('[') > 15 and body.count('](
                return
            chapter_name = current_chapter or "Geral"
            title = f"{current_h1} — {chapter_name}"
            slug = self._slugify(chapter_name)
            uid = f"python/cheatsheet/{slug}"
            keywords = self._extract_keywords(title, body)
            full_content = f"
            records.append({
                "uid": uid,
                "path": uid,
                "category": "python_cheatsheet",
                "title": title,
                "keywords": keywords,
                "content": full_content
            })
        i = 0
        total_lines = len(lines)
        while i < total_lines:
            line = lines[i]
            stripped = line.strip()
            if stripped.startswith("```"):
                in_code_block = not in_code_block
                buffer.append(line)
                i += 1
                continue
            if in_code_block:
                buffer.append(line)
                i += 1
                continue
            if i + 1 < total_lines and stripped and not stripped.startswith('
                next_line = lines[i + 1].strip()
                if re.match(r'^={3,}\s*$', next_line):
                    flush_buffer()
                    current_h1 = stripped
                    current_chapter = ""
                    i += 2
                    continue
                elif re.match(r'^-{3,}\s*$', next_line):
                    flush_buffer()
                    current_chapter = stripped
                    i += 2
                    continue
            if stripped.startswith('
                m = re.match(r'^(
                if m:
                    level = len(m.group(1))
                    header_text = re.sub(r'^\d+[\.\)]\s*', '', m.group(2).strip())
                    flush_buffer()
                    if level == 1:
                        current_h1 = header_text or "Python Cheatsheet"
                        current_chapter = ""
                    elif level == 2: current_chapter = header_text
                    i += 1
                    continue
            buffer.append(line)
            i += 1
        flush_buffer()
        return records
    def process_url(self, url: str = DEFAULT_URL) -> Path:
        print(f"[*] Baixando fonte bruta: {url}")
        req = urllib.request.Request(url, headers={'User-Agent': 'Doxoade-Converter/4.0'})
        with urllib.request.urlopen(req, timeout=30) as resp: raw_text = resp.read().decode('utf-8', errors='replace')
        print(f"[*] Convertendo em capítulos completos ({len(raw_text) / 1024:.1f} KB)...")
        records = self.convert_text(raw_text)
        print(f"[*] Gravando {len(records)} capítulos integrais em: {self.output_file}")
        with open(self.output_file, 'w', encoding='utf-8') as f:
            for rec in records: f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        print(f"✔ Conversão concluída: {self.output_file.name}")
        return self.output_file
    def convert(self, source_url: Optional[str] = None) -> Path: return self.process_url(source_url or DEFAULT_URL)
def run_converter():
    converter = CheatsheetConverter()
    converter.process_url()
if __name__ == "__main__": run_converter()
````

### ⚡ [Zeus] `doxoade/commands/consult_systems/cmd_consult.py`
- **Complexity:** 76 | **Status:** stable
- **Functions:** _escape_lua_str, _format_modules_lua_table, _format_modules_markdown, consult_group, cmd_doc, cmd_search, cmd_read, cmd_index, cmd_keywords, cmd_stats, cmd_test, cmd_symbols, cmd_map, cmd_graph, cmd_build_graph, cmd_map, _get_converter_registry, _resolve_converter, _ingest_one, cmd_ingest, cmd_audit, cmd_where, cmd_next, cmd_node, cmd_activity, cmd_complete, __init__, __enter__, __exit__, render_hud
- **⚠️ Technical Debt:** 1 tags, 3 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import click
import re
import sys
import os
from pathlib import Path
from typing import List, Tuple, Dict, Type
try:
    from .consult_engine import ConsultEngine
    from .consult_renderer import ConsultRenderer
except ImportError:
    _base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
    from commands.consult_systems.consult_engine import ConsultEngine
    from commands.consult_systems.consult_renderer import ConsultRenderer
try: from .query_expander import QueryExpander
except ImportError: QueryExpander = None
try:
    from .relation_graph import RelationGraph
    from .taxonomy_builder import TaxonomyBuilder
    from .word_tree import WordTree
except ImportError:
    RelationGraph = None
    TaxonomyBuilder = None
    WordTree = None
try: from doxoade.commands.telemetry_systems import ShadowMatrix as ShadowProfiler
except ImportError:
    try: from commands.telemetry_systems import ShadowMatrix as ShadowProfiler
    except ImportError:
        class ShadowProfiler:
            def __init__(self, *args, **kwargs): pass
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def render_hud(self): pass
def _escape_lua_str(s: str) -> str:
    if not s: return ""
    return (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "")
        .replace("\t", " ")
    )
def _format_modules_lua_table(query: str, results: List[Tuple[str, str]]) -> str:
    lines = [
        "return {",
        f'  query = "{_escape_lua_str(query)}",',
        f'  total = {len(results)},',
        "  results = {",
    ]
    for mod_name, desc in results:
        clean_desc = desc if desc else mod_name
        lines.append("    {")
        lines.append(f'      title = "{_escape_lua_str(mod_name)}",')
        lines.append(f'      path = "{_escape_lua_str(mod_name)}",')
        lines.append(f'      snippet = "{_escape_lua_str(clean_desc)}"')
        lines.append("    },")
    lines.append("  }")
    lines.append("}")
    return "\n".join(lines)
def _format_modules_markdown(query: str, results: List[Tuple[str, str]]) -> str:
    lines = [
        f"
        f"> 📊 **Encontrados:** `{len(results)}` módulos disponíveis",
        "---",
        "",
    ]
    for mod_name, desc in results:
        lines.append(f"
        if desc: lines.append(f"↳ {desc}\n")
    return "\n".join(lines)
@click.group("consult", help="📖 Doxoade Consult — Consultor offline de Python, módulos locais e fontes.")
@click.option("--source", "-s", is_flag=True, help="Exibe o código fonte do objeto, se disponível.")
@click.option("--raw", "-r", is_flag=True, help="Exibe a documentação em texto puro, sem formatação Rich.")
@click.option("--shadow-prof", "-P", is_flag=True, help="🦅 Ativa o Shadow Profiler para diagnosticar gargalos da execução.")
@click.pass_context
def consult_group(ctx, source, raw, shadow_prof):
    ctx.obj = {
        "source": source,
        "raw": raw,
        "shadow_prof": shadow_prof,
    }
    if ctx.invoked_subcommand is None: click.echo(ctx.get_help())
@consult_group.command("doc", help="Consulta a documentação exata de um módulo, classe ou função.")
@click.argument("term", type=str)
@click.pass_context
def cmd_doc(ctx, term):
    is_prof = ctx.obj.get("shadow_prof", False)
    with ShadowProfiler("consult_doc", enabled=is_prof) as profiler:
        engine = ConsultEngine()
        renderer = ConsultRenderer()
        obj = engine.resolve_object(term)
        if obj:
            doc_text = engine.get_docstring(obj)
            src_text = engine.get_source(obj) if ctx.obj.get("source") else None
            if ctx.obj.get("raw"):
                click.echo(doc_text)
                if src_text: click.echo(f"\n{'='*75}\n{src_text}")
            else: renderer.render_doc(term, doc_text, src_text)
        else:
            results = engine.search_modules(term)
            if results: renderer.render_search_results(term, results)
            else: renderer.render_error(term, "Tópico não encontrado. Tente 'doxoade consult search --deep " + term + "'")
    if is_prof: profiler.render_hud()
@consult_group.command("search", help="Busca unificada por palavra-chave no FTS5.")
@click.argument("keyword", type=str)
@click.option("--deep", "-d", is_flag=True, help="Compatibilidade legada (busca profunda ativada por padrão).")
@click.option("--md", is_flag=True, help="Emite o resultado diretamente em Markdown puro para a IDE.")
@click.option("--lua", is_flag=True, help="Emite o resultado em formato de tabela Lua nativa para a IDE.")
@click.option("--output", "-o", type=click.Path(dir_okay=False, writable=True), default=None, help="Grava a saída em arquivo UTF-8.")
@click.option("--expand", "-e", is_flag=True, help="Expande a query com sinônimos e termos relacionados.")
@click.option("--strict", is_flag=True, help="Busca estrita sem expansão de query (FTS5 puro).")
@click.option("--related", "-r", is_flag=True, help="Mostra documentos relacionados após os resultados.")
@click.option("--limit", "-l", type=int, default=25, help="Número máximo de resultados (padrão: 25).")
@click.pass_context
def cmd_search(ctx, keyword, deep, md, lua, output, expand, strict, related, limit):
    is_prof = ctx.obj.get("shadow_prof", False)
    with ShadowProfiler("consult_search", enabled=is_prof) as profiler:
        from .doc_indexer import DocIndexer
        from .learn_events import LearnEvents  
        renderer = ConsultRenderer()
        indexer = DocIndexer()
        events = LearnEvents()  
        search_term = keyword
        if expand and not strict and QueryExpander is not None:
            try:
                expander = QueryExpander()
                expanded_terms = expander.expand(keyword)
                if len(expanded_terms) > 1:
                    search_term = keyword + " " + " ".join(expanded_terms[:4])
                    click.echo(f"🔍 Query expandida: '{keyword}' → '{search_term}'\n")
            except Exception: search_term = keyword
        fts_results = indexer.search(search_term, limit=limit)
        try:
            from .learn_events import LearnEvents
            events = LearnEvents()
            if fts_results: events.record_query(keyword, len(fts_results))
        except Exception: pass  
        related_map = {}
        if related and not md and not lua:
            try:
                graph = indexer._get_relation_graph()
                if graph is not None and graph.is_built():
                    for path, title, snippet in fts_results[:8]:
                        rel = graph.get_related_docs(path, limit=3)
                        if rel: related_map[path] = rel
            except Exception: related_map = {}
@consult_group.command("read", help="Exibe o conteúdo integral de um documento pelo path.")
@click.argument("doc_path", type=str)
@click.option("--output", "-o", type=click.Path(dir_okay=False, writable=True), default=None, help="Grava o resultado diretamente em arquivo UTF-8.")
def cmd_read(doc_path, output):
    from .doc_indexer import DocIndexer
    from .learn_events import LearnEvents  
    indexer = DocIndexer()
    md_content = indexer.read_doc_as_markdown(doc_path)
    if md_content:
        try:
            from .learn_events import LearnEvents
            events = LearnEvents()
            events.record_read(doc_path)
        except Exception: pass  
        if output:
            out_p = Path(output)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(md_content, encoding="utf-8")
        else: click.echo(md_content)
    else: click.secho(f"Documento não localizado no banco: {doc_path}", fg="red")
@consult_group.command("index", help="🗃️ Indexa e unifica todas as fontes de documentação (CPython + Cheatsheet).")
@click.option("--force", "-f", is_flag=True, help="Força a reconstrução total da base unificada.")
@click.pass_context
def cmd_index(ctx, force):
    is_prof = ctx.obj.get("shadow_prof", False)
    with ShadowProfiler("consult_index", enabled=is_prof) as profiler:
        from .doc_indexer import DocIndexer
        indexer = DocIndexer()
        indexer.build_index(force=force)
    if is_prof: profiler.render_hud()
@consult_group.command("keywords", help="Lista as palavras-chave reservadas do Python.")
def cmd_keywords():
    import keyword
    renderer = ConsultRenderer()
    renderer.render_info("Palavras-chave do Python", ", ".join(keyword.kwlist))
@consult_group.command("stats", help="📊 Mostra estatísticas do banco de dados Consult.")
def cmd_stats():
    from .doc_indexer import DocIndexer
    from pathlib import Path
    indexer = DocIndexer()
    if not indexer.db_path.exists():
        click.secho(f"❌ Banco não encontrado: {indexer.db_path}", fg="red")
        return
    conn = indexer._get_db_connection(bulk_mode=False)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM docs;")
        total_docs = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM docs_fts;")
        total_fts = cursor.fetchone()[0]
        db_size_mb = indexer.db_path.stat().st_size / (1024 * 1024)
        cursor.execute("""
            SELECT category, COUNT(*) as count
            FROM docs
            WHERE category IS NOT NULL
            GROUP BY category
            ORDER BY count DESC
            LIMIT 20;
            SELECT difficulty, COUNT(*) as count
            FROM docs
            WHERE difficulty IS NOT NULL
            GROUP BY difficulty
            ORDER BY count DESC;
        """)
        difficulties = cursor.fetchall()
        cache_stats = indexer.get_cache_stats()
        click.echo()
        click.secho("📊 ESTATÍSTICAS DO BANCO CONSULT", fg="cyan", bold=True)
        click.echo("=" * 60)
        click.echo(f"\n📁 Banco: {indexer.db_path}")
        click.echo(f"💾 Tamanho: {db_size_mb:.2f} MB")
        click.echo(f"📄 Total de documentos: {total_docs:,}")
        click.echo(f"🔍 Registros FTS5: {total_fts:,}")
        click.echo(f"\n🗃️  CACHE LRU:")
        click.echo(f"   • Tamanho: {cache_stats['cache_size']}/{cache_stats['cache_max']} queries")
        click.echo(f"   • Hits: {cache_stats['hits']:,}")
        click.echo(f"   • Misses: {cache_stats['misses']:,}")
        click.echo(f"   • Taxa de acerto: {cache_stats['hit_rate']:.1f}%")
        click.echo(f"\n📂 TOP CATEGORIAS:")
        for cat, count in categories[:15]: click.echo(f"   • {cat}: {count:,} docs")
        if len(categories) > 15: click.echo(f"   ... e mais {len(categories) - 15} categorias")
        if difficulties:
            click.echo(f"\n🎯 DIFICULDADE:")
            for diff, count in difficulties: click.echo(f"   • {diff}: {count:,} docs")
        click.echo("\n" + "=" * 60)
    finally: conn.close()
@consult_group.command("test", help="🧪 Executa testes canônicos e de carga do motor de busca.")
@click.option("--load", "-l", type=int, default=0, help="Executa teste de carga com N queries (0 = só canônicos).")
@click.option("--quiet", "-q", is_flag=True, help="Modo silencioso (só resumo final).")
def cmd_test(load: int, quiet: bool):
    from .test_canonical_queries import run_canonical_tests, run_load_test
    click.echo("\n🧪 Iniciando testes do motor de busca Consult...\n")
    canonical = run_canonical_tests(verbose=not quiet)
    load_stats = None
    if load > 0: load_stats = run_load_test(num_queries=load, verbose=not quiet)
    click.echo("\n" + "=" * 70)
    click.secho("📊 RESUMO FINAL DOS TESTES", fg="cyan", bold=True)
    click.echo("=" * 70)
    pass_rate = 100 * canonical["passed"] / canonical["total"] if canonical["total"] > 0 else 0
    if pass_rate >= 90: click.secho(f"✅ Testes Canônicos: {canonical['passed']}/{canonical['total']} ({pass_rate:.1f}%)", fg="green")
    elif pass_rate >= 70: click.secho(f"⚠️  Testes Canônicos: {canonical['passed']}/{canonical['total']} ({pass_rate:.1f}%)", fg="yellow")
    else: click.secho(f"❌ Testes Canônicos: {canonical['passed']}/{canonical['total']} ({pass_rate:.1f}%)", fg="red")
    if load_stats:
        click.echo(f"\n🚀 Teste de Carga ({load_stats['total_queries']} queries):")
        click.echo(f"   Tempo médio: {load_stats['avg_time_ms']:.2f}ms")
        click.echo(f"   P95: {load_stats['p95_time_ms']:.2f}ms")
    click.echo("=" * 70 + "\n")
@consult_group.command("symbols", help="Lista os símbolos especiais do Python.")
def cmd_symbols():
    import pydoc
    renderer = ConsultRenderer()
    try:
        symbols_text = pydoc.render_doc("symbols", renderer=pydoc.plaintext)
        renderer.render_doc("Símbolos Python", symbols_text)
    except Exception: renderer.render_error("symbols", "Não foi possível carregar a lista de símbolos via pydoc.")
@consult_group.command("map", help="🗺️ Mostra índice navegável de documentos por categoria.")
@click.argument("prefix", type=str, required=False, default="")
@click.option("--limit", "-l", type=int, default=100, help="Máximo de documentos a listar.")
@click.pass_context
def cmd_map(ctx, prefix: str, limit: int):
    from .doc_indexer import DocIndexer
    indexer = DocIndexer()
    docs = indexer.list_docs_by_prefix(prefix, limit=limit)
    if not docs:
        click.secho(f"❌ Nenhum documento encontrado para prefixo: '{prefix}'", fg="red")
        return
    click.echo(f"\n🗺️  Índice de Documentos ({len(docs)} itens):\n")
    categories = {}
    for path, title in docs:
        root = path.split('/')[0] if '/' in path else 'root'
        if root not in categories: categories[root] = []
        categories[root].append((path, title))
    for category in sorted(categories.keys()):
        items = categories[category]
        click.secho(f"📂 {category}/", fg="cyan", bold=True)
        for path, title in items[:20]:  
            display_path = path.replace(f"{category}/", "", 1)
            click.echo(f"   • {display_path}")
            if title: click.echo(f"     └─ {title}")
        if len(items) > 20: click.echo(f"   ... e mais {len(items) - 20} documentos")
        click.echo()
    click.echo(f"💡 Use: doxoade consult map <categoria> para navegar")
    click.echo(f"   Ex: doxoade consult map lua/5.4")
    click.echo(f"   Ex: doxoade consult map python/peps")
@consult_group.command("graph", help="🕸️ Mostra o grafo de relações de um termo ou documento.")
@click.argument("term", type=str)
@click.option("--terms", "-t", is_flag=True, help="Mostra termos relacionados (co-ocorrência).")
@click.option("--docs", "-d", is_flag=True, help="Mostra documentos similares (Jaccard).")
@click.option("--taxonomy", is_flag=True, help="Mostra posição na taxonomia.")
@click.option("--limit", "-l", type=int, default=10, help="Número máximo de resultados.")
def cmd_graph(term, terms, docs, taxonomy, limit):
    if RelationGraph is None:
        click.secho("❌ Motor de grafo indisponível (Fase 2).", fg="red")
        return
    if not (terms or docs or taxonomy): terms = docs = taxonomy = True
    click.echo(f"\n🕸️  Grafo de Relações para: '{term}'\n")
    graph = RelationGraph()
    if not graph.is_built():
        click.secho(
            "⚠️  Grafo ainda não foi construído.\n"
            "   Rode: doxoade consult build-graph",
            fg="yellow"
        )
        return
    if terms:
        click.echo("📊 Termos Relacionados (Co-ocorrência):")
        related_terms = graph.get_related_terms(term, limit=limit)
        if related_terms:
            for rel_term, weight in related_terms: click.echo(f"   • {rel_term} (peso {weight})")
        else: click.echo("   Nenhum termo relacionado encontrado.")
        click.echo()
    if docs:
        click.echo("📄 Documentos Similares (Jaccard):")
        related_docs = graph.get_related_docs(term, limit=limit)
        if not related_docs:
            from .doc_indexer import DocIndexer
            indexer = DocIndexer()
            conn = indexer._get_db_connection()
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT path FROM docs WHERE path LIKE ? LIMIT 1",
                    (f"%{term}%",)
                )
                row = cursor.fetchone()
                if row: related_docs = graph.get_related_docs(row[0], limit=limit)
            except Exception: pass
            finally: conn.close()
        if related_docs:
            for path, sim in related_docs: click.echo(f"   • {path} (Jaccard {sim:.3f})")
        else: click.echo("   Nenhum documento similar encontrado.")
        click.echo()
    if taxonomy:
        click.echo("🌳 Posição na Taxonomia:")
        if TaxonomyBuilder is None: click.echo("   Taxonomia indisponível.")
        else:
            from .doc_indexer import DocIndexer
            indexer = DocIndexer()
            conn = indexer._get_db_connection()
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT path FROM docs WHERE path LIKE ? LIMIT 1",
                    (f"%{term}%",)
                )
                row = cursor.fetchone()
                if row:
                    path = row[0]
                    tax_builder = TaxonomyBuilder()
                    cursor.execute("SELECT path FROM docs;")
                    all_paths = [r[0] for r in cursor.fetchall() if r[0]]
                    tax_builder.build_taxonomy(all_paths)
                    hierarchy = tax_builder.get_hierarchy(path)
                    siblings = tax_builder.get_siblings(path)
                    children = tax_builder.get_children(path)
                    click.echo(f"   Path: {path}")
                    click.echo(f"   Hierarquia: {' → '.join(hierarchy)}")
                    if siblings: click.echo(f"   Irmãos: {', '.join(siblings[:10])}")
                    if children: click.echo(f"   Filhos: {', '.join(children[:10])}")
                else: click.echo("   Path não encontrado.")
            except Exception: click.echo("   Erro ao consultar taxonomia.")
            finally: conn.close()
        click.echo()
@consult_group.command("build-graph", help="🔨 Constrói o grafo de relações (Fase 2).")
@click.option("--min-similarity", "-s", type=float, default=0.12,
              help="Limiar mínimo de similaridade Jaccard (padrão: 0.12).")
@click.option("--quiet", "-q", is_flag=True, help="Não imprime progresso.")
def cmd_build_graph(min_similarity, quiet):
    try: from .build_graph import build_all_graphs
    except ImportError:
        click.secho("❌ build_graph.py não encontrado.", fg="red")
        return
    stats = build_all_graphs(min_similarity=min_similarity, verbose=not quiet)
    if not quiet: click.echo(f"\n✅ Build concluído em {stats['total_time_ms']:.0f}ms")
@consult_group.command("map", help="🗺️ Índice navegável da base de conhecimento (mapa de categorias).")
@click.argument("path", type=str, default="", required=False)
@click.option("--docs", "-d", is_flag=True, help="Lista todos os documentos do prefixo.")
@click.option("--tree", "-t", is_flag=True, help="Renderiza a árvore de categorias.")
@click.option("--depth", type=int, default=2, help="Profundidade da árvore (com --tree).")
@click.option("--limit", "-l", type=int, default=60, help="Máximo de itens a listar.")
def cmd_map(path, docs, tree, depth, limit):
    from .doc_indexer import DocIndexer
    from .taxonomy_builder import TaxonomyBuilder
    indexer = DocIndexer()
    conn = indexer._get_db_connection(bulk_mode=False)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT path FROM docs;")
        all_paths = [r[0] for r in cursor.fetchall() if r[0]]
    finally: conn.close()
    if not all_paths:
        click.secho("❌ Base vazia. Rode: doxoade consult ingest all", fg="red")
        return
    tax = TaxonomyBuilder(filter_noise=True)
    tax.build_taxonomy(all_paths)
    path = (path or "").strip().strip("/")
    display_path = path if path else "(raiz)"
    if tree:
        click.echo(f"\n🌳 Árvore da Base de Conhecimento ({len(all_paths)} documentos)\n")
        click.echo(tax.render_tree(max_depth=depth))
        click.echo("\n💡 Use: doxoade consult map <categoria>  para navegar")
        return
    if path and path in tax._all_paths_set and not tax.get_children(path):
        click.echo(f"\n🗺️  '{path}' é um documento (folha).")
        click.echo(f"   Para ler:     doxoade consult read {path}")
        click.echo(f"   Para irmãos:  doxoade consult map {tax._extract_parent(path)}")
        return
    if docs:
        doc_list = indexer.list_docs_by_prefix(path, limit=limit)
        click.echo(f"\n🗺️  MAPA: {display_path} — {len(doc_list)} documentos listados\n")
        for doc_path, title in doc_list: click.echo(f"  • {click.style(doc_path, fg='cyan')}  —  {title or '(sem título)'}")
        if len(doc_list) >= limit: click.echo(f"  ... (use --limit <n> para ver mais)")
        return
    summary = tax.get_node_summary(path)
    click.echo(f"\n🗺️  MAPA: {display_path}  —  {summary['total_docs']} documentos\n")
    if summary["subcategories"]:
        click.echo("  📂 Subcategorias:")
        for sub_path in sorted(summary["subcategories"].keys()):
            count = summary["subcategories"][sub_path]
            name = sub_path.rsplit("/", 1)[-1]
            click.echo(
                click.style(f"     {name}", fg="cyan", bold=True)
                + click.style(f"   ({count} docs)", fg="white", dim=True)
            )
        click.echo()
    if summary["documents"]:
        click.echo("  📄 Documentos:")
        doc_titles = {}
        conn = indexer._get_db_connection(bulk_mode=False)
        try:
            cursor = conn.cursor()
            for doc_path in summary["documents"][:limit]:
                cursor.execute(
                    "SELECT title FROM docs WHERE path = ? LIMIT 1;", (doc_path,)
                )
                row = cursor.fetchone()
                if row and row[0]: doc_titles[doc_path] = row[0]
        finally: conn.close()
        for doc_path in summary["documents"][:limit]:
            name = doc_path.rsplit("/", 1)[-1]
            title = doc_titles.get(doc_path)
            if title: click.echo(f"     • {click.style(name, fg='green')}  —  {title}")
            else: click.echo(f"     • {click.style(name, fg='green')}")
        if len(summary["documents"]) > limit: click.echo(f"     ... e mais {len(summary['documents']) - limit}")
        click.echo()
    if not summary["subcategories"] and not summary["documents"]: click.echo("  (categoria vazia ou não encontrada)\n")
    click.echo("  💡 Navegação:")
    if path:
        parent = tax._extract_parent(path)
        parent_cmd = f"doxoade consult map {parent}" if parent else "doxoade consult map"
        click.echo(f"     ⬆  Subir:     {parent_cmd}")
    if summary["subcategories"]:
        first_sub = sorted(summary["subcategories"].keys())[0]
        click.echo(f"     ⬇  Descer:    doxoade consult map {first_sub}")
    click.echo(f"     📄 Listar:    doxoade consult map {path + ' ' if path else ''}--docs")
    click.echo(f"     🌳 Árvore:    doxoade consult map --tree")
    click.echo()
def _get_converter_registry() -> Dict[str, str]:
    return {
        "cheatsheet":     "doxoade.commands.consult_systems.cheatsheet_converter:CheatsheetConverter",
        "byte_of_python": "doxoade.commands.consult_systems.converters.byte_of_python_converter:ByteOfPythonConverter",
        "30days":         "doxoade.commands.consult_systems.converters.thirty_days_converter:ThirtyDaysConverter",
        "py4e":           "doxoade.commands.consult_systems.converters.py4e_converter:Py4eConverter",
        "the_algorithms": "doxoade.commands.consult_systems.converters.the_algorithms_converter:TheAlgorithmsConverter",
        "automate":       "doxoade.commands.consult_systems.converters.automate_boring_stuff_converter:AutomateBoringStuffConverter",
        "peps":           "doxoade.commands.consult_systems.converters.peps_converter:PepsConverter",
        "cosmic":         "doxoade.commands.consult_systems.converters.cosmic_python_converter:CosmicPythonConverter",
        "patterns":       "doxoade.commands.consult_systems.converters.design_patterns_converter:DesignPatternsConverter",
        "typeshed":       "doxoade.commands.consult_systems.converters.typeshed_converter:TypeshedConverter",
        "automation":     "doxoade.commands.consult_systems.converters.click_rich_pytest_converter:ClickRichPytestConverter",
        "git":            "doxoade.commands.consult_systems.converters.git_github_converter:GitGithubConverter",
        "30seconds":      "doxoade.commands.consult_systems.converters.thirty_seconds_converter:ThirtySecondsConverter",
        "ecosystem":      "doxoade.commands.consult_systems.converters.devdocs_bridge_converter:DevDocsBridgeConverter",
        "lua":            "doxoade.commands.consult_systems.converters.lua_reference_converter:LuaReferenceConverter",
        "bash":           "doxoade.commands.consult_systems.converters.bash_shell_converter:BashShellConverter",
        "bucket_a_errors":"doxoade.commands.consult_systems.converters.bucket_a_classic_errors_converter:BucketAClassicErrorsConverter",
    }
def _resolve_converter(name: str):
    from importlib import import_module
    path = _get_converter_registry()[name]
    mod_path, cls_name = path.split(":")
    mod = import_module(mod_path)
    return getattr(mod, cls_name)
def _ingest_one(name: str, converter) -> int:
    from .canonical_db import CanonicalDB
    click.secho(f"\n▶ [{name}] Executando converter...", fg="cyan", bold=True)
    try: canonical_file = converter.convert()
    except Exception as e:
        click.secho(f"  ✖ [{name}] Falha no converter: {e}", fg="red")
        return 0
    if not canonical_file or not canonical_file.exists():
        click.secho(f"  ✖ [{name}] Converter não produziu arquivo canônico.", fg="red")
        return 0
    db = CanonicalDB()
    count = db.ingest_jsonl(canonical_file)
    click.secho(f"  ✔ [{name}] {count} registros indexados no Hades.", fg="green")
    return count
@consult_group.command("ingest", help="📥 Indexa datasets canônicos normalizados.")
@click.argument("source", type=str, default="cheatsheet")
@click.option("--limit", "-l", type=int, default=0,
              help="Limita o nº de registros por fonte (0 = sem limite).")
@click.pass_context
def cmd_ingest(ctx, source: str, limit: int):
    is_prof = ctx.obj.get("shadow_prof", False) if ctx.obj else False
    registry = _get_converter_registry()
    if source == "all": targets = list(registry.keys())
    elif source in registry: targets = [source]
    else:
        available = ", ".join(sorted(registry.keys())) + ", all"
        click.secho(
            f"❌ Fonte '{source}' não reconhecida.\n"
            f"   Opções: {available}",
            fg="red"
        )
        return
    total = 0
    with ShadowProfiler("consult_ingest", enabled=is_prof) as profiler:
        for name in targets:
            try: converter = _resolve_converter(name)()
            except Exception as e:
                click.secho(f"  ✖ [{name}] Falha no import: {e}", fg="red")
                continue
            total += _ingest_one(name, converter)
        click.secho(
            f"\n✔ [HADES] Ingestão concluída: {total} registros totais "
            f"de {len(targets)} fonte(s).",
            fg="green", bold=True
        )
        if is_prof: profiler.render_hud()
@consult_group.command("audit", help="🔍 Auditoria do acervo (divergência, ilhas, blobs). [Fase 1]")
@click.option("--divergence", "-d", is_flag=True, help="Mostra divergências path vs difficulty.")
@click.option("--islands", "-i", is_flag=True, help="Mostra documentos isolados (ilhas).")
@click.option("--blob", "-b", is_flag=True, help="Mostra documentos gigantes (> 8KB).")
@click.option("--full", "-f", is_flag=True, help="Executa auditoria completa.")
def cmd_audit(divergence, islands, blob, full):
    try:
        from .learn_cli import cmd_audit as _cmd_audit
        _cmd_audit(divergence, islands, blob, full)
    except NotImplementedError as e: click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e: click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")
@consult_group.command("where", help="📍 Mostra o estado atual do aprendiz. [Fase 2]")
def cmd_where():
    try:
        from .learn_cli import cmd_where as _cmd_where
        _cmd_where()
    except NotImplementedError as e: click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e: click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")
@consult_group.command("next", help="➡️ Sugere próximos nós elegíveis. [Fase 2]")
@click.option("--limit", "-l", type=int, default=5, help="Máximo de nós a sugerir.")
def cmd_next(limit):
    try:
        from .learn_cli import cmd_next as _cmd_next
        _cmd_next(limit)
    except NotImplementedError as e: click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e: click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")
@consult_group.command("node", help="📄 Mostra detalhes de um nó pedagógico. [Fase 1]")
@click.argument("node_id", type=str)
@click.option("--docs", "-d", is_flag=True, help="Lista documentos associados.")
@click.option("--tree", "-t", is_flag=True, help="Mostra sub-árvore do nó.")
def cmd_node(node_id, docs, tree):
    try:
        from .learn_cli import cmd_node as _cmd_node
        _cmd_node(node_id, docs, tree)
    except NotImplementedError as e: click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e: click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")
@consult_group.command("activity", help="📊 Mostra timeline de atividade do aprendiz. [Fase 3]")
@click.option("--days", "-d", type=int, default=7, help="Número de dias (padrão: 7).")
def cmd_activity(days):
    try:
        from .learn_cli import cmd_activity as _cmd_activity
        _cmd_activity(days)
    except NotImplementedError as e: click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e: click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")
@consult_group.command("complete", help="✅ Marca um nó pedagógico como concluído.")
@click.argument("node_id", type=str)
def cmd_complete(node_id):
    try:
        from .learn_cli import cmd_complete as _cmd_complete
        _cmd_complete(node_id)
    except NotImplementedError as e: click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e: click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")
```

### ⚡ [Hades] `doxoade/commands/consult_systems/consult_bridge.py`
- **Complexity:** 53 | **Status:** stable
- **Functions:** _strip_sphinx_noise, _connect, _fts_query, get_word_tree, get_relation_graph, get_taxonomy_builder, cmd_autocomplete, cmd_related_docs, cmd_taxonomy_tree, _extract_blocks, cmd_harvest_md, _lua_str, cmd_index_lua, _bridge_log, _skill_map_path, _learn_state, cmd_skill_tree, cmd_complete_node, main, _emit, build, emit

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os, sys, json, re, sqlite3, hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, "..", "..", ".."))  
if _ROOT not in sys.path: sys.path.insert(0, _ROOT)
DB_PATH = Path.home() / ".doxoade" / "consult_docs_fts5.db"
_SPHINX_NOISE = re.compile(
    r"(?i)^\s*(?:Theme|Auto Light Dark|Previous topic|Next topic|"
    r"Table of Contents|Page Source|Show Source|Quick search|"
    r"Copyright ©|Made with|On this page|Skip to content)\b.*$"
)
def _strip_sphinx_noise(text: str) -> str:
    if not text: return ""
    out, in_fence = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"): in_fence = not in_fence; out.append(line); continue
        if in_fence or not _SPHINX_NOISE.match(line): out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()
def _connect() -> Optional[sqlite3.Connection]:
    if not DB_PATH.exists(): return None
    try: return sqlite3.connect(str(DB_PATH), timeout=15.0)
    except Exception: return None
def _fts_query(term: str) -> str:
    clean = re.sub(r"[^\w\s]", " ", term).strip()
    tokens = clean.split()
    if not tokens: return ""
    if len(tokens) <= 3: return " OR ".join(f'"{t}"*' for t in tokens)
    return " ".join(f'"{t}"' for t in tokens[:3])
def get_word_tree():
    try:
        try: from .word_tree import WordTree
        except ImportError: from doxoade.commands.consult_systems.word_tree import WordTree
        t = WordTree(); t.build_from_graph_db(); return t
    except Exception: return None
def get_relation_graph():
    try:
        try: from .relation_graph import RelationGraph
        except ImportError: from doxoade.commands.consult_systems.relation_graph import RelationGraph
        g = RelationGraph(); return g if g.is_built() else None
    except Exception: return None
def get_taxonomy_builder():
    try:
        try: from .taxonomy_builder import TaxonomyBuilder
        except ImportError: from doxoade.commands.consult_systems.taxonomy_builder import TaxonomyBuilder
        tax = TaxonomyBuilder(filter_noise=True); tax.build_from_docs_db(DB_PATH); return tax
    except Exception: return None
def cmd_autocomplete(prefix: str, limit: int = 5) -> Dict[str, Any]:
    tree = get_word_tree()
    if tree is None: return {"completions": [], "error": "WordTree indisponível"}
    try: return {"completions": tree.autocomplete(prefix, limit=limit)}
    except Exception as e: return {"completions": [], "error": str(e)}
def cmd_related_docs(path: str, limit: int = 5) -> Dict[str, Any]:
    graph = get_relation_graph()
    if graph is None: return {"related": [], "error": "RelationGraph indisponível"}
    try:
        rel = graph.get_related_docs(path, limit=limit)
        return {"related": [{"path": p, "similarity": round(s, 3)} for p, s in rel]}
    except Exception as e: return {"related": [], "error": str(e)}
def cmd_taxonomy_tree() -> Dict[str, Any]:
    tax = get_taxonomy_builder()
    if tax is None: return {"tree": {}, "error": "TaxonomyBuilder indisponível"}
    try:
        def build(p, depth, mx):
            if depth > mx: return {}
            res = {}
            for c in tax.get_children(p):
                cp = f"{p}/{c}" if p else c
                res[c] = {"count": tax.get_doc_count(cp), "children": build(cp, depth + 1, mx)}
            return res
        return {"tree": build("", 0, 3)}
    except Exception as e: return {"tree": {}, "error": str(e)}
_FENCE_RE = re.compile(r"```(\w*)\n(.*?)```", re.DOTALL)
_LANG_ORDER = {"python":0,"py":0,"c":1,"cpp":2,"bash":3,"sh":3,"shell":3,
               "batch":4,"lua":5,"json":6,"diff":7,"":8}
def _extract_blocks(content: str) -> List[Tuple[str, str]]:
    blocks = []
    for m in _FENCE_RE.finditer(content or ""):
        lang = (m.group(1) or "").strip().lower()
        code = m.group(2).strip("\n")
        if len(code) >= 20: blocks.append((lang, code))
    return blocks
def cmd_harvest_md(term: str, out_md: str) -> Dict[str, Any]:
    conn = _connect()
    if conn is None:
        Path(out_md).write_text("
        return {"error": "DB não encontrado"}
    try:
        rows = []
        fts = _fts_query(term)
        if fts:
            try:
                rows = conn.execute(
, (fts,)).fetchall()
            except sqlite3.OperationalError: rows = []
        if not rows and "/" in term:
            rows = conn.execute(
                "SELECT path, title, content FROM docs WHERE path LIKE ? "
                "ORDER BY length(path) LIMIT 25;", (f"%{term}%",)).fetchall()
        conn.close()
        seen, collected = set(), []
        for path, title, content in rows:
            title_clean = _strip_sphinx_noise(title or path)
            for lang, code in _extract_blocks(content):
                h = hashlib.md5(code.encode("utf-8", "ignore")).hexdigest()[:10]
                if h in seen: continue
                seen.add(h)
                collected.append({"lang": lang or "python", "code": code,
                                  "title": title_clean, "path": path, "hash": h})
        collected.sort(key=lambda b: (_LANG_ORDER.get(b["lang"], 9), b["path"]))
        by_lang: Dict[str, int] = {}
        for b in collected: by_lang[b["lang"]] = by_lang.get(b["lang"], 0) + 1
        lines = [f"
                 f"> {len(collected)} bloco(s) únicos em {len(by_lang)} linguagem(ns).", ""]
        for i, b in enumerate(collected, 1):
            lines += [f"
                      "```" + b["lang"], b["code"], "```", "",
                      f"↳ `{b['path']}`  ·  hash `{b['hash']}`", "", "---", ""]
        Path(out_md).parent.mkdir(parents=True, exist_ok=True)
        Path(out_md).write_text("\n".join(lines), encoding="utf-8")
        return {"blocks": len(collected), "by_lang": by_lang}
    except Exception as e:
        try:
            Path(out_md).write_text(
                f"
        except Exception: pass
        return {"error": str(e)}
def _lua_str(s: str) -> str:
    if s is None: return ""
    s = str(s).replace("\\", "\\\\").replace('"', '\\"')
    s = s.replace("\r", " ").replace("\n", "\\n").replace("\t", " ")
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", "", s)
def cmd_index_lua(out_lua: str) -> Dict[str, Any]:
    conn = _connect()
    if conn is None:
        Path(out_lua).write_text("return {tree={}}\n", encoding="utf-8")
        return {"error": "DB não encontrado"}
    try:
        paths = [r[0] for r in conn.execute("SELECT path FROM docs;").fetchall()]
        conn.close()
        root = {"children": {}, "count": 0}
        for p in paths:
            node = root
            for seg in [x for x in p.split("/") if x]:
                node["count"] += 1
                if seg not in node["children"]: node["children"][seg] = {"children": {}, "count": 0, "leaf_path": None}
                node = node["children"][seg]
            node["count"] += 1
            node["leaf_path"] = p
        def emit(node, depth, mx):
            if depth > mx: return []
            out = []
            for label, child in sorted(node["children"].items(), key=lambda kv: -kv[1]["count"]):
                kids = emit(child, depth + 1, mx)
                path_lit = f'"{_lua_str(child["leaf_path"])}"' if child.get("leaf_path") else "nil"
                out.append('{label="' + _lua_str(label) + '", count=' + str(child["count"]) +
                           ', path=' + path_lit + ', children={' + ", ".join(kids) + '}}')
            return out
        body = ", ".join(emit(root, 0, 3))
        Path(out_lua).parent.mkdir(parents=True, exist_ok=True)
        Path(out_lua).write_text(f"return {{tree={{{body}}}}}\n", encoding="utf-8")
        return {"nodes": len(paths)}
    except Exception as e:
        try: Path(out_lua).write_text("return {tree={}}\n", encoding="utf-8")
        except Exception: pass
        return {"error": str(e)}
BRIDGE_LOG = Path.home() / ".doxoade" / "consult_bridge_last.log"
def _bridge_log(msg: str) -> None:
    try:
        import datetime
        BRIDGE_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(BRIDGE_LOG, "a", encoding="utf-8") as f: f.write(f"[{datetime.datetime.now():%H:%M:%S}] {msg}\n")
    except Exception: pass
def _skill_map_path(extra: Optional[str] = None) -> Optional[Path]:
    candidates = []
    if extra: candidates.append(Path(extra))
    candidates += [
        Path(_HERE) / ".." / ".." / "docs" / "Protocols" / "skill_tree_map.json",
        Path(_HERE) / ".." / ".." / ".." / "docs" / "Protocols" / "skill_tree_map.json",
        Path.home() / ".doxoade" / "skill_tree_map.json",
    ]
    for c in candidates:
        try:
            if c.exists():
                _bridge_log(f"map resolvido: {c.resolve()}")
                return c.resolve()
        except Exception: continue
    _bridge_log("map NAO encontrado; candidatos: " + " | ".join(str(c) for c in candidates))
    return None
def _learn_state():
    done, read_paths = set(), set()
    ldb = Path.home() / ".doxoade" / "consult_learn.db"
    if not ldb.exists(): return done, read_paths
    try:
        conn = sqlite3.connect(str(ldb), timeout=15.0)
        try:
            done_before = conn.execute(
                "SELECT COUNT(*) FROM learn_event "
                "WHERE kind='node_complete' AND node_id=?;", (node_id,)).fetchone()[0]
        except sqlite3.OperationalError: done_before = 0
        if done_before > 0:
            conn.close()
            return {"ok": True, "node": node_id, "already": True}
        for (nid,) in conn.execute(
            "SELECT DISTINCT node_id FROM learn_event "
            "WHERE kind='node_complete' AND node_id IS NOT NULL;"
        ):
            done.add(nid)
        for (p,) in conn.execute(
            "SELECT DISTINCT path FROM learn_event "
            "WHERE kind='read' AND path IS NOT NULL;"
        ):
            read_paths.add(p)
        conn.close()
    except Exception: pass
    return done, read_paths
def cmd_skill_tree(out_lua: str, map_path: Optional[str] = None) -> Dict[str, Any]:
    _bridge_log(f"skill_tree out={out_lua} map_arg={map_path}")
    def _emit(body: str) -> None:
        Path(out_lua).parent.mkdir(parents=True, exist_ok=True)
        Path(out_lua).write_text(body + "\n", encoding="utf-8")
    mp = _skill_map_path(map_path)
    if mp is None:
        _emit("return {vias={},stats={done=0,total=0},error='mapa nao encontrado'}")
        return {"error": "skill_tree_map.json não encontrado"}
    try: data = json.loads(mp.read_text(encoding="utf-8"))
    except Exception as e:
        _bridge_log(f"skill_tree JSON invalido: {e}")
        _emit("return {vias={},stats={done=0,total=0},error='json invalido'}")
        return {"error": f"JSON inválido: {e}"}
    done, read_paths = _learn_state()
    total = 0
    via_lines: List[str] = []
    for via_key, via in (data.get("vias") or {}).items():
        via_lines.append('    {id="%s", nome="%s", nodes={' % (
            _lua_str(via.get("id", via_key)), _lua_str(via.get("nome", via_key))))
        for h in (via.get("habilidades") or []):
            nid = h.get("id", "")
            total += 1
            prereqs = h.get("pre_requisitos") or []
            docs = h.get("docs") or []
            if nid in done: status = "done"
            elif any(d.get("path") in read_paths for d in docs): status = "progress"
            elif all(p in done for p in prereqs): status = "eligible"
            else: status = "blocked"
            prereqs_lua = ", ".join('"%s"' % _lua_str(p) for p in prereqs)
            docs_lua = ", ".join(
                '{path="%s", papel="%s"}' % (
                    _lua_str(d.get("path", "")), _lua_str(d.get("papel", "teoria")))
                for d in docs)
            via_lines.append(
                '      {id="%s", titulo="%s", via=%d, nivel=%d, status="%s", prereqs={%s}, docs={%s}},' % (
                    _lua_str(nid), _lua_str(h.get("titulo", nid)),
                    int(h.get("via", 0) or 0), int(h.get("nivel", 0) or 0),
                    status, prereqs_lua, docs_lua))
        via_lines.append("    }},")
    body = "\n".join(
        ["return {", "  vias = {"] + via_lines + [
            "  },",
            "  stats = {done=%d, total=%d}," % (len(done), total),
            "}"])
    _emit(body)
    _bridge_log(f"skill_tree OK nodes={total} done={len(done)}")
    return {"nodes": total, "done": len(done)}
def cmd_complete_node(node_id: str) -> Dict[str, Any]:
    if not node_id: return {"ok": False, "error": "node_id vazio"}
    ldb = Path.home() / ".doxoade" / "consult_learn.db"
    try:
        conn = sqlite3.connect(str(ldb), timeout=15.0)
        conn.execute(
            "CREATE TABLE IF NOT EXISTS learn_event ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "ts REAL DEFAULT (strftime('%s','now')),"
            "kind TEXT NOT NULL, node_id TEXT, path TEXT, payload TEXT);"
        )
        conn.execute(
            "INSERT INTO learn_event (kind, node_id) VALUES ('node_complete', ?);",
            (node_id,),
        )
        conn.commit()
        conn.close()
        return {"ok": True, "node": node_id}
    except Exception as e: return {"ok": False, "error": str(e)}
def main():
    if len(sys.argv) < 2: print(json.dumps({"error": "Uso: consult_bridge.py <cmd> [args...]"})); sys.exit(1)
    cmd = sys.argv[1].lower()
    try:
        if cmd == "autocomplete":
            print(json.dumps(cmd_autocomplete(sys.argv[2] if len(sys.argv)>2 else "",
                  int(sys.argv[3]) if len(sys.argv)>3 else 5), ensure_ascii=False))
        elif cmd == "related_docs":
            print(json.dumps(cmd_related_docs(sys.argv[2] if len(sys.argv)>2 else "",
                  int(sys.argv[3]) if len(sys.argv)>3 else 5), ensure_ascii=False))
        elif cmd == "taxonomy_tree": print(json.dumps(cmd_taxonomy_tree(), ensure_ascii=False))
        elif cmd == "harvest":
            out = sys.argv[3] if len(sys.argv)>3 else str(Path.home()/".doxoade"/"consult_harvest.md")
            print(json.dumps(cmd_harvest_md(sys.argv[2] if len(sys.argv)>2 else "", out), ensure_ascii=False))
        elif cmd == "index":
            out = sys.argv[2] if len(sys.argv)>2 else str(Path.home()/".doxoade"/"consult_index.lua")
            print(json.dumps(cmd_index_lua(out), ensure_ascii=False))
        elif cmd == "skill_tree":
            out = sys.argv[2] if len(sys.argv) > 2 else str(Path.home() / ".doxoade" / "consult_skill_tree.lua")
            map_arg = sys.argv[3] if len(sys.argv) > 3 else None
            try: res = cmd_skill_tree(out, map_arg)
            except Exception as e:
                import traceback
                _bridge_log("skill_tree EXCECAO: " + traceback.format_exc(limit=8).replace("\n", " | "))
                try:
                    Path(out).parent.mkdir(parents=True, exist_ok=True)
                    Path(out).write_text(
                        "return {vias={},stats={done=0,total=0},error='" + _lua_str(str(e))[:120] + "'}\n",
                        encoding="utf-8")
                except Exception: pass
                res = {"error": str(e)}
            print(json.dumps(res, ensure_ascii=False))
        elif cmd == "complete_node":
            nid = sys.argv[2] if len(sys.argv) > 2 else ""
            _bridge_log(f"complete_node {nid}")
            print(json.dumps(cmd_complete_node(nid), ensure_ascii=False))
        else:
            _bridge_log(f"comando desconhecido: {cmd} argv={sys.argv[1:]}")
            print(json.dumps({"error": f"Comando desconhecido: {cmd}"}))
    except Exception as e:
        import traceback
        _bridge_log("EXCECAO GLOBAL: " + traceback.format_exc(limit=8).replace("\n", " | "))
        print(json.dumps({"error": str(e)})); sys.exit(1)
if __name__ == "__main__": main()
````

### ⚡ [Dionísio] `doxoade/commands/consult_systems/consult_engine.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** resolve_object, get_docstring, get_source, search_modules

```python
import pydoc
import inspect
import io
import sys
from typing import Any, List, Tuple, Optional
class ConsultEngine:
    def resolve_object(self, term: str) -> Optional[Any]:
        try:
            obj = pydoc.locate(term)
            if obj: return obj
        except Exception: pass
        try:
            import importlib
            return importlib.import_module(term)
        except ImportError: return None
    def get_docstring(self, obj: Any) -> str:
        try:
            doc_text = pydoc.render_doc(obj, renderer=pydoc.plaintext)
            return doc_text
        except Exception as e:
            raw_doc = inspect.getdoc(obj)
            return f"Erro ao renderizar via pydoc: {e}\n\nDocstring bruta:\n{raw_doc or 'Sem docstring disponível.'}"
    def get_source(self, obj: Any) -> Optional[str]:
        try: return inspect.getsource(obj)
        except (TypeError, OSError): return None
    def search_modules(self, keyword: str) -> List[Tuple[str, str]]:
        old_stdout = sys.stdout
        sys.stdout = mystdout = io.StringIO()
        try: pydoc.apropos(keyword)
        finally: sys.stdout = old_stdout
        output = mystdout.getvalue().strip()
        if not output: return []
        results = []
        for line in output.split('\n'):
            if line.strip():
                parts = line.split(' - ', 1)
                if len(parts) == 2: results.append((parts[0].strip(), parts[1].strip()))
                else: results.append((line.strip(), ""))
        return results
```

### ⚡ [Dionísio] `doxoade/commands/consult_systems/consult_renderer.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** __init__, render_doc, render_search_results, render_error, render_info, render_deep_search_results

```python
# -*- coding: utf-8 -*-
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.markup import escape
from doxoade.tools.doxcolors import Fore, Style
class ConsultRenderer:
    def __init__(self): self.console = Console()
    def render_doc(self, term: str, doc_text: str, source: str = None):
        self.console.rule(f"[bold blue]📖 Doxoade Consult: {term}[/bold blue]")
        self.console.print(Panel(
            escape(doc_text), 
            title=f"[bold cyan]Documentação[/bold cyan]", 
            border_style="green",
            expand=False,
            padding=(1, 2)
        ))
        if source:
            self.console.print(Panel(
                Syntax(source, "python", theme="monokai", line_numbers=True, word_wrap=True),
                title=f"[bold magenta]Código Fonte[/bold magenta]",
                border_style="magenta",
                expand=False,
                padding=(1, 2)
            ))
    def render_search_results(self, keyword: str, results: list):
        self.console.print(f"\n[bold yellow]🔍 Módulos locais relacionados a '{keyword}':[/bold yellow]\n")
        formatted_results = []
        for mod_name, desc in results:
            clean_desc = escape(desc)
            formatted_results.append(f"[bold cyan]{mod_name}[/bold cyan] - [dim]{clean_desc}[/dim]")
        result_text = "\n".join(formatted_results)
        self.console.print(Panel(
            result_text,
            title=f"[bold magenta]📚 Resultados da Busca ({len(results)} encontrados)[/bold magenta]",
            border_style="magenta",
            expand=False,
            padding=(1, 2)
        ))
    def render_error(self, term: str, error_msg: str):
        clean_msg = escape(error_msg)
        clean_term = escape(term)
        self.console.print(Panel(
            f"[bold red]❌ {clean_msg}[/bold red]\n\n"
            f"[dim]💡 Dicas:[/dim]\n"
            f"[dim]  • Verifique a grafia do módulo (ex: 'os.path', 'json', 'requests')[/dim]\n"
            f"[dim]  • Use 'doxoade consult search {clean_term}' para busca por palavra-chave[/dim]\n"
            f"[dim]  • Use 'doxoade consult keywords' para ver palavras reservadas[/dim]",
            title=f"[bold red]Tópico não encontrado: {clean_term}[/bold red]",
            border_style="red",
            expand=False,
            padding=(1, 2)
        ))
    def render_info(self, title: str, content: str):
        self.console.print(Panel(
            escape(content),
            title=f"[bold cyan]{escape(title)}[/bold cyan]",
            border_style="cyan",
            expand=False,
            padding=(1, 2)
        ))
    def render_deep_search_results(self, keyword: str, results: list):
        self.console.print(f"\n[bold blue]🔍 Busca profunda (Docs HTML) para '{escape(keyword)}':[/bold blue]\n")
        formatted_results = []
        MARK_START = "\x02"
        MARK_END = "\x03"
        for path, title, snippet in results:
            safe_title = escape(title)
            safe_snippet = escape(snippet)
            highlighted_snippet = (
                safe_snippet
                .replace(MARK_START, "[bold yellow on black]")
                .replace(MARK_END, "[/bold yellow on black]")
            )
            formatted_results.append(
                f"[bold cyan]📄 {safe_title}[/bold cyan]\n"
                f"[dim]↳ {escape(path)}[/dim]\n"
                f"   {highlighted_snippet}\n"
            )
        result_text = "\n".join(formatted_results)
        self.console.print(Panel(
            result_text,
            title=f"[bold magenta]📚 Resultados Profundos ({len(results)} encontrados)[/bold magenta]",
            border_style="magenta",
            expand=False,
            padding=(1, 2)
        ))
```

### ⚡ [Hades] `doxoade/commands/consult_systems/consult_shadow_profiler.py`
- **Complexity:** 32 | **Status:** stable
- **Functions:** _generate_shaded_ribbon, _render_composition_bar, __init__, _sampler_loop, __enter__, __exit__, _compile_full_matrix, _persist_matrix, render_hud
- **⚠️ Technical Debt:** 0 tags, 3 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import sys
import os
import time
import json
import tracemalloc
import threading
from pathlib import Path
from collections import defaultdict
from typing import Dict, Any, List, Optional, Tuple
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
try:
    import psutil
    HAS_PSUTIL = True
except ImportError: HAS_PSUTIL = False
def _generate_shaded_ribbon(values: List[float], width: int = 24) -> str:
    if not values: return "[dim]░[/dim]" * width
    if len(values) > width:
        chunk_size = len(values) / width
        resampled = []
        for i in range(width):
            start_idx = int(i * chunk_size)
            end_idx = max(start_idx + 1, int((i + 1) * chunk_size))
            sub = values[start_idx:end_idx]
            resampled.append(sum(sub) / len(sub) if sub else 0.0)
        values = resampled
    elif len(values) < width: values = [values[0]] * (width - len(values)) + values
    min_val = min(values)
    max_val = max(values)
    val_range = max_val - min_val
    if val_range <= 0.0001: return "[dim green]░[/dim green]" * width
    result = []
    for v in values:
        norm = (v - min_val) / val_range
        if norm <= 0.25: result.append("[green]░[/green]")
        elif norm <= 0.55: result.append("[yellow]▒[/yellow]")
        elif norm <= 0.85: result.append("[bold red]▓[/bold red]")
        else: result.append("[bold white on red]█[/bold white on red]")
    return "".join(result)
def _render_composition_bar(boot_pct: float, heap_pct: float, native_pct: float, width: int = 40) -> str:
    w_boot = int(round((boot_pct / 100.0) * width))
    w_heap = int(round((heap_pct / 100.0) * width))
    w_native = max(0, width - (w_boot + w_heap))
    return (
        f"[bold blue]{'█' * w_boot}[/bold blue]"
        f"[bold yellow]{'█' * w_heap}[/bold yellow]"
        f"[bold cyan]{'█' * w_native}[/bold cyan]"
    )
class ShadowProfiler:
    def __init__(self, target_name: str, enabled: bool = False, sample_rate_hz: int = 200):
        self.target_name = target_name
        self.enabled = enabled
        self.interval = 1.0 / sample_rate_hz  
        self.start_wall_time = 0.0
        self.elapsed_ms = 0.0
        self.num_cpus = os.cpu_count() or 1
        self.proc = psutil.Process() if HAS_PSUTIL else None
        self.boot_rss_mb = 0.0
        if self.proc:
            try: self.boot_rss_mb = round(self.proc.memory_info().rss / (1024 * 1024), 2)
            except Exception: pass
        self.timeline_ticks: List[float] = []
        self.timeline_proc_cpu: List[float] = []
        self.timeline_total_cpu: List[float] = []
        self.timeline_rss_ram: List[float] = []
        self.timeline_heap_ram: List[float] = []
        self.timeline_native_ram: List[float] = []
        self.timeline_read_speed_kbps: List[float] = []
        self.timeline_write_speed_kbps: List[float] = []
        self.timeline_locs: List[str] = []
        self._samples = defaultdict(int)
        self._stop_event = threading.Event()
        self._sampler_thread: Optional[threading.Thread] = None
        self.last_cputimes = None
        self.last_wall_tick = 0.0
        self.last_io_counters = None
        self.init_io_counters = None
        self.tracked_files: List[str] = []
        self.output_dir = Path.home() / ".doxoade" / "shadow_profiling"
        self.report_data: Dict[str, Any] = {}
    def _sampler_loop(self):
        t0 = self.start_wall_time
        while not self._stop_event.is_set():
            t_now = time.perf_counter()
            elapsed_ms = (t_now - t0) * 1000.0
            dt = t_now - self.last_wall_tick if self.last_wall_tick > 0 else self.interval
            self.last_wall_tick = t_now
            proc_cpu = 0.0
            total_cpu_pct = 0.0
            rss_val = self.boot_rss_mb
            heap_val = 0.0
            read_speed_kbps = 0.0
            write_speed_kbps = 0.0
            if self.proc:
                try:
                    ct = self.proc.cpu_times()
                    if self.last_cputimes and dt > 0:
                        u_delta = ct.user - self.last_cputimes.user
                        s_delta = ct.system - self.last_cputimes.system
                        proc_cpu = ((u_delta + s_delta) / dt) * 100.0
                        total_cpu_pct = proc_cpu / self.num_cpus
                    self.last_cputimes = ct
                    rss_val = self.proc.memory_info().rss / (1024 * 1024)
                    curr_io = self.proc.io_counters()
                    if self.last_io_counters and dt > 0:
                        r_bytes = max(0, curr_io.read_bytes - self.last_io_counters.read_bytes)
                        w_bytes = max(0, curr_io.write_bytes - self.last_io_counters.write_bytes)
                        read_speed_kbps = (r_bytes / 1024.0) / dt
                        write_speed_kbps = (w_bytes / 1024.0) / dt
                    self.last_io_counters = curr_io
                except Exception: pass
            try:
                curr_traced, _ = tracemalloc.get_traced_memory()
                heap_val = curr_traced / (1024 * 1024)
            except Exception: heap_val = 0.0
            native_val = max(0.0, rss_val - (self.boot_rss_mb + heap_val))
            frames = sys._current_frames()
            active_locations = []
            for tid, frame in frames.items():
                if self._sampler_thread and tid == self._sampler_thread.ident: continue
                code = frame.f_code
                filename = code.co_filename.replace("\\", "/")
                if "doxoade" in filename and "site-packages" not in filename:
                    rel_file = filename.split("doxoade/")[-1]
                    key = (rel_file, frame.f_lineno, code.co_name)
                    self._samples[key] += 1
                    active_locations.append(f"{rel_file}:{frame.f_lineno}")
            loc_summary = active_locations[0] if active_locations else "idle"
            self.timeline_ticks.append(round(elapsed_ms, 1))
            self.timeline_proc_cpu.append(round(proc_cpu, 1))
            self.timeline_total_cpu.append(round(total_cpu_pct, 1))
            self.timeline_rss_ram.append(round(rss_val, 2))
            self.timeline_heap_ram.append(round(heap_val, 2))
            self.timeline_native_ram.append(round(native_val, 2))
            self.timeline_read_speed_kbps.append(round(read_speed_kbps, 1))
            self.timeline_write_speed_kbps.append(round(write_speed_kbps, 1))
            self.timeline_locs.append(loc_summary)
            time.sleep(self.interval)
    def __enter__(self):
        if not self.enabled: return self
        self.output_dir.mkdir(parents=True, exist_ok=True)
        try: tracemalloc.start()
        except Exception: pass
        if self.proc:
            try:
                self.boot_rss_mb = round(self.proc.memory_info().rss / (1024 * 1024), 2)
                self.last_cputimes = self.proc.cpu_times()
                self.init_io_counters = self.proc.io_counters()
                self.last_io_counters = self.init_io_counters
            except Exception: pass
        self.start_wall_time = time.perf_counter()
        self.last_wall_tick = self.start_wall_time
        self._stop_event.clear()
        self._sampler_thread = threading.Thread(target=self._sampler_loop, daemon=True)
        self._sampler_thread.start()
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        if not self.enabled: return
        self._stop_event.set()
        if self._sampler_thread: self._sampler_thread.join(timeout=0.6)
        self.elapsed_ms = (time.perf_counter() - self.start_wall_time) * 1000.0
        try: tracemalloc.stop()
        except Exception: pass
        if self.proc:
            try:
                open_files = self.proc.open_files()
                self.tracked_files = [
                    f.path for f in open_files
                    if not f.path.endswith((".pyd", ".dll", ".so"))
                ][:8]
            except Exception: pass
        self._compile_full_matrix()
        self._persist_matrix()
    def _compile_full_matrix(self):
        total_samples = sum(self._samples.values())
        hot_paths = []
        for (rel_file, lineno, func_name), hits in self._samples.items():
            pct = (hits / total_samples * 100.0) if total_samples > 0 else 0.0
            est_ms = (hits / total_samples) * self.elapsed_ms if total_samples > 0 else 0.0
            avg_per_hit_ms = est_ms / hits if hits > 0 else 0.0
            hot_paths.append({
                "file": rel_file,
                "line": lineno,
                "func": func_name,
                "hits": hits,
                "pct": round(pct, 1),
                "est_ms": round(est_ms, 2),
                "avg_ms": round(avg_per_hit_ms, 3)
            })
        hot_paths.sort(key=lambda x: x["hits"], reverse=True)
        peak_proc_cpu = max(self.timeline_proc_cpu) if self.timeline_proc_cpu else 0.0
        avg_proc_cpu = sum(self.timeline_proc_cpu) / len(self.timeline_proc_cpu) if self.timeline_proc_cpu else 0.0
        peak_total_cpu = max(self.timeline_total_cpu) if self.timeline_total_cpu else 0.0
        avg_total_cpu = sum(self.timeline_total_cpu) / len(self.timeline_total_cpu) if self.timeline_total_cpu else 0.0
        peak_rss = max(self.timeline_rss_ram) if self.timeline_rss_ram else self.boot_rss_mb
        avg_rss = sum(self.timeline_rss_ram) / len(self.timeline_rss_ram) if self.timeline_rss_ram else self.boot_rss_mb
        avg_heap = sum(self.timeline_heap_ram) / len(self.timeline_heap_ram) if self.timeline_heap_ram else 0.0
        peak_heap = max(self.timeline_heap_ram) if self.timeline_heap_ram else 0.0
        avg_native = sum(self.timeline_native_ram) / len(self.timeline_native_ram) if self.timeline_native_ram else 0.0
        total_comp = self.boot_rss_mb + avg_heap + avg_native
        pct_boot = (self.boot_rss_mb / total_comp) * 100.0 if total_comp > 0 else 100.0
        pct_heap = (avg_heap / total_comp) * 100.0 if total_comp > 0 else 0.0
        pct_native = (avg_native / total_comp) * 100.0 if total_comp > 0 else 0.0
        total_read_mb = 0.0
        total_write_mb = 0.0
        read_ops = 0
        write_ops = 0
        if self.proc and self.init_io_counters and self.last_io_counters:
            try:
                total_read_mb = (self.last_io_counters.read_bytes - self.init_io_counters.read_bytes) / (1024.0 * 1024.0)
                total_write_mb = (self.last_io_counters.write_bytes - self.init_io_counters.write_bytes) / (1024.0 * 1024.0)
                read_ops = self.last_io_counters.read_count - self.init_io_counters.read_count
                write_ops = self.last_io_counters.write_count - self.init_io_counters.write_count
            except Exception: pass
        peak_read_speed = max(self.timeline_read_speed_kbps) if self.timeline_read_speed_kbps else 0.0
        avg_read_speed = sum(self.timeline_read_speed_kbps) / len(self.timeline_read_speed_kbps) if self.timeline_read_speed_kbps else 0.0
        peak_write_speed = max(self.timeline_write_speed_kbps) if self.timeline_write_speed_kbps else 0.0
        avg_write_speed = sum(self.timeline_write_speed_kbps) / len(self.timeline_write_speed_kbps) if self.timeline_write_speed_kbps else 0.0
        chrono_phases = []
        if self.timeline_locs:
            step = max(1, len(self.timeline_locs) // 6)
            for i in range(0, len(self.timeline_locs), step):
                window = self.timeline_locs[i:i + step]
                dominant = max(set(window), key=window.count)
                t_start = self.timeline_ticks[i]
                t_end = self.timeline_ticks[min(i + step - 1, len(self.timeline_ticks) - 1)]
                chrono_phases.append({
                    "start_ms": t_start,
                    "end_ms": t_end,
                    "focus": dominant
                })
        self.report_data = {
            "target": self.target_name,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "wall_time_ms": round(self.elapsed_ms, 2),
            "hardware": {
                "num_cpus": self.num_cpus,
                "total_samples": total_samples,
                "sample_rate_hz": int(1.0 / self.interval)
            },
            "cpu": {
                "peak_proc_cpu": round(peak_proc_cpu, 1),
                "avg_proc_cpu": round(avg_proc_cpu, 1),
                "peak_total_cpu": round(peak_total_cpu, 1),
                "avg_total_cpu": round(avg_total_cpu, 1),
                "ribbon": _generate_shaded_ribbon(self.timeline_proc_cpu)
            },
            "memory": {
                "boot_base_mb": self.boot_rss_mb,
                "avg_rss_mb": round(avg_rss, 2),
                "peak_rss_mb": round(peak_rss, 2),
                "delta_mb": round(peak_rss - self.boot_rss_mb, 2),
                "avg_heap_mb": round(avg_heap, 2),
                "peak_heap_mb": round(peak_heap, 2),
                "avg_native_mb": round(avg_native, 2),
                "composition_pct": {
                    "boot": round(pct_boot, 1),
                    "heap": round(pct_heap, 1),
                    "native": round(pct_native, 1)
                },
                "ribbon_rss": _generate_shaded_ribbon(self.timeline_rss_ram),
                "ribbon_heap": _generate_shaded_ribbon(self.timeline_heap_ram)
            },
            "disk": {
                "total_read_mb": round(total_read_mb, 2),
                "total_write_mb": round(total_write_mb, 2),
                "read_ops": read_ops,
                "write_ops": write_ops,
                "peak_read_speed_kbps": round(peak_read_speed, 1),
                "avg_read_speed_kbps": round(avg_read_speed, 1),
                "peak_write_speed_kbps": round(peak_write_speed, 1),
                "avg_write_speed_kbps": round(avg_write_speed, 1),
                "ribbon_read_speed": _generate_shaded_ribbon(self.timeline_read_speed_kbps),
                "ribbon_write_speed": _generate_shaded_ribbon(self.timeline_write_speed_kbps),
                "active_files": self.tracked_files
            },
            "chrono_phases": chrono_phases,
            "hot_paths": hot_paths[:10],
            "series": {
                "ticks_ms": self.timeline_ticks,
                "proc_cpu_pct": self.timeline_proc_cpu,
                "total_cpu_pct": self.timeline_total_cpu,
                "rss_ram_mb": self.timeline_rss_ram,
                "heap_ram_mb": self.timeline_heap_ram,
                "native_ram_mb": self.timeline_native_ram,
                "read_speed_kbps": self.timeline_read_speed_kbps,
                "write_speed_kbps": self.timeline_write_speed_kbps
            }
        }
    def _persist_matrix(self):
        try:
            filename = f"timeline_{int(time.time())}_{self.target_name}.json"
            dump_path = self.output_dir / filename
            dump_path.write_text(json.dumps(self.report_data, indent=2), encoding="utf-8")
            self.report_data["dump_path"] = str(dump_path)
        except Exception: pass
    def render_hud(self, console: Optional[Console] = None):
        if not self.enabled or not self.report_data: return
        c = console or Console()
        d = self.report_data
        wall = d["wall_time_ms"]
        hw = d["hardware"]
        cpu = d["cpu"]
        mem = d["memory"]
        disk = d["disk"]
        c.print(f"\n[bold magenta]🦅 SHADOW TIMELINE & FORENSIC MATRIX: {d['target'].upper()}[/bold magenta] "
                f"[dim]({wall:.1f}ms | {hw['num_cpus']} CPUs | {hw['total_samples']} Amostras a {hw['sample_rate_hz']}Hz)[/dim]")
        res_table = Table(box=None, padding=(0, 2), show_header=False)
        res_table.add_column("Recurso", style="bold cyan", width=16)
        res_table.add_column("Ribbon (░▒▓█)", width=28)
        res_table.add_column("Detalhamento de Uso", style="white")
        res_table.add_row(
            "CPU PROCESSO",
            cpu["ribbon"],
            f"Pico: [bold red]{cpu['peak_proc_cpu']}%[/bold red] de 1 Core | Méd: {cpu['avg_proc_cpu']}%"
        )
        res_table.add_row(
            "CPU TOTAL (PC)",
            _generate_shaded_ribbon(d["series"]["total_cpu_pct"]),
            f"Pico: [bold yellow]{cpu['peak_total_cpu']}%[/bold yellow] da máquina | Méd: {cpu['avg_total_cpu']}%"
        )
        res_table.add_row(
            "RAM RSS (TOTAL)",
            mem["ribbon_rss"],
            f"Início: {mem['boot_base_mb']}MB ➔ Pico: [bold green]{mem['peak_rss_mb']}MB[/bold green] (Δ {mem['delta_mb']:+.2f}MB)"
        )
        res_table.add_row(
            "HEAP COMANDO",
            mem["ribbon_heap"],
            f"Média: [bold yellow]{mem['avg_heap_mb']}MB[/bold yellow] | Pico: [bold yellow]{mem['peak_heap_mb']}MB[/bold yellow]"
        )
        res_table.add_row(
            "TAXA DISK READ",
            disk["ribbon_read_speed"],
            f"Pico: [bold cyan]{disk['peak_read_speed_kbps']} KB/s[/bold cyan] | Méd: {disk['avg_read_speed_kbps']} KB/s"
        )
        res_table.add_row(
            "TAXA DISK WRITE",
            disk["ribbon_write_speed"],
            f"Pico: [bold magenta]{disk['peak_write_speed_kbps']} KB/s[/bold magenta] | Méd: {disk['avg_write_speed_kbps']} KB/s"
        )
        c.print(Panel(
            res_table,
            title="[bold magenta]⚡ Consumo de Recursos no Tempo (░ Baixo | ▒ Médio | ▓ Alto | █ Saturado)[/bold magenta]",
            border_style="magenta"
        ))
        io_files_str = "\n".join([f"    [dim]↳ {f}[/dim]" for f in disk["active_files"]]) if disk["active_files"] else "    [dim]Nenhum arquivo mantido aberto diretamente[/dim]"
        io_panel_content = (
            f"  [bold]Volume Total Transferido:[/bold]  Lidos: [bold cyan]{disk['total_read_mb']} MB[/bold cyan] | "
            f"Gravados: [bold magenta]{disk['total_write_mb']} MB[/bold magenta]\n"
            f"  [bold]Operações Físicas (Syscalls):[/bold] [bold cyan]{disk['read_ops']}[/bold cyan] Leituras | "
            f"[bold magenta]{disk['write_ops']}[/bold magenta] Gravações\n\n"
            f"  [bold yellow]📂 Alvos de I/O em Aberto Durante a Execução:[/bold yellow]\n{io_files_str}"
        )
        c.print(Panel(
            io_panel_content,
            title="[bold blue]💾 Diagnóstico Forense de I/O de Disco (Throughput & Syscalls)[/bold blue]",
            border_style="blue"
        ))
        comp = mem["composition_pct"]
        comp_bar = _render_composition_bar(comp["boot"], comp["heap"], comp["native"], width=36)
        mem_panel_content = (
            f"  [bold]Distribuição Proporcional Média:[/bold]  {comp_bar}\n\n"
            f"  [bold blue]■ BOOT BASE (Doxoade Core):[/bold blue]  [white]{mem['boot_base_mb']} MB[/white] "
            f"[dim]({comp['boot']}%) — Carga inicial da VM, Vulcan e subsistemas[/dim]\n"
            f"  [bold yellow]■ HEAP DINÂMICO (Comando):[/bold yellow]   [white]{mem['avg_heap_mb']} MB[/white] "
            f"[dim]({comp['heap']}%) — Estruturas do algoritmo sob teste (pico: {mem['peak_heap_mb']}MB)[/dim]\n"
            f"  [bold cyan]■ CACHES & NATIVOS (C/OS):[/bold cyan]   [white]{mem['avg_native_mb']} MB[/white] "
            f"[dim]({comp['native']}%) — Páginas SQLite WAL, buffers C e I/O[/dim]"
        )
        c.print(Panel(
            mem_panel_content,
            title="[bold cyan]🧠 Decomposição Estrutural da Memória RAM[/bold cyan]",
            border_style="cyan"
        ))
        if d.get("chrono_phases"):
            c.print("[bold yellow]⏱️  Evolução Cronológica (Slices Temporais do Processamento):[/bold yellow]")
            phase_lines = []
            for p in d["chrono_phases"]:
                focus_clean = p['focus'] if p['focus'] != "idle" else "[dim]I/O / SQLite Native Wait / Idle[/dim]"
                phase_lines.append(f"  [cyan]{p['start_ms']:>6.0f}ms - {p['end_ms']:>6.0f}ms[/cyan] ➔ [white bold]{focus_clean}[/white bold]")
            c.print("\n".join(phase_lines))
        paths = d.get("hot_paths", [])
        if paths:
            c.print("\n[bold red]🔥 Hotspots e Gargalos de Código Triangulados:[/bold red]")
            t_hot = Table(header_style="bold magenta", border_style="dim white", expand=False)
            t_hot.add_column("Arquivo:Linha", style="cyan", no_wrap=True)
            t_hot.add_column("Função", style="bold yellow")
            t_hot.add_column("Hits", justify="right", style="green")
            t_hot.add_column("% Atividade", justify="right", style="bold red")
            t_hot.add_column("Tempo Est.", justify="right", style="white")
            t_hot.add_column("Média/Hit", justify="right", style="dim white")
            for item in paths:
                t_hot.add_row(
                    f"{item['file']}:{item['line']}",
                    item["func"],
                    str(item["hits"]),
                    f"{item['pct']:.1f}%",
                    f"{item['est_ms']:.1f}ms",
                    f"{item['avg_ms']:.2f}ms"
                )
            c.print(t_hot)
        dump = d.get("dump_path")
        if dump: c.print(f"[dim]💾 Dossiê NSR temporal persistido em: {dump}[/dim]\n")
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/automate_boring_stuff_converter.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** run_converter, _download_chapter, convert

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class AutomateBoringStuffConverter(BaseCanonicalConverter):
    category = "python_basic_automate"
    canonical_filename = "automate_boring_stuff.jsonl"
    default_source_url = "https://automatetheboringstuff.com/2e"
    CHAPTERS = [
        ("chapter0",  "Chapter 0: Introduction"),
        ("chapter1",  "Chapter 1: Python Basics"),
        ("chapter2",  "Chapter 2: Flow Control"),
        ("chapter3",  "Chapter 3: Functions"),
        ("chapter4",  "Chapter 4: Lists"),
        ("chapter5",  "Chapter 5: Dictionaries and Structuring Data"),
        ("chapter6",  "Chapter 6: Manipulating Strings"),
        ("chapter7",  "Chapter 7: Pattern Matching with Regular Expressions"),
        ("chapter8",  "Chapter 8: Input Validation"),
        ("chapter9",  "Chapter 9: Reading and Writing Files"),
        ("chapter10", "Chapter 10: Organizing Files"),
        ("chapter11", "Chapter 11: Debugging"),
        ("chapter12", "Chapter 12: Web Scraping"),
        ("chapter13", "Chapter 13: Working with Excel Spreadsheets"),
        ("chapter14", "Chapter 14: Working with Google Sheets"),
        ("chapter15", "Chapter 15: Working with PDF and Word Documents"),
        ("chapter16", "Chapter 16: Working with CSV Files and JSON Data"),
        ("chapter17", "Chapter 17: Keeping Time, Scheduling Tasks, and Launching Programs"),
        ("chapter18", "Chapter 18: Sending Email and Text Messages"),
        ("chapter19", "Chapter 19: Manipulating Images"),
        ("chapter20", "Chapter 20: Controlling the Keyboard and Mouse with GUI Automation"),
    ]
    def _download_chapter(self, item: Tuple[int, str, str]) -> Tuple[int, str, str, Optional[str]]:
        idx, slug, title = item
        url = f"{self.default_source_url}/{slug}/"
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Doxoade-Ingestor/1.0)"},
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                if resp.status == 200:
                    html = resp.read().decode("utf-8", errors="replace")
                    if len(html) > 2000: return idx, slug, title, html
        except Exception: pass
        return idx, slug, title, None
    def convert(self, source_url: Optional[str] = None) -> Path:
        print(f"\n[*] 📥 Baixando capítulos de Automate the Boring Stuff 2e "
              f"({len(self.CHAPTERS)} capítulos)...")
        indexer = DocIndexer()  
        records: List[Dict[str, Any]] = []
        items = [
            (i + 1, slug, title)
            for i, (slug, title) in enumerate(self.CHAPTERS)
        ]
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(self._download_chapter, it) for it in items]
            for fut in as_completed(futures):
                idx, slug, title, raw_html = fut.result()
                if not raw_html:
                    print(f"  ✖ [FALHA] Não foi possível baixar: {slug}")
                    continue
                try: md = indexer.html_to_markdown(raw_html, title_fallback=title)
                except Exception as e:
                    print(f"  ✖ [FALHA] Parser HTML ({slug}): {e}")
                    continue
                header = (
                    f"
                    f"> Fonte: Al Sweigart (2nd Edition) — {slug}\n\n"
                )
                content = header + md.strip()
                uid = f"python/basic/automate/{slug}"
                keywords = self.extract_keywords(title, content, max_words=45)
                records.append({
                    "uid": uid,
                    "path": uid,
                    "category": self.category,
                    "title": f"Automate — {title}",
                    "keywords": keywords,
                    "content": content,
                    "_order": idx,
                })
                print(f"  ✔ [OK] Cap {idx:02d}: {title[:40]}... ({len(content)} bytes)")
        records.sort(key=lambda r: r["_order"])
        for r in records: del r["_order"]
        print(f"\n[*] Concluído download de {len(records)}/{len(self.CHAPTERS)} capítulos.")
        return self.save_canonical(records)
def run_converter():
    converter = AutomateBoringStuffConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Hades] `doxoade/commands/consult_systems/converters/base_converter.py`
- **Complexity:** 6 | **Status:** stable
- **Functions:** __init__, slugify, extract_keywords, download_text, validate_record, save_canonical, convert

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import json
import re
import urllib.request
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Dict, Any, Optional
class BaseCanonicalConverter(ABC):
    category: str = "general"
    default_source_url: str = ""
    canonical_filename: str = ""
    def __init__(self, output_dir: Optional[Path] = None):
        self.canonical_dir = output_dir or (Path.home() / ".doxoade" / "consult" / "canonical")
        self.cache_dir = Path.home() / ".doxoade" / "consult" / "cache" / "raw_downloads"
        self.canonical_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.output_file = self.canonical_dir / (self.canonical_filename or f"{self.category}.jsonl")
    @staticmethod
    def slugify(text: str) -> str:
        text = re.sub(r'^\d+[\.\)]\s*', '', text)
        text = re.sub(r'[^\w\s-]', '', text).strip().lower()
        return re.sub(r'[-\s]+', '_', text)
    @staticmethod
    def extract_keywords(title: str, content: str, max_words: int = 40) -> str:
        raw_words = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]{2,}\b', title)
        code_blocks = re.findall(r'```(?:python|py)?(.*?)```', content, re.DOTALL)
        for block in code_blocks:
            identifiers = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]{2,}\b', block)
            raw_words.extend(identifiers[:30])
        stopwords = {
            'def', 'class', 'import', 'from', 'return', 'self', 'true', 'false',
            'none', 'and', 'for', 'in', 'with', 'open', 'try', 'except', 'pass'
        }
        unique: List[str] = []
        for w in raw_words:
            wl = w.lower()
            if wl not in stopwords and wl not in unique: unique.append(wl)
        return " ".join(unique[:max_words])
    def download_text(self, url: str) -> str:
        print(f"[*] Baixando fonte bruta: {url}")
        req = urllib.request.Request(
            url,
            headers={'User-Agent': f'Doxoade-Ingestor/1.0 ({self.category})'}
        )
        with urllib.request.urlopen(req, timeout=30) as resp: raw_bytes = resp.read()
        return raw_bytes.decode('utf-8', errors='replace')
    def validate_record(self, record: Dict[str, Any]) -> bool:
        required_keys = {"uid", "path", "category", "title", "keywords", "content"}
        if not required_keys.issubset(record.keys()): return False
        if not record["uid"] or not record["title"] or not record["content"]: return False
        return True
    def save_canonical(self, records: List[Dict[str, Any]]) -> Path:
        valid_records = [r for r in records if self.validate_record(r)]
        print(f"[*] Validando e gravando {len(valid_records)} capítulos canônicos em: {self.output_file}")
        temp_file = self.output_file.with_suffix(".tmp")
        with open(temp_file, "w", encoding="utf-8") as f:
            for rec in valid_records: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        temp_file.replace(self.output_file)
        print(f"✔ [THOTH] Dataset canônico salvo com integridade: {self.output_file.name}")
        return self.output_file
    @abstractmethod
    def convert(self, source_url: Optional[str] = None) -> Path: pass
````

### ⚡ [Hades] `doxoade/commands/consult_systems/converters/bash_shell_converter.py`
- **Complexity:** 48 | **Status:** stable
- **Functions:** __init__, convert, _chunk_manual, _html_to_markdown, _extract_tags, _classify_difficulty, _extract_keywords, _count_records
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import re
import json
import urllib.request
from pathlib import Path
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
try:
    from .base_converter import BaseCanonicalConverter
    from ..doc_indexer import DocIndexer
except ImportError:
    try:
        from consult_systems.converters.base_converter import BaseCanonicalConverter
        from consult_systems.doc_indexer import DocIndexer
    except ImportError:
        print("❌ Erro: Não foi possível importar dependências do BashConverter")
        sys.exit(1)
class BashShellConverter(BaseCanonicalConverter):
    category = "bash_reference"
    canonical_filename = "bash_shell.jsonl"
    SOURCE_URLS = [
        "https://www.gnu.org/software/bash/manual/bash.html",
        "https://ftp.gnu.org/gnu/bash/bash-doc/bash.html",
        "https://tiswww.case.edu/php/chet/bash/bash.html",
    ]
    def __init__(self):
        self.output_dir = Path.home() / ".doxoade" / "consult" / "canonical"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.output_path = self.output_dir / self.canonical_filename
    def convert(self, force: bool = False) -> int:
        if self.output_path.exists() and not force:
            print(f"📦 {self.canonical_filename} já existe, pulando download.")
            return self.output_path  
        print(f"\n[*] 📥 Baixando GNU Bash Reference Manual...")
        html_content = None
        for url in self.SOURCE_URLS:
            try:
                print(f"    Tentando: {url}")
                req = urllib.request.Request(
                    url,
                    headers={'User-Agent': 'Mozilla/5.0 (Consult System)'}
                )
                with urllib.request.urlopen(req, timeout=30) as response:
                    html_content = response.read().decode('utf-8')
                    print(f"    ✅ Sucesso! ({len(html_content)} bytes)")
                    break
            except Exception as e:
                print(f"    ❌ Falhou: {e}")
                continue
        if not html_content:
            print(f"❌ Todas as URLs falharam. Tente novamente mais tarde.")
            return 0
        print(f"[*] Processando HTML...")
        chunks = self._chunk_manual(html_content)
        print(f"[*] {len(chunks)} seções detectadas.")
        records = []
        for i, chunk in enumerate(chunks, 1):
            path = f"shell/bash/{chunk['section_id']}"
            title = f"Bash {chunk['section_id']}: {chunk['title']}"
            content = chunk['content']
            keywords = self._extract_keywords(chunk['title'], content)
            records.append({
            "path": path,
            "title": title,
            "content": content,
            "keywords": keywords,
            "tags": json.dumps(chunk.get('tags', []), ensure_ascii=False),  
            "difficulty": self._classify_difficulty(content),
            "related_paths": json.dumps([], ensure_ascii=False)  
            })
            print(f"  ✔ [OK] {chunk['section_id']} – {chunk['title'][:40]}... ({len(content)} bytes)")
        with open(self.output_path, 'w', encoding='utf-8') as f:
            for record in records: f.write(json.dumps(record, ensure_ascii=False) + '\n')
        print(f"\n[*] Total: {len(records)} seções do manual Bash.")
        print(f"[*] Arquivo salvo: {self.output_path}")
        return self.output_path
    def _chunk_manual(self, html: str) -> List[Dict[str, Any]]:
        soup = BeautifulSoup(html, 'html.parser')
        chunks = []
        headers = soup.find_all(['h1', 'h2', 'h3', 'h4'])
        for i, header in enumerate(headers):
            text = header.get_text(strip=True)
            if len(text) < 3: continue
            match = re.match(r'^(\d+(?:\.\d+)*)', text)
            if match:
                section_num = match.group(1)
                title = text[len(section_num):].strip()
                content_parts = []
                next_header = headers[i + 1] if i + 1 < len(headers) else None
                current = header.next_sibling
                while current and current != next_header:
                    if hasattr(current, 'name'):
                        if current.name in ['p', 'pre', 'code', 'ul', 'ol', 'table']: content_parts.append(str(current))
                        elif current.name in ['h1', 'h2', 'h3', 'h4']: break
                    current = current.next_sibling
                content_html = '\n'.join(content_parts)
                content_md = self._html_to_markdown(content_html)
                if len(content_md) < 100: continue
                chunks.append({
                    'section_id': section_num,
                    'title': title,
                    'content': content_md,
                    'tags': self._extract_tags(title, content_md)
                })
        if not chunks:
            print("[*] Estratégia 1 falhou, tentando anchors SEC*...")
            anchors = soup.find_all('a', id=True)
            sec_anchors = [a for a in anchors if re.match(r'^SEC\d+', a.get('id', ''))]
            for i, anchor in enumerate(sec_anchors):
                sec_id = anchor.get('id')
                section_num = sec_id.replace('SEC', '')
                title_elem = anchor.find_next(['h1', 'h2', 'h3', 'h4', 'strong', 'b'])
                title = title_elem.get_text(strip=True) if title_elem else f"Section {section_num}"
                next_anchor = sec_anchors[i + 1] if i + 1 < len(sec_anchors) else None
                content_parts = []
                current = anchor.parent
                if current: current = current.next_sibling
                while current:
                    if hasattr(current, 'name'):
                        if current.name == 'a' and current.get('id', '').startswith('SEC'): break
                        if current.name in ['p', 'pre', 'code', 'ul', 'ol', 'table', 'div']: content_parts.append(str(current))
                    current = current.next_sibling
                content_html = '\n'.join(content_parts)
                content_md = self._html_to_markdown(content_html)
                if len(content_md) < 100: continue
                chunks.append({
                    'section_id': section_num,
                    'title': title,
                    'content': content_md,
                    'tags': self._extract_tags(title, content_md)
                })
        if not chunks:
            print("[*] Estratégia 2 falhou, tentando H1/H2 genéricos...")
            headers = soup.find_all(['h1', 'h2'])
            for i, header in enumerate(headers):
                title = header.get_text(strip=True)
                if len(title) < 3: continue
                section_id = re.sub(r'[^\w\s]', '', title)[:30].strip().replace(' ', '_')
                content_parts = []
                next_header = headers[i + 1] if i + 1 < len(headers) else None
                current = header.next_sibling
                while current and current != next_header:
                    if hasattr(current, 'name'):
                        if current.name in ['p', 'pre', 'code', 'ul', 'ol', 'table']: content_parts.append(str(current))
                        elif current.name in ['h1', 'h2']: break
                    current = current.next_sibling
                content_html = '\n'.join(content_parts)
                content_md = self._html_to_markdown(content_html)
                if len(content_md) < 100: continue
                chunks.append({
                    'section_id': section_id or f"section_{i}",
                    'title': title,
                    'content': content_md,
                    'tags': self._extract_tags(title, content_md)
                })
        return chunks
    def _html_to_markdown(self, html: str) -> str:
        soup = BeautifulSoup(html, 'html.parser')
        for tag in soup(['script', 'style']): tag.decompose()
        md_lines = []
        for elem in soup.find_all(['p', 'pre', 'code', 'ul', 'ol', 'li', 'table', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            if elem.name == 'p':
                text = elem.get_text(strip=True)
                if text: md_lines.append(f"\n{text}\n")
            elif elem.name == 'pre':
                code = elem.get_text()
                if code.strip(): md_lines.append(f"\n```bash\n{code}\n```\n")
            elif elem.name == 'code':
                text = elem.get_text()
                if text and not elem.find_parent('pre'): md_lines.append(f"`{text}`")
            elif elem.name == 'li':
                text = elem.get_text(strip=True)
                md_lines.append(f"- {text}")
            elif elem.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                level = int(elem.name[1])
                text = elem.get_text(strip=True)
                md_lines.append(f"\n{'
        return '\n'.join(md_lines).strip()
    def _extract_tags(self, title: str, content: str) -> List[str]:
        tags = set()
        bash_keywords = {
            'variable': ['variable', 'variables', 'assignment'],
            'expansion': ['expansion', 'parameter', 'substitution'],
            'quoting': ['quoting', 'quote', 'escape'],
            'redirection': ['redirection', 'redirect', 'pipe'],
            'command': ['command', 'builtin', 'function'],
            'control': ['control', 'flow', 'conditional', 'loop'],
            'array': ['array', 'indexed', 'associative'],
            'pattern': ['pattern', 'matching', 'glob', 'regex'],
            'signal': ['signal', 'trap', 'handler'],
            'job': ['job', 'background', 'foreground', 'suspend'],
            'history': ['history', 'expansion', 'recall'],
            'shell': ['shell', 'bash', 'sh', 'posix'],
        }
        text_lower = (title + ' ' + content[:500]).lower()
        for tag, keywords in bash_keywords.items():
            if any(kw in text_lower for kw in keywords): tags.add(tag)
        return list(tags)[:10]  
    def _classify_difficulty(self, content: str) -> str:
        advanced_indicators = [
            'metaprogramming', 'coprocess', 'loadable builtin',
            'restricted shell', 'debugger', 'programmable completion'
        ]
        content_lower = content.lower()
        if any(indicator in content_lower for indicator in advanced_indicators): return 'advanced'
        elif len(content) > 10000: return 'intermediate'
        else: return 'beginner'
    def _extract_keywords(self, title: str, content: str) -> List[str]:
        text = (title + ' ' + content[:1000]).lower()
        stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to',
            'for', 'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were',
            'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            'will', 'would', 'could', 'should', 'may', 'might', 'must',
            'can', 'this', 'that', 'these', 'those', 'it', 'its'
        }
        words = re.findall(r'\b[a-z_][a-z0-9_]{2,}\b', text)
        keywords = [w for w in words if w not in stopwords]
        seen = set()
        unique_keywords = []
        for kw in keywords:
            if kw not in seen:
                seen.add(kw)
                unique_keywords.append(kw)
        return unique_keywords[:20]
    def _count_records(self) -> int:
        if not self.output_path.exists(): return 0
        with open(self.output_path, 'r', encoding='utf-8') as f: return sum(1 for _ in f)
if __name__ == "__main__":
    converter = BashShellConverter()
    count = converter.convert()
    print(f"\n✅ Bash converter concluído: {count} registros")
````

### ⚡ [Hades] `doxoade/commands/consult_systems/converters/bucket_a_classic_errors_converter.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** run_converter, __init__, _extract_keywords, convert, _extract_keywords, _find_related

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
from pathlib import Path
from typing import List, Dict, Any
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
CLASSIC_ERRORS: List[Dict[str, Any]] = [
    {
        "path": "c/errors/classic/implicit_declaration",
        "title": "Erro: implicit declaration of function 'printf'",
        "category": "c_errors_classic",
        "difficulty": "beginner",
        "tags": ["c", "gcc", "clang", "warning", "implicit-declaration"],
        "content": """
```
warning: implicit declaration of function 'printf' [-Wimplicit-function-declaration]
note: include '<stdio.h>' or provide a declaration of 'printf'
```
Você usou `printf()` sem incluir `<stdio.h>`. O compilador não conhece a função e assume uma assinatura genérica (retorno `int`, argumentos desconhecidos), o que pode causar comportamento indefinido.
```c
// ❌ missing_include.c
int main() {
    printf("Hello, world!\\n");  // printf não foi declarado
    return 0;
}
```
**Compilação:**
```bash
$ gcc -Wall -Wextra missing_include.c
missing_include.c: In function 'main':
missing_include.c:3:5: warning: implicit declaration of function 'printf'
```
```c
// ✅ missing_include_fixed.c
int main() {
    printf("Hello, world!\\n");
    return 0;
}
```
- Sempre inclua os headers das funções que usar (`man 3 printf` mostra `
- Use `-Wall -Wextra -Werror` para transformar warnings em erros
- No GCC 14+, `-Wimplicit-function-declaration` é **erro por padrão** (não warning)
- Use `clang-tidy` para detectar includes faltantes automaticamente
- GCC: `-Wimplicit-function-declaration`
- Clang: `err_implicit_function_declaration`
- Consult: `c/gcc/porting/gcc-14` (mudança de warning → error)
```
/usr/bin/ld: main.o: in function `main':
main.c:(.text+0x15): undefined reference to `foo'
collect2: error: ld returned 1 exit status
```
O linker não encontrou a implementação da função `foo`. O código compilou (declarou `foo`), mas não linkou (não achou o `.o` ou `.a`/`.so` com a definição).
```c
// main.c
extern int foo(int x);  // declaração OK
int main() { return foo(42); }  // linker não acha foo()
```
```bash
$ gcc main.c -o main
/usr/bin/ld: undefined reference to `foo'
```
```bash
gcc main.c foo.c -o main
gcc main.c -lfoo -o main
gcc main.c -L/path/to/lib -lfoo -o main
```
- Sempre compile todos os `.c` do projeto juntos: `gcc *.c -o app`
- Use Makefiles ou CMake para gerenciar dependências
- Verifique `nm libfoo.a | grep foo` para confirmar que o símbolo existe
- Em C++, cuidado com `extern "C"` para interoperabilidade C/C++
- GCC: Link Options (`-l`, `-L`)
- Consult: `c/linker/basics`
```
/usr/bin/ld: foo.o:(.bss+0x0): multiple definition of `foo';
main.o:(.bss+0x0): first defined here
collect2: error: ld returned 1 exit status
```
O símbolo `foo` foi definido mais de uma vez no programa final. Isso viola a **One Definition Rule (ODR)** do C. Geralmente acontece quando você define variáveis/funções em headers em vez de apenas declará-las.
```c
// ❌ config.h (ERRADO: define em header)
int global_counter = 0;
void helper() { /* ... */ }
// main.c
// utils.c
```
```c
// ✅ config.h (use apenas declarações)
extern int global_counter;   // declaração, não definição
void helper(void);           // protótipo
// config.c (definição em UM único .c)
int global_counter = 0;
void helper(void) { /* ... */ }
// main.c e utils.c
```
- **Regra de ouro:** headers têm apenas **declarações** (`extern`, protótipos), nunca definições
- Use **include guards** (`
- Use `
- Variáveis globais: defina em UM `.c`, declare `extern` no header
- Funções inline: use `static inline` ou `inline` (C99+)
- C99 §6.9 (External definitions)
- Consult: `c/linker/basics`
```
main.c:10:1: error: expected ';' before '}' token
   10 | }
      | ^
      | ;
```
Faltou um ponto-e-vírgula no final de uma instrução anterior. O compilador só percebe no próximo token que não deveria estar ali (geralmente `}`).
```c
// ❌ missing_semicolon.c
int main() {
    int x = 5
    return 0;  // ← erro reportado AQUI, mas o problema está na linha anterior
}
```
```c
// ✅ missing_semicolon_fixed.c
int main() {
    int x = 5;   // ← adicione o ;
    return 0;
}
```
- Leia a linha **anterior** ao erro reportado
- Use um editor com **syntax highlighting** (erros de `;` ficam óbvios)
- Habilite `-Wall` — o GCC avisa sobre statements sem efeito
- Formate o código consistentemente (um statement por linha)
- C99 §6.8 (Statements and blocks)
```
main.c:5:20: error: expected ')' before 'x'
    5 |     if (x > 0 && y < 10 {
      |                    ^
      |                    )
```
Faltou um parêntese de fechamento `)` em uma expressão (geralmente `if`, `while`, `for`, ou chamada de função).
```c
// ❌ missing_paren.c
int main() {
    int x = 5, y = 3;
    if (x > 0 && y < 10 {  // falta )
        return 1;
    }
    return 0;
}
```
```c
// ✅ missing_paren_fixed.c
int main() {
    int x = 5, y = 3;
    if (x > 0 && y < 10) {  // adicione )
        return 1;
    }
    return 0;
}
```
- Conte os parênteses: cada `(` deve ter um `)` correspondente
- Use editores com **bracket matching** (VS Code, Vim, Emacs, Doxly)
- Habilite `-Wall -Wextra` — warnings ajudam a localizar o problema
- Escreva código com poucos níveis de aninhamento (refatore funções longas)
- C99 §6.5 (Expressions)
```
warning: incompatible pointer types passing 'char *' to parameter of type 'int *'
```
Você passou um ponteiro de um tipo para uma função que espera ponteiro de outro tipo. Em C, `int*` e `char*` **não são compatíveis** (diferente de C++ que tem conversões implícitas limitadas).
```c
// ❌ bad_pointer.c
void print_int(int *p) {
    printf("%d\\n", *p);
}
int main() {
    char c = 'A';
    print_int(&c);  // ❌ char* ≠ int*
    return 0;
}
```
```c
// ✅ bad_pointer_fixed.c
void print_int(int *p) {
    printf("%d\\n", *p);
}
int main() {
    int x = 65;
    print_int(&x);  // ✅ tipos compatíveis
    return 0;
}
```
- Use `-Werror=incompatible-pointer-types` (GCC 14+ torna isso erro)
- Prefira `void*` para APIs genéricas (ex: `malloc`, `qsort`)
- Use casts explícitos apenas quando tiver certeza do layout de memória
- Habilite `-Wall -Wextra` para pegar conversões suspeitas
- C99 §6.5.16.1 (Simple assignment — pointer constraints)
- GCC 14 porting guide: `-Wincompatible-pointer-types` virou erro
```
error: dereferencing pointer to incomplete type 'struct Foo'
    p->x = 10;
    ^~
```
Você tentou acessar um membro de uma `struct` cujo **layout completo** o compilador não conhece. Isso acontece quando você usa apenas uma **forward declaration** (`struct Foo;`) sem incluir o header que define os membros.
```c
// ❌ incomplete.c
struct Foo;  // forward declaration (só diz "existe")
void set_x(struct Foo *p) {
    p->x = 10;  // ❌ compilador não sabe que Foo tem membro 'x'
}
```
```c
// ✅ incomplete_fixed.c
void set_x(struct Foo *p) {
    p->x = 10;  // ✅ layout completo conhecido
}
```
- Sempre inclua o header que **define** a struct, não apenas forward declare
- Forward declarations servem apenas para **ponteiros opacos** (quando você não acessa membros)
- Padrão de biblioteca: header público com forward decl + header privado com definição
- Use `clangd` ou `ccls` para navegação de tipos em tempo real
- C99 §6.7.2.3 (Tags — incomplete types)
- Consult: `c/types/struct_basics`
```
warning: assignment makes integer from pointer without a cast [-Wint-conversion]
    int x = "hello";
        ^
```
Você atribuiu um ponteiro (ex: string literal, endereço de variável) a uma variável inteira sem cast explícito. Em C moderno, isso é quase sempre um bug.
```c
// ❌ int_from_ptr.c
int main() {
    int x = "hello";      // ❌ char* → int
    int y = &x;           // ❌ int* → int
    return 0;
}
```
```c
// ✅ int_from_ptr_fixed.c
int main() {
    const char *s = "hello";  // ✅ ponteiro para string
    int *p = NULL;            // ✅ ponteiro para int
    int x = 42;               // ✅ inteiro normal
    return 0;
}
```
- Use `-Werror=int-conversion` para transformar em erro
- Em C, **strings são `char*`**, nunca `int`
- Se precisa do endereço numérico, use `(uintptr_t)` de `<stdint.h>`
- Habilite `-Wall -Wextra` — esse warning é quase sempre bug real
- C99 §6.5.16.1 (Simple assignment constraints)
- `<stdint.h>`: `uintptr_t`, `intptr_t`
```
warning: passing argument 1 of 'printf' makes pointer from integer without a cast
    printf(42);
           ^~
```
Você passou um inteiro onde a função espera um ponteiro. O caso mais comum: usar `printf(x)` em vez de `printf("%d", x)`.
```c
// ❌ ptr_from_int.c
int main() {
    int x = 42;
    printf(x);       // ❌ printf espera const char*, não int
    strlen(100);     // ❌ strlen espera const char*
    return 0;
}
```
```c
// ✅ ptr_from_int_fixed.c
int main() {
    int x = 42;
    printf("%d", x);          // ✅ format string + argumento
    char buf[10];
    snprintf(buf, sizeof(buf), "%d", x);
    size_t len = strlen(buf); // ✅ ponteiro correto
    return 0;
}
```
- Use `-Wformat` (incluído em `-Wall`) para validar `printf`/`scanf`
- Nunca passe inteiros diretamente para funções que esperam `char*`
- Use `snprintf` em vez de `sprintf` para evitar buffer overflow
- Habilite `-Wformat-security` para pegar `printf(user_input)`
- C99 §7.19.6.1 (The fprintf function)
- `man 3 printf`, `man 3 strlen`
```
warning: control reaches end of non-void function [-Wreturn-type]
```
Uma função declarada com tipo de retorno (ex: `int foo()`) pode terminar sem executar um `return`. O valor retornado é **indefinido** — pode ser lixo da pilha.
```c
// ❌ no_return.c
int is_positive(int x) {
    if (x > 0) {
        return 1;
    }
    // ❌ e se x <= 0? nenhum return!
}
int main() {
    int r = is_positive(-5);  // valor indefinido!
    return 0;
}
```
```c
// ✅ no_return_fixed.c
int is_positive(int x) {
    if (x > 0) {
        return 1;
    }
    return 0;  // ✅ caminho explícito para todos os casos
}
```
- Use `-Werror=return-type` (GCC já inclui em `-Wall`)
- Sempre tenha um `return` no final da função, mesmo que seja `return 0;`
- Para funções `void`, não precisa de `return` (mas `return;` é válido)
- Use `[[noreturn]]` (C23) ou `__attribute__((noreturn))` para funções que nunca retornam (ex: `exit()`)
- C99 §6.9.1 (Function definitions)
- GCC: `-Wreturn-type`
```
warning: unused variable 'x' [-Wunused-variable]
    int x = 42;
        ^
```
Você declarou uma variável local mas nunca a usou. Não é erro de compilação, mas indica código morto ou esquecimento.
```c
// ❌ unused.c
int main() {
    int x = 42;      // warning: unused variable
    int y = x + 1;   // OK: y é usado
    return y;
}
```
```c
// ✅ unused_fixed.c
int main() {
    // Opção 1: remova a variável
    int y = 42 + 1;
    return y;
    // Opção 2: use a variável
    // int x = 42;
    // printf("%d", x);
    // return 0;
}
```
- Use `-Werror=unused-variable` para transformar em erro em CI
- Variáveis intencionalmente não usadas: `(void)x;` para silenciar
- Em loops: `for (int i = 0; i < n; i++)` — `i` é usado, OK
- Use `clang-tidy` com `readability-unused-alias-decls`
- GCC: `-Wunused-variable`, `-Wunused-but-set-variable`
- Clang: `-Wunused-variable`
```
warning: format '%d' expects argument of type 'int', but argument 2 has type 'long int' [-Wformat=]
    printf("%d", big_number);
            ~^   ~~~~~~~~~~
            %ld
```
O especificador de formato do `printf`/`scanf` não bate com o tipo real do argumento. Isso pode causar **leitura de lixo** ou **crash** em arquiteturas onde `int` e `long` têm tamanhos diferentes (ex: Windows 64-bit).
```c
// ❌ format_mismatch.c
int main() {
    long big = 1000000000L;
    printf("%d\\n", big);     // ❌ %d espera int, big é long
    size_t n = 100;
    printf("%d\\n", n);       // ❌ %d espera int, n é size_t (unsigned long)
    return 0;
}
```
```c
// ✅ format_mismatch_fixed.c
int main() {
    long big = 1000000000L;
    printf("%ld\\n", big);    // ✅ %ld para long
    size_t n = 100;
    printf("%zu\\n", n);      // ✅ %zu para size_t
    int64_t x = INT64_C(9999999999);
    printf("%" PRId64 "\\n", x);  // ✅ portátil para int64_t
    return 0;
}
```
| Tipo | Especificador |
|------|--------------|
| `int` | `%d` |
| `long` | `%ld` |
| `long long` | `%lld` |
| `unsigned int` | `%u` |
| `size_t` | `%zu` |
| `int64_t` | `%" PRId64 "` |
| `double` | `%f` ou `%g` |
| `char*` | `%s` |
- Use `-Wformat` (incluído em `-Wall`)
- Use `-Wformat=2` para checks mais rigorosos
- Para tipos de `<stdint.h>`, use macros de `<inttypes.h>` (`PRId64`, `PRIu32`, etc.)
- Em C++, prefira `std::cout` ou `fmt::format` (type-safe)
- C99 §7.19.6.1 (The fprintf function)
- `man 3 printf`
```
warning: comparison between pointer and integer
    if (ptr == 0) { ... }
              ^
```
Você comparou um ponteiro com um inteiro não-nulo. Comparar com `0` ou `NULL` é válido, mas comparar com outros inteiros (ex: `1`, `-1`) quase sempre é bug.
```c
// ❌ ptr_int_cmp.c
int main() {
    char *p = "hello";
    if (p == 1) {        // ❌ ponteiro vs inteiro não-nulo
        printf("impossível\\n");
    }
    return 0;
}
```
```c
// ✅ ptr_int_cmp_fixed.c
int main() {
    char *p = "hello";
    if (p == NULL) {     // ✅ ponteiro vs NULL (0)
        printf("nulo\\n");
    }
    if (p != NULL) {     // ✅ também válido
        printf("%s\\n", p);
    }
    return 0;
}
```
- Compare ponteiros apenas com `NULL` ou outros ponteiros
- Use `-Werror=pointer-integer-compare` em CI
- Em C23, `NULL` é `nullptr` (type-safe)
- Nunca use `if (p == 0)` — prefira `if (p == NULL)` ou `if (!p)`
- C99 §6.5.9 (Equality operators)
- C23: `nullptr` keyword
```
warning: array subscript 10 is above array bounds of 'int[10]' [-Warray-bounds]
    arr[10] = 42;
    ~~~~^~~~
```
Você acessou um array fora dos limites válidos. Arrays em C vão de `0` a `N-1`. Acessar índice `N` ou maior é **comportamento indefinido** — pode corromper memória, causar crash, ou "funcionar" silenciosamente.
```c
// ❌ out_of_bounds.c
int main() {
    int arr[10];
    for (int i = 0; i <= 10; i++) {  // ❌ i vai até 10, mas arr[10] não existe
        arr[i] = i;
    }
    return 0;
}
```
```c
// ✅ out_of_bounds_fixed.c
int main() {
    int arr[N];
    for (int i = 0; i < N; i++) {  // ✅ i vai de 0 a 9
        arr[i] = i;
    }
    return 0;
}
```
- Use `< N` em vez de `<= N` em loops sobre arrays
- Compile com `-fsanitize=address` (ASan) para detectar em runtime
- Use `sizeof(arr)/sizeof(arr[0])` para tamanho dinâmico
- Em C++, prefira `std::array` ou `std::vector` com `.at()` (lança exceção)
- Use `clang-tidy` com `cert-arr39-c` (array bounds)
- C99 §6.5.2.1 (Array subscripting)
- ASan: https://clang.llvm.org/docs/AddressSanitizer.html
```
*** stack smashing detected ***: terminated
Aborted (core dumped)
```
Um **buffer overflow** escreveu além dos limites de um array na pilha, corrompendo o **stack canary** (valor de proteção inserido pelo compilador). Quando a função retorna, o canary está diferente → aborta para evitar exploração.
```c
// ❌ stack_smash.c
void vulnerable(const char *input) {
    char buf[16];
    strcpy(buf, input);  // ❌ se input > 15 chars, overflow!
}
int main(int argc, char **argv) {
    vulnerable(argv[1]);  // passe string longa
    return 0;
}
```
```bash
$ gcc -fstack-protector-strong stack_smash.c -o ss
$ ./ss "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
*** stack smashing detected ***: terminated
```
```c
// ✅ stack_smash_fixed.c
void safe(const char *input) {
    char buf[16];
    strncpy(buf, input, sizeof(buf) - 1);  // ✅ limita cópia
    buf[sizeof(buf) - 1] = '\\0';           // ✅ null-termina
}
int main(int argc, char **argv) {
    if (argc > 1) safe(argv[1]);
    return 0;
}
```
- **Nunca** use `strcpy`, `sprintf`, `strcat` — use `strncpy`, `snprintf`, `strncat`
- Compile com `-fstack-protector-strong` (padrão no GCC moderno)
- Use `-fsanitize=address` em desenvolvimento
- Use `strlcpy` (BSD) ou `strcpy_s` (C11 Annex K) quando disponível
- Em C++, use `std::string` e `std::vector`
- GCC: `-fstack-protector`, `-fstack-protector-strong`, `-fstack-protector-all`
- OWASP: Buffer Overflow
- Consult: `c/sanitizer/asan`
```
/usr/lib/gcc/x86_64-linux-gnu/13/../../../x86_64-linux-gnu/Scrt1.o: in function `_start':
(.text+0x1b): undefined reference to `main'
collect2: error: ld returned 1 exit status
```
O linker não encontrou a função `main()`, que é o ponto de entrada padrão de programas C. Você provavelmente compilou apenas bibliotecas ou esqueceu o arquivo com `main()`.
```c
// utils.c (sem main!)
int add(int a, int b) { return a + b; }
```
```bash
$ gcc utils.c -o app
/usr/bin/ld: undefined reference to `main'
```
```c
// main.c
int add(int a, int b);  // ou 
int main() {
    return add(2, 3);
}
```
```bash
$ gcc main.c utils.c -o app   
```
- Sempre tenha UM arquivo com `int main()` no executável final
- Para bibliotecas: compile com `-c` (gera `.o`, não tenta linkar)
  ```bash
  gcc -c utils.c -o utils.o   
  gcc main.c utils.o -o app   
  ```
- Para shared libraries: use `-shared -fPIC`
- Verifique `nm app.o | grep ' T main'` para confirmar símbolo
- C99 §5.1.2.2.1 (Program startup — `main` function)
- `man gcc` (Link Options)
```
/usr/bin/ld: cannot find -lfoo: No such file or directory
collect2: error: ld returned 1 exit status
```
O linker não encontrou a biblioteca `libfoo.so` ou `libfoo.a` nos diretórios de busca padrão.
```bash
$ gcc main.c -lfoo -o app
/usr/bin/ld: cannot find -lfoo
```
```bash
sudo apt install libfoo-dev
gcc main.c -L/path/to/lib -lfoo -o app
gcc main.c /path/to/libfoo.so -o app
export LD_LIBRARY_PATH=/path/to/lib:$LD_LIBRARY_PATH
```
- Use `pkg-config --libs foo` para flags corretas
- Em CMake: `find_package(Foo REQUIRED)` + `target_link_libraries(app Foo::Foo)`
- Verifique `ldconfig -p | grep foo` para bibliotecas instaladas
- Para bibliotecas locais, use `-Wl,-rpath,/path/to/lib` (embed path no executável)
- `man ld` (Linker)
- `man pkg-config`
- CMake: `target_link_libraries`
```
/usr/bin/ld: main.o: relocation R_X86_64_32 against `.data' can not be used when making a PIE object; recompile with -fPIE
```
O código é muito grande ou usa muitos símbolos globais, e o modelo de relocação padrão (32-bit offsets) não comporta. Comum em kernels, drivers, ou programas com muitos dados globais.
```bash
gcc -fPIC -fPIE main.c -o main
gcc -mcmodel=large main.c -o main
gcc -fno-pie -no-pie main.c -o main
```
- Para bibliotecas compartilhadas: sempre `-fPIC`
- Para executáveis modernos: `-fPIE -pie` (padrão no GCC recente)
- Evite muitos símbolos globais — use `static` para escopo de arquivo
- Em projetos grandes, use CMake com `POSITION_INDEPENDENT_CODE ON`
- GCC: `-fPIC`, `-fPIE`, `-mcmodel=`
- `man gcc` (Code Gen Options)
```
duplicate symbol '_foo' in:
    main.o
    utils.o
ld: 1 duplicate symbol for architecture x86_64
```
O símbolo `foo` foi definido em mais de um arquivo objeto. Geralmente acontece quando você **define** (não apenas declara) uma variável ou função em um header incluído por múltiplos `.c`.
```c
// ❌ config.h
int global_config = 42;  // definição em header!
// main.c
// utils.c
```
```c
// ✅ config.h
extern int global_config;  // apenas declaração
// config.c
int global_config = 42;    // única definição
// main.c e utils.c
```
- Headers: apenas **declarações** (`extern`, protótipos), nunca definições
- Use **include guards** (`
- Variáveis globais: defina em UM `.c`, declare `extern` no header
- Funções pequenas em headers: use `static inline`
- C23: `constexpr` para constantes em headers
- C99 §6.9 (External definitions)
- One Definition Rule (ODR)
```
error: foo causes a section type conflict with bar
```
Dois símbolos com **atributos de seção** incompatíveis foram colocados na mesma seção. Comum com `__attribute__((section("...")))` ou `
```c
// ❌ section_conflict.c
__attribute__((section(".data"))) int x = 1;
__attribute__((section(".data"))) const int y = 2;  // const vai para .rodata!
```
```c
// ✅ section_conflict_fixed.c
__attribute__((section(".my_data"))) int x = 1;
__attribute__((section(".my_rodata"))) const int y = 2;
```
- Não misture dados mutáveis e `const` na mesma seção customizada
- Use seções separadas para `.data`, `.rodata`, `.bss`
- Em embedded: consulte o linker script do seu target
- Evite `__attribute__((section))` a menos que necessário (ex: drivers, kernels)
- GCC: `__attribute__((section("name")))`
- Linker scripts: `man ld`
```
Segmentation fault (core dumped)
```
O programa acessou memória que não lhe pertence. Causas comuns:
1. **Dereferenciar ponteiro nulo:** `int *p = NULL; *p = 42;`
2. **Acessar array fora dos limites:** `int arr[10]; arr[10] = 42;`
3. **Use-after-free:** `free(p); *p = 42;`
4. **Stack overflow:** recursão infinita
5. **Double free:** `free(p); free(p);`
```c
// ❌ segfault.c
int main() {
    int *p = NULL;
    *p = 42;  // ❌ dereferência de NULL
    return 0;
}
```
```bash
gcc -g -fsanitize=address segfault.c -o segfault
./segfault
```
ASan vai mostrar exatamente onde ocorreu o acesso inválido:
```
ERROR: AddressSanitizer: SEGV on unknown address 0x000000000000
```
```bash
gcc -g segfault.c -o segfault
gdb ./segfault
(gdb) run
Program received signal SIGSEGV, Segmentation fault.
(gdb) backtrace
(gdb) print p
$1 = (int *) 0x0
```
```bash
valgrind --leak-check=full ./segfault
```
```c
// ✅ segfault_fixed.c
int main() {
    int *p = malloc(sizeof(int));
    if (p == NULL) {
        fprintf(stderr, "malloc failed\\n");
        return 1;
    }
    *p = 42;  // ✅ p é válido
    printf("%d\\n", *p);
    free(p);
    return 0;
}
```
- Sempre verifique retorno de `malloc`/`calloc`
- Compile com `-fsanitize=address` em desenvolvimento
- Use `-g` para debug symbols
- Inicialize ponteiros com `NULL`
- Após `free(p)`, faça `p = NULL;`
- Use `clang-tidy` com `null-dereference` checks
- ASan: https://clang.llvm.org/docs/AddressSanitizer.html
- GDB: `man gdb`
- Valgrind: https://valgrind.org/docs/manual/quick-start.html
```
Bus error (core dumped)
```
Acesso a memória com **alinhamento inválido** ou mmap de arquivo maior que o disco. Menos comum que segfault, mas indica problemas específicos:
1. **Acesso desalinhado:** `int *p = (int*)(char_ptr + 1); *p = 42;` (em arquiteturas que exigem alinhamento, ex: ARM, SPARC)
2. **mmap de arquivo truncado:** mapeou região além do tamanho real do arquivo
3. **Acesso a memória não-mapeada:** similar a segfault, mas em regiões específicas
```c
// ❌ bus_error.c (em ARM/SPARC)
int main() {
    char buf[10];
    int *p = (int*)(buf + 1);  // desalinhado!
    *p = 42;                   // Bus error em arquiteturas strict
    return 0;
}
```
```c
// ✅ bus_error_fixed.c
int main() {
    char buf[10];
    int value = 42;
    memcpy(buf + 1, &value, sizeof(int));  // ✅ copia byte-a-byte
    return 0;
}
```
- Use `memcpy` para copiar dados entre buffers desalinhados
- Em ARM: compile com `-munaligned-access` (permite acessos desalinhados, mas lentos)
- Para mmap: verifique tamanho do arquivo antes de mapear
- Use `-fsanitize=address` para detectar acessos inválidos
- POSIX: `SIGBUS` signal
- ARM: Alignment faults
```
free(): double free detected in tcache 2
Aborted (core dumped)
```
Você chamou `free()` duas vezes no mesmo ponteiro. O segundo `free` corrompe o heap porque o bloco já foi devolvido ao allocator.
```c
// ❌ double_free.c
int main() {
    int *p = malloc(sizeof(int));
    *p = 42;
    free(p);
    free(p);  // ❌ segunda vez!
    return 0;
}
```
```c
// ✅ double_free_fixed.c
int main() {
    int *p = malloc(sizeof(int));
    *p = 42;
    free(p);
    p = NULL;  // ✅ evita double free acidental
    // free(p);  // free(NULL) é seguro (no-op)
    return 0;
}
```
```bash
gcc -fsanitize=address double_free.c -o df
./df
```
ASan reporta:
```
ERROR: AddressSanitizer: attempting double-free on 0x602000000010
```
- Após `free(p)`, sempre faça `p = NULL;`
- Use `-fsanitize=address` em desenvolvimento
- Em C++, prefira smart pointers (`std::unique_ptr`, `std::shared_ptr`)
- Use Valgrind: `valgrind --tool=memcheck ./app`
- Regra: **quem aloca, quem libera** — documente ownership
- ASan: https://clang.llvm.org/docs/AddressSanitizer.html
- Valgrind: https://valgrind.org/docs/manual/mc-manual.html
```
==12345==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x602000000010
```
Você escreveu ou leu além dos limites de um buffer alocado no heap (`malloc`/`calloc`/`realloc`). Diferente de stack overflow, este é no heap.
```c
// ❌ heap_overflow.c
int main() {
    char *buf = malloc(10);
    strcpy(buf, "string muito longa que estoura o buffer");  // ❌ overflow!
    free(buf);
    return 0;
}
```
```bash
gcc -fsanitize=address -g heap_overflow.c -o ho
./ho
```
Saída do ASan:
```
ERROR: AddressSanitizer: heap-buffer-overflow on address 0x602000000010
READ of size 37 at 0x602000000010 thread T0
```
```c
// ✅ heap_overflow_fixed.c
int main() {
    const char *src = "string muito longa";
    size_t len = strlen(src) + 1;
    char *buf = malloc(len);  // ✅ aloca tamanho correto
    if (buf) {
        strncpy(buf, src, len);
        buf[len - 1] = '\\0';
        printf("%s\\n", buf);
        free(buf);
    }
    return 0;
}
```
- Sempre aloque `strlen(s) + 1` para strings (inclui `\\0`)
- Use `strncpy` ou `strlcpy` em vez de `strcpy`
- Compile com `-fsanitize=address` em desenvolvimento
- Em C++, use `std::string` e `std::vector`
- Use `clang-tidy` com `cert-str34-c` (string null termination)
- ASan: https://clang.llvm.org/docs/AddressSanitizer.html
- `man 3 strncpy`, `man 3 strlcpy`
```
==12345==ERROR: AddressSanitizer: heap-use-after-free on address 0x602000000010
```
Você acessou (leu ou escreveu) memória após ter chamado `free()` nela. O ponteiro agora é **dangling** — aponta para memória que pode ter sido reutilizada.
```c
// ❌ use_after_free.c
int main() {
    int *p = malloc(sizeof(int));
    *p = 42;
    free(p);
    printf("%d\\n", *p);  // ❌ use-after-free!
    return 0;
}
```
```bash
gcc -fsanitize=address -g use_after_free.c -o uaf
./uaf
```
Saída do ASan:
```
ERROR: AddressSanitizer: heap-use-after-free on address 0x602000000010
READ of size 4 at 0x602000000010 thread T0
```
```c
// ✅ use_after_free_fixed.c
int main() {
    int *p = malloc(sizeof(int));
    *p = 42;
    printf("%d\\n", *p);  // ✅ usa ANTES de liberar
    free(p);
    p = NULL;  // ✅ evita uso acidental depois
    return 0;
}
```
- **Ordem correta:** use → libere → NULL
- Após `free(p)`, sempre `p = NULL;`
- Use `-fsanitize=address` em desenvolvimento
- Em C++, use `std::unique_ptr` (libera automaticamente)
- Regra de ownership: documente quem é dono do ponteiro
- Use `clang-tidy` com `cert-env33-c` (dangling pointers)
- ASan: https://clang.llvm.org/docs/AddressSanitizer.html
- CWE-416: Use After Free (https://cwe.mitre.org/data/definitions/416.html)
```
Traceback (most recent call last):
  File "app.py", line 1, in <module>
    import requests
ModuleNotFoundError: No module named 'requests'
```
O módulo `X` não está instalado no ambiente Python atual, ou o `sys.path` não inclui o diretório onde ele está.
```python
import requests  
response = requests.get("https://example.com")
```
```bash
pip install requests
source venv/bin/activate  
venv\\Scripts\\activate   
pip install requests
which python   
where python   
python -m pip install requests
```
```python
import requests  
response = requests.get("https://example.com")
print(response.status_code)
```
- Use `requirements.txt` ou `pyproject.toml` para dependências
- Sempre use virtual environments (`venv`, `conda`, `poetry`)
- Verifique `pip list` para ver pacotes instalados
- Em scripts: `python -m pip install -r requirements.txt`
- Confirme que está usando o Python do venv: `which python` deve mostrar `.../venv/bin/python`
```bash
python -c "import sys; print(sys.executable)"  
python -m pip list  
python -c "import requests"  
```
- PEP 394 (The `python` Command on Unix-Like Systems)
- `pip install` documentation
- Consult: `python/basic/30_days/day_23_virtual_environment`
```
  File "app.py", line 5
    print(x)
    ^
IndentationError: unexpected indent
```
Python usa indentação para definir blocos (em vez de `{}`). Misturar tabs e espaços, ou indentar onde não deve, causa este erro.
```python
def hello():
    print("hello")
      print("world")  
```
Ou misturar tabs e espaços:
```python
def hello():
\\tprint("hello")    
    print("world")   
```
```python
def hello():
    print("hello")
    print("world")  
```
- Use **4 espaços** (padrão PEP 8), nunca tabs
- Configure seu editor para inserir espaços ao pressionar Tab
- No VS Code: `"editor.insertSpaces": true`, `"editor.tabSize": 4`
- No Vim: `set expandtab tabstop=4 shiftwidth=4`
- Use `python -m py_compile app.py` para verificar sintaxe antes de rodar
- Use `black` ou `ruff format` para formatar automaticamente
```bash
python -m py_compile app.py
pip install black
black app.py
pip install ruff
ruff check app.py
```
- PEP 8 (Style Guide — Indentation)
- Python docs: Indentation
```
Traceback (most recent call last):
  File "app.py", line 3, in <module>
    print(result[0])
TypeError: 'NoneType' object is not subscriptable
```
Você tentou usar `[]` (subscript) em uma variável que é `None`. Geralmente acontece quando uma função não retorna nada (retorna `None` implicitamente) e você tenta indexar o resultado.
```python
def get_items():
    items = [1, 2, 3]
result = get_items()
print(result[0])  
```
```python
def get_items():
    items = [1, 2, 3]
    return items  
result = get_items()
if result is not None:  
    print(result[0])
else: print("Nenhum item encontrado")
```
```python
arr = [3, 1, 2]
sorted_arr = arr.sort()  
d = {"a": 1}
print(d["b"][0])  
import re
m = re.match(r"\\d+", "abc")
print(m.group(0))  
```
- Sempre verifique `if result is not None:` antes de subscript
- Use `result or default` para valores fallback
- Funções devem sempre ter `return` explícito
- Use type hints: `def get_items() -> list[int]:`
- Use `mypy` para detectar `None` em tempo de tipo
- Python docs: None
- PEP 484 (Type Hints)
```
Traceback (most recent call last):
  File "app.py", line 2, in <module>
    with open("data.txt") as f:
FileNotFoundError: [Errno 2] No such file or directory: 'data.txt'
```
O arquivo não existe no caminho especificado, ou o caminho está relativo ao diretório errado (o CWD do processo, não do script).
```python
with open("data.txt") as f:  
    content = f.read()
```
```python
from pathlib import Path
path = Path("data.txt")
if path.exists(): content = path.read_text()
else: print(f"Arquivo não encontrado: {path.absolute()}")
script_dir = Path(__file__).parent
data_path = script_dir / "data.txt"
content = data_path.read_text()
path = Path("data.txt")
path.touch(exist_ok=True)  
```
```python
import os
print("CWD:", os.getcwd())  
print("Existe?", os.path.exists("data.txt"))
print("Lista:", os.listdir("."))  
```
- Use `Path(__file__).parent / "data.txt"` para caminhos relativos ao script
- Sempre verifique `path.exists()` antes de abrir
- Use `try/except FileNotFoundError` para tratamento gracioso
- Em projetos: use `pyproject.toml` com `package-data` para incluir arquivos
- Documente onde os arquivos de entrada devem estar
- Python docs: `pathlib.Path`
- Python docs: `os.path`
```
  File "app.py", line 5
    if x = 10: ^
SyntaxError: invalid syntax
```
O código viola a gramática do Python. O `^` aponta para onde o parser **parou**, mas o erro real pode estar na linha anterior (ex: parêntese não fechado).
```python
if x = 10:
if x == 10:
```
```python
print("hello"
print("hello")
```
```python
items = [1 2 3]
items = [1, 2, 3]
```
```python
class = "Python"  
class_name = "Python"
```
```python
def hello():
print("hello")  
def hello(): print("hello")
```
- Use um editor com **syntax highlighting** (erros ficam visíveis)
- Use `python -m py_compile app.py` para verificar antes de rodar
- Use `ruff check` ou `flake8` para linting
- Python 3.10+ tem mensagens de erro muito melhores — atualize!
- Palavras reservadas: `import keyword; print(keyword.kwlist)`
```bash
python -m py_compile app.py
pip install ruff
ruff check app.py
pip install black
black app.py
```
- Python docs: Lexical analysis
- PEP 8 (Style Guide)
- `keyword.kwlist`
"""
    },
]
class BucketAClassicErrorsConverter(BaseCanonicalConverter):
    category = "bucket_a_classic_errors"
    canonical_filename = "bucket_a_classic_errors.jsonl"
    def __init__(self):
        self.output_dir = Path.home() / ".doxoade" / "consult" / "canonical"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.output_path = self.output_dir / self.canonical_filename
    def _extract_keywords(self, title: str, content: str) -> str:
        import re
        text = (title + " " + content[:500]).lower()
        stopwords = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at", "to",
            "for", "of", "with", "by", "from", "is", "are", "was", "were",
            "be", "been", "being", "have", "has", "had", "do", "does", "did",
            "will", "would", "could", "should", "may", "might", "must",
            "can", "this", "that", "these", "those", "it", "its", "error",
            "erro", "warning", "aviso", "sintoma", "causa", "correção",
        }
        words = re.findall(r"\b[a-z_][a-z0-9_]{2,}\b", text)
        keywords = [w for w in words if w not in stopwords]
        seen = set()
        unique = []
        for kw in keywords:
            if kw not in seen:
                seen.add(kw)
                unique.append(kw)
        return " ".join(unique[:15])
    def convert(self, force: bool = False) -> Path:
        if self.output_path.exists() and not force:
            print(f"📦 {self.canonical_filename} já existe, pulando geração.")
            return self.output_path
        print(f"\n[*] 📝 Gerando {len(CLASSIC_ERRORS)} erros clássicos pedagógicos...")
        import json
        records = []
        for err in CLASSIC_ERRORS:
            record = {
                "uid": err["path"],
                "path": err["path"],
                "category": err["category"],
                "title": err["title"],
                "keywords": self._extract_keywords(err["title"], err["content"]),
                "content": err["content"].strip(),
            }
            records.append(record)
            print(f"  ✔ [OK] {err['title'][:60]}... ({len(err['content'])} bytes)")
        with open(self.output_path, "w", encoding="utf-8") as f:
            for record in records: f.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"\n[*] Total: {len(records)} erros clássicos gerados.")
        print(f"[*] Arquivo salvo: {self.output_path}")
        return self.output_path
    def _extract_keywords(self, title: str, content: str) -> str:
        import re
        text = (title + " " + content[:500]).lower()
        stopwords = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at", "to",
            "for", "of", "with", "by", "from", "is", "are", "was", "were",
            "be", "been", "being", "have", "has", "had", "do", "does", "did",
            "will", "would", "could", "should", "may", "might", "must",
            "can", "this", "that", "these", "those", "it", "its", "error",
            "erro", "warning", "aviso", "sintoma", "causa", "correção",
        }
        words = re.findall(r"\b[a-z_][a-z0-9_]{2,}\b", text)
        keywords = [w for w in words if w not in stopwords]
        seen = set()
        unique = []
        for kw in keywords:
            if kw not in seen:
                seen.add(kw)
                unique.append(kw)
        return " ".join(unique[:15])
    def _find_related(self, path: str, tags: list) -> list:
        related = []
        for err in CLASSIC_ERRORS:
            if err["path"] == path: continue
            shared = set(err.get("tags", [])) & set(tags)
            if len(shared) >= 2: related.append(err["path"])
        return related[:5]
def run_converter(): BucketAClassicErrorsConverter().convert()
if __name__ == "__main__": run_converter()
````

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/byte_of_python_converter.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** run_converter, _clean_markdown, _download_chapter, convert, _resolve_include

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import sys
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
class ByteOfPythonConverter(BaseCanonicalConverter):
    category = "python_basic_byteofpython"
    canonical_filename = "byte_of_python.jsonl"
    default_source_url = "https://raw.githubusercontent.com/swaroopch/byte-of-python/master"
    CHAPTERS = [
        ("about_python.md", "Sobre o Python e Recursos"),
        ("installation.md", "Instalação e Setup"),
        ("first_steps.md", "Primeiros Passos no Prompt e Arquivos"),
        ("basics.md", "Conceitos Básicos, Literais e Variáveis"),
        ("op_exp.md", "Operadores e Expressões"),
        ("control_flow.md", "Controle de Fluxo (if, for, while)"),
        ("functions.md", "Funções, Parâmetros e Escopos"),
        ("modules.md", "Módulos, Pacotes e Bytecode"),
        ("data_structures.md", "Estruturas de Dados (Listas, Tuplas, Dicionários, Sets)"),
        ("problem_solving.md", "Resolução de Problemas Práticos (Script de Backup)"),
        ("oop.md", "Programação Orientada a Objetos (Classes, self e herança)"),
        ("io.md", "Entrada e Saída, Arquivos e Pickle"),
        ("exceptions.md", "Tratamento de Exceções (try/except/finally)"),
        ("stdlib.md", "Biblioteca Padrão Essencial (sys, os, logging)"),
        ("more.md", "Tópicos Avançados (lambda, list comprehension, assert, repr)"),
        ("what_next.md", "Próximos Passos e Recursos Recomendados"),
    ]
    def _clean_markdown(self, raw_text: str, title: str) -> str:
        text = re.sub(r'\[(?:Previous|Next|Table of Contents)\]\(.*?\)', '', raw_text, flags=re.IGNORECASE)
        text = re.sub(r'^\s*\|\s*$', '', text, flags=re.MULTILINE)
        def _resolve_include(m):
            prog_rel = m.group(1).lstrip('./')
            prog_url = f"{self.default_source_url}/{prog_rel}"
            try:
                req = urllib.request.Request(prog_url, headers={'User-Agent': 'Doxoade-Ingestor/1.0'})
                with urllib.request.urlopen(req, timeout=8) as r:
                    code_bytes = r.read().decode('utf-8', errors='replace')
                    lang = "python" if prog_rel.endswith('.py') else ""
                    return f"\n```{lang}\n{code_bytes.strip()}\n```\n"
            except Exception: return f"\n```python\n
        text = re.sub(r'<pre><code[^>]*>\{%\s*include\s*["\'](.*?)["\']\s*%\}</code></pre>', _resolve_include, text)
        text = re.sub(r'\n{3,}', '\n\n', text).strip()
        header = f"
        return header + text
    def _download_chapter(self, item: Tuple[str, str]) -> Tuple[str, str, Optional[str]]:
        filename, title = item
        url = f"{self.default_source_url}/{filename}"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Doxoade-Ingestor/1.0 (ByteOfPython)'})
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status == 200:
                    raw_text = resp.read().decode('utf-8', errors='replace')
                    if len(raw_text) > 100: return filename, title, raw_text
        except Exception: pass
        return filename, title, None
    def convert(self, source_url: Optional[str] = None) -> Path:
        print(f"\n[*] 📥 Baixando capítulos de A Byte of Python ({len(self.CHAPTERS)} capítulos)...")
        records: List[Dict[str, Any]] = []
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(self._download_chapter, item) for item in self.CHAPTERS]
            for future in as_completed(futures):
                filename, title, raw_text = future.result()
                if raw_text:
                    slug = self.slugify(Path(filename).stem)
                    uid = f"python/basic/byte_of_python/{slug}"
                    clean_content = self._clean_markdown(raw_text, title)
                    keywords = self.extract_keywords(title, clean_content, max_words=45)
                    records.append({
                        "uid": uid,
                        "path": uid,
                        "category": self.category,
                        "title": f"A Byte of Python — {title}",
                        "keywords": keywords,
                        "content": clean_content,
                        "_order": [f[0] for f in self.CHAPTERS].index(filename)
                    })
                    print(f"  ✔ [OK] {title[:35]}... ({len(clean_content)} bytes)")
                else: print(f"  ✖ [FALHA] Não foi possível baixar: {filename}")
        records.sort(key=lambda r: r["_order"])
        for r in records: del r["_order"]
        print(f"\n[*] Concluído download de {len(records)}/{len(self.CHAPTERS)} capítulos integrais.")
        return self.save_canonical(records)
def run_converter():
    converter = ByteOfPythonConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
````

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/clang_diag_converter.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** run_converter, _slugify_flag, _is_c_relevant, convert, _replace_pre
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re, sys, urllib.request
from pathlib import Path
from typing import List, Dict, Any, Optional
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class ClangDiagConverter(BaseCanonicalConverter):
    category = "c_clang_diag"
    canonical_filename = "clang_diagnostics.jsonl"
    default_source_url = "https://clang.llvm.org/docs/DiagnosticsReference.html"
    MAX_CHUNKS = 1200
    def _slugify_flag(self, flag: str) -> str: return flag.lstrip("-").replace("-", "_")
    def _is_c_relevant(self, text: str) -> bool:
        low = text.lower()
        if re.search(r"\bonly\s+(in\s+)?c\+\+", low): return False
        if re.search(r"\bc\+\+[\s\-]+only", low): return False
        return True
    def convert(self, source_url: Optional[str] = None) -> Path:
        import html as html_lib
        url = source_url or self.default_source_url
        print(f"\n[*] 📥 Baixando Clang DiagnosticsReference (HTML)...")
        req = urllib.request.Request(
            url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (ClangDiag)"}
        )
        with urllib.request.urlopen(req, timeout=180) as resp: raw_html = resp.read().decode("utf-8", errors="replace")
        print(f"[*] HTML recebido ({len(raw_html)/1024:.1f} KB).")
        matches = list(re.finditer(r"<h3[^>]*>(.*?)</h3>", raw_html, re.DOTALL))
        print(f"[*] {len(matches)} flags <h3> detectadas")
        records: List[Dict[str, Any]] = []
        CHUNK_SIZE = 8  
        for i in range(0, len(matches), CHUNK_SIZE):
            chunk_matches = matches[i:i+CHUNK_SIZE]
            chunk_content = []
            chunk_path_slug = []
            for j, m in enumerate(chunk_matches):
                flag_title = re.sub(r"<[^>]+>", "", m.group(1)).strip()
                flag_title = html_lib.unescape(flag_title)
                start_pos = m.end()
                end_pos = matches[i + j + 1].start() if (i + j + 1 < len(matches)) else len(raw_html)
                body_html = raw_html[start_pos:end_pos]
                def _replace_pre(match):
                    code = re.sub(r'<[^>]+>', '', match.group(1))
                    return f"\n```c\n{html_lib.unescape(code).strip()}\n```\n"
                body_html = re.sub(r"<pre[^>]*>(.*?)</pre>", _replace_pre, body_html, flags=re.DOTALL)
                clean_text = re.sub(r'<[^>]+>', ' ', body_html)
                clean_text = html_lib.unescape(clean_text)
                clean_text = re.sub(r'[ \t]+', ' ', clean_text)
                clean_text = re.sub(r'\n{3,}', '\n\n', clean_text).strip()
                if len(clean_text) > 20:
                    chunk_content.append(f"
                    chunk_path_slug.append(flag_title.lstrip("-").replace("-", "_"))
            if not chunk_content: continue
            full_md = "\n\n".join(chunk_content)
            first_flag = re.sub(r"<[^>]+>", "", chunk_matches[0].group(1)).strip()
            last_flag = re.sub(r"<[^>]+>", "", chunk_matches[-1].group(1)).strip()
            title = f"Clang Diagnósticos: {first_flag} até {last_flag}"
            slug = f"lote_{i//CHUNK_SIZE + 1}"
            uid = f"c/clang/diag/{slug}"
            content = f"
            records.append({
                "uid": uid,
                "path": uid,
                "category": self.category,
                "title": title,
                "keywords": self.extract_keywords(" ".join(chunk_path_slug), content, max_words=40),
                "content": content,
            })
        print(f"\n[*] Total: {len(records)} lotes de diagnóstico Clang.")
        return self.save_canonical(records)
def run_converter():
    converter = ClangDiagConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
````

### ⚡ [Zeus] `doxoade/commands/consult_systems/converters/click_rich_pytest_converter.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** run_converter, _download_page, convert, _clean_navigation_boilerplate

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class ClickRichPytestConverter(BaseCanonicalConverter):
    category = "python_automation"
    canonical_filename = "click_rich_pytest.jsonl"
    LIBRARIES = {
        "click": {
            "base": "https://click.palletsprojects.com/en/stable/",
            "title": "Click (CLI framework)",
            "pages": [
                ("", "Quickstart"),
                ("why/", "Why Click?"),
                ("commands/", "Commands and Groups"),
                ("options/", "Options"),
                ("arguments/", "Arguments"),
                ("parameters/", "Parameters"),
                ("prompts/", "Prompts"),
                ("utils/", "Utilities"),
                ("testing/", "Testing Click Applications"),
                ("shell-completion/", "Shell Completion"),
                ("exceptions/", "Exceptions"),
                ("advanced/", "Advanced Patterns"),
                ("wincmd/", "Windows Support"),
                ("unicode-support/", "Unicode Support"),
            ],
        },
        "rich": {
            "base": "https://rich.readthedocs.io/en/stable/",
            "title": "Rich (terminal formatting)",
            "pages": [
                ("", "Introduction"),
                ("console.html", "Console API"),
                ("text.html", "Text and Style"),
                ("markup.html", "Console Markup"),
                ("pretty.html", "Pretty Printing"),
                ("logging.html", "Logging Handler"),
                ("progress.html", "Progress Display"),
                ("tables.html", "Tables"),
                ("live.html", "Live Display"),
                ("layout.html", "Layout"),
                ("panel.html", "Panels"),
                ("syntax.html", "Syntax Highlighting"),
                ("protocol.html", "Protocols (rich.console)"),
                ("traceback.html", "Tracebacks"),
            ],
        },
        "pytest": {
            "base": "https://docs.pytest.org/en/stable/",
            "title": "pytest (testing)",
            "pages": [
                ("getting-started.html", "Get Started"),
                ("how-to/assert.html", "Assertions (assert)"),
                ("how-to/fixtures.html", "Fixtures"),
                ("how-to/parametrize.html", "Parametrization"),
                ("how-to/mark.html", "Markers"),
                ("how-to/skipping.html", "Skipping Tests"),
                ("how-to/tmp_path.html", "Temporary Paths (tmp_path)"),
                ("how-to/capture-stdout-stderr.html", "Capture stdout/stderr"),
                ("how-to/monkeypatch.html", "monkeypatch"),
                ("how-to/doctest.html", "Doctest Integration"),
                ("how-to/unittest.html", "unittest Compatibility"),
                ("reference.html", "API Reference"),
                ("fixture.html", "Fixture Reference"),
            ],
        },
    }
    def _download_page(self, lib: str, item: Tuple[str, str]) -> Tuple[str, str, str, Optional[str]]:
        slug, title = item
        base = self.LIBRARIES[lib]["base"]
        url = base + slug
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (AutomationDocs)"}
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                if resp.status == 200:
                    html = resp.read().decode("utf-8", errors="replace")
                    if len(html) > 1000: return lib, slug or "index", title, html
        except Exception: pass
        return lib, slug or "index", title, None
    def convert(self, source_url: Optional[str] = None) -> Path:
        indexer = DocIndexer()
        records: List[Dict[str, Any]] = []
        total_pages = sum(len(v["pages"]) for v in self.LIBRARIES.values())
        print(f"\n[*] 📥 Baixando {total_pages} páginas de Click + Rich + Pytest...")
        tasks: List[Tuple[str, Tuple[str, str]]] = []
        for lib, cfg in self.LIBRARIES.items():
            for page in cfg["pages"]: tasks.append((lib, page))
        with ThreadPoolExecutor(max_workers=6) as executor:
            futures = [executor.submit(self._download_page, lib, page) for lib, page in tasks]
            for fut in as_completed(futures):
                lib, slug, title, raw_html = fut.result()
                if not raw_html:
                    print(f"  ✖ [FALHA] {lib}/{slug}")
                    continue
                try:
                    md = indexer.html_to_markdown(
                        raw_html, title_fallback=f"{lib}: {title}"
                    )
                    if lib in ("pytest", "click", "rich"): md = self._clean_navigation_boilerplate(md)
                except Exception as e:
                    print(f"  ✖ [FALHA] Parser HTML ({lib}/{slug}): {e}")
                    continue
                lib_title = self.LIBRARIES[lib]["title"]
                slug_clean = slug.rstrip("/").replace("/", "_").replace(".html", "") or "index"
                uid = f"python/automation/{lib}/{slug_clean}"
                header = (
                    f"
                    f"> Fonte: {self.LIBRARIES[lib]['base']}{slug}\n\n"
                )
                content = header + md.strip()
                records.append({
                    "uid": uid,
                    "path": uid,
                    "category": self.category,
                    "title": f"{lib_title}: {title}",
                    "keywords": self.extract_keywords(f"{lib} {title}", content, max_words=40),
                    "content": content,
                })
                print(f"  ✔ [OK] {lib}/{slug_clean[:25]}: {len(content)} bytes")
        print(f"\n[*] Concluído download de {len(records)}/{total_pages} páginas.")
        return self.save_canonical(records)
    def _clean_navigation_boilerplate(self, md: str) -> str:
        md = re.sub(
            r"(?is)\bMenu\b.*?Back to top\s*\n",
            "",
            md,
        )
        md = re.sub(
            r"(?is)About the project\s*\n.*?(?:Back to top|Copyright ©)",
            "",
            md,
        )
        md = re.sub(
            r"(?is)\n(?:On this page|Copyright ©|Made with)[^\n]*\n.*$",
            "",
            md,
        )
        md = re.sub(r"^\s*\*\s*$", "", md, flags=re.MULTILINE)
        md = re.sub(r"\n{3,}", "\n\n", md).strip()
        return md
def run_converter():
    converter = ClickRichPytestConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/cosmic_python_converter.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** run_converter, _detect_root_prefix, _clean_markdown, convert
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import io, re, sys, urllib.request, zipfile
from pathlib import Path
from typing import List, Dict, Any, Optional
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
class CosmicPythonConverter(BaseCanonicalConverter):
    category = "python_architecture"
    canonical_filename = "cosmic_python.jsonl"
    default_source_url = (
        "https://github.com/cosmicpython/book/archive/refs/heads/master.zip"
    )
    CHAPTERS = [
        ("chapter_01_domain_model",  "Chapter 1: Domain Modeling"),
        ("chapter_02_repository",    "Chapter 2: Repository Pattern"),
        ("chapter_03_abstractions",  "Chapter 3: Abstractions (Coupling and Abstractions)"),
        ("chapter_04_service_layer", "Chapter 4: Service Layer"),
        ("chapter_05_tdd",           "Chapter 5: TDD in High Gear and Low Gear"),
        ("chapter_06_uow",           "Chapter 6: Unit of Work Pattern"),
        ("chapter_07_aggregate",     "Chapter 7: Aggregates and Consistency Boundaries"),
        ("chapter_08_events",        "Chapter 8: Events and the Message Bus"),
        ("chapter_09_cqrs",          "Chapter 9: Going to Town on the Message Bus (CQRS)"),
        ("chapter_10_commands",      "Chapter 10: Commands and Command Handler"),
        ("chapter_11_eventsourcing", "Chapter 11: Event-Driven Architecture (Eventsourcing)"),
        ("chapter_12_cqrs",          "Chapter 12: CQRS"),
        ("chapter_13_dependency",    "Chapter 13: Dependency Injection (and Bootstrapping)"),
        ("epilogue",                 "Epilogue: Footguns"),
        ("appendix_dip",             "Appendix: Dependency Inversion Principle"),
    ]
    def _detect_root_prefix(self, names: List[str]) -> str:
        for n in names:
            parts = n.split("/", 1)
            if len(parts) == 2 and parts[1]: return parts[0] + "/"
        return ""
    def _clean_markdown(self, raw: str, title: str) -> str:
        text = raw
        text = re.sub(r'\{%\s*include\s+[^%]+\s*%\}', '', text)
        text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
        text = re.sub(r'\n{3,}', '\n\n', text).strip()
        header = f"
        return header + text
    def convert(self, source_url: Optional[str] = None) -> Path:
        url = source_url or self.default_source_url
        print(f"\n[*] 📥 Baixando Cosmic Python...")
        print(f"    {url}")
        req = urllib.request.Request(
            url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (CosmicPython)"}
        )
        with urllib.request.urlopen(req, timeout=120) as resp: zip_bytes = resp.read()
        print(f"[*] ZIP recebido ({len(zip_bytes) / (1024*1024):.2f} MB).")
        records: List[Dict[str, Any]] = []
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            all_names = zf.namelist()
            root = self._detect_root_prefix(all_names)
            print(f"[*] Prefixo raiz: {root!r}")
            for member in all_names:
                if not member.endswith(".md"): continue
                rel = member[len(root):] if member.startswith(root) else member
                if not rel.startswith("chapters/"): continue
                stem = Path(rel).stem
                title = None
                order = 999
                for idx, (slug, t) in enumerate(self.CHAPTERS):
                    if stem.startswith(slug) or slug.startswith(stem):
                        title = t
                        order = idx
                        break
                if not title: continue
                try: raw = zf.read(member).decode("utf-8", errors="replace")
                except Exception: continue
                if len(raw) < 500: continue
                clean = self._clean_markdown(raw, title)
                uid = f"python/architecture/cosmic/{stem}"
                records.append({
                    "uid": uid,
                    "path": uid,
                    "category": self.category,
                    "title": f"Cosmic Python — {title}",
                    "keywords": self.extract_keywords(title, clean, max_words=50),
                    "content": clean,
                    "_order": order,
                })
                print(f"  ✔ [OK] {title[:45]}... ({len(clean)} bytes)")
        records.sort(key=lambda r: r["_order"])
        for r in records: del r["_order"]
        print(f"\n[*] Concluído download de {len(records)} capítulos.")
        return self.save_canonical(records)
def run_converter():
    converter = CosmicPythonConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/cpython_whatsnew_converter.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** run_converter, _download_html, convert, _fetch

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class CpythonWhatsnewConverter(BaseCanonicalConverter):
    category = "python_whatsnew"
    canonical_filename = "cpython_whatsnew.jsonl"
    default_source_url = "https://docs.python.org"
    WHATSNEW = ["3.10", "3.11", "3.12", "3.13", "3.14"]
    DEPRECATIONS = [
        ("deprecations/index", "Deprecations — Índice Geral"),
        ("deprecations/pending-removal-in-3.10", "Pending removal in 3.10"),
        ("deprecations/pending-removal-in-3.11", "Pending removal in 3.11"),
        ("deprecations/pending-removal-in-3.12", "Pending removal in 3.12"),
        ("deprecations/pending-removal-in-3.13", "Pending removal in 3.13"),
        ("deprecations/pending-removal-in-3.14", "Pending removal in 3.14"),
        ("deprecations/pending-removal-in-3.15", "Pending removal in 3.15"),
    ]
    def _download_html(self, slug: str) -> Optional[str]:
        url = f"{self.default_source_url}/3/{slug}.html"
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (CPythonWhatsnew)"}
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                if resp.status == 200:
                    html = resp.read().decode("utf-8", errors="replace")
                    if len(html) > 1000: return html
        except Exception: pass
        return None
    def convert(self, source_url: Optional[str] = None) -> Path:
        print(f"\n[*] 📥 Baixando What's New + Deprecations do CPython...")
        indexer = DocIndexer()
        records: List[Dict[str, Any]] = []
        tasks: List[Tuple[str, str]] = []
        for v in self.WHATSNEW:
            tasks.append((f"whatsnew/{v}", f"What's New in Python {v}"))
        for slug, title in self.DEPRECATIONS: tasks.append((slug, title))
        print(f"[*] Alvo: {len(tasks)} páginas")
        def _fetch(task):
            slug, title = task
            return slug, title, self._download_html(slug)
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(_fetch, t) for t in tasks]
            for fut in as_completed(futures):
                slug, title, html = fut.result()
                if not html:
                    print(f"  ✖ [FALHA] {slug}")
                    continue
                try: md = indexer.html_to_markdown(html, title_fallback=title)
                except Exception as e:
                    print(f"  ✖ [FALHA] Parser HTML ({slug}): {e}")
                    continue
                final_cat = "python_deprecations" if slug.startswith("deprecations/") else "python_whatsnew"
                uid = slug
                header = f"\n> Fonte: https://docs.python.org/3/{slug}.html\n\n"
                content = header + md.strip()
                records.append({
                    "uid": uid,
                    "path": uid,
                    "category": final_cat,
                    "title": title,
                    "keywords": self.extract_keywords(title, content, max_words=45),
                    "content": content,
                })
                print(f"  ✔ [OK] {slug[:50]}: {len(content)} bytes")
        print(f"\n[*] Concluído download de {len(records)}/{len(tasks)} páginas.")
        return self.save_canonical(records)
def run_converter():
    converter = CpythonWhatsnewConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Dionísio] `doxoade/commands/consult_systems/converters/design_patterns_converter.py`
- **Complexity:** 24 | **Status:** stable
- **Functions:** run_converter, _detect_root_prefix, _format_signature, _extract_from_py, convert, _arg

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import ast, io, sys, urllib.request, zipfile
from pathlib import Path
from typing import List, Dict, Any, Optional
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
class DesignPatternsConverter(BaseCanonicalConverter):
    category = "python_patterns"
    canonical_filename = "python_design_patterns.jsonl"
    default_source_url = (
        "https://github.com/faif/python-patterns/archive/refs/heads/master.zip"
    )
    TARGET_DIR = "patterns/"
    SKIP_TOKENS = ("__pycache__", "/test_", "_test.py")
    def _detect_root_prefix(self, names: List[str]) -> str:
        for n in names:
            parts = n.split("/", 1)
            if len(parts) == 2 and parts[1]: return parts[0] + "/"
        return ""
    @staticmethod
    def _format_signature(node) -> str:
        if isinstance(node, ast.ClassDef):
            bases = ", ".join(ast.unparse(b) for b in node.bases)
            return f"class {node.name}({bases})" if bases else f"class {node.name}"
        args = node.args
        parts = []
        def _arg(a: ast.arg) -> str:
            if a.annotation: return f"{a.arg}: {ast.unparse(a.annotation)}"
            return a.arg
        pos = [_arg(a) for a in args.posonlyargs]
        if pos:
            parts.extend(pos)
            parts.append("/")
        parts.extend(_arg(a) for a in args.args)
        if args.vararg: parts.append(f"*{_arg(args.vararg)}")
        elif args.kwonlyargs: parts.append("*")
        for a, default in zip(args.kwonlyargs, args.kw_defaults):
            if default is not None: parts.append(f"{_arg(a)}={ast.unparse(default)}")
            else: parts.append(_arg(a))
        if args.kwarg: parts.append(f"**{_arg(args.kwarg)}")
        ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
        prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
        return f"{prefix} {node.name}({', '.join(parts)}){ret}"
    def _extract_from_py(self, source: str, rel_path: str) -> Optional[Dict[str, Any]]:
        try: tree = ast.parse(source)
        except SyntaxError: return None
        module_doc = (ast.get_docstring(tree) or "").strip()
        symbols: List[str] = []
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                doc = (ast.get_docstring(node) or "").strip()
                sig = self._format_signature(node)
                entry = f"
                if doc: entry += f"\n\n{doc}"
                symbols.append(entry)
        if not symbols and not module_doc: return None
        stem = Path(rel_path).stem
        friendly = stem.replace("_", " ").title()
        category_dir = Path(rel_path).parent.name.replace("_", " ").title()
        body_parts = [f"
        if module_doc: body_parts.extend([module_doc, ""])
        body_parts.extend(symbols)
        content = "\n\n".join(body_parts).strip()
        if len(content) < 80: return None
        slug = self.slugify(rel_path.replace("/", "_").replace(".py", ""))
        uid = f"python/patterns/{slug}"
        return {
            "uid": uid,
            "path": uid,
            "category": self.category,
            "title": f"Padrão: {friendly} ({category_dir})",
            "keywords": self.extract_keywords(f"{friendly} {category_dir} {stem}", content, max_words=50),
            "content": content,
        }
    def convert(self, source_url: Optional[str] = None) -> Path:
        url = source_url or self.default_source_url
        print(f"\n[*] 📥 Baixando ZIP do python-patterns...")
        req = urllib.request.Request(
            url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (DesignPatterns)"}
        )
        with urllib.request.urlopen(req, timeout=120) as resp: zip_bytes = resp.read()
        print(f"[*] ZIP recebido ({len(zip_bytes) / (1024*1024):.2f} MB).")
        records: List[Dict[str, Any]] = []
        skipped = 0
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            all_names = zf.namelist()
            root = self._detect_root_prefix(all_names)
            print(f"[*] Prefixo raiz: {root!r}")
            for member in all_names:
                if not member.endswith(".py"): continue
                if not member.startswith(root): continue
                rel = member[len(root):]
                if not rel.startswith(self.TARGET_DIR): continue
                if any(tok in member for tok in self.SKIP_TOKENS): continue
                try: source = zf.read(member).decode("utf-8", errors="replace")
                except Exception:
                    skipped += 1
                    continue
                rec = self._extract_from_py(source, rel)
                if rec: records.append(rec)
                else: skipped += 1
        print(f"\n[*] Total: {len(records)} padrões válidos ({skipped} ignorados).")
        return self.save_canonical(records)
def run_converter():
    converter = DesignPatternsConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/devdocs_bridge_converter.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** run_converter, _download_zip, _process_zip, convert
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import io, re, sys, urllib.request, zipfile
from pathlib import Path
from typing import List, Dict, Any, Optional
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class DevDocsBridgeConverter(BaseCanonicalConverter):
    category = "python_ecosystem"
    canonical_filename = "devdocs_bridge.jsonl"
    LIBRARIES = {
        "requests": {
            "url": "https://requests.readthedocs.io/_/downloads/en/latest/htmlzip/",  
            "url": "https://github.com/psf/requests/archive/refs/heads/main.zip",
            "title": "Requests (HTTP library)",
            "include_prefix": "requests-main/docs/",  
        },    
        "numpy": {
            "url": "https://numpy.org/doc/stable/numpy-html.zip",
            "title": "NumPy (numerical computing)",
            "include_prefix": "",
        },
        "pandas": {
            "url": "https://pandas.pydata.org/pandas-docs/version/2.3/pandas.zip",
            "title": "pandas (data analysis)",
            "include_prefix": "",
        },
    }
    def _download_zip(self, url: str, timeout: int = 180) -> Optional[bytes]:
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (Ecosystem)"}
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp: return resp.read()
        except Exception as e:
            print(f"    ✖ Falha no download: {e}")
            return None
    def _process_zip(self, lib: str, zip_bytes: bytes, indexer: DocIndexer) -> List[Dict[str, Any]]:
        cfg = self.LIBRARIES[lib]
        records: List[Dict[str, Any]] = []
        skipped = 0
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            all_names = zf.namelist()
            root_prefix = ""
            for n in all_names:
                parts = n.split("/", 1)
                if len(parts) == 2 and parts[1]:
                    root_prefix = parts[0] + "/"
                    break
            print(f"    [*] Prefixo raiz: {root_prefix!r}")
            for member in all_names:
                if not member.endswith(".html"): continue
                if cfg.get("include_prefix") and cfg["include_prefix"] not in member: continue
                base = Path(member).name.lower()
                if any(x in base for x in ["genindex", "search", "py-modindex", "contents"]): continue
                rel = member[len(root_prefix):] if member.startswith(root_prefix) else member
                try: raw_html = zf.read(member).decode("utf-8", errors="replace")
                except Exception:
                    skipped += 1
                    continue
                if len(raw_html) < 500:
                    skipped += 1
                    continue
                try:
                    md = indexer.html_to_markdown(
                        raw_html, title_fallback=f"{cfg['title']} — {base}"
                    )
                except Exception:
                    skipped += 1
                    continue
                if len(md) < 100:
                    skipped += 1
                    continue
                slug = rel.replace(".html", "").replace("/", "_")
                uid = f"python/ecosystem/{lib}/{slug}"
                header = f"
                content = header + md.strip()
                records.append({
                    "uid": uid,
                    "path": uid,
                    "category": self.category,
                    "title": f"{cfg['title']}: {base.replace('.html', '')}",
                    "keywords": self.extract_keywords(f"{lib} {base}", content, max_words=40),
                    "content": content,
                })
        print(f"    [*] {lib}: {len(records)} páginas válidas ({skipped} ignoradas).")
        return records
    def convert(self, source_url: Optional[str] = None) -> Path:
        indexer = DocIndexer()
        all_records: List[Dict[str, Any]] = []
        for lib, cfg in self.LIBRARIES.items():
            print(f"\n[*] 📥 Baixando {lib} ({cfg['title']})...")
            print(f"    {cfg['url']}")
            zip_bytes = self._download_zip(cfg["url"])
            if not zip_bytes:
                print(f"  ✖ [FALHA] {lib} — pulando.")
                continue
            print(f"[*] ZIP recebido ({len(zip_bytes) / (1024*1024):.2f} MB).")
            records = self._process_zip(lib, zip_bytes, indexer)
            all_records.extend(records)
        print(f"\n[*] Total: {len(all_records)} páginas de ecossistema Python.")
        return self.save_canonical(all_records)
def run_converter():
    converter = DevDocsBridgeConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/gcc_manual_converter.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** run_converter, convert

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re, sys, urllib.request
from pathlib import Path
from typing import List, Dict, Any, Optional
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class GccManualConverter(BaseCanonicalConverter):
    category = "c_gcc_manual"
    canonical_filename = "gcc_manual.jsonl"
    default_source_url = "https://gcc.gnu.org/onlinedocs/gcc-14.2.0/gcc/Warning-Options.html"
    def convert(self, source_url: Optional[str] = None) -> Path:
        url = source_url or self.default_source_url
        print(f"\n[*] 📥 Baixando GCC Warning-Options...")
        req = urllib.request.Request(url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (GCC)"})
        with urllib.request.urlopen(req, timeout=60) as resp: html = resp.read().decode("utf-8", errors="replace")
        print(f"[*] HTML recebido ({len(html)/1024:.1f} KB).")
        indexer = DocIndexer()
        records: List[Dict[str, Any]] = []
        pattern = re.compile(r"<dt[^>]*>.*?<code>(-W[\w\-=]+)</code>.*?</dt>\s*<dd>(.*?)</dd>", re.DOTALL | re.IGNORECASE)
        matches = pattern.findall(html)
        print(f"[*] {len(matches)} opções de warning encontradas.")
        seen = set()
        for flag, body_html in matches:
            flag = flag.strip()
            if flag in seen: continue
            seen.add(flag)
            try:
                md = indexer.html_to_markdown(f"<div>{body_html}</div>", title_fallback=f"GCC {flag}")
                md = re.sub(r"^
            except Exception: continue
            if len(md) < 80: continue
            slug = flag.lstrip("-").replace("=", "_").replace("-", "_")
            uid = f"c/gcc/manual/{slug}"
            title = f"GCC Manual: {flag}"
            records.append({
                "uid": uid,
                "path": uid,
                "category": self.category,
                "title": title,
                "keywords": self.extract_keywords(f"{flag} gcc manual", md, max_words=40),
                "content": f"
            })
        print(f"\n[*] Total: {len(records)} opções do manual GCC.")
        return self.save_canonical(records)
def run_converter(): GccManualConverter().convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/gcc_porting_converter.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** run_converter, _download_html, convert, _fetch

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class GccPortingConverter(BaseCanonicalConverter):
    category = "c_gcc_porting"
    canonical_filename = "gcc_porting.jsonl"
    default_source_url = "https://gcc.gnu.org"
    VERSIONS = ["12", "13", "14", "15", "16"]
    def _download_html(self, version: str, page: str) -> Optional[str]:
        url = f"{self.default_source_url}/gcc-{version}/{page}.html"
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (GCCPorting)"}
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                if resp.status == 200:
                    html = resp.read().decode("utf-8", errors="replace")
                    if len(html) > 1000: return html
        except Exception: pass
        return None
    def convert(self, source_url: Optional[str] = None) -> Path:
        print(f"\n[*] 📥 Baixando GCC Porting (versões {', '.join(self.VERSIONS)})...")
        indexer = DocIndexer()
        records: List[Dict[str, Any]] = []
        tasks: List[Tuple[str, str]] = []
        for v in self.VERSIONS:
            tasks.append((v, "porting_to"))
            tasks.append((v, "changes"))
        def _fetch(task):
            v, page = task
            return v, page, self._download_html(v, page)
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(_fetch, t) for t in tasks]
            for fut in as_completed(futures):
                v, page, html = fut.result()
                if not html:
                    print(f"  ✖ [SKIP] gcc-{v}/{page}")
                    continue
                title = f"Porting to GCC {v}" if page == "porting_to" else f"GCC {v} Changes"
                slug = f"gcc-{v}-{page}"
                uid = f"c/gcc/porting/{slug}"
                try: md = indexer.html_to_markdown(html, title_fallback=title)
                except Exception as e:
                    print(f"  ✖ [FALHA] Parser ({slug}): {e}")
                    continue
                header = f"\n> Fonte: https://gcc.gnu.org/gcc-{v}/{page}.html\n\n"
                content = header + md.strip()
                records.append({
                    "uid": uid,
                    "path": uid,
                    "category": self.category,
                    "title": title,
                    "keywords": self.extract_keywords(title, content, max_words=45),
                    "content": content,
                })
                print(f"  ✔ [OK] gcc-{v}/{page}: {len(content)} bytes")
        print(f"\n[*] Total: {len(records)} páginas GCC.")
        return self.save_canonical(records)
def run_converter():
    converter = GccPortingConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/git_github_converter.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** run_converter, _clean_markdown, _split_readme_by_day, convert

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import io, re, sys, urllib.request, zipfile
from pathlib import Path
from typing import List, Dict, Any, Optional
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class GitGithubConverter(BaseCanonicalConverter):
    category = "git_github"
    canonical_filename = "git_github.jsonl"
    default_source_url = (
        "https://github.com/Asabeneh/10-days-of-git-and-github/archive/refs/heads/master.zip"
    )
    DAY_TITLES = {
        1:  "Introdução ao Git e GitHub",
        2:  "Básico do Git: init, add, commit",
        3:  "Branches e Merges",
        4:  "Repositórios Remotos (Push/Pull)",
        5:  "Documentando no GitHub",
        6:  "Colaboração no GitHub",
        7:  "Git Avançado",
        8:  "Submódulos e Monorepos",
        9:  "Git Hooks",
        10: "GitHub com Heroku / CI",
    }
    def _clean_markdown(self, raw: str, day_num: int, title: str) -> str:
        indexer = DocIndexer()
        text = indexer.html_to_markdown(raw, title_fallback=f"Dia {day_num}: {title}")
        text = re.sub(r"^\s*-\s*\[[^\]]+\]\(
        text = re.sub(r"(?:<<|>>)\s*Day\s*\d+.*?$", "", text, flags=re.MULTILINE | re.IGNORECASE)
        text = re.sub(r'!\[[^\]]*\]\(\./images/[^)]+\)', '', text)
        text = re.sub(r"^\s*-\s*\[\]\s*\(.*?\)\s*$", "", text, flags=re.MULTILINE)
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        header = (
            f"
            f"> Fonte: https://github.com/Asabeneh/10-days-of-git-and-github\n\n"
        )
        return header + text
    def _split_readme_by_day(self, readme_text: str) -> Dict[int, str]:
        pattern = re.compile(r"^
        matches = list(pattern.finditer(readme_text))
        if not matches: return {}
        sections: Dict[int, str] = {}
        for i, m in enumerate(matches):
            day_num = int(m.group(1))
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(readme_text)
            body = readme_text[start:end].strip()
            if body: sections[day_num] = body
        return sections
    def convert(self, source_url: Optional[str] = None) -> Path:
        url = source_url or self.default_source_url
        print(f"\n[*] 📥 Baixando ZIP do repositório 10 Days of Git...")
        print(f"    {url}")
        req = urllib.request.Request(
            url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (Git)"}
        )
        with urllib.request.urlopen(req, timeout=120) as resp: zip_bytes = resp.read()
        print(f"[*] ZIP recebido ({len(zip_bytes) / (1024*1024):.2f} MB).")
        readme_text: Optional[str] = None
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            for member in zf.namelist():
                if member.lower().endswith("readme.md") and "/" in member:
                    parts = member.split("/")
                    if len(parts) == 2 and parts[1].lower() == "readme.md":
                        readme_text = zf.read(member).decode("utf-8", errors="replace")
                        print(f"[*] README.md encontrado: {member} ({len(readme_text)} bytes)")
                        break
        if not readme_text:
            print("  ✖ [FALHA] README.md não encontrado no ZIP.")
            return self.save_canonical([])
        sections = self._split_readme_by_day(readme_text)
        if not sections:
            print("  ✖ [FALHA] Nenhuma seção '
            return self.save_canonical([])
        print(f"[*] Seções detectadas: {sorted(sections.keys())}")
        records: List[Dict[str, Any]] = []
        for day_num in sorted(sections.keys()):
            title = self.DAY_TITLES.get(day_num, f"Dia {day_num}")
            body = sections[day_num]
            clean = self._clean_markdown(body, day_num, title)
            uid = f"git/github/day_{day_num:02d}"
            records.append({
                "uid": uid,
                "path": uid,
                "category": self.category,
                "title": f"10 Days of Git — Dia {day_num:02d}: {title}",
                "keywords": self.extract_keywords(f"Dia {day_num} {title}", clean, max_words=45),
                "content": clean,
            })
            print(f"  ✔ [OK] Dia {day_num:02d}: {title[:40]}... ({len(clean)} bytes)")
        print(f"\n[*] Concluído: {len(records)} dias extraídos do README.md.")
        return self.save_canonical(records)
def run_converter():
    converter = GitGithubConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/lua_reference_converter.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** run_converter, convert, _chunk_by_headers

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import sys
import urllib.request
import html as html_lib
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class LuaReferenceConverter(BaseCanonicalConverter):
    category = "lua_reference"
    canonical_filename = "lua_reference.jsonl"
    default_source_url = "https://www.lua.org/manual/5.4/manual.html"
    SKIP_TITLES = {
        "contents",
        "indice",
        "lua 5.4 reference manual",
        "table of contents",
    }
    def convert(self, source_url: Optional[str] = None) -> Path:
        url = source_url or self.default_source_url
        print(f"\n[*] 📥 Baixando Lua 5.4 Reference Manual...")
        print(f"    {url}")
        req = urllib.request.Request(
            url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (LuaRef)"}
        )
        with urllib.request.urlopen(req, timeout=90) as resp: raw_html = resp.read().decode("utf-8", errors="replace")
        print(f"[*] HTML recebido ({len(raw_html) / 1024:.1f} KB).")
        indexer = DocIndexer()
        records: List[Dict[str, Any]] = []
        chunks = self._chunk_by_headers(raw_html)
        print(f"[*] {len(chunks)} seções detectadas.")
        for slug, title, body_html in chunks:
            try:
                md = indexer.html_to_markdown(
                    f"<div>{body_html}</div>", title_fallback=title
                )
            except Exception: continue
            if len(md) < 150: continue
            uid = f"lua/5.4/{slug}"
            content = (
                f"
                f"> Fonte: Lua 5.4 Reference Manual — lua.org\n\n"
                f"{md.strip()}"
            )
            records.append({
                "uid": uid,
                "path": uid,
                "category": self.category,
                "title": f"Lua 5.4 — {title}",
                "keywords": self.extract_keywords(title, content, max_words=45),
                "content": content,
            })
            print(f"  ✔ [OK] {title[:50]}... ({len(content)} bytes)")
        print(f"\n[*] Total: {len(records)} seções do manual Lua 5.4.")
        return self.save_canonical(records)
    def _chunk_by_headers(self, html: str) -> List[Tuple[str, str, str]]:
        pattern = re.compile(r"<h([12])[^>]*>(.*?)</h\1>", re.DOTALL | re.IGNORECASE)
        matches = list(pattern.finditer(html))
        chunks: List[Tuple[str, str, str]] = []
        for i, m in enumerate(matches):
            title_raw = re.sub(r"<[^>]+>", "", m.group(2)).strip()
            title = html_lib.unescape(title_raw)
            if title.lower().strip() in self.SKIP_TITLES: continue
            title_for_slug = re.sub(r"^[\d\.\-–]+\s*", "", title)
            slug = self.slugify(title_for_slug)
            if not slug: continue
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(html)
            body = html[start:end]
            if len(body) < 300: continue
            chunks.append((slug, title, body))
        return chunks
def run_converter(): LuaReferenceConverter().convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/mypy_converter.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** run_converter, _download, convert

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class MypyConverter(BaseCanonicalConverter):
    category = "python_mypy_codes"
    canonical_filename = "mypy_codes.jsonl"
    PAGES = [
        "https://mypy.readthedocs.io/en/stable/error_code_list.html",
        "https://mypy.readthedocs.io/en/stable/error_code_list2.html",
    ]
    def _download(self, url: str) -> Optional[str]:
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (Mypy)"}
            )
            with urllib.request.urlopen(req, timeout=30) as resp: return resp.read().decode("utf-8", errors="replace")
        except Exception as e:
            print(f"  ✖ Falha em {url}: {e}")
            return None
    def convert(self, source_url: Optional[str] = None) -> Path:
        print(f"\n[*] 📥 Ingerindo Mypy Error Codes...")
        indexer = DocIndexer()
        records: List[Dict[str, Any]] = []
        for url in self.PAGES:
            html = self._download(url)
            if not html: continue
            parts = re.split(r'<section[^>]*id="([^"]+)"', html)
            for i in range(1, len(parts), 2):
                section_id = parts[i]
                body_html = parts[i + 1] if i + 1 < len(parts) else ""
                if not re.match(r"^(?:check-|[a-z\-]+-)", section_id): continue
                code_match = re.search(r"\[([a-z\-]+)\]", body_html)
                if not code_match: continue
                code = code_match.group(1)
                title_match = re.search(r"<h\d[^>]*>(.*?)</h\d>", body_html, re.DOTALL)
                title = code
                if title_match:
                    clean = re.sub(r"<[^>]+>", "", title_match.group(1)).strip()
                    clean = re.sub(r"\[[a-z\-]+\]", "", clean).strip()
                    if clean: title = clean
                md = indexer.html_to_markdown(
                    f"<div>{body_html}</div>",
                    title_fallback=f"mypy [{code}]",
                )
                md = re.sub(r"^
                if len(md) < 80: continue
                uid = f"python/mypy/codes/{code}"
                records.append({
                    "uid": uid,
                    "path": uid,
                    "category": self.category,
                    "title": f"mypy [{code}]: {title}",
                    "keywords": self.extract_keywords(f"{code} {title} mypy", md, max_words=40),
                    "content": f"
                })
        print(f"\n[*] Total: {len(records)} error codes do mypy.")
        return self.save_canonical(records)
def run_converter(): MypyConverter().convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/peps_converter.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** run_converter, _download_pep, convert

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class PepsConverter(BaseCanonicalConverter):
    category = "python_peps"
    canonical_filename = "peps.jsonl"
    default_source_url = "https://peps.python.org"
    PEPS = [
        (8,    "Style Guide for Python Code"),
        (20,   "The Zen of Python"),
        (257,  "Docstring Conventions"),
        (484,  "Type Hints"),
        (492,  "Decorators for Functions and Methods"),
        (526,  "Syntax for Variable Annotations"),
        (544,  "Protocols: Structural subtyping (static duck typing)"),
        (557,  "Data Classes"),
        (560,  "Core support for typing module and generic types"),
        (572,  "Assignment Expressions (walrus operator :=)"),
        (585,  "Type Hinting Generics In Standard Collections"),
        (604,  "Allow writing union types as X | Y"),
        (612,  "Parameter Specification Variables (ParamSpec)"),
        (634,  "Structural Pattern Matching: Specification"),
        (635,  "Structural Pattern Matching: Motivation and Rationale"),
        (636,  "Structural Pattern Matching: Tutorial"),
        (646,  "Variadic Generics (TypeVarTuple)"),
        (675,  "Arbitrary Literal String Type"),
        (3151, "Reworking the OS and IO exception hierarchy"),
        (3155, "Qualified name for classes and functions"),
        (654,  "Exception Groups and except*"),
        (657,  "Include fine-grained error locations in tracebacks"),
        (678,  "Enriching Exceptions with Notes"),
        (691,  "JSON-based simple API for Python Package Indexes"),
    ]
    def _download_pep(self, item: Tuple[int, str]) -> Tuple[int, str, Optional[str]]:
        num, title = item
        url = f"{self.default_source_url}/pep-{num:04d}/"
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (PEPs)"}
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                if resp.status == 200:
                    html = resp.read().decode("utf-8", errors="replace")
                    if len(html) > 1000: return num, title, html
        except Exception: pass
        return num, title, None
    def convert(self, source_url: Optional[str] = None) -> Path:
        print(f"\n[*] 📥 Baixando {len(self.PEPS)} PEPs fundamentais...")
        indexer = DocIndexer()
        records: List[Dict[str, Any]] = []
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(self._download_pep, item) for item in self.PEPS]
            for fut in as_completed(futures):
                num, title, raw_html = fut.result()
                if not raw_html:
                    print(f"  ✖ [FALHA] PEP {num}")
                    continue
                try: md = indexer.html_to_markdown(raw_html, title_fallback=f"PEP {num}")
                except Exception as e:
                    print(f"  ✖ [FALHA] Parser HTML (PEP {num}): {e}")
                    continue
                uid = f"python/peps/pep_{num:04d}"
                header = f"
                content = header + md.strip()
                records.append({
                    "uid": uid,
                    "path": uid,
                    "category": self.category,
                    "title": f"PEP {num}: {title}",
                    "keywords": self.extract_keywords(title, content, max_words=50),
                    "content": content,
                    "_order": num,
                })
                print(f"  ✔ [OK] PEP {num:04d}: {title[:45]}... ({len(content)} bytes)")
        records.sort(key=lambda r: r["_order"])
        for r in records: del r["_order"]
        print(f"\n[*] Concluído download de {len(records)}/{len(self.PEPS)} PEPs.")
        return self.save_canonical(records)
def run_converter():
    converter = PepsConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/py4e_converter.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** run_converter, _dedent_block, _clean_markdown, _download_chapter, convert, _repl_codeblock, _repl_sourcecode, _repl_admon
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
class Py4eConverter(BaseCanonicalConverter):
    category = "python_basic_py4e"
    canonical_filename = "py4e.jsonl"
    default_source_url = "https://raw.githubusercontent.com/csev/py4e/master/book3"
    CHAPTERS = [
        ("01-intro.mkd",        "Capítulo 01: Introdução à Programação"),
        ("02-variables.mkd",    "Capítulo 02: Variáveis, Expressões e Declarações"),
        ("03-conditional.mkd",  "Capítulo 03: Execução Condicional"),
        ("04-functions.mkd",    "Capítulo 04: Funções"),
        ("05-iterations.mkd",   "Capítulo 05: Iterações e Loops"),
        ("06-strings.mkd",      "Capítulo 06: Strings"),
        ("07-files.mkd",        "Capítulo 07: Arquivos e I/O"),
        ("08-lists.mkd",        "Capítulo 08: Listas"),
        ("09-dictionaries.mkd", "Capítulo 09: Dicionários"),
        ("10-tuples.mkd",       "Capítulo 10: Tuplas"),
        ("11-regex.mkd",        "Capítulo 11: Expressões Regulares"),
        ("12-network.mkd",      "Capítulo 12: Programas em Rede e HTTP"),
        ("13-web.mkd",          "Capítulo 13: Uso de Web Services (XML e JSON)"),
        ("14-objects.mkd",      "Capítulo 14: Programação Orientada a Objetos"),
        ("15-database.mkd",     "Capítulo 15: Bancos de Dados e SQLite"),
        ("16-viz.mkd",          "Capítulo 16: Visualização de Dados"),
    ]
    @staticmethod
    def _dedent_block(block: str) -> str:
        lines = [ln for ln in block.split("\n") if ln.strip()]
        if not lines: return ""
        min_indent = min(len(ln) - len(ln.lstrip()) for ln in lines)
        return "\n".join(ln[min_indent:] if len(ln) >= min_indent else "" for ln in lines)
    def _clean_markdown(self, raw_text: str, chapter_num: int, title: str) -> str:
        text = raw_text
        def _repl_codeblock(m: re.Match) -> str:
            lang = m.group(1) or ""
            body = self._dedent_block(m.group(2))
            return f"```{lang}\n{body}\n```\n"
        text = re.sub(
            r'\.\.\s+code-block::\s*(\w+)\s*\n\n((?:[ \t]+.+\n?)+)',
            _repl_codeblock,
            text,
        )
        def _repl_sourcecode(m: re.Match) -> str:
            body = self._dedent_block(m.group(1))
            return f"```python\n{body}\n```\n"
        text = re.sub(
            r'\.\.\s+sourcecode::\s*python\s*\n\n((?:[ \t]+.+\n?)+)',
            _repl_sourcecode,
            text,
        )
        text = re.sub(
            r'\.\.\s+figure::\s*\S+\s*\n(?:[ \t]+.*\n)*',
            "",
            text,
        )
        def _repl_admon(m: re.Match) -> str:
            kind = m.group(1).lower()
            body = self._dedent_block(m.group(2))
            quoted = "\n".join(f"> {ln}" if ln else ">" for ln in body.split("\n"))
            return f"\n**{kind.title()}:**\n\n{quoted}\n"
        text = re.sub(
            r'\.\.\s+(note|warning|tip|important)::\s*\n((?:[ \t]+.+\n?)+)',
            _repl_admon,
            text,
        )
        text = re.sub(
            r'`([^`<]+?)\s*<([^>]+)>`_',
            r'[\1](\2)',
            text,
        )
        text = re.sub(r'^\.\.\s+(?!code-block|sourcecode|figure|note|warning|tip|important).*$',
                      "", text, flags=re.MULTILINE)
        text = re.sub(r'\n{3,}', '\n\n', text).strip()
        header = (
            f"
            f"> Fonte: Python for Everybody (Charles Severance) — Capítulo {chapter_num:02d}\n\n"
        )
        return header + text
    def _download_chapter(self, item: Tuple[int, str, str]) -> Tuple[int, str, str, Optional[str]]:
        idx, filename, title = item
        url = f"{self.default_source_url}/{filename}"
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Doxoade-Ingestor/1.0 (PY4E)"},
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                if resp.status == 200:
                    raw = resp.read().decode("utf-8", errors="replace")
                    if len(raw) > 500: return idx, filename, title, raw
        except Exception: pass
        return idx, filename, title, None
    def convert(self, source_url: Optional[str] = None) -> Path:
        print(f"\n[*] 📥 Baixando capítulos de PY4E ({len(self.CHAPTERS)} capítulos)...")
        records: List[Dict[str, Any]] = []
        items = [
            (i + 1, fn, title)
            for i, (fn, title) in enumerate(self.CHAPTERS)
        ]
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(self._download_chapter, it) for it in items]
            for fut in as_completed(futures):
                idx, filename, title, raw_text = fut.result()
                if not raw_text:
                    print(f"  ✖ [FALHA] Não foi possível baixar: {filename}")
                    continue
                slug = f"ch{idx:02d}_{self.slugify(Path(filename).stem.replace('-', '_'))}"
                uid = f"python/basic/py4e/{slug}"
                clean = self._clean_markdown(raw_text, idx, title)
                keywords = self.extract_keywords(title, clean, max_words=45)
                records.append({
                    "uid": uid,
                    "path": uid,
                    "category": self.category,
                    "title": f"PY4E — {title}",
                    "keywords": keywords,
                    "content": clean,
                    "_order": idx,
                })
                print(f"  ✔ [OK] Cap {idx:02d}: {title[:40]}... ({len(clean)} bytes)")
        records.sort(key=lambda r: r["_order"])
        for r in records: del r["_order"]
        print(f"\n[*] Concluído download de {len(records)}/{len(self.CHAPTERS)} capítulos.")
        return self.save_canonical(records)
def run_converter():
    converter = Py4eConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
````

### ⚡ [Hades] `doxoade/commands/consult_systems/converters/ruff_converter.py`
- **Complexity:** 6 | **Status:** stable
- **Functions:** run_converter, convert

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import json, sys, urllib.request
from pathlib import Path
from typing import List, Dict, Any, Optional
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
class RuffConverter(BaseCanonicalConverter):
    category = "python_ruff_rules"
    canonical_filename = "ruff_rules.jsonl"
    default_source_url = "https://docs.astral.sh/ruff/search/search_index.json"
    def convert(self, source_url: Optional[str] = None) -> Path:
        url = source_url or self.default_source_url
        print(f"\n[*] 📥 Baixando índice de busca do Ruff (MkDocs)...")
        req = urllib.request.Request(
            url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (Ruff)"}
        )
        with urllib.request.urlopen(req, timeout=30) as resp: data = json.loads(resp.read().decode("utf-8", errors="replace"))
        records: List[Dict[str, Any]] = []
        for doc in data.get("docs", []):
            loc = doc.get("location", "")
            if not loc.startswith("rules/"): continue
            slug = loc.replace("rules/", "").strip("/")
            if not slug: continue
            title = doc.get("title", "").strip()
            text = doc.get("text", "").strip()
            if len(text) < 50: continue
            code_match = title.split("(")[-1].replace(")", "").strip() if "(" in title else slug.upper()
            uid = f"python/ruff/rules/{slug}"
            records.append({
                "uid": uid,
                "path": uid,
                "category": self.category,
                "title": f"Ruff {code_match}: {title}",
                "keywords": self.extract_keywords(f"{code_match} {slug} ruff", text, max_words=40),
                "content": f"
            })
        print(f"\n[*] Total: {len(records)} regras Ruff válidas.")
        return self.save_canonical(records)
def run_converter(): RuffConverter().convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Dionísio] `doxoade/commands/consult_systems/converters/sanitizers_converter.py`
- **Complexity:** 6 | **Status:** stable
- **Functions:** run_converter, _download, convert, _fetch

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import sys, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
try: from ..doc_indexer import DocIndexer
except (ImportError, ValueError): from doxoade.commands.consult_systems.doc_indexer import DocIndexer
class SanitizersConverter(BaseCanonicalConverter):
    category = "c_sanitizers"
    canonical_filename = "c_sanitizers.jsonl"
    base_url = "https://clang.llvm.org/docs/"
    PAGES = [
        ("AddressSanitizer",                    "ASan — Address Sanitizer"),
        ("UndefinedBehaviorSanitizer",          "UBSan — Undefined Behavior Sanitizer"),
        ("MemorySanitizer",                     "MSan — Memory Sanitizer"),
        ("ThreadSanitizer",                     "TSan — Thread Sanitizer"),
        ("LeakSanitizer",                       "LSan — Leak Sanitizer"),
        ("SanitizerSpecialCaseList",            "Sanitizer Special Case List"),
        ("AddressSanitizerAndStaticBinaries",   "ASan + Static Binaries"),
    ]
    def _download(self, page: str) -> Optional[str]:
        url = f"{self.base_url}{page}.html"
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (Sanitizers)"}
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                if resp.status == 200:
                    html = resp.read().decode("utf-8", errors="replace")
                    if len(html) > 1000: return html
        except Exception: pass
        return None
    def convert(self, source_url: Optional[str] = None) -> Path:
        print(f"\n[*] 📥 Baixando Sanitizers LLVM/Clang ({len(self.PAGES)} páginas)...")
        indexer = DocIndexer()
        records: List[Dict[str, Any]] = []
        def _fetch(item: Tuple[str, str]):
            page, title = item
            return page, title, self._download(page)
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(_fetch, item) for item in self.PAGES]
            for fut in as_completed(futures):
                page, title, html = fut.result()
                if not html:
                    print(f"  ✖ [SKIP] {page}")
                    continue
                try: md = indexer.html_to_markdown(html, title_fallback=title)
                except Exception as e:
                    print(f"  ✖ [FALHA] {page}: {e}")
                    continue
                uid = f"c/sanitizer/{page.lower()}"
                records.append({
                    "uid": uid,
                    "path": uid,
                    "category": self.category,
                    "title": title,
                    "keywords": self.extract_keywords(title, md, max_words=45),
                    "content": f"
                })
                print(f"  ✔ [OK] {page}: {len(md)} bytes")
        print(f"\n[*] Total: {len(records)} docs de sanitizers.")
        return self.save_canonical(records)
def run_converter(): SanitizersConverter().convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Dionísio] `doxoade/commands/consult_systems/converters/the_algorithms_converter.py`
- **Complexity:** 34 | **Status:** stable
- **Functions:** run_converter, _detect_root_prefix, _format_signature, _with_code_body, _extract_from_py, convert, _arg
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import ast, io, sys, urllib.request, zipfile
from pathlib import Path
from typing import List, Dict, Any, Optional
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
class TheAlgorithmsConverter(BaseCanonicalConverter):
    category = "python_algorithms"
    canonical_filename = "the_algorithms.jsonl"
    default_source_url = (
        "https://github.com/TheAlgorithms/Python/archive/refs/heads/master.zip"
    )
    TARGET_DIRS = (
        "data_structures/",
        "searches/",
        "sorts/",
        "ciphers/",
        "hashes/",
    )
    SKIP_TOKENS = ("__pycache__", "/test_", "/tests/", "_test.py")
    def _detect_root_prefix(self, names: List[str]) -> str:
        for n in names:
            parts = n.split("/", 1)
            if len(parts) == 2 and parts[1]: return parts[0] + "/"
        return ""
    @staticmethod
    def _format_signature(node) -> str:
        if isinstance(node, ast.ClassDef):
            bases = ", ".join(ast.unparse(b) for b in node.bases)
            return f"class {node.name}({bases})" if bases else f"class {node.name}"
        args = node.args
        parts = []
        def _arg(a: ast.arg) -> str:
            if a.annotation: return f"{a.arg}: {ast.unparse(a.annotation)}"
            return a.arg
        pos = [_arg(a) for a in args.posonlyargs]
        if pos:
            parts.extend(pos)
            parts.append("/")
        parts.extend(_arg(a) for a in args.args)
        if args.vararg: parts.append(f"*{_arg(args.vararg)}")
        elif args.kwonlyargs: parts.append("*")
        for a, default in zip(args.kwonlyargs, args.kw_defaults):
            if default is not None: parts.append(f"{_arg(a)}={ast.unparse(default)}")
            else: parts.append(_arg(a))
        if args.kwarg: parts.append(f"**{_arg(args.kwarg)}")
        ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
        prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
        return f"{prefix} {node.name}({', '.join(parts)}){ret}"
    @staticmethod
    def _with_code_body(entry: str, node) -> str:
        try:
            body = ast.unparse(node)
            return entry + "\n```python\n" + body + "\n```\n"
        except Exception: return entry
    def _extract_from_py(self, source: str, rel_path: str) -> Optional[Dict[str, Any]]:
        try: tree = ast.parse(source)
        except SyntaxError: return None
        module_doc = (ast.get_docstring(tree) or "").strip()
        if len(module_doc) < 20 and not module_doc:
            pass
        symbols: List[str] = []
        for node in tree.body:  
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                doc = (ast.get_docstring(node) or "").strip()
                sig = self._format_signature(node)
                entry = f"
                if doc: entry += f"\n\n{doc}"
                entry = self._with_code_body(entry, node); symbols.append(entry)
            elif isinstance(node, ast.Assign) and len(symbols) < 5:
                try:
                    if isinstance(node.value, (ast.Dict, ast.List, ast.Tuple, ast.Constant)):
                        target = ast.unparse(node.targets[0])
                        if target.isupper() and len(target) > 1:
                            val_repr = ast.unparse(node.value)
                            if len(val_repr) < 200: symbols.append(f"
                except Exception: pass
        try: tree = ast.parse(source)
        except SyntaxError:
            print(f"  [ast] SyntaxError em {rel_path}")
            return None
        if not symbols and not module_doc: return None
        stem = Path(rel_path).stem
        friendly = stem.replace("_", " ").title()
        subdir = Path(rel_path).parent.name.replace("_", " ").title()
        body_parts = [f"
        if module_doc: body_parts.extend([module_doc, ""])
        body_parts.extend(symbols)
        content = "\n\n".join(body_parts).strip()
        if len(content) < 80: return None
        slug = self.slugify(rel_path.replace("/", "_").replace(".py", ""))
        uid = f"python/algorithms/{slug}"
        return {
            "uid": uid,
            "path": uid,
            "category": self.category,
            "title": f"Algoritmo: {friendly} ({subdir})",
            "keywords": self.extract_keywords(f"{friendly} {subdir} {stem}", content, max_words=50),
            "content": content,
        }
    def convert(self, source_url: Optional[str] = None) -> Path:
        url = source_url or self.default_source_url
        print(f"\n[*] 📥 Baixando ZIP do TheAlgorithms/Python...")
        print(f"    {url}")
        req = urllib.request.Request(
            url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (TheAlgorithms)"}
        )
        with urllib.request.urlopen(req, timeout=120) as resp: zip_bytes = resp.read()
        print(f"[*] ZIP recebido ({len(zip_bytes) / (1024*1024):.1f} MB).")
        records: List[Dict[str, Any]] = []
        skipped = 0
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            all_names = zf.namelist()
            root_prefix = self._detect_root_prefix(all_names)
            print(f"[*] Prefixo raiz detectado: {root_prefix!r}")
            total_py_in_targets = 0
            for member in all_names:
                if not member.endswith(".py"): continue
                if not member.startswith(root_prefix): continue
                rel = member[len(root_prefix):]
                if not any(rel.startswith(d) for d in self.TARGET_DIRS): continue
                if any(tok in member for tok in self.SKIP_TOKENS): continue
                total_py_in_targets += 1
                try: source = zf.read(member).decode("utf-8", errors="replace")
                except Exception:
                    skipped += 1
                    continue
                rec = self._extract_from_py(source, rel)
                if rec:
                    records.append(rec)
                    if len(records) % 50 == 0: print(f"  ↳ {len(records)} arquivos processados...")
                else: skipped += 1
            print(f"[*] .py nos diretórios alvo: {total_py_in_targets}")
        print(f"\n[*] Total: {len(records)} algoritmos válidos ({skipped} ignorados/vazios).")
        from collections import Counter
        dir_counts = Counter(r["path"].split("/")[2].split("_")[0] if "/" in r["path"] else "?" for r in records)
        print(f"[*] Distribuição: {dict(dir_counts)}")
        from collections import Counter
        dist = Counter()
        for r in records:
            for d in self.TARGET_DIRS:
                if f"algorithms/{d.replace('/', '_')}" in r["path"] or f"algorithms_{d.replace('/', '_')}" in r["path"]:
                    dist[d] += 1
                    break
            else: dist["?"] += 1
        if dist: print(f"[*] Distribuição: {dict(dist)}")
        return self.save_canonical(records)
def run_converter():
    converter = TheAlgorithmsConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
````

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/thirty_days_converter.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** run_converter, _clean_markdown, _download_day, convert

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re, sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
class ThirtyDaysConverter(BaseCanonicalConverter):
    category = "python_basic_30days"
    canonical_filename = "30_days_of_python.jsonl"
    default_source_url = "https://raw.githubusercontent.com/Asabeneh/30-Days-Of-Python/master"
    DAYS_MAP = [
        (1, "01_Day_Introduction", "readme.md", "Introdução ao Python e Setup"),
        (2, "02_Day_Variables_builtin_functions", "02_variables_builtin_functions.md", "Variáveis e Funções Built-in"),
        (3, "03_Day_Operators", "03_operators.md", "Operadores e Expressões"),
        (4, "04_Day_Strings", "04_strings.md", "Strings e Métodos"),
        (5, "05_Day_Lists", "05_lists.md", "Listas e Estruturas Dinâmicas"),
        (6, "06_Day_Tuples", "06_tuples.md", "Tuplas e Imutabilidade"),
        (7, "07_Day_Sets", "07_sets.md", "Conjuntos (Sets) e Álgebra de Conjuntos"),
        (8, "08_Day_Dictionaries", "08_dictionaries.md", "Dicionários e Chaves"),
        (9, "09_Day_Conditionals", "09_conditionals.md", "Condicionais e Fluxo de Decisão"),
        (10, "10_Day_Loops", "10_loops.md", "Loops (while e for)"),
        (11, "11_Day_Functions", "11_functions.md", "Funções, Parâmetros e Retorno"),
        (12, "12_Day_Modules", "12_modules.md", "Módulos, Pacotes e Imports"),
        (13, "13_Day_List_comprehension", "13_list_comprehension.md", "List Comprehensions e Lambdas"),
        (14, "14_Day_Higher_order_functions", "14_higher_order_functions.md", "Funções de Alta Ordem e Closures"),
        (15, "15_Day_Python_type_errors", "15_python_type_errors.md", "Tipos de Erros Comuns e Depuração"),
        (16, "16_Day_Python_date_time", "16_python_datetime.md", "Datas, Horários e Módulo datetime"),
        (17, "17_Day_Exception_handling", "17_exception_handling.md", "Tratamento de Exceções (try/except)"),
        (18, "18_Day_Regular_expressions", "18_regular_expressions.md", "Expressões Regulares (re)"),
        (19, "19_Day_File_handling", "19_file_handling.md", "Manipulação de Arquivos e I/O"),
        (20, "20_Day_Python_package_manager", "20_python_package_manager.md", "PIP e Gestão de Dependências"),
        (21, "21_Day_Classes_and_objects", "21_classes_and_objects.md", "Classes, Objetos e Herança"),
        (22, "22_Day_Web_scraping", "22_web_scraping.md", "Web Scraping com BeautifulSoup"),
        (23, "23_Day_Virtual_environment", "23_virtual_environment.md", "Ambientes Virtuais (venv)"),
        (24, "24_Day_Statistics", "24_statistics.md", "Estatística e NumPy"),
        (25, "25_Day_Pandas", "25_pandas.md", "Análise de Dados com Pandas"),
        (26, "26_Day_Python_web", "26_python_web.md", "Web e APIs com Flask"),
        (27, "27_Day_Python_with_mongodb", "27_python_with_mongodb.md", "Bancos de Dados NoSQL com MongoDB"),
        (28, "28_Day_API", "28_API.md", "Construção de APIs REST"),
        (29, "29_Day_Building_API", "29_building_API.md", "Projeto Completo de API"),
        (30, "30_Day_Conclusions", "30_conclusions.md", "Conclusão e Boas Práticas"),
    ]
    def _clean_markdown(self, raw_text: str, day_num: int, title: str) -> str:
        text = re.sub(r'<div align="center">.*?</div>', '', raw_text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'\[!\[.*?\]\(.*?\)\]\(.*?\)', '', text)
        text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
        text = re.sub(r'<<\s*Day\s*\d+.*>>', '', text, flags=re.IGNORECASE)
        text = re.sub(r'\n{3,}', '\n\n', text).strip()
        if day_num == 1:
            m = re.search(r'
            if m: text = m.group(0)
        header = f"
        return header + text
    def _download_day(self, item: Tuple[int, str, str, str]) -> Tuple[int, str, str, Optional[str]]:
        day_num, folder, filename, title = item
        candidates = [
            f"{self.default_source_url}/{folder}/{filename}",
            f"{self.default_source_url}/{folder}/README.md",
            f"{self.default_source_url}/{folder}/readme.md",
            f"{self.default_source_url}/readme.md" if day_num == 1 else "",
        ]
        for url in candidates:
            if not url: continue
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Doxoade-Ingestor/1.0 (30days)'})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    if resp.status == 200:
                        raw_bytes = resp.read()
                        raw_text = raw_bytes.decode('utf-8', errors='replace')
                        if len(raw_text) > 200: return day_num, folder, title, raw_text
            except Exception: continue
        return day_num, folder, title, None
    def convert(self, source_url: Optional[str] = None) -> Path:
        print(f"\n[*] 📥 Iniciando ingestão do 30 Days of Python ({len(self.DAYS_MAP)} dias)...")
        records: List[Dict[str, Any]] = []
        with ThreadPoolExecutor(max_workers=6) as executor:
            futures = [executor.submit(self._download_day, item) for item in self.DAYS_MAP]
            for future in as_completed(futures):
                day_num, folder, title, raw_text = future.result()
                if raw_text:
                    slug = f"day_{day_num:02d}_{self.slugify(folder.replace(f'{day_num:02d}_Day_', ''))}"
                    uid = f"python/basic/30_days/{slug}"
                    clean_content = self._clean_markdown(raw_text, day_num, title)
                    keywords = self.extract_keywords(f"Dia {day_num} {title}", clean_content, max_words=45)
                    records.append({
                        "uid": uid,
                        "path": uid,
                        "category": self.category,
                        "title": f"30 Days of Python — Dia {day_num:02d}: {title}",
                        "keywords": keywords,
                        "content": clean_content,
                        "_day": day_num
                    })
                    print(f"  ✔ [OK] Dia {day_num:02d}: {title[:35]}... ({len(clean_content)} bytes)")
                else: print(f"  ✖ [FALHA] Não foi possível baixar o Dia {day_num:02d}: {folder}")
        records.sort(key=lambda r: r["_day"])
        for r in records: del r["_day"]
        print(f"\n[*] Concluído download de {len(records)}/{len(self.DAYS_MAP)} capítulos integrais.")
        return self.save_canonical(records)
def run_converter():
    converter = ThirtyDaysConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/converters/thirty_seconds_converter.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** run_converter, _clean_markdown, convert
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import io, re, sys, urllib.request, zipfile
from pathlib import Path
from typing import List, Dict, Any, Optional
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
class ThirtySecondsConverter(BaseCanonicalConverter):
    category = "python_snippets"
    canonical_filename = "30_seconds_python.jsonl"
    default_source_url = (
        "https://github.com/Chalarangelo/30-seconds-of-code/archive/refs/heads/master.zip"
    )
    def _clean_markdown(self, raw: str, title: str, tags: str) -> str:
        text = re.sub(r"^---\n.*?\n---\n", "", raw, flags=re.DOTALL).strip()
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        header = (
            f"
            f"> Snippet rápido | Tags: {tags}\n\n"
        )
        return header + text
    def convert(self, source_url: Optional[str] = None) -> Path:
        url = source_url or self.default_source_url
        print(f"\n[*] 📥 Baixando ZIP do 30-seconds-of-code...")
        print(f"    {url}")
        req = urllib.request.Request(
            url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (30s)"}
        )
        with urllib.request.urlopen(req, timeout=180) as resp: zip_bytes = resp.read()
        print(f"[*] ZIP recebido ({len(zip_bytes) / (1024*1024):.2f} MB).")
        records: List[Dict[str, Any]] = []
        skipped = 0
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            all_names = zf.namelist()
            root_prefix = ""
            for n in all_names:
                parts = n.split("/", 1)
                if len(parts) == 2 and parts[1]:
                    root_prefix = parts[0] + "/"
                    break
            print(f"[*] Prefixo raiz: {root_prefix!r}")
            for member in all_names:
                if not member.endswith(".md"): continue
                if "content/snippets/python/" not in member: continue
                if "snippet-template" in member.lower(): continue
                rel = member[len(root_prefix):] if member.startswith(root_prefix) else member
                try: raw = zf.read(member).decode("utf-8", errors="replace")
                except Exception:
                    skipped += 1
                    continue
                title = Path(rel).stem.replace("-", " ").title()
                tags = "python"
                fm_match = re.search(r"^---\n(.*?)\n---\n", raw, flags=re.DOTALL)
                if fm_match:
                    fm = fm_match.group(1)
                    m_title = re.search(r"^title:\s*(.+)$", fm, re.MULTILINE)
                    if m_title:
                        title = m_title.group(1).strip().strip('"').strip("'")
                    m_tags = re.search(r"^tags:\s*\[(.+?)\]", fm, re.MULTILINE)
                    if m_tags: tags = m_tags.group(1).strip()
                clean = self._clean_markdown(raw, title, tags)
                if len(clean) < 80:
                    skipped += 1
                    continue
                slug = Path(rel).stem
                uid = f"python/snippets/{slug}"
                records.append({
                    "uid": uid,
                    "path": uid,
                    "category": self.category,
                    "title": f"30s Python: {title}",
                    "keywords": self.extract_keywords(f"{title} {tags} python snippet", clean, max_words=40),
                    "content": clean,
                })
        records.sort(key=lambda r: r["title"])
        print(f"\n[*] Total: {len(records)} snippets válidos ({skipped} ignorados).")
        return self.save_canonical(records)
def run_converter():
    converter = ThirtySecondsConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Dionísio] `doxoade/commands/consult_systems/converters/typeshed_converter.py`
- **Complexity:** 27 | **Status:** stable
- **Functions:** run_converter, _detect_root_prefix, _format_stub_signature, _extract_from_pyi, convert, _arg

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import ast, io, sys, urllib.request, zipfile
from pathlib import Path
from typing import List, Dict, Any, Optional
_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path: sys.path.insert(0, str(_converters_dir))
try: from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError): from base_converter import BaseCanonicalConverter
class TypeshedConverter(BaseCanonicalConverter):
    category = "python_typeshed"
    canonical_filename = "typeshed_stdlib.jsonl"
    default_source_url = (
        "https://github.com/python/typeshed/archive/refs/heads/main.zip"
    )
    TARGET_DIR = "stdlib/"
    SKIP_TOKENS = ("__pycache__",)
    def _detect_root_prefix(self, names: List[str]) -> str:
        for n in names:
            parts = n.split("/", 1)
            if len(parts) == 2 and parts[1]: return parts[0] + "/"
        return ""
    @staticmethod
    def _format_stub_signature(node) -> str:
        if isinstance(node, ast.ClassDef):
            bases = ", ".join(ast.unparse(b) for b in node.bases)
            return f"class {node.name}({bases})" if bases else f"class {node.name}"
        args = node.args
        parts = []
        def _arg(a: ast.arg) -> str: return f"{a.arg}: {ast.unparse(a.annotation)}" if a.annotation else a.arg
        pos = [_arg(a) for a in args.posonlyargs]
        if pos:
            parts.extend(pos)
            parts.append("/")
        parts.extend(_arg(a) for a in args.args)
        if args.vararg: parts.append(f"*{_arg(args.vararg)}")
        elif args.kwonlyargs: parts.append("*")
        for a, default in zip(args.kwonlyargs, args.kw_defaults):
            if default is not None: parts.append(f"{_arg(a)} = {ast.unparse(default)}")
            else: parts.append(_arg(a))
        if args.kwarg: parts.append(f"**{_arg(args.kwarg)}")
        ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
        return f"def {node.name}({', '.join(parts)}){ret}"
    def _extract_from_pyi(self, source: str, rel_path: str) -> Optional[Dict[str, Any]]:
        try: tree = ast.parse(source)
        except SyntaxError: return None
        module_doc = (ast.get_docstring(tree) or "").strip()
        lines: List[str] = []
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                sig = self._format_stub_signature(node)
                doc = (ast.get_docstring(node) or "").strip()
                entry = f"
                if doc: entry += f"\n\n{doc.splitlines()[0]}"  
                lines.append(entry)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                sig = self._format_stub_signature(node)
                doc = (ast.get_docstring(node) or "").strip()
                entry = f"
                if doc: entry += f"\n\n{doc.splitlines()[0]}"
                lines.append(entry)
        if not lines and not module_doc: return None
        rel = rel_path.replace(".pyi", "")
        module_name = rel.replace("/", ".")
        if module_name.endswith(".__init__"): module_name = module_name[:-9]
        body_parts = [f"
        if module_doc: body_parts.extend([module_doc, ""])
        body_parts.append("
        body_parts.append("")
        body_parts.extend(lines)
        content = "\n\n".join(body_parts).strip()
        if len(content) < 60: return None
        slug = self.slugify(rel)
        uid = f"python/typeshed/{slug}"
        return {
            "uid": uid,
            "path": uid,
            "category": self.category,
            "title": f"Typeshed: {module_name}",
            "keywords": self.extract_keywords(module_name, content, max_words=40),
            "content": content,
        }
    def convert(self, source_url: Optional[str] = None) -> Path:
        url = source_url or self.default_source_url
        print(f"\n[*] 📥 Baixando ZIP do typeshed...")
        req = urllib.request.Request(
            url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (Typeshed)"}
        )
        with urllib.request.urlopen(req, timeout=180) as resp: zip_bytes = resp.read()
        print(f"[*] ZIP recebido ({len(zip_bytes) / (1024*1024):.2f} MB).")
        records: List[Dict[str, Any]] = []
        skipped = 0
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            all_names = zf.namelist()
            root = self._detect_root_prefix(all_names)
            print(f"[*] Prefixo raiz: {root!r}")
            for member in all_names:
                if not member.endswith(".pyi"): continue
                if not member.startswith(root): continue
                rel = member[len(root):]
                if not rel.startswith(self.TARGET_DIR): continue
                if any(tok in member for tok in self.SKIP_TOKENS): continue
                try: source = zf.read(member).decode("utf-8", errors="replace")
                except Exception:
                    skipped += 1
                    continue
                rec = self._extract_from_pyi(source, rel)
                if rec: records.append(rec)
                else: skipped += 1
                if len(records) % 50 == 0 and len(records) > 0: print(f"  ↳ {len(records)} módulos processados...")
        print(f"\n[*] Total: {len(records)} stubs válidos ({skipped} ignorados).")
        return self.save_canonical(records)
def run_converter():
    converter = TypeshedConverter()
    converter.convert()
if __name__ == "__main__": run_converter()
```

### ⚡ [Hades] `doxoade/commands/consult_systems/dataset_ingestor.py`
- **Complexity:** 16 | **Status:** stable
- **Functions:** __init__, _get_db_connection, _infer_schema, ingest, _process_and_index

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import json
import sqlite3
import urllib.request
from pathlib import Path
from typing import Dict, Any
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, DownloadColumn, TransferSpeedColumn
console = Console()
class DatasetIngestor:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
    def _get_db_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=60.0, isolation_level=None)
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA synchronous = OFF") 
        conn.execute("PRAGMA cache_size = -64000")
        return conn
    def _infer_schema(self, data: Dict[str, Any]) -> tuple[str, str]:
        title, content = "Unknown", ""
        if "instruction" in data:
            title = data.get("instruction", "Prompt")
            content = data.get("output", data.get("response", data.get("answer", "")))
        elif "question" in data:
            title = data.get("question", "Query")
            content = data.get("answer", data.get("solution", ""))
        elif "code" in data or "content" in data:
            title = data.get("filename", data.get("repo_name", "Snippet"))
            content = data.get("code", data.get("content", ""))
            if "docstring" in data: title = f"{title} - {data['docstring'].split(chr(10))[0][:50]}"
        else:
            for k, v in data.items():
                if isinstance(v, str) and len(v) > 50:
                    content = v
                    title = data.get("title", data.get("id", k))
                    break
        return str(title).strip(), str(content).strip()
    def ingest(self, source: str, dataset_name: str, limit: int = 0):
        path = Path(source)
        if path.exists() and path.is_file():
            console.print(f"[cyan]📂 Processando arquivo local:[/cyan] {path}")
            self._process_and_index(path, dataset_name, limit)
        else:
            console.print(f"[cyan]📥 Iniciando download de:[/cyan] {source}")
            req = urllib.request.Request(source, headers={'User-Agent': 'Doxoade-Ingestor/1.0'})
            temp_file = self.db_path.parent / f"temp_{dataset_name}.jsonl"
            try:
                with urllib.request.urlopen(req) as response, open(temp_file, 'wb') as out_file:
                    total_size = int(response.headers.get('Content-Length', 0))
                    with Progress(
                        SpinnerColumn(), TextColumn("[bold blue]{task.description}"),
                        BarColumn(), DownloadColumn(), TransferSpeedColumn()
                    ) as progress:
                        task = progress.add_task("Baixando dataset", total=total_size)
                        while True:
                            chunk = response.read(8192)
                            if not chunk: break
                            out_file.write(chunk)
                            progress.update(task, advance=len(chunk))
            except Exception as e:
                console.print(f"[red]❌ Falha no download: {e}[/red]")
                return
            self._process_and_index(temp_file, dataset_name, limit)
            if temp_file.exists(): temp_file.unlink() 
    def _process_and_index(self, file_path: Path, dataset_name: str, limit: int):
        console.print(f"[yellow]⚙️ Processando e indexando {dataset_name}...[/yellow]")
        conn = self._get_db_connection()
        cursor = conn.cursor()
        insert_stmt = "INSERT INTO docs_fts (path, title, content) VALUES (?, ?, ?)"
        batch = []
        batch_size = 2000
        total_indexed = 0
        skipped = 0
        try:
            conn.execute("BEGIN")
            with open(file_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    if limit > 0 and total_indexed >= limit: break
                    try:
                        data = json.loads(line)
                        if not isinstance(data, dict):
                            skipped += 1
                            continue
                        title, content = self._infer_schema(data)
                        if title and content:
                            path = f"{dataset_name}/entry_{line_num}"
                            batch.append((path, title, content))
                            if len(batch) >= batch_size:
                                cursor.executemany(insert_stmt, batch)
                                conn.commit()
                                batch = []
                                total_indexed += batch_size
                                console.print(f"  ↳ {total_indexed} registros indexados...", style="dim")
                    except json.JSONDecodeError:
                        skipped += 1
                        continue
            if batch:
                cursor.executemany(insert_stmt, batch)
                conn.commit()
                total_indexed += len(batch)
        except Exception as e:
            conn.execute("ROLLBACK")
            console.print(f"[red]❌ Erro durante a indexação: {e}[/red]")
        finally: conn.close()
        console.print(f"[green]✔ [HADES] Ingestão concluída! {total_indexed} registros adicionados. ({skipped} linhas inválidas ignoradas).[/green]")
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/diagnose/diagnose_bash_html.py`
- **Complexity:** 3 | **Status:** stable

```python
#!/usr/bin/env python3
import urllib.request
import re
from pathlib import Path
from bs4 import BeautifulSoup
url = "https://tiswww.case.edu/php/chet/bash/bash.html"
print(f"[*] Baixando {url}...")
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=30) as response: html = response.read().decode('utf-8')
print(f"[*] HTML baixado: {len(html)} bytes")
output_path = Path.home() / ".doxoade" / "debug" / "bash_manual_sample.html"
output_path.parent.mkdir(parents=True, exist_ok=True)
output_path.write_text(html, encoding='utf-8')
print(f"[*] Salvo em: {output_path}")
soup = BeautifulSoup(html, 'html.parser')
print("\n[*] Análise de Headers:")
headers = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
print(f"    Total de headers encontrados: {len(headers)}")
for i, h in enumerate(headers[:20], 1):
    text = h.get_text(strip=True)[:80]
    print(f"    {i}. <{h.name}> {text}")
print("\n[*] Procurando anchors com IDs numéricos (ex: SEC1, SEC2):")
anchors = soup.find_all('a', id=True)
numeric_anchors = [a for a in anchors if re.match(r'^SEC\d+', a.get('id', ''))]
print(f"    Encontrados: {len(numeric_anchors)}")
for a in numeric_anchors[:10]: print(f"    - {a.get('id')}: {a.get_text(strip=True)[:50]}")
print("\n[*] Procurando divs com classes relevantes:")
divs = soup.find_all('div', class_=True)
unique_classes = set()
for div in divs:
    classes = div.get('class', [])
    unique_classes.update(classes)
relevant = [c for c in unique_classes if any(kw in c.lower() for kw in ['section', 'chapter', 'content'])]
print(f"    Classes relevantes: {relevant[:10]}")
print("\n[*] Estatísticas de elementos:")
print(f"    Parágrafos: {len(soup.find_all('p'))}")
print(f"    Tabelas: {len(soup.find_all('table'))}")
print(f"    Códigos: {len(soup.find_all('code'))}")
print(f"    Pré: {len(soup.find_all('pre'))}")
print("\n[*] Amostra dos primeiros 2000 caracteres do HTML:")
print("=" * 80)
print(html[:2000])
print("=" * 80)
print("\n[*] Diagnóstico completo!")
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/difficulty_classifier.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** __init__, classify, _calculate_scores, _extract_technical_terms, get_confidence, get_detailed_analysis

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
from typing import Dict, List
import re
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
class DifficultyClassifier:
    INDICATORS: Dict[str, List[str]] = {
        'beginner': [
            'introdução', 'introduction', 'básico', 'basic', 'primeiros passos',
            'fundamentos', 'fundamentals', 'começar', 'getting started',
            'print', 'variável', 'variable', 'atribuição', 'assignment',
            'operador', 'operator', 'expressão', 'expression',
            'if', 'else', 'elif', 'for', 'while', 'loop',
            'função', 'function', 'def', 'parâmetro', 'parameter',
            'lista', 'list', 'dicionário', 'dict', 'tupla', 'tuple',
            'string', 'str', 'inteiro', 'int', 'float', 'boolean',
            'condicional', 'conditional', 'iteração', 'iteration',
            'entrada', 'input', 'saída', 'output',
            'exemplo simples', 'hello world', 'olá mundo',
            'tutorial básico', 'aprender python',
        ],
        'intermediate': [
            'decorador', 'decorator', '@', 'wrapper',
            'gerador', 'generator', 'yield', 'iterator',
            'context manager', 'with', 'contextlib',
            'exceção', 'exception', 'try', 'except', 'finally',
            'classe', 'class', 'objeto', 'object', 'self',
            'herança', 'inheritance', 'polimorfismo', 'polymorphism',
            'encapsulamento', 'encapsulation',
            'módulo', 'module', 'pacote', 'package', 'import',
            'arquivo', 'file', 'open', 'read', 'write',
            'expressão regular', 'regex', 'pattern',
            'compreensão', 'comprehension', 'list comprehension',
            'lambda', 'função anônima',
            'closure', 'escopo', 'scope',
            'os', 'sys', 'json', 'pickle', 'datetime',
            'collections', 'itertools', 'functools',
            'design pattern', 'padrão de projeto',
            'boas práticas', 'best practices',
            'refatoração', 'refactoring',
            'testes', 'testing', 'pytest', 'unittest',
        ],
        'advanced': [
            'metaclass', 'metaclasse', 'type',
            'descriptor', 'descritor', '__get__', '__set__',
            'property', '@property', 'getter', 'setter',
            'staticmethod', 'classmethod',
            'magic method', 'dunder', '__init__', '__new__',
            '__enter__', '__exit__', '__call__',
            'async', 'await', 'asyncio', 'coroutine',
            'threading', 'multiprocessing', 'concorrente',
            'event loop', 'task', 'gather',
            'gil', 'global interpreter lock',
            'race condition', 'deadlock', 'lock', 'mutex',
            'otimização', 'optimization', 'performance',
            'profiling', 'benchmark', 'timeit',
            'memory management', 'gerenciamento de memória',
            'garbage collection', 'coleta de lixo',
            'cython', 'c-extension', 'ctypes',
            'arquitetura', 'architecture',
            'microserviço', 'microservice',
            'cqrs', 'event sourcing', 'message bus',
            'dependency injection', 'injeção de dependência',
            'singleton', 'factory', 'observer',
            'type hints', 'typing', 'protocol', 'generic',
            'typevar', 'parametrized',
            'mypy', 'static typing',
            'bytecode', 'dis', 'ast', 'abstract syntax tree',
            'interpreter', 'interpretador',
            'c-api', 'python/c api',
            'extension module',
            'segurança', 'security', 'vulnerabilidade',
            'criptografia', 'cryptography',
            'machine learning', 'aprendizado de máquina',
            'data science', 'ciência de dados',
            'pandas', 'numpy', 'scikit-learn',
        ],
    }
    THRESHOLDS: Dict[str, int] = {
        'beginner': 0,
        'intermediate': 3,
        'advanced': 8,
    }
    def __init__(self): self._indicators_loaded = True
    def classify(self, content: str) -> str:
        if not content or not content.strip(): return 'beginner'
        scores = self._calculate_scores(content)
        max_level = max(scores, key=scores.get)
        if scores['advanced'] >= self.THRESHOLDS['advanced']: return 'advanced'
        elif scores['intermediate'] >= self.THRESHOLDS['intermediate']: return 'intermediate'
        else: return 'beginner'
    def _calculate_scores(self, content: str) -> Dict[str, int]:
        content_lower = content.lower()
        scores = {level: 0 for level in self.INDICATORS}
        for level, indicators in self.INDICATORS.items():
            for indicator in indicators:
                count = content_lower.count(indicator.lower())
                scores[level] += count
        return scores
    def _extract_technical_terms(self, content: str) -> List[str]:
        terms = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]{2,}\b', content)
        stopwords = {
            'def', 'class', 'import', 'from', 'return', 'self', 'true', 'false',
            'none', 'and', 'for', 'in', 'with', 'open', 'try', 'except', 'pass',
            'if', 'else', 'elif', 'while', 'break', 'continue', 'lambda',
        }
        unique_terms = []
        for term in terms:
            if term.lower() not in stopwords and term not in unique_terms: unique_terms.append(term)
        return unique_terms[:50]  
    def get_confidence(self, content: str) -> float:
        scores = self._calculate_scores(content)
        total_score = sum(scores.values())
        if total_score == 0: return 0.0
        max_score = max(scores.values())
        confidence = max_score / total_score
        return round(confidence, 2)
    def get_detailed_analysis(self, content: str) -> Dict[str, any]:
        scores = self._calculate_scores(content)
        level = self.classify(content)
        confidence = self.get_confidence(content)
        terms = self._extract_technical_terms(content)
        return {
            'level': level,
            'scores': scores,
            'confidence': confidence,
            'technical_terms': terms[:20],  
            'total_indicators_found': sum(scores.values()),
        }
if __name__ == "__main__":
    print("📊 DifficultyClassifier — Implementação da Fase 1")
    print("=" * 60)
    classifier = DifficultyClassifier()
    basic_content = """
    Introdução ao Python
    Neste tutorial vamos aprender os fundamentos do Python.
    Variáveis, tipos de dados, operadores.
    Como usar if, else, for, while.
    Funções básicas com def.
    Listas, dicionários, tuplas.
    Decoradores em Python
    Um decorator é uma função que envolve outra função.
    Usamos @ para aplicar decoradores.
    Geradores com yield e next.
    Context managers com with e contextlib.
    Tratamento de exceções com try, except, finally.
    Classes, herança, polimorfismo.
    Módulos e pacotes, import.
    Metaclasses e Descritores em Python
    Metaclasses permitem controlar a criação de classes.
    Descritores com __get__, __set__, __delete__.
    Async/await com asyncio, coroutines, event loop.
    Threading, multiprocessing, GIL.
    Otimização de performance, profiling, cython.
    Type hints avançados com Protocol, Generic, TypeVar.
    Bytecode, AST, C-API.
    """
    level = classifier.classify(advanced_content)
    confidence = classifier.get_confidence(advanced_content)
    print(f"\n📕 Conteúdo avançado:")
    print(f"   Nível: {level}")
    print(f"   Confiança: {confidence}")
    print(f"\n🔍 Análise detalhada do conteúdo avançado:")
    analysis = classifier.get_detailed_analysis(advanced_content)
    print(f"   Nível: {analysis['level']}")
    print(f"   Scores: {analysis['scores']}")
    print(f"   Confiança: {analysis['confidence']}")
    print(f"   Indicadores encontrados: {analysis['total_indicators_found']}")
    print(f"   Termos técnicos: {analysis['technical_terms'][:10]}...")
    print("\n" + "=" * 60)
    print("✅ DifficultyClassifier funcional — pronto para integração!")
```

### ⚡ [Hades] `doxoade/commands/consult_systems/doc_indexer.py`
- **Complexity:** 54 | **Status:** stable
- **Functions:** _fix_mojibake, _strip_sphinx_permalink_paragraphs, _strip_span_artifacts, _ensure_header_spacing, _clean_cpython_markdown, _clean_inline_code, __init__, _warmup_cache, _get_relation_graph, _get_taxonomy_builder, _get_word_tree, _get_db_connection, init_db, search_with_related, get_term_relations, get_term_suggestions, find_python_docs, extract_text_from_html, html_to_markdown, _isolate_sphinx_body, search, _search_direct, get_cache_stats, list_docs_by_prefix, read_doc_as_markdown, build_index, _commit_batch, _save_code
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

````python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import json
import sqlite3
import re
import html as html_lib
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
RE_STRIP_BLOCKS = re.compile(
    r'<(?:script|style|nav|header|footer|svg|aside|'
    r'div[^>]*class="[^"]*(?:sidebar|drawer|toc|navigation)[^"]*")'
    r'[^>]*>.*?</(?:script|style|nav|header|footer|svg|aside|div)>',
    flags=re.DOTALL | re.IGNORECASE
)
RE_TAGS = re.compile(r'<[^>]+>')
RE_TITLE = re.compile(r'<title>(.*?)</title>', flags=re.DOTALL | re.IGNORECASE)
RE_SPACES = re.compile(r'\s+')
RE_CODE_BLOCK = re.compile(r'<pre[^>]*><code[^>]*>(.*?)</code></pre>', flags=re.DOTALL | re.IGNORECASE)
RE_PRE_BLOCK = re.compile(r'<pre[^>]*>(.*?)</pre>', flags=re.DOTALL | re.IGNORECASE)
RE_INLINE_CODE = re.compile(r'<code[^>]*>(.*?)</code>', flags=re.DOTALL | re.IGNORECASE)
RE_H1 = re.compile(r'<h1[^>]*>(.*?)</h1>', flags=re.DOTALL | re.IGNORECASE)
RE_H2 = re.compile(r'<h2[^>]*>(.*?)</h2>', flags=re.DOTALL | re.IGNORECASE)
RE_H3 = re.compile(r'<h3[^>]*>(.*?)</h3>', flags=re.DOTALL | re.IGNORECASE)
RE_P = re.compile(r'<p[^>]*>(.*?)</p>', flags=re.DOTALL | re.IGNORECASE)
RE_LI = re.compile(r'<li[^>]*>(.*?)</li>', flags=re.DOTALL | re.IGNORECASE)
_MOJIBAKE_MAP = {
    "\u00e2\u20ac\u2122": "\u2019",
    "\u00e2\u20ac\u02dc": "\u2018",
    "\u00e2\u20ac\u0153": "\u201c",
    "\u00e2\u20ac\u009d": "\u201d",
    "\u00e2\u20ac\u201d": "\u2014",
    "\u00e2\u20ac\u201c": "\u2013",
    "\u00c2\u00b6": "\u00b6",
    "\u00c2\u00a7": "\u00a7",
    "\u00c2\u00a9": "\u00a9",
    "\u00c2\u00ae": "\u00ae",
    "\u00c2\u00b7": "\u00b7",
    "\u00e2\u20ac\u00a6": "\u2026",
    "\u00e2\u2030\u00a5": "\u2265",
    "\u00e2\u2030\u00a4": "\u2264",
    "\u00e2\u2030\u00a0": "\u2260",
}
def _fix_mojibake(text: str) -> str:
    for bad, good in _MOJIBAKE_MAP.items(): text = text.replace(bad, good)
    return text
def _strip_sphinx_permalink_paragraphs(text: str) -> str:
    return re.sub(r"[ \t]*\u00b6[ \t]*$", "", text, flags=re.MULTILINE)
def _strip_span_artifacts(text: str) -> str:
    text = re.sub(r"`[ \t]+([^`\n]+?)[ \t]+`", r"`\1`", text)
    text = re.sub(r"``([^`\n]+?)``", r"`\1`", text)
    out_lines = []
    in_fence = False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out_lines.append(line)
            continue
        if in_fence:
            out_lines.append(line)
            continue
        parts = line.split("`")
        for i in range(len(parts)):
            if i % 2 == 0: parts[i] = re.sub(r"[ \t]{2,}", " ", parts[i])
        out_lines.append("`".join(parts))
    return "\n".join(out_lines)
def _ensure_header_spacing(text: str) -> str:
    text = re.sub(r"\n{2,}(
    text = re.sub(r"(
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text
def _clean_cpython_markdown(text: str) -> str:
    text = _fix_mojibake(text)
    text = _strip_sphinx_permalink_paragraphs(text)
    text = _strip_span_artifacts(text)
    text = _ensure_header_spacing(text)
    return text.strip()
def _clean_inline_code(match: "re.Match") -> str:
    inner = match.group(1)
    inner = re.sub(r"<span[^>]*>(.*?)</span>", r"\1", inner, flags=re.DOTALL)
    inner = re.sub(r"<[^>]+>", "", inner)
    inner = html_lib.unescape(inner).strip()
    if not inner: return ""
    return f"`{inner}`"
class DocIndexer:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or (Path.home() / ".doxoade" / "consult_docs_fts5.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.console = Console()
        self._search_cache: Dict[str, List[Tuple[str, str, str]]] = {}
        self._cache_max_size = 100  
        self._cache_hits = 0
        self._cache_misses = 0
        self._warmup_cache()
        self._relation_graph = None
        self._taxonomy_builder = None
        self._word_tree = None
    def _warmup_cache(self) -> None:
        if not self.db_path.exists(): return
        warmup_queries = [
            "asyncio", "decorator", "type hints", "PEP 8",
            "list comprehension", "context manager", "metaclass",
            "generator", "exception", "dataclass", "typing",
            "binary search", "binary tree", "hash", "git",
            "pytest", "click", "rich", "sqlite3", "json"
        ]
        for query in warmup_queries:
            try:
                self._search_direct(query, limit=25)
            except Exception: pass  
    def _get_relation_graph(self):
        if self._relation_graph is None:
            try:
                from .relation_graph import RelationGraph
                self._relation_graph = RelationGraph()
            except ImportError: self._relation_graph = None
        return self._relation_graph
    def _get_taxonomy_builder(self):
        if self._taxonomy_builder is None:
            try:
                from .taxonomy_builder import TaxonomyBuilder
                self._taxonomy_builder = TaxonomyBuilder()
                self._taxonomy_builder.build_from_docs_db(self.db_path)
            except ImportError: self._taxonomy_builder = None
        return self._taxonomy_builder
    def _get_word_tree(self):
        if self._word_tree is None:
            try:
                from .word_tree import WordTree
                self._word_tree = WordTree()
                self._word_tree.build_from_graph_db()
            except ImportError: self._word_tree = None
        return self._word_tree
    def _get_db_connection(self, bulk_mode: bool = False) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=60.0, isolation_level=None)
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA temp_store = MEMORY;")
        conn.execute("PRAGMA cache_size = -64000;")
        if bulk_mode: conn.execute("PRAGMA synchronous = OFF;")
        else: conn.execute("PRAGMA synchronous = NORMAL;")
        return conn
    def init_db(self, drop_existing: bool = False):
        conn = self._get_db_connection(bulk_mode=False)
        try:
            conn.execute("BEGIN IMMEDIATE;")
            cursor = conn.cursor()
            if drop_existing:
                conn.execute("DROP TABLE IF EXISTS docs_fts;")
                conn.execute("DROP TABLE IF EXISTS docs;")
                conn.execute("DROP TABLE IF EXISTS doc_metadata;")
            else:
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='docs';")
                if cursor.fetchone():
                    cursor.execute("PRAGMA table_info(docs);")
                    cols = [r[1] for r in cursor.fetchall()]
                    if "path" not in cols or "content" not in cols: conn.execute("DROP TABLE docs;")
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='docs_fts';")
            if cursor.fetchone():
                cursor.execute("PRAGMA table_info(docs_fts);")
                cols = [r[1] for r in cursor.fetchall()]
                if "keywords" not in cols or "path" not in cols: conn.execute("DROP TABLE docs_fts;")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS docs (
                    path TEXT PRIMARY KEY,
                    category TEXT,
                    title TEXT,
                    keywords TEXT,
                    content TEXT
                );
                CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(
                    path UNINDEXED,
                    title,
                    keywords,
                    content,
                    tokenize='porter unicode61'
                );
                CREATE TABLE IF NOT EXISTS doc_metadata (
                    path TEXT PRIMARY KEY,
                    last_modified REAL
                );
                SELECT
                    path,
                    title,
                    snippet(docs_fts, 3, '\x02', '\x03', '...', 18) as snippet
                FROM docs_fts
                WHERE docs_fts MATCH ?
                ORDER BY
                    CASE
                        WHEN path LIKE 'python/peps/%' THEN 0
                        WHEN path LIKE 'python/cheatsheet/%' THEN 0
                        WHEN path LIKE 'python/basic/%' THEN 0
                        WHEN path LIKE 'python/algorithms/%' THEN 0
                        WHEN path LIKE 'python/patterns/%' THEN 0
                        WHEN path LIKE 'python/ecosystem/%' THEN 0
                        WHEN path LIKE 'python/architecture/%' THEN 0
                        WHEN path LIKE 'python/automation/%' THEN 0
                        WHEN path LIKE 'python/snippets/%' THEN 0
                        WHEN path LIKE 'python/typeshed/%' THEN 1
                        -- 🆕 BOOST PARA CAMADA 1 (ERROS CLÁSSICOS PEDAGÓGICOS)
                        WHEN path LIKE 'c/errors/classic/%' THEN 0
                        WHEN path LIKE 'c/errors/linker/%' THEN 0
                        WHEN path LIKE 'c/errors/runtime/%' THEN 0
                        WHEN path LIKE 'python/errors/classic/%' THEN 0
                        WHEN path LIKE 'tutorial/%' THEN 2
                        WHEN path LIKE 'library/%' THEN 2
                        WHEN path LIKE 'howto/%' THEN 2
                        WHEN path LIKE 'reference/%' THEN 3
                        WHEN path LIKE 'c-api/%' THEN 3
                        WHEN path LIKE 'whatsnew/%' THEN 2
                        WHEN path LIKE 'deprecations%' THEN 2
                        WHEN path LIKE 'using/%' THEN 8
                        WHEN path LIKE 'faq/%' THEN 6
                        ELSE 7
                    END,
                    rank
                LIMIT ?;
            """
            try:
                cursor.execute(sql, (fts_query, limit))
                return cursor.fetchall()
            except sqlite3.OperationalError:
                try:
                    cursor.execute(sql, (f'"{clean_q}"', limit))
                    return cursor.fetchall()
                except Exception: return []
        finally: conn.close()
    def get_cache_stats(self) -> Dict[str, Any]:
        total_requests = self._cache_hits + self._cache_misses
        hit_rate = (self._cache_hits / total_requests * 100) if total_requests > 0 else 0
        return {
            "cache_size": len(self._search_cache),
            "cache_max": self._cache_max_size,
            "hits": self._cache_hits,
            "misses": self._cache_misses,
            "hit_rate": round(hit_rate, 2),
        }
    def list_docs_by_prefix(self, prefix: str = "", limit: int = 100) -> List[Tuple[str, str]]:
        conn = self._get_db_connection()
        cursor = conn.cursor()
        if prefix:
                cursor.execute(
                "SELECT path, title FROM docs WHERE path LIKE ? ORDER BY path LIMIT ?;",
                (f"{prefix}%", limit)
                )
        else:
                cursor.execute(
                "SELECT path, title FROM docs ORDER BY path LIMIT ?;",
                (limit,)
                )
        results = cursor.fetchall()
        conn.close()
        return results
    def read_doc_as_markdown(self, path_or_query: str) -> Optional[str]:
        clean_path = path_or_query.strip().strip("'\"")
        if self.db_path.exists():
            try:
                conn = self._get_db_connection(bulk_mode=False)
                row = conn.execute(
                    "SELECT title, content FROM docs WHERE path = ? LIMIT 1;", (clean_path,)
                ).fetchone()
                if not row:
                    row = conn.execute(
                        "SELECT title, content FROM docs WHERE path LIKE ? OR title LIKE ? LIMIT 1;",
                        (f"%{clean_path}%", f"%{clean_path}%")
                    ).fetchone()
                conn.close()
                if row and row[1]:
                    title, content = row
                    if content.strip().startswith("
                        return content
                    return f"
            except Exception: pass
        docs_dir = self.find_python_docs()
        target = Path(clean_path)
        if not target.is_absolute() and docs_dir: target = docs_dir / clean_path
        if target.exists() and target.is_file():
            raw_html = target.read_text(encoding="utf-8", errors="ignore")
            return self.html_to_markdown(raw_html, title_fallback=target.stem)
        return None
    def build_index(self, force: bool = False):
        self.console.print(f"[bold cyan]🗃️ [HADES] Inicializando Motor de Indexação Unificado...[/bold cyan]")
        self.init_db(drop_existing=force)
        docs_dir = self.find_python_docs()
        html_indexed = 0
        if docs_dir and docs_dir.exists():
            self.console.print(f"  [green]✔ Docs oficiais CPython localizados:[/green] [cyan]{docs_dir}[/cyan]")
            all_html = list(docs_dir.rglob("*.html"))
            conn = self._get_db_connection(bulk_mode=False)
            cursor = conn.cursor()
            cursor.execute("SELECT path, last_modified FROM doc_metadata;")
            existing_meta = dict(cursor.fetchall()) if not force else {}
            conn.close()
            pending_files: List[Tuple[Path, str, float]] = []
            for hf in all_html:
                rel = str(hf.relative_to(docs_dir)).replace("\\", "/")
                try:
                    mtime = hf.stat().st_mtime
                    if not force and rel in existing_meta and existing_meta[rel] == mtime: continue
                    pending_files.append((hf, rel, mtime))
                except OSError: continue
            if pending_files:
                self.console.print(f"  📚 Indexando [bold]{len(pending_files)}[/bold] arquivos HTML CPython...")
                db_conn = self._get_db_connection(bulk_mode=True)
                try:
                    batch_docs = []
                    batch_fts = []
                    batch_meta = []
                    batch_size = 100
                    with Progress(
                        SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                        BarColumn(), TaskProgressColumn(), console=self.console
                    ) as progress:
                        task = progress.add_task("CPython HTMLs...", total=len(pending_files))
                        for fp, rel_path, mtime in pending_files:
                            title, text, kw = self.extract_text_from_html(fp)
                            raw_html = fp.read_text(encoding="utf-8", errors="ignore")
                            md_content = self.html_to_markdown(raw_html, title_fallback=title)
                            batch_docs.append((rel_path, "cpython_stdlib", title, kw, md_content))
                            batch_fts.append((rel_path, title, kw, text))
                            batch_meta.append((rel_path, mtime))
                            if len(batch_docs) >= batch_size:
                                self._commit_batch(db_conn, batch_docs, batch_fts, batch_meta)
                                html_indexed += len(batch_docs)
                                progress.update(task, advance=len(batch_docs))
                                batch_docs, batch_fts, batch_meta = [], [], []
                        if batch_docs:
                            self._commit_batch(db_conn, batch_docs, batch_fts, batch_meta)
                            html_indexed += len(batch_docs)
                            progress.update(task, advance=len(batch_docs))
                finally: db_conn.close()
            else: self.console.print("  [dim green]✔ Partição HTML CPython já está atualizada.[/dim green]")
        else: self.console.print("  [yellow]⚠ Pasta de HTML Docs do CPython não encontrada no ambiente.[/yellow]")
        canonical_dir = Path.home() / ".doxoade" / "consult" / "canonical"
        canonical_dir.mkdir(parents=True, exist_ok=True)
        jsonl_files = sorted(canonical_dir.glob("*.jsonl"))
        total_canonical_records = 0
        if jsonl_files:
            db_conn = self._get_db_connection(bulk_mode=True)
            cursor = db_conn.cursor()
            try:
                db_conn.execute("BEGIN IMMEDIATE;")
                for jf in jsonl_files:
                    b_docs, b_fts = [], []
                    self.console.print(f"  📖 Ingerindo Acervo Canônico: [cyan]{jf.name}[/cyan]...")
                    with open(jf, "r", encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            if line:
                                try:
                                    r = json.loads(line)
                                    path = r.get("path") or r.get("uid", "")
                                    cat = r.get("category", jf.stem)
                                    title = r.get("title", "")
                                    kw = r.get("keywords", "")
                                    content = r.get("content", "")
                                    b_docs.append((path, cat, title, kw, content))
                                    b_fts.append((path, title, kw, content))
                                except Exception: continue
                    if b_docs:
                        cat_clean = b_docs[0][1]
                        paths_to_delete = [r[0] for r in cursor.execute("SELECT path FROM docs WHERE category = ?;", (cat_clean,)).fetchall()]
                        for p in paths_to_delete: cursor.execute("DELETE FROM docs_fts WHERE path = ?;", (p,))
                        cursor.execute("DELETE FROM docs WHERE category = ?;", (cat_clean,))
                        cursor.executemany("INSERT OR REPLACE INTO docs VALUES (?, ?, ?, ?, ?);", b_docs)
                        cursor.executemany("INSERT INTO docs_fts VALUES (?, ?, ?, ?);", b_fts)
                        total_canonical_records += len(b_docs)
                db_conn.execute("COMMIT;")
            except Exception as e:
                db_conn.execute("ROLLBACK;")
                self.console.print(f"  [red]✘ Erro ao indexar acervos canônicos: {e}[/red]")
            finally: db_conn.close()
        self.console.print("  [dim cyan]⚡ Otimizando índices FTS5 no Hades...[/dim cyan]")
        conn = self._get_db_connection(bulk_mode=False)
        try:
            conn.execute("INSERT INTO docs_fts(docs_fts) VALUES('optimize');")
            cursor = conn.cursor()
            cursor.execute("SELECT count(*) FROM docs;")
            total_records = cursor.fetchone()[0]
        finally: conn.close()
        db_size_mb = self.db_path.stat().st_size / (1024 * 1024)
        self.console.print(f"\n[green bold]✔ [HADES] Base Unificada Concluída com Sucesso![/green bold]")
        self.console.print(f"  • CPython HTML Docs:   [bold white]{html_indexed}[/bold white] adicionados")
        self.console.print(f"  • Acervos Canônicos:   [bold white]{total_canonical_records}[/bold white] adicionados")
        self.console.print(f"  • Total no Banco:       [bold green]{total_records}[/bold green] documentos disponíveis")
        self.console.print(f"  • Tamanho no Disco:     [bold cyan]{db_size_mb:.2f} MB[/bold cyan]\n")
    def _commit_batch(self, conn: sqlite3.Connection, b_docs, b_fts, b_meta):
        cursor = conn.cursor()
        cursor.execute("BEGIN IMMEDIATE;")
        try:
            cursor.executemany("INSERT OR REPLACE INTO docs VALUES (?, ?, ?, ?, ?);", b_docs)
            cursor.executemany("INSERT INTO docs_fts VALUES (?, ?, ?, ?);", b_fts)
            cursor.executemany("INSERT OR REPLACE INTO doc_metadata VALUES (?, ?);", b_meta)
            cursor.execute("COMMIT;")
        except Exception:
            cursor.execute("ROLLBACK;")
            raise
````

### ⚡ [Hades] `doxoade/commands/consult_systems/learn_audit.py`
- **Complexity:** 55 | **Status:** stable
- **Functions:** __init__, _connect_docs, _connect_graph, divergence, islands, blobs, orphan_keywords, stats, run_full_audit, render_report
- **⚠️ Technical Debt:** 0 tags, 4 ProDeNov violations

```python
from __future__ import annotations
import os
import sys
import sqlite3
import json
import time
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple, Set
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
try: from .difficulty_classifier import DifficultyClassifier
except ImportError:
    try: from difficulty_classifier import DifficultyClassifier
    except ImportError: DifficultyClassifier = None
try:
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
    from rich.console import Console
    HAS_RICH = True
except ImportError: HAS_RICH = False
BLOB_SIZE_THRESHOLD = 8 * 1024
ISLAND_MIN_KEYWORDS = 3
class LearnAudit:
    def __init__(
        self,
        docs_db_path: Optional[Path] = None,
        graph_db_path: Optional[Path] = None,
    ):
        self.docs_db_path = docs_db_path or (
            Path.home() / ".doxoade" / "consult_docs_fts5.db"
        )
        self.graph_db_path = graph_db_path or (
            Path.home() / ".doxoade" / "consult_graph.db"
        )
        self._classifier = DifficultyClassifier() if DifficultyClassifier else None
    def _connect_docs(self) -> Optional[sqlite3.Connection]:
        if not self.docs_db_path.exists(): return None
        try:
            conn = sqlite3.connect(str(self.docs_db_path), timeout=30.0)
            conn.execute("PRAGMA journal_mode = WAL;")
            return conn
        except Exception: return None
    def _connect_graph(self) -> Optional[sqlite3.Connection]:
        if not self.graph_db_path.exists(): return None
        try:
            conn = sqlite3.connect(str(self.graph_db_path), timeout=30.0)
            return conn
        except Exception: return None
    def divergence(self, limit: int = 50) -> List[Dict[str, Any]]:
        conn = self._connect_docs()
        if not conn: return []
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT path, title, content FROM docs;")
            docs = cursor.fetchall()
            divergences = []
            if HAS_RICH and len(docs) > 100:
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    BarColumn(),
                    TaskProgressColumn(),
                    console=Console()
                ) as progress:
                    task = progress.add_task("🔍 Detectando divergências...", total=len(docs))
                    for path, title, content in docs:
                        progress.update(task, advance=1)
                        if not content: continue
                        classified_as = self._classifier.classify(f"{title or ''} {content}") if self._classifier else 'beginner'
                        path_lower = path.lower()
                        if 'basic' in path_lower or 'beginner' in path_lower: path_hint = 'beginner'
                        elif 'advanced' in path_lower: path_hint = 'advanced'
                        elif 'errors/classic' in path_lower: path_hint = 'beginner'
                        else: path_hint = 'intermediate'
                        is_divergent = False
                        if path_hint == 'beginner' and classified_as == 'advanced': is_divergent = True
                        elif path_hint == 'advanced' and classified_as == 'beginner': is_divergent = True
                        elif 'errors/classic' in path_lower and classified_as == 'advanced': is_divergent = True
                        if is_divergent:
                            confidence = self._classifier.get_confidence(f"{title or ''} {content}") if self._classifier else 0.0
                            divergences.append({
                                'path': path,
                                'title': title,
                                'path_hint': path_hint,
                                'classified_as': classified_as,
                                'confidence': confidence
                            })
            else:
                for path, title, content in docs:
                    if not content: continue
                    classified_as = self._classifier.classify(f"{title or ''} {content}") if self._classifier else 'beginner'
                    path_lower = path.lower()
                    if 'basic' in path_lower or 'beginner' in path_lower: path_hint = 'beginner'
                    elif 'advanced' in path_lower: path_hint = 'advanced'
                    elif 'errors/classic' in path_lower: path_hint = 'beginner'
                    else: path_hint = 'intermediate'
                    is_divergent = False
                    if path_hint == 'beginner' and classified_as == 'advanced': is_divergent = True
                    elif path_hint == 'advanced' and classified_as == 'beginner': is_divergent = True
                    elif 'errors/classic' in path_lower and classified_as == 'advanced': is_divergent = True
                    if is_divergent:
                        confidence = self._classifier.get_confidence(f"{title or ''} {content}") if self._classifier else 0.0
                        divergences.append({
                            'path': path,
                            'title': title,
                            'path_hint': path_hint,
                            'classified_as': classified_as,
                            'confidence': confidence
                        })
            divergences.sort(key=lambda x: x['confidence'], reverse=True)
            return divergences[:limit]
        finally: conn.close()
    def islands(self, min_keywords: int = ISLAND_MIN_KEYWORDS) -> List[Dict[str, Any]]:
        conn_docs = self._connect_docs()
        conn_graph = self._connect_graph()
        if not conn_docs or not conn_graph: return []
        try:
            cursor_docs = conn_docs.cursor()
            cursor_docs.execute("SELECT path, title, category, keywords FROM docs;")
            all_docs = cursor_docs.fetchall()
            cursor_graph = conn_graph.cursor()
            try:
                cursor_graph.execute("""
                    SELECT DISTINCT path_a FROM doc_similarity
                    UNION
                    SELECT DISTINCT path_b FROM doc_similarity;
                SELECT category, COUNT(*) as count
                FROM docs
                WHERE category IS NOT NULL
                GROUP BY category
                ORDER BY count DESC
                LIMIT 20;
                    SELECT difficulty, COUNT(*) as count
                    FROM docs
                    WHERE difficulty IS NOT NULL
                    GROUP BY difficulty
                    ORDER BY count DESC;
                """)
                difficulties = {row[0]: row[1] for row in cursor.fetchall()}
            cursor.execute("SELECT AVG(LENGTH(content)) FROM docs;")
            avg_size = cursor.fetchone()[0] or 0
            return {
                'total_docs': total_docs,
                'total_fts': total_fts,
                'categories': categories,
                'difficulties': difficulties,
                'avg_size': int(avg_size)
            }
        finally: conn.close()
    def run_full_audit(self) -> Dict[str, Any]:
        return {
            'divergence': self.divergence(limit=20),
            'islands': self.islands(),
            'blobs': self.blobs(),
            'stats': self.stats(),
            'timestamp': time.time()
        }
    def render_report(self, audit_result: Dict[str, Any]) -> str:
        lines = []
        lines.append("=" * 70)
        lines.append("🔍 RELATÓRIO DE AUDITORIA DO ACERVO")
        lines.append("=" * 70)
        stats = audit_result.get('stats', {})
        lines.append(f"\n📊 ESTATÍSTICAS GERAIS")
        lines.append(f"  • Total de documentos: {stats.get('total_docs', 0):,}")
        lines.append(f"  • Registros FTS5: {stats.get('total_fts', 0):,}")
        lines.append(f"  • Tamanho médio: {stats.get('avg_size', 0):,} bytes")
        divergences = audit_result.get('divergence', [])
        lines.append(f"\n⚠️  DIVERGÊNCIAS (path vs difficulty): {len(divergences)}")
        if divergences:
            for div in divergences[:10]:
                lines.append(f"  • {div['path']}")
                lines.append(f"    Path hint: {div['path_hint']} → Classified: {div['classified_as']} (conf: {div['confidence']:.2f})")
        islands = audit_result.get('islands', [])
        lines.append(f"\n🏝️  ILHAS (docs sem arestas): {len(islands)}")
        if islands:
            for island in islands[:10]: lines.append(f"  • {island['path']} ({island['keywords_count']} keywords)")
        blobs = audit_result.get('blobs', [])
        lines.append(f"\n📦 BLOBS (docs > 8KB): {len(blobs)}")
        if blobs:
            for blob in blobs[:10]:
                size_kb = blob['size_bytes'] / 1024
                lines.append(f"  • {blob['path']} ({size_kb:.1f} KB, {blob['heading_count']} headings)")
        lines.append("\n" + "=" * 70)
        return "\n".join(lines)
if __name__ == "__main__":
    print("🔍 LearnAudit — Implementação da Fase 1 (Consult Pedagógico)")
    print("=" * 70)
    la = LearnAudit()
    print(f"✓ LearnAudit instanciado")
    print(f"  Docs DB:   {la.docs_db_path}")
    print(f"  Graph DB:  {la.graph_db_path}")
    print(f"  Classifier: {'✓' if la._classifier else '✗ (indisponível)'}")
    divs = la.divergence(limit=5)
    print(f"✓ divergence(): {len(divs)} divergências detectadas")
    isls = la.islands()
    print(f"✓ islands(): {len(isls)} ilhas detectadas")
    bls = la.blobs()
    print(f"✓ blobs(): {len(bls)} blobs detectados")
    stats = la.stats()
    print(f"✓ stats(): {stats.get('total_docs', 0)} docs totais")
    print("=" * 70)
    print("✅ LearnAudit funcional — pronto para integração!")
```

### ⚡ [Zeus] `doxoade/commands/consult_systems/learn_cli.py`
- **Complexity:** 29 | **Status:** stable
- **Functions:** register_learn_commands, cmd_audit, cmd_where, cmd_next, cmd_node, cmd_activity, cmd_complete, render_divergence_table, render_islands_table, render_blobs_table, render_state_panel, render_next_nodes_table, render_activity_timeline

```python
from __future__ import annotations
import os
import sys
from pathlib import Path
from typing import Optional
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
try: import click
except ImportError:
    print("❌ Erro: click não instalado. Execute: pip install click")
    sys.exit(1)
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
except ImportError:
    print("❌ Erro: rich não instalado. Execute: pip install rich")
    sys.exit(1)
console = Console()
def register_learn_commands(consult_group) -> None: pass
def cmd_audit(divergence: bool, islands: bool, blob: bool, full: bool) -> None:
    from .learn_audit import LearnAudit
    auditor = LearnAudit()
    if full or (not divergence and not islands and not blob):
        result = auditor.run_full_audit()
        report = auditor.render_report(result)
        console.print(report)
        return
    if divergence:
        divs = auditor.divergence(limit=20)
        render_divergence_table(divs)
    if islands:
        isls = auditor.islands()
        render_islands_table(isls)
    if blob:
        bls = auditor.blobs()
        render_blobs_table(bls)
def cmd_where() -> None:
    from .learn_events import LearnEvents
    from .learn_map import LearnMap
    events = LearnEvents()
    state = events.derive_state()
    if state["total_events"] == 0:
        console.print("[yellow]⚠️  Nenhum evento de aprendizado registrado ainda.[/yellow]")
        console.print("[dim]Comece a usar 'doxoade consult search' e 'doxoade consult read' para construir seu histórico.[/dim]")
        return
    console.print(f"\n[bold cyan]📍 Seu Progresso Atual[/bold cyan]")
    console.print(f"  • Via: [bold]{state['current_via']}[/bold] | Nível: [bold]{state['current_nivel']}[/bold]")
    if state["completed_nodes"]: console.print(f"  • [green]✓ Concluídos:[/green] {', '.join(state['completed_nodes'][:5])}{'...' if len(state['completed_nodes']) > 5 else ''}")
    if state["in_progress_nodes"]: console.print(f"  • [yellow]⟳ Em progresso:[/yellow] {', '.join(state['in_progress_nodes'][:5])}")
    if state["lacunas"]:
        console.print(f"  • [red]✗ Lacunas detectadas (erros):[/red] {', '.join(state['lacunas'][:5])}")
        console.print("[dim]  💡 Dica: Use 'doxoade consult next' para ver o que revisar.[/dim]")
def cmd_next(limit: int) -> None:
    from .learn_events import LearnEvents
    from .learn_map import LearnMap
    events = LearnEvents()
    state = events.derive_state()
    mapper = LearnMap()
    mapper.init_db()
    try: mapper.load_from_json()
    except FileNotFoundError:
        console.print("[red]❌ skill_tree_map.json não encontrado[/red]")
        return
    completed_set = set(state["completed_nodes"])
    next_nodes = mapper.get_next_nodes_for(completed_set, limit=limit)
    if not next_nodes:
        console.print("[green]🎉 Parabéns! Você concluiu todos os nós disponíveis no mapa atual.[/green]")
        return
    render_next_nodes_table(next_nodes)
    tri = events.triangulate()
    if tri["divergencias_detectadas"]:
        console.print("\n[bold red]⚠️  Atenção:[/bold red]")
        for sug in tri["sugestoes"]: console.print(f"  • {sug['mensagem']}")
def cmd_node(node_id: str, docs: bool, tree: bool) -> None:
    from .learn_map import LearnMap
    mapper = LearnMap()
    mapper.init_db()
    try: mapper.load_from_json()
    except FileNotFoundError:
        console.print("[red]❌ skill_tree_map.json não encontrado[/red]")
        return
    node = mapper.get_node(node_id)
    if not node:
        console.print(f"[red]❌ Nó não encontrado: {node_id}[/red]")
        return
    console.print(f"\n[bold cyan]📄 Nó: {node['titulo']}[/bold cyan]")
    console.print(f"  Via: {node['via']} | Nível: {node['nivel']}")
    console.print(f"  Evidência: {node['evidencia']}")
    if docs:
        docs_list = mapper.get_docs_for_node(node_id)
        if docs_list:
            console.print(f"\n[bold]📚 Documentos ({len(docs_list)}):[/bold]")
            for doc in docs_list: console.print(f"  • [{doc['papel']}] {doc['path']}")
        else: console.print("\n[yellow]⚠️  Nenhum documento associado[/yellow]")
    prereqs = mapper.get_prerequisites(node_id)
    if prereqs: console.print(f"\n[bold]🔗 Pré-requisitos:[/bold] {', '.join(prereqs)}")
def cmd_activity(days: int) -> None:
    console.print(f"[yellow]⚠️  Comando 'activity' será implementado na Fase 3[/yellow]")
    console.print(f"[dim]Aguardando implementação de learn_events.py[/dim]")
def cmd_complete(node_id: str) -> None:
    from .learn_events import LearnEvents
    from .learn_map import LearnMap
    mapper = LearnMap()
    mapper.init_db()
    try: mapper.load_from_json()
    except FileNotFoundError:
        console.print("[red]❌ skill_tree_map.json não encontrado[/red]")
        return
    node = mapper.get_node(node_id)
    if not node:
        console.print(f"[red]❌ Nó não encontrado: {node_id}[/red]")
        return
    events = LearnEvents()
    events.record_node_complete(node_id)
    console.print(f"\n[bold green]✅ Nó concluído: {node['titulo']}[/bold green]")
    console.print(f"  • Via: {node['via']} | Nível: {node['nivel']}")
    console.print(f"  • Evidência: {node['evidencia']}")
    state = events.derive_state()
    completed_set = set(state["completed_nodes"])
    next_nodes = mapper.get_next_nodes_for(completed_set, limit=3)
    if next_nodes:
        console.print(f"\n[bold]➡️  Próximos nós sugeridos:[/bold]")
        for n in next_nodes: console.print(f"  • {n['titulo']} (Via {n['via']}, Nível {n['nivel']})")
    else: console.print(f"\n[green]🎉 Parabéns! Você concluiu todos os nós disponíveis.[/green]")
def render_divergence_table(divergences: list) -> None:
    if not divergences:
        console.print("[green]✅ Nenhuma divergência detectada[/green]")
        return
    table = Table(title=f"⚠️  Divergências ({len(divergences)})")
    table.add_column("Path", style="cyan")
    table.add_column("Path Hint", style="yellow")
    table.add_column("Classified", style="magenta")
    table.add_column("Confidence", justify="right")
    for div in divergences:
        table.add_row(
            div['path'],
            div['path_hint'],
            div['classified_as'],
            f"{div['confidence']:.2f}"
        )
    console.print(table)
def render_islands_table(islands: list) -> None:
    if not islands:
        console.print("[green]✅ Nenhuma ilha detectada[/green]")
        return
    table = Table(title=f"🏝️  Ilhas ({len(islands)})")
    table.add_column("Path", style="cyan")
    table.add_column("Category", style="yellow")
    table.add_column("Keywords", justify="right")
    for island in islands:
        table.add_row(
            island['path'],
            island['category'] or '(sem categoria)',
            str(island['keywords_count'])
        )
    console.print(table)
def render_blobs_table(blobs: list) -> None:
    if not blobs:
        console.print("[green]✅ Nenhum blob detectado[/green]")
        return
    table = Table(title=f"📦 Blobs ({len(blobs)})")
    table.add_column("Path", style="cyan")
    table.add_column("Size (KB)", justify="right", style="yellow")
    table.add_column("Headings", justify="right")
    for blob in blobs:
        size_kb = blob['size_bytes'] / 1024
        table.add_row(
            blob['path'],
            f"{size_kb:.1f}",
            str(blob['heading_count'])
        )
    console.print(table)
def render_state_panel(state: dict) -> None: console.print("[yellow]⚠️  render_state_panel() será implementado na Fase 2[/yellow]")
def render_next_nodes_table(nodes: list) -> None:
    if not nodes:
        console.print("[yellow]⚠️  Nenhum nó elegível[/yellow]")
        return
    table = Table(title=f"➡️  Próximos Nós ({len(nodes)})")
    table.add_column("ID", style="cyan")
    table.add_column("Título", style="bold")
    table.add_column("Via", justify="right")
    table.add_column("Nível", justify="right")
    for node in nodes:
        table.add_row(
            node['id'],
            node['titulo'],
            str(node['via']),
            str(node['nivel'])
        )
    console.print(table)
def render_activity_timeline(timeline: list) -> None: console.print("[yellow]⚠️  render_activity_timeline() será implementado na Fase 3[/yellow]")
if __name__ == "__main__":
    print("🎯 LearnCLI — Implementação da Fase 1 (Consult Pedagógico)")
    print("=" * 70)
    print("✓ Módulo importado com sucesso")
    print("  Comandos registrados:")
    print("    - audit (Fase 1) ✅")
    print("    - where (Fase 2)")
    print("    - next (Fase 1) ✅")
    print("    - node (Fase 1) ✅")
    print("    - activity (Fase 3)")
    print("\n  Funções de renderização:")
    print("    - render_divergence_table ✅")
    print("    - render_islands_table ✅")
    print("    - render_blobs_table ✅")
    print("    - render_next_nodes_table ✅")
    print("=" * 70)
    print("✅ LearnCLI funcional — pronto para integração!")
```

### ⚡ [Hades] `doxoade/commands/consult_systems/learn_events.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** __init__, _ensure_table, record, record_query, record_read, record_error, record_node_complete, derive_state, triangulate, get_activity_timeline

```python
from __future__ import annotations
import os
import sys
import sqlite3
import time
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Set
from collections import defaultdict
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
EVENT_QUERY = "query"
EVENT_READ = "read"
EVENT_HARVEST = "harvest"
EVENT_ERROR = "error"
EVENT_NODE_COMPLETE = "node_complete"
VALID_EVENT_KINDS = {EVENT_QUERY, EVENT_READ, EVENT_HARVEST, EVENT_ERROR, EVENT_NODE_COMPLETE}
class LearnEvents:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or (Path.home() / ".doxoade" / "consult_learn.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_table()
    def _ensure_table(self) -> None:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS learn_event (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts REAL DEFAULT (strftime('%s', 'now')),
                    kind TEXT NOT NULL,
                    node_id TEXT,
                    path TEXT,
                    payload TEXT
                );
                    SELECT via, nivel FROM trail_node 
                    WHERE id IN ({placeholders}) 
                    ORDER BY nivel DESC, via DESC 
                    LIMIT 1;
                SELECT DATE(ts, 'unixepoch', 'localtime') as day, kind, COUNT(*) as count
                FROM learn_event
                WHERE ts >= ?
                GROUP BY day, kind
                ORDER BY day DESC;
            """, (cutoff_ts,))
            timeline = defaultdict(lambda: {"total": 0, "by_kind": defaultdict(int)})
            for row in cursor.fetchall():
                day, kind, count = row
                timeline[day]["total"] += count
                timeline[day]["by_kind"][kind] += count
            return [{"date": k, **v} for k, v in sorted(timeline.items(), reverse=True)]
        finally: conn.close()
if __name__ == "__main__":
    print("📊 LearnEvents — Implementação da Fase 2 (Consult Pedagógico)")
    print("=" * 70)
    le = LearnEvents()
    print(f"✓ LearnEvents instanciado")
    print(f"  DB path: {le.db_path}")
    print("\n📝 Registrando eventos de teste...")
    le.record_query("asyncio", 5, node_id="concurrent")
    le.record_read("python/stdlib/asyncio", node_id="concurrent")
    le.record_error("IndentationError", node_id="control_flow")
    le.record_node_complete("var_types")
    print("✓ Eventos registrados com sucesso.")
    print("\n🧠 Derivando estado...")
    state = le.derive_state()
    print(f"  • Via atual: {state['current_via']} | Nível: {state['current_nivel']}")
    print(f"  • Concluídos: {state['completed_nodes']}")
    print(f"  • Em progresso: {state['in_progress_nodes']}")
    print(f"  • Lacunas (erros): {state['lacunas']}")
    print("\n🔺 Triangulando sinais...")
    tri = le.triangulate()
    if tri["divergencias_detectadas"]:
        for sug in tri["sugestoes"]: print(f"  ⚠️  {sug['mensagem']}")
    else: print("  ✓ Nenhuma divergência grave detectada.")
    print("=" * 70)
    print("✅ LearnEvents funcional — pronto para integração nos hooks do CLI!")
```

### ⚡ [Hades] `doxoade/commands/consult_systems/learn_map.py`
- **Complexity:** 18 | **Status:** stable
- **Functions:** __init__, init_db, load_from_json, get_node, get_docs_for_node, get_prerequisites, get_next_nodes_for, get_all_nodes, validate_graph, render_tree
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
from __future__ import annotations
import os
import sys
import json
import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional, Set, Tuple
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
class LearnMap:
    def __init__(
        self,
        db_path: Optional[Path] = None,
        json_path: Optional[Path] = None,
    ):
        self.db_path = db_path or (Path.home() / ".doxoade" / "consult_learn.db")
        self.json_path = json_path or (
            Path(__file__).resolve().parents[2] / "docs" / "Protocols" / "skill_tree_map.json"
        )
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._nodes: Dict[str, Dict[str, Any]] = {}
        self._edges: List[Tuple[str, str, str]] = []
        self._loaded = False
    def init_db(self) -> None:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS trail_node (
                    id TEXT PRIMARY KEY,
                    via INTEGER,
                    nivel INTEGER,
                    titulo TEXT,
                    evidencia TEXT
                );
                CREATE TABLE IF NOT EXISTS trail_edge (
                    de TEXT,
                    para TEXT,
                    tipo TEXT,
                    PRIMARY KEY (de, para, tipo)
                );
                CREATE TABLE IF NOT EXISTS node_doc (
                    node_id TEXT,
                    path TEXT,
                    papel TEXT,
                    PRIMARY KEY (node_id, path)
                );
                SELECT n.id FROM trail_node n
                LEFT JOIN node_doc d ON n.id = d.node_id
                WHERE d.node_id IS NULL;
            """)
            for row in cursor.fetchall(): errors.append(f"Nó '{row[0]}' não tem documentos associados")
            return errors
        finally: conn.close()
    def render_tree(self, via: Optional[int] = None, max_depth: int = 2) -> str:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            if via is not None:
                cursor.execute(
                    "SELECT id, via, nivel, titulo FROM trail_node WHERE via = ? ORDER BY nivel, id;",
                    (via,)
                )
            else:
                cursor.execute(
                    "SELECT id, via, nivel, titulo FROM trail_node ORDER BY via, nivel, id;"
                )
            nodes = cursor.fetchall()
            lines = []
            for node_id, via_num, nivel, titulo in nodes:
                cursor2 = conn.cursor()
                cursor2.execute(
                    "SELECT COUNT(*) FROM node_doc WHERE node_id = ?;",
                    (node_id,)
                )
                doc_count = cursor2.fetchone()[0]
                indent = "  " * nivel
                lines.append(f"{indent}├── {titulo} ({doc_count} docs)")
            return "\n".join(lines)
        finally: conn.close()
if __name__ == "__main__":
    print("🗺️  LearnMap — Implementação da Fase 1 (Consult Pedagógico)")
    print("=" * 70)
    lm = LearnMap()
    print(f"✓ LearnMap instanciado")
    print(f"  DB path:   {lm.db_path}")
    print(f"  JSON path: {lm.json_path}")
    lm.init_db()
    print("✓ init_db() funcional")
    try:
        count = lm.load_from_json()
        print(f"✓ load_from_json() carregou {count} nós")
    except FileNotFoundError as e: print(f"⚠️  {e}")
    node = lm.get_node("control_flow")
    if node: print(f"✓ get_node('control_flow'): {node['titulo']} (Via {node['via']}, Nível {node['nivel']})")
    else: print("⚠️  Nó 'control_flow' não encontrado (JSON pode não existir)")
    next_nodes = lm.get_next_nodes_for(set(), limit=5)
    print(f"✓ get_next_nodes_for(set()): {len(next_nodes)} nós elegíveis")
    print("=" * 70)
    print("✅ LearnMap funcional — pronto para integração!")
```

### ⚡ [Hades] `doxoade/commands/consult_systems/migrate_metadata.py`
- **Complexity:** 14 | **Status:** stable
- **Functions:** migrate_all, _add_columns_if_missing, _populate_tags, _populate_difficulty, _populate_related_paths

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
from pathlib import Path
from typing import Optional
import sqlite3
import json
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
from difficulty_classifier import DifficultyClassifier
def migrate_all(db_path: Optional[Path] = None) -> int:
    if db_path is None: db_path = Path.home() / ".doxoade" / "consult_docs_fts5.db"
    if not db_path.exists():
        print(f"❌ Banco não encontrado: {db_path}")
        return 0
    print(f"🔄 Iniciando migração de metadados...")
    print(f"   Banco: {db_path}")
    conn = sqlite3.connect(str(db_path), timeout=60.0)
    try:
        _add_columns_if_missing(conn)
        count_difficulty = _populate_difficulty(conn)
        print(f"   ✔ {count_difficulty} documentos classificados por dificuldade")
        count_tags = _populate_tags(conn)
        print(f"   ✔ {count_tags} documentos com tags populadas")
        count_related = _populate_related_paths(conn)
        print(f"   ✔ {count_related} documentos com related_paths inicializado")
        conn.commit()
        print(f"\n✅ Migração concluída com sucesso!")
        return count_difficulty
    except Exception as e:
        conn.rollback()
        print(f"\n❌ Erro durante migração: {e}")
        return 0
    finally: conn.close()
def _add_columns_if_missing(conn: sqlite3.Connection) -> None:
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(docs);")
    existing_cols = {row[1] for row in cursor.fetchall()}
    if 'tags' not in existing_cols:
        print("   ➕ Adicionando coluna 'tags'...")
        conn.execute("ALTER TABLE docs ADD COLUMN tags TEXT;")
    if 'difficulty' not in existing_cols:
        print("   ➕ Adicionando coluna 'difficulty'...")
        conn.execute("ALTER TABLE docs ADD COLUMN difficulty TEXT;")
    if 'related_paths' not in existing_cols:
        print("   ➕ Adicionando coluna 'related_paths'...")
        conn.execute("ALTER TABLE docs ADD COLUMN related_paths TEXT;")
def _populate_tags(conn: sqlite3.Connection) -> int:
    cursor = conn.cursor()
    cursor.execute("SELECT path, category, title FROM docs;")
    docs = cursor.fetchall()
    updated = 0
    for path, category, title in docs:
        tags = set()
        if category:
            tags.add(category)
            parts = path.split('/')
            if len(parts) > 1:
                tags.add(parts[0])  
                if len(parts) > 2: tags.add(f"{parts[0]}/{parts[1]}")  
        if title:
            title_lower = title.lower()
            keywords = [
                w for w in title_lower.split()
                if len(w) > 3 and w not in {'the', 'and', 'for', 'with', 'from', 'this', 'that'}
            ]
            tags.update(keywords[:5])  
        tags_json = json.dumps(list(tags), ensure_ascii=False)
        cursor.execute(
            "UPDATE docs SET tags = ? WHERE path = ?;",
            (tags_json, path)
        )
        updated += 1
    return updated
def _populate_difficulty(conn: sqlite3.Connection) -> int:
    cursor = conn.cursor()
    cursor.execute("SELECT path, title, content FROM docs;")
    docs = cursor.fetchall()
    classifier = DifficultyClassifier()
    updated = 0
    for path, title, content in docs:
        full_text = f"{title or ''} {content or ''}"
        difficulty = classifier.classify(full_text)
        cursor.execute(
            "UPDATE docs SET difficulty = ? WHERE path = ?;",
            (difficulty, path)
        )
        updated += 1
    return updated
def _populate_related_paths(conn: sqlite3.Connection) -> int:
    cursor = conn.cursor()
    cursor.execute("UPDATE docs SET related_paths = '[]' WHERE related_paths IS NULL;")
    cursor.execute("SELECT COUNT(*) FROM docs;")
    count = cursor.fetchone()[0]
    return count
if __name__ == "__main__":
    print("🔄 Migration Script — Implementação da Fase 1")
    print("=" * 60)
    count = migrate_all()
    print("\n" + "=" * 60)
    if count > 0: print(f"✅ Migração concluída: {count} documentos processados")
    else: print("⚠️  Nenhuma migração realizada (banco pode estar vazio ou inexistente)")
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/paraphraser.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** __init__, paraphrase_query, simplify, extract_key_concepts, _normalize

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import re
from typing import List, Dict, Set
from pathlib import Path
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
class Paraphraser:
    COLLOQUIAL_TO_TECHNICAL: Dict[str, List[str]] = {
        'ler': ['read', 'open', 'load'],
        'abrir': ['open', 'file'],
        'salvar': ['write', 'save', 'dump'],
        'guardar': ['store', 'save', 'write'],
        'juntar': ['join', 'concat', 'merge'],
        'separar': ['split', 'separate'],
        'procurar': ['search', 'find', 'lookup'],
        'achar': ['find', 'search', 'locate'],
        'ordenar': ['sort', 'order', 'sorted'],
        'contar': ['count', 'len'],
        'tamanho': ['len', 'size', 'length'],
        'repetir': ['loop', 'for', 'while', 'iterate'],
        'condição': ['if', 'condition', 'check'],
        'erro': ['exception', 'error', 'try', 'except'],
        'lista': ['list', 'array'],
        'dicionário': ['dict', 'dictionary', 'map'],
    }
    TECHNICAL_TO_SIMPLE: Dict[str, str] = {
        'iterador': 'percorre os itens um a um',
        'lazy evaluation': 'calcula só quando precisa',
        'generator': 'lista que gera os itens aos poucos',
        'decorator': 'função que modifica outra função',
        'closure': 'função que lembra do ambiente onde foi criada',
        'imutável': 'que não pode ser alterado depois de criado',
    }
    def __init__(self, level: str = 'intermediate'): self.level = level
    def paraphrase_query(self, query: str) -> List[str]:
        raise NotImplementedError(
            "Paraphraser.paraphrase_query() será implementado na Fase 6 do Consult 2.0"
        )
    def simplify(self, text: str) -> str:
        raise NotImplementedError(
            "Paraphraser.simplify() será implementado na Fase 6"
        )
    def extract_key_concepts(self, text: str, limit: int = 5) -> List[str]:
        raise NotImplementedError(
            "Paraphraser.extract_key_concepts() será implementado na Fase 6"
        )
    def _normalize(self, text: str) -> str: return re.sub(r'[^\w\s-]', '', text.lower().strip())
if __name__ == "__main__":
    print("🔁 Paraphraser — Placeholder da Fase 6")
    print("=" * 60)
    ph = Paraphraser()
    print("✓ Paraphraser instanciado com sucesso")
    print(f"  Nível alvo: {ph.level}")
    print(f"  Termos coloquiais mapeados: {len(ph.COLLOQUIAL_TO_TECHNICAL)}")
    print(f"  Termos técnicos simplificados: {len(ph.TECHNICAL_TO_SIMPLE)}")
    try:
        ph.paraphrase_query("como ler arquivo")
        print("✗ paraphrase_query() deveria levantar NotImplementedError")
    except NotImplementedError: print("✓ paraphrase_query() levanta NotImplementedError conforme esperado")
    try:
        ph.simplify("texto técnico")
        print("✗ simplify() deveria levantar NotImplementedError")
    except NotImplementedError: print("✓ simplify() levanta NotImplementedError conforme esperado")
    print("=" * 60)
    print("🟡 Placeholder funcional — aguardando implementação na Fase 6")
```

### ⚡ [Anúbis] `doxoade/commands/consult_systems/query_expander.py`
- **Complexity:** 16 | **Status:** stable
- **Functions:** __init__, _build_reverse_map, expand, _normalize_term, get_synonyms_for, get_expansion_stats

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
from typing import List, Dict, Set
import re
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
class QueryExpander:
    SYNONYMS: Dict[str, List[str]] = {
        'async': ['asyncio', 'coroutine', 'await', 'concorrente', 'assíncrono'],
        'asyncio': ['async', 'coroutine', 'await', 'event_loop', 'task'],
        'coroutine': ['async', 'await', 'asyncio', 'generator'],
        'await': ['async', 'coroutine', 'asyncio'],
        'concorrente': ['concurrent', 'threading', 'multiprocessing', 'paralelo'],
        'threading': ['thread', 'concorrente', 'concurrent', 'paralelo'],
        'multiprocessing': ['process', 'concorrente', 'paralelo', 'pool'],
        'decorator': ['@', 'wrapper', 'função decoradora', 'decoradores'],
        '@': ['decorator', 'wrapper'],
        'wrapper': ['decorator', 'functools.wraps'],
        'context': ['with', 'context_manager', 'contextmanager', 'contextlib'],
        'with': ['context', 'context_manager'],
        'context_manager': ['with', 'context', '__enter__', '__exit__'],
        'contextmanager': ['contextlib', 'context_manager', 'with'],
        'type': ['typing', 'type_hints', 'anotação', 'annotation'],
        'typing': ['type', 'type_hints', 'protocol', 'generic', 'typevar'],
        'type_hints': ['typing', 'annotation', 'type'],
        'protocol': ['typing', 'structural', 'duck_typing', 'pep_544'],
        'generic': ['typing', 'typevar', 'generic_type'],
        'generator': ['yield', 'iterator', 'iterable', 'next'],
        'yield': ['generator', 'iterator'],
        'iterator': ['generator', 'iter', 'next', 'iterable'],
        'iterable': ['iterator', 'for', 'loop'],
        'exception': ['try', 'except', 'error', 'raise', 'erro'],
        'try': ['exception', 'except', 'finally', 'error'],
        'except': ['exception', 'try', 'error'],
        'error': ['exception', 'erro', 'bug', 'traceback'],
        'traceback': ['exception', 'stack_trace', 'debug'],
        'class': ['self', 'instance', 'object', 'classe'],
        'self': ['class', 'instance', 'method'],
        'instance': ['class', 'object', 'self'],
        'inheritance': ['herança', 'subclass', 'super', 'parent'],
        'herança': ['inheritance', 'subclass', 'super'],
        'polymorphism': ['polimorfismo', 'override', 'overload'],
        'polimorfismo': ['polymorphism', 'override'],
        'import': ['module', 'package', 'from', 'módulo'],
        'module': ['import', 'package', 'módulo'],
        'package': ['module', 'import', 'pacote'],
        'function': ['def', 'lambda', 'função', 'callable'],
        'def': ['function', 'definição'],
        'lambda': ['function', 'anonymous', 'inline'],
        'callable': ['function', 'invocável'],
        'list': ['lista', 'array', '[]', 'append'],
        'lista': ['list', 'array'],
        'dict': ['dicionário', 'dictionary', 'map', 'hash', '{}'],
        'dicionário': ['dict', 'dictionary'],
        'set': ['conjunto', 'set()', 'unique'],
        'conjunto': ['set'],
        'tuple': ['tupla', 'imutável', '()'],
        'tupla': ['tuple'],
        'string': ['str', 'texto', 'text', 'character'],
        'str': ['string', 'texto'],
        'bytes': ['byte', 'binary', 'binário'],
        'bytearray': ['bytes', 'mutável'],
        'file': ['arquivo', 'open', 'read', 'write', 'io'],
        'arquivo': ['file', 'open'],
        'open': ['file', 'arquivo', 'read', 'write'],
        'read': ['file', 'ler', 'open'],
        'write': ['file', 'escrever', 'open'],
        'loop': ['for', 'while', 'iteration', 'iteração', 'ciclo'],
        'for': ['loop', 'iteration', 'range'],
        'while': ['loop', 'condition'],
        'iteration': ['loop', 'iterate', 'for'],
        'condition': ['if', 'else', 'elif', 'condicional'],
        'if': ['condition', 'else', 'elif'],
        'else': ['if', 'elif', 'condition'],
        'comprehension': ['list_comprehension', 'dict_comprehension', 'set_comprehension'],
        'list_comprehension': ['comprehension', '[', 'for', 'if'],
        'closure': ['scope', 'nested', 'enclosing'],
        'scope': ['closure', 'variable', 'global', 'local'],
        'metaclass': ['metaclasse', 'type', 'class_creation'],
        'metaclasse': ['metaclass'],
        'descriptor': ['descriptors', '__get__', '__set__', '__delete__'],
        'property': ['@property', 'getter', 'setter', 'atributo'],
        'getter': ['property', '@property'],
        'setter': ['property', '@property'],
        'staticmethod': ['@staticmethod', 'class_method'],
        'classmethod': ['@classmethod', 'static_method', 'cls'],
        'singleton': ['pattern', 'instância_única'],
        'factory': ['pattern', 'factory_method', 'criacional'],
        'observer': ['pattern', 'event', 'listener'],
        'testing': ['test', 'pytest', 'unittest', 'teste'],
        'pytest': ['testing', 'test', 'fixture', 'assert'],
        'unittest': ['testing', 'test', 'testcase'],
        'fixture': ['pytest', 'setup', 'teardown'],
        'assert': ['test', 'assertion', 'pytest'],
        'debug': ['debugging', 'pdb', 'breakpoint', 'depurar'],
        'pdb': ['debug', 'debugger'],
        'breakpoint': ['debug', 'pdb'],
        'logging': ['log', 'logger', 'debug', 'info', 'warning'],
        'log': ['logging', 'logger'],
        'json': ['serialize', 'dump', 'load', 'serialização'],
        'pickle': ['serialize', 'dump', 'load', 'python_object'],
        'serialize': ['json', 'pickle', 'serialização'],
        'database': ['db', 'sql', 'sqlite', 'banco_de_dados'],
        'sql': ['database', 'query', 'sqlite'],
        'sqlite': ['database', 'sql', 'db'],
        'network': ['rede', 'socket', 'http', 'tcp'],
        'socket': ['network', 'tcp', 'udp', 'rede'],
        'http': ['requests', 'urllib', 'web', 'api'],
        'requests': ['http', 'urllib', 'get', 'post'],
        'os': ['operating_system', 'path', 'filesystem', 'sistema'],
        'path': ['os.path', 'filesystem', 'directory', 'caminho'],
        'filesystem': ['file', 'os', 'path'],
        'regex': ['regular_expression', 're', 'pattern', 'expressão_regular'],
        're': ['regex', 'regular_expression', 'pattern'],
        'pattern': ['regex', 'match', 'search'],
        'dataclass': ['@dataclass', 'data_class', 'namedtuple'],
        'namedtuple': ['tuple', 'collection', 'dataclass'],
        'enum': ['enumeration', 'flag', 'constante'],
        'flag': ['enum', 'bitwise'],
        'functools': ['partial', 'wraps', 'lru_cache', 'reduce'],
        'lru_cache': ['cache', 'memoization', 'functools'],
        'itertools': ['combinations', 'permutations', 'chain', 'product'],
        'collections': ['deque', 'defaultdict', 'counter', 'namedtuple'],
        'event_loop': ['asyncio', 'loop', 'run_until_complete'],
        'task': ['asyncio', 'create_task', 'gather'],
        'gather': ['asyncio', 'task', 'concorrente'],
        'wraps': ['functools.wraps', 'decorator', 'metadata'],
        'lru_cache': ['cache', 'memoization', 'functools'],
        'cli': ['command_line', 'argparse', 'click', 'terminal'],
        'argparse': ['cli', 'argument', 'parser'],
        'click': ['cli', 'command', 'group'],
    }
    def __init__(self, min_confidence: float = 0.5):
        self.min_confidence = min_confidence
        self._synonyms_loaded = False
        self._reverse_map: Dict[str, List[str]] = {}
        self._build_reverse_map()
    def _build_reverse_map(self) -> None:
        for term, synonyms in self.SYNONYMS.items():
            for syn in synonyms:
                syn_normalized = self._normalize_term(syn)
                if syn_normalized not in self._reverse_map: self._reverse_map[syn_normalized] = []
                if term not in self._reverse_map[syn_normalized]: self._reverse_map[syn_normalized].append(term)
    def expand(self, query: str) -> List[str]:
        if not query or not query.strip(): return []
        terms = query.lower().split()
        expanded_set: Set[str] = set(terms)
        for term in terms:
            term_normalized = self._normalize_term(term)
            if term_normalized in self.SYNONYMS: expanded_set.update(self.SYNONYMS[term_normalized])
            if term_normalized in self._reverse_map: expanded_set.update(self._reverse_map[term_normalized])
            for key, synonyms in self.SYNONYMS.items():
                if term_normalized in key or key in term_normalized: expanded_set.update(synonyms)
        result = [t for t in expanded_set if len(t) >= 2 or t in terms]
        return result
    def _normalize_term(self, term: str) -> str:
        term = term.lower().strip()
        term = re.sub(r'[^\w\s-]', '', term)
        term = re.sub(r'[-\s]+', '_', term)
        return term
    def get_synonyms_for(self, term: str) -> List[str]:
        term_normalized = self._normalize_term(term)
        synonyms = set()
        if term_normalized in self.SYNONYMS: synonyms.update(self.SYNONYMS[term_normalized])
        if term_normalized in self._reverse_map: synonyms.update(self._reverse_map[term_normalized])
        return list(synonyms)
    def get_expansion_stats(self, query: str) -> Dict[str, int]:
        original_terms = query.lower().split()
        expanded_terms = self.expand(query)
        return {
            'original_terms': len(original_terms),
            'expanded_terms': len(expanded_terms),
            'total': len(expanded_terms),
            'expansion_ratio': len(expanded_terms) / max(1, len(original_terms))
        }
if __name__ == "__main__":
    print("🔍 QueryExpander — Implementação da Fase 1")
    print("=" * 60)
    expander = QueryExpander()
    test_queries = [
        "async",
        "decorator",
        "context manager",
        "type hints",
        "generator yield",
        "exception handling",
        "class inheritance",
        "list comprehension",
    ]
    for query in test_queries:
        expanded = expander.expand(query)
        stats = expander.get_expansion_stats(query)
        print(f"\n📝 Query: '{query}'")
        print(f"   Expandida: {expanded[:10]}...")  
        print(f"   Stats: {stats['original_terms']} → {stats['expanded_terms']} termos")
    print("\n" + "=" * 60)
    print("🔗 Sinônimos para termos específicos:")
    test_terms = ["async", "decorator", "generator", "exception"]
    for term in test_terms:
        synonyms = expander.get_synonyms_for(term)
        print(f"   {term}: {synonyms[:8]}...")
    print("\n" + "=" * 60)
    print("✅ QueryExpander funcional — pronto para integração!")
```

### ⚡ [Poseidon] `doxoade/commands/consult_systems/relation_graph.py`
- **Complexity:** 34 | **Status:** stable
- **Functions:** __init__, build_from_docs_db, build_from_records, get_related_terms, get_related_docs, get_top_terms, is_built, _connect, _load_docs_terms, _extract_terms, _normalize, _build_inverted_index, _calculate_cooccurrence, _calculate_all_jaccard, _persist
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import json
import sqlite3
from collections import defaultdict, Counter
from typing import List, Dict, Tuple, Set, Optional, Iterable
from pathlib import Path
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
DOMAIN_STOPWORDS: Set[str] = {
    'python', 'c', 'git', 'github', 'dia', 'capítulo', 'chapter', 'day',
    'fonte', 'docs', 'doc', 'html', 'md', 'index', 'readme', 'www',
    'http', 'https', 'com', 'org', 'the', 'and', 'for', 'with',
}
class RelationGraph:
    def __init__(self, db_path: Optional[Path] = None,
                 docs_db_path: Optional[Path] = None):
        self.db_path = db_path or (Path.home() / ".doxoade" / "consult_graph.db")
        self.docs_db_path = docs_db_path or (
            Path.home() / ".doxoade" / "consult_docs_fts5.db"
        )
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
    def build_from_docs_db(self,
                           min_similarity: float = 0.12,
                           max_terms_per_doc: int = 40,
                           max_df_ratio: float = 0.25,
                           max_cooc_pairs: int = 30000,
                           max_sim_pairs: int = 60000) -> Dict[str, int]:
        if not self.docs_db_path.exists():
            raise FileNotFoundError(
                f"Banco de documentos não encontrado: {self.docs_db_path}"
            )
        docs_terms = self._load_docs_terms(max_terms_per_doc)
        num_docs = len(docs_terms)
        if num_docs == 0: return {"docs": 0, "cooc_pairs": 0, "sim_pairs": 0, "terms": 0}
        inverted, term_freq = self._build_inverted_index(
            docs_terms, max_df_ratio, num_docs
        )
        cooc = self._calculate_cooccurrence(docs_terms, inverted)
        similarities = self._calculate_all_jaccard(
            docs_terms, inverted, min_similarity
        )
        self._persist(cooc, similarities, term_freq,
                      max_cooc_pairs, max_sim_pairs)
        return {
            "docs": num_docs,
            "terms": len(term_freq),
            "cooc_pairs": min(len(cooc), max_cooc_pairs),
            "sim_pairs": min(len(similarities), max_sim_pairs),
        }
    def build_from_records(self, records: Iterable[Dict],
                           min_similarity: float = 0.12,
                           max_terms_per_doc: int = 40,
                           max_df_ratio: float = 0.25) -> Dict[str, int]:
        docs_terms: Dict[str, Set[str]] = {}
        for rec in records:
            path = rec.get("path", "")
            terms = set(rec.get("terms", []))
            if path and terms: docs_terms[path] = set(list(terms)[:max_terms_per_doc])
        num_docs = len(docs_terms)
        if num_docs == 0: return {"docs": 0, "cooc_pairs": 0, "sim_pairs": 0, "terms": 0}
        inverted, term_freq = self._build_inverted_index(
            docs_terms, max_df_ratio, num_docs
        )
        cooc = self._calculate_cooccurrence(docs_terms, inverted)
        similarities = self._calculate_all_jaccard(
            docs_terms, inverted, min_similarity
        )
        self._persist(cooc, similarities, term_freq, 30000, 60000)
        return {
            "docs": num_docs,
            "terms": len(term_freq),
            "cooc_pairs": len(cooc),
            "sim_pairs": len(similarities),
        }
    def get_related_terms(self, term: str, limit: int = 10) -> List[Tuple[str, int]]:
        term = self._normalize(term)
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
,
                (term, term),
            )
            rows = cursor.fetchall()
        except sqlite3.OperationalError: return []
        finally: conn.close()
        agg: Dict[str, int] = {}
        for t, w in rows: agg[t] = agg.get(t, 0) + w
        ranked = sorted(agg.items(), key=lambda x: x[1], reverse=True)
        return ranked[:limit]
    def get_related_docs(self, path: str, limit: int = 5) -> List[Tuple[str, float]]:
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
,
                (path, path, limit),
            )
            return cursor.fetchall()
        except sqlite3.OperationalError: return []
        finally: conn.close()
    def get_top_terms(self, limit: int = 500) -> List[Tuple[str, int]]:
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT term, freq FROM term_freq ORDER BY freq DESC LIMIT ?",
                (limit,),
            )
            return cursor.fetchall()
        except sqlite3.OperationalError: return []
        finally: conn.close()
    def is_built(self) -> bool:
        if not self.db_path.exists(): return False
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM term_cooccurrence;")
            return cursor.fetchone()[0] > 0
        except sqlite3.OperationalError: return False
        finally: conn.close()
    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.execute("PRAGMA journal_mode = WAL;")
        return conn
    def _load_docs_terms(self, max_terms_per_doc: int) -> Dict[str, Set[str]]:
        conn = sqlite3.connect(str(self.docs_db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(docs);")
            cols = {row[1] for row in cursor.fetchall()}
            has_tags = "tags" in cols
            if has_tags: cursor.execute("SELECT path, keywords, tags FROM docs;")
            else: cursor.execute("SELECT path, keywords, NULL FROM docs;")
            docs_terms: Dict[str, Set[str]] = {}
            for path, keywords, tags in cursor.fetchall():
                terms = self._extract_terms(keywords, tags)
                if terms: docs_terms[path] = set(list(terms)[:max_terms_per_doc])
            return docs_terms
        finally: conn.close()
    @staticmethod
    def _extract_terms(keywords: Optional[str], tags: Optional[str]) -> Set[str]:
        terms: Set[str] = set()
        if keywords:
            for w in keywords.lower().split():
                w = w.strip()
                if len(w) >= 2 and w not in DOMAIN_STOPWORDS: terms.add(w)
        if tags:
            try:
                tag_list = json.loads(tags)
                if isinstance(tag_list, list):
                    for t in tag_list:
                        t_norm = RelationGraph._normalize(str(t))
                        if len(t_norm) >= 2 and t_norm not in DOMAIN_STOPWORDS: terms.add(t_norm)
            except (json.JSONDecodeError, TypeError): pass
        return terms
    @staticmethod
    def _normalize(term: str) -> str:
        term = term.lower().strip()
        term = term.replace("/", "_").replace(" ", "_").replace("-", "_")
        return "".join(c for c in term if c.isalnum() or c == "_")
    def _build_inverted_index(self, docs_terms: Dict[str, Set[str]],
                              max_df_ratio: float,
                              num_docs: int) -> Tuple[Dict[str, List[str]], Counter]:
        term_freq: Counter = Counter()
        term_docs: Dict[str, List[str]] = defaultdict(list)
        for path, terms in docs_terms.items():
            for term in terms:
                term_freq[term] += 1
                term_docs[term].append(path)
        max_df = max(20, int(max_df_ratio * num_docs))
        inverted: Dict[str, List[str]] = {}
        for term, paths in term_docs.items():
            if 2 <= len(paths) <= max_df: inverted[term] = paths
        return inverted, term_freq
    def _calculate_cooccurrence(self, docs_terms: Dict[str, Set[str]],
                                inverted: Dict[str, List[str]]) -> Counter:
        valid_terms = set(inverted.keys())
        cooc: Counter = Counter()
        for terms in docs_terms.values():
            filtered = sorted(t for t in terms if t in valid_terms)
            n = len(filtered)
            for i in range(n):
                for j in range(i + 1, n): cooc[(filtered[i], filtered[j])] += 1
        return cooc
    def _calculate_all_jaccard(self, docs_terms: Dict[str, Set[str]],
                               inverted: Dict[str, List[str]],
                               min_similarity: float) -> Dict[Tuple[str, str], float]:
        intersection: Counter = Counter()
        for paths in inverted.values():
            n = len(paths)
            for i in range(n):
                for j in range(i + 1, n):
                    pa, pb = paths[i], paths[j]
                    key = (pa, pb) if pa < pb else (pb, pa)
                    intersection[key] += 1
        similarities: Dict[Tuple[str, str], float] = {}
        for (pa, pb), inter in intersection.items():
            size_a = len(docs_terms[pa])
            size_b = len(docs_terms[pb])
            union = size_a + size_b - inter
            if union > 0:
                sim = inter / union
                if sim >= min_similarity: similarities[(pa, pb)] = round(sim, 4)
        return similarities
    def _persist(self, cooc: Counter,
                 similarities: Dict[Tuple[str, str], float],
                 term_freq: Counter,
                 max_cooc_pairs: int, max_sim_pairs: int) -> None:
        conn = self._connect()
        try:
            conn.execute("PRAGMA synchronous = OFF;")
            conn.execute("BEGIN;")
            conn.execute("DROP TABLE IF EXISTS term_cooccurrence;")
            conn.execute("DROP TABLE IF EXISTS doc_similarity;")
            conn.execute("DROP TABLE IF EXISTS term_freq;")
            conn.execute("""
                CREATE TABLE term_cooccurrence (
                    term_a TEXT NOT NULL,
                    term_b TEXT NOT NULL,
                    weight INTEGER NOT NULL,
                    PRIMARY KEY (term_a, term_b)
                );
                CREATE TABLE doc_similarity (
                    path_a TEXT NOT NULL,
                    path_b TEXT NOT NULL,
                    similarity REAL NOT NULL,
                    PRIMARY KEY (path_a, path_b)
                );
                CREATE TABLE term_freq (
                    term TEXT PRIMARY KEY,
                    freq INTEGER NOT NULL
                );
            """)
            top_cooc = [
                (a, b, w) for (a, b), w in cooc.most_common(max_cooc_pairs)
                if w >= 2
            ]
            conn.executemany(
                "INSERT INTO term_cooccurrence VALUES (?, ?, ?);", top_cooc
            )
            top_sim = sorted(
                similarities.items(), key=lambda x: x[1], reverse=True
            )[:max_sim_pairs]
            conn.executemany(
                "INSERT INTO doc_similarity VALUES (?, ?, ?);",
                [(a, b, s) for (a, b), s in top_sim],
            )
            top_terms = term_freq.most_common(5000)
            conn.executemany(
                "INSERT INTO term_freq VALUES (?, ?);", top_terms
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_cooc_a "
                "ON term_cooccurrence(term_a, weight DESC);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_cooc_b "
                "ON term_cooccurrence(term_b, weight DESC);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_sim_a "
                "ON doc_similarity(path_a, similarity DESC);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_sim_b "
                "ON doc_similarity(path_b, similarity DESC);"
            )
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise
        finally: conn.close()
if __name__ == "__main__":
    import tempfile
    print("🕸️  RelationGraph — Implementação da Fase 2")
    print("=" * 60)
    with tempfile.TemporaryDirectory() as tmpdir:
        graph = RelationGraph(db_path=Path(tmpdir) / "test_graph.db")
        test_records = [
            {"path": "python/async/intro",
             "terms": ["async", "asyncio", "coroutine", "await", "event_loop"]},
            {"path": "python/async/tasks",
             "terms": ["async", "asyncio", "task", "gather", "coroutine"]},
            {"path": "python/decorators/basic",
             "terms": ["decorator", "wrapper", "functools", "wraps"]},
            {"path": "python/decorators/advanced",
             "terms": ["decorator", "wrapper", "wraps", "closure"]},
            {"path": "python/generators/yield",
             "terms": ["generator", "yield", "iterator", "next"]},
        ]
        print("\n📊 Teste 1: Build com dados sintéticos")
        stats = graph.build_from_records(test_records, min_similarity=0.10)
        print(f"   Docs: {stats['docs']}")
        print(f"   Termos únicos: {stats['terms']}")
        print(f"   Pares co-ocorrência: {stats['cooc_pairs']}")
        print(f"   Pares similaridade: {stats['sim_pairs']}")
        print("\n📊 Teste 2: Termos relacionados a 'async'")
        related_terms = graph.get_related_terms("async", limit=5)
        for term, weight in related_terms: print(f"   • {term} (peso {weight})")
        print("\n📊 Teste 3: Documentos relacionados a 'python/async/intro'")
        related_docs = graph.get_related_docs("python/async/intro", limit=3)
        for path, sim in related_docs: print(f"   • {path} (Jaccard {sim:.3f})")
        print("\n📊 Teste 4: Top termos do corpus")
        top = graph.get_top_terms(8)
        print(f"   {top}")
        print("\n📊 Teste 5: is_built()")
        print(f"   Grafo construído: {graph.is_built()}")
    print("\n" + "=" * 60)
    print("✅ RelationGraph funcional — pronto para build no banco real!")
```

### ⚡ [Hades] `doxoade/commands/consult_systems/sonda_consult.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** hr, run_probe
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
import time
import subprocess
import sqlite3
import datetime
from pathlib import Path
def hr(title=""): print(f"\n{'='*25} {title} {'='*25}")
def run_probe():
    print("🦅 [HÓRUS] INICIANDO SONDA FORENSE CONSULT & DOXLY\n")
    hr("1. RASTREAMENTO DE DIRETÓRIOS")
    home_dir = Path.home()
    db_path = home_dir / ".doxoade" / "consult_docs_fts5.db"
    test_deploy_dir = home_dir / ".config" / "lite-xl" / ".doxoade" / "test_deploy" / ".doxoade"
    lite_user_dir = home_dir / ".config" / "lite-xl" / ".doxoade"
    print(f"• Banco FTS5:           {db_path} (Existe: {db_path.exists()})")
    print(f"• Pasta Test Deploy:    {test_deploy_dir} (Existe: {test_deploy_dir.exists()})")
    print(f"• Pasta Lite XL Padrão: {lite_user_dir} (Existe: {lite_user_dir.exists()})")
    if test_deploy_dir.exists():
        print("\nArquivos ativos em test_deploy/.doxoade:")
        for f in sorted(test_deploy_dir.glob("*consult*")):
            mtime = datetime.datetime.fromtimestamp(f.stat().st_mtime).strftime("%H:%M:%S")
            print(f"  ↳ {f.name:<25} {f.stat().st_size:>8} bytes | Última escrita: {mtime}")
    hr("2. SONDA DE INTERPRETADOR PYTHON")
    py_txt = test_deploy_dir / "python_path.txt"
    py_exe = sys.executable
    if py_txt.exists():
        try:
            candidate = py_txt.read_text(encoding="utf-8").strip()
            if candidate and Path(candidate).exists():
                py_exe = candidate
                print(f"• Python via python_path.txt: {py_exe}")
        except Exception as e: print(f"⚠ Erro ao ler python_path.txt: {e}")
    else: print(f"• Python ativo no venv: {py_exe}")
    t0_py = time.perf_counter()
    res_py = subprocess.run([py_exe, "-c", "import sys; print(f'Python OK: {sys.version.split()[0]}')"], capture_output=True, text=True)
    dt_py = (time.perf_counter() - t0_py) * 1000
    print(f"• Teste de inicialização do Python: {res_py.stdout.strip()} ({dt_py:.1f}ms)")
    if res_py.returncode != 0: print(f"❌ ERRO no Python: {res_py.stderr}")
    hr("3. SONDA DE CONSULTA SQLITE FTS5")
    if not db_path.exists():
        print(f"❌ Banco não encontrado em: {db_path}")
        return
    t0_db = time.perf_counter()
    conn = sqlite3.connect(str(db_path), timeout=5.0)
    cursor = conn.cursor()
    cursor.execute("SELECT count(*) FROM docs;")
    total_docs = cursor.fetchone()[0]
    cursor.execute("SELECT count(*) FROM docs_fts;")
    total_fts = cursor.fetchone()[0]
    dt_conn = (time.perf_counter() - t0_db) * 1000
    print(f"• Conexão SQLite estabelecida em: {dt_conn:.2f}ms")
    print(f"• Registros em docs:     {total_docs}")
    print(f"• Registros em docs_fts: {total_fts}")
    t0_search = time.perf_counter()
    sql_search = """
        SELECT path, title, snippet(docs_fts, 3, '\x02', '\x03', '...', 18)
        FROM docs_fts
        WHERE docs_fts MATCH '"json"*'
        ORDER BY rank
        LIMIT 25;
        SELECT path, title, snippet(docs_fts, 3, '\x02', '\x03', '...', 18)
        FROM docs_fts
        WHERE docs_fts MATCH '"dataclass"*'
        ORDER BY rank
        LIMIT 25;
import sqlite3, re
from pathlib import Path
db_path = Path.home() / ".doxoade" / "consult_docs_fts5.db"
conn = sqlite3.connect(str(db_path), timeout=5.0)
fts_query = '"json"*'
sql = '''
    SELECT path, title, snippet(docs_fts, 3, '\\x02', '\\x03', '...', 18)
    FROM docs_fts
    WHERE docs_fts MATCH ?
    ORDER BY rank
    LIMIT 25;
'''
try: results = conn.execute(sql, (fts_query,)).fetchall()
except Exception: results = []
finally: conn.close()
def clean_lua_str(s):
    if not s: return ""
    clean = str(s).replace("\\r", "").replace("\\\\", "\\\\\\\\").replace('"', '\\\\"').replace("\\n", " ")
    return re.sub(r'[\\x00-\\x1f\\x7f-\\x9f]', '', clean)
lines = [
    "return {{",
    '  query = "json",',
    f'  total = {{len(results)}},',
    '  results = {{'
]
for path, title, snippet in results:
    lines.append('    {{')
    lines.append(f'      title = "{{clean_lua_str(title)}}",')
    lines.append(f'      path = "{{clean_lua_str(path)}}",')
    lines.append(f'      snippet = "{{clean_lua_str(snippet or title)}}"')
    lines.append('    }},')
lines.append('  }}')
lines.append('}}')
out_path = Path(r"{probe_out_lua}")
out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text('\\n'.join(lines), encoding="utf-8")
"""
    probe_run_py.write_text(script_content, encoding="utf-8")
    print(f"• Script de teste gravado em: {probe_run_py}")
    print(f"• Disparando subprocesso via {Path(py_exe).name}...")
    t0_spawn = time.perf_counter()
    proc = subprocess.run([py_exe, str(probe_run_py)], capture_output=True, text=True)
    dt_spawn = (time.perf_counter() - t0_spawn) * 1000
    print(f"  ↳ Retorno do processo: Código {proc.returncode} em {dt_spawn:.1f}ms")
    if proc.stderr: print(f"  ❌ STDERR do Python: {proc.stderr}")
    if probe_out_lua.exists():
        size = probe_out_lua.stat().st_size
        print(f"  ✔ Arquivo probe_output.lua GERADO com sucesso ({size} bytes)!")
    else: print(f"  ❌ FALHA: probe_output.lua NÃO foi gerado!")
    hr("5. VEREDICTO FORENSE DA SONDA")
    if dt_spawn < 1000 and probe_out_lua.exists():
        print("✅ [DIAGNÓSTICO] O pipeline Python + SQLite está operando em ALTÍSSIMA VELOCIDADE!")
        print(f"   Tempo total de spawn + gravação: {dt_spawn:.1f}ms (MUITO abaixo do teto de 5000ms do Doxly).")
        print("   Isso indica que o gargalo NÃO é o Python nem o SQLite, mas sim como o Lite XL")
        print("   está disparando o processo ou qual pasta ele está monitorando.")
    else: print(f"⚠️ [DIAGNÓSTICO] O processo demorou {dt_spawn:.1f}ms ou falhou.")
    pcall_remove = lambda p: p.unlink() if p.exists() else None
    pcall_remove(probe_run_py)
    pcall_remove(probe_out_lua)
    print("\n🦅 [HÓRUS] Sonda concluída com sucesso.\n")
if __name__ == "__main__": run_probe()
```

### ⚡ [Dionísio] `doxoade/commands/consult_systems/taskier_consult.md`
- **Complexity:** 30 | **Status:** stable_md
- **Functions:** 🎯 Visão Geral, 🔷 FASE 1 — Aprimoramento de Busca, Objetivo, Tasklist, Critérios de Aceite (DoD da Fase), 🔷 FASE 2 — Algoritmo de Suporte (Grafo de Relações), Objetivo, Tasklist, Critérios de Aceite (DoD da Fase), 🔷 FASE 3 — Expansão de Fontes, Objetivo, Tasklist, Critérios de Aceite (DoD da Fase), 🔷 FASE 4 — Revisão e QoL, Objetivo, Tasklist, Critérios de Aceite (DoD da Fase), 🔷 FASE 5 — Integração com IDE, Status, Tasklist (Preliminar)

````markdown
Vou criar o `taskier.md` como documento mestre de acompanhamento das 5 fases. Este será o rascunho inicial que você pode atualizar conforme avança.
<write_to_file>
<path>doxoade/docs/Protocols/taskier_consult_2.md</path>
<content># 📋 TASKIER — Consult 2.0 (5 Fases)
**Protocolo:** ProDeNov 1.2.1 | **Data:** 21/11/2026  
**Status:** 📝 Rascunho Inicial  
**Objetivo:** Documento mestre de acompanhamento das 5 fases de expansão do Consult
---
## 🎯 Visão Geral
```
[FASE 1] Busca Inteligente (3-4 dias)
    ↓
[FASE 2] Grafo de Relações (5-6 dias)
    ↓
[FASE 3] Expansão de Fontes (4-5 dias)
    ↓
[FASE 4] Revisão e QoL (2-3 dias)
    ↓
[FASE 5] Integração com IDE (TBD)
```
---
## 🔷 FASE 1 — Aprimoramento de Busca
### Objetivo
Transformar busca FTS5 bruta em motor contextual com expansão de queries e re-ranking.
### Tasklist
- [ ] **T1.1** Criar `query_expander.py` com dicionário de sinônimos Python
  - **Arquivo:** `consult_systems/query_expander.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Expande "async" → ["asyncio", "coroutine", "await", "concorrente"]
  - **Tempo estimado:** 2h
- [ ] **T1.2** Adicionar campos `tags`, `difficulty`, `related_paths` na tabela `docs`
  - **Arquivo:** `consult_systems/doc_indexer.py` (modificação schema)
  - **Complexidade:** Baixa
  - **DoD:** Migration roda sem perder dados existentes
  - **Tempo estimado:** 1h
- [ ] **T1.3** Implementar `DifficultyClassifier` automático
  - **Arquivo:** `consult_systems/difficulty_classifier.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Classifica docs como beginner/intermediate/advanced com 80%+ precisão
  - **Tempo estimado:** 2h
- [ ] **T1.4** Re-ranking em `doc_indexer.py`: combinar FTS5 rank + boost por categoria
  - **Arquivo:** `consult_systems/doc_indexer.py` (modificação)
  - **Complexidade:** Alta
  - **DoD:** Busca "decorator" retorna PEP 318 no top-3
  - **Tempo estimado:** 3h
- [ ] **T1.5** Adicionar flags `--expand`, `--strict`, `--related` no CLI
  - **Arquivo:** `consult_systems/cmd_consult.py` (modificação)
  - **Complexidade:** Baixa
  - **DoD:** `doxoade consult search --expand "async"` funciona
  - **Tempo estimado:** 1h
- [ ] **T1.6** Script de migração para popular `tags` e `difficulty` em docs existentes
  - **Arquivo:** `consult_systems/migrate_metadata.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Popula 100% dos docs existentes em < 5min
  - **Tempo estimado:** 2h
### Critérios de Aceite (DoD da Fase)
- ✅ Busca por "como usar async" retorna documentos de asyncio + exemplos práticos (top-5)
- ✅ Busca por "decorator" retorna PEP 318 + cheatsheet + exemplos do TheAlgorithms
- ✅ Tempo de busca < 50ms (Celeron N2808)
- ✅ `--expand` adiciona 30-50% mais resultados relevantes
- ✅ `--strict` mantém comportamento atual (FTS5 puro)
---
## 🔷 FASE 2 — Algoritmo de Suporte (Grafo de Relações)
### Objetivo
Construir grafo de co-ocorrência e taxonomia automática (word-tree) sem IA.
### Tasklist
- [ ] **T2.1** Criar `relation_graph.py`: extrai keywords, constrói matriz de co-ocorrência
  - **Arquivo:** `consult_systems/relation_graph.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Matriz de co-ocorrência para 2000 docs em < 2min
  - **Tempo estimado:** 4h
- [ ] **T2.2** Criar tabela `relation_graph(term_a, term_b, weight)` no SQLite
  - **Arquivo:** `consult_systems/doc_indexer.py` (schema)
  - **Complexidade:** Baixa
  - **DoD:** Tabela criada com índice composto
  - **Tempo estimado:** 30min
- [ ] **T2.3** Criar `taxonomy_builder.py`: analisa paths e constrói taxonomia
  - **Arquivo:** `consult_systems/taxonomy_builder.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Taxonomia python/basic → python/advanced funcional
  - **Tempo estimado:** 2h
- [ ] **T2.4** Criar tabela `doc_relations(path_a, path_b, similarity)` com índice Jaccard
  - **Arquivo:** `consult_systems/doc_indexer.py` (schema)
  - **Complexidade:** Baixa
  - **DoD:** Similaridade Jaccard calculada para todos os pares com sim > 0.3
  - **Tempo estimado:** 1h
- [ ] **T2.5** Implementar word-tree: trie de prefixos dos 500 termos mais frequentes
  - **Arquivo:** `consult_systems/word_tree.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Autocomplete "dec" → ["decorator", "decorators", "decoration"]
  - **Tempo estimado:** 3h
- [ ] **T2.6** Integrar grafo no `search()`: enriquece com `related_docs` (top-5 por Jaccard)
  - **Arquivo:** `consult_systems/doc_indexer.py` (modificação)
  - **Complexidade:** Alta
  - **DoD:** `consult search "asyncio"` retorna top-5 + 3 docs relacionados
  - **Tempo estimado:** 3h
- [ ] **T2.7** Criar comando `doxoade consult graph <term>`: mostra grafo de relações
  - **Arquivo:** `consult_systems/cmd_consult.py` (modificação)
  - **Complexidade:** Média
  - **DoD:** `consult graph "decorator"` mostra termos co-ocorrentes + docs relacionados
  - **Tempo estimado:** 2h
- [ ] **T2.8** Script de build inicial do grafo (rodar uma vez após ingestão)
  - **Arquivo:** `consult_systems/build_graph.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Grafo construído em < 2min para 2000 docs, tamanho < 5MB
  - **Tempo estimado:** 2h
### Critérios de Aceite (DoD da Fase)
- ✅ `consult search "asyncio"` retorna top-5 + 3 docs relacionados (via Jaccard)
- ✅ `consult graph "decorator"` mostra: termos co-ocorrentes + docs relacionados + taxonomia
- ✅ Word-tree permite autocomplete: "dec" → ["decorator", "decorators", "decoration"]
- ✅ Grafo construído em < 2min para 2000 docs
- ✅ Tamanho do grafo em disco < 5MB
---
## 🔷 FASE 3 — Expansão de Fontes
### Objetivo
Adicionar fontes de Python avançado + Sistemas + metodologias de P&D.
### Tasklist
- [ ] **T3.1** Criar `effective_python_converter.py` (90 dicas, ~300KB)
  - **Arquivo:** `consult_systems/converters/effective_python_converter.py` (novo)
  - **Complexidade:** Média
  - **DoD:** 90 dicas indexadas, busca "item 42" retorna dica correta
  - **Tempo estimado:** 3h
- [ ] **T3.2** Criar `fluent_python_converter.py` (capítulos selecionados, ~2MB)
  - **Arquivo:** `consult_systems/converters/fluent_python_converter.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Capítulos de metaclasses, descritores, concurrency indexados
  - **Tempo estimado:** 4h
- [ ] **T3.3** Criar `c_kr_converter.py` (K&R capítulos essenciais, ~1MB)
  - **Arquivo:** `consult_systems/converters/c_kr_converter.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Capítulos de pointers, structs, memory indexados
  - **Tempo estimado:** 4h
- [ ] **T3.4** Criar `linux_sysprog_converter.py` (excerpts, ~1.5MB)
  - **Arquivo:** `consult_systems/converters/linux_sysprog_converter.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Process management, IPC, file systems indexados
  - **Tempo estimado:** 4h
- [ ] **T3.5** Criar `assembly_x86_converter.py` (guia selecionado, ~800KB)
  - **Arquivo:** `consult_systems/converters/assembly_x86_converter.py` (novo)
  - **Complexidade:** Alta
  - **DoD:** Instruções básicas, registradores, calling conventions indexados
  - **Tempo estimado:** 3h
- [ ] **T3.6** Criar `lua_reference_converter.py` (manual completo, ~1MB)
  - **Arquivo:** `consult_systems/converters/lua_reference_converter.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Manual Lua 5.4 completo indexado
  - **Tempo estimado:** 3h
- [ ] **T3.7** Criar `methodology_converter.py` (Polya + Pragmatic + Clean Code, ~500KB)
  - **Arquivo:** `consult_systems/converters/methodology_converter.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Metodologias de P&D e boas práticas indexadas
  - **Tempo estimado:** 2h
- [ ] **T3.8** Registrar todos no `_get_converter_registry()`
  - **Arquivo:** `consult_systems/cmd_consult.py` (modificação)
  - **Complexidade:** Baixa
  - **DoD:** `doxoade consult ingest effective_python` funciona
  - **Tempo estimado:** 30min
- [ ] **T3.9** Testar ingestão: `doxoade consult ingest all` completa em < 10min
  - **Arquivo:** N/A (teste)
  - **Complexidade:** Baixa
  - **DoD:** +1500 novos documentos indexados, banco final < 60MB
  - **Tempo estimado:** 1h
### Critérios de Aceite (DoD da Fase)
- ✅ +1500 novos documentos indexados
- ✅ Banco final < 60MB
- ✅ Busca por "pointer in C" retorna K&R + Linux SysProg
- ✅ Busca por "x86 mov instruction" retorna assembly guide
- ✅ Busca por "problem solving" retorna Polya + Pragmatic Programmer
---
## 🔷 FASE 4 — Revisão e QoL
### Objetivo
Polish final: UX, performance, documentação, testes de regressão.
### Tasklist
- [ ] **T4.1** Otimizar queries SQLite: adicionar índices em `category`, `difficulty`, `tags`
  - **Arquivo:** `consult_systems/doc_indexer.py` (modificação)
  - **Complexidade:** Baixa
  - **DoD:** Tempo médio de busca < 30ms
  - **Tempo estimado:** 1h
- [ ] **T4.2** Adicionar cache LRU para buscas frequentes (últimas 50 queries)
  - **Arquivo:** `consult_systems/doc_indexer.py` (modificação)
  - **Complexidade:** Média
  - **DoD:** Busca repetida 10x mais rápida
  - **Tempo estimado:** 2h
- [ ] **T4.3** Melhorar output do CLI: cores, formatação, snippets mais legíveis
  - **Arquivo:** `consult_systems/consult_renderer.py` (modificação)
  - **Complexidade:** Média
  - **DoD:** Output visualmente consistente com DoxColors
  - **Tempo estimado:** 2h
- [ ] **T4.4** Criar `doxoade consult stats`: mostra estatísticas do banco
  - **Arquivo:** `consult_systems/cmd_consult.py` (modificação)
  - **Complexidade:** Baixa
  - **DoD:** Mostra total docs, categorias, tamanho do banco
  - **Tempo estimado:** 1h
- [ ] **T4.5** Documentar novo sistema no README
  - **Arquivo:** `consult_systems/README.md` (modificação)
  - **Complexidade:** Baixa
  - **DoD:** Exemplos completos de uso, flags, arquitetura
  - **Tempo estimado:** 2h
- [ ] **T4.6** Criar suite de testes: 20 queries canônicas com resultados esperados
  - **Arquivo:** `tests/test_consult_queries.py` (novo)
  - **Complexidade:** Média
  - **DoD:** Suite passa 100% (20/20 queries canônicas)
  - **Tempo estimado:** 3h
- [ ] **T4.7** Teste de carga: 100 buscas consecutivas, medir tempo médio e pico de RAM
  - **Arquivo:** N/A (teste)
  - **Complexidade:** Baixa
  - **DoD:** Pico de RAM < 80MB, tempo médio < 30ms
  - **Tempo estimado:** 1h
- [ ] **T4.8** Revisar todos os converters: garantir que nenhum quebra com URLs mudadas
  - **Arquivo:** `consult_systems/converters/*.py` (revisão)
  - **Complexidade:** Média
  - **DoD:** Todos os converters funcionam com URLs atuais
  - **Tempo estimado:** 2h
### Critérios de Aceite (DoD da Fase)
- ✅ Tempo médio de busca < 30ms
- ✅ Pico de RAM < 80MB durante buscas
- ✅ Suite de testes passa 100% (20/20 queries canônicas)
- ✅ README atualizado com exemplos completos
- ✅ Zero erros de sintaxe ou imports em `doxoade panel --fast`
---
## 🔷 FASE 5 — Integração com IDE
### Status
⏳ **Aguardando apresentação da IDE pelo Victor**
### Tasklist (Preliminar)
- [ ] **T5.1** Definir pontos de integração com a IDE
  - **Arquivo:** TBD
  - **Complexidade:** Alta
  - **DoD:** Documento de arquitetura de integração
  - **Tempo estimado:** TBD
- [ ] **T5.2** Expor API Lua para o Doxly/Lite XL
  - **Arquivo:** TBD
  - **Complexidade:** Alta
  - **DoD:** API funcional para busca e leitura de docs
  - **Tempo estimado:** TBD
- [ ] **T5.3** Renderizar resultados no dock lateral
  - **Arquivo:** TBD
  - **Complexidade:** Alta
  - **DoD:** Resultados visíveis no dock da IDE
  - **Tempo estimado:** TBD
- [ ] **T5.4** Ctrl+F no leitor de docs
  - **Arquivo:** `template/08_pot_panel.lua` (modificação)
  - **Complexidade:** Média
  - **DoD:** Ctrl+F funcional no ConsultDocReaderView
  - **Tempo estimado:** TBD
### Critérios de Aceite (DoD da Fase)
- ⏳ TBD (depende da apresentação da IDE)
---
## 📊 Resumo de Esforço
| Fase | Tarefas | Tempo Estimado | Prioridade |
|---|---|---|---|
| **1. Busca Inteligente** | 6 | ~11h | 🔴 Alta |
| **2. Grafo de Relações** | 8 | ~19h | 🔴 Alta |
| **3. Expansão de Fontes** | 9 | ~24h | 🟡 Média |
| **4. Revisão e QoL** | 8 | ~14h | 🟡 Média |
| **5. IDE Integration** | 4 | TBD | ⏳ Aguardando |
| **TOTAL** | **35** | **~68h** | |
---
## 🎯 Próximos Passos
1. **Revisar este taskier.md** e ajustar prioridades/estimativas
2. **Iniciar Fase 1** com T1.1 (QueryExpander)
3. **Atualizar checkboxes** conforme tarefas são completadas
4. **Criar branches** para cada fase (feature/consult-fase-1, etc.)
---
## 📝 Notas
- Este documento é vivo e deve ser atualizado conforme o progresso
- Estimativas de tempo são aproximadas e podem variar
- Prioridades podem ser ajustadas conforme necessidade do projeto
- Fase 5 depende da apresentação da IDE pelo Victor
---
**Última atualização:** 21/11/2026  
**Responsável:** Victor Alexandre  
**Revisor:** Qwen3.7
</content>
</write_to_file>
Criei o `taskier.md` como documento mestre de acompanhamento. Ele organiza as 5 fases em 35 tarefas granulares com:
- **Checkboxes** para marcar progresso
- **Metadados** por tarefa (arquivo, complexidade, DoD, tempo estimado)
- **Critérios de aceite** claros por fase
- **Resumo de esforço** total (~68h estimadas)
O documento está em `doxoade/docs/Protocols/taskier_consult_2.md` e pronto para você revisar e começar a Fase 1.
Quer que eu ajuste alguma estimativa ou prioridade antes de começarmos a implementação?
---
Excelente! A **Fase 0 — Placeholder & Aquecimento** está completa.
## 📊 Resumo do que foi criado
### 6 Arquivos Placeholder
1. **`query_expander.py`** — Expansão de queries com sinônimos Python
2. **`difficulty_classifier.py`** — Classificação automática de dificuldade
3. **`relation_graph.py`** — Grafo de co-ocorrência e similaridade Jaccard
4. **`taxonomy_builder.py`** — Taxonomia automática baseada em paths
5. **`word_tree.py`** — Trie de prefixos para autocomplete
6. **`migrate_metadata.py`** — Script de migração de metadados
### Características dos Placeholders
- ✅ **Interfaces públicas definidas** — Classes e métodos com assinaturas completas
- ✅ **Docstrings detalhados** — Explicam o que cada método fará na implementação real
- ✅ **Métodos stub** — Levantam `NotImplementedError` com mensagens claras
- ✅ **Testes básicos** — Cada arquivo tem `if __name__ == "__main__"` para validação
- ✅ **Imports funcionais** — Todos testados e funcionando
### Documentação
- ✅ **`taskier_fase0_placeholder.md`** — Documento mestre da fase
- ✅ **`taskier_consult_2.md`** — Atualizado com status da Fase 0
## 🎯 Princípio Atingido
> "O rascunho garante que a pintura seja feita com excelência."
````

### ⚡ [Dionísio] `doxoade/commands/consult_systems/taskier_fase0_placeholder.md`
- **Complexity:** 13 | **Status:** stable_md
- **Functions:** 🔥 FASE 0 — PLACEHOLDER & AQUECIMENTO, 🎯 Princípio do Placeholder, 📋 Tasklist da Fase 0, 1. Query Expander (Fase 1), 2. Difficulty Classifier (Fase 1), 3. Relation Graph (Fase 2), 4. Taxonomy Builder (Fase 2), 5. Word Tree (Fase 2), 6. Migration Script (Fase 1), 🏗️ Estrutura de Arquivos Criada, ✅ Critérios de Aceite (DoD da Fase 0), 🎯 Próximo Passo

````markdown
# 🔥 FASE 0 — PLACEHOLDER & AQUECIMENTO
**Protocolo:** ProDeNov 1.2.1 | **Data:** 21/11/2026  
**Status:** 🟡 Em Progresso  
**Objetivo:** Criar esqueletos estruturais dos módulos para validar arquitetura antes da implementação
---
## 🎯 Princípio do Placeholder
> "O rascunho garante que a pintura seja feita com excelência."
Esta fase não implementa lógica real, mas:
- ✅ Define interfaces públicas (classes, métodos, assinaturas)
- ✅ Estabelece contratos entre módulos
- ✅ Valida que imports funcionam
- ✅ Permite testar o fluxo básico
- ✅ Documenta o que cada módulo fará
---
## 📋 Tasklist da Fase 0
### 1. Query Expander (Fase 1)
- [ ] **T0.1** Criar `query_expander.py` com classe `QueryExpander`
  - Método: `expand(query: str) -> List[str]`
  - Método: `_load_synonyms() -> Dict[str, List[str]]`
  - **Status:** 🟡 Placeholder criado
### 2. Difficulty Classifier (Fase 1)
- [ ] **T0.2** Criar `difficulty_classifier.py` com classe `DifficultyClassifier`
  - Método: `classify(content: str) -> str`
  - Método: `_calculate_scores(content: str) -> Dict[str, int]`
  - **Status:** 🟡 Placeholder criado
### 3. Relation Graph (Fase 2)
- [ ] **T0.3** Criar `relation_graph.py` com classe `RelationGraph`
  - Método: `build_graph(docs: List[Dict]) -> None`
  - Método: `get_related_terms(term: str, limit: int = 10) -> List[Tuple[str, float]]`
  - Método: `get_related_docs(path: str, limit: int = 5) -> List[Tuple[str, float]]`
  - **Status:** 🟡 Placeholder criado
### 4. Taxonomy Builder (Fase 2)
- [ ] **T0.4** Criar `taxonomy_builder.py` com classe `TaxonomyBuilder`
  - Método: `build_taxonomy(paths: List[str]) -> Dict[str, List[str]]`
  - Método: `get_hierarchy(path: str) -> List[str]`
  - **Status:** 🟡 Placeholder criado
### 5. Word Tree (Fase 2)
- [ ] **T0.5** Criar `word_tree.py` com classe `WordTree`
  - Método: `build_from_corpus(docs: List[Dict]) -> None`
  - Método: `autocomplete(prefix: str, limit: int = 10) -> List[str]`
  - Método: `get_subtree(term: str) -> List[str]`
  - **Status:** 🟡 Placeholder criado
### 6. Migration Script (Fase 1)
- [ ] **T0.6** Criar `migrate_metadata.py` com função `migrate_all()`
  - Função: `migrate_all(db_path: Path) -> int`
  - **Status:** 🟡 Placeholder criado
---
## 🏗️ Estrutura de Arquivos Criada
```
doxoade/commands/consult_systems/
├── query_expander.py          # 🆕 Placeholder
├── difficulty_classifier.py   # 🆕 Placeholder
├── relation_graph.py          # 🆕 Placeholder
├── taxonomy_builder.py        # 🆕 Placeholder
├── word_tree.py               # 🆕 Placeholder
└── migrate_metadata.py        # 🆕 Placeholder
```
---
## ✅ Critérios de Aceite (DoD da Fase 0)
- [ ] Todos os 6 arquivos placeholder criados
- [ ] Imports funcionam sem erro (`python -c "from query_expander import QueryExpander"`)
- [ ] Classes têm métodos stub (raise NotImplementedError ou return None)
- [ ] Docstrings explicam o que cada método fará
- [ ] Zero lógica real implementada (apenas estrutura)
---
## 🎯 Próximo Passo
Após completar a Fase 0, iniciaremos a **Fase 1** com implementação real:
1. `QueryExpander` com dicionário de sinônimos Python
2. `DifficultyClassifier` com indicadores de nível
3. Integração no `doc_indexer.py`
---
**Última atualização:** 21/11/2026  
**Responsável:** Victor Alexandre A. A. (olDox222)
**Revisor:** Qwen3.7
---
fase concluida
````

### ⚡ [Hades] `doxoade/commands/consult_systems/taxonomy_builder.py`
- **Complexity:** 25 | **Status:** stable
- **Functions:** __init__, _is_noise, build_taxonomy, build_from_docs_db, get_doc_count, get_node_summary, get_hierarchy, get_children, get_siblings, get_root_categories, get_depth, is_leaf, _extract_parent, _extract_name, render_tree, _render_tree_recursive

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
from typing import List, Dict, Set, Optional, Any
from pathlib import Path
from collections import defaultdict
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
class TaxonomyBuilder:
    NOISE_TOKENS = {
        'genindex', 'genindex-all', 'genindex-symbols', 'py-modindex',
        'search', 'index', 'about', 'bugs', 'contents', 'copyright',
        'download', 'glossary', 'license', 'whatsnew-index',
    }
    def __init__(self, filter_noise: bool = True):
        self.taxonomy: Dict[str, List[str]] = {}
        self._built = False
        self.filter_noise = filter_noise
        self._all_paths: List[str] = []
        self._all_paths_set: Set[str] = set()
    def _is_noise(self, path: str) -> bool:
        if not self.filter_noise: return False
        if '/' not in path and path.endswith('.html'):
            stem = path[:-5].split('-')[0] if '-' in path else path[:-5]
            if stem.lower() in self.NOISE_TOKENS or path.startswith('genindex'): return True
        if path.startswith('genindex'): return True
        return False
    def build_taxonomy(self, paths: List[str]) -> Dict[str, List[str]]:
        self.taxonomy = {}
        self._all_paths = []
        children_map: Dict[str, Set[str]] = defaultdict(set)
        for path in paths:
            if not path or not path.strip(): continue
            if self._is_noise(path): continue
            self._all_paths.append(path)
            parts = path.split('/')
            for i in range(len(parts)):
                parent = '/'.join(parts[:i]) if i > 0 else ''
                child = parts[i]
                if parent or i == 0:  
                    children_map[parent].add(child)
        for parent in sorted(children_map.keys()):
            children = sorted(children_map[parent])
            if children: self.taxonomy[parent] = children
        self._all_paths_set = set(self._all_paths)
        self._built = True
        return self.taxonomy
    def build_from_docs_db(self, db_path: Optional[Path] = None) -> Dict[str, List[str]]:
        import sqlite3
        if db_path is None: db_path = Path.home() / ".doxoade" / "consult_docs_fts5.db"
        if not db_path.exists(): return {}
        conn = sqlite3.connect(str(db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT path FROM docs;")
            paths = [row[0] for row in cursor.fetchall() if row[0]]
            return self.build_taxonomy(paths)
        finally: conn.close()
    def get_doc_count(self, path: str) -> int:
        if not path: return len(self._all_paths)
        count = 0
        prefix = path + "/"
        for p in self._all_paths:
            if p == path or p.startswith(prefix): count += 1
        return count
    def get_node_summary(self, path: str) -> Dict[str, Any]:
        children = self.get_children(path)
        subcategories: Dict[str, int] = {}
        documents: List[str] = []
        for child in children:
            child_path = f"{path}/{child}" if path else child
            prefix = child_path + "/"
            has_descendants = any(p.startswith(prefix) for p in self._all_paths)
            if has_descendants: subcategories[child_path] = self.get_doc_count(child_path)
            else: documents.append(child_path)
        return {
            "path": path,
            "total_docs": self.get_doc_count(path),
            "subcategories": subcategories,
            "documents": documents,
        }
    def get_hierarchy(self, path: str) -> List[str]:
        parts = path.split('/')
        hierarchy = []
        for i in range(1, len(parts) + 1): hierarchy.append('/'.join(parts[:i]))
        return hierarchy
    def get_children(self, path: str) -> List[str]:
        if not self._built: return []
        return self.taxonomy.get(path, [])
    def get_siblings(self, path: str) -> List[str]:
        parent = self._extract_parent(path)
        children = self.get_children(parent)
        name = self._extract_name(path)
        return [c for c in children if c != name]
    def get_root_categories(self) -> List[str]: return self.get_children('')
    def get_depth(self, path: str) -> int: return len(path.split('/')) - 1 if '/' in path else 0
    def is_leaf(self, path: str) -> bool: return len(self.get_children(path)) == 0
    def _extract_parent(self, path: str) -> str:
        parts = path.rsplit('/', 1)
        return parts[0] if len(parts) > 1 else ""
    def _extract_name(self, path: str) -> str: return path.rsplit('/', 1)[-1]
    def render_tree(self, max_depth: int = 3, prefix: str = "") -> str:
        if not self._built: return "Taxonomia não construída."
        lines = []
        self._render_tree_recursive('', lines, max_depth, 0, prefix)
        return '\n'.join(lines)
    def _render_tree_recursive(self, path: str, lines: List[str],
                               max_depth: int, current_depth: int,
                               prefix: str) -> None:
        if current_depth > max_depth: return
        children = self.get_children(path)
        for i, child in enumerate(children):
            is_last = (i == len(children) - 1)
            connector = "└── " if is_last else "├── "
            child_path = f"{path}/{child}" if path else child
            count = self.get_doc_count(child_path)
            count_label = f" ({count})" if count > 0 else ""
            lines.append(f"{prefix}{connector}{child}{count_label}")
            next_prefix = prefix + ("    " if is_last else "│   ")
            self._render_tree_recursive(
                child_path, lines, max_depth, current_depth + 1, next_prefix
            )
if __name__ == "__main__":
    print("🌳 TaxonomyBuilder — Implementação da Fase 2")
    print("=" * 60)
    builder = TaxonomyBuilder()
    test_paths = [
        "python/basic/variables",
        "python/basic/functions",
        "python/stdlib/asyncio",
        "python/stdlib/os",
        "python/stdlib/sys",
        "python/algorithms/sorts",
        "python/algorithms/searches",
        "python/peps/pep_0008",
        "python/peps/pep_0484",
        "c/gcc/porting/gcc-13",
        "c/gcc/porting/gcc-14",
        "c/clang/diag",
        "git/github/day_01",
        "git/github/day_02",
    ]
    print("\n📊 Teste 1: Build com paths sintéticos")
    taxonomy = builder.build_taxonomy(test_paths)
    print(f"   Categorias raiz: {builder.get_root_categories()}")
    print(f"   Total de nós: {len(taxonomy)}")
    print(f"   Total de docs: {builder.get_doc_count('')}")
    print("\n📊 Teste 2: Contagem de documentos por categoria")
    print(f"   python: {builder.get_doc_count('python')} docs")
    print(f"   python/basic: {builder.get_doc_count('python/basic')} docs")
    print(f"   python/peps: {builder.get_doc_count('python/peps')} docs")
    print(f"   c: {builder.get_doc_count('c')} docs")
    print(f"   git: {builder.get_doc_count('git')} docs")
    print("\n📊 Teste 3: Resumo do nó raiz (drill-down)")
    summary = builder.get_node_summary('')
    print(f"   Total: {summary['total_docs']} docs")
    print(f"   Subcategorias: {summary['subcategories']}")
    print(f"   Documentos diretos: {summary['documents']}")
    print("\n📊 Teste 4: Resumo de 'python' (drill-down)")
    summary = builder.get_node_summary('python')
    print(f"   Total: {summary['total_docs']} docs")
    print(f"   Subcategorias: {summary['subcategories']}")
    print(f"   Documentos diretos: {summary['documents']}")
    print("\n📊 Teste 5: Resumo de 'python/peps' (folhas)")
    summary = builder.get_node_summary('python/peps')
    print(f"   Total: {summary['total_docs']} docs")
    print(f"   Subcategorias: {summary['subcategories']}")
    print(f"   Documentos: {summary['documents']}")
    print("\n📊 Teste 6: Hierarquia e irmãos")
    print(f"   Hierarquia de 'python/stdlib/asyncio': {builder.get_hierarchy('python/stdlib/asyncio')}")
    print(f"   Irmãos de 'python/stdlib/asyncio': {builder.get_siblings('python/stdlib/asyncio')}")
    print("\n📊 Teste 7: Renderização da árvore com contagens")
    tree = builder.render_tree(max_depth=3)
    print(tree)
    print("\n" + "=" * 60)
    print("✅ TaxonomyBuilder funcional — pronto para o comando 'map'!")
```

### ⚡ [Dionísio] `doxoade/commands/consult_systems/test_canonical_queries.py`
- **Complexity:** 14 | **Status:** stable
- **Functions:** run_canonical_tests, run_load_test
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import sys
import os
from pathlib import Path
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
try: from .doc_indexer import DocIndexer
except ImportError: from commands.consult_systems.doc_indexer import DocIndexer
CANONICAL_QUERIES = [
    ("asyncio", 5, "python"),
    ("decorator", 3, "python"),
    ("type hints", 3, "python"),
    ("PEP 8", 2, "peps"),
    ("list comprehension", 3, "python"),
    ("context manager", 3, "python"),
    ("metaclass", 2, "python"),
    ("generator yield", 3, "python"),
    ("exception handling", 3, "python"),
    ("dataclass", 2, "python"),
    ("typing Protocol", 2, "python"),
    ("binary search", 2, "algorithms"),
    ("binary tree", 2, "algorithms"),
    ("hash table", 2, "algorithms"),
    ("git commit", 2, "git"),
    ("pytest fixture", 2, "automation"),
    ("click command", 2, "automation"),
    ("rich console", 2, "automation"),
    ("sqlite3", 3, "python"),
    ("json loads", 3, "python"),
]
def run_canonical_tests(verbose: bool = True) -> dict:
    indexer = DocIndexer()
    if not indexer.db_path.exists():
        print(f"❌ Banco não encontrado: {indexer.db_path}")
        return {"total": 0, "passed": 0, "failed": 0, "results": []}
    results = []
    passed = 0
    failed = 0
    if verbose:
        print("\n" + "=" * 70)
        print("🧪 SUITE DE TESTES CANÔNICOS - MOTOR DE BUSCA CONSULT")
        print("=" * 70)
    for query, min_results, expected_substring in CANONICAL_QUERIES:
        search_results = indexer.search(query, limit=25)
        num_results = len(search_results)
        has_enough = num_results >= min_results
        has_expected = any(
            expected_substring in path.lower() or expected_substring in title.lower()
            for path, title, _ in search_results
        ) if search_results else False
        test_passed = has_enough and has_expected
        if test_passed:
            passed += 1
            status = "✅ PASS"
        else:
            failed += 1
            status = "❌ FAIL"
        result = {
            "query": query,
            "num_results": num_results,
            "min_expected": min_results,
            "expected_substring": expected_substring,
            "has_enough": has_enough,
            "has_expected": has_expected,
            "passed": test_passed,
            "top_results": [(p, t) for p, t, _ in search_results[:3]],
        }
        results.append(result)
        if verbose:
            print(f"\n{status} Query: '{query}'")
            print(f"   Resultados: {num_results} (mínimo: {min_results})")
            print(f"   Esperado: substring '{expected_substring}'")
            print(f"   Top 3 resultados:")
            for path, title in result["top_results"]:
                print(f"      • {title}")
                print(f"        ↳ {path}")
    if verbose:
        print("\n" + "=" * 70)
        print(f"📊 RESUMO: {passed}/{len(CANONICAL_QUERIES)} testes passaram ({100*passed/len(CANONICAL_QUERIES):.1f}%)")
        print("=" * 70)
    return {
        "total": len(CANONICAL_QUERIES),
        "passed": passed,
        "failed": failed,
        "results": results,
    }
def run_load_test(num_queries: int = 100, verbose: bool = True) -> dict:
    import time
    indexer = DocIndexer()
    if not indexer.db_path.exists():
        print(f"❌ Banco não encontrado: {indexer.db_path}")
        return {"error": "Banco não encontrado"}
    load_queries = [
        "asyncio", "decorator", "type hints", "PEP 8", "list comprehension",
        "context manager", "metaclass", "generator", "exception", "dataclass",
        "typing", "binary search", "binary tree", "hash", "git",
        "pytest", "click", "rich", "sqlite3", "json",
    ]
    if verbose:
        print("\n" + "=" * 70)
        print(f"🚀 TESTE DE CARGA - {num_queries} BUSCAS CONSECUTIVAS")
        print("=" * 70)
    times = []
    t_start = time.perf_counter()
    for i in range(num_queries):
        query = load_queries[i % len(load_queries)]
        t_query_start = time.perf_counter()
        results = indexer.search(query, limit=25)
        t_query_end = time.perf_counter()
        query_time_ms = (t_query_end - t_query_start) * 1000
        times.append(query_time_ms)
        if verbose and (i + 1) % 10 == 0: print(f"   [{i+1}/{num_queries}] Query '{query}': {query_time_ms:.2f}ms ({len(results)} resultados)")
    t_end = time.perf_counter()
    total_time_ms = (t_end - t_start) * 1000
    stats = {
        "total_queries": num_queries,
        "total_time_ms": total_time_ms,
        "avg_time_ms": total_time_ms / num_queries,
        "min_time_ms": min(times),
        "max_time_ms": max(times),
        "p50_time_ms": sorted(times)[len(times) // 2],
        "p95_time_ms": sorted(times)[int(len(times) * 0.95)],
    }
    if verbose:
        print("\n" + "=" * 70)
        print("📊 ESTATÍSTICAS DE PERFORMANCE:")
        print(f"   Total de queries: {num_queries}")
        print(f"   Tempo total: {total_time_ms:.2f}ms")
        print(f"   Tempo médio: {stats['avg_time_ms']:.2f}ms")
        print(f"   Tempo mínimo: {stats['min_time_ms']:.2f}ms")
        print(f"   Tempo máximo: {stats['max_time_ms']:.2f}ms")
        print(f"   P50 (mediana): {stats['p50_time_ms']:.2f}ms")
        print(f"   P95: {stats['p95_time_ms']:.2f}ms")
        print("=" * 70)
    return stats
if __name__ == "__main__":
    print("🧪 Executando testes canônicos...")
    canonical_results = run_canonical_tests(verbose=True)
    print("\n" + "=" * 70)
    print("🚀 Executando teste de carga...")
    load_stats = run_load_test(num_queries=100, verbose=True)
    print("\n" + "=" * 70)
    print("✅ TESTES CONCLUÍDOS")
    print("=" * 70)
```

### ⚡ [Poseidon] `doxoade/commands/consult_systems/test_pedagogical_flow.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** test_map_loading, test_event_recording, test_next_node_calculation, test_triangulation, main

```python
#!/usr/bin/env python3
import sys
import os
from pathlib import Path
_base_dir = Path(__file__).parent.parent.parent.parent
if str(_base_dir) not in sys.path: sys.path.insert(0, str(_base_dir))
def test_map_loading():
    print("\n" + "=" * 70)
    print("🗺️  TESTE 1: Carregamento do Mapa Pedagógico")
    print("=" * 70)
    from doxoade.commands.consult_systems.learn_map import LearnMap
    mapper = LearnMap()
    mapper.init_db()
    count = mapper.load_from_json()
    assert count > 0, f"Esperava > 0 nós, mas carregou {count}"
    print(f"✓ Mapa carregado com {count} nós")
    prereqs = mapper.get_prerequisites("operators")
    assert "var_types" in prereqs, "operators deveria depender de var_types"
    print("✓ Pré-requisitos validados")
    return True
def test_event_recording():
    print("\n" + "=" * 70)
    print("📊 TESTE 2: Registro de Eventos")
    print("=" * 70)
    from doxoade.commands.consult_systems.learn_events import LearnEvents
    events = LearnEvents()
    events.record_query("variáveis", 5)
    events.record_read("python/basic/py4e/ch02_02_variables", node_id="var_types")
    events.record_node_complete("var_types")
    state = events.derive_state()
    assert "var_types" in state["completed_nodes"], "var_types deveria estar em completed_nodes"
    print(f"✓ Evento de conclusão registrado: {state['completed_nodes']}")
    return True
def test_next_node_calculation():
    print("\n" + "=" * 70)
    print("➡️  TESTE 3: Cálculo do Próximo Nó")
    print("=" * 70)
    from doxoade.commands.consult_systems.learn_map import LearnMap
    from doxoade.commands.consult_systems.learn_events import LearnEvents
    mapper = LearnMap()
    mapper.init_db()
    mapper.load_from_json()
    events = LearnEvents()
    state = events.derive_state()
    completed_set = set(state["completed_nodes"])
    next_nodes = mapper.get_next_nodes_for(completed_set, limit=5)
    assert len(next_nodes) > 0, "Deveria haver pelo menos 1 nó elegível"
    first_node = next_nodes[0]["id"]
    assert first_node == "operators", f"Esperava 'operators', mas got '{first_node}'"
    print(f"✓ Próximo nó calculado corretamente: {first_node}")
    return True
def test_triangulation():
    print("\n" + "=" * 70)
    print("🔺 TESTE 4: Triangulação de Sinais")
    print("=" * 70)
    from doxoade.commands.consult_systems.learn_events import LearnEvents
    events = LearnEvents()
    events.record_error("IndentationError", node_id="control_flow")
    tri = events.triangulate()
    assert tri["divergencias_detectadas"] == True, "Deveria detectar divergência"
    assert len(tri["sugestoes"]) > 0, "Deveria haver pelo menos 1 sugestão"
    print(f"✓ Triangulação detectou {len(tri['sugestoes'])} sugestão(ões) de revisão")
    return True
def main():
    print("\n" + "=" * 70)
    print("🧪 SUITE DE TESTES DO FLUXO PEDAGÓGICO (Fase 2)")
    print("=" * 70)
    tests = [
        ("Carregamento do Mapa", test_map_loading),
        ("Registro de Eventos", test_event_recording),
        ("Cálculo do Próximo Nó", test_next_node_calculation),
        ("Triangulação de Sinais", test_triangulation),
    ]
    passed = 0
    failed = 0
    for name, test_func in tests:
        try:
            test_func()
            passed += 1
            print(f"\n✅ PASS: {name}")
        except AssertionError as e:
            failed += 1
            print(f"\n❌ FAIL: {name}")
            print(f"   Erro: {e}")
        except Exception as e:
            failed += 1
            print(f"\n❌ ERROR: {name}")
            print(f"   Exceção: {e}")
            import traceback
            traceback.print_exc()
    print("\n" + "=" * 70)
    print(f"📊 RESUMO: {passed}/{len(tests)} testes passaram ({100*passed/len(tests):.1f}%)")
    print("=" * 70)
    return 0 if failed == 0 else 1
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Dionísio] `doxoade/commands/consult_systems/test_phase2_complete.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** test_search, test_learn_events, test_learn_map, test_cli_commands, test_hooks, main

```python
#!/usr/bin/env python3
import sys
import os
from pathlib import Path
_base_dir = Path(__file__).parent.parent.parent.parent
if str(_base_dir) not in sys.path: sys.path.insert(0, str(_base_dir))
def test_search():
    print("\n" + "=" * 70)
    print("🔍 TESTE 1: Search com --limit")
    print("=" * 70)
    from doxoade.commands.consult_systems.doc_indexer import DocIndexer
    indexer = DocIndexer()
    results = indexer.search("asyncio", limit=3)
    print(f"✓ DocIndexer.search('asyncio', limit=3): {len(results)} resultados")
    if results:
        for path, title, snippet in results[:3]:
            print(f"  • {path}")
            print(f"    {title}")
    else:
        print("  ❌ Nenhum resultado encontrado!")
        return False
    return True
def test_learn_events():
    print("\n" + "=" * 70)
    print("📊 TESTE 2: LearnEvents")
    print("=" * 70)
    from doxoade.commands.consult_systems.learn_events import LearnEvents
    events = LearnEvents()
    print("  Registrando eventos de teste...")
    events.record_query("test_query", 5)
    events.record_read("python/test/doc")
    events.record_error("TestError", "test/doc")
    state = events.derive_state()
    print(f"  ✓ Estado derivado:")
    print(f"    • Total eventos: {state['total_events']}")
    print(f"    • Concluídos: {state['completed_nodes']}")
    print(f"    • Em progresso: {state['in_progress_nodes']}")
    print(f"    • Lacunas: {state['lacunas']}")
    return True
def test_learn_map():
    print("\n" + "=" * 70)
    print("🗺️  TESTE 3: LearnMap")
    print("=" * 70)
    from doxoade.commands.consult_systems.learn_map import LearnMap
    mapper = LearnMap()
    mapper.init_db()
    try:
        count = mapper.load_from_json()
        print(f"  ✓ Mapa carregado: {count} nós")
    except FileNotFoundError as e:
        print(f"  ❌ JSON não encontrado: {e}")
        return False
    node = mapper.get_node("control_flow")
    if node:
        print(f"  ✓ Nó 'control_flow': {node['titulo']}")
        print(f"    • Via: {node['via']}, Nível: {node['nivel']}")
        print(f"    • Docs: {len(node['docs'])}")
    else: print("  ❌ Nó 'control_flow' não encontrado")
    next_nodes = mapper.get_next_nodes_for(set(), limit=5)
    print(f"  ✓ Próximos nós (sem concluídos): {len(next_nodes)}")
    for n in next_nodes[:3]: print(f"    • {n['id']} (Via {n['via']}, Nível {n['nivel']})")
    return True
def test_cli_commands():
    print("\n" + "=" * 70)
    print("🎯 TESTE 4: Comandos CLI")
    print("=" * 70)
    import subprocess
    print("  Testando 'doxoade consult where'...")
    result = subprocess.run(
        ["python", "-m", "doxoade", "consult", "where"],
        capture_output=True,
        text=True,
        cwd=str(_base_dir)
    )
    if result.returncode == 0: print("  ✓ 'where' executou com sucesso")
    else: print(f"  ❌ 'where' falhou: {result.stderr}")
    print("  Testando 'doxoade consult next --limit 5'...")
    result = subprocess.run(
        ["python", "-m", "doxoade", "consult", "next", "--limit", "5"],
        capture_output=True,
        text=True,
        cwd=str(_base_dir)
    )
    if result.returncode == 0: print("  ✓ 'next' executou com sucesso")
    else: print(f"  ❌ 'next' falhou: {result.stderr}")
    print("  Testando 'doxoade consult node control_flow --docs'...")
    result = subprocess.run(
        ["python", "-m", "doxoade", "consult", "node", "control_flow", "--docs"],
        capture_output=True,
        text=True,
        cwd=str(_base_dir)
    )
    if result.returncode == 0: print("  ✓ 'node' executou com sucesso")
    else: print(f"  ❌ 'node' falhou: {result.stderr}")
    return True
def test_hooks():
    print("\n" + "=" * 70)
    print("🔗 TESTE 5: Hooks de Eventos")
    print("=" * 70)
    from doxoade.commands.consult_systems.learn_events import LearnEvents
    events = LearnEvents()
    state_before = events.derive_state()
    count_before = state_before['total_events']
    events.record_query("hook_test", 10)
    state_after = events.derive_state()
    count_after = state_after['total_events']
    if count_after > count_before:
        print(f"  ✓ Hook funcional: {count_before} → {count_after} eventos")
        return True
    else:
        print(f"  ❌ Hook não registrou evento: {count_before} → {count_after}")
        return False
def main():
    print("\n" + "=" * 70)
    print("🧪 SUITE DE TESTES COMPLETA - FASE 2 CONSULT PEDAGÓGICO")
    print("=" * 70)
    tests = [
        ("Search", test_search),
        ("LearnEvents", test_learn_events),
        ("LearnMap", test_learn_map),
        ("CLI Commands", test_cli_commands),
        ("Hooks", test_hooks),
    ]
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n  ❌ Exceção em {name}: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    print("\n" + "=" * 70)
    print("📊 RESUMO DOS TESTES")
    print("=" * 70)
    passed = sum(1 for _, r in results if r)
    total = len(results)
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} {name}")
    print(f"\n  Total: {passed}/{total} testes passaram ({100*passed/total:.1f}%)")
    print("=" * 70)
    return 0 if passed == total else 1
if __name__ == "__main__": sys.exit(main())
```

### ⚡ [Hades] `doxoade/commands/consult_systems/word_tree.py`
- **Complexity:** 28 | **Status:** stable
- **Functions:** __init__, insert, build_from_corpus, build_from_graph_db, autocomplete, get_subtree, search, get_frequency, _find_node, _collect_words, get_stats, __init__

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import sys
from typing import List, Dict, Set, Optional, Tuple
from collections import defaultdict
from pathlib import Path
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path: sys.path.insert(0, _base_dir)
class WordTree:
    class _TrieNode:
        __slots__ = ['children', 'is_end', 'frequency', 'word']
        def __init__(self):
            self.children: Dict[str, 'WordTree._TrieNode'] = {}
            self.is_end: bool = False
            self.frequency: int = 0
            self.word: str = ""
    def __init__(self, max_depth: int = 30):
        self.root = self._TrieNode()
        self.max_depth = max_depth
        self._built = False
        self._total_words = 0
    def insert(self, word: str, frequency: int = 1) -> None:
        if not word or len(word) > self.max_depth: return
        node = self.root
        for char in word.lower():
            if char not in node.children: node.children[char] = self._TrieNode()
            node = node.children[char]
        node.is_end = True
        node.frequency += frequency
        node.word = word.lower()
        self._total_words += 1
        self._built = True
    def build_from_corpus(self, docs: List[Dict]) -> None:
        term_freq: Dict[str, int] = defaultdict(int)
        for doc in docs:
            keywords = doc.get('keywords', '')
            if keywords:
                for term in keywords.lower().split():
                    if len(term) >= 2: term_freq[term] += 1
            title = doc.get('title', '')
            if title:
                for term in title.lower().split():
                    term = ''.join(c for c in term if c.isalnum() or c == '_')
                    if len(term) >= 2: term_freq[term] += 1
        top_terms = sorted(term_freq.items(), key=lambda x: x[1], reverse=True)[:5000]
        for term, freq in top_terms: self.insert(term, freq)
        self._built = True
    def build_from_graph_db(self, db_path: Optional[Path] = None) -> None:
        import sqlite3
        if db_path is None: db_path = Path.home() / ".doxoade" / "consult_graph.db"
        if not db_path.exists(): return
        conn = sqlite3.connect(str(db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT term, freq FROM term_freq ORDER BY freq DESC LIMIT 5000;")
            for term, freq in cursor.fetchall():
                if term and len(term) >= 2: self.insert(term, freq)
            self._built = True
        except Exception: pass
        finally: conn.close()
    def autocomplete(self, prefix: str, limit: int = 10) -> List[str]:
        if not prefix or not self._built: return []
        prefix = prefix.lower()
        node = self._find_node(prefix)
        if node is None: return []
        words_with_freq: List[Tuple[str, int]] = []
        self._collect_words(node, prefix, words_with_freq)
        words_with_freq.sort(key=lambda x: x[1], reverse=True)
        return [word for word, _ in words_with_freq[:limit]]
    def get_subtree(self, term: str) -> List[str]: return self.autocomplete(term, limit=100)
    def search(self, word: str) -> bool:
        if not word or not self._built: return False
        node = self._find_node(word.lower())
        return node is not None and node.is_end
    def get_frequency(self, word: str) -> int:
        if not word or not self._built: return 0
        node = self._find_node(word.lower())
        return node.frequency if node and node.is_end else 0
    def _find_node(self, prefix: str) -> Optional['_TrieNode']:
        node = self.root
        for char in prefix:
            if char not in node.children: return None
            node = node.children[char]
        return node
    def _collect_words(self, node: '_TrieNode', prefix: str,
                       result: List[Tuple[str, int]]) -> None:
        if node.is_end: result.append((node.word, node.frequency))
        for char, child in node.children.items(): self._collect_words(child, prefix + char, result)
    def get_stats(self) -> Dict[str, int]:
        return {
            'total_words': self._total_words,
            'is_built': self._built,
            'max_depth': self.max_depth,
        }
if __name__ == "__main__":
    print("🌲 WordTree — Implementação da Fase 2")
    print("=" * 60)
    tree = WordTree()
    print("\n📊 Teste 1: Inserção manual")
    test_words = [
        ("async", 10), ("asyncio", 8), ("await", 7),
        ("decorator", 15), ("decorators", 12), ("decoration", 5),
        ("generator", 9), ("generators", 6), ("generate", 4),
        ("exception", 11), ("exceptions", 8), ("except", 13),
    ]
    for word, freq in test_words: tree.insert(word, freq)
    print(f"   Total de palavras: {tree._total_words}")
    print("\n📊 Teste 2: Autocomplete")
    prefixes = ["dec", "asyn", "gen", "ex"]
    for prefix in prefixes:
        completions = tree.autocomplete(prefix, limit=5)
        print(f"   '{prefix}' → {completions}")
    print("\n📊 Teste 3: Search")
    test_searches = ["async", "asyncio", "asyncio_task", "decorator"]
    for word in test_searches:
        exists = tree.search(word)
        freq = tree.get_frequency(word)
        print(f"   '{word}': existe={exists}, freq={freq}")
    print("\n📊 Teste 4: Subtree")
    subtree = tree.get_subtree("async")
    print(f"   Subtree de 'async': {subtree}")
    print("\n📊 Teste 5: Build from corpus")
    tree2 = WordTree()
    test_docs = [
        {'keywords': 'async asyncio await coroutine', 'title': 'Async Basics'},
        {'keywords': 'decorator wrapper functools', 'title': 'Decorators Guide'},
        {'keywords': 'generator yield iterator', 'title': 'Generators Tutorial'},
    ]
    tree2.build_from_corpus(test_docs)
    print(f"   Construído com {tree2._total_words} palavras")
    print(f"   Autocomplete 'dec': {tree2.autocomplete('dec', limit=5)}")
    print("\n" + "=" * 60)
    print("✅ WordTree funcional — pronto para integração!")
```
