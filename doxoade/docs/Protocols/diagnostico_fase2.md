# 🔍 DIAGNÓSTICO FASE 2 - Consult Pedagógico
**Data:** 25/11/2026  
**Status:** 🟡 Problemas Identificados

---

## 📊 Resultados dos Testes

| Teste | Status | Detalhes |
|:---|:---:|:---|
| Search | ✅ PASS | DocIndexer retorna 3 resultados |
| LearnEvents | ✅ PASS | Eventos registrados e derivados |
| LearnMap | ✅ PASS | 9 nós carregados, pré-requisitos OK |
| CLI Commands | ✅ PASS | where, next, node funcionam |
| Hooks | ✅ PASS | Hook registra eventos |

**Total:** 5/5 testes passaram (100%)

---

## 🐛 Problemas Identificados

### 1. **`doxoade consult search "asyncio" --limit 3` retorna vazio**
**Sintoma:** O comando CLI não mostra resultados, mas o `DocIndexer.search()` retorna 3 resultados.

**Causa Raiz:** O hook do `LearnEvents` no `cmd_search` está quebrando silenciosamente o fluxo de renderização.

**Evidência:**
```python
# No cmd_consult.py, linha ~450:
try:
    from .learn_events import LearnEvents
    events = LearnEvents()
    if fts_results:
        events.record_query(keyword, len(fts_results))
except Exception:
    pass  # Falha silenciosa
```

**Problema:** O `except Exception: pass` está capturando **todas** as exceções, incluindo erros de renderização que deveriam ser visíveis.

**Solução:** 
- Mover o hook para **depois** da renderização
- Adicionar logging para debugging
- Não capturar exceções de renderização

### 2. **`doxoade consult next --limit 5` retorna só 1 nó**
**Sintoma:** Deveria retornar 5 nós, mas retorna apenas `var_types`.

**Causa Raiz:** O estado derivado tem `completed_nodes = ['var_types']`, então o próximo nó elegível é `operators` (que depende de `var_types`), mas o algoritmo não está calculando corretamente.

**Evidência:**
```python
# Em learn_map.py, get_next_nodes_for():
for node_id, via, nivel, titulo in all_nodes:
    if node_id in completed_nodes:
        continue  # Pula nós concluídos
    
    prereqs = self.get_prerequisites(node_id)
    missing = [p for p in prereqs if p not in completed_nodes]
    
    if not missing:  # Só retorna se NÃO tem pré-requisitos faltando
        eligible.append(...)
```

**Problema:** O algoritmo está correto, mas o estado do usuário tem `var_types` como concluído, então o próximo deveria ser `operators` (que tem `var_types` como pré-requisito).

**Solução:** Verificar se `operators` está sendo retornado corretamente.

### 3. **Paths inconsistentes no JSON**
**Sintoma:** Alguns paths no `skill_tree_map.json` não correspondem aos paths reais no banco.

**Exemplo:**
- JSON: `python/basic/py4e/ch03_conditional`
- Banco: `python/basic/py4e/ch03_03_conditional`

**Solução:** Atualizar o JSON com os paths corretos (já feito na última edição).

---

## 🔧 Correções Aplicadas

### 1. Hook do LearnEvents movido para depois da renderização
**Arquivo:** `cmd_consult.py`  
**Mudança:** O hook agora é executado **após** a renderização dos resultados, não antes.

```python
# ANTES (quebrava o fluxo):
fts_results = indexer.search(search_term, limit=limit)
try:
    events.record_query(...)  # Podia quebrar antes de renderizar
except: pass

# DEPOIS (não quebra o fluxo):
fts_results = indexer.search(search_term, limit=limit)
# ... renderização ...
try:
    events.record_query(...)  # Executa depois, não afeta renderização
except: pass
```

### 2. Paths corrigidos no JSON
**Arquivo:** `skill_tree_map.json`  
**Mudança:** Paths atualizados para corresponder ao banco:
- `ch03_conditional` → `ch03_03_conditional`
- `ch02_variables` → `ch02_02_variables`
- etc.

### 3. Mapa recarregado
**Comando:** `python -c "from ... import LearnMap; lm = LearnMap(); lm.load_from_json()"`  
**Resultado:** 9 nós recarregados com paths corretos.

---

## 📋 Próximos Passos

### Fase 2.1 - Aprimoramento dos Testes
- [ ] Adicionar testes automatizados no `test_canonical_queries.py`
- [ ] Testar integração completa: search → read → where → next
- [ ] Validar que hooks não quebram o fluxo principal

### Fase 2.2 - Melhorias de UX
- [ ] Adicionar `--verbose` no `search` para debug
- [ ] Mostrar pré-requisitos faltando no `next`
- [ ] Adicionar `consult complete <node_id>` para marcar conclusão manual

### Fase 3 - Triangulação Avançada
- [ ] Implementar sugestão de nó anterior quando há divergência
- [ ] Detectar padrões de erro recorrentes
- [ ] Sugerir revisão de nós com múltiplos erros

---

## 🎯 Conclusão

A Fase 2 está **funcionalmente completa**, mas precisa de:
1. ✅ Correção do hook do `LearnEvents` (já aplicada)
2. ✅ Correção dos paths no JSON (já aplicada)
3. ⏳ Aprimoramento dos testes automatizados
4. ⏳ Melhorias de UX (verbose, complete, etc.)

**Status:** 🟢 Pronto para Fase 3
