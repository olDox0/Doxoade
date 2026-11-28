#!/usr/bin/env python3
"""Debug: Por que next retorna só 1 nó?"""
import sys
from pathlib import Path
_base_dir = Path(__file__).parent
if str(_base_dir) not in sys.path:
    sys.path.insert(0, str(_base_dir))

from doxoade.commands.consult_systems.learn_map import LearnMap
from doxoade.commands.consult_systems.learn_events import LearnEvents

print("=" * 70)
print("🔍 DEBUG: get_next_nodes_for()")
print("=" * 70)

# Carrega mapa
mapper = LearnMap()
mapper.init_db()
try:
    count = mapper.load_from_json()
    print(f"✓ Mapa carregado: {count} nós")
except FileNotFoundError as e:
    print(f"❌ JSON não encontrado: {e}")
    sys.exit(1)

# Deriva estado
events = LearnEvents()
state = events.derive_state()
completed_set = set(state['completed_nodes'])
print(f"\n📊 Estado atual:")
print(f"   • Concluídos: {completed_set}")
print(f"   • Em progresso: {state['in_progress_nodes']}")
print(f"   • Lacunas: {state['lacunas']}")

# Testa cada nó manualmente
print(f"\n🗺️  Análise de todos os nós:")
all_nodes = mapper.get_all_nodes()
for node_info in all_nodes:
    node_id = node_info['id']
    prereqs = mapper.get_prerequisites(node_id)
    
    if node_id in completed_set:
        status = "✅ CONCLUÍDO"
    else:
        missing = [p for p in prereqs if p not in completed_set]
        if not missing:
            status = "🟢 ELEGÍVEL"
        else:
            status = f"🔴 FALTA: {missing}"
    
    print(f"   {node_id:20s} | via={node_info['via']} nivel={node_info['nivel']} | {status}")

# Chama get_next_nodes_for
next_nodes = mapper.get_next_nodes_for(completed_set, limit=10)
print(f"\n➡️  Próximos nós elegíveis ({len(next_nodes)}):")
for n in next_nodes:
    print(f"   • {n['id']} (Via {n['via']}, Nível {n['nivel']})")

print("\n" + "=" * 70)
