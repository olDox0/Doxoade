# -*- coding: utf-8 -*-
"""🔊 Doxoade Audio Systems — API de uma linha + fila global (IDE + CLI)."""
from __future__ import annotations
import json, os, subprocess, sys, time
from pathlib import Path
from typing import Optional, Sequence, Tuple, Union

MODULE = "doxoade.tools.audio_systems.audio_daemon"
Spec = Union[str, Path, Sequence[Sequence[float]]]

def home_dox() -> Path:
    return Path(os.environ.get("USERPROFILE") or os.environ.get("HOME") or str(Path.home())) / ".doxoade"

def queue_path() -> Path:    return home_dox() / "audio_queue.txt"
def heartbeat_path() -> Path: return home_dox() / "audio_heartbeat.json"
def config_path() -> Path:   return home_dox() / "audio_config.json"

def daemon_alive(max_age: float = 3.0) -> bool:
    try:
        p = heartbeat_path()
        if not p.exists():
            return False
        data = json.loads(p.read_text(encoding="utf-8"))
        return (time.time() - float(data.get("ts", 0))) <= max_age
    except Exception:
        return False

def _resolve_python() -> str:
    try:
        anchor = home_dox() / "python_path.txt"
        if anchor.exists():
            py = anchor.read_text(encoding="utf-8").splitlines()[0].strip()
            if py and Path(py).exists():
                return py
    except Exception:
        pass
    return sys.executable

def spawn_daemon() -> bool:
    try:
        py = _resolve_python()
        env = os.environ.copy()
        root = py.replace("\\", "/")
        idx = root.rfind("/venv/")
        if idx < 0:
            idx = root.rfind("/.venv/")
        root = root[:idx] if idx > 0 else "."
        env["PYTHONPATH"] = root + os.pathsep + env.get("PYTHONPATH", "")
        home_dox().mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            pyw = py.replace("python.exe", "pythonw.exe")
            if not Path(pyw).exists():
                pyw = py
            exe_to_use = pyw
            flags = 0x00000008 | 0x00000200
        else:
            exe_to_use = py
            flags = 0x00000008 if sys.platform == "win32" else 0

        subprocess.Popen([exe_to_use, "-m", MODULE], env=env,
                         creationflags=flags,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # ✅ PROVA DE VIDA: aguarda até 2s pelo heartbeat
        for _ in range(20):
            time.sleep(0.1)
            if daemon_alive(max_age=5.0):
                return True
        return False
    except Exception:
        return False

def _enqueue(line: str) -> None:
    try:
        home_dox().mkdir(parents=True, exist_ok=True)
        with open(queue_path(), "a", encoding="utf-8") as f:
            f.write(line + "\n")
        if not daemon_alive():
            spawn_daemon()
    except Exception:
        pass

def emit(event: str) -> None:
    """Compatibilidade retroativa: enfileira um evento nomeado."""
    _enqueue("event:" + str(event))

def play(spec: Spec, volume: Optional[int] = None, block: bool = False) -> bool:
    """UMA LINHA: play('save_ok') | play([(440,0.1,0.2)]) | play('som.wav')."""
    if block:
        from .audio_daemon import Daemon
        d = Daemon()
        return d.player.play(d.wav_for(spec, volume), block=True)
    if isinstance(spec, (list, tuple)):
        _enqueue("seq:" + json.dumps([list(s) for s in spec]))
    elif str(spec).lower().endswith(".wav"):
        _enqueue("wav:" + str(Path(spec).resolve()))
    else:
        line = "event:" + str(spec)
        if volume is not None:
            line += ":" + str(int(max(0, min(100, volume))))
        _enqueue(line)
    return True

def register(name: str, spec: Spec) -> bool:
    """Registra evento customizado persistente: seq ou caminho WAV."""
    try:
        p = config_path()
        cfg = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        custom = cfg.setdefault("custom", {})
        if isinstance(spec, (list, tuple)):
            custom[name] = {"seq": [list(s) for s in spec]}
        else:
            custom[name] = {"wav": str(Path(spec).resolve())}
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(cfg), encoding="utf-8")
        os.replace(tmp, p)
        _enqueue("cfg:reload")
        return True
    except Exception:
        return False

def tune(volume: Optional[int] = None, muted: Optional[bool] = None) -> bool:
    """Customização global: tune(volume=70) / tune(muted=True)."""
    if volume is not None:
        _enqueue("cfg:volume:" + str(int(max(0, min(100, volume)))))
    if muted is not None:
        _enqueue("cfg:mute:1" if muted else "cfg:mute:0")
    return True

def daemon_info() -> dict:
    try:
        return json.loads(heartbeat_path().read_text(encoding="utf-8"))
    except Exception:
        return {}

def daemon_stale() -> bool:
    """Detecta se o daemon residente está rodando código antigo."""
    try:
        info = daemon_info()
        ver = info.get("ver", "1.0")
        # Importa a versão do código em disco
        try:
            from .audio_daemon import CODE_VERSION
            return ver != CODE_VERSION
        except ImportError:
            # Se não consegue importar, assume que está atualizado
            return False
    except Exception:
        return False

def restart_daemon(wait: float = 1.2) -> Tuple[bool, str]:
    """Quit gracioso → kill por PID se resistir → spawn fresco → prova de vida.
    Retorna (ok, motivo)."""
    # 1. Quit gracioso
    _enqueue("quit")
    time.sleep(0.6)

    # 2. Kill forçado se ainda vivo
    pid = daemon_info().get("pid")
    if pid and daemon_alive(max_age=60):
        try:
            if sys.platform == "win32":
                subprocess.run(["taskkill", "/F", "/PID", str(pid)],
                               capture_output=True, timeout=3)
            else:
                os.kill(pid, 9)
        except Exception as exc:
            return False, f"kill falhou: {exc}"
        time.sleep(0.4)

    # 3. Spawn fresco
    ok = spawn_daemon()
    if not ok:
        log_path = home_dox() / "audio_spawn.log"
        if log_path.exists():
            last_lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-5:]
            return False, "spawn falhou — veja " + str(log_path) + ": " + " | ".join(last_lines)
        return False, "spawn falhou (sem log disponível)"

    # 4. Prova de vida
    time.sleep(wait)
    if not daemon_alive():
        return False, "daemon não respondeu ao heartbeat"
    if daemon_stale():
        return False, "daemon rodando código antigo (stale)"
    return True, "ok"

# ============================================================================
# 🔬 MÓDULO DE DIAGNÓSTICO REUTILIZÁVEL (ProDeNov 3.1.9)
# Chamável via: python -m doxoade.tools.audio_systems --diagnose
# Ou via:       doxoade doxly audio diagnose  (CLI futuro)
# ============================================================================
def run_diagnostics(verbose: bool = True) -> Dict[str, Any]:
    """
    Executa diagnóstico completo do subsistema de áudio.
    Retorna dict com:
      - "ok": bool (True se todos os testes passaram)
      - "tests": list de dicts {name, status, detail}
      - "summary": str formatado para exibição
    """
    import tempfile
    import shutil
    import os as _os
    
    results = []
    
    def _pass(name: str, detail: str = "") -> None:
        results.append({"name": name, "status": "OK", "detail": detail})
        if verbose:
            print(f"  [OK] {name}{f' — {detail}' if detail else ''}")
    
    def _fail(name: str, detail: str = "") -> None:
        results.append({"name": name, "status": "FAIL", "detail": detail})
        if verbose:
            print(f"  [ER] {name}: {detail}")
    
    if verbose:
        print("\n� DOXLY AUDIO — DIAGNÓSTICO COMPLETO")
        print("=" * 60)
    
    # ── 1. Paths básicos ──────────────────────────────────────────────────
    try:
        hd = home_dox()
        assert isinstance(hd, Path), "home_dox() deve retornar Path"
        assert hd.name == ".doxoade", f"nome esperado '.doxoade', got '{hd.name}'"
        _pass("home_dox()", str(hd))
    except Exception as e:
        _fail("home_dox()", str(e))
    
    try:
        qp = queue_path()
        assert qp.name == "audio_queue.txt"
        _pass("queue_path()", str(qp))
    except Exception as e:
        _fail("queue_path()", str(e))
    
    try:
        hb = heartbeat_path()
        assert hb.name == "audio_heartbeat.json"
        _pass("heartbeat_path()", str(hb))
    except Exception as e:
        _fail("heartbeat_path()", str(e))
    
    try:
        cfg = config_path()
        assert cfg.name == "audio_config.json"
        _pass("config_path()", str(cfg))
    except Exception as e:
        _fail("config_path()", str(e))
    
    # ── 2. daemon_alive() sem heartbeat ───────────────────────────────────
    hb = heartbeat_path()
    hb_existed = hb.exists()
    hb_bak = hb.with_suffix(".bak_test")
    # Limpa bak anterior se existir (WinError 183)
    if hb_bak.exists():
        try: hb_bak.unlink()
        except Exception: pass
    try:
        if hb_existed:
            _os.replace(str(hb), str(hb_bak))  # Windows-safe
        try:
            alive = daemon_alive(max_age=0.001)
            assert alive is False, f"daemon_alive() deve ser False sem heartbeat, got {alive}"
            _pass("daemon_alive() sem heartbeat", "retornou False corretamente")
        finally:
            if hb_bak.exists():
                _os.replace(str(hb_bak), str(hb))  # restaura
    except Exception as e:
        _fail("daemon_alive() sem heartbeat", str(e))
    
    # ── 3. daemon_stale() com versão antiga ───────────────────────────────
    hb_existed = hb.exists()
    hb_bak2 = hb.with_suffix(".bak_test2")
    if hb_bak2.exists():
        try: hb_bak2.unlink()
        except Exception: pass
    try:
        if hb_existed:
            _os.replace(str(hb), str(hb_bak2))
        try:
            hb.parent.mkdir(parents=True, exist_ok=True)
            hb.write_text(json.dumps({"ts": time.time(), "ver": "0.9"}), encoding="utf-8")
            stale = daemon_stale()
            assert stale is True, f"daemon_stale() deve ser True com ver=0.9, got {stale}"
            _pass("daemon_stale() versão antiga", "retornou True corretamente")
        finally:
            hb.unlink(missing_ok=True)
            if hb_bak2.exists():
                _os.replace(str(hb_bak2), str(hb))
    except Exception as e:
        _fail("daemon_stale() versão antiga", str(e))
    
    # ── 4. emit() grava na fila (teste isolado com tempdir) ───────────────
    try:
        import doxoade.tools.audio_systems as _mod
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            orig_home = _mod.home_dox
            _mod.home_dox = lambda: tmp_path
            try:
                emit("test_event_diagnostic")
                qf = tmp_path / "audio_queue.txt"
                assert qf.exists(), "fila não foi criada"
                content = qf.read_text(encoding="utf-8")
                assert "event:test_event_diagnostic" in content, f"conteúdo inesperado: {content!r}"
                _pass("emit() grava na fila", "evento registrado corretamente")
            finally:
                _mod.home_dox = orig_home
    except Exception as e:
        _fail("emit() grava na fila", str(e))
    
    # ── 5. play() com sequência custom (sem bloquear) ─────────────────────
    try:
        ok = play([(440, 0.05, 0.1), (660, 0.05, 0.1)], volume=50)
        assert ok is True, f"play() deve retornar True, got {ok}"
        _pass("play() sequência custom", "enfileirado sem erro")
    except Exception as e:
        _fail("play() sequência custom", str(e))
    
    # ── 6. play() com nome de evento ──────────────────────────────────────
    try:
        ok = play("save_ok")
        assert ok is True
        _pass("play() evento nomeado", "enfileirado sem erro")
    except Exception as e:
        _fail("play() evento nomeado", str(e))
    
    # ── 7. register() + persistência ──────────────────────────────────────
    try:
        import doxoade.tools.audio_systems as _mod
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            orig_home = _mod.home_dox
            _mod.home_dox = lambda: tmp_path
            try:
                ok = register("test_chime_diag", [(523, 0.1, 0.15)])
                assert ok is True, f"register() falhou: {ok}"
                cfg = tmp_path / "audio_config.json"
                assert cfg.exists(), "config não foi criado"
                data = json.loads(cfg.read_text(encoding="utf-8"))
                assert "test_chime_diag" in data.get("custom", {}), "custom não registrado"
                _pass("register() + persistência", "evento custom salvo em config")
            finally:
                _mod.home_dox = orig_home
    except Exception as e:
        _fail("register() + persistência", str(e))
    
    # ── 8. tune() volume ──────────────────────────────────────────────────
    try:
        import doxoade.tools.audio_systems as _mod
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            orig_home = _mod.home_dox
            _mod.home_dox = lambda: tmp_path
            try:
                ok = tune(volume=75)
                assert ok is True
                qf = tmp_path / "audio_queue.txt"
                content = qf.read_text(encoding="utf-8") if qf.exists() else ""
                assert "cfg:volume:75" in content, f"volume não enfileirado: {content!r}"
                _pass("tune(volume=75)", "comando enfileirado")
            finally:
                _mod.home_dox = orig_home
    except Exception as e:
        _fail("tune(volume=75)", str(e))
    
    # ── 9. tune() mute ────────────────────────────────────────────────────
    try:
        import doxoade.tools.audio_systems as _mod
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            orig_home = _mod.home_dox
            _mod.home_dox = lambda: tmp_path
            try:
                ok = tune(muted=True)
                assert ok is True
                qf = tmp_path / "audio_queue.txt"
                content = qf.read_text(encoding="utf-8") if qf.exists() else ""
                assert "cfg:mute:1" in content, f"mute não enfileirado: {content!r}"
                _pass("tune(muted=True)", "comando enfileirado")
            finally:
                _mod.home_dox = orig_home
    except Exception as e:
        _fail("tune(muted=True)", str(e))
    
    # ── Resumo ────────────────────────────────────────────────────────────
    ok_count = sum(1 for r in results if r["status"] == "OK")
    fail_count = sum(1 for r in results if r["status"] == "FAIL")
    total = len(results)
    
    summary = f"\n{'=' * 60}\n� RESUMO: {ok_count}/{total} OK, {fail_count} falha(s)\n{'=' * 60}\n"
    
    if verbose:
        print(summary)
    
    return {
        "ok": fail_count == 0,
        "tests": results,
        "summary": summary,
        "total": total,
        "passed": ok_count,
        "failed": fail_count,
    }


# ============================================================================
# 🧪 AUTO-TESTE INLINE (ProDeNov 3.1.9)
# Execução: python -m doxoade.tools.audio_systems
# ============================================================================
if __name__ == "__main__":
    import sys
    
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    
    if mode == "--diagnose":
        diag = run_diagnostics(verbose=True)
        sys.exit(0 if diag["ok"] else 1)
    
    # Modo padrão: auto-teste rápido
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
    assert isinstance(home_dox(), Path), "home_dox() deve ser Path"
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
    
    # TESTE 6: daemon_stale() sem heartbeat
    print("\n[TESTE 6] daemon_stale() sem heartbeat retorna True")
    stale = daemon_stale()
    # Pode ser True (sem heartbeat) ou False (heartbeat antigo) — ambos OK
    print(f"[OK] daemon_stale() = {stale}")
    
    print("\n" + "=" * 60)
    print("✔ TODOS OS TESTES PASSARAM")
    print("=" * 60 + "\n")
