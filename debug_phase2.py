#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de debug para diagnosticar problemas da Fase 2
"""
import sys
from pathlib import Path

# Adiciona o projeto ao path
_base_dir = Path(__file__).parent
if str(_base_dir) not in sys.path:
    sys.path.insert(0, str(_base_dir))

print("=" * 70)
print("🔍 DEBUG FASE 2 - Diagnóstico de Problemas")
print("=" * 70)

# Teste 1: Verificar se o banco FTS5 tem "asyncio"
print("\n📊 Teste 1: Busca direta no banco FTS5")
from doxoade.commands.consult_systems.doc_indexer import DocIndexer
indexer = DocIndexer()
results = indexer.search("asyncio", limit=5)
print(f"   Resultados para 'asyncio': {len(results)}")
if results:
    for path, title, snippet in results[:3]:
        print(f"   • {path}")
else:
    print("   ⚠️  Nenhum resultado encontrado!")

# Teste 2: Verificar eventos no banco learn
print("\n📊 Teste 2: Eventos no banco learn")
from doxoade.commands.consult_systems.learn_events import LearnEvents
events = LearnEvents()
state = events.derive_state()
print(f"   completed_nodes: {state['completed_nodes']}")
print(f"   in_progress_nodes: {state['in_progress_nodes']}")
print(f"   lacunas: {state['lacunas']}")
print(f"   total_events: {state['total_events']}")

# Teste 3: Verificar próximos nós
print("\n📊 Teste 3: Próximos nós elegíveis")
from doxoade.commands.consult_systems.learn_map import LearnMap
mapper = LearnMap()
mapper.init_db()
try:
    mapper.load_from_json()
    completed_set = set(state['completed_nodes'])
    print(f"   completed_set: {completed_set}")
    next_nodes = mapper.get_next_nodes_for(completed_set, limit=5)
    print(f"   Próximos nós: {[n['id'] for n in next_nodes]}")
except Exception as e:
    print(f"   ❌ Erro: {e}")

# Teste 4: Verificar pré-requisitos
print("\n📊 Teste 4: Pré-requisitos dos nós")
for node_id in ['var_types', 'operators', 'control_flow']:
    prereqs = mapper.get_prerequisites(node_id)
    print(f"   {node_id}: pré-requisitos = {prereqs}")

print("\n" + "=" * 70)
print("✅ Debug concluído")
print("=" * 70)
