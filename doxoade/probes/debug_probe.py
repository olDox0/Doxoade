# -*- coding: utf-8 -*-
# doxoade/probes/debug_probe.py
"""
Debug Probe v2.0 - Aegis Forensic Engine.
Modo autópsia + modo perfil profundo (line-timer + cProfile + tracemalloc).
"""
import sys
import os
import json
import time
import types
import cProfile
import pstats
import traceback
import tracemalloc
import linecache
import io


# ─── BOOTSTRAP ───────────────────────────────────────────────────────────────

def _resolve_package(abs_path: str):
    """
    Detecta o nome do pacote e a raiz do projeto para qualquer script Python.

    Sobe a árvore de diretórios enquanto __init__.py existir, construindo o
    nome do pacote (ex: 'doxoade.commands') e identificando o project_root
    (o diretório acima do pacote de nível mais alto).

    Retorna (package_name, project_root):
      - package_name : string dotted ou None se o script é standalone
      - project_root : diretório que deve entrar em sys.path

    Exemplos:
      doxoade/commands/debug.py    → ('doxoade.commands', '/…/doxoade_root')
      ORN/engine/core/executive.py → ('engine.core',      '/…/ORN')
      /tmp/standalone.py           → (None,               '/tmp')
    """
    parts   = []
    current = os.path.dirname(abs_path)

    while os.path.exists(os.path.join(current, '__init__.py')):
        parts.insert(0, os.path.basename(current))
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent

    project_root = current
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    package_name = '.'.join(parts) if parts else None
    return package_name, project_root


# ─── SERIALIZAÇÃO ────────────────────────────────────────────────────────────

def safe_serialize(obj, depth=0):
    if depth > 2: return "..."
    if isinstance(obj, (str, int, float, bool, type(None))): return obj
    if isinstance(obj, (list, tuple)): return [safe_serialize(x, depth + 1) for x in obj[:5]]
    if isinstance(obj, dict):          return {str(k): safe_serialize(v, depth + 1) for k, v in list(obj.items())[:5]}
    return str(type(obj).__name__)


def _capture_locals(globs: dict) -> dict:
    captured = {}
    for k, v in globs.items():
        if not k.startswith('__') and not isinstance(v, types.ModuleType):
            captured[k] = safe_serialize(v)
    return captured


# ─── LINE TIMER (sys.settrace) ────────────────────────────────────────────────

class _LineTimer:
    """
    Profiler de linha baseado em sys.settrace. Zero dependências externas.

    Para cada frame, registra o timestamp no evento 'call'/'line'.
    No próximo evento do mesmo frame, computa o delta e acumula em data[].

    data: {(norm_file, lineno): {'hits': int, 'total_ns': int}}
    """
    __slots__ = ('data', '_last')

    def __init__(self):
        self.data: dict = {}
        self._last: dict = {}   # {frame_id: (norm_file, lineno, ts_ns)}

    def _commit(self, frame_id: int, now_ns: int):
        if frame_id not in self._last:
            return
        prev_file, prev_line, prev_ts = self._last[frame_id]
        key   = (prev_file, prev_line)
        entry = self.data.setdefault(key, {'hits': 0, 'total_ns': 0})
        entry['hits']     += 1
        entry['total_ns'] += now_ns - prev_ts

    def tracer(self, frame, event, arg):
        fname    = os.path.normcase(os.path.abspath(frame.f_code.co_filename))
        lineno   = frame.f_lineno
        now_ns   = time.perf_counter_ns()
        frame_id = id(frame)

        if event == 'call':
            self._last[frame_id] = (fname, lineno, now_ns)
            return self.tracer

        if event == 'line':
            self._commit(frame_id, now_ns)
            self._last[frame_id] = (fname, lineno, now_ns)
            return self.tracer

        if event in ('return', 'exception'):
            self._commit(frame_id, now_ns)
            self._last.pop(frame_id, None)
            return self.tracer

        return self.tracer

    def top_lines(self, target_file: str, limit: int = 20) -> list:
        """
        Retorna as linhas mais lentas do arquivo alvo + de qualquer arquivo
        do projeto (excluindo stdlib e site-packages), ordenadas por total_ns.
        """
        norm_target = os.path.normcase(os.path.abspath(target_file))
        skip        = ('site-packages', 'dist-packages', 'lib\\python', 'lib/python')

        results = []
        for (fname, lineno), stat in self.data.items():
            is_target   = fname == norm_target
            is_stdlib   = any(s in fname for s in skip)
            if not is_target and is_stdlib:
                continue
            content = linecache.getline(fname, lineno).strip()
            results.append({
                'file':       fname,
                'line':       lineno,
                'hits':       stat['hits'],
                'total_ms':   round(stat['total_ns'] / 1_000_000, 4),
                'per_hit_ms': round(stat['total_ns'] / max(1, stat['hits']) / 1_000_000, 4),
                'content':    content,
            })

        results.sort(key=lambda x: x['total_ms'], reverse=True)
        return results[:limit]


# ─── FUNÇÃO STATS (cProfile) ─────────────────────────────────────────────────

def _extract_function_stats(profiler: cProfile.Profile, target_file: str,
                            limit: int = 15) -> list:
    """
    Extrai estatísticas de função do cProfile como lista de dicts,
    priorizando funções do arquivo alvo e do projeto.
    """
    stream = io.StringIO()
    ps     = pstats.Stats(profiler, stream=stream)
    ps.sort_stats('cumulative')

    # Acessa os dados internos sem depender do formato de texto
    stats_dict = ps.stats   # {(file, lineno, name): (cc, nc, tt, ct, callers)}

    norm_target = os.path.normcase(os.path.abspath(target_file))
    skip        = ('site-packages', 'dist-packages', 'lib\\python', 'lib/python',
                   '<frozen', '<string>', '{built-in', '{method')

    results = []
    for (fname, lineno, func_name), (prim_calls, total_calls, tt, ct, _callers) in stats_dict.items():
        norm_fname  = os.path.normcase(os.path.abspath(fname)) if fname not in ('<string>', '<frozen importlib._bootstrap>') else fname
        is_target   = norm_fname == norm_target
        is_noise    = any(s in fname for s in skip) and not is_target
        if is_noise:
            continue

        results.append({
            'name':          func_name,
            'file':          fname,
            'lineno':        lineno,
            'calls':         total_calls,
            'prim_calls':    prim_calls,
            'total_ms':      round(tt  * 1000, 4),
            'per_call_ms':   round(tt  / max(1, total_calls) * 1000, 4),
            'cum_ms':        round(ct  * 1000, 4),
        })

    results.sort(key=lambda x: x['cum_ms'], reverse=True)
    return results[:limit]


# ─── MEMORY STATS (tracemalloc) ──────────────────────────────────────────────

def _extract_memory_stats(snapshot, target_file: str, limit: int = 10) -> dict:
    """
    Extrai pico de memória e top alocações do tracemalloc snapshot.
    """
    norm_target = os.path.normcase(os.path.abspath(target_file))
    skip        = ('site-packages', 'dist-packages', 'lib\\python', 'lib/python',
                   '<frozen', '<string>')

    stats = snapshot.statistics('lineno')
    top   = []
    for stat in stats:
        fname = os.path.normcase(str(stat.traceback[0].filename))
        lineno = stat.traceback[0].lineno
        is_target = fname == norm_target
        is_noise  = any(s in fname for s in skip) and not is_target
        if is_noise:
            continue
        content = linecache.getline(str(stat.traceback[0].filename), lineno).strip()
        top.append({
            'file':     str(stat.traceback[0].filename),
            'line':     lineno,
            'size_kb':  round(stat.size / 1024, 2),
            'count':    stat.count,
            'content':  content,
        })
        if len(top) >= limit:
            break

    return {
        'peak_mb': 0.0,   # preenchido pelo caller com tracemalloc.get_traced_memory()
        'top_allocs': top,
    }


# ─── MODO AUTÓPSIA ───────────────────────────────────────────────────────────

def run_debug(script_path: str):
    abs_path   = os.path.abspath(script_path)
    pkg_name, _ = _resolve_package(abs_path)
    debug_data = {'status': 'unknown', 'variables': {}, 'error': None}
    globs      = {
        '__name__':    '__main__',
        '__file__':    abs_path,
        '__package__': pkg_name,
    }
    try:
        sys.stdout.write("\n--- BOOTING AEGIS SANDBOX ---\n")
        sys.stdout.flush()
        from doxoade.tools.security_utils import restricted_safe_exec
        with open(abs_path, 'r', encoding='utf-8') as f:
            content = f.read()
        restricted_safe_exec(content, globs, allow_imports=True)

        debug_data['status']    = 'success'
        debug_data['variables'] = _capture_locals(globs)
        for k, v in globs.items():
            if not k.startswith('__') and not isinstance(v, types.ModuleType):
                try:
                    debug_data['variables'][k] = safe_serialize(v)
                except Exception as exc:
                    import logging as _log
                    _log.error(f"[INFRA] run_debug: {exc}")

    except Exception as e:
        import sys as exc_sys
        from traceback import print_tb as exc_trace
        _, exc_obj, exc_tb = exc_sys.exc_info()
        print(f"\033[31m ■ Exception type: {e} ■ Exception value: {exc_obj}\n")
        exc_trace(exc_tb)
        debug_data['status']    = 'error'
        debug_data['error']     = str(e)
        _, _, tb                = sys.exc_info()
        while tb.tb_next: tb   = tb.tb_next
        frame                   = tb.tb_frame
        debug_data['traceback'] = traceback.format_exc()
        debug_data['line']      = tb.tb_lineno
        for k, v in frame.f_locals.items():
            if not k.startswith('__'):
                debug_data['variables'][k] = safe_serialize(v)

    print("\n---DOXOADE-DEBUG-DATA---")
    print(json.dumps(debug_data, ensure_ascii=False))


# ─── MODO PERFIL PROFUNDO ─────────────────────────────────────────────────────

def run_profile(script_path: str):
    """
    Executa o script com três camadas de instrumentação simultâneas:

      1. _LineTimer (sys.settrace) — tempo por linha, hits, ms/hit
      2. cProfile               — calls, total_time, cumulative por função
      3. tracemalloc             — alocações de memória por linha

    Emite ---DOXOADE-PROFILE-DATA--- com o JSON completo ao fim.
    """
    abs_path = os.path.abspath(script_path)
    pkg_name, _ = _resolve_package(abs_path)
    profile_data = {
        'status':    'unknown',
        'variables': {},
        'error':     None,
        'profile':   {},
    }
    globs = {
        '__name__':    '__main__',
        '__file__':    abs_path,
        '__package__': pkg_name,
    }

    line_timer = _LineTimer()
    profiler   = cProfile.Profile()

    try:
        sys.stdout.write("\n--- BOOTING AEGIS PROFILE ENGINE ---\n")
        sys.stdout.flush()

        from doxoade.tools.security_utils import restricted_safe_exec
        with open(abs_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # ── Ativa as três camadas ────────────────────────────────────────────
        tracemalloc.start()
        sys.settrace(line_timer.tracer)
        profiler.enable()

        t0 = time.perf_counter()
        try:
            restricted_safe_exec(content, globs, allow_imports=True)
        finally:
            profiler.disable()
            sys.settrace(None)
            _, peak = tracemalloc.get_traced_memory()
            mem_snapshot = tracemalloc.take_snapshot()
            tracemalloc.stop()
        elapsed_ms = (time.perf_counter() - t0) * 1000

        # ── Coleta variáveis ─────────────────────────────────────────────────
        profile_data['status']    = 'success'
        profile_data['variables'] = _capture_locals(globs)

        # ── Monta bloco de perfil ────────────────────────────────────────────
        mem_stats              = _extract_memory_stats(mem_snapshot, abs_path)
        mem_stats['peak_mb']   = round(peak / 1024 / 1024, 4)

        profile_data['profile'] = {
            'total_ms':  round(elapsed_ms, 2),
            'lines':     line_timer.top_lines(abs_path),
            'functions': _extract_function_stats(profiler, abs_path),
            'memory':    mem_stats,
        }

    except Exception as e:
        profiler.disable()
        sys.settrace(None)
        if tracemalloc.is_tracing():
            tracemalloc.stop()

        import sys as exc_sys
        from traceback import print_tb as exc_trace
        _, exc_obj, exc_tb = exc_sys.exc_info()
        print(f"\033[31m ■ Exception type: {e} ■ Exception value: {exc_obj}\n")
        exc_trace(exc_tb)

        profile_data['status']    = 'error'
        profile_data['error']     = str(e)
        _, _, tb                  = sys.exc_info()
        if tb:
            while tb.tb_next: tb  = tb.tb_next
            frame                 = tb.tb_frame
            profile_data['traceback'] = traceback.format_exc()
            profile_data['line']      = tb.tb_lineno
            for k, v in frame.f_locals.items():
                if not k.startswith('__'):
                    profile_data['variables'][k] = safe_serialize(v)

        # Emite o que foi coletado até o crash
        elapsed_end = time.perf_counter()
        profile_data['profile'] = {
            'total_ms':  0,
            'lines':     line_timer.top_lines(abs_path),
            'functions': [],
            'memory':    {'peak_mb': 0.0, 'top_allocs': []},
        }

    print("\n---DOXOADE-PROFILE-DATA---")
    print(json.dumps(profile_data, ensure_ascii=False))


# ─── ENTRY POINT ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(1)

    script_to_run = sys.argv[1]
    mode          = sys.argv[2] if len(sys.argv) > 2 else 'debug'

    # Injeta os argumentos corretamente no sys.argv global
    sys.argv = [script_to_run] + sys.argv[3:]

    if mode == 'profile':
        run_profile(script_to_run)
    else:
        run_debug(script_to_run)