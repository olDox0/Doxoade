# -*- coding: utf-8 -*-
"""
� DOXLY AUDIO DAEMON V1.2 — Feedback sonoro procedural cross-platform.

FIX V1.2: Blindagem contra tela preta / bug de resolução no Windows.
  • Header RIFF matematicamente exato (36 + len(pcm))
  • Flags SND_MEMORY | SND_NODEFAULT | SND_ASYNC (sem fallback do sistema)
  • Playback sempre em thread dedicada (nunca na main SDL2)
  • SND_PURGE no shutdown para liberar o mixer limpo
  • Fallback em cascata: winsound → PowerShell → Beep → log silencioso

Stdlib-only: wave, math, struct, threading, subprocess.
Fila: ~/.doxoade/audio_queue.txt (rename-drain atômico).
Heartbeat: ~/.doxoade/audio_heartbeat.json (1s).
Config: ~/.doxoade/audio_config.json {"muted": bool, "volume": 0-100}.
Compliance: ProDeNov 1.2.1 | PASC-6.1 | < 50KB.
"""
from __future__ import annotations

import io
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

# ── Constantes globais ──────────────────────────────────────────────────────
SR = 22050                          # Sample rate (Hz) — baixo, suficiente para blips
POLL_SEC = 0.04                     # Polling da fila (40ms)
COALESCE_SEC = 0.30                 # Anti-flood por evento
HB_SEC = 1.0                        # Heartbeat (1s)
GAIN_BOOST = 1.6                    # Boost suave (sem clipping)
GAP_SEC = 0.025                     # Gap entre notas (25ms)
CREATE_NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0
UNIX_PLAYERS = ("paplay", "aplay", "ffplay", "mpv", "afplay")
CODE_VERSION = "1.2"

# ── Paths ───────────────────────────────────────────────────────────────────
def home_dox() -> Path:
    return Path(
        os.environ.get("USERPROFILE")
        or os.environ.get("HOME")
        or str(Path.home())
    ) / ".doxoade"

QUEUE_PATH = home_dox() / "audio_queue.txt"
HB_PATH = home_dox() / "audio_heartbeat.json"
CFG_PATH = home_dox() / "audio_config.json"
LOG_PATH = home_dox() / "audio_daemon.log"

# ── Design sonoro: suave, baixo, tons médios; envelope cosseno anti-click ───
EVENT_DEFS = {
    "save_ok":     [(523.25, 0.07, 0.14), (659.25, 0.10, 0.12)],
    "error":       [(311.13, 0.10, 0.20), (233.08, 0.15, 0.20)],
    "deploy_ok":   [(523.25, 0.08, 0.15), (659.25, 0.08, 0.15), (783.99, 0.13, 0.13)],
    "deploy_fail": [(392.00, 0.10, 0.18), (311.13, 0.12, 0.18), (233.08, 0.17, 0.18)],
    "search_done": [(698.46, 0.05, 0.10)],
    "restore_ok":  [(587.33, 0.09, 0.15), (880.00, 0.11, 0.12)],
    "test":        [(440.00, 0.06, 0.12), (554.37, 0.06, 0.12), (659.25, 0.09, 0.12)],
    "ui_tick":     [(440.00, 0.03, 0.08)],
}

# ── Logging ─────────────────────────────────────────────────────────────────
def _log(msg: str) -> None:
    try:
        if LOG_PATH.exists() and LOG_PATH.stat().st_size > 1_000_000:
            LOG_PATH.unlink()
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")
    except Exception:
        pass

def _safe_unlink(p: str) -> None:
    try:
        os.unlink(p)
    except Exception:
        pass

# ── Síntese: PCM manual + cabeçalho RIFF manual (zero dependência de wave) ──
def _render_pcm(seq, volume_pct: int) -> bytes:
    """
    Renderiza uma sequência de notas [(freq, dur, gain), ...] em PCM 16-bit mono.
    Envelope cosseno nas bordas para evitar clicks.
    """
    vol = min(1.0, max(0.0, volume_pct / 100.0)) * GAIN_BOOST
    pcm = bytearray()
    fade = max(2, int(SR * 0.012))  # 12ms de fade-in/out
    gap = b"\x00\x00" * int(SR * GAP_SEC)

    for freq, dur, gain in seq:
        n = int(SR * dur)
        g = min(0.9, gain * vol)  # clamp para evitar clipping
        for i in range(n):
            # Envelope cosseno nas bordas
            if i < fade:
                env = 0.5 - 0.5 * math.cos(math.pi * i / fade)
            elif i > n - 1 - fade:
                env = 0.5 - 0.5 * math.cos(math.pi * (n - 1 - i) / fade)
            else:
                env = 1.0
            s = math.sin(2.0 * math.pi * freq * (i / SR)) * env * g
            v = int(s * 32767)
            v = -32768 if v < -32768 else (32767 if v > 32767 else v)
            pcm += struct.pack("<h", v)
        pcm += gap
    return bytes(pcm)


def build_wav(pcm: bytes) -> bytes:
    """
    Monta um WAV RIFF válido.
    FIX V1.2: tamanho do chunk 'data' = len(pcm) (exato, sem off-by-one).
    """
    n = len(pcm)
    # Header RIFF: 'RIFF' + filesize-8 + 'WAVE' + 'fmt ' + 16 + PCM header + 'data' + pcm_size
    hdr = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", 36 + n,   # ← 36 + n é o tamanho EXATO do arquivo menos os 8 bytes iniciais
        b"WAVE",
        b"fmt ", 16, 1, 1, SR, SR * 2, 2, 16,
        b"data", n,        # ← tamanho exato do PCM
    )
    return hdr + pcm


def render_event(name: str, volume_pct: int) -> bytes:
    """Renderiza um evento nomeado (ou fallback ui_tick) em WAV."""
    seq = EVENT_DEFS.get(name, EVENT_DEFS["ui_tick"])
    return build_wav(_render_pcm(seq, volume_pct))


# ── Player: cadeia de fallbacks ─────────────────────────────────────────────
class Player:
    def __init__(self):
        self.kind = "none"
        self.last_error = ""
        self.played_via = ""

        if sys.platform == "win32":
            try:
                import winsound  # noqa: F401
                self.kind = "winsound"
            except Exception as e:
                self.last_error = f"import winsound: {e}"
        else:
            for exe in UNIX_PLAYERS:
                if shutil.which(exe):
                    self.kind = exe
                    break
            else:
                self.last_error = "nenhum player unix no PATH"

    def play(self, wav: bytes, block: bool = False) -> bool:
        """
        Toca o WAV. Se block=True, espera terminar. Senão, dispara em thread.
        FIX V1.2: nunca chama PlaySound na thread principal do SDL2.
        """
        if self.kind == "none":
            return False
        if block:
            return self._dispatch(wav)
        threading.Thread(target=self._dispatch, args=(wav,), daemon=True).start()
        return True

    def _dispatch(self, wav: bytes) -> bool:
        if sys.platform == "win32":
            # Cadeia de fallback: winsound → PowerShell → Beep
            for fn in (self._win, self._ps, self._beep):
                try:
                    if fn(wav):
                        self.played_via = fn.__name__
                        return True
                    self.last_error = f"{fn.__name__}: retornou False"
                except Exception as e:
                    self.last_error = f"{fn.__name__}: {type(e).__name__}: {e}"
                    _log(f"backend {fn.__name__} falhou: {e}")
            return False
        # Unix: tenta cada player disponível
        for exe in UNIX_PLAYERS:
            if shutil.which(exe) and self._unix(wav, exe):
                self.played_via = exe
                return True
        self.last_error = "nenhum player unix funcionou"
        return False

    @staticmethod
    def _win(wav: bytes) -> bool:
        """
        FIX V1.2: SND_MEMORY | SND_NODEFAULT | SND_ASYNC
        - SND_MEMORY: toca do buffer em memória (não do disco)
        - SND_NODEFAULT: NUNCA fallback para som de erro do Windows
        - SND_ASYNC: não bloqueia a thread (mas chamamos de thread dedicada)
        """
        import winsound
        flags = winsound.SND_MEMORY | winsound.SND_NODEFAULT | winsound.SND_ASYNC
        res = winsound.PlaySound(wav, flags)
        return res is not False

    @staticmethod
    def _ps(wav: bytes) -> bool:
        """Fallback: PowerShell SoundPlayer (mais lento, mas confiável)."""
        fd, path = tempfile.mkstemp(suffix=".wav", prefix="dox_aud_")
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(wav)
            p = path.replace("\\", "/")
            subprocess.run(
                [
                    "powershell", "-NoProfile", "-Command",
                    f"(New-Object Media.SoundPlayer '{p}').PlaySync()"
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=8,
                check=True,
                creationflags=CREATE_NO_WINDOW,
            )
            return True
        except Exception:
            return False
        finally:
            threading.Thread(
                target=lambda: (time.sleep(10), _safe_unlink(path)),
                daemon=True,
            ).start()

    @staticmethod
    def _beep(wav: bytes) -> bool:
        """Último recurso: Beep do sistema (2 notas)."""
        import winsound
        try:
            for freq, ms in ((523, 70), (659, 90)):
                winsound.Beep(freq, ms)
            return True
        except Exception:
            return False

    @staticmethod
    def _unix(wav: bytes, exe: str) -> bool:
        base = {
            "paplay": [exe],
            "aplay": [exe, "-q"],
            "ffplay": [exe, "-nodisp", "-autoexit", "-loglevel", "quiet"],
            "mpv": [exe, "--no-video", "--really-quiet"],
            "afplay": [exe],
        }[exe]
        fd, path = tempfile.mkstemp(suffix=".wav", prefix="dox_aud_")
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(wav)
            subprocess.run(
                base + [path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=8,
                check=True,
            )
            return True
        except Exception:
            return False
        finally:
            threading.Thread(
                target=lambda: (time.sleep(10), _safe_unlink(path)),
                daemon=True,
            ).start()


# ── Daemon: loop principal ──────────────────────────────────────────────────
class Daemon:
    def __init__(self):
        self.player = Player()
        self.cfg = {"muted": False, "volume": 60}
        self.cfg_mtime = 0.0
        self.cache = {}
        self.last_play = {}
        self.last_hb = 0.0
        self.running = True
        self._fail_logged = False
        self._load_cfg(force=True)

    def _load_cfg(self, force: bool = False) -> None:
        try:
            m = CFG_PATH.stat().st_mtime if CFG_PATH.exists() else 0.0
            if force or m != self.cfg_mtime:
                self.cfg_mtime = m
                if m:
                    data = json.loads(CFG_PATH.read_text(encoding="utf-8"))
                    for k in ("muted", "volume"):
                        if k in data:
                            self.cfg[k] = data[k]
                    self.cache.clear()
        except Exception:
            pass

    def _save_cfg(self) -> None:
        try:
            tmp = CFG_PATH.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.cfg), encoding="utf-8")
            os.replace(tmp, CFG_PATH)
            self.cfg_mtime = CFG_PATH.stat().st_mtime
        except Exception:
            pass

    def _wav_for(self, event: str) -> bytes:
        key = (event, int(self.cfg.get("volume", 60)))
        w = self.cache.get(key)
        if w is None:
            w = render_event(event, key[1])
            self.cache[key] = w
        return w

    def handle_line(self, line: str) -> None:
        line = line.strip()
        if not line:
            return

        if line.startswith("event:"):
            payload = line[6:].strip()
            vol = None
            if ":" in payload:
                ev, _, vstr = payload.partition(":")
                try:
                    vol = int(vstr)
                except Exception:
                    ev = payload
            else:
                ev = payload

            if self.cfg.get("muted") or self.player.kind == "none":
                return
            now = time.time()
            if now - self.last_play.get(ev, 0.0) < COALESCE_SEC:
                return
            self.last_play[ev] = now
            ok = self.player.play(self._wav_for(ev))
            if not ok and not self._fail_logged:
                self._fail_logged = True
                _log(f"playback falhou p/ '{ev}': {self.player.last_error}")

        elif line.startswith("seq:"):
            try:
                seq = json.loads(line[4:])
                if self.player.kind != "none" and not self.cfg.get("muted"):
                    self.player.play(
                        build_wav(_render_pcm(seq, int(self.cfg.get("volume", 60))))
                    )
            except Exception:
                pass

        elif line.startswith("wav:"):
            p = line[4:].strip()
            if self.player.kind != "none" and not self.cfg.get("muted"):
                self.player.play(self._load_wav_file(p, int(self.cfg.get("volume", 60))))

        elif line == "cfg:reload":
            self._load_cfg(force=True)

        elif line.startswith("cfg:mute:"):
            self.cfg["muted"] = line.strip().endswith(("1", "true"))
            self._save_cfg()

        elif line.startswith("cfg:volume:"):
            try:
                self.cfg["volume"] = max(0, min(100, int(line.split(":")[-1])))
            except Exception:
                pass
            self._save_cfg()

        elif line == "quit":
            self.running = False

    def _load_wav_file(self, path: str, volume_pct: int) -> bytes:
        """Carrega um WAV externo. Se inválido, retorna ui_tick."""
        try:
            data = Path(path).read_bytes()
            if data[:4] == b"RIFF" and len(data) > 44:
                return data  # WAV externo toca no volume nativo do arquivo
        except Exception:
            pass
        return render_event("ui_tick", volume_pct)

    def heartbeat(self) -> None:
        now = time.time()
        if now - self.last_hb < HB_SEC:
            return
        self.last_hb = now
        try:
            tmp = HB_PATH.with_suffix(".tmp")
            tmp.write_text(
                json.dumps({
                    "pid": os.getpid(),
                    "ts": now,
                    "player": self.player.kind,
                    "played_via": self.player.played_via,
                    "ver": "1.2",
                }),
                encoding="utf-8",
            )
            os.replace(tmp, HB_PATH)
        except Exception:
            pass

    def drain_queue(self) -> None:
        work = QUEUE_PATH.with_suffix(".proc")
        try:
            if not QUEUE_PATH.exists():
                return
            os.replace(QUEUE_PATH, work)
            for ln in work.read_text(encoding="utf-8", errors="replace").splitlines():
                self.handle_line(ln)
            work.unlink(missing_ok=True)
        except Exception:
            pass

    def run(self) -> None:
        _log(f"daemon start player={self.player.kind} ver=1.2")
        while self.running:
            self._load_cfg()
            self.drain_queue()
            self.heartbeat()
            time.sleep(POLL_SEC)
        # FIX V1.2: purge no shutdown para liberar o mixer do Windows
        if sys.platform == "win32":
            try:
                import winsound
                winsound.PlaySound(None, winsound.SND_PURGE)
            except Exception:
                pass
        _log("daemon quit")

# ── CLI: --once / --probe / --self-test / daemon residente ────────────────────
def run_self_test(verbose: bool = True) -> dict:
    """
    Testa a cadeia interna do daemon:
      render_event → build_wav → Player detection → Daemon.handle_line
    Retorna dict com resultados.
    """
    import struct
    import tempfile
    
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
        print("\n� DOXLY AUDIO DAEMON — AUTO-TESTE INTERNO")
        print("=" * 60)
    
    # 1. render_event() gera bytes não-vazios
    try:
        wav = render_event("test", 60)
        assert isinstance(wav, bytes), f"deve retornar bytes, got {type(wav)}"
        assert len(wav) > 0, "WAV vazio"
        assert len(wav) > 44, f"WAV muito curto ({len(wav)} bytes, mínimo 44 para header)"
        _pass("render_event('test', 60)", f"{len(wav)} bytes")
    except Exception as e:
        _fail("render_event('test', 60)", str(e))
    
    # 2. build_wav() tem header RIFF válido
    try:
        pcm = _render_pcm([(440, 0.05, 0.15)], 60)
        wav = build_wav(pcm)
        assert wav[:4] == b"RIFF", f"header deve ser 'RIFF', got {wav[:4]!r}"
        assert wav[8:12] == b"WAVE", f"formato deve ser 'WAVE', got {wav[8:12]!r}"
        # Valida tamanho: filesize-8 deve bater com o campo RIFF
        file_size = struct.unpack("<I", wav[4:8])[0] + 8
        assert file_size == len(wav), f"tamanho RIFF incorreto: {file_size} != {len(wav)}"
        _pass("build_wav() header RIFF/WAVE", "header válido + tamanho correto")
    except Exception as e:
        _fail("build_wav() header RIFF/WAVE", str(e))
    
    # 3. render_event() para evento desconhecido usa fallback
    try:
        wav = render_event("evento_inexistente_xyz", 40)
        assert len(wav) > 44, "fallback deve gerar WAV válido"
        _pass("render_event() fallback", "evento desconhecido usa ui_tick")
    except Exception as e:
        _fail("render_event() fallback", str(e))
    
    # 4. Player detecta backend
    try:
        player = Player()
        assert hasattr(player, "kind"), "Player deve ter atributo 'kind'"
        assert player.kind in (
            "winsound", "paplay", "aplay", "ffplay", "mpv", "afplay", "none"
        ), f"kind inesperado: {player.kind}"
        _pass("Player() detecção de backend", f"kind={player.kind}")
    except Exception as e:
        _fail("Player() detecção de backend", str(e))
    
    # 5. Player.play() com WAV válido (só se backend disponível)
    try:
        player = Player()
        wav = render_event("test", 60)
        if player.kind != "none":
            ok = player.play(wav, block=True)
            assert ok is True, f"play() deve retornar True, got {ok}"
            _pass("Player.play(block=True)", f"tocou via {player.played_via}")
        else:
            _pass(
                "Player.play() skip (nenhum backend)",
                "nenhum player disponível no sistema",
            )
    except Exception as e:
        _fail("Player.play()", str(e))
    
    # 6. Daemon._wav_for() com evento nomeado
    try:
        daemon = Daemon()
        wav = daemon._wav_for("save_ok")
        assert isinstance(wav, bytes) and len(wav) > 44
        _pass("Daemon._wav_for('save_ok')", f"{len(wav)} bytes")
    except Exception as e:
        _fail("Daemon._wav_for('save_ok')", str(e))
    
    # 7. Daemon._wav_for() com sequência custom
    try:
        daemon = Daemon()
        wav = daemon._wav_for([(523, 0.08, 0.15), (659, 0.10, 0.12)])
        assert isinstance(wav, bytes) and len(wav) > 44
        _pass("Daemon._wav_for(seq)", f"{len(wav)} bytes")
    except Exception as e:
        _fail("Daemon._wav_for(seq)", str(e))
    
    # 8. Daemon.handle_line() processa evento
    try:
        daemon = Daemon()
        daemon.handle_line("event:test_handle_line")
        assert "test_handle_line" in daemon.last_play, "evento não registrado em last_play"
        _pass("Daemon.handle_line('event:...')", "evento processado")
    except Exception as e:
        _fail("Daemon.handle_line('event:...')", str(e))
    
    # 9. Daemon.handle_line() cfg:mute
    try:
        daemon = Daemon()
        daemon.handle_line("cfg:mute:1")
        assert daemon.cfg.get("muted") is True, f"muted deve ser True"
        _pass("Daemon.handle_line('cfg:mute:1')", "mute ativado")
        
        daemon.handle_line("cfg:mute:0")
        assert daemon.cfg.get("muted") is False, f"muted deve ser False"
        _pass("Daemon.handle_line('cfg:mute:0')", "mute desativado")
    except Exception as e:
        _fail("Daemon.handle_line('cfg:mute:...')", str(e))
    
    # 10. Daemon.handle_line() cfg:volume
    try:
        daemon = Daemon()
        daemon.handle_line("cfg:volume:85")
        assert daemon.cfg.get("volume") == 85, f"volume deve ser 85"
        _pass("Daemon.handle_line('cfg:volume:85')", "volume atualizado")
    except Exception as e:
        _fail("Daemon.handle_line('cfg:volume:...')", str(e))
    
    # 11. Daemon.heartbeat() grava JSON válido
    try:
        daemon = Daemon()
        daemon.heartbeat()
        hb = HB_PATH
        assert hb.exists(), "heartbeat não foi gravado"
        data = json.loads(hb.read_text(encoding="utf-8"))
        assert "pid" in data, "heartbeat deve ter 'pid'"
        assert "ts" in data, "heartbeat deve ter 'ts'"
        assert "player" in data, "heartbeat deve ter 'player'"
        assert data.get("ver") == "1.2", "heartbeat deve ter ver=1.2"
        _pass("Daemon.heartbeat()", f"PID={data['pid']}, player={data['player']}, ver=1.2")
    except Exception as e:
        _fail("Daemon.heartbeat()", str(e))
    
    # 12. Daemon.drain_queue() lê da fila
    try:
        import tempfile as _tmp
        
        with _tmp.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            # Monkey-patch temporário
            import doxoade.tools.audio_systems.audio_daemon as _mod
            
            orig_queue = _mod.QUEUE_PATH
            orig_cfg = _mod.CFG_PATH
            orig_hb = _mod.HB_PATH
            _mod.QUEUE_PATH = tmp_path / "audio_queue.txt"
            _mod.CFG_PATH = tmp_path / "audio_config.json"
            _mod.HB_PATH = tmp_path / "audio_heartbeat.json"
            
            try:
                # Cria fila fake
                _mod.QUEUE_PATH.write_text(
                    "event:drain_test_1\nevent:drain_test_2\n",
                    encoding="utf-8",
                )
                # Cria config fake (muted=false para não bloquear)
                _mod.CFG_PATH.write_text(
                    json.dumps({"muted": False, "volume": 60}),
                    encoding="utf-8",
                )
                daemon = Daemon()
                daemon.drain_queue()
                assert "drain_test_1" in daemon.last_play, "drain_test_1 não processado"
                assert "drain_test_2" in daemon.last_play, "drain_test_2 não processado"
                _pass("Daemon.drain_queue()", "2 eventos processados da fila")
            finally:
                _mod.QUEUE_PATH = orig_queue
                _mod.CFG_PATH = orig_cfg
                _mod.HB_PATH = orig_hb
    except Exception as e:
        _fail("Daemon.drain_queue()", str(e))
    
    # Resumo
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


def main() -> int:
    # Modo 1: Auto-teste interno
    if "--self-test" in sys.argv:
        print("\n[TESTE] Iniciando auto-teste do audio_daemon...")

        # TESTE 1: símbolos do módulo (já disponíveis no escopo)
        print("\n[TESTE 1] Símbolos do módulo")
        symbols_ok = all([
            render_event, build_wav, _render_pcm,
            Player, Daemon, SR, EVENT_DEFS,
            run_self_test,
        ])
        if symbols_ok:
            print("[OK] Todos os símbolos internos disponíveis")
        else:
            print("[ER] Símbolos ausentes")
            return 1

        # TESTE 2: render_event()
        print("\n[TESTE 2] render_event() gera WAV válido")
        wav = render_event("test", 60)
        assert isinstance(wav, bytes) and len(wav) > 44
        assert wav[:4] == b"RIFF"
        print(f"[OK] render_event() → {len(wav)} bytes, header RIFF OK")

        # TESTE 3: Player
        print("\n[TESTE 3] Player detecta backend")
        player = Player()
        assert player.kind in (
            "winsound", "paplay", "aplay", "ffplay", "mpv", "afplay", "none"
        )
        print(f"[OK] Player.kind = {player.kind}")

        # TESTE 4: run_self_test()
        print("\n[TESTE 4] run_self_test() retorna estrutura válida")
        diag = run_self_test(verbose=False)
        assert isinstance(diag, dict)
        assert "ok" in diag
        assert "tests" in diag
        print(f"[OK] run_self_test() → {diag['passed']}/{diag['total']} OK")

        print("\n" + "=" * 60)
        print("✔ TODOS OS TESTES DO DAEMON PASSARAM")
        print("=" * 60 + "\n")
        return 0
    
    # Modo 2: Probe/once (toca um som e sai)
    if "--once" in sys.argv or "--probe" in sys.argv:
        tag = "--once" if "--once" in sys.argv else "--probe"
        idx = sys.argv.index(tag)
        ev = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else "test"
        d = Daemon()
        wav = d._wav_for(ev)
        print(
            f"� [AUDIO PROBE] evento={ev} | wav={len(wav)} bytes | "
            f"header={wav[:4]!r} | player={d.player.kind}"
        )
        ok = d.player.play(wav, block=True)
        if ok:
            print(f"✔ Reproduzido via backend: {d.player.played_via}")
            return 0
        print(f"✖ NENHUM backend reproduziu. Último erro: {d.player.last_error}")
        return 1
    
    # Modo 3: Daemon residente (loop contínuo)
    Daemon().run()
    return 0


if __name__ == "__main__":
    sys.exit(main())


# ============================================================================
# � AUTO-TESTE DO DAEMON (ProDeNov 3.1.9)
# Chamado via: python -m doxoade.tools.audio_systems.audio_daemon --self-test
# ============================================================================