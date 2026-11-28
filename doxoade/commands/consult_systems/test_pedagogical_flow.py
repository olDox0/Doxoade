#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Suite de Testes do Fluxo Pedagógico (Fase 2)
Valida: Mapa → Eventos → Derivação de Estado → Navegação
"""
import sys
import os
from pathlib import Path

_base_dir = Path(__file__).parent.parent.parent.parent
if str(_base_dir) not in sys.path:
    sys.path.insert(0, str(_base_dir))

def test_map_loading():
    """Testa se o mapa carrega corretamente"""
    print("\n" + "=" * 70)
    print("🗺️  TESTE 1: Carregamento do Mapa Pedagógico")
    print("=" * 70)
    
    from doxoade.commands.consult_systems.learn_map import LearnMap
    
    mapper = LearnMap()
    mapper.init_db()
    count = mapper.load_from_json()
    
    assert count > 0, f"Esperava > 0 nós, mas carregou {count}"
    print(f"✓ Mapa carregado com {count} nós")
    
    # Verifica pré-requisitos
    prereqs = mapper.get_prerequisites("operators")
    assert "var_types" in prereqs, "operators deveria depender de var_types"
    print("✓ Pré-requisitos validados")
    
    return True


def test_event_recording():
    """Testa se eventos são registrados corretamente"""
    print("\n" + "=" * 70)
    print("📊 TESTE 2: Registro de Eventos")
    print("=" * 70)
    
    from doxoade.commands.consult_systems.learn_events import LearnEvents
    
    events = LearnEvents()
    
    # Limpa eventos anteriores para teste limpo (opcional, mas útil)
    # events.clear_all()
    
    # Registra eventos
    events.record_query("variáveis", 5)
    events.record_read("python/basic/py4e/ch02_02_variables", node_id="var_types")
    events.record_node_complete("var_types")
    
    state = events.derive_state()
    
    assert "var_types" in state["completed_nodes"], "var_types deveria estar em completed_nodes"
    print(f"✓ Evento de conclusão registrado: {state['completed_nodes']}")
    
    return True


def test_next_node_calculation():
    """Testa se o cálculo do próximo nó está correto"""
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
    
    # O primeiro nó elegível deve ser 'operators' (pois 'var_types' está concluído)
    first_node = next_nodes[0]["id"]
    assert first_node == "operators", f"Esperava 'operators', mas got '{first_node}'"
    print(f"✓ Próximo nó calculado corretamente: {first_node}")
    
    return True


def test_triangulation():
    """Testa a triangulação de sinais (busca vs leitura vs erro)"""
    print("\n" + "=" * 70)
    print("🔺 TESTE 4: Triangulação de Sinais")
    print("=" * 70)
    
    from doxoade.commands.consult_systems.learn_events import LearnEvents
    
    events = LearnEvents()
    
    # Simula um erro em um nó
    events.record_error("IndentationError", node_id="control_flow")
    
    tri = events.triangulate()
    
    assert tri["divergencias_detectadas"] == True, "Deveria detectar divergência"
    assert len(tri["sugestoes"]) > 0, "Deveria haver pelo menos 1 sugestão"
    print(f"✓ Triangulação detectou {len(tri['sugestoes'])} sugestão(ões) de revisão")
    
    return True


def main():
    """Executa todos os testes"""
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


if __name__ == "__main__":
    sys.exit(main())
