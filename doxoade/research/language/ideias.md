Sim. **FreeDict eng–pt e WordNet em inglês** permitem construir sistemas úteis, mas é importante distinguir o que cada recurso oferece:

- **FreeDict eng–pt**: principalmente equivalências de tradução entre palavras ou expressões. É a base para um tradutor lexical, não necessariamente para traduzir frases completas.
- **WordNet en**: organiza palavras inglesas em *synsets* (grupos de sentidos) e relações semânticas, como sinonímia, hiperonímia e meronímia. Ajuda a desambiguar e expandir significados, mas não fornece diretamente equivalentes em português.

## Sistemas que você pode desenvolver

| Sistema | O que faria | Adequação dos dados |
|---|---|---|
| **Dicionário/tradutor lexical** | Sugere traduções de palavras e expressões em contexto simples | Alta: FreeDict é a base principal |
| **Classificador de sentido** | Escolhe o sentido provável de uma palavra inglesa | Média: WordNet fornece os sentidos; precisa de contexto e regras ou exemplos |
| **Expansor de consultas** | Acrescenta sinônimos e termos relacionados para busca | Alta para inglês; tradução para português via FreeDict |
| **Extrator de termos bilíngues** | Identifica termos ingleses e propõe equivalentes em português | Alta, se o domínio for controlado |
| **Assistente de tradução** | Mostra opções, definições e justificativas | Boa como ferramenta de apoio; não equivale a tradução automática completa |
| **Classificador de texto por tópico ou intenção** | Categoriza frases/documentos | Possível, mas exige corpus rotulado ou regras específicas; esses dois recursos, sozinhos, não bastam |
| **Tradutor de frases** | Traduz frases preservando sintaxe e sentido | Limitada: faltam gramática bilíngue, análise sintática, tratamento de flexões e dados paralelos |

## Algoritmos e regras possíveis

### 1. Busca lexical com ranking

Para cada palavra ou expressão inglesa, recuperar as entradas do FreeDict e ordenar as opções. O ranking pode combinar:

- correspondência exata da expressão;
- categoria gramatical, se disponível;
- frequência ou prioridade definida pelo domínio;
- compatibilidade com o sentido identificado no WordNet.

Uma regra-table inicial poderia ser:

| Evidência | Ação |
|---|---|
| Expressão exata encontrada no FreeDict | Mostrar primeiro essa tradução |
| Palavra tem várias traduções | Apresentar alternativas, não escolher arbitrariamente |
| Contexto sugere uma classe gramatical | Priorizar traduções compatíveis |
| Sentido WordNet foi identificado | Filtrar ou reordenar opções associadas a esse sentido |
| Nenhuma entrada encontrada | Retornar “sem correspondência” ou usar fallback controlado |

### 2. Desambiguação de sentido por regras

O WordNet pode fornecer os sentidos candidatos de uma palavra. Um método clássico é **Lesk simplificado**: comparar as palavras do contexto com as definições e exemplos dos sentidos e escolher o sentido com maior sobreposição.

Exemplo conceitual: *bank* pode significar instituição financeira ou margem de rio. Palavras próximas como *loan* ou *river* ajudam a distinguir os sentidos. Depois, o sistema consulta o FreeDict para apresentar traduções adequadas — quando o dicionário as diferencia.

Esse método é útil como baseline, mas não garante precisão alta sem avaliação e adaptação ao domínio.

### 3. Classificação baseada em regras

É possível criar um classificador de **domínio, tópico ou intenção** com uma tabela de regras:

```text
SE contém "refund" ou "reimbursement"
E aparece "ticket" ou "booking"
ENTÃO intenção = solicitar_reembolso
```

Isso não é classificação geral aprendida dos dados: é classificação simbólica, explícita e auditável. Para estimar desempenho, será necessário montar exemplos rotulados e medir precisão, recall e F1.

### 4. Expansão semântica

O WordNet permite expandir termos ingleses com relações como sinônimos ou termos mais gerais. O FreeDict pode então mapear os termos expandidos para português. Isso pode apoiar busca bilíngue, mas a expansão deve ser controlada: sinônimos não são sempre intercambiáveis, e relações semânticas podem introduzir ruído.

## Arquitetura mínima por boundaries

```text
Texto em inglês
   → tokenização e análise linguística
   → consulta ao WordNet (sentidos e relações)
   → consulta ao FreeDict (equivalentes em português)
   → ranking/regras de domínio
   → saída com alternativas e justificativas
```

A saída ideal deve mostrar a **origem da decisão**, por exemplo: entrada do FreeDict usada, sentido WordNet considerado e regra que ordenou a tradução.

## Limites importantes

Com esses recursos, eu começaria por um **tradutor lexical assistido e auditável**, não por um tradutor automático completo. Para tradução de frases, você precisará acrescentar pelo menos:

- análise morfológica e sintática do inglês;
- regras de ordem e estrutura para o português;
- tratamento de flexões, expressões idiomáticas e palavras fora do dicionário;
- corpus paralelo para avaliação — ou outro método de validação;
- tratamento explícito de ambiguidade e casos sem cobertura.

Portanto, sim: **classificação e rule tables são possíveis**, mas a tarefa precisa ser delimitada. A combinação mais promissora é um tradutor lexical contextual, com **WordNet para candidatos de sentido**, **FreeDict para equivalentes**, e regras explícitas para ranking e classificação em um domínio escolhido.

---

Sim. Além do **FreeDict eng–pt** e do **WordNet inglês**, há fontes úteis para ampliar cobertura lexical, encontrar exemplos de tradução e treinar ou avaliar componentes. A ressalva central — também destacada no relatório *relatorio-tecnologias-pln-simbolico.pdf* — é que **software aberto não significa que todos os dados usados por ele tenham licença aberta**.

| Fonte | O que pode fornecer | Licença / cuidado |
|---|---|---|
| **OpenWordnet-PT** | Relações semânticas para português; pode complementar o WordNet inglês | O projeto informa licença **CC BY 4.0**, com atribuição. [Repositório](http://github.com/own-pt/openWordnet-PT/) |
| **Open Multilingual Wordnet (OMW)** | Wordnets em várias línguas, úteis para ligar sentidos entre idiomas | As licenças variam conforme a wordnet incluída. Verifique a licença do recurso específico antes de integrar ou redistribuir. [Projeto](https://github.com/omwn/omw-data) |
| **Tatoeba / OPUS** | Frases alinhadas em inglês e português, úteis para exemplos, testes e protótipos | Tatoeba tem conteúdo sob **CC BY 2.0 FR** e parte sob **CC0**; confira a licença por frase/conjunto e preserve atribuições. OPUS agrega corpora de terceiros, portanto não há uma única licença para todo o catálogo. [Tatoeba](https://tatoeba.org/en/downloads) · [OPUS](https://opus.nlpl.eu/) |
| **ParaCrawl** | Corpus paralelo extraído da web, potencialmente grande para experimentos de tradução | A licença associada ao pacote não necessariamente cobre os textos originais de terceiros. Não presumiria que todo o conteúdo pode ser redistribuído num produto comercial sem checagem. [ParaCrawl](https://www.paracrawl.eu/) |
| **Universal Dependencies** | Treebanks anotados para análise sintática; úteis para parsers e avaliação | A licença varia **por treebank**; consulte a ficha do conjunto específico. [Licenças UD](https://github.com/UniversalDependencies/LICENSE/blob/master/license-ud-2.9.html) |
| **Wiktionary** | Definições, traduções e informação lexical extraível | Em geral, conteúdo sob **CC BY-SA**, com exigências de atribuição e compartilhamento pela mesma licença para certos derivados. Verifique as condições atuais e o dump usado. [Wiktionary: corpora](https://en.wiktionary.org/wiki/Wiktionary:Corpora) |

### O que eu priorizaria

1. **OpenWordnet-PT + WordNet inglês/OMW** para sentidos e relações semânticas.
2. **Tatoeba** para exemplos bilíngues pequenos, prototipagem e testes — respeitando atribuição e licença por dado.
3. **Um corpus específico do OPUS** somente depois de conferir a licença daquele corpus, não apenas a página do agregador.
4. **UD-English e UD-Portuguese-Bosque** para sintaxe, verificando a licença de cada treebank; como observa o relatório, o Bosque é útil para análise sintática, mas não é por si só um dicionário de traduções.

Para um sistema comercial ou redistribuído, mantenha um **manifesto de dados** com nome, versão, URL, licença, atribuição exigida e se a licença cobre os textos ou apenas o empacotamento. Em especial, trate **CC BY-SA** e corpora web como itens para revisão jurídica antes de incorporar dados ao produto.

---
