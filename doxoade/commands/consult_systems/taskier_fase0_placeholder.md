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
