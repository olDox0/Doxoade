# Ideas Brainstorming — research/language

## 2026.12.25 — Sistema de ML: grupo de textos + tipo + relação

**Ideia (dev):** sistema de ML baseado em grupo de textos relacionados por tipo
(POS), que normaliza a frase em raiz + relação com contexto.

**Exemplo:** "The book is on the table"
| Palavra | Raiz  | Relação s/ contexto | Relação c/ contexto |
|---------|-------|---------------------|---------------------|
| The     | the   | artigo definido     | determina book      |
| book    | book  | substantivo         | sujeito             |
| is      | be    | verbo to be         | localização         |
| on      | on    | preposição          | posição             |
| the     | the   | artigo definido     | determina table     |
| table   | table | substantivo         | lugar               |

**Normalização:** `[artigo+sujeito] + [verbo de estado/localização] +
[preposição+artigo+lugar]`.

**Requer:** (1) POS tagger; (2) parser de dependências; (3) clusters por tipo.

**Status:** registrado; implementação é F3.3+F3.7 (depois de F3.1/F3.2/F3.4).
