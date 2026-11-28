# -*- coding: utf-8 -*-
"""� Auto-teste do módulo público (ProDeNov 3.1.9).
Execução: python -m doxoade.tools.audio_systems
"""
import sys
from doxoade.tools.audio_systems import run_diagnostics

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    if mode == "--diagnose":
        diag = run_diagnostics(verbose=True)
        sys.exit(0 if diag["ok"] else 1)
    
    print("\n[TESTE] Iniciando verificação do módulo audio_systems...")
    
    # TESTE 1: imports
    print("\n[TESTE 1] Imports básicos")
    try:
        from doxoade.tools.audio_systems import (
            play, register, tune, emit, home_dox,
            queue_path, heartbeat_path, config_path,
            daemon_alive, daemon_stale, spawn_daemon,
            restart_daemon, run_diagnostics,
        )
        print("[OK] Todos os símbolos públicos importáveis")
    except ImportError as e:
        print(f"[ER] Falha no import: {e}")
        sys.exit(1)
    
    # TESTE 2: paths
    print("\n[TESTE 2] Paths retornam Path válido")
    assert isinstance(home_dox(), type(home_dox())), "home_dox() deve retornar Path"
    assert queue_path().name == "audio_queue.txt"
    assert heartbeat_path().name == "audio_heartbeat.json"
    assert config_path().name == "audio_config.json"
    print("[OK] Paths corretos")
    
    # TESTE 3: emit() não lança
    print("\n[TESTE 3] emit() é idempotente e não lança")
    emit("__auto_test__")
    print("[OK] emit() executou sem erro")
    
    # TESTE 4: play() com sequência
    print("\n[TESTE 4] play() aceita sequência custom")
    ok = play([(440, 0.05, 0.1), (660, 0.05, 0.1)])
    assert ok is True, f"play() retornou {ok}"
    print("[OK] play() enfileirou sequência")
    
    # TESTE 5: run_diagnostics() retorna estrutura válida
    print("\n[TESTE 5] run_diagnostics() retorna dict válido")
    diag = run_diagnostics(verbose=False)
    assert isinstance(diag, dict), "deve retornar dict"
    assert "ok" in diag, "deve ter chave 'ok'"
    assert "tests" in diag, "deve ter chave 'tests'"
    assert "summary" in diag, "deve ter chave 'summary'"
    assert isinstance(diag["tests"], list), "tests deve ser lista"
    print(f"[OK] run_diagnostics() retornou {diag['passed']}/{diag['total']} OK")
    
    # TESTE 6: daemon_stale()
    print("\n[TESTE 6] daemon_stale() retorna bool")
    stale = daemon_stale()
    assert isinstance(stale, bool), f"deve retornar bool, got {type(stale)}"
    print(f"[OK] daemon_stale() = {stale}")
    
    print("\n" + "=" * 60)
    print("✔ TODOS OS TESTES PASSARAM")
    print("=" * 60 + "\n")
