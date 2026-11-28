#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Suite de testes completa para a Fase 2 do Consult Pedagógico
Testa: search, where, next, node, events, hooks
"""
import sys
import os
from pathlib import Path

# Adiciona o projeto ao path
_base_dir = Path(__file__).parent.parent.parent.parent
if str(_base_dir) not in sys.path:
    sys.path.insert(0, str(_base_dir))

def test_search():
    """Testa se o search retorna resultados"""
    print("\n" + "=" * 70)
    print("🔍 TESTE 1: Search com --limit")
    print("=" * 70)
    
    from doxoade.commands.consult_systems.doc_indexer import DocIndexer
    indexer = DocIndexer()
    
    # Teste direto no indexer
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
    """Testa o sistema de eventos"""
    print("\n" + "=" * 70)
    print("📊 TESTE 2: LearnEvents")
    print("=" * 70)
    
    from doxoade.commands.consult_systems.learn_events import LearnEvents
    
    events = LearnEvents()
    
    # Registra eventos de teste
    print("  Registrando eventos de teste...")
    events.record_query("test_query", 5)
    events.record_read("python/test/doc")
    events.record_error("TestError", "test/doc")
    
    # Deriva estado
    state = events.derive_state()
    print(f"  ✓ Estado derivado:")
    print(f"    • Total eventos: {state['total_events']}")
    print(f"    • Concluídos: {state['completed_nodes']}")
    print(f"    • Em progresso: {state['in_progress_nodes']}")
    print(f"    • Lacunas: {state['lacunas']}")
    
    return True


def test_learn_map():
    """Testa o mapa pedagógico"""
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
    
    # Testa get_node
    node = mapper.get_node("control_flow")
    if node:
        print(f"  ✓ Nó 'control_flow': {node['titulo']}")
        print(f"    • Via: {node['via']}, Nível: {node['nivel']}")
        print(f"    • Docs: {len(node['docs'])}")
    else:
        print("  ❌ Nó 'control_flow' não encontrado")
    
    # Testa get_next_nodes_for
    next_nodes = mapper.get_next_nodes_for(set(), limit=5)
    print(f"  ✓ Próximos nós (sem concluídos): {len(next_nodes)}")
    for n in next_nodes[:3]:
        print(f"    • {n['id']} (Via {n['via']}, Nível {n['nivel']})")
    
    return True


def test_cli_commands():
    """Testa os comandos CLI"""
    print("\n" + "=" * 70)
    print("🎯 TESTE 4: Comandos CLI")
    print("=" * 70)
    
    import subprocess
    
    # Testa 'where'
    print("  Testando 'doxoade consult where'...")
    result = subprocess.run(
        ["python", "-m", "doxoade", "consult", "where"],
        capture_output=True,
        text=True,
        cwd=str(_base_dir)
    )
    if result.returncode == 0:
        print("  ✓ 'where' executou com sucesso")
    else:
        print(f"  ❌ 'where' falhou: {result.stderr}")
    
    # Testa 'next'
    print("  Testando 'doxoade consult next --limit 5'...")
    result = subprocess.run(
        ["python", "-m", "doxoade", "consult", "next", "--limit", "5"],
        capture_output=True,
        text=True,
        cwd=str(_base_dir)
    )
    if result.returncode == 0:
        print("  ✓ 'next' executou com sucesso")
    else:
        print(f"  ❌ 'next' falhou: {result.stderr}")
    
    # Testa 'node'
    print("  Testando 'doxoade consult node control_flow --docs'...")
    result = subprocess.run(
        ["python", "-m", "doxoade", "consult", "node", "control_flow", "--docs"],
        capture_output=True,
        text=True,
        cwd=str(_base_dir)
    )
    if result.returncode == 0:
        print("  ✓ 'node' executou com sucesso")
    else:
        print(f"  ❌ 'node' falhou: {result.stderr}")
    
    return True


def test_hooks():
    """Testa se os hooks estão registrando eventos"""
    print("\n" + "=" * 70)
    print("🔗 TESTE 5: Hooks de Eventos")
    print("=" * 70)
    
    from doxoade.commands.consult_systems.learn_events import LearnEvents
    
    events = LearnEvents()
    
    # Conta eventos antes
    state_before = events.derive_state()
    count_before = state_before['total_events']
    
    # Simula uma busca (como o hook faria)
    events.record_query("hook_test", 10)
    
    # Conta eventos depois
    state_after = events.derive_state()
    count_after = state_after['total_events']
    
    if count_after > count_before:
        print(f"  ✓ Hook funcional: {count_before} → {count_after} eventos")
        return True
    else:
        print(f"  ❌ Hook não registrou evento: {count_before} → {count_after}")
        return False


def main():
    """Executa todos os testes"""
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
    
    # Resumo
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


if __name__ == "__main__":
    sys.exit(main())
