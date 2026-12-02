# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-02T04:10:55.942462+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 83
- **Files in Report:** 83
- **Avg Complexity:** 24.53
- **Debt Tags:** 1

## 🏛️ God Glossary

- **Zeus**: ⚡ Kernel / Orquestrador / Root. Controla permissões e roteamento (CLI, __main__).
- **Hera**: 🦚 Consistência / Contratos / Estado. Mantém a integridade de dados inter-sistemas.
- **Poseidon**: 🌊 Streams / I/O / Caos controlável. Lida com I/O de arquivos e redes.
- **Hades**: 💀 Persistência / Arquivamento. Armazena histórico e logs profundos (banco de dados, cache).
- **Atena**: 🦉 Estratégia / Arquitetura. Define design patterns e lógica de análise profunda.
- **Ares**: ⚔️ Força Bruta / Hack. Ofensiva, scripts rígidos e de execução agressiva (segurança, check).
- **Apolo**: ☀️ Ordem / Código Limpo. Responsável por UI/UX clara no terminal (display, telemetry).
- **Ártemis**: 🏹 Ferramentas Autônomas. Espírito original do Doxoade, independência e precisão.
- **Hefesto**: 🔨 Construção / Engenharia. Build systems, compilação C/Cython (Vulcan).
- **Hermes**: 🪽 Comunicação. APIs, bridges inter-sistemas (integração, middlewares).
- **Dionísio**: 🍷 Caos Criativo. Prototipagem, laboratórios de experimentação, documentação.
- **Rá**: ☀️ Loop Principal. Fonte de energia, clock do sistema.
- **Osíris**: 🌱 Persistência e Renascimento. Snapshots e recovery.
- **Ísis**: ✨ Integração. Magia de juntar partes quebradas (Middlewares).
- **Hórus**: 🦅 Observabilidade. O olho que tudo vê (Telemetria, Chronos).
- **Ma'at**: ⚖️ Ordem e Invariantes. O que nunca pode quebrar (Asserções, auditoria).
- **Anúbis**: 🐺 Validação e Auditoria. O juiz que decide o que passa ou morre (check, security).
- **Thoth**: 📖 Linguagem e Lógica. AST Parsers, Inteligência Simbólica.
- **Set**: 🏜️ Entropia. Falhas esperadas, inputs maliciosos. O sistema maduro espera por Set.
- **Vulcan**: 🔥 Metalurgia Nativa. Compilação C/Cython de alta performance.

## 🗺️ Codebase Map

### ⚡ [Anúbis] `doxoade/tools/vulcan/_inspector.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** get_line_expansion_ratio, __init__, inspect_c_lang, inspect_cython

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import os
from typing import Dict, Any
HOT_SYMBOLS = {
    "PyObject_GetAttr": 10,     
    "PyObject_GetItem": 12,     
    "PyNumber_Add": 8,          
    "Py_INCREF": 2,             
    "Py_DECREF": 2,
    "PyImport_ImportModule": 20, 
    "PyEval_EvalCode": 50,      
    "PyErr_Occurred": 5,        
}
class VulcanInspector:
    def __init__(self, path: str):
        self.path = path
        self.stats = {"lines": 0, "hot_calls": 0, "score": 0, "symbols_found": {}}
    def inspect_c_lang(self) -> Dict[str, Any]:
        if not os.path.exists(self.path):
            return {"error": f"Arquivo C não encontrado: {self.path}"}
        with open(self.path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            self.stats["lines"] = len(content.splitlines())
            for sym, weight in HOT_SYMBOLS.items():
                count = len(re.findall(re.escape(sym), content))
                if count > 0:
                    self.stats["symbols_found"][sym] = count
                    self.stats["hot_calls"] += count
                    self.stats["score"] += (count * weight)
        return self.stats
    def inspect_cython(self) -> Dict[str, Any]:
        if not os.path.exists(self.path):
            return {"error": f"Arquivo Cython não encontrado: {self.path}"}
        analysis = {"untyped_vars": 0, "untyped_args": 0, "loops": 0}
        with open(self.path, "r", encoding="utf-8") as f:
            for line in f:
                if re.search(r"\s+(for|while)\s+", line):
                    analysis["loops"] += 1
                if re.search(r"^\s*[a-zA-Z_][a-zA-Z0-9_]*\s*=\s*", line):
                    if "cdef" not in line:
                        analysis["untyped_vars"] += 1
        return analysis
def get_line_expansion_ratio(pyx_path: str, c_path: str) -> float:
    try:
        with open(pyx_path, "r") as f: pyx_l = len(f.readlines())
        with open(c_path, "r") as f: c_l = len(f.readlines())
        return round(c_l / max(1, pyx_l), 2)
    except Exception:
        return 0.0
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/_thermal.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** format_heat_bar, calculate_temperature, get_fever_status, get_recommendation

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
class ThermalMapper:
    @staticmethod
    def calculate_temperature(hot_score: int, line_count: int) -> float:
        if line_count == 0: return 0.0
        friction = (hot_score * 10) / (line_count / 10)
        return min(100.0, round(friction, 2))
    @staticmethod
    def get_fever_status(elapsed_ms: float, baseline_ms: float) -> str:
        if elapsed_ms <= (baseline_ms * 1.2):
            return "NORMAL (Cold)"
        if elapsed_ms <= (baseline_ms * 2.0):
            return "FEBRIL (Warm)"
        return "CRÍTICO (IGNITION)"
    @staticmethod
    def get_recommendation(temp: float) -> str:
        if temp < 30:
            return "Saudável. Código operando próximo ao metal."
        if temp < 70:
            return "Inflamação moderada. Revise tipagem estática (cdef)."
        return "IGNIÇÃO: Fricção C-API extrema. Substitua por C puro ou .s (ASM)."
def format_heat_bar(temp: float, width: int = 20) -> str:
    filled = int((temp / 100) * width)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {temp}°C"
```

### ⚡ [Hades] `doxoade/tools/vulcan/abi_gate.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** _host_info, _is_valid_pyd, run_abi_gate

```python
import os, json, struct, time
from pathlib import Path
def _host_info():
    return {'os': os.name, 'bits': struct.calcsize('P') * 8, 'py_arch': f"{struct.calcsize('P') * 8}-bit"}
def _is_valid_pyd(path: Path) -> tuple[bool, str]:
    try:
        if path.stat().st_size < 1024:
            return (False, 'FILE_TOO_SMALL')
        with path.open('rb') as f:
            if f.read(2) != b'MZ':
                return (False, 'INVALID_PE_MAGIC')
            f.seek(60)
            pe_header_offset = struct.unpack('<I', f.read(4))[0]
            f.seek(pe_header_offset + 4)
            machine_type = struct.unpack('<H', f.read(2))[0]
            host_bits = struct.calcsize('P') * 8
            if host_bits == 64 and machine_type != 34404:
                return (False, 'ARCH_MISMATCH (Host=64, Bin=32)')
            if host_bits == 32 and machine_type != 332:
                return (False, 'ARCH_MISMATCH (Host=32, Bin=64)')
        return (True, 'OK')
    except Exception as e:
        return (False, f'EXCEPTION:{e}')
def run_abi_gate(project_root: str) -> dict:
    from .artifact_manager import ensure_dirs, promote_to_bin, quarantine
    ensure_dirs(project_root)
    base = Path(project_root) / '.doxoade' / 'vulcan'
    staging = base / 'staging'
    report = {'timestamp': time.time(), 'host': _host_info(), 'approved': [], 'quarantined': []}
    for pyd in staging.glob(f"*.{('pyd' if os.name == 'nt' else 'so')}"):
        is_ok, reason = (True, 'OK')
        if os.name == 'nt':
            is_ok, reason = _is_valid_pyd(pyd)
        if is_ok:
            promote_to_bin(project_root, pyd)
            report['approved'].append(pyd.name)
        else:
            quarantine(project_root, pyd, reason)
            report['quarantined'].append({'file': pyd.name, 'reason': reason})
    (base / 'abi_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/accelerator.c`
- **Complexity:** 8 | **Status:** stable_c_cpp
- **Functions:** fast_search_in_file, PyInit_vulcan_accelerator, vulcan_fast_scan

```c
#include <Python.h>
#include <stdio.h>
#include <string.h>
static int fast_search_in_file(const char *filename, const char **patterns, int num_patterns) {
    FILE *fp = fopen(filename, "rb");
    if (!fp) return 0;
    char buffer[8192];
    size_t bytes_read = fread(buffer, 1, sizeof(buffer), fp);
    fclose(fp);
    if (bytes_read == 0) return 0;
    for (int i = 0; i < num_patterns; i++) {
        if (memmem(buffer, bytes_read, patterns[i], strlen(patterns[i])) != NULL) {
            return 1;
        }
    }
    return 0;
}
static PyObject* vulcan_fast_scan(PyObject* self, PyObject* args) {
    PyObject *file_list;
    if (!PyArg_ParseTuple(args, "O", &file_list)) return NULL;
    const char *patterns[] = {"@click.", "[VULCAN-SKIP]", "import click"};
    PyObject *result_list = PyList_New(0);
    Py_ssize_t n = PyList_Size(file_list);
    for (Py_ssize_t i = 0; i < n; i++) {
        PyObject *item = PyList_GetItem(file_list, i);
        const char *filename = PyUnicode_AsUTF8(item);
        if (fast_search_in_file(filename, patterns, 3)) {
            PyList_Append(result_list, item);
        }
    }
    return result_list;
}
static PyMethodDef VulcanMethods[] = {
    {"fast_scan", vulcan_fast_scan, METH_VARARGS, "Scan de arquivos para Smart Skip"},
    {NULL, NULL, 0, NULL}
};
static struct PyModuleDef vulcan_acc_module = {
    PyModuleDef_HEAD_INIT, "vulcan_accelerator", NULL, -1, VulcanMethods
};
PyMODINIT_FUNC PyInit_vulcan_accelerator(void) {
    return PyModuleCreate(&vulcan_acc_module);
}
```

### ⚡ [Hades] `doxoade/tools/vulcan/advisor.py`
- **Complexity:** 13 | **Status:** stable
- **Functions:** __init__, get_optimization_candidates, _process_telemetry, _is_already_compiled, get_hot_dependencies

```python
import re
import os, json, hashlib
from pathlib import Path
from collections import defaultdict
from doxoade.core_database import get_db_connection
class VulcanAdvisor:
    def __init__(self, project_root: str):
        self.root = Path(project_root).resolve()
        self.bin_dir = self.root / '.doxoade' / 'vulcan' / 'bin'
        self.MIN_HITS = 3
    def get_optimization_candidates(self, force: bool=False) -> list:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = 'SELECT line_profile_data, working_dir FROM command_history ORDER BY id DESC LIMIT 100'
        try:
            cursor.execute(query)
            return self._process_telemetry(cursor.fetchall(), force)
        finally:
            conn.close()
    def _process_telemetry(self, rows, force: bool) -> list:
        aggregated = {}
        for profile_json, db_work_dir in rows:
            if not profile_json:
                continue
            try:
                for item in json.loads(profile_json):
                    f_raw = item['file'].replace('\\\\', '/')
                    abs_f = os.path.abspath(os.path.join(db_work_dir, f_raw))
                    if os.path.exists(abs_f):
                        aggregated[abs_f] = aggregated.get(abs_f, 0) + item['hits']
            except Exception:
                continue
        candidates = []
        for file_path, hits in sorted(aggregated.items(), key=lambda x: x[1], reverse=True):
            if hits < self.MIN_HITS:
                continue
            if not force and self._is_already_compiled(file_path):
                continue
            candidates.append({'file': file_path, 'hits': hits})
        return candidates
    def _is_already_compiled(self, py_path: str) -> bool:
        abs_path = Path(py_path).resolve()
        path_hash = hashlib.sha256(str(abs_path).encode()).hexdigest()[:6]
        pattern = f'v_{abs_path.stem}_{path_hash}*'
        ext = '.pyd' if os.name == 'nt' else '.so'
        bins = list(self.bin_dir.glob(f'{pattern}{ext}'))
        if not bins:
            return False
        latest_bin_mtime = max((os.path.getmtime(b) for b in bins))
        return os.path.getmtime(py_path) <= latest_bin_mtime
    def get_hot_dependencies(self) -> dict:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = 'SELECT line_profile_data, working_dir FROM command_history WHERE line_profile_data IS NOT NULL ORDER BY id DESC LIMIT 200'
        hot_libs = defaultdict(int)
        try:
            cursor.execute(query)
            rows = cursor.fetchall()
            for profile_json, db_work_dir in rows:
                try:
                    for item in json.loads(profile_json):
                        f_raw = item['file'].replace('\\\\', '/')
                        if 'site-packages' not in f_raw:
                            continue
                        match = re.search('site-packages[\\\\\\\\/]([^\\\\\\\\/]+)', f_raw)
                        if match:
                            lib_name = match.group(1)
                            if not lib_name.startswith('_'):
                                hot_libs[lib_name] += item['hits']
                except (json.JSONDecodeError, KeyError):
                    continue
        finally:
            conn.close()
        return dict(sorted(hot_libs.items(), key=lambda item: item[1], reverse=True))
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/alloc_scanner.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** visit_For

```python
import ast
class AllocScanner(ast.NodeVisitor):
    def visit_For(self, node):
        for child in ast.walk(node):
            if isinstance(child, ast.BinOp) and isinstance(child.op, (ast.Add, ast.Mult)):
                print(f"   [ALERTA:ALLOC] L{child.lineno}: Concatenação detectada em loop. Sugestão: use bytearray ou pre-allocation.")
            if isinstance(child, ast.Dict):
                print(f"   [ALERTA:ALLOC] L{child.lineno}: Dicionário criado dentro de loop. Alto custo de memória.")
```

### ⚡ [Hades] `doxoade/tools/vulcan/artifact_manager.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** _base, ensure_dirs, _log, promote_to_bin, quarantine, _run_probe_subprocess, probe_and_promote

```python
from pathlib import Path
import shutil
import subprocess
import os, sys, json
import time
LOG_NAME = 'artifacts.log'
def _base(project_root: str) -> Path:
    return Path(project_root) / '.doxoade' / 'vulcan'
def ensure_dirs(project_root: str):
    base = _base(project_root)
    for name in ('bin', 'staging', 'quarantine', 'logs'):
        (base / name).mkdir(parents=True, exist_ok=True)
def _log(project_root: str, msg: str):
    logs_dir = _base(project_root) / 'logs'
    with open(logs_dir / 'artifacts.log', 'a', encoding='utf-8') as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n")
def promote_to_bin(project_root: str, pyd_path: Path):
    ensure_dirs(project_root)
    dst = _base(project_root) / 'bin' / pyd_path.name
    shutil.move(str(pyd_path), str(dst))
    _log(project_root, f'PROMOTED {pyd_path.name} -> bin/')
    return dst
def quarantine(project_root: str, pyd_path: Path, reason: str):
    ensure_dirs(project_root)
    dst = _base(project_root) / 'quarantine' / pyd_path.name
    shutil.move(str(pyd_path), str(dst))
    _log(project_root, f'QUARANTINED {pyd_path.name} (Reason: {reason})')
    return dst
def _run_probe_subprocess(project_root: str, module_name: str, python_exe: str=None, timeout: int=10) -> dict:
    python_exe = sys.executable
    exe = python_exe or sys.executable
    probe_script = Path(__file__).resolve().parent / 'probe_import.py'
    if not probe_script.exists():
        return {'ok': False, 'error': 'probe_script_not_found'}
    env = os.environ.copy()
    bin_path = str(_base(project_root) / 'bin')
    env['PYTHONPATH'] = os.pathsep.join([bin_path, env.get('PYTHONPATH', '')])
    cmd = [python_exe, str(probe_script), module_name]
    try:
        proc = subprocess.run(cmd, capture_output=True, env=env, timeout=10, text=True, encoding='utf-8')
        result_data = json.loads(proc.stdout) if proc.stdout else {'ok': False, 'error': proc.stderr}
        return result_data
    except (subprocess.TimeoutExpired, json.JSONDecodeError) as e:
        import sys as exc_sys
        from traceback import print_tb as exc_trace
        _, exc_obj, exc_tb = exc_sys.exc_info()
        print(f"\x1b[31m ■ Exception type: {e} . . .  ■ Exception value: {'\n  >>>   '.join(str(exc_obj).split("'"))} \x1b[0m")
        exc_trace(exc_tb)
        return {'ok': False, 'error': f'Probe execution failed: {type(e).__name__}'}
def probe_and_promote(project_root: str, module_name: str, pyd_path: Path, python_exe: str=None, timeout: int=10):
    promoted_path = promote_to_bin(project_root, pyd_path)
    probe_result = _run_probe_subprocess(project_root, module_name, python_exe=python_exe, timeout=timeout)
    if probe_result.get('ok'):
        _log(project_root, f'PROBE-OK: {module_name} is valid.')
        return {'ok': True, 'action': 'promoted', 'path': str(promoted_path)}
    else:
        reason = probe_result.get('error', 'unknown_probe_failure')
        quarantined_path = quarantine(project_root, promoted_path, str(reason))
        return {'ok': False, 'action': 'quarantined', 'path': str(quarantined_path), 'probe': probe_result}
```

### ⚡ [Hades] `doxoade/tools/vulcan/auto_repair.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** _vulcan_base, _staging_dir, _bin_dir, _quarantine_dir, _ensure_dirs, _log, _promote, _quarantine, _validate_import_in_subprocess, _guess_module_src_dirs, auto_repair_module
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import os
import sys
import subprocess
import shutil
import json
import time
from pathlib import Path
from doxoade.tools.vulcan.abi_gate import run_abi_gate
from doxoade.tools.vulcan.compiler_safe import compile_module
from doxoade.tools.vulcan.artifact_manager import probe_and_promote
PROBE_SCRIPT = Path(__file__).resolve().parent / 'probe_import.py'
def _vulcan_base(project_root: str) -> Path:
    return Path(project_root) / '.doxoade' / 'vulcan'
def _staging_dir(project_root: str) -> Path:
    return _vulcan_base(project_root) / 'staging'
def _bin_dir(project_root: str) -> Path:
    return _vulcan_base(project_root) / 'bin'
def _quarantine_dir(project_root: str) -> Path:
    return _vulcan_base(project_root) / 'quarantine'
def _ensure_dirs(project_root: str):
    for d in (_staging_dir(project_root), _bin_dir(project_root), _quarantine_dir(project_root)):
        d.mkdir(parents=True, exist_ok=True)
def _log(project_root: str, msg: str):
    base = _vulcan_base(project_root)
    logs = base / 'logs'
    logs.mkdir(parents=True, exist_ok=True)
    with open(logs / 'auto_repair.log', 'a', encoding='utf-8') as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n")
def _promote(proj_root: str, pyd_path: Path):
    bin_dir = _bin_dir(proj_root)
    dst = bin_dir / pyd_path.name
    shutil.move(str(pyd_path), str(dst))
    return dst
def _quarantine(proj_root: str, pyd_path: Path, reason: str):
    qdir = _quarantine_dir(proj_root)
    dst = qdir / pyd_path.name
    shutil.move(str(pyd_path), str(dst))
    _log(proj_root, f'quarantined {pyd_path.name} reason={reason}')
    return dst
def _validate_import_in_subprocess(project_root: str, module_name: str, python_exe: str=None, timeout: int=10):
    python_exe = python_exe or sys.executable
    env = os.environ.copy()
    project_root_abs = str(Path(project_root).resolve())
    env['PYTHONPATH'] = os.pathsep.join([project_root_abs, env.get('PYTHONPATH', '')])
    cmd = [python_exe, str(PROBE_SCRIPT), module_name]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=timeout, text=True)
        out = (proc.stdout or '').strip()
        try:
            res_json = json.loads(out) if out else {}
        except Exception as e:
            res_json = {'ok': False, 'error': 'invalid_probe_output', 'stdout': out, 'stderr': proc.stderr}
        res_json['_returncode'] = proc.returncode
        res_json['_stderr'] = proc.stderr
        return res_json
    except subprocess.TimeoutExpired as e:
        print(f'\x1b[31m ■ Erro: {e}')
        return {'ok': False, 'error': 'timeout', 'details': str(e)}
def _guess_module_src_dirs(project_root: str, module_name: str) -> list[Path]:
    last = module_name.split('.')[-1]
    root = Path(project_root)
    candidates = [root / last, root / 'doxoade' / 'tools' / last, root / 'doxoade' / last, root]
    seen = []
    out = []
    for c in candidates:
        rc = c.resolve() if c.exists() else c
        if str(rc) not in seen:
            seen.append(str(rc))
            out.append(c)
    return out
def auto_repair_module(project_root: str, module_name: str, module_src_dir: str=None, retries: int=1, python_exe: str=None):
    _ensure_dirs(project_root)
    python_exe = python_exe or sys.executable
    report = {'module': module_name, 'attempts': [], 'final': None}
    if module_src_dir:
        src = Path(module_src_dir)
        if not src.is_absolute():
            src = Path(project_root) / src
        if not src.exists():
            raise FileNotFoundError(f'Provided module_src_dir does not exist: {src}')
        candidate_dirs = [src]
    else:
        candidate_dirs = _guess_module_src_dirs(project_root, module_name)
    attempt_no = 0
    for candidate in candidate_dirs:
        for attempt in range(1, retries + 2):
            attempt_no += 1
            step = {'attempt': attempt_no, 'time': time.time(), 'actions': []}
            try:
                if not candidate.exists():
                    step['exception'] = f'candidate path does not exist: {candidate}'
                    report['attempts'].append(step)
                    _log(project_root, step['exception'])
                    break
                step['actions'].append(f'compile {candidate} -> staging')
                try:
                    moved = compile_module(candidate, _staging_dir(project_root), project_root=Path(project_root))
                except Exception as e:
                    print(f'\x1b[31m ■ Erro: {e}')
                    step['exception'] = f'compile_failed: {e}'
                    report['attempts'].append(step)
                    _log(project_root, step['exception'])
                    continue
                step['actions'].append('run abi_gate')
                run_abi_gate(project_root)
                stem = module_name.split('.')[-1]
                ext = '.pyd' if os.name == 'nt' else '.so'
                bin_dir = _bin_dir(project_root)
                candidates_found = sorted(bin_dir.glob(f'v_{stem}*{ext}'), key=lambda p: p.stat().st_mtime, reverse=True)
                if not candidates_found:
                    step['actions'].append('no candidate found in bin after gate')
                    report['attempts'].append(step)
                    _log(project_root, 'no promoted candidate found; continuing')
                    continue
                chosen = candidates_found[0]
                step['actions'].append(f'promoted_candidate={chosen.name}')
                step['actions'].append('probe_import subprocess check')
                probe_res = _validate_import_in_subprocess(project_root, module_name, python_exe=python_exe)
                step['probe'] = probe_res
                res = probe_and_promote(project_root, module_name, Path(str(chosen)), python_exe=python_exe, timeout=12)
                if res.get('ok'):
                    _log(project_root, f"auto_repair: promoted {res.get('path')}")
                    report['final'] = {'status': 'ok', 'chosen': Path(res.get('path')).name, 'probe': res.get('probe')}
                    return report
                else:
                    _log(project_root, f"auto_repair: artifact quarantined reason={res.get('probe')}")
            except Exception as e:
                print(f'\x1b[31m ■ Erro: {e}')
                step['exception'] = str(e)
                report['attempts'].append(step)
                _log(project_root, f'auto_repair exception module={module_name} exc={e}')
                continue
    report['final'] = {'status': 'failed', 'attempts': len(report['attempts'])}
    return report
```

### ⚡ [Zeus] `doxoade/tools/vulcan/autopilot.py`
- **Complexity:** 39 | **Status:** stable
- **Functions:** recursion_guard, _forge_worker, _kill_registry, wrapper, __init__, _available_mem_mb, _resolve_max_workers, _filter_candidates, _limit_auto_candidates, scan_and_optimize, _run_pitstop, _print_pitstop_summary, _run_legacy, _process_target, _on_result

```python
import hashlib
import os
import re
import sys
import signal
import threading
import click
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style
from .environment import VulcanEnvironment
from .advisor import VulcanAdvisor
from .compiler import VulcanCompiler
from concurrent.futures import ThreadPoolExecutor
_STREAMING_THRESHOLD = 15
_RECURSION_LIMIT = 10
_call_depth = 0
def recursion_guard(func):
    def wrapper(*args, **kwargs):
        global _call_depth
        _call_depth += 1
        if _call_depth > _RECURSION_LIMIT:
            from doxoade.rescue import activate_protocol
            activate_protocol("RecursionError: Limite de segurança do Autopilot atingido (Vetor de Loop Detectado)")
        try:
            return func(*args, **kwargs)
        finally:
            _call_depth -= 1
    return wrapper
def _forge_worker(task: dict) -> dict:
    if threading.current_thread() is threading.main_thread():
        try:
            signal.signal(signal.SIGINT, signal.SIG_IGN)
        except OSError:
            pass
    file_path = task['file_path']
    foundry_str = task['foundry']
    bin_str = task['bin_dir']
    pid_registry = task['pid_registry']
    project_root = task.get('project_root', '')
    abs_path = Path(file_path).resolve()
    prevalidated = bool(task.get('prevalidated'))
    from .forge import VulcanForge, assess_file_for_vulcan
    if not prevalidated:
        if VulcanForge.is_self_referential(str(abs_path)):
            return {'name': abs_path.name, 'ok': False, 'err': 'vulcan self-file: pulado', 'skip': True}
        eligible, reason, _ = assess_file_for_vulcan(str(abs_path))
        if not eligible:
            return {'name': abs_path.name, 'ok': False, 'err': f'pulado: {reason}', 'skip': True}
    path_hash = hashlib.sha256(str(abs_path).encode()).hexdigest()[:6]
    _safe_stem = re.sub('[^a-zA-Z0-9_]', '_', abs_path.stem)
    module_name = f'v_{_safe_stem}_{path_hash}'
    try:
        sys.stdout.write(f'   [VULCAN:FORGE] {abs_path.name}...\n')
        sys.stdout.flush()
        forge = VulcanForge(str(abs_path), env_root=project_root)
        pyx_code = forge.generate_source(str(abs_path))
        if not pyx_code:
            return {'name': abs_path.name, 'ok': False, 'err': 'pyx_code vazio'}
        foundry = Path(foundry_str)
        bin_dir = Path(bin_str)
        (foundry / f'{module_name}.pyx').write_text(pyx_code, encoding='utf-8')
        if project_root:
            try:
                from doxoade.tools.vulcan.opt_cache import generate_opt_py
                generate_opt_py(Path(project_root), abs_path)
            except Exception:
                pass
        env = object.__new__(VulcanEnvironment)
        env.root = foundry.parent.parent
        env.work_dir = foundry.parent
        env.foundry = foundry
        env.bin_dir = bin_dir
        env.logs = foundry.parent / 'audit.log'
        compiler = VulcanCompiler(env, pid_registry=pid_registry)
        ok, err = compiler.compile(module_name)
        return {'name': abs_path.name, 'ok': ok, 'err': err or None}
    except Exception as e:
        return {'name': abs_path.name, 'ok': False, 'err': str(e)[:80]}
def _kill_registry(pid_registry: dict):
    try:
        import psutil
        for key, pid in list(pid_registry.items()):
            try:
                proc = psutil.Process(pid)
                for child in proc.children(recursive=True):
                    child.kill()
                proc.kill()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
    except ImportError:
        for key, pid in list(pid_registry.items()):
            try:
                os.kill(pid, signal.SIGTERM)
            except Exception:
                pass
    finally:
        pid_registry.clear()
class VulcanAutopilot:
    def __init__(self, project_root: str):
        self.root = Path(project_root).resolve()
        self.env = VulcanEnvironment(self.root)
        self.advisor = VulcanAdvisor(self.root)
        self._pid_registry: dict = {}
        self.compiler = VulcanCompiler(self.env, pid_registry=self._pid_registry)
    @staticmethod
    def _available_mem_mb() -> int | None:
        try:
            import psutil
            return int(psutil.virtual_memory().available / (1024 * 1024))
        except Exception:
            return None
    @classmethod
    def _resolve_max_workers(cls, max_workers: int | None=None) -> int:
        if isinstance(max_workers, int) and max_workers > 0:
            return max_workers
        env_jobs = os.environ.get('DOXOADE_VULCAN_JOBS', '').strip()
        if env_jobs.isdigit() and int(env_jobs) > 0:
            return int(env_jobs)
        cpu = os.cpu_count() or 2
        tuned = max(2, min(8, cpu + 1))
        avail_mb = cls._available_mem_mb()
        if avail_mb is not None:
            if avail_mb < 3072:
                return 2
            if avail_mb < 6144:
                return min(tuned, 3)
        return tuned
    def _filter_candidates(self, candidates, force_recompile):
        from .forge import assess_file_for_vulcan
        filtered: list[dict] = []
        skip_details = {} 
        for c in candidates:
            file_path = c['file']
            eligible, reason, details = assess_file_for_vulcan(file_path)
            if not eligible:
                if reason not in skip_details: skip_details[reason] = []
                skip_details[reason].append({'name': os.path.basename(file_path), 'info': details})
                continue
            if not force_recompile and self.advisor._is_already_compiled(file_path):
                continue
            c['__vulcan_validated'] = True
            filtered.append(c)
        if skip_details:
            click.echo(f'\n{Fore.YELLOW}📂 LAUDO DE SEGURANÇA VULCAN (Aegis Shield):{Style.RESET_ALL}')
            for reason, files in skip_details.items():
                click.echo(f'   {Fore.RED}✘ {reason}:{Style.RESET_ALL}')
                for f_data in files:
                    click.echo(f'      • {Fore.WHITE}{f_data["name"]}{Style.RESET_ALL}')
                    for detail in f_data['info']:
                        click.echo(f'        {Style.DIM}↳ {detail}{Style.RESET_ALL}')
        return filtered
    @staticmethod
    def _limit_auto_candidates(candidates: list[dict]) -> tuple[list[dict], int]:
        raw_limit = os.environ.get('DOXOADE_VULCAN_AUTO_TARGET_CAP', '12').strip()
        limit = int(raw_limit) if raw_limit.isdigit() and int(raw_limit) > 0 else 12
        if len(candidates) <= limit:
            return (candidates, 0)
        return (candidates[:limit], len(candidates) - limit)
    def scan_and_optimize(self, candidates=None, force_recompile=False, max_workers: int | None=None,
                          use_pitstop: bool=True, streaming: bool=True, use_soteria=False):
        auto_mode = not candidates
        if auto_mode:
            print(f'{Fore.CYAN}   > Consultando telemetria...{Fore.RESET}')
            candidates = self.advisor.get_optimization_candidates(force=force_recompile)
        if not candidates:
            print(f'   {Fore.WHITE}Nenhum candidato para otimização.{Fore.RESET}')
            return
        total_before = len(candidates)
        candidates = self._filter_candidates(candidates, force_recompile=force_recompile)
        skipped = total_before - len(candidates)
        auto_trimmed = 0
        if auto_mode and candidates:
            candidates, auto_trimmed = self._limit_auto_candidates(candidates)
            if auto_trimmed:
                print(f'   {Fore.BLUE}↷ Modo automático: limitando lote para {len(candidates)} alvos (restantes: {auto_trimmed}){Fore.RESET}')
        if not candidates:
            print(f'   {Fore.WHITE}Nenhum candidato elegível (skips={skipped}).{Fore.RESET}')
            return
        max_workers = self._resolve_max_workers(max_workers)
        if use_pitstop:
            from .pitstop import PitstopEngine
            engine = PitstopEngine(self.env, pid_registry=self._pid_registry)
            stats = engine.run(
                candidates=candidates, 
                max_workers=max_workers, 
                force_recompile=force_recompile,
                use_soteria=use_soteria, 
                on_result=None 
            )
            self._print_pitstop_summary(stats)
            return stats
        else:
            self._run_legacy(candidates, max_workers, use_soteria=use_soteria)
        self.compiler.save_telemetry_report(self.root)
    @recursion_guard
    def _run_pitstop(self, candidates: list[dict], force_recompile: bool, max_workers: int, streaming: bool) -> None:
        from .pitstop import PitstopEngine
        engine = PitstopEngine(self.env, pid_registry=self._pid_registry)
        info = engine.warmup_info()
        print(f"   {Fore.MAGENTA}🔥 [PITSTOP] Engine warm-up — batch={info['batch_size']}, workers={max_workers}{Fore.RESET}")
        print(f"   {Fore.CYAN}   > cache: {info['cache']['entries']} entradas em {info['cache']['path']}{Fore.RESET}")
        def _on_result(file_path: str, ok: bool, err: str | None) -> None:
            name = Path(file_path).name
            if ok:
                print(f'   {Fore.GREEN}✔ {name:<35}{Fore.RESET}')
            elif err and 'pulado' in (err or '').lower():
                print(f'   {Fore.BLUE}↷ {name:<35} (skipped){Fore.RESET}')
            else:
                full_err = (err or 'falha desconhecida').strip()
                print(f'   {Fore.RED}✘ {name:<35}{Fore.RESET}')
                print(f'      {Fore.RED}└─ {full_err[:120]}{Fore.RESET}')
        try:
            if streaming and len(candidates) > _STREAMING_THRESHOLD:
                print(f'   {Fore.CYAN}   > Modo streaming ativado (forge ∥ compile){Fore.RESET}')
                stats = engine.run_streaming(candidates=candidates, max_workers=max_workers, force_recompile=force_recompile, on_result=_on_result)
            else:
                stats = engine.run(candidates=candidates, max_workers=max_workers, force_recompile=force_recompile, on_result=_on_result)
            self._print_pitstop_summary(stats)
        except KeyboardInterrupt:
            print(f'\n{Fore.YELLOW}⚠ Interrompendo PitStop...{Fore.RESET}')
            _kill_registry(self._pid_registry)
            raise
        finally:
            _kill_registry(self._pid_registry)
    def _print_pitstop_summary(self, stats: dict) -> None:
        from .compiler import COMPILATION_TELEMETRY
        s, f, c = (stats['success'], stats['failed'], stats['cached'])
        t_total = stats.get('total_time', 0.0)
        t_forge = stats.get('forge_time', 0.0)
        t_comp = stats.get('compile_time', 0.0)
        print(f"\n{Fore.CYAN}{'─' * 55}{Fore.RESET}")
        print(f'  {Fore.GREEN}✔ {s} compilado(s){Fore.RESET}  {Fore.YELLOW}✘ {f} falha(s){Fore.RESET}  {Fore.CYAN}↷ {c} cache(s){Fore.RESET}')
        print(f'  {Fore.WHITE}forge: {t_forge:.2f}s  compile: {t_comp:.2f}s  total: {t_total:.2f}s{Fore.RESET}')
        if s > 0:
            legacy_estimate = s * 2.5
            saving = max(0.0, legacy_estimate - t_comp)
            if saving > 1.0:
                print(f'  {Fore.GREEN}⚡ PitStop economizou ~{saving:.1f}s vs compilação individual{Fore.RESET}')
        print(f"{Fore.CYAN}{'─' * 55}{Fore.RESET}")
        if COMPILATION_TELEMETRY:
            m = COMPILATION_TELEMETRY[0]
            click.echo(f"\n{Fore.MAGENTA}🔬 [DIAGNÓSTICO HADES: VULCAN INTERNAL]{Style.RESET_ALL}")
            click.echo(f"   • Transformação Cython : {Fore.YELLOW}{m['cython_core_ms']:.0f}ms{Style.RESET_ALL}")
            click.echo(f"   • Fusão GCC (Média/Arq): {Fore.YELLOW}{m['gcc_avg_ms']:.0f}ms{Style.RESET_ALL}")
            click.echo(f"   • Fusão GCC (Total)     : {Fore.YELLOW}{m['gcc_total_ms']:.0f}ms{Style.RESET_ALL}")
            overhead = m['total_ms'] - (m['cython_core_ms'] + m['gcc_total_ms'])
            click.echo(f"   • Logística de Sistema : {Fore.RED}{overhead:.0f}ms{Style.RESET_ALL}")
    def _run_legacy(self, candidates: list[dict], max_workers: int) -> None:
        print(f'   {Fore.YELLOW}[LEGADO] Ativando {max_workers} threads...{Fore.RESET}')
        success_count = 0
        try:
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                for result in executor.map(self._process_target, candidates):
                    try:
                        file_path = result['file']
                        success = result['ok']
                        error_msg = result.get('err')
                        if success:
                            success_count += 1
                            print(f'   {Fore.GREEN}✔ {Path(file_path).name:<30}{Fore.RESET}')
                        else:
                            full_err = (error_msg or 'falha desconhecida').strip()
                            print(f'   {Fore.RED}✘ {Path(file_path).name:<30}{Fore.RESET}')
                            print(f'      {Fore.RED}└─ {full_err[:120]}{Fore.RESET}')
                    except Exception as e:
                        _, _exc_obj, exc_tb = sys.exc_info()
                        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1] if exc_tb else 'autopilot.py'
                        lineno = exc_tb.tb_lineno if exc_tb else '?'
                        print(f'\x1b[31m ■ {fname}:{lineno} {e}\x1b[0m')
            if success_count > 0:
                print(f'\n{Fore.GREEN}✔ {success_count} de {len(candidates)} módulos forjados.{Fore.RESET}')
            else:
                print(f'\n{Fore.RED}✘ Nenhum módulo pôde ser compilado.{Fore.RESET}')
        except KeyboardInterrupt:
            print(f'\n{Fore.YELLOW}⚠ Interrompendo... matando processos.{Fore.RESET}')
            _kill_registry(self._pid_registry)
            print(f'{Fore.YELLOW}[VULCAN] Forja cancelada.{Fore.RESET}')
            raise
    def _process_target(self, candidate: dict) -> dict:
        file_path = candidate['file']
        result = _forge_worker({'file_path': file_path, 'foundry': str(self.env.foundry), 'bin_dir': str(self.env.bin_dir), 'pid_registry': self._pid_registry, 'prevalidated': bool(candidate.get('__vulcan_validated')), 'project_root': str(self.root)})
        return {'file': file_path, 'ok': result['ok'], 'err': result.get('err')}
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/blitz_metal_quality.md`
- **Complexity:** 137 | **Status:** stable_md
- **Functions:** 🏛️ BLITZPLAN — Vulcan Generalista, Parte 1 — O Paradoxo do Vulcan Generalista, ✅ Caso a favor de compilar tudo (opção A), ❌ Caso contra compilar tudo (opção B), 🎯 A pergunta central, Parte 2 — Três Modos de Operação Propostos, Modo 1 — `SAFE` (padrão para usuário final), Modo 2 — `BALANCED` (padrão do doxoade-internal), Modo 3 — `AGGRESSIVE` (opt-in, debug/perf research), Parte 3 — O Padrão "Quase 90% Elegível" — Vale Repensar, O que "elegível" significa no código atual, Parte 4 — Onde Está o Valor Real do Vulcan Generalista, Valor 1 — O Tier 2 (`opt_py`) é o verdadeiro herói, Valor 2 — Os kernels nativos (`nexus_*`) são o verdadeiro Tier 1, Função Python (Tier 3), Tier 2 (opt_py) — AST rewrite, sem Cython, Tier 2 + kernel nativo (mix), Valor 3 — O `--auto-main` foi um erro conceitual, Parte 5 — Proposta: Vulcan Generalista V2, 5.1 — Modo de operação explícito

````markdown
# 🏛️ BLITZPLAN — Vulcan Generalista
**Protocolo:** ProDeNov §5.6 (discussão → decisão → implementação → teste)
**Contexto:** Dados de 497 funções (Vulcan + ORN) mostram que o Cython direto **não compensa em 98,9% do código**. Mas 60% das calls são refatoráveis. Precisamos decidir: **o Vulcan generalista deve (a) compilar tudo e aceitar ganho marginal, ou (b) filtrar agressivamente e aceitar que só 2% compensa?**
---
## Parte 1 — O Paradoxo do Vulcan Generalista
Você tocou no ponto crucial: **"o Vulcan existe porque transforma Python em metal. 90% são elegíveis mesmo que não gere ganho."**
**Isso é a essência do problema.** Vamos formalizar o paradoxo:
### ✅ Caso a favor de compilar tudo (opção A)
1. **Simplicidade de UX** — usuário roda `vulcan ignite` e tudo compila. Zero decisão.
2. **Fallback silencioso** — se não compensou, o Tier 2 (Python otimizado) ainda roda.
3. **Consistência** — não precisa ensinar o usuário a "pensar como Cython".
4. **Defesa contra regressão** — se você decide não compilar e depois muda o código, precisa redecidir.
### ❌ Caso contra compilar tudo (opção B)
1. **Tempo de build** — 90 min de compile ORN (500s) para gerar 0 ADAMANTIUM.
2. **Risco de bug** — 522 arquivos quebrados no incidente do `--auto-main` são evidência empírica.
3. **Ilusão de performance** — usuário vê "13 compilado(s)" e pensa "13× mais rápido". Falso.
4. **Debt técnico** — cada função compilada que não vale é superfície de manutenção.
5. **Time wasted** — 90 min de build vs 0 ganho mensurável é ROI negativo.
### 🎯 A pergunta central
**"Quem é o cliente do Vulcan?"**
- **Se é o doxoade-internal**: compilar tudo é OK (build noturno, sem pressa).
- **Se é o usuário do ORN**: compilar tudo é hostil (cada build de 90 min é dor).
- **Se é biblioteca terceira**: compilar tudo é irresponsável (bugs em produção).
**A resposta honesta:** são **três clientes diferentes**. O Vulcan precisa **3 modos de operação**, não 1.
---
## Parte 2 — Três Modos de Operação Propostos
### Modo 1 — `SAFE` (padrão para usuário final)
**Filosofia:** só compila o que comprovadamente ganha.
**Critério:**
```
hoist + safe + batch + native >= 5
AND
(hoist + safe + batch + native) / (blocked + 1) >= 2.0
AND
score_calibrado >= 15 (BRONZE+)
```
**Efeito no corpus atual:**
- **Vulcan:** 2 funções elegíveis (`_build_fetch_ranges`, `_kill_registry`)
- **ORN:** 3 funções elegíveis (`build_index`, `_handle`, `get_runtime_status`)
- **Build time:** cai de 90 min para ~30 s
- **Ganho real:** concentrado nos 5 alvos de ROI
**Quando usar:** produção, usuário final, CI/CD.
**Trade-off:** compila quase nada. Mas **o que compila, funciona**.
### Modo 2 — `BALANCED` (padrão do doxoade-internal)
**Filosofia:** compila o que tem **potencial** de ganho se refatorado.
**Critério:**
```
score_calibrado >= 15 (BRONZE+)
AND
blocked / total_calls < 0.5
```
**Efeito no corpus atual:**
- **Vulcan:** ~15 funções elegíveis
- **ORN:** ~40 funções elegíveis
- **Build time:** cai para ~5 min
- **Ganho real:** ~2× em funções que vão virar template depois
**Quando usar:** desenvolvimento do doxoade, testes internos, código que você controla.
**Trade-off:** algumas compilam sem ganho imediato, mas ficam prontas para futura otimização.
### Modo 3 — `AGGRESSIVE` (opt-in, debug/perf research)
**Filosofia:** compila tudo, para análise.
**Critério:** o atual (compila tudo).
**Quando usar:** você quer medir headroom, coletar dados, investigar regressão.
**Trade-off:** lento, gera ruído, mas dá visibilidade total.
---
## Parte 3 — O Padrão "Quase 90% Elegível" — Vale Repensar
**Sua frase:** *"quase 90% dos python são elegíveis mesmo que não gere ganho."*
Isso é **tecnicamente verdadeiro, mas estrategicamente enganoso**. Deixe-me mostrar por quê:
### O que "elegível" significa no código atual
`assess_file_for_vulcan` retorna `True` se:
- Não é `__init__.py` ou `__main__.py`
- Não tem ≥2 de `[ctypes, socket, subprocess, threading, multiprocessing, asyncio, llama_cpp]`
- AST tem < 10000 nodes
**Isso filtra 0 funções no corpus.** Todos os 497 passam.
**"Elegível" ≠ "compensativo".** A palavra "elegível" carrega a **expectativa** de ganho. Mas os dados dizem: ganho é ~0.
**Proposta de vocabulário:**
| Termo | Significado | Quando usar |
|-------|-------------|-------------|
| **elegível** | Pode ser compilado (não quebra) | Atual — precisa corrigir |
| **compilável** | Cython transpila sem erro | Melhor termo |
| **produtivo** | Compilar reduz tempo de execução | Termo novo, honesto |
| **compensativo** | ROI positivo (build time + manutenção vs ganho) | Termo novo, definitivo |
**Com essa taxonomia:** dos 497, **todos** são compiláveis, mas só **5 são produtivos e compensativos**.
**E daí?** Não é problema. **É natureza do Python.** A maioria do código Python é I/O e orquestração — isso é Cython-resistant.
O que **é** problema: vender "Vulcan transforma tudo em metal" quando transforma **5 funções em metal com ganho, e 492 em metal sem ganho**.
---
## Parte 4 — Onde Está o Valor Real do Vulcan Generalista
Vamos repensar a partir dos dados. **Onde o Vulcan (atual) está agregando valor real?**
### Valor 1 — O Tier 2 (`opt_py`) é o verdadeiro herói
Olhe o `opt_benchmark.py`: 14 funções, 0 ADAMANTIUM, 0 STEEL. **O `opt_bench` compara Python puro vs Python otimizado (Tier 2)**, não Tier 2 vs Cython.
Os resultados de `opt_bench` que vimos antes mostram **-7% a +40% no tamanho de código, -5% a +50% no tempo de execução**. **Isso é o `LibOptimizer` (Tier 2), não o Cython (Tier 1).**
**Insight crítico:** o Tier 2 (Python otimizado via AST rewrite) **é mais efetivo** que o Tier 1 (Cython) para a maioria do código Python idiomático.
**Tier 1 (Cython)** ganha em: loops numéricos, simd, memória.
**Tier 2 (opt_py)** ganha em: código Python típico (string ops, I/O, orquestração).
**O Vulcan generalista deveria priorizar Tier 2 para 95% do código e Tier 1 só para os 5% identificados pelo headroom.**
### Valor 2 — Os kernels nativos (`nexus_*`) são o verdadeiro Tier 1
Os 5 kernels do `nexus_kernels.c` (`nexus_asm_cmov`, `nexus_asm_vec_search`, etc.) **são o valor real do Cython no doxoade**. São usados via Cython direto, sem precisar compilar o corpo da função.
**Uma função pode ser Tier 2 (opt_py) E chamar kernels nativos.** Isso é o **melhor dos dois mundos**:
```python
# Função Python (Tier 3)
def search_many(haystacks, needle):
    for h in haystacks:
        if h.find(needle) >= 0:  # ← Python find (lento)
            yield h
# Tier 2 (opt_py) — AST rewrite, sem Cython
def search_many(haystacks, needle):
    _h_lower = needle.lower()      # ← cache de atributo
    for h in haystacks:
        if h.find(_h_lower) >= 0:  # ← ainda Python, mas marginalmente mais rápido
            yield h
# Tier 2 + kernel nativo (mix)
def search_many(haystacks, needle):
    _ptr_needle = needle.encode()   # ← bytes
    for h in haystacks:
        if nexus_asm_vec_search(h, len(h), _ptr_needle[0]) >= 0:
            yield h
```
**A revolução não é "compilar tudo em Cython". É "identificar onde colocar kernel nativo dentro do código Python otimizado".**
### Valor 3 — O `--auto-main` foi um erro conceitual
O incidente dos 522 arquivos quebrados revelou: **injetar bootstrap em todo arquivo Python não funciona em escala.**
O correto é:
1. **Detectar entry points reais** (não por heurística `@click` ou `if __name__`, mas por análise de grafo de imports).
2. **Injetar só nesses.**
3. **Nunca tocar em código terceiro.**
**Isso já está no roadmap** (skip list expandida). Mas o **conceito** por trás é mais profundo: **`--auto-main` foi otimização de UX ao custo de robustez**. Isso é anti-ProDeNov.
---
## Parte 5 — Proposta: Vulcan Generalista V2
Consolidando tudo:
### 5.1 — Modo de operação explícito
```bash
doxoade vulcan ignite <target> --mode safe       # padrão para usuário
doxoade vulcan ignite <target> --mode balanced   # padrão doxoade
doxoade vulcan ignite <target> --mode aggressive # opt-in, debug
```
**Cada modo tem seu próprio `assess_file_for_vulcan`:**
```python
def assess_file_for_vulcan(file_path, mode="safe"):
    # ... checks atuais ...
    if mode == "aggressive":
        return (True, "Elegível", [])
    # Coleta dados de headroom
    report = analyze_file(file_path)
    if not report.functions:
        return (False, "Sem funções", [])
    best = max(report.functions, key=lambda f: f.score)
    if mode == "safe":
        # Exige ROI claro
        calls = classify_calls_in_file(file_path)
        by_cat = Counter(e.category for e in calls)
        refactorable = sum(by_cat.get(c, 0) for c in
                          ("HOIST", "SAFE", "BATCH", "NATIVE"))
        blocked = by_cat.get("BLOCKED", 0)
        if best.score >= 15 and refactorable >= 5 and refactorable / max(blocked, 1) >= 2.0:
            return (True, f"SAFE: score={best.score}, ref={refactorable}", [])
        return (False, f"SAFE: score={best.score} insuficiente", [])
    if mode == "balanced":
        if best.score >= 15:
            return (True, f"BALANCED: score={best.score}", [])
        return (False, f"BALANCED: score={best.score} insuficiente", [])
```
### 5.2 — Dois tracks de otimização: Tier 2 + Tier 1
**Fluxo padrão `vulcan ignite --mode safe`:**
```
1. Analyze -> headroom
2. If headroom >= threshold:
     -> FORGE (Tier 1, Cython)
     -> opt_py (Tier 2, AST rewrite)
3. Else:
     -> opt_py only (Tier 2)
     -> Skip FORGE (economiza tempo)
4. Build report
```
**Isso reduz build time drasticamente.** No ORN, sai de 90 min para ~10 min.
### 5.3 — Kernel nativo como "primeira classe"
Ao invés do usuário escrever `nexus_asm_vec_search(buf, len, target)`, o **Vulcan deveria substituir chamadas Python idiomáticas por kernels automaticamente**:
```python
# ANTES (Python puro)
if needle in haystack: ...
# DEPOIS (Tier 2 + Kernel)
if nexus_asm_vec_search(haystack, len(haystack), needle[0]) >= 0: ...
```
**Isso é o "pattern hoist" real** — substituir função Python por kernel nativo equivalente.
**Candidatos:**
| Python idiom | Kernel nativo | Pattern detectado |
|--------------|---------------|-------------------|
| `needle in haystack` | `nexus_asm_vec_search` | SAFE + HOIST |
| `haystack.find(needle)` | `nexus_raw_search` | SAFE + HOIST |
| `int(x > y)` | `nexus_asm_cmov(1, x, y)` | INLINE |
| `bin(x).count('1')` | `nexus_asm_popcount` | SAFE |
**O `forge.py` já tem `_transform_funcdef` para reconhecer `_search_loop` e gerar `nexus_asm_vec_search`. O que falta é generalizar para `if needle in haystack`.**
### 5.4 — Skip rule compilação definitiva
Vou juntar as decisões:
**Regra final `assess_file_for_vulcan`:**
```
if mode == "aggressive":
    return True  # compila tudo
if mode == "safe":
    if score >= 15 AND refactorable >= 5 AND refactorable/blocked >= 2:
        return True
    return False
if mode == "balanced":
    if score >= 15:
        return True
    return False
```
**Com o corpus atual:**
- SAFE compila 5 funções
- BALANCED compila 17
- AGGRESSIVE compila 497 (atual)
### 5.5 — Tratamento especial para bibliotecas
Bibliotecas externas (`numpy`, `torch`, `llama_cpp`) nunca devem passar por Tier 1. **O `_NATIVE_HEAVY_LIBS` no `LibForge` já faz isso.** O `assess_file_for_vulcan` precisa **herdar esse filtro**:
```python
RISKY_LIBS = {'numpy', 'torch', 'tensorflow', 'llama_cpp', ...}
def assess_file_for_vulcan(file_path, mode="safe"):
    # Checa imports do AST
    tree = ast.parse(source)
    imported = {a.name for n in ast.walk(tree)
                if isinstance(n, ast.Import) for a in n.names}
    if imported & RISKY_LIBS:
        return (False, "Importa lib C-extension — jamais", [])
    ...
```
---
## Parte 6 — Comparação: Ação vs Inação
### Se implementar tudo (modo seguro + kernels):
| Aspecto | Antes | Depois |
|---------|-------|--------|
| Build time ORN | 90 min | 10 min |
| Funções compiladas | 497 | 5 |
| Ganho real | 0% | 30-40% (concentrado) |
| Risco de regressão | Alto | Baixo |
| Complexidade do código | Alta | Média |
| Confiança do usuário | Baixa ("por que 497?") | Alta ("5 funções, 30% faster") |
### Se **não** implementar:
| Aspecto | Realidade |
|---------|-----------|
| Build time ORN | 90 min para 0 ganho |
| Funções compiladas | 497 |
| Ganho real | 0% |
| Risco de regressão | Alto (5 bugs encontrados em 2 semanas) |
| Confiança do usuário | Baixa |
| Debt técnico | Crescente |
**ROI de implementar: 100× (build 90→10 min, ganho 0→30%).**
---
## Parte 7 — Recomendação Consolidada
Vulcan precisa de **3 decisões**:
### Decisão 1 — Modo de operação (default)
**Recomendação:** `safe` como default, `balanced` para doxoade-internal, `aggressive` opt-in.
**Impacto:** 90% dos usuários usam `safe`. Build time cai 90%.
### Decisão 2 — Track Tier 2 + Tier 1 sempre
**Recomendação:** sempre rodar `opt_py` (Tier 2), só rodar Tier 1 se `assess_file_for_vulcan` retorna `True`.
**Impacto:** todo arquivo ganha o ganho de Tier 2 (~-7% exec, -5% tamanho). Tier 1 é cirúrgico.
### Decisão 3 — Kernel substitution automática
**Recomendação:** Fase 3 do roadmap. Substituir `if x in y` por `nexus_asm_vec_search` no forge.
**Impacto:** +15-30% nas funções com HOIST dominante.
---
## Parte 8 — Tasklist (se aprovar)
### Fase 1 — Modos + Skip Rule (2-3 dias)
- [ ] Adicionar `--mode {safe,balanced,aggressive}` a `vulcan ignite`
- [ ] Reescrever `assess_file_for_vulcan` com os 3 modos
- [ ] Fazer `vulcan ignite` sempre rodar `opt_py` (Tier 2) em todo arquivo
- [ ] Só rodar `forge.py` se `assess_file_for_vulcan` retorna `True`
- [ ] Reduzir build time ORN de 90 min → ~10 min
### Fase 2 — Skip rule + Kernel substitution (1 semana)
- [ ] Detectar `needle in haystack` no forge → `nexus_asm_vec_search`
- [ ] Detectar `haystack.find(needle)` no forge → `nexus_raw_search`
- [ ] Detectar `bin(x).count('1')` no forge → `nexus_asm_popcount`
- [ ] **Não aplicar automaticamente** — só sugerir via `vulcan forge --template-kernel`
### Fase 3 — Tier 2 optimization (2 semanas)
- [ ] Expandir `LibOptimizer` para detectar padrões de kernel nativo
- [ ] Substituir no AST → Cython-friendly
- [ ] Reportar "ganho estimado" por função
- [ ] Benchmark Tier 2 vs Tier 3 vs mix
---
# 🔬 Detalhamento Completo — Fase 1: Modos + Skip Rule
Você está certo. A automatização da tomada de decisão **é exatamente o ponto**: humanos erram na escolha de "compilar ou não compilar". O sistema deve decidir **com base em evidência**, não em intuição do usuário.
Vou detalhar a Fase 1 em **7 subfases**, cada uma com:
- Objetivo
- Arquivos afetados
- Mudanças exatas
- Comportamento antes/depois
- Testes de validação
- Rollback (ProDeNov §4.1)
---
## 🎯 Objetivo da Fase 1 (uma frase)
> **"Fazer o Vulcan decidir automaticamente o que compilar, baseado em evidência de headroom, sem intervenção do usuário — mas mantendo a capacidade de override manual."**
---
## 📋 Subfase 1.1 — Introduzir o conceito de "mode" no sistema
### Objetivo
Adicionar o conceito de **modo de operação** sem ainda mudar comportamento. Só infraestrutura.
### Arquivos afetados
- `doxoade/commands/vulcan_cmd/vulcan_cmd_forge.py` (comando `ignite`)
- `doxoade/tools/vulcan/autopilot.py` (`scan_and_optimize`)
### Mudança exata
**Em `vulcan_cmd_forge.py::ignite`, adicionar a opção:**
```python
@click.option(
    "--mode", "-m",
    type=click.Choice(["safe", "balanced", "aggressive"]),
    default="safe",
    show_default=True,
    help=(
        "SAFE: compila apenas funções com ROI comprovado (padrão). "
        "BALANCED: compila se score de headroom >= 15. "
        "AGGRESSIVE: compila tudo (comportamento antigo)."
    ),
)
def ignite(ctx, path, soteria, force, jobs, no_pitstop, streaming, hybrid,
           scan_only, simd, simd_level, mode):
    ...
    # Propaga o mode para o autopilot
    autopilot.scan_and_optimize(
        candidates=candidates,
        force_recompile=force,
        max_workers=jobs,
        use_pitstop=not no_pitstop,
        streaming=streaming,
        use_soteria=soteria,
        mode=mode,  # ← NOVO
    )
```
**Em `autopilot.py::scan_and_optimize`, aceitar e propagar:**
```python
def scan_and_optimize(self, candidates=None, force_recompile=False, max_workers=None,
                      use_pitstop=True, streaming=True, use_soteria=False,
                      mode="safe"):  # ← NOVO parâmetro
    ...
    self._current_mode = mode  # armazena no estado
    ...
```
### Comportamento antes/depois
**Antes:**
```bash
doxoade vulcan ignite engine/  # compila tudo
```
**Depois:**
```bash
doxoade vulcan ignite engine/                      # compila só SAFE
doxoade vulcan ignite engine/ --mode aggressive    # compila tudo (compatível)
doxoade vulcan ignite engine/ --mode balanced      # compila médio
```
**Nada quebra.** Quem usar `--mode aggressive` tem comportamento **idêntico ao atual**. `--mode safe` é o novo default, mas pode ser desabilitado.
### Teste de validação
```bash
doxoade vulcan ignite --help | grep -A2 "mode"
# Esperado: mostra as 3 opções
```
### Rollback
Se `--mode safe` causar problema, o usuário adiciona `--mode aggressive` em todos os builds. **Zero mudança de código necessária.**
---
## 📋 Subfase 1.2 — Reescrever `assess_file_for_vulcan` com 3 estratégias
### Objetivo
Centralizar a decisão de elegibilidade em uma única função **que respeita o mode**.
### Arquivos afetados
- `doxoade/tools/vulcan/forge.py` (`assess_file_for_vulcan`)
### Mudança exata
**Substituir a função atual por:**
```python
def assess_file_for_vulcan(
    file_path: str,
    mode: str = "safe",
) -> tuple[bool, str, list[str]]:
    """
    Auditoria de elegibilidade para Vulcan Tier 1 (Cython).
    Modes:
      safe       — só compila se ROI comprovado (padrão)
      balanced   — compila se score >= 15, sem exigir ROI estrito
      aggressive — compila tudo (comportamento legado)
    Returns:
        (eligible: bool, reason: str, details: list[str])
    """
    p = Path(file_path)
    # === Checks estruturais (sempre aplicados) ===
    if p.name in _SKIP_FILENAMES:
        return (False, "Arquivo de entrada/namespace",
                [f"{p.name} é reservado para o interpretador."])
    try:
        source = p.read_text(encoding="utf-8", errors="ignore")
        tree = ast.parse(source)
    except Exception as e:
        return (False, "Falha de AST", [str(e)])
    node_count = sum(1 for _ in ast.walk(tree))
    # === Detecção de libs C-extension (jamais compilar) ===
    RISKY_LIBS = {
        "numpy", "torch", "tensorflow", "llama_cpp", "libzim",
        "safetensors", "tokenizers", "transformers", "faiss",
        "chromadb", "sentence_transformers",
    }
    imported_libs = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                mod = a.name.split(".")[0]
                if mod in RISKY_LIBS:
                    imported_libs.add(mod)
        elif isinstance(node, ast.ImportFrom) and node.module:
            mod = node.module.split(".")[0]
            if mod in RISKY_LIBS:
                imported_libs.add(mod)
    if imported_libs:
        return (False, "Importa C-extension",
                [f"Vetores de risco: {', '.join(sorted(imported_libs))}",
                 "Cython causaria conflito de ABI com a lib nativa."])
    # === Detecção de APIs sensíveis (threading, socket, etc) ===
    _RISKY_APIS = frozenset({
        "ctypes", "socket", "subprocess", "threading",
        "multiprocessing", "asyncio",
    })
    risky_apis = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                mod = a.name.split(".")[0]
                if mod in _RISKY_APIS:
                    risky_apis.append(mod)
        elif isinstance(node, ast.ImportFrom) and node.module:
            mod = node.module.split(".")[0]
            if mod in _RISKY_APIS:
                risky_apis.append(mod)
    risky_apis = sorted(set(risky_apis))
    # Veto estrutural: APIs sensíveis + arquivo grande = perigo
    if len(risky_apis) >= 2 and node_count > 3000:
        return (False, "ALTO RISCO ESTRUTURAL", [
            f"Densidade: {node_count} nodes",
            f"Vetores: {', '.join(risky_apis)}",
            "Risco de deadlock nativo em arquivos grandes.",
        ])
    if node_count > 10000:
        return (False, "COMPLEXIDADE EXTREMA",
                [f"{node_count} nodes (máx 10000)"])
    # === Modo aggressive: compila tudo após checks estruturais ===
    if mode == "aggressive":
        return (True, "AGGRESSIVE: elegível", [])
    # === Modos safe/balanced: exigem análise de headroom ===
    from doxoade.tools.vulcan.purity_analyzer import (
        analyze_file, classify_calls_in_file, CallCategory,
    )
    report = analyze_file(str(p))
    if not report.functions:
        return (False, f"{mode.upper()}: sem funções", [])
    # Score máximo entre as funções do arquivo
    best_score = max(f.score for f in report.functions)
    # === Modo balanced: só exige score mínimo ===
    if mode == "balanced":
        if best_score >= 15:
            return (True, f"BALANCED: score={best_score}", [])
        return (False, f"BALANCED: score={best_score} < 15",
                [f"Melhor função tem score {best_score}, abaixo do threshold."])
    # === Modo safe: exige score + ROI de calls ===
    if mode == "safe":
        if best_score < 15:
            return (False, f"SAFE: score={best_score} < 15", [])
        # Análise de calls refatoráveis
        calls = classify_calls_in_file(str(p))
        if not calls:
            return (False, "SAFE: sem calls em loop", [])
        from collections import Counter
        by_cat = Counter(c.category for c in calls)
        refactorable = (
            by_cat.get(CallCategory.HOIST, 0) +
            by_cat.get(CallCategory.SAFE, 0) +
            by_cat.get(CallCategory.BATCH, 0) +
            by_cat.get(CallCategory.NATIVE, 0)
        )
        blocked = by_cat.get(CallCategory.BLOCKED, 0)
        # Regra SAFE: pelo menos 5 calls refatoráveis E razão >= 2
        if refactorable < 5:
            return (False, f"SAFE: {refactorable} calls refatoráveis < 5", [])
        ratio = refactorable / max(blocked, 1)
        if ratio < 2.0:
            return (False,
                    f"SAFE: ref/blocked = {ratio:.1f} < 2.0",
                    [f"{refactorable} refatoráveis, {blocked} bloqueadas"])
        return (True,
                f"SAFE: score={best_score}, ref={refactorable}, ratio={ratio:.1f}",
                [])
    # Fallback (não deveria acontecer)
    return (False, f"Modo desconhecido: {mode}", [])
```
### Comportamento antes/depois
| Arquivo | Antes (default implícito) | Depois SAFE | Depois BALANCED | Depois AGGRESSIVE |
|---------|---------------------------|-------------|-----------------|-------------------|
| `check_engine.py` | ✅ compila | ❌ skip (score 0) | ❌ skip | ✅ compila |
| `refactor_exec.py` | ✅ compila | ✅ compila (score 51, ref=10) | ✅ compila | ✅ compila |
| `autopilot.py` | ✅ compila | ✅ compila (ref=9 `_kill_registry`) | ✅ compila | ✅ compila |
| `opt_benchmark.py` | ✅ compila | ❌ skip (score 0) | ❌ skip | ✅ compila |
**Efeito no Vulcan corpus:** de 64 arquivos compilados para **~3** no modo SAFE, **~15** no BALANCED, **64** no AGGRESSIVE.
### Teste de validação
```bash
# Testar os 3 modos em arquivo conhecido
python -c "
from doxoade.tools.vulcan.forge import assess_file_for_vulcan
for mode in ['safe', 'balanced', 'aggressive']:
    ok, reason, details = assess_file_for_vulcan(
        'doxoade/tools/vulcan/refactor_exec.py', mode=mode
    )
    print(f'{mode:12}: {ok} | {reason}')
"
```
**Esperado:**
```
safe        : True | SAFE: score=51, ref=10, ratio=5.0
balanced    : True | BALANCED: score=51
aggressive  : True | AGGRESSIVE: elegível
```
### Rollback
Reverter função para versão anterior. Modo `aggressive` mantém comportamento original.
---
## 📋 Subfase 1.3 — Sempre rodar Tier 2, condicionalmente Tier 1
### Objetivo
Separar os dois tracks de otimização:
- **Tier 2 (opt_py)** — sempre, para todos os arquivos
- **Tier 1 (Cython)** — só se `assess_file_for_vulcan` retornar `True`
### Arquivos afetados
- `doxoade/tools/vulcan/pitstop.py::run` (ou `run_streaming`)
- `doxoade/tools/vulcan/pitstop.py::_filter_stale`
### Mudança exata
**Em `pitstop.py::run`, antes da filtragem de stale, adicionar:**
```python
def run(self, candidates, force_recompile=False, max_workers=None,
        streaming=False, use_soteria=False, on_result=None, mode="safe"):
    ensure_dirs(str(self.root))
    # === TIER 2: sempre rodar opt_py ===
    # Todo arquivo Python ganha otimização de AST, independente do mode
    if not force_recompile:
        click.echo(f"   {Fore.CYAN}▶ Tier 2 (opt_py): processando {len(candidates)} arquivo(s)...{Fore.RESET}")
    from doxoade.tools.vulcan.opt_cache import generate_opt_py
    from pathlib import Path
    tier2_count = 0
    for c in candidates:
        try:
            result = generate_opt_py(self.root, Path(c['file']))
            if result:
                tier2_count += 1
        except Exception as e:
            if on_result:
                on_result(c['file'], False, f"Tier 2: {e}")
    click.echo(f"   {Fore.GREEN}✔ Tier 2: {tier2_count}/{len(candidates)} arquivos otimizados{Fore.RESET}")
    # === TIER 1: só os aprovados pelo assess_file_for_vulcan ===
    from doxoade.tools.vulcan.forge import assess_file_for_vulcan
    tier1_candidates = []
    skipped = []
    for c in candidates:
        eligible, reason, _ = assess_file_for_vulcan(c['file'], mode=mode)
        if eligible:
            tier1_candidates.append(c)
        else:
            skipped.append((c['file'], reason))
    if skipped:
        click.echo(f"   {Fore.YELLOW}↷ Tier 1: {len(skipped)} arquivo(s) skipados pelo modo {mode}{Fore.RESET}")
        for path, reason in skipped[:3]:
            click.echo(f"     {Style.DIM}• {Path(path).name}: {reason}{Style.RESET_ALL}")
        if len(skipped) > 3:
            click.echo(f"     {Style.DIM}... e mais {len(skipped) - 3}{Style.RESET_ALL}")
    # Se nenhum candidato passou no Tier 1, retorna cedo
    if not tier1_candidates:
        click.echo(f"   {Fore.CYAN}✔ Modo {mode}: nada a compilar em Tier 1{Fore.RESET}")
        return {
            "total": len(candidates),
            "tier2_optimized": tier2_count,
            "tier1_attempted": 0,
            "tier1_success": 0,
            "skipped": len(skipped),
        }
    # Segue com o fluxo normal de Tier 1 usando tier1_candidates
    ...
```
### Comportamento antes/depois
**Antes (build ORN):**
```
[FORGE] 56 arquivos... 90 min
0 compilados  ✘ 56 falhas
```
**Depois (mode=safe):**
```
▶ Tier 2 (opt_py): processando 56 arquivo(s)...
✔ Tier 2: 56/56 arquivos otimizados  (~2 min)
↷ Tier 1: 51 arquivo(s) skipados pelo modo safe
  • check_engine.py: SAFE: score=0 < 15
  • opt_benchmark.py: SAFE: score=0 < 15
  • ...
✔ Tier 1: 5 arquivo(s) compilados (~5 min)
Total: ~7 min
```
**Ganho:**
- Build time: 90 min → 7 min
- Tier 2 sempre presente (todos ganham ~-7% exec, -5% size)
- Tier 1 só onde compensa
- Erros de Cython reduzidos de 56 para ~5
### Teste de validação
```bash
# Amaranth
doxoade vulcan purge
doxoade vulcan ignite doxoade/commands/check_systems/ --mode safe
# Esperado: Tier 2 em 13/13, Tier 1 em ~1-2
# ORN
doxoade vulcan purge
doxoade vulcan ignite engine/ --mode safe
# Esperado: Tier 2 em 55/55, Tier 1 em ~3
# Build time < 15 min (vs 90 min antes)
```
### Rollback
Adicionar `--mode aggressive` faz o comportamento voltar ao original. Ou reverter o patch de `pitstop.py::run`.
---
## 📋 Subfase 1.4 — Reportar "verdade" no final do build
### Objetivo
Mostrar ao usuário **o que realmente foi feito**, separando Tier 1 de Tier 2.
### Arquivos afetados
- `doxoade/tools/vulcan/pitstop.py` (final de `run`)
- `doxoade/commands/vulcan_cmd/vulcan_cmd_forge.py` (mensagem final)
### Mudança exata
**No final de `pitstop.py::run`, adicionar relatório:**
```python
    # === Relatório final honesto ===
    click.echo(f"\n{Fore.CYAN}{'─' * 60}{Fore.RESET}")
    click.echo(f"  {Fore.CYAN}{Style.BRIGHT}RELATÓRIO DE BUILD — Modo {mode.upper()}{Style.RESET_ALL}")
    click.echo(f"  {'─' * 60}")
    click.echo(f"  Arquivos analisados : {len(candidates)}")
    click.echo(f"  {Fore.GREEN}✔ Tier 2 (opt_py): {tier2_count} arquivos otimizados{Fore.RESET}")
    click.echo(f"  {Fore.GREEN}✔ Tier 1 (Cython) : {stats['success']} compilado(s){Fore.RESET}")
    click.echo(f"  {Fore.YELLOW}↷ Skipados         : {len(skipped)}{Fore.RESET}")
    click.echo(f"  {Fore.RED}✘ Falhas           : {stats['failed']}{Fore.RESET}")
    click.echo(f"  Tempo total        : {stats['total_time']:.1f}s")
    click.echo(f"  {'─' * 60}")
    # Recomendação contextual
    if mode == "safe" and stats['success'] == 0:
        click.echo(f"\n  {Fore.CYAN}ℹ Nenhuma função passou no critério SAFE.{Fore.RESET}")
        click.echo(f"  {Fore.CYAN}Isso é esperado se o código é I/O-bound.{Fore.RESET}")
        click.echo(f"  {Fore.CYAN}Tier 2 já está ativo (ganho marginal mas real).{Fore.RESET}")
    elif mode == "safe" and stats['success'] < 3:
        click.echo(f"\n  {Fore.CYAN}ℹ Modo SAFE é conservador (só compila ROI comprovado).{Fore.RESET}")
        click.echo(f"  {Fore.CYAN}Para explorar, tente: --mode balanced{Fore.RESET}")
    elif mode == "aggressive":
        click.echo(f"\n  {Fore.YELLOW}⚠ Modo AGGRESSIVE: compila tudo, sem garantia de ganho.{Fore.RESET}")
        click.echo(f"  {Fore.YELLOW}Use --mode safe para builds de produção.{Fore.RESET}")
    return stats
```
### Comportamento antes/depois
**Antes (confuso):**
```
✔ 13 compilado(s)  ✘ 0 falha(s)  ↷ 0 cache(s)
```
(O usuário pensa: "13× faster")
**Depois (honesto):**
```
RELATÓRIO DE BUILD — Modo SAFE
─────────────────────────────────────
Arquivos analisados : 13
✔ Tier 2 (opt_py): 13 arquivos otimizados
✔ Tier 1 (Cython) : 2 compilado(s)
↷ Skipados         : 11
✘ Falhas           : 0
Tempo total        : 8.3s
─────────────────────────────────────
ℹ Modo SAFE é conservador (só compila ROI comprovado).
Para explorar, tente: --mode balanced
```
**Efeito:** o usuário entende **exatamente** o que aconteceu.
### Teste de validação
Rodar em cada modo e verificar que o relatório reflete a realidade.
### Rollback
Reverter o bloco de relatório. Fluxo normal continua.
---
## 📋 Subfase 1.5 — Cuidado com meta-finder
### Objetivo
Garantir que o **meta-finder** (que redireciona imports para `.pyd`) saiba que só alguns módulos têm `.pyd` disponível.
### Arquivos afetados
- `doxoade/tools/vulcan/meta_finder.py::find_spec`
### Mudança exata
**O `find_spec` já faz `if not bin_path: return None`**, então funciona automaticamente. **MAS** há um caso de borda:
**Se um módulo foi compilado em modo `aggressive` em uma sessão anterior, e agora o usuário roda `safe`, o `.pyd` antigo ainda existe em `bin/` e o finder o carrega — mesmo que o modo atual seja `safe`.**
**Isso é OK.** O `.pyd` é válido. Só não foi recompilado nesta sessão. O comportamento correto.
**Mas precisa de logging claro:**
```python
def find_spec(self, fullname, path, target=None):
    ...
    if bin_path and self._is_binary_valid(bin_path, py_path):
        from doxoade.tools.vulcan.vulcan_safe_loader import SafeExtensionLoader
        loader = SafeExtensionLoader(fullname, str(bin_path), str(py_path))
        spec = importlib.util.spec_from_file_location(
            fullname, str(bin_path), loader=loader)
        if self._debug_enabled():
            self._dlog(f"[VULCAN HIT] {fullname} → {bin_path.name} (.pyd)")
        return spec
    return None
```
**Nada precisa mudar aqui** — o `_dlog` já existe. Só validar que o `.pyd` de `aggressive` não atrapalha `safe`. **Não atrapalha** — o `bin_path` é válido, então usa.
### Teste de validação
```bash
# 1. Compilar em aggressive
doxoade vulcan purge
doxoade vulcan ignite doxoade/tools/vulcan/ --mode aggressive -f
ls .doxoade/vulcan/bin/ | wc -l  # ~50 arquivos
# 2. Rodar em safe
doxoade vulcan ignite doxoade/tools/vulcan/ --mode safe -f
ls .doxoade/vulcan/bin/ | wc -l  # ainda ~50 (não apaga, correto)
# 3. Verificar que imports continuam funcionando
python -c "import doxoade.tools.vulcan.autopilot; print('OK')"
# Esperado: OK (usa .pyd do aggressive, que é válido)
```
### Rollback
Não aplicável — esta subfase é de **validação**, não de mudança.
---
## 📋 Subfase 1.6 — Cache do `assess_file_for_vulcan`
### Objetivo
Evitar que `assess_file_for_vulcan` re-analise o mesmo arquivo múltiplas vezes (chamado em `_filter_candidates` do `autopilot.py` **e** em `pitstop.py::run`).
### Arquivos afetados
- `doxoade/tools/vulcan/forge.py` (`assess_file_for_vulcan`)
### Mudança exata
**Adicionar cache em memória no topo do módulo:**
```python
# Cache: {(file_path, mode): (eligible, reason, details)}
_ASSESS_CACHE: dict[tuple[str, str], tuple[bool, str, list[str]]] = {}
_ASSESS_CACHE_MAX = 1000
def assess_file_for_vulcan(
    file_path: str,
    mode: str = "safe",
) -> tuple[bool, str, list[str]]:
    """... (docstring mantido) ..."""
    key = (str(Path(file_path).resolve()), mode)
    # Cache hit
    if key in _ASSESS_CACHE:
        return _ASSESS_CACHE[key]
    result = _assess_impl(file_path, mode)
    # Cache store (com LRU simples)
    if len(_ASSESS_CACHE) >= _ASSESS_CACHE_MAX:
        # Remove mais antigo
        _ASSESS_CACHE.pop(next(iter(_ASSESS_CACHE)))
    _ASSESS_CACHE[key] = result
    return result
def _assess_impl(file_path: str, mode: str) -> tuple[bool, str, list[str]]:
    """Implementação real, sem cache."""
    # ... todo o corpo que estava em assess_file_for_vulcan ...
    pass
def clear_assess_cache():
    """Limpa o cache (chamado no início de cada ignite)."""
    _ASSESS_CACHE.clear()
```
**Em `pitstop.py::run`, no início:**
```python
def run(self, candidates, force_recompile=False, ..., mode="safe"):
    from doxoade.tools.vulcan.forge import clear_assess_cache
    clear_assess_cache()  # invalida cache entre builds
    ...
```
### Comportamento antes/depois
**Antes:** cada arquivo analisado 2-3× por build (chamado em `autopilot._filter_candidates`, depois em `pitstop.run`).
**Depois:** 1× por build (cache hit).
**Ganho:** ~30-40% no tempo de `assess_file_for_vulcan` aggregate. Em ORN, ~5s economizados.
### Teste de validação
```bash
# Medir tempo sem cache vs com cache
python -c "
import time
from doxoade.tools.vulcan.forge import assess_file_for_vulcan, clear_assess_cache
files = ['doxoade/tools/vulcan/autopilot.py'] * 5
clear_assess_cache()
t0 = time.perf_counter()
for f in files:
    assess_file_for_vulcan(f, mode='safe')
print(f'Com cache: {(time.perf_counter()-t0)*1000:.1f}ms')
"
```
**Esperado:** ~10ms (só analisa 1×).
### Rollback
Desabilitar o cache removendo a chamada de `_ASSESS_CACHE.get`. Não quebra nada.
---
## 📋 Subfase 1.7 — Dashboard de escolha (transparência)
### Objetivo
Antes de rodar, mostrar **quantos arquivos** serão compilados em Tier 1 e **por quê**. Isso é transparência.
### Arquivos afetados
- `doxoade/commands/vulcan_cmd/vulcan_cmd_forge.py::ignite`
### Mudança exata
**Em `ignite`, logo após montar `candidates`, adicionar:**
```python
    # === Dry-run de elegibilidade (transparência) ===
    if candidates and not scan_only:
        from doxoade.tools.vulcan.forge import assess_file_for_vulcan
        eligible_count = 0
        skipped_count = 0
        reasons = {}
        for c in candidates:
            ok, reason, _ = assess_file_for_vulcan(c['file'], mode=mode)
            if ok:
                eligible_count += 1
            else:
                skipped_count += 1
                reasons[reason] = reasons.get(reason, 0) + 1
        click.echo(f"\n{Fore.CYAN}   ▶ Análise de elegibilidade (mode={mode}):{Style.RESET_ALL}")
        click.echo(f"     Tier 1 elegíveis : {Fore.GREEN}{eligible_count}{Style.RESET_ALL}")
        click.echo(f"     Skipados         : {Fore.YELLOW}{skipped_count}{Style.RESET_ALL}")
        if reasons and skipped_count > 0:
            click.echo(f"     {Style.DIM}Top motivos de skip:{Style.RESET_ALL}")
            for reason, count in sorted(reasons.items(),
                                         key=lambda x: -x[1])[:3]:
                click.echo(f"       {Style.DIM}• {reason}: {count}{Style.RESET_ALL}")
        if eligible_count == 0:
            click.echo(f"\n{Fore.YELLOW}   ⚠ Modo {mode} não encontrou nenhum arquivo elegível.{Style.RESET_ALL}")
            click.echo(f"   {Fore.CYAN}   Tente --mode balanced para explorar, ou --mode aggressive para debug.{Style.RESET_ALL}")
            if not click.confirm("Continuar mesmo assim?", default=False):
                return
```
### Comportamento antes/depois
**Antes:**
```
🔥 [VULCAN-IGNITION] ...
   > Modo  : MANUAL (diretório: engine)
   > Engine: PITSTOP
   [FORGE] 55 arquivos... (90 min)
```
**Depois:**
```
🔥 [VULCAN-IGNITION] ...
   > Modo  : MANUAL (diretório: engine)
   > Engine: PITSTOP
   > Mode  : SAFE
   ▶ Análise de elegibilidade (mode=safe):
     Tier 1 elegíveis : 3
     Skipados         : 52
     Top motivos de skip:
       • SAFE: score=0 < 15: 42
       • SAFE: sem calls em loop: 7
       • Importa C-extension: 3
   [FORGE] 3 arquivos... (~5 min)
```
**Efeito:** o usuário sabe **antes** que esperar.
### Teste de validação
```bash
doxoade vulcan ignite doxoade/tools/vulcan/ --mode safe
# Esperado: mostra "Tier 1 elegíveis: N" antes de compilar
```
### Rollback
Remover o bloco de dry-run. `ignite` funciona como antes.
---
## 🎯 Sumário Executivo da Fase 1
| Subfase | Mudança | Arquivo | Impacto |
|---------|---------|---------|---------|
| **1.1** | Opção `--mode` | `vulcan_cmd_forge.py` + `autopilot.py` | Infra |
| **1.2** | `assess_file_for_vulcan` com 3 modos | `forge.py` | **Core** |
| **1.3** | Tier 2 sempre, Tier 1 condicional | `pitstop.py` | **Maior ganho** |
| **1.4** | Relatório honesto | `pitstop.py` | UX |
| **1.5** | Validação meta-finder | (só testes) | Confiança |
| **1.6** | Cache do `assess_file_for_vulcan` | `forge.py` | Perf |
| **1.7** | Dry-run transparency | `vulcan_cmd_forge.py` | UX |
**Esforço total:** 2-3 dias de dev.
**Ganho esperado:**
| Métrica | Antes | Depois (SAFE) |
|---------|-------|---------------|
| Build ORN | 90 min | ~8 min |
| Compilados ORN | 56 | 3 |
| Falhas ORN | 56 | ~0 |
| Tier 2 cobertura | 100% | 100% |
| Confusão do usuário | Alta | Baixa |
**Risco:** **Baixo.** Cada subfase tem rollback isolado.
**Rollback global:** `--mode aggressive` restaura comportamento original em 1 segundo.
---
## 🛡️ ProDeNov §1.2.1 — Plano A / B / C
**Plano A (default):** implementar as 7 subfases em sequência. Testar em Amaranth, Bluebaby, ORN.
**Plano B:** se `assess_file_for_vulcan` SAFE filtrar **demais** (0 compilados em Amaranth, por exemplo), aumentar thresholds ou tornar `balanced` o default. **Critério:** se Amaranth ficar < 2 compilados, ajustar.
**Plano C (nuclear):** se tudo falhar, `--mode aggressive` é sempre o fallback. Usuário não fica bloqueado.
---
## 📋 Ordem de Implementação Recomendada
Não é 1.1 → 1.2 → 1.3 → 1.4 → 1.5 → 1.6 → 1.7. **A ordem correta para reduzir risco é:**
1. **1.1** (infra — `--mode` sem efeito) → testa → commit
2. **1.6** (cache do assess — otimização passiva) → testa → commit
3. **1.2** (3 modos em `assess`) → testa em Amaranth → commit
4. **1.7** (dry-run) → testa → commit
5. **1.3** (Tier 2 + Tier 1 condicional) → **maior mudança** → testa em Amaranth, Bluebaby, ORN → commit
6. **1.4** (relatório final) → testa → commit
7. **1.5** (validação finder) → só teste, sem commit
**Por que essa ordem:** cada subfase isolada pode ser testada sem quebrar o build. **Se 1.3 falhar, os 4 primeiros commits continuam válidos.** Você pode reverter **apenas** o commit de 1.3.
---
````

### ⚡ [Anúbis] `doxoade/tools/vulcan/bridge.py`
- **Complexity:** 26 | **Status:** stable
- **Functions:** __init__, get_optimized_module, is_binary_stale, get_optimized_module_by_name, apply_turbo, apply_turbo_recursive, _filter_safe_targets, _needs_compilation, _load_native_binary

```python
import sys
import os
import importlib.util
import hashlib
from typing import List, Dict, Any
from pathlib import Path
from colorama import Fore
from doxoade.tools.filesystem import _find_project_root
class VulcanBridge:
    def __init__(self, project_root):
        self.root = Path(project_root)
        self.bin_dir = self.root / '.doxoade' / 'vulcan' / 'bin'
    def get_optimized_module(self, script_path: str):
        if not script_path:
            return None
        abs_path = Path(script_path).resolve()
        path_hash = hashlib.sha256(str(abs_path).encode()).hexdigest()[:6]
        v_name = f'v_{abs_path.stem}_{path_hash}'
        ext = '.pyd' if os.name == 'nt' else '.so'
        bin_path = self.bin_dir / f'{v_name}{ext}'
        if not bin_path.exists():
            return None
        try:
            old_path = sys.path.copy()
            target_dir = str(abs_path.parent)
            if target_dir not in sys.path:
                sys.path.insert(0, target_dir)
            spec = importlib.util.spec_from_file_location(v_name, str(bin_path))
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                sys.modules[v_name] = mod
                spec.loader.exec_module(mod)
                return mod
        except Exception:
            return None
        finally:
            sys.path = old_path
        return None
    def is_binary_stale(self, script_path: str) -> bool:
        abs_path = Path(script_path).resolve()
        path_hash = hashlib.sha256(str(abs_path).encode()).hexdigest()[:6]
        v_path = self.bin_dir / f"v_{abs_path.stem}_{path_hash}{('.pyd' if os.name == 'nt' else '.so')}"
        if not v_path.exists():
            return True
        return os.path.getmtime(script_path) > os.path.getmtime(v_path)
    def get_optimized_module_by_name(self, mod_name: str):
        import importlib.util
        import sys
        pattern = f'v_{mod_name}'
        ext = '.pyd' if os.name == 'nt' else '.so'
        candidates = list(self.bin_dir.glob(f'{pattern}*{ext}'))
        if not candidates:
            return None
        try:
            target_path = sorted(candidates, key=lambda x: x.stat().st_mtime, reverse=True)[0]
            internal_name = f'vulcan_metal.{mod_name}'
            spec = importlib.util.spec_from_file_location(internal_name, str(target_path))
            if spec and spec.loader:
                v_mod = importlib.util.module_from_spec(spec)
                sys.modules[internal_name] = v_mod
                spec.loader.exec_module(v_mod)
                return v_mod
        except Exception:
            return None
        return None
    def apply_turbo(self, mod_name: str, target_globals: dict):
        v_mod = self.get_optimized_module_by_name(mod_name)
        if v_mod:
            injected = []
            for attr in dir(v_mod):
                if attr.endswith('_vulcan_optimized'):
                    orig = attr.replace('_vulcan_optimized', '')
                    if orig in target_globals:
                        target_globals[orig] = getattr(v_mod, attr)
                        injected.append(orig)
            if injected:
                msg = f"\x1b[94m [VULCAN:ACTIVE] {mod_name} ({', '.join(injected)}) -> NATIVE\n\x1b[0m"
                sys.stdout.write(msg)
            return True
        else:
            return False
        try:
            success_count = 0
            for attr in dir(v_mod):
                if attr.endswith('_vulcan_optimized'):
                    orig_func_name = attr.replace('_vulcan_optimized', '')
                    if orig_func_name in target_globals:
                        target_globals[orig_func_name] = getattr(v_mod, attr)
                        success_count += 1
            if success_count > 0:
                print(f"{Fore.YELLOW}🔥 [VULCAN] Turbo ativado em '{mod_name}' ({success_count} funções nativas).")
                return True
        except Exception as e:
            print(f'{Fore.RED}✘ [VULCAN-FAIL] Erro na injeção: {e}')
            import sys as dox_exc_sys
            _, exc_obj, exc_tb = dox_exc_sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_number = exc_tb.tb_lineno
            print(f'\x1b[0m \x1b[1m Filename: {fname}   ■ Line: {line_number} \x1b[31m ■ Exception type: {e} ■ Exception value: {exc_obj} \x1b[0m')
            return False
    def apply_turbo_recursive(self, package_path: str):
        for root, _, files in os.walk(package_path):
            for f in files:
                if f.endswith('.py') and (not f.startswith('__')):
                    mod_name = f[:-3]
                    self.apply_turbo(mod_name, {})
    def _filter_safe_targets(self, hits_map) -> List[Dict[str, Any]]:
        candidates = []
        processed = set()
        bin_dir = self.root / '.doxoade' / 'vulcan' / 'bin'
        for file_path, hits in sorted(hits_map.items(), key=lambda x: x[1], reverse=True):
            if hits < self.MIN_HITS:
                continue
            if 'tools/vulcan' in file_path.replace('\\', '/'):
                continue
            if self._needs_compilation(file_path, bin_dir):
                candidates.append({'file': file_path, 'hits': hits})
                processed.add(file_path)
        return candidates
    def _needs_compilation(self, py_path, bin_dir):
        if not os.path.exists(py_path):
            return False
        stem = os.path.splitext(os.path.basename(py_path))[0]
        ext = '.pyd' if os.name == 'nt' else '.so'
        existing_bins = list(bin_dir.glob(f'v_{stem}*{ext}'))
        if not existing_bins:
            return True
        last_forge = max((os.path.getmtime(b) for b in existing_bins))
        return os.path.getmtime(py_path) > last_forge
    def _load_native_binary(self, mod_name):
        ext = '.pyd' if os.name == 'nt' else '.so'
        bin_path = self.bin_dir / f'v_{mod_name}{ext}'
        if not bin_path.exists():
            return None
        try:
            spec = importlib.util.spec_from_file_location(f'vulcan.{mod_name}', str(bin_path))
            v_mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(v_mod)
            return v_mod
        except Exception:
            return None
vulcan_bridge = VulcanBridge(_find_project_root(os.getcwd()))
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/buildcraft/dedalo_engine.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** __init__, _setup_env, forge

```python
# -*- coding: utf-8 -*-
import subprocess, time
from pathlib import Path
from ..diagnostic.soteria.scribe import SoteriaScribe
class DedaloEngine:
    def __init__(self, project_root):
        self.root = Path(project_root).resolve()
        self.scribe = SoteriaScribe()
        self.foundry = self.root / "build" / "foundry"
        self.bin_out = self.root / "build" / "bin"
        self.soteria_dir = Path(__file__).resolve().parents[1] / "diagnostic" / "soteria"
        self.soteria_inc = self.soteria_dir / "include"
        self.soteria_src = self.soteria_dir / "src"
    def _setup_env(self):
        self.foundry.mkdir(parents=True, exist_ok=True)
        self.bin_out.mkdir(parents=True, exist_ok=True)
    def forge(self, target_c_file, use_soteria=True):
        self._setup_env()
        t_start = time.perf_counter()
        target_path = Path(target_c_file).resolve()
        if not target_path.exists():
            target_path = (self.root / target_c_file).resolve()
        if not target_path.exists():
            print(f"   🚨 [DÉDALO] Arquivo fonte não localizado: {target_c_file}")
            return False, None
        name = target_path.stem
        shadow_c = self.foundry / f"{name}_vacinado.c"
        print(f"   💉 [DÉDALO] Injetando rastro em: {name}...")
        with open(target_path, 'r', encoding='utf-8', errors='ignore') as f:
            vacinado = self.scribe.instrument_code(f.read(), target_path.name)
        with open(shadow_c, 'w', encoding='utf-8') as f:
            f.write(vacinado)
        sources = [str(shadow_c)]
        if use_soteria:
            sources.extend([str(m) for m in self.soteria_src.glob("*.c")])
        output_exe = self.bin_out / f"{name}.exe"
        cmd = [
            "gcc", "-O0", "-g3",
            f'-I"{str(self.soteria_inc)}"',
            f'-I"{str(target_path.parent)}"'
        ] + [f'"{s}"' for s in sources] + [
            "-ldbghelp", "-lpsapi",
            "-o", f'"{str(output_exe)}"'
        ]
        try:
            full_cmd = " ".join(cmd).replace("\\", "/")
            res = subprocess.run(full_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', shell=True)
            if res.returncode == 0:
                elapsed = time.perf_counter() - t_start
                print(f"   ✅ [DÉDALO] Forja concluída: {output_exe.name} ({elapsed:.2f}s)")
                return True, str(output_exe)
            else:
                print(f"   ❌ [DÉDALO] Erro de Metalurgia:\n{res.stderr}")
                return False, None
        except Exception as e:
            print(f"   🚨 [DÉDALO] Erro crítico na orquestração: {e}")
            return False, None
```

### ⚡ [Hades] `doxoade/tools/vulcan/compiler.py`
- **Complexity:** 53 | **Status:** stable
- **Functions:** _resolve_tool, __init__, _prepare_pitstop_env, _format_verbose_build_error, _run_command_streaming, transpile_batch, _ensure_pch, _get_doxo_python, compile, _promote_to_staging, save_telemetry_report, _promote_binary, compile_batch, _prepare_native_objects, _prepare_static_lib, _run_gcc_direct, _tail, _drain
- **⚠️ Technical Debt:** 0 tags, 3 ProDeNov violations

```python
import os
import sys
import time
import concurrent.futures
from pathlib import Path
from .diagnostic.soteria.scribe import SoteriaScribe
from .buildcraft.dedalo_engine import DedaloEngine
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.soteria_systems.soteria_engine import SoteriaForensic
COMPILATION_TELEMETRY = []
def _resolve_tool(name: str) -> str:
    from pathlib import Path
    from doxoade.tools.janus_systems import Janus
    import shutil
    try:
        Janus.ensure_active()
        info = Janus.get_info()
        if info:
            compiler_bin = Path(info.compiler_path).parent
            candidate = compiler_bin / name
            for ext in ("", ".exe"):
                full = Path(f"{candidate}{ext}")
                if full.exists():
                    return str(full)
            if name.lower() in ("g++", "g++.exe") and info.gpp_path:
                if Path(info.gpp_path).exists():
                    return info.gpp_path
    except Exception:
        pass
    found = shutil.which(name)
    if found:
        return found
    raise RuntimeError(
        f"[VULCAN] Não foi possível localizar '{name}'. "
        f"Janus não encontrou um compilador. "
        f"Execute: doxoade janus scan"
    )
class VulcanCompiler:
    _cached_env = None
    def __init__(self, env, pid_registry=None): 
        import sysconfig
        self.env = env
        self._pid_registry = pid_registry if pid_registry is not None else {}
        self.detailed_telemetry = {}
        self.soteria_dir = Path(__file__).resolve().parent / "diagnostic" / "soteria"
        self.soteria_include = self.soteria_dir / "include"
        self.soteria_src_dir = self.soteria_dir / "src"
        self.scribe = SoteriaScribe()
        self.forensic = SoteriaForensic()
        self.buildcraft = DedaloEngine(env.root)
        self.py_include = sysconfig.get_path('include')
        self.py_libs = os.path.join(sysconfig.get_config_var('installed_base'), "libs")
        py_ver = sysconfig.get_config_var('VERSION')
        if py_ver:
            py_ver = py_ver.replace('.', '')
        else:
            py_ver = f"{sys.version_info.major}{sys.version_info.minor}"
        self.py_link_lib = f"-lpython{py_ver}"
    def _prepare_pitstop_env(self):
        if VulcanCompiler._cached_env is not None:
            return VulcanCompiler._cached_env
        from doxoade.tools.janus_systems import Janus
        Janus.ensure_active()
        info = Janus.get_info()
        env = os.environ.copy()
        if info:
            bin_dir = str(Path(info.compiler_path).parent)
            env['PATH'] = bin_dir + os.pathsep + env.get('PATH', '')
            env['CC'] = info.compiler_path
            if info.gpp_path:
                env['CXX'] = info.gpp_path
            env['DISTUTILS_USE_SDK'] = '1'
            env['PY_VULCAN_PITSTOP'] = '1'
        VulcanCompiler._cached_env = env
        return env
    @staticmethod
    def _format_verbose_build_error(module_name: str, cmd: list[str], returncode: int, stdout: str, stderr: str) -> str:
        def _tail(text: str, n: int=25) -> str:
            lines = [ln for ln in (text or '').splitlines() if ln.strip()]
            if not lines:
                return '(vazio)'
            return '\n'.join(lines[-n:])
        cmd_str = ' '.join(cmd)
        return f'Build failed for {module_name} (exit={returncode})\nCMD: {cmd_str}\n--- STDERR (tail) ---\n{_tail(stderr)}\n--- STDOUT (tail) ---\n{_tail(stdout)}'
    @staticmethod
    def _run_command_streaming(cmd: list[str], cwd: str, env: dict, *, max_tail_lines: int=80) -> tuple[int, str, str]:
        from collections import deque
        import subprocess
        proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace', bufsize=1)
        out_tail: deque[str] = deque(maxlen=max_tail_lines)
        err_tail: deque[str] = deque(maxlen=max_tail_lines)
        def _drain(pipe, target: deque[str]):
            try:
                for line in iter(pipe.readline, ''):
                    if line:
                        target.append(line.rstrip('\n'))
            finally:
                pipe.close()
        import threading
        t_out = threading.Thread(target=_drain, args=(proc.stdout, out_tail), daemon=True)
        t_err = threading.Thread(target=_drain, args=(proc.stderr, err_tail), daemon=True)
        t_out.start()
        t_err.start()
        code = proc.wait()
        t_out.join(timeout=2)
        t_err.join(timeout=2)
        return (code, '\n'.join(out_tail), '\n'.join(err_tail))
    def transpile_batch(self, modules_list, use_soteria=True):
        import time, os, shutil
        from pathlib import Path
        import doxoade 
        from setuptools import Extension 
        project_root = Path(self.env.root).resolve()
        foundry_path = self.env.foundry.resolve()
        vulcan_root = Path(__file__).resolve().parent
        native_h = vulcan_root / "native" / "nexus_kernels.h"
        soteria_h = vulcan_root / "diagnostic" / "soteria" / "include" / "soteria.h"
        import shutil
        if native_h.exists(): shutil.copy2(native_h, foundry_path / "nexus_kernels.h")
        if soteria_h.exists(): shutil.copy2(soteria_h, foundry_path / "soteria.h")
        original_src = project_root / "src"
        if not original_src.exists():
            original_src = project_root 
        if use_soteria:
            base_source_dir = foundry_path / "shadow_pyx"
            print(f"   🔮 [SOTÉRIA] Projetando sombra de segurança em: {base_source_dir.name}")
            self.scribe.generate_shadow(str(original_src), str(base_source_dir))
            soteria_h = self.soteria_include / "soteria.h"
            if soteria_h.exists():
                shutil.copy2(soteria_h, foundry_path / "soteria.h")
        else:
            base_source_dir = original_src
        extensions = []
        for m in modules_list:
            source_file = base_source_dir / f"{m}.pyx"
            if not source_file.exists():
                source_file = foundry_path / f"{m}.pyx"
            extensions.append(
                Extension(name=m, sources=[str(source_file)], include_dirs=["."])
            )
        t_start = time.perf_counter()
        print(f"   [LINK] Iniciando Metalurgia em {len(modules_list)} módulos...")
        from Cython.Build import cythonize
        try:
            cythonize(
                extensions, 
                nthreads=os.cpu_count() or 2, 
                quiet=True, 
                include_path=["."],
                compiler_directives={'language_level': "3", 'cdivision': True}
            )
            duration_ms = (time.perf_counter() - t_start) * 1000
            for m in modules_list:
                self.detailed_telemetry.setdefault(m, {})['transpile_ms'] = duration_ms / len(modules_list)
            print(f"   ✔ Sucesso: Lote finalizado em {duration_ms/1000:.2f}s")
            return True
        except Exception as e:
            from doxoade.tools.error_info import handle_error
            handle_error(e, context="transpile_batch_soteria", debug=True)
            return False
    def _ensure_pch(self):
        pch_file = self.env.foundry / "vulcan_headers.h"
        gch_file = self.env.foundry / "vulcan_headers.h.gch"
        if gch_file.exists():
            return pch_file
        print(f"   {Fore.YELLOW}❄ Preparando Criogenia de Cabeçalhos (PCH)...{Fore.RESET}")
        try:
            compiler_bin = _resolve_tool("gcc")
        except RuntimeError as e:
            print(f"   {Fore.RED}✘ {e}{Fore.RESET}")
            return pch_file  
        content = "
        pch_file.write_text(content, encoding="utf-8")
        cmd = [
            compiler_bin,
            "-x", "c-header",
            str(pch_file),
            f"-I{self.py_include}",
            "-o", str(gch_file),
        ]
        import subprocess
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=60,
            )
            if result.returncode != 0:
                print(f"   {Fore.YELLOW}⚠ PCH falhou (continuando sem): {result.stderr[:200]}{Fore.RESET}")
        except Exception as e:
            print(f"   {Fore.YELLOW}⚠ PCH falhou (continuando sem): {e}{Fore.RESET}")
        return pch_file
    def _get_doxo_python(self):
        core_root = Path(__file__).resolve().parents[3]
        return core_root / 'venv' / 'Scripts' / 'python.exe' if os.name == 'nt' else sys.executable
    def compile(self, module_name):
        foundry_path = self.env.foundry.resolve()
        setup_path = foundry_path / f'setup_{module_name}.py'
        vulcan_root = Path(__file__).resolve().parent
        native_dir = (vulcan_root / "native").resolve()
        soteria_inc = (vulcan_root / "diagnostic" / "soteria" / "include").resolve()
        import shutil
        if native_h.exists():
            shutil.copy2(native_h, foundry_path / "nexus_kernels.h")
        if soteria_h.exists():
            shutil.copy2(soteria_h, foundry_path / "soteria.h")
        build_env = self._prepare_pitstop_env()
        has_pch = self._ensure_pch()
        pch_flags = []
        if has_pch and os.name == 'nt':
            pch_flags = [f'-I{foundry_path.as_posix()}', '-include', 'vulcan_pch.h', '-Winvalid-pch']
        _extra_args = ['-O2'] + pch_flags if os.name == 'nt' else ['-O3', '-ffast-math']
        import uuid
        unique_id = uuid.uuid4().hex[:8]
        unique_work_dir = foundry_path / f'temp_{module_name}'
        unique_work_dir.mkdir(parents=True, exist_ok=True)
        setup_content = f"""
import os, sys
from setuptools import setup, Extension
from Cython.Build import cythonize
_include_dirs = [
    r'{foundry_path.as_posix()}',
    r'{native_dir.as_posix()}',
    r'{soteria_inc.as_posix()}',
    r'{Path(self.py_include).as_posix()}'
]
ext = Extension(
    "{module_name}",
    ["{module_name}.pyx"],
    extra_compile_args={_extra_args},
    include_dirs=_include_dirs, 
)
setup(
    ext_modules=cythonize(ext, language_level=3, quiet=True),
    script_args=['build_ext', '--inplace', '--build-temp', r'{unique_work_dir.as_posix()}']
)
"""
        setup_path.write_text(setup_content, encoding='utf-8')
        core_root = Path(__file__).resolve().parents[3]
        doxo_python = core_root / 'venv' / 'Scripts' / 'python.exe' if os.name == 'nt' else sys.executable
        build_env = build_env.copy()
        build_env['TMP'] = str(unique_work_dir)
        build_env['TEMP'] = str(unique_work_dir)
        build_env['TMPDIR'] = str(unique_work_dir)
        cmd = [str(doxo_python), setup_path.name]
        if os.name == 'nt': 
            cmd.append('--compiler=mingw32')
        try:
            returncode, stdout_tail, stderr_tail = self._run_command_streaming(cmd, cwd=str(foundry_path), env=build_env)
            if returncode != 0:
                verbose_error = self._format_verbose_build_error(module_name=module_name, cmd=cmd, returncode=returncode, stdout=stdout_tail, stderr=stderr_tail)
                return (False, verbose_error)
            if self._promote_binary(module_name):
                return (True, None)
            else:
                return (False, 'Falha no Promote: Binário compilado não localizado.')
        except Exception as e:
            return (False, str(e))
        finally:
            try: setup_path.unlink(missing_ok=True)
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] compile: {e}")
    def _promote_to_staging(self, module_name: str) -> Path | None:
        ext = '.pyd' if os.name == 'nt' else '.so'
        src_file = next(self.env.foundry.glob(f'{module_name}*{ext}'), None)
        if not src_file:
            return None
        dest_dir = self.env.staging
        dest_file = dest_dir / src_file.name
        import shutil
        shutil.move(str(src_file), str(dest_file))
        return dest_file
    @staticmethod
    def save_telemetry_report(project_root: str):
        import json
        if not COMPILATION_TELEMETRY:
            return
        report_path = Path(project_root) / '.doxoade' / 'vulcan' / 'logs' / f"compile_telemetry_{time.strftime('%Y%m%d_%H%M%S')}.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        summary = {'total': len(COMPILATION_TELEMETRY), 'success': sum((1 for r in COMPILATION_TELEMETRY if r['status'] == 'OK')), 'failed': sum((1 for r in COMPILATION_TELEMETRY if r['status'] not in ['OK', 'QUARANTINED'])), 'quarantined': sum((1 for r in COMPILATION_TELEMETRY if r['status'] == 'QUARANTINED')), 'total_time': sum((r['duration'] for r in COMPILATION_TELEMETRY))}
        full_report = {'summary': summary, 'details': COMPILATION_TELEMETRY}
        report_path.write_text(json.dumps(full_report, indent=2), encoding='utf-8')
        print(Fore.CYAN + f'\n[TELEMETRY] Relatório de compilação salvo em: {report_path}')
    def _promote_binary(self, module_name: str, to_staging: bool=False) -> bool:
        ext = '.pyd' if os.name == 'nt' else '.so'
        src_file = next(self.env.foundry.glob(f'{module_name}*{ext}'), None)
        if not src_file:
            return False
        import shutil
        try:
            dest_dir = self.env.staging if to_staging else self.env.bin_dir
            dest_file = dest_dir / src_file.name
            shutil.move(str(src_file), str(dest_file))
            return True
        except Exception:
            return False
    def compile_batch(self, modules_list):
        from Cython.Build import cythonize
        import time
        import traceback 
        t_batch_start = time.perf_counter()
        metrics = {}
        foundry_path = self.env.foundry.resolve()
        sources = [str(foundry_path / f"{m}.pyx") for m in modules_list]
        t0 = time.perf_counter()
        try:
            cythonize(sources, nthreads=2, quiet=True, 
                      compiler_directives={'language_level': "3", 'boundscheck': False})
            metrics['cython_core_ms'] = (time.perf_counter() - t0) * 1000
        except Exception as e:
            print(f"\n{Fore.RED}✘ [ERRO CRÍTICO CYTHON]{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Causa:{Style.RESET_ALL} {e}")
            print(f"{Style.DIM}{traceback.format_exc()}{Style.RESET_ALL}")
            return False
        t1 = time.perf_counter()
        success = True
        gcc_times = []
        print(f"\n{Fore.CYAN}{Style.BRIGHT}📦 RELATÓRIO DE FUNDIÇÃO DO LOTE:{Style.RESET_ALL}")
        print(f"{'MÓDULO':<30} │ {'RESULTADO':<10} │ {'TEMPO'}")
        print("─" * 55)
        for i, m in enumerate(modules_list):
            status = f"{Fore.GREEN}OK{Fore.RESET}" if i < len(gcc_times) else f"{Fore.RED}FALHA{Fore.RESET}"
            t_str = f"{gcc_times[i]:.0f}ms" if i < len(gcc_times) else "-"
            print(f"{m:<30} │ {status:<10} │ {t_str}")
        metrics['gcc_avg_ms'] = sum(gcc_times) / len(gcc_times) if gcc_times else 0
        metrics['gcc_total_ms'] = (time.perf_counter() - t1) * 1000
        metrics['total_ms'] = (time.perf_counter() - t_batch_start) * 1000
        global COMPILATION_TELEMETRY
        COMPILATION_TELEMETRY.append(metrics)
        if not success:
            print(f"\n{Fore.RED}⚠ Atenção: O lote terminou com falhas parciais.{Style.RESET_ALL}")
            print(f"{Fore.CYAN}O Vulcan tentará o fallback para Tier 2 (Python Otimizado) onde o Tier 1 falhou.{Style.RESET_ALL}")
        return success
    def _prepare_native_objects(self):
        native_dir = Path(__file__).resolve().parent / "native"
        obj_dir = self.env.foundry / "static_objs"
        obj_dir.mkdir(exist_ok=True)
        core_c = native_dir / "nexus_kernels.c"
        core_s = native_dir / "nexus_asm.s"
        c_obj = obj_dir / "nexus_kernels.o"
        s_obj = obj_dir / "nexus_asm.o"
        if not c_obj.exists():
            import subprocess
            subprocess.run(f'gcc -O3 -c "{core_c}" -o "{c_obj}"', shell=True)
        if not s_obj.exists():
            import subprocess
            subprocess.run(f'gcc -c "{core_s}" -o "{s_obj}"', shell=True)
        return c_obj, s_obj
    def _prepare_static_lib(self):
        from pathlib import Path
        core_root = Path(__file__).resolve().parent  
        native_dir = core_root / "native"
        foundry_path = self.env.foundry.resolve()
        lib_file = foundry_path / "libnexus.a"
        if lib_file.exists():
            return lib_file
        c_src = native_dir / "nexus_kernels.c"
        s_src = native_dir / "nexus_asm.s"
        if not c_src.exists():
            raise RuntimeError(f"[STATIC LIB] Nexus kernel source não encontrado: {c_src}")
        if not s_src.exists():
            print(f"   {Fore.YELLOW}⚠ nexus_asm.s não encontrado — compilando apenas C{Fore.RESET}")
            s_src = None
        import subprocess
        try:
            gcc_bin = _resolve_tool("gcc")
            ar_bin = _resolve_tool("ar")
        except RuntimeError as e:
            print(f"   {Fore.RED}✘ [STATIC LIB] {e}{Fore.RESET}")
            raise
        print(f"   {Fore.YELLOW}📦 Forjando Biblioteca Estática Nexus...{Fore.RESET}")
        k_obj = foundry_path / "k.o"
        cmd_c = [gcc_bin, "-O3", f"-I{native_dir}", "-c", str(c_src), "-o", str(k_obj)]
        res_c = subprocess.run(cmd_c, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res_c.returncode != 0:
            raise RuntimeError(f"nexus_kernels.c compilation failed: {res_c.stderr[:500]}")
        objects = [str(k_obj)]
        if s_src:
            a_obj = foundry_path / "a.o"
            cmd_asm = [gcc_bin, "-c", str(s_src), "-o", str(a_obj)]
            res_asm = subprocess.run(cmd_asm, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if res_asm.returncode != 0:
                raise RuntimeError(f"nexus_asm.s compilation failed: {res_asm.stderr[:500]}")
            objects.append(str(a_obj))
        cmd_ar = [ar_bin, "rcs", str(lib_file)] + objects
        res_ar = subprocess.run(cmd_ar, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res_ar.returncode != 0:
            raise RuntimeError(f"'ar rcs' failed: {res_ar.stderr[:500]}")
        return lib_file
    def _run_gcc_direct(self, module_name: str, use_soteria: bool = True) -> bool:
        import subprocess, time
        t_start = time.perf_counter()
        c_candidates = [
            self.env.foundry / "shadow_pyx" / f"{module_name}.c",
            self.env.foundry / f"{module_name}.c",
            self.env.foundry / f"temp_{module_name}" / "Release" / f"{module_name}.c",
            self.env.foundry / f"temp_{module_name}" / f"{module_name}.c",
            self.env.foundry / "build" / "temp.*" / f"{module_name}.c",
        ]
        c_file = None
        for cand in c_candidates:
            if cand.exists():
                c_file = cand
                break
        if c_file is None:
            for tmp in self.env.foundry.glob(f"temp_{module_name}*"):
                for c in tmp.rglob(f"{module_name}.c"):
                    c_file = c
                    break
                if c_file:
                    break
        if c_file is None:
            print(f"\n{Fore.RED}✘ [LINK] .c não encontrado para {module_name}{Fore.RESET}")
            return False
        sources = [str(c_file)]
        if getattr(self, "use_soteria", False):
            soteria_files = list(self.soteria_src_dir.glob("*.c"))
            sources.extend([str(f) for f in soteria_files])
        obj_file = self.env.bin_dir / f"{module_name}.pyd"
        try:
            self._prepare_static_lib()
        except RuntimeError as e:
            print(f"{Fore.RED}✘ Static lib falhou em {module_name}: {e}{Fore.RESET}")
            return False
        lib_path = (self.env.foundry / "libnexus.a").resolve()
        is_infra = any(x in module_name for x in ["compiler", "pitstop", "forge"])
        opt_level = "-Os" if is_infra else "-O2"
        try:
            gcc_bin = _resolve_tool("gcc")
        except RuntimeError as e:
            print(f"{Fore.RED}✘ {e}{Fore.RESET}")
            return False
        cmd = [
            gcc_bin,
            opt_level,
            "-shared",
            "-g",
            f"-I{str(self.soteria_include)}",
            f"-I{str(self.env.foundry)}",
            f"-I{str(self.env.foundry / 'shadow_pyx')}",
            f"-I{self.py_include}",
            f"-L{self.py_libs}",
        ]
        cmd.extend(sources)
        cmd.extend([str(lib_path), "-o", str(obj_file)])
        cmd.append(self.py_link_lib)
        if os.name == "nt":
            cmd.extend(["-ldbghelp", "-lpsapi", "-lkernel32"])
        cmd.append("-Wall")
        try:
            res = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=300,  
            )
            elapsed = (time.perf_counter() - t_start) * 1000
            self.detailed_telemetry.setdefault(module_name, {})["link_ms"] = elapsed
            if res.returncode != 0:
                print(f"\n{Fore.RED}✘ Falha na Linkagem Sotéria ({module_name}):{Fore.RESET}")
                print(res.stderr[-2000:])
                return False
            return True
        except subprocess.TimeoutExpired:
            print(f"{Fore.RED}✘ Timeout na linkagem de {module_name}{Fore.RESET}")
            return False
        except Exception as e:
            print(f"🚨 Erro no GCC ({module_name}): {e}")
            return False
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/compiler_safe.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** _find_setup_dir, compile_module

```python
import subprocess
import sys
import shutil
from pathlib import Path
import os
def _find_setup_dir(start: Path, stop_at: Path | None=None) -> Path | None:
    cur = start.resolve()
    stop = stop_at.resolve() if stop_at else None
    while True:
        if (cur / 'setup.py').exists() or (cur / 'pyproject.toml').exists():
            return cur
        if stop and cur == stop:
            break
        parent = cur.parent
        if parent == cur:
            break
        cur = parent
    return None
def compile_module(module_dir: Path, out_dir: Path, project_root: Path | None=None):
    module_dir = Path(module_dir)
    out_dir = Path(out_dir)
    project_root = Path(project_root) if project_root else None
    if not module_dir.exists():
        raise FileNotFoundError(f'module_dir does not exist: {module_dir}')
    setup_dir = _find_setup_dir(module_dir, stop_at=project_root)
    if not setup_dir:
        raise RuntimeError(f'No setup.py or pyproject.toml found for module at {module_dir}. Provide a module_src_dir that contains a build entry (setup.py or pyproject.toml).')
    build_dir = setup_dir / 'build'
    if build_dir.exists():
        shutil.rmtree(build_dir, ignore_errors=True)
    try:
        if (setup_dir / 'setup.py').exists():
            cmd = [sys.executable, 'setup.py', 'build_ext', '--inplace']
        else:
            cmd = [sys.executable, '-m', 'build', '--wheel', '--outdir', str(out_dir)]
    except subprocess.CalledProcessError as e:
        out = getattr(e, 'stdout', '') or ''
        err = getattr(e, 'stderr', '') or ''
        raise RuntimeError(f'Build failed in {setup_dir}. stdout:\n{out}\nstderr:\n{err}') from e
    out_dir.mkdir(parents=True, exist_ok=True)
    ext = '.pyd' if os.name == 'nt' else '.so'
    moved = []
    candidates = list(module_dir.glob(f'**/*{ext}')) + list(setup_dir.glob(f'**/*{ext}'))
    for cand in candidates:
        try:
            dst = out_dir / cand.name
            shutil.move(str(cand), str(dst))
            moved.append(dst)
        except Exception:
            continue
    if not moved:
        raise RuntimeError(f'Build reported success but no {ext} artifacts were found (searched in {module_dir} and {setup_dir}).')
    return moved
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/core.py`
- **Complexity:** 1 | **Status:** stable
- **Functions:** __init__, should_optimize, revert

```python
from pathlib import Path
class VulcanCore:
    def __init__(self):
        self.enabled = False
        self.registry_path = Path('.doxoade/vulcan/registry.json')
        self.optimized_dir = Path('.doxoade/vulcan/bin')
        self.blacklist = set()
    def should_optimize(self, func_name, hot_hits):
        if not self.enabled or func_name in self.blacklist:
            return False
        return hot_hits > 100
    def revert(self, func_name, reason):
        self.blacklist.add(func_name)
        from ..db_utils import _log_execution
        _log_execution('VULCAN_REVERSION', func_name, {'reason': reason}, {})
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/cpu_flags.py`
- **Complexity:** 19 | **Status:** stable
- **Functions:** _flags_linux, _flags_windows, cpu_flags, simd_level, simd_report, simd_compile_flags

```python
import platform
def _flags_linux():
    try:
        with open('/proc/cpuinfo', 'r') as f:
            for line in f:
                if line.lower().startswith('flags'):
                    return set(line.split(':')[1].strip().split())
    except Exception:
        pass
    return set()
def _flags_windows():
    try:
        import cpuinfo
        info = cpuinfo.get_cpu_info()
        return set(info.get('flags', []))
    except Exception:
        return set()
def cpu_flags():
    system = platform.system().lower()
    if system == 'linux':
        return _flags_linux()
    if system == 'windows':
        return _flags_windows()
    return set()
def simd_level(flags=None):
    if flags is None:
        flags = cpu_flags()
    if 'avx512f' in flags:
        return 'AVX512'
    if 'avx2' in flags:
        return 'AVX2'
    if 'avx' in flags:
        return 'AVX'
    if 'sse4_2' in flags:
        return 'SSE4'
    if 'sse2' in flags:
        return 'SSE2'
    return 'SCALAR'
def simd_report():
    flags = cpu_flags()
    report = {'sse4_2': 'sse4_2' in flags, 'avx': 'avx' in flags, 'avx2': 'avx2' in flags, 'avx512': any((f.startswith('avx512') for f in flags)), 'level': simd_level(flags)}
    return report
def simd_compile_flags(level=None):
    if level is None:
        level = simd_level()
    system = platform.system()
    if system == 'Windows':
        if level == 'AVX2':
            return ['/O2', '/arch:AVX2']
        if level == 'AVX':
            return ['/O2', '/arch:AVX']
        return ['/O2', '/arch:SSE2']
    flags = ['-O3']
    if level == 'AVX512':
        flags += ['-mavx512f']
    elif level == 'AVX2':
        flags += ['-mavx2', '-mfma', '-mbmi', '-mbmi2']
    elif level == 'AVX':
        flags += ['-mavx']
    elif level == 'SSE4':
        flags += ['-msse4.2', '-mpopcnt']
    elif level == 'SSE2':
        flags += ['-msse2']
    return flags
```

### ⚡ [Zeus] `doxoade/tools/vulcan/db_refactorer.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** apply_refactor_with_import, __init__, visit_Call, __init__, visit_Call

```python
import ast
import os
import shutil
import click
from pathlib import Path
from doxoade.tools.vulcan.refactor_exec import apply_refactor
class AlexandriaRefactorer(ast.NodeTransformer):
    def __init__(self):
        self.changes_made = False
    def visit_Call(self, node):
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'execute':
            self.changes_made = True
            return ast.Call(
                func=ast.Name(id='alexandria_write', ctx=ast.Load()),
                args=node.args,
                keywords=node.keywords
            )
        return self.generic_visit(node)
class DBRefactorer(ast.NodeTransformer):
    def __init__(self):
        self.changes_made = False
    def visit_Call(self, node):
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'execute':
            self.changes_made = True
            return ast.Call(
                func=ast.Name(id='alexandria_write', ctx=ast.Load()),
                args=node.args,
                keywords=[]
            )
        return self.generic_visit(node)
def apply_refactor_with_import(file_path: Path, dry_run: bool = True) -> tuple[bool, str]:
    return apply_refactor(file_path, dry_run=dry_run)
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/diagnostic/binary_necropsy.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** audit_binary_symbols

```python
import subprocess
import shutil
import os
def audit_binary_symbols(exe_path: str):
    nm_path = shutil.which("nm") or shutil.which("nm.exe")
    if not nm_path:
        return {"ok": False, "error": "nm.exe não encontrado no PATH."}
    print(f"🔬 [NECROPSIA] Analisando símbolos de: {os.path.basename(exe_path)}")
    try:
        res = subprocess.run([nm_path, exe_path], capture_output=True, text=True)
        symbols = res.stdout
        dna_checks = {
            "SOTERIA_CORE": "soteria_init",
            "VACCINE_MARK": "soteria_mark_var",
            "ARENA_ENGINE": "g_arena_log",
            "EXCEPTION_GATE": "soteria_exception_handler"
        }
        results = {}
        for label, sym in dna_checks.items():
            present = sym in symbols
            results[label] = present
            status = "✅ PRESENTE" if present else "❌ AUSENTE"
            print(f"   • {label:<15}: {status}")
        return results
    except Exception as e:
        return {"ok": False, "error": str(e)}
```

### ⚡ [Hades] `doxoade/tools/vulcan/diagnostic/soteria/analyze_crash.py`
- **Complexity:** 35 | **Status:** stable
- **Functions:** archive_crash_to_hades_vulcan_optimized, __init__, process, _parse_native, _parse_native_crash, _apply_native_logic, _parse_python, _parse_python_crash, _map_registers, _init_dossier, _extract_regs, _find_source, _cross_reference_hades
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import os  
import re
import hashlib
import datetime
from pathlib import Path
from typing import Dict, Any
from .crash_signatures import WIN_SIGNALS, PYTHON_EXCEPTIONS
from .native_diagnostics import diagnose_native_error
from doxoade.tools.alexandria.engine import alexandria_write
def archive_crash_to_hades_vulcan_optimized(nx_data):
    from doxoade.core_database import get_db_connection
    import datetime as _dt
    conn = get_db_connection()
    verdict = nx_data.get('technical_error', 'NATIVE_FAULT')
    explanation = nx_data.get('explanation', 'Crash detectado pela Sotéria.')
    alexandria_write('''
        INSERT OR REPLACE INTO open_incidents 
        (finding_hash, file_path, line, message, category, timestamp, project_path)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        nx_data.get('id'), 
        nx_data.get('file'),
        nx_data.get('line'),
        f"[{verdict}] {explanation}",
        "CRASH-FORENSIC",
        _dt.datetime.now().isoformat(),
        os.getcwd()
    ))
    conn.commit()
    conn.close()
class CrashProcessor:
    def __init__(self, project_root: str):
        self.root = project_root
    def process(self, raw_text: str, exit_code: int = None) -> Dict[str, Any]:
        d = self._init_dossier(raw_text)
        if exit_code is not None:
            d['exit_code'] = exit_code
        if exit_code and (exit_code > 255 or exit_code < 0):
             pass 
        if "SystemExit" in raw_text:
            d['technical_error'] = "NORMAL_EXIT"
            return d
        if "@SOTERIA_BEGIN@" in raw_text or "TAG_MOTIVO" in raw_text:
            self._parse_native(d, raw_text, exit_code)
        elif "Traceback" in raw_text:
            self._parse_python(d, raw_text)
        return d
    def _parse_native(self, d: dict, raw: str, exit_code: int):
        match = re.search(r"@(SOTERIA|NEXUS)_BEGIN@(.*?)@(SOTERIA|NEXUS)_END@", raw, re.DOTALL)
        content = match.group(2) if match else raw
        tags = dict(re.findall(r"TAG_(\w+):\s*(.*)", content))
        d['soteria'] = {k.replace("REG_",""): v for k,v in tags.items() if k.startswith("REG_") or k in ["RIP", "RSP", "RAX", "FAULT_ADDR"]}
        d['technical_error'], d['explanation'] = diagnose_native_error(exit_code, tags)
        loc = tags.get('RASTRO_LOC', "") or (re.findall(r"TAG_FRAME: 0 \| .*? \| (.*)", raw) or [""])[0]
        if loc and ":" in loc:
            f_path, line = loc.rsplit(':', 1)
            if ".doxoade" in f_path.lower() or "shadow" in f_path.lower():
                f_path = Path(f_path).name
            d['file'] = self._find_source(f_path)
            d['line'] = int(line) if line.isdigit() else 0
        d['chain'] = re.findall(r"TAG_FRAME: \d+ \| (.*?) \| (.*)", content)
        d['inventory'] = re.findall(r"TAG_ARENA_OBJ:\s*(.*?)\s*\|\s*(\d+)\s*bytes", raw)
        d['io_history'] = re.findall(r"TAG_IO_EVENT:\s*(.*)", raw)
        if not d['io_history']:
            d['io_history'] = re.findall(r"■\s*\[VETOR.*?\]\s*(.*)", raw)
    def _parse_native_crash(self, d: dict, raw: str, exit_code: int):
        match = re.search(r"@(SOTERIA|NEXUS)_BEGIN@(.*?)@(SOTERIA|NEXUS)_END@", raw, re.DOTALL)
        content = match.group(2) if match else raw
        tags = dict(re.findall(r"TAG_(\w+):\s*(.*)", content))
        d['soteria'] = self._map_registers(tags)
        d['io_history'] = [v for k,v in re.findall(r"TAG_(\w+):\s*(.*)", content) if k == "IO_EVENT"]
        d['inventory'] = re.findall(r"TAG_ARENA_OBJ:\s*(.*?)\s*\|\s*(\d+)\s*bytes", raw)
        d['io_history'] = [v for k,v in re.findall(r"TAG_(\w+):\s*(.*)", raw) if k == "IO_EVENT"]
        loc = tags.get('RASTRO_LOC', "")
        if ":" in loc:
            f_path, line = loc.rsplit(':', 1)
            d['file'] = self._find_source(f_path)
            d['line'] = int(line) if line.isdigit() else 0
        self._apply_native_logic(d, tags, exit_code)
    def _apply_native_logic(self, d: dict, tags: dict, exit_code: int):
        motivo = tags.get('MOTIVO', '').upper()
        detail = tags.get('DETAIL', '').upper()
        from .crash_signatures import NATIVE_LOGIC_PATTERNS
        for key_str, error_label, explanation in NATIVE_LOGIC_PATTERNS:
            if key_str in motivo or key_str in detail:
                d['technical_error'] = error_label
                d['explanation'] = explanation
                break
        try:
            code = int(str(exit_code), 16) if str(exit_code).startswith('0x') else int(exit_code)
            if code in WIN_SIGNALS:
                status, expl = WIN_SIGNALS[code]
                d['technical_error'] = status
                d['explanation'] = expl
        except Exception:
            pass
    def _parse_python(self, d: dict, raw: str):
        lines = [l.strip() for l in raw.strip().splitlines() if l.strip()]
        if not lines: return
        last_line = lines[-1]
        clean_msg = re.sub(r'^(RuntimeError: Aegis Sandbox Blocked: |Aegis Sandbox Blocked: |ManualTrigger: )', '', last_line).strip()
        exc_type = "EXCEPTION"
        if ":" in clean_msg:
            exc_type = clean_msg.split(":")[0].strip()
        elif "division by zero" in clean_msg.lower():
            exc_type = "ZeroDivisionError"
        from .crash_signatures import PYTHON_EXCEPTIONS
        if exc_type in PYTHON_EXCEPTIONS:
            d['technical_error'], d['explanation'] = PYTHON_EXCEPTIONS[exc_type]
            d['explanation'] += f" ({clean_msg})"
        else:
            d['technical_error'] = exc_type
            d['explanation'] = clean_msg
        py_frames = re.findall(r'File "(.+?)", line (\d+), in (.+)', raw)
        if py_frames:
            infra_noise = [
                'aegis_utils.py', 'aegis_core.py', 'run.py', 
                'flow_runner.py', 'debug_probe.py', 'contextlib.py',
                'sitecustomize.py', 'lazarus_hook.py'
            ]
            target_frame = None
            for frame in reversed(py_frames):
                f_path = frame[0]
                if not any(noise in f_path for noise in infra_noise):
                    target_frame = frame
                    break
            if not target_frame: 
                target_frame = py_frames[-1]
            d['file'] = self._find_source(target_frame[0])
            d['line'] = int(target_frame[1])
            d['chain'] = [
                (f[2], f"{f[0]}:{f[1]}") 
                for f in py_frames 
                if not any(n in f[0] for n in infra_noise)
            ]
    def _parse_python_crash(self, d: dict, raw: str):
        lines = [l.strip() for l in raw.strip().splitlines() if l.strip()]
        if not lines: return
        last_line = lines[-1]
        if "Aegis Sandbox Blocked:" in last_line:
            last_line = last_line.replace("Aegis Sandbox Blocked:", "").strip()
        if "division by zero" in last_line.lower() and "ZeroDivisionError" not in last_line:
            last_line = "ZeroDivisionError: " + last_line
        d['explanation'] = last_line
        exc_type = "EXCEPTION"
        if ":" in last_line:
            exc_type = last_line.split(":")[0].strip()
        else:
            if "division by zero" in last_line.lower(): exc_type = "ZeroDivisionError"
            elif "not defined" in last_line.lower(): exc_type = "NameError"
        d['technical_error'] = exc_type
        if exc_type in PYTHON_EXCEPTIONS:
            status, laudo = PYTHON_EXCEPTIONS[exc_type]
            d['technical_error'] = status
            d['explanation'] = f"{laudo} ({last_line})"
        py_frames = re.findall(r'File "(.+?)", line (\d+), in (.+)', raw)
        if py_frames:
            relevant_frames = [f for f in py_frames if "aegis_utils.py" not in f[0]]
            d['chain'] = [(f[2], f"{f[0]}:{f[1]}") for f in relevant_frames]
            ignore_list = ['run.py', 'aegis_utils.py', 'aegis_core.py', 'contextlib.py']
            project_frames = [f for f in py_frames if not any(x in f[0] for x in ignore_list)]
            blacklist = ['lazarus_hook.py', 'aegis_utils.py', 'run.py', 'contextlib.py', 'bdb.py']
            filtered_frames = [f for f in py_frames if not any(b in f[0] for b in blacklist)]
            target = filtered_frames[-1] if filtered_frames else py_frames[-1]
            d['file'] = self._find_source(target[0])
            d['line'] = int(target[1])
    def _map_registers(self, tags: dict) -> dict:
        regs = {}
        for k, v in tags.items():
            if k.startswith("REG_") or k in ["RIP", "RSP", "RAX", "RBX"]:
                regs[k.replace("REG_", "")] = v
        return regs
    def _init_dossier(self, raw: str) -> Dict[str, Any]:
        return {
            'id': hashlib.md5(raw.encode()).hexdigest()[:8].upper(),
            'timestamp': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'technical_error': "SYSTEM_FAULT",
            'explanation': "Falha não classificada.",
            'file': "NATIVO", 'line': 0,
            'soteria': {}, 'chain': [],
            'inventory': [], 'io_history': [],
        }
    def _extract_regs(self, tags):
        return {k.replace("REG_",""): v for k,v in tags.items() if k.startswith("REG_") or k in ["RIP", "RSP"]}
    def _find_source(self, filename: str) -> str:
        if not filename or len(filename) < 3 or filename in ["N/A", "NATIVO"]: return "NATIVO"
        if ".doxoade" in filename.replace("\\", "/"): filename = Path(filename).name
        p = Path(filename)
        if p.exists(): return str(p).replace("\\","/")
        try:
            candidates = [c for c in Path(self.root).rglob(p.name) 
                         if not any(x in str(c).lower() for x in ['.doxoade', 'venv', 'build'])]
            return str(candidates[0]).replace("\\","/") if candidates else filename
        except Exception as e:
            import logging as _dox_log
            _dox_log.error(f"[INFRA] _find_source: {e}")
            return filename
    def _cross_reference_hades(self, d: dict, pid: str):
        try:
            from doxoade.core_database import get_db_connection
            import json
            conn = get_db_connection()
            query = """
                SELECT data FROM operational_logs 
                WHERE pid = ? AND subsystem = 'VULCAN'
                AND timestamp > datetime('now', '-10 seconds')
                ORDER BY timestamp DESC LIMIT 1
            """
            row = conn.execute(query, (pid,)).fetchone()
            conn.close()
            if row:
                ctx = json.loads(row['data']).get('caller_context')
                if ctx:
                    d['chain'].insert(0, (f"PYTHON_INVOKER: {ctx['func']}", f"{ctx['file']}:{ctx['line']}"))
                    d['explanation'] += f"\n[BRIDGE] Acionado por: {ctx['func']}() em {ctx['file']}"
        except Exception as e:
            import logging as _dox_log
            _dox_log.error(f"[INFRA] _cross_reference_hades: {e}")
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/diagnostic/soteria/crash_signatures.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** get_python_fix_hint, get_tactical_advice

```python
# -*- coding: utf-8 -*-
WIN_SIGNALS = {
  0xc0000005: ("AccessViolation",   "Ponteiro Inválido: Tentativa ilegal de acessar RAM."),
  0xc0000094: ("DivideByZero",      "Erro Aritmético: Divisão por zero detectada."),
  0xc0000409: ("StackBufferOverrun","Stack Smashing: integridade da pilha de execução foi destruída."),
  0xc00000fd: ("StackOverflow",     "pilha de recursão explodiu."),
}
PYTHON_EXCEPTIONS = {
  "ZeroDivisionError":  ("Erro Aritmético",      "Divisão por zero detectada na lógica Python."),
  "UnboundLocalError":  ("Escopo Inválido",      "Tentativa de acessar variável local antes de sua atribuição."),
  "NameError":          ("Símbolo Indefinido",   "Uso de variável ou função que não existe."),
  "TypeError":          ("Incompatibilidade",    "Operação entre tipos incompatíveis."),
  "ModuleNotFoundError":("Dependência Ausente",  "Sistema tentou carregar módulo não está instalado."),
  "SyntaxError":        ("Violação de Gramática","Código Python possui erro de escrita que impede a execução."),
  "ValueError":         ("Valor Inválido",       "Função recebeu argumento com o tipo correto, mas valor inapropriado."),
  "ImportError":        ("Falha de Importação",  "Não foi possível importar uma lib vital do sistema."),
  "RecursionError": ("Estouro de Córtex", "Loop infinito de chamadas detectado.")
}
NATIVE_LOGIC_PATTERNS = [
  ("CORRUPTION", "HadesSentinel: Memory Corruption","Sistema detectou corrupção de memória."),
  ("CONCURRENCY","ConcurrencyHazard",               "Condição de Corrida detectada."),
  ("OOM", "ArenaOverflow", "Estouro de Arena: Pool de memória Vulcan exaurido.")
]
def get_python_fix_hint(exc_type, message):
    if exc_type == "ModuleNotFoundError" or exc_type == "ImportError":
        if "setuptools" in message:
            return "DICA: O Vulcan exige o setuptools. Rode: 'pip install setuptools'."
        if "Cython" in message:
            return "DICA: O motor de compilação exige Cython. Rode: 'pip install Cython'."
    return None
def get_tactical_advice(exc_type, message):
    msg = message.lower()
    if "access violation" in msg: 
        return (
            "• Se o erro ocorre em 'ctypes', verifique se o ponteiro é nulo antes de usar.\n"
            "• Se ocorre em 'vulcan', rode 'doxoade vulcan doctor' para checar a ABI do binário.\n"
            "• Verifique se o buffer de destino tem tamanho suficiente para a operação." )
    if "unboundlocalerror" in exc_type.lower(): 
        return "A variável foi lida antes de ser definida no escopo local. Adicione 'global <var>' ou inicialize-a no topo da função."
    if "recursion" in msg: 
        return "Loop infinito detectado. Refatore para usar um laço 'while' ou verifique o critério de parada da função."
    if "setuptools" in msg:
        return "RECOMENDAÇÃO: O Vulcan exige o setuptools para compilar C. Rode: 'pip install setuptools'"
    if "cython" in msg:
        return "RECOMENDAÇÃO: Motor de compilação ausente. Rode: 'pip install Cython'"
    if "division by zero" in msg:
        return "RECOMENDAÇÃO: Proteja a operação com 'if divisor != 0:' ou um bloco try/except."
    if "double_free" in msg or "double free" in msg:
        return (
            "• Verifique se a mesma variável está sendo passada para free() em caminhos lógicos diferentes.\n"
            "• DICA: Após o free(ptr), defina 'ptr = NULL;' para evitar liberações duplas acidentais." )
    if "access violation" in msg:
        return "Verifique se o ponteiro foi inicializado ou se o array ultrapassou o tamanho alocado (index out of bounds)."
    return None
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/diagnostic/soteria/include/soteria.h`
- **Complexity:** 1 | **Status:** stable_c_cpp

```c
#ifndef SOTERIA_H
#define SOTERIA_H
#include <stddef.h>
#include <stdlib.h>
#include <stdint.h>
#include <windows.h>
#ifdef SOTERIA_CORE
#define SOTERIA_ENTER(fn)
#define SOTERIA_VALIDATE(ptr)
#endif
extern volatile long g_forensic_lock;
extern volatile long g_forensic_active;
typedef enum {
    SOTERIA_INFO,
    SOTERIA_WARN,
    SOTERIA_FATAL
} soteria_level_t;
typedef enum {
    SOT_ERR_MEM,
    SOT_ERR_LOGIC,
    SOT_ERR_SIGNAL,
    SOT_ERR_FREESTYLE
} soteria_err_t;
typedef enum {
    ALLOC_MALLOC = 1,
    ALLOC_PYMEM  = 2,
    ALLOC_NATIVE_NEW = 3
} alloc_origin_t;
typedef enum {
    SOT_SYNC_BARRIER,
    SOT_SYNC_MUTEX,
    SOT_SYNC_ATOMIC
} sot_sync_t;
void* soteria_malloc_ext(size_t size, int origin, const char* file, int line);
void  soteria_free_ext(void* ptr, int origin, const char* file, int line);
void  soteria_validate(void* ptr, const char* file, int line);
void  soteria_dump_leaks(void);
void  soteria_dump_arena_inventory(void);
void  soteria_init(int argc, char** argv);
void  soteria_push(const char* func, const char* file, int line);
void  soteria_mark(const char* msg, const char* file, int line);
void  soteria_mark_var(const char* var_name, long long value, const char* file, int line);
void  soteria_io_trace(const char* op, const char* payload, const char* file, int line);
void  soteria_dump_stack_trace(void);
void  soteria_dispatch(soteria_level_t level, soteria_err_t reason, const char* context,
                       const char* detail, const char* file, int line, const char* func);
void  soteria_dump_hardware_state(void);
void  soteria_print_raw(const char* msg);
void  soteria_access_probe(void* addr, const char* file, int line, int is_write);
#define SOTERIA_ALERT(id, detail) \
    soteria_dispatch(SOTERIA_FATAL, SOT_ERR_FREESTYLE, id, detail, __FILE__, __LINE__, __func__)
#ifndef SOTERIA_CORE
#ifndef SOTERIA_NO_ALLOC_HOOKS
#undef malloc
#define malloc(sz) soteria_malloc_ext(sz, ALLOC_MALLOC, __FILE__, __LINE__)
#undef free
#define free(ptr)  soteria_free_ext(ptr, ALLOC_MALLOC, __FILE__, __LINE__)
#endif 
#define SOTERIA_WATCH(var) soteria_access_probe((void*)&var, __FILE__, __LINE__, 1)
#define SOTERIA_ENTER(fn)  soteria_push(fn, __FILE__, __LINE__)
#define SOTERIA_VALIDATE(ptr) soteria_validate(ptr, __FILE__, __LINE__)
#define SOTERIA_MARK_VAR(var) soteria_mark_var(#var, (long long)(var), __FILE__, __LINE__)
#endif 
#endif 
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/diagnostic/soteria/meta_analysis.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** run_meta_audit

```python
# -*- coding: utf-8 -*-
from doxoade.core_database import get_db_connection
from doxoade.tools.doxcolors import Fore, Style
def run_meta_audit():
    print(f"{Fore.CYAN}🔬 [META-ANALYSIS] Avaliando Eficácia do Resgate...{Style.RESET_ALL}")
    conn = get_db_connection()
    query = "SELECT file_path, COUNT(*) as qtd FROM open_incidents GROUP BY file_path"
    rows = conn.execute(query).fetchall()
    total = 0
    blind = 0
    print(f"\n  {Fore.WHITE}■ HISTÓRICO DE TRIANGULAÇÃO:{Style.RESET_ALL}")
    for r in rows:
        path = r['file_path']
        qtd = r['qtd']
        total += qtd
        if path == "NATIVO" or len(path) <= 1:
            blind += qtd
            color = Fore.RED
        else:
            color = Fore.GREEN
        print(f"    {color}• {path:<40} {Style.RESET_ALL} ➔ {qtd} eventos")
    accuracy = ((total - blind) / total * 100) if total > 0 else 100
    color_acc = Fore.GREEN if accuracy > 80 else Fore.RED
    print(f"\n  {Fore.WHITE}■ SCORE DE VISÃO DO LAZARUS:{Style.RESET_ALL}")
    print(f"    {color_acc}{accuracy:.1f}% de precisão na identificação de fontes.{Style.RESET_ALL}")
    conn.close()
if __name__ == "__main__":
    run_meta_audit()
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/diagnostic/soteria/native_diagnostics.py`
- **Complexity:** 28 | **Status:** stable
- **Functions:** diagnose_native_error
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from .crash_signatures import WIN_SIGNALS, NATIVE_LOGIC_PATTERNS
def diagnose_native_error(exit_code: int, tags: dict) -> tuple:
    try:
        code = exit_code & 0xFFFFFFFF if exit_code is not None else 0
        status, explanation = WIN_SIGNALS.get(code, ("NATIVE_FAULT", "Falha não classificada."))
        detail = tags.get('DETAIL', '').upper()
        motivo = tags.get('MOTIVO', '').upper()
        fault_addr = tags.get('FAULT_ADDR', '').lower()
        if "MIXED_ALLOCATOR_USAGE" in motivo: return (
                "Mixed Allocator Violation",
                f"FALHA CRÍTICA: {detail}. Memória alocada por uma API e liberada por outra. Isso corrompe as estruturas de controle do Heap."
            )
        if "INVALID_FREE" in motivo: return (
                "Invalid Free Attempt",
                "SEGURANÇA: O código tentou liberar (free) um endereço que não está no registro de alocações vivas. Pode ser um ponteiro para a Pilha ou um endereço corrompido."
            )
        if "MEMORY_LEAK_REPORT" in motivo: return (
                "Resource Leak Detected",
                "O processo encerrou com recursos órfãos. Verifique a lista de TAG_LEAK_ENTRY no dossiê para identificar as linhas de código que não liberaram a memória."
            )
        if "DANGLING_STACK" in tags.get('MOTIVO', ''): return (
            "Dangling Pointer (Stack)", 
            "Risco de Corrupção de Dados: O programa tentou acessar uma memória que pertencia a uma função que já retornou." )
        if "DANGLING_STACK" in motivo: return (
            "Dangling Pointer (Stack)", 
            "Risco de Corrupção: programa tentou acessar variável local que não existe mais (escopo fechou).")
        if "USE_AFTER_FREE" in motivo: return (
            "Use-After-Free (UAF)", 
            "binário tentou ler ou escrever em ponteiro 'Zumbi' (memória já liberada pelo free).")
        if "SILENT_CORRUPTION" in motivo or "CORRUPTION" in detail:
            if "TAG_IO_EVENT: free" in str(tags): return (
                "Use-After-Free (UAF)", 
                "binário tentou escrever em bloco de memória que já foi devolvido ao sistema (Zombie Pointer).")
            return ("Memory Corruption / Overrun", "Violação de limite de buffer detectada na Arena Hades.")
        if exit_code == 0xc0000005:
            addr_str = tags.get('FAULT_ADDR', '0x0')
            fault_addr = addr_str
            try: addr_int = int(addr_str, 16)
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] diagnose_native_error: {e}")
                addr_int = 0
            if addr_int < 0x1000: return (
                "Null Pointer Dereference", 
                "programa tentou ler ou escrever no endereço ZERO. Isso é uma falha de inicialização crítica.")
            if "DOUBLE_FREE" in tags.get('MOTIVO', ''): return (
                "Heap Corruption (Double Free)",
                "sistema tentou liberar memória já desalocada.")
            return ("Memory Violation / Wild Pointer", 
                    f"Acesso ilegal em {addr_str}. Pode ser um Use-After-Free ou um ponteiro não inicializado.")
            if fault_addr in ["0x0", "0x00000000", "0x0000000000000000"]: return (
                "Null Pointer Dereference",
                "programa tentou ler ou escrever no endereço ZERO." )
            if "DOUBLE_FREE" in motivo: return (
                "Heap Corruption (Double Free)",
                "sistema tentou liberar memória que já estava livre.")
            if "provocar_colapso" in str(tags): 
                status      = "STACK_SMASH_DETECTED"
                explanation = "Falha Crítica: Código destruiu endereço de retorno na pilha."
            if "CORRUPTION" in motivo or "CANARY" in motivo:
                status      = "MemoryCorruption"
                explanation = "ponteiro tentou acessar memória proibida após corromper Zona de Guarda."
            if any("provocar_colapso" in str(tag) for tag in tags.values()):
                 status      = "STACK_SMASH_DETECTED"
                 explanation = "Falha Crítica de Segurança: código destruiu próprio endereço de retorno na pilha."
            if "0x00000000" in fault_addr or "0x00000001" in fault_addr:
                status = "NullPointerDereference"
                explanation = "binário tentou ler ou escrever no endereço ZERO. Geralmente causado por ponteiro não inicializado."
            if "585858" in fault_addr or "414141" in fault_addr:
                status = "CRITICAL_STACK_SMASH"
                explanation = "endereço de retorno foi atropelado por lixo. Causa provável: Buffer Overflow."
            if "PONTEIRO NULO" in detail or "0x00000000" in fault_addr:
                status = "NullPointerDereference"
                explanation = "binário tentou escrever ou ler no endereço ZERO da RAM. Isso é erro de lógica de ponteiros."
            if "0x" in fault_addr:
                status = "AccessViolation"
                explanation = f"Tentativa ilegal de acessar a memória no endereço {fault_addr}."
            if exit_code == 0xC0000374:
                status = "Heap Corruption (Critical)"
                explanation = "gerenciador de memória detectou que Heap fora violado (provável Double Free ou Buffer Overrun em memória dinâmica)."
        if exit_code == 0xc0000409:
            status      = "SECURITY_VIOLATION (StackSmash)"
            explanation = "integridade da pilha foi destruída por um buffer overflow. O Windows interrompeu o processo para evitar exploit."
        if "SILENT_CORRUPTION" in motivo:
            status      = "MemoryCorruption (HadesSentinel)"
            explanation = "Zona de Guarda (Canário) foi violada. Escrita detectada fora do limite do malloc."
        if "DOUBLE_FREE" in motivo: return (
            "Heap Corruption (Double Free)", 
            "Falha Crítica de Lógica: binário tentou liberar bloco de memória que já foi desalocado.")
        if "SILENT_CORRUPTION" in motivo: return (
            "Memory Overrun (HadesSentinel)", 
            "Zona de Guarda (Canário) foi violada. Houve escrita fora dos limites permitidos.")
        if "STACK_SMASH" in motivo: return (
            "Stack Smashing Detected", 
            "Buffer Overflow: pilha de execução foi corrompida, ameaçando integridade do retorno da função.")
        for key, err, exp in NATIVE_LOGIC_PATTERNS:
            if key in motivo or key in detail:
                return err, exp
        return status, explanation
    except Exception as e:
        from doxoade.tools.error_info import handle_error
        handle_error(e, context="activate_protocol", debug=True)
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/diagnostic/soteria/python_diagnostics.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** diagnose_python_error, get_tactical_advice

```python
# -*- coding: utf-8 -*-
import re
from .crash_signatures import PYTHON_EXCEPTIONS, get_tactical_advice
PYTHON_EXCEPTIONS.update({
    "RecursionError": ("Estouro de Córtex", "O sistema entrou em um loop infinito de chamadas (Recursividade Máxima)."),
    "ImportError": ("Falha de Enlace", "Um módulo nativo (Tier 1) foi localizado, mas não pôde ser carregado por falta de dependências C."),
    "OSError": ("Bloqueio de Sistema", "Falha de baixo nível no Windows (Arquivo travado ou Permissão negada).")
})
def diagnose_python_error(exc_type: str, message: str) -> tuple:
    status, explanation = PYTHON_EXCEPTIONS.get(exc_type, (exc_type, message))
    msg_low = message.lower()
    if exc_type in PYTHON_EXCEPTIONS:
        status, base_expl = PYTHON_EXCEPTIONS[exc_type]
        explanation = f"{base_expl} ({message})"
    if exc_type == "UnboundLocalError":
        var = re.search(r"variable '(.+?)'", message)
        if var:
            explanation = f"A variável '{var.group(1)}' é local, mas foi lida antes da atribuição. Verifique se falta 'global'."
    if "maximum recursion depth exceeded" in message.lower():
        status = "Loop Infinito"
        explanation = "Estouro de Córtex: Uma função está chamando a si mesma sem parar."
    if "access violation" in msg_low:
        status = "Access Violation (Hardware)"
        explanation = "Violação de Memória: O script tentou acessar uma coordenada física proibida na RAM."
        if "0x00000000" in msg_low or "writing 0x0" in msg_low:
             explanation = "NullPointerDereference: Tentativa de escrita no endereço ZERO. Ponteiro não inicializado."
    elif "stack overflow" in msg_low:
        status = "StackOverflow"
        explanation = "Estouro de Pilha: A memória de execução foi exaurida por recursão ou alocação excessiva."
    if exc_type == "AttributeError":
        explanation = "O código tentou acessar algo que não existe no objeto. Verifique se o nome está correto ou se o objeto é 'None'."
    advice = get_tactical_advice(exc_type, message)
    if advice:
        explanation += f"\n\n\x1b[1;33m💡 INSIGHT TÁTICO:\x1b[0m\n{advice}"
    return status, explanation
def get_tactical_advice(exc_type, message):
    if exc_type == "RecursionError":
        return "RECOMENDAÇÃO: Verifique se há funções chamando a si mesmas sem critério de parada ou se o orquestrador entrou em loop circular."
    if "DLL load failed" in message:
        return "RECOMENDAÇÃO: O binário nativo exige o Runtime do Visual C++ ou MinGW. Verifique se o w64devkit está no PATH."
    return None
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/diagnostic/soteria/python_scribe.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** generate_python_shadow, __init__, visit_FunctionDef, make_log

```python
import ast
class AresShadowScribe(ast.NodeTransformer):
    def __init__(self, filename):
        self.filename = filename
    def visit_FunctionDef(self, node):
        if node.name.startswith('_'): return node
        in_msg = f" \x1b[96m[ARES:IN]  {self.filename} -> {node.name}()\x1b[0m"
        out_msg = f" \x1b[94m[ARES:OUT] {self.filename} -> {node.name}()\x1b[0m"
        def make_log(msg):
            return ast.Expr(value=ast.Call(
                func=ast.Name(id='print', ctx=ast.Load()),
                args=[ast.Constant(value=msg)], keywords=[]))
        node.body = [make_log(in_msg), ast.Try(body=node.body, handlers=[], orelse=[], finalbody=[make_log(out_msg)])]
        return node
def generate_python_shadow(source_code, filename):
    if "def " not in source_code and "async def " not in source_code:
        return source_code
    try:
        tree = ast.parse(source_code)
        scribe = AresShadowScribe(filename)
        vax_tree = scribe.visit(tree)
        ast.fix_missing_locations(vax_tree)
        return "import sys\n" + ast.unparse(vax_tree)
    except Exception:
        return source_code
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/diagnostic/soteria/scribe.py`
- **Complexity:** 22 | **Status:** stable
- **Functions:** __init__, _load_lib, instrument_code, _legacy_python_instrumentation, instrument_pyx, _get_indent, generate_shadow

```python
# -*- coding: utf-8 -*-
import re
import os
import ctypes
from pathlib import Path
from doxoade.tools.telemetry_tools.logger import chief_heartbeat
class SoteriaScribe:
    def __init__(self):
        self.soteria_dir = Path(__file__).resolve().parent
        self.soteria_src = self.soteria_dir / "src"
        self.soteria_inc = self.soteria_dir / "include"
        self.dll_path = self.soteria_dir / "native" / "soteria_scribe_advance.dll"
        self._lib = None
        self.pyx_func_regex = re.compile(r'^\s*(def|cdef|cpdef)\s+(\w+)\s*\(')
        self.c_func_regex = re.compile(r'^([\w\s\*]+?)\s*(\w+)\s*\(([^)]*)\)\s*\{')
        self.mem_pattern = re.compile(
            r'\b(malloc|free|calloc|realloc|PyMem_Malloc|PyMem_Free)\b\s*\((.*)\)')
        self.io_re = re.compile(r'\b(fopen|printf|fprintf|CreateThread)\b\s*\(')
        self.blacklist = {
            'soteria_mark', 'soteria_dispatch', 'soteria_init', 'main',
            'if', 'while', 'for', 'return', 'else', 'switch'
        }
        self.alloc_map = {
            "malloc": "ALLOC_MALLOC", "free": "ALLOC_MALLOC",
            "calloc": "ALLOC_MALLOC", "realloc": "ALLOC_MALLOC",
            "PyMem_Malloc": "ALLOC_PYMEM", "PyMem_Free": "ALLOC_PYMEM"
        }
    def _load_lib(self):
        if self._lib:
            return self._lib
        if self.dll_path.exists():
            try:
                self._lib = ctypes.CDLL(str(self.dll_path))
                self._lib.vax_process_buffer.argtypes = [
                    ctypes.c_char_p,   
                    ctypes.c_char_p,   
                    ctypes.c_int,      
                    ctypes.c_int,      
                    ctypes.c_int       
                ]
                self._lib.vax_process_buffer.restype = ctypes.c_int
                return self._lib
            except Exception:
                return None
        return None
    def instrument_code(self, content, filename):
        is_c = filename.endswith(('.c', '.cpp', '.h'))
        if is_c:
            kernel = self._load_lib()
            if kernel:
                try:
                    in_bytes = content.encode('utf-8', errors='ignore')
                    out_len = len(in_bytes) * 3
                    out_buffer = ctypes.create_string_buffer(out_len)
                    new_len = kernel.vax_process_buffer(
                        in_bytes, out_buffer, len(in_bytes), out_len, 1)
                    if new_len > 0:
                        return out_buffer.raw[:new_len].decode(
                            'utf-8', errors='ignore')
                except Exception:
                    pass
            return self._legacy_python_instrumentation(content, filename)
        else:
            return self._legacy_python_instrumentation(content, filename)
    def _legacy_python_instrumentation(self, content, filename):
        lines = content.splitlines()
        new_lines = []
        is_c = filename.endswith(('.c', '.cpp', '.h'))
        for i, line in enumerate(lines):
            new_lines.append(line)
            stripped = line.strip()
            if not stripped or stripped.startswith(("//", "
                continue
            match = (self.c_func_regex.match(line) if is_c
                     else self.pyx_func_regex.match(line))
            if match:
                name = match.group(2)
                if name not in self.blacklist:
                    tag = (f'SOTERIA_ENTER("{name}");' if is_c
                           else f'
                    new_lines.append(f"    {tag}")
        return "\n".join(new_lines)
    def instrument_pyx(self, content, filename):
        if "soteria_malloc_ext" in content:
            return content
        lines = content.splitlines()
        new_lines = [
            'cdef extern from "soteria.h":',
            '    void soteria_mark(const char* msg, const char* file, int line) nogil',
            '    void* soteria_malloc_ext(size_t s, int origin, const char* f, int l) nogil',
            '    void soteria_free_ext(void* p, int origin, const char* f, int l) nogil',
            '    int ALLOC_MALLOC = 1',
            '    int ALLOC_PYMEM = 2',
            ''
        ]
        safe_filename = filename.replace("\\", "/")
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped or stripped.startswith(("
                new_lines.append(line)
                continue
            ln_num = i + 1
            if "(" in stripped:
                if any(x in stripped for x in ["malloc", "free", "PyMem"]):
                    line = self.mem_pattern.sub(
                        lambda m: (
                            f'soteria_{"free" if "free" in m.group(1).lower() else "malloc"}_ext('
                            f'{m.group(2)}, '
                            f'{"ALLOC_PYMEM" if "PyMem" in m.group(1) else "ALLOC_MALLOC"}, '
                            f'"{safe_filename}", {ln_num})'),
                        line)
                match = self.pyx_func_regex.match(line)
                if match:
                    name = match.group(2)
                    indent = match.group(0).split(match.group(1))[0]
                    new_lines.append(line)
                    new_lines.append(
                        f'{indent}    soteria_mark("TRACEBACK: {name}", '
                        f'"{safe_filename}", {ln_num})')
                    continue
            if "ctypes." in stripped:
                new_lines.append(
                    f'{self._get_indent(line)}soteria_mark('
                    f'"PRE-CALL: Ctypes", "{safe_filename}", {ln_num})')
            new_lines.append(line)
        return "\n".join(new_lines)
    @staticmethod
    def _get_indent(line: str) -> str:
        return line[:len(line) - len(line.lstrip())]
    def generate_shadow(self, src_dir, shadow_dir):
        src_root = Path(src_dir).resolve()
        dst_root = Path(shadow_dir).resolve()
        FORBIDDEN = {'.doxoade', 'venv', '.git', '__pycache__',
                     'build', 'dist', 'logs'}
        if not src_root.exists():
            return
        count = 0
        for root, dirs, files in os.walk(src_root):
            dirs[:] = [d for d in dirs
                       if d not in FORBIDDEN and not d.startswith('.')]
            for file in files:
                if not file.endswith(('.py', '.pyx', '.c', '.cpp', '.h')):
                    continue
                if 'shadow_exec' in file or 'vax' in file:
                    continue
                f_path = Path(root) / file
                rel = f_path.relative_to(src_root)
                target = dst_root / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                try:
                    content = f_path.read_text(encoding='utf-8', errors='ignore')
                    if f_path.suffix == '.py':
                        from .python_scribe import generate_python_shadow
                        vacinado = generate_python_shadow(content, f_path.name)
                    else:
                        vacinado = self.instrument_code(content, f_path.name)
                    target.write_text(vacinado, encoding='utf-8')
                    count += 1
                except Exception:
                    continue
        chief_heartbeat("SCRIBE", "SHADOW_STABILIZED", {"count": count})
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/diagnostic/soteria/soteria_analysis.py`
- **Complexity:** 26 | **Status:** stable
- **Functions:** archive_crash_to_hades, __init__, shorten_path, get_code_context, process_pipe, get_tag
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import os, sys, re
import datetime
def archive_crash_to_hades(nx_data):
    try:
        from doxoade.core_database import get_db_connection
        conn = get_db_connection()
        alexandria_write('''
            INSERT INTO open_incidents (finding_hash, file_path, line, message, category, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            nx_data.get('hash'),
            nx_data.get('LOCAL'),
            nx_data.get('LINE', 0),
            f"[NATIVE_CRASH] {nx_data.get('DETAIL')}",
            "VULCAN-MEMORY-PROBE",
            datetime.datetime.now().isoformat()
        ))
        conn.commit()
    except Exception as e:
        import logging as _dox_log
        _dox_log.error(f"[INFRA] archive_crash_to_hades: {e}")
        pass
class SoteriaForensic:
    def __init__(self):
        self.reset = "\033[0m"; self.red = "\033[1;31m"; self.cyan = "\033[1;36m"
        self.ylw = "\033[1;33m"; self.gray = "\033[90m"; self.grn = "\033[1;32m"; self.white = "\033[1;37m"
        import os as _os
        self.root = _os.getcwd()
    def shorten_path(self, path):
        if not path or path == "N/A": return "N/A"
        clean = path.replace("\\\\", "/").replace("\\", "/")
        for marker in ['doxoade', 'experiments', 'TNSE']:
            if marker in clean:
                return clean.split(marker)[-1].lstrip('/')
        return clean 
    def get_code_context(self, file_path, line, window=3, title="CONTEXTO"):
        if not os.path.exists(file_path): return f"   \033[1;31m[!] Fonte inacessível: {file_path}\033[0m"
        try:
            line = int(line); lines = open(file_path, 'r', encoding='utf-8', errors='ignore').readlines()
            output = f"   {self.white}[{title}]: {self.shorten_path(file_path)}:{line}{self.reset}\n"
            for i in range(max(0, line-window), min(len(lines), line+window)):
                marker = " >> " if i == line-1 else "    "
                color = self.red if i == line-1 else self.gray
                output += f"{color}{marker}{i+1:4} | {lines[i].rstrip()}{self.reset}\n"
            return output
        except Exception as e:
            import logging as _dox_log
            _dox_log.error(f"[INFRA] get_code_context: {e}")
            return ""
    def process_pipe(self, text):
        if not text: return False
        normalized = text.replace("@NEXUS_BEGIN@", "@SOTERIA_BEGIN@").replace("@NEXUS_END@", "@SOTERIA_END@")
        normalized_text = text.replace("@NEXUS_BEGIN@", "@SOTERIA_BEGIN@").replace("@NEXUS_END@", "@SOTERIA_END@")
        blocks = re.findall(r"@SOTERIA_BEGIN@(.*?)@SOTERIA_END@", normalized_text, re.DOTALL)
        if blocks: nx = blocks[-1]
        elif "TAG_" in normalized_text: nx = normalized_text
        else: return False
        tags = {m.group(1).upper(): m.group(2).strip() for m in re.finditer(r"TAG_(\w+):\s*(.*)", nx)}
        def get_tag(t, default="N/A"):
            return tags.get(t.upper(), default)
        level = get_tag('LEVEL', 'FATAL')
        detail = tags.get('DETAIL', 'N/A').replace('@SOTERIA_END@', '').strip()
        motivo = tags.get('MOTIVO', 'N/A')
        if detail == "N/A":
            if "0xc0000005" in motivo.lower(): detail = "Access Violation (Ponteiro Inválido)"
            elif "0xc0000094" in motivo.lower(): detail = "Integer Division by Zero"
            else: detail = f"Falha Nativa: {motivo}"
            hex_map = {
                "0xc0000005": "Access Violation: Tentativa ilegal de acessar a RAM (NULL Pointer).",
                "0xc0000094": "Integer Division by Zero: Divisão aritmética inválida detectada.",
                "0xc0000374": "Heap Corruption: Banco de memória violado (Double Free ou Overflow).",
                "0xc00000fd": "Stack Overflow: A pilha de recursão explodiu."
            }
            for code, msg in hex_map.items():
                if code in motivo.lower():
                    detail = msg
                    break
            if detail == "N/A":
                if "OOM" in normalized_text: detail = "Internal Arena Overflow: Memória Vulcan exaurida."
                elif "Vocabulario" in normalized_text: detail = "Erro de Carga: Arquivo de regras ou cristal ausente."
                else: detail = f"Falha Nativa Não Mapeada: {motivo}"
        color = self.cyan if level == "EXIT_AUDIT" else (self.red if level == "FATAL" else self.ylw)
        header_msg = "RASTREIO DE ENCERRAMENTO" if level == "EXIT_AUDIT" else f"RELATÓRIO SUPREMO DE EVIDÊNCIAS ({level})"
        print(f"\n{color}" + "!" * 80)
        print(f" SOTÉRIA: {header_msg} ".center(80))
        print("!" * 80 + self.reset)
        print(f"\n{self.cyan}■ INCIDENTE TÉCNICO:{self.reset}")
        print(f"  {self.cyan}LAUDO   :{self.reset} {self.white}{detail}{self.reset}")
        print(f"  {self.cyan}CONTEXTO:{self.reset} PID {tags.get('PID', '?')} | {tags.get('COMMAND', '?')}")
        loc = get_tag('LOCAL')
        r_loc = get_tag('RASTRO_LOC')
        frames = re.findall(r"TAG_FRAME: \d+ \| (.*?) \| (.*)", nx)
        if ("N/A" in r_loc or not r_loc) and frames:
            r_loc = frames[0][1]
        print(f"\n{self.red}■ PONTO DE RUPTURA:{self.reset}")
        target_loc = loc if loc != "N/A" and "0x" not in loc else r_loc
        label = "LOCAL DO CRIME" if loc == target_loc else "ÚLTIMO MARCO CONHECIDO"
        if ":" in target_loc:
            try:
                f_path, l_num = target_loc.rsplit(':', 1)
                print(self.get_code_context(f_path, l_num, window=3, title=label))
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] get_tag: {e}")
                print(f"  {self.ylw}⚠️  Falha na leitura física de: {target_loc}{self.reset}")
        else:
            print(f"  {self.gray}Ponto de ruptura puramente nativo (sem rastro de código disponível).{self.reset}")
        if frames:
            print(f"\n{self.cyan}■ CADEIA DE ENVOLVIMENTO (ANATOMIA DA QUEDA):{self.reset}")
            for idx, (func_name, frame_loc) in enumerate(frames):
                f_color = self.grn if any(x in frame_loc.lower() for x in ["src", "doxoade", self.root.lower()]) else self.gray
                print(f"    {self.gray}[{idx}]{self.reset} {f_color}↳ {func_name:<25}{self.reset} {self.gray}({os.path.basename(frame_loc)}){self.reset}")
        leaks = re.findall(r"TAG_LEAK:\s*(.*)", nx)
        if leaks:
            print(f"\n{self.ylw}■ VAZAMENTOS DE MEMÓRIA (DETECTOR HADES):{self.reset}")
            for l in leaks:
                print(f"   ⚠️ {l}")
        print(f"\n{color}" + "─" * 80 + self.reset + "\n")
        return True
if __name__ == "__main__":
    if sys.platform == 'win32':
        import io; sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')
        os.system('')
    raw = sys.stdin.read()
    if raw:
        f = SoteriaForensic()
        if not f.process_pipe(raw): sys.stdout.write(raw)
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/diagnostic/soteria/src/soteria_core.c`
- **Complexity:** 14 | **Status:** stable_c_cpp
- **Functions:** soteria_init, soteria_auto_ignite, ENCERRAMENTO, soteria_dispatch, HANDLER, soteria_exception_handler, soteria_io_trace, especial, HARDWARE, soteria_print_raw, setup_stack_overflow_handler

```c
#define SOTERIA_CORE
#include "../include/soteria.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <signal.h>
#include <setjmp.h>
#include <windows.h>
#include <psapi.h>
#include <dbghelp.h>
#ifdef _MSC_VER
extern __declspec(thread) char g_last_loc[256];
#else
extern __thread char g_last_loc[256];
#endif
static volatile long g_panic_lock = 0;
static char g_command_line[512] = "doxoade_task";
jmp_buf g_stack_overflow_jmpbuf;
volatile sig_atomic_t g_stack_overflow_caught = 0;
extern volatile LONG g_race_count;
extern void soteria_dump_leaks(void);
extern void soteria_dump_leaks_silent(void);
extern void soteria_dump_arena_inventory(void);
extern void soteria_dump_stack_trace(void);
extern void soteria_calibrate_stack(void);
static void soteria_on_exit(void);
static void setup_stack_overflow_handler(void);
static void soteria_signal_handler(int sig);
LONG WINAPI soteria_exception_handler(struct _EXCEPTION_POINTERS *info);
void soteria_dump_hardware_state(void) {
    unsigned long long r_ax, r_bx, r_cx, r_dx, r_sp, r_ip;
    __asm__ volatile (
        "movq %%rax, %0\n\t"
        "movq %%rbx, %1\n\t"
        "movq %%rcx, %2\n\t"
        "movq %%rdx, %3\n\t"
        "movq %%rsp, %4\n\t"
        "leaq (%%rip), %5\n\t"
        : "=r"(r_ax), "=r"(r_bx), "=r"(r_cx),
          "=r"(r_dx), "=r"(r_sp), "=r"(r_ip)
    );
    char h_buf[512];
    snprintf(h_buf, 511,
        "TAG_REG_RAX: 0x%llx\nTAG_REG_RBX: 0x%llx\nTAG_REG_RCX: 0x%llx\n"
        "TAG_REG_RDX: 0x%llx\nTAG_REG_RSP: 0x%llx\nTAG_REG_RIP: 0x%llx\n",
        r_ax, r_bx, r_cx, r_dx, r_sp, r_ip);
    soteria_print_raw(h_buf);
}
static void soteria_signal_handler(int sig) {
    if (sig == SIGSEGV || sig == SIGABRT) {
        soteria_print_raw("\n@SOTERIA_BEGIN@\n");
        soteria_print_raw("TAG_LEVEL: FATAL\n");
        soteria_print_raw("TAG_MOTIVO: STACK_OVERFLOW\n");
        soteria_print_raw("TAG_DETAIL: A pilha de execução foi exaurida.\n");
        char sig_buf[64];
        snprintf(sig_buf, 63, "TAG_SIGNAL: %d\n", sig);
        soteria_print_raw(sig_buf);
        soteria_dump_hardware_state();
        soteria_print_raw("@SOTERIA_END@\n");
        fflush(stdout);
        if (g_stack_overflow_caught) {
            longjmp(g_stack_overflow_jmpbuf, 1);
        }
        TerminateProcess(GetCurrentProcess(), sig);
    }
}
static void soteria_on_exit(void) {
    if (g_panic_lock == 0) {
        soteria_dump_leaks_silent();
        if (g_race_count > 0) {
            char race_buf[256];
            snprintf(race_buf, 255,
                "\n[RESUMO] %ld race conditions detectadas "
                "(log: .doxoade/metalcraft/logs/race_conditions.log)\n",
                (long)g_race_count);
            soteria_print_raw(race_buf);
        }
        setvbuf(stdout, NULL, _IONBF, 0);
        soteria_print_raw("\n@SOTERIA_BEGIN@\n");
        soteria_print_raw("TAG_LEVEL: EXIT_LOG\n");
        char cmd_buf[512];
        snprintf(cmd_buf, 511, "TAG_COMMAND: %s\n", g_command_line);
        soteria_print_raw(cmd_buf);
        char loc_buf[256];
        snprintf(loc_buf, 255, "TAG_RASTRO_LOC: %s\n", g_last_loc);
        soteria_print_raw(loc_buf);
        soteria_print_raw("@SOTERIA_END@\n");
        fflush(stdout);
    }
}
static void setup_stack_overflow_handler(void) {
    ULONG guarantee = 0x10000; 
    SetThreadStackGuarantee(&guarantee);
}
void soteria_init(int argc, char **argv) {
    (void)argc; (void)argv;
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stderr, NULL, _IONBF, 0);
    soteria_calibrate_stack();
    const char *cmd = GetCommandLineA();
    if (cmd) strncpy(g_command_line, cmd, 511);
    signal(SIGSEGV, soteria_signal_handler);
    signal(SIGABRT, soteria_signal_handler);
    setup_stack_overflow_handler();
    SymSetOptions(SYMOPT_LOAD_LINES | SYMOPT_UNDNAME | SYMOPT_DEFERRED_LOADS);
    SymInitialize(GetCurrentProcess(), NULL, TRUE);
    AddVectoredExceptionHandler(1,
        (PVECTORED_EXCEPTION_HANDLER)soteria_exception_handler);
    atexit(soteria_on_exit);
}
LONG WINAPI soteria_exception_handler(struct _EXCEPTION_POINTERS *info) {
    PEXCEPTION_RECORD rec = info->ExceptionRecord;
    if (rec->ExceptionCode == 0xC00000FD) {
        soteria_print_raw("\n@SOTERIA_BEGIN@\n");
        soteria_print_raw("TAG_LEVEL: FATAL\n");
        soteria_print_raw("TAG_MOTIVO: STACK_OVERFLOW\n");
        soteria_print_raw("TAG_DETAIL: A pilha de execução foi exaurida.\n");
        soteria_dump_hardware_state();
        soteria_print_raw("@SOTERIA_END@\n");
        fflush(stdout);
        TerminateProcess(GetCurrentProcess(), 0xC00000FD);
        return EXCEPTION_EXECUTE_HANDLER;
    }
    if (InterlockedExchange(&g_panic_lock, 1) == 1)
        return EXCEPTION_EXECUTE_HANDLER;
    char pid_buf[64];
    snprintf(pid_buf, 63, "TAG_PID: %lu\n", GetCurrentProcessId());
    soteria_print_raw(pid_buf);
    soteria_print_raw("TAG_MOTIVO: CRITICAL_HARDWARE_EXCEPTION\n");
    char fault_buf[128];
    snprintf(fault_buf, 127, "TAG_FAULT_ADDR: 0x%p\nTAG_MOTIVO_HEX: 0x%lx\n",
             (void *)rec->ExceptionAddress, rec->ExceptionCode);
    soteria_print_raw(fault_buf);
    if (rec->ExceptionCode == 0xc0000005)
        soteria_print_raw("TAG_DETAIL: Access Violation (Ponteiro Nulo ou Escrita Proibida)\n");
    else if (rec->ExceptionCode == 0xC0000409)
        soteria_print_raw("TAG_DETAIL: Stack Buffer Overrun (Stack Smashing detectado)\n");
    else if (rec->ExceptionCode == 0xc0000374)
        soteria_print_raw("TAG_DETAIL: Heap Corruption (Erro critico no gerenciador de memoria)\n");
    soteria_dump_hardware_state();
    soteria_dump_arena_inventory();
    soteria_dump_stack_trace();
    soteria_print_raw("@SOTERIA_END@\n");
    fflush(stdout);
    Sleep(100);
    TerminateProcess(GetCurrentProcess(), rec->ExceptionCode);
    return EXCEPTION_EXECUTE_HANDLER;
}
void soteria_print_raw(const char *msg) {
    HANDLE hOut = GetStdHandle(STD_OUTPUT_HANDLE);
    if (hOut != INVALID_HANDLE_VALUE) {
        DWORD written;
        WriteFile(hOut, msg, (DWORD)strlen(msg), &written, NULL);
    }
}
void soteria_io_trace(const char *op, const char *payload,
                      const char *file, int line) {
    char buf[1024];
    snprintf(buf, 1023, "TAG_IO_EVENT: %s | Data: \"%.48s\" | Loc: %s:%d\n",
             op, (payload ? payload : "N/A"), file, line);
    soteria_print_raw(buf);
}
void soteria_dispatch(soteria_level_t level, soteria_err_t reason,
                      const char *context, const char *detail,
                      const char *file, int line, const char *func) {
    if (InterlockedExchange(&g_panic_lock, 1) == 1) return;
    soteria_print_raw("\n@SOTERIA_BEGIN@\n");
    soteria_dump_hardware_state();
    char meta[512];
    snprintf(meta, 511,
        "TAG_LEVEL: %s\nTAG_MOTIVO: %s\nTAG_DETAIL: %s\n"
        "TAG_RASTRO_LOC: %s:%d\nTAG_CONTEXTO: %s\n",
        (level == SOTERIA_FATAL ? "FATAL" : "WARN"),
        context, detail, file, line, func);
    soteria_print_raw(meta);
    soteria_dump_arena_inventory();
    soteria_dump_stack_trace();
    soteria_print_raw("@SOTERIA_END@\n");
    fflush(stdout);
    if (level == SOTERIA_FATAL) {
        Sleep(200);
        TerminateProcess(GetCurrentProcess(), 1);
    }
    InterlockedExchange(&g_panic_lock, 0);
}
__attribute__((constructor)) void soteria_auto_ignite(void) {
    soteria_init(0, NULL);
}
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/diagnostic/soteria/src/soteria_mem.c`
- **Complexity:** 29 | **Status:** stable_c_cpp
- **Functions:** soteria_free_ext, soteria_free, soteria_validate, _mem_unlock, soteria_arena_report_alloc, soteria_dump_arena_inventory, _mem_lock, soteria_dump_leaks, soteria_on_exit, PROBE

```c
#define SOTERIA_CORE
#include "../include/soteria.h"
#include <string.h>
#include <stdio.h>
#include <stdint.h>
#include <windows.h>
#define NEXUS_CANARY    0x4E455855534F4144ULL
#define GUARD_SIZE      16
#define MAX_MEM_RECORDS 4096
#define MAX_ARENA_LOG   64
#ifdef _WIN32
#define GET_TIME_US() ({                                        \
    LARGE_INTEGER freq, count;                                  \
    QueryPerformanceFrequency(&freq);                           \
    QueryPerformanceCounter(&count);                            \
    (uint64_t)(count.QuadPart * 1000000 / freq.QuadPart);       \
})
#else
#include <sys/time.h>
#define GET_TIME_US() ({                                        \
    struct timeval tv;                                          \
    gettimeofday(&tv, NULL);                                    \
    (uint64_t)(tv.tv_sec * 1000000 + tv.tv_usec);              \
})
#endif
typedef struct {
    void       *user_ptr;
    void       *real_ptr;
    size_t      user_size;
    int         origin;
    const char *file;
    int         line;
    int         is_live;
} mem_rec_t;
typedef struct {
    char   type[32];
    size_t size;
} arena_snapshot_t;
static mem_rec_t       g_mem_db[MAX_MEM_RECORDS];
static int             g_mem_ptr = 0;
static arena_snapshot_t g_arena_log[MAX_ARENA_LOG];
static int             g_arena_idx = 0;
static volatile long   g_mem_lock = 0;
volatile LONG g_race_count = 0;
static void _mem_lock(void)   { while (InterlockedExchange(&g_mem_lock, 1)); }
static void _mem_unlock(void) { InterlockedExchange(&g_mem_lock, 0); }
static void soteria_arena_report_alloc(const char *arena_name,
                                       const char *obj_type, size_t size);
void *soteria_malloc_ext(size_t size, int origin,
                         const char *file, int line) {
    size_t total_size = size + (GUARD_SIZE * 2);
    unsigned char *real_p = (unsigned char *)(malloc)(total_size);
    if (!real_p) return NULL;
    *(unsigned long long *)real_p = NEXUS_CANARY;
    *(unsigned long long *)(real_p + GUARD_SIZE + size) = NEXUS_CANARY;
    void *user_p = (void *)(real_p + GUARD_SIZE);
    _mem_lock();
    if (g_mem_ptr < MAX_MEM_RECORDS) {
        g_mem_db[g_mem_ptr++] = (mem_rec_t){
            user_p, real_p, size, origin, file, line, 1
        };
    }
    _mem_unlock();
    soteria_arena_report_alloc("Hades_Arena",
        (origin == 2 ? "PyMem_Block" : "C_Malloc_Block"), size);
    return user_p;
}
void soteria_free_ext(void *ptr, int current_origin,
                      const char *file, int line) {
    if (!ptr) return;
    _mem_lock();
    for (int i = 0; i < g_mem_ptr; i++) {
        if (g_mem_db[i].user_ptr != ptr) continue;
        if (!g_mem_db[i].is_live) {
            _mem_unlock();
            soteria_dispatch(SOTERIA_FATAL, SOT_ERR_MEM, "DOUBLE_FREE",
                "Tentativa de liberar memoria ja desalocada.",
                file, line, "Free");
            return;
        }
        if (g_mem_db[i].origin != current_origin) {
            char detail[128];
            snprintf(detail, 127, "Conflito: Alocado via %s, liberado via %s.",
                (g_mem_db[i].origin == 2 ? "PyMem" : "Malloc"),
                (current_origin == 2 ? "PyMem" : "Malloc"));
            _mem_unlock();
            soteria_dispatch(SOTERIA_FATAL, SOT_ERR_MEM,
                "MIXED_ALLOCATOR_USAGE", detail, file, line, "Free");
            return;
        }
        unsigned char *rp = (unsigned char *)g_mem_db[i].real_ptr;
        size_t sz = g_mem_db[i].user_size;
        unsigned long long *canary_start = (unsigned long long *)rp;
        unsigned long long *canary_end   = (unsigned long long *)(rp + GUARD_SIZE + sz);
        if (*canary_start != NEXUS_CANARY || *canary_end != NEXUS_CANARY) {
            g_mem_db[i].is_live = 0;
            _mem_unlock();
            soteria_dispatch(SOTERIA_FATAL, SOT_ERR_MEM, "SILENT_CORRUPTION",
                "Canario corrompido detectado no momento do free! "
                "Overflow ocorreu durante uso.",
                file, line, "Free");
            return;
        }
        g_mem_db[i].is_live = 0;
        void *real_p = g_mem_db[i].real_ptr;
        _mem_unlock();
        memset(ptr, 0xDE, sz);
        (free)(real_p);
        return;
    }
    _mem_unlock();
    soteria_dispatch(SOTERIA_FATAL, SOT_ERR_MEM, "INVALID_FREE",
        "O endereco nao foi retornado por um alocador rastreado.",
        file, line, "Free");
}
void soteria_validate(void *ptr, const char *file, int line) {
    if (!ptr) {
        soteria_dispatch(SOTERIA_FATAL, SOT_ERR_MEM, "NULL_POINTER",
            "Tentativa de usar ponteiro NULO.", file, line, "Validate");
        return;
    }
    _mem_lock();
    for (int i = 0; i < g_mem_ptr; i++) {
        if (g_mem_db[i].user_ptr != ptr || !g_mem_db[i].is_live) continue;
        unsigned char *rp = (unsigned char *)g_mem_db[i].real_ptr;
        unsigned long long *cs = (unsigned long long *)rp;
        unsigned long long *ce = (unsigned long long *)(rp + GUARD_SIZE + g_mem_db[i].user_size);
        if (*cs != NEXUS_CANARY) {
            _mem_unlock();
            soteria_dispatch(SOTERIA_FATAL, SOT_ERR_MEM, "SILENT_CORRUPTION",
                "Canario INICIAL corrompido! Buffer overflow retrogrado.",
                file, line, "Validate");
            return;
        }
        if (*ce != NEXUS_CANARY) {
            _mem_unlock();
            soteria_dispatch(SOTERIA_FATAL, SOT_ERR_MEM, "SILENT_CORRUPTION",
                "Canario FINAL corrompido! Buffer overflow frontal.",
                file, line, "Validate");
            return;
        }
        int stack_anchor;
        uintptr_t current_rsp = (uintptr_t)&stack_anchor;
        uintptr_t target = (uintptr_t)ptr;
        long long diff = (long long)(target - current_rsp);
        if (diff > -2097152 && diff < 2097152 && target > current_rsp) {
            _mem_unlock();
            soteria_dispatch(SOTERIA_FATAL, SOT_ERR_LOGIC, "DANGLING_STACK",
                "Variavel de funcao ja encerrada sendo acessada.",
                file, line, "Validate");
            return;
        }
        _mem_unlock();
        return;
    }
    _mem_unlock();
    soteria_dispatch(SOTERIA_WARN, SOT_ERR_MEM, "UNKNOWN_POINTER",
        "Ponteiro nao rastreado pela Arena Hades.", file, line, "Validate");
}
void soteria_dump_leaks(void) {
    _mem_lock();
    int leaks = 0;
    size_t total_bytes = 0;
    soteria_print_raw("\n@SOTERIA_BEGIN@\nTAG_MOTIVO: MEMORY_LEAK_REPORT\n");
    for (int i = 0; i < g_mem_ptr; i++) {
        if (g_mem_db[i].is_live) {
            char buf[256];
            snprintf(buf, 255, "TAG_LEAK_ENTRY: %s:%d | %zu bytes | Type: %d\n",
                g_mem_db[i].file, g_mem_db[i].line,
                g_mem_db[i].user_size, g_mem_db[i].origin);
            soteria_print_raw(buf);
            leaks++;
            total_bytes += g_mem_db[i].user_size;
        }
    }
    if (leaks > 0) {
        char summary[128];
        snprintf(summary, 127,
            "TAG_DETAIL: Detectados %d vazamentos (%zu bytes).\n",
            leaks, total_bytes);
        soteria_print_raw(summary);
    }
    soteria_print_raw("@SOTERIA_END@\n");
    _mem_unlock();
}
void soteria_dump_leaks_silent(void) {
    _mem_lock();
    int leaks = 0;
    size_t total_bytes = 0;
    for (int i = 0; i < g_mem_ptr; i++) {
        if (g_mem_db[i].is_live) {
            leaks++;
            total_bytes += g_mem_db[i].user_size;
        }
    }
    _mem_unlock();
    if (leaks > 0) {
        FILE *log_file = fopen(".doxoade/metalcraft/logs/leaks.log", "a");
        if (log_file) {
            fprintf(log_file,
                "[EXIT_NORMAL] %d allocations pendentes (%zu bytes) — "
                "não é leak em exit normal, o SO libera ao terminar.\n",
                leaks, total_bytes);
            fclose(log_file);
        }
    }
}
static void soteria_arena_report_alloc(const char *arena_name,
                                       const char *obj_type, size_t size) {
    (void)arena_name;
    _mem_lock();
    strncpy(g_arena_log[g_arena_idx].type, obj_type, 31);
    g_arena_log[g_arena_idx].type[31] = '\0';
    g_arena_log[g_arena_idx].size = size;
    g_arena_idx = (g_arena_idx + 1) % MAX_ARENA_LOG;
    _mem_unlock();
}
void soteria_dump_arena_inventory(void) {
    char buf[256];
    for (int i = 0; i < MAX_ARENA_LOG; i++) {
        if (g_arena_log[i].size > 0) {
            snprintf(buf, 255, "TAG_ARENA_OBJ: %s | %zu bytes\n",
                g_arena_log[i].type, g_arena_log[i].size);
            soteria_print_raw(buf);
        }
    }
}
void soteria_access_probe(void *addr, const char *file, int line, int is_write) {
    static volatile long long g_last_access_time  = 0;
    static void *volatile     g_last_access_addr  = NULL;
    static volatile LONG      g_last_access_write = 0;
    static volatile LONG      g_displayed_count   = 0;
    #define MAX_DISPLAY 5
    if (!addr) {
        soteria_dispatch(SOTERIA_FATAL, SOT_ERR_MEM, "NULL_POINTER",
            "Tentativa de acessar endereco NULO.", file, line, "AccessProbe");
        return;
    }
    long long current_time = (long long)GET_TIME_US();
    void *prev_addr = InterlockedExchangePointer(
        (void *volatile *)&g_last_access_addr, addr);
    long long prev_time = InterlockedExchange64(
        &g_last_access_time, current_time);
    int prev_write = (int)InterlockedExchange(
        &g_last_access_write, (LONG)is_write);
    if (prev_addr == addr && (current_time - prev_time) < 100) {
        long count     = InterlockedIncrement(&g_race_count);
        long displayed = InterlockedIncrement(&g_displayed_count);
        char log_buf[512];
        snprintf(log_buf, 511,
            "[%ld] RACE: addr=%p write=%d prev_write=%d delta=%lldus loc=%s:%d\n",
            count, addr, is_write, prev_write,
            current_time - prev_time, file, line);
        FILE *log_file = fopen(".doxoade/metalcraft/logs/race_conditions.log", "a");
        if (log_file) {
            fprintf(log_file, "%s", log_buf);
            fclose(log_file);
        }
        if (displayed <= MAX_DISPLAY) {
            char detail[256];
            snprintf(detail, 255,
                "Acesso concorrente: addr=%p, write=%d, prev_write=%d, delta=%lldus",
                addr, is_write, prev_write, current_time - prev_time);
            soteria_dispatch(SOTERIA_WARN, SOT_ERR_LOGIC, "CONCURRENCY_HAZARD",
                detail, file, line, "AccessProbe");
        }
    }
}
void *soteria_malloc(size_t size, const char *file, int line) {
    return soteria_malloc_ext(size, 1, file, line);
}
void soteria_free(void *ptr, const char *file, int line) {
    soteria_free_ext(ptr, 1, file, line);
}
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/diagnostic/soteria/src/soteria_trace.c`
- **Complexity:** 11 | **Status:** stable_c_cpp
- **Functions:** limite, soteria_mark, soteria_dump_stack_trace, soteria_calibrate_stack, soteria_push, soteria_mark_var

```c
#define SOTERIA_CORE
#include "../include/soteria.h"
#include <stdio.h>
#include <string.h>
#include <windows.h>
#ifdef _MSC_VER
    static __declspec(thread) const char* g_n_stack[16];
    static __declspec(thread) const char* g_n_files[16];
    static __declspec(thread) int         g_n_lines[16];
    static __declspec(thread) int         g_s_ptr = 0;
    __declspec(thread) char g_last_loc[256] = "N/A";
    static __declspec(thread) char g_last_var_val[128] = "N/A";
#else
    static __thread const char* g_n_stack[16];
    static __thread const char* g_n_files[16];
    static __thread int         g_n_lines[16];
    static __thread int         g_s_ptr = 0;
    __thread char g_last_loc[256] = "N/A";
    static __thread char g_last_var_val[128] = "N/A";
#endif
void soteria_mark_var(const char* var_name, long long value, const char* file, int line) {
    snprintf(g_last_var_val, 127, "%s = %lld (0x%llx)", var_name, value, value);
    snprintf(g_last_loc, 255, "%s:%d", file, line);
}
static uintptr_t g_stack_base = 0;
static uintptr_t g_stack_limit = 0;
void soteria_calibrate_stack(void) {
    int anchor;
    g_stack_base = (uintptr_t)&anchor;
    g_stack_limit = g_stack_base - (1024 * 1024 - 64 * 1024);
}
void soteria_push(const char* func, const char* file, int line) {
#ifdef _MSC_VER
    static __declspec(thread) int in_soteria = 0;
#else
    static __thread int in_soteria = 0;
#endif
    if (in_soteria) return;
    in_soteria = 1;
    if (g_stack_base != 0) {
        int probe_var;
        uintptr_t current_sp = (uintptr_t)&probe_var;
        if (current_sp < g_stack_limit + (128 * 1024)) { 
            char detail[256];
            snprintf(detail, 255, 
                "Stack probe critico: SP=0x%llx, Base=0x%llx, Limite=0x%llx, Uso=%lluKB. "
                "Funcao '%s' em %s:%d pode causar stack overflow.",
                (unsigned long long)current_sp,
                (unsigned long long)g_stack_base,
                (unsigned long long)g_stack_limit,
                (unsigned long long)((g_stack_base - current_sp) / 1024),
                func, file, line);
            soteria_print_raw("\n@SOTERIA_BEGIN@\n");
            soteria_print_raw("TAG_LEVEL: FATAL\n");
            soteria_print_raw("TAG_MOTIVO: STACK_OVERFLOW_IMMINENT\n");
            char detail_tag[512];
            snprintf(detail_tag, 511, "TAG_DETAIL: %s\n", detail);
            soteria_print_raw(detail_tag);
            char loc_tag[256];
            snprintf(loc_tag, 255, "TAG_RASTRO_LOC: %s:%d\n", file, line);
            soteria_print_raw(loc_tag);
            if (g_s_ptr > 0) {
                for (int i = g_s_ptr - 1; i >= 0; i--) {
                    char frame_tag[512];
                    snprintf(frame_tag, 511, "TAG_FRAME: %d | %s | %s:%d\n", 
                             i, g_n_stack[i], g_n_files[i], g_n_lines[i]);
                    soteria_print_raw(frame_tag);
                }
            }
            soteria_print_raw("@SOTERIA_END@\n");
            fflush(stdout);
            TerminateProcess(GetCurrentProcess(), 0xC00000FD);
        }
    }
    if (g_s_ptr < 16) {
        g_n_stack[g_s_ptr] = func;
        g_n_files[g_s_ptr] = file;
        g_n_lines[g_s_ptr] = line;
        g_s_ptr++;
    }
    in_soteria = 0;
}
void soteria_mark(const char* msg, const char* file, int line) {
    if (!file) return;
    snprintf(g_last_loc, 255, "%s:%d", file, line);
}
void soteria_dump_stack_trace() {
    if (g_s_ptr > 0) {
        for (int i = g_s_ptr - 1; i >= 0; i--) {
            fprintf(stdout, "TAG_FRAME: %d | %s | %s:%d\n", i, g_n_stack[i], g_n_files[i], g_n_lines[i]);
            if (i == g_s_ptr - 1 && strcmp(g_last_var_val, "N/A") != 0) {
                fprintf(stdout, "TAG_FRAME_VAR_%d: %s\n", i, g_last_var_val);
            }
        }
    }
}
```

### ⚡ [Hades] `doxoade/tools/vulcan/diagnostic/soteria_diagnose.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** __init__, log, audit_scribe, audit_lazarus_path, audit_oom_metrics

```python
# -*- coding: utf-8 -*-
import json, difflib
from pathlib import Path
from datetime import datetime
ARTIFACT_DIR = Path(".doxoade/artifacts/audit_rescue")
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = Path(".doxoade/logs/soteria_rescue.log")
class NexusAudit:
    def __init__(self):
        self.reset = "\033[0m"; self.red = "\033[1;31m"; self.grn = "\033[1;32m"; self.ylw = "\033[1;33m"
    def log(self, status, msg, evidence=None):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] [{status}] {msg}\n")
            if evidence: f.write(f"--- EVIDÊNCIA ---\n{evidence}\n-----------------\n")
        color = self.grn if status == "OK" else self.red if status == "FAIL" else self.ylw
        print(f"{color}[{status}]{self.reset} {msg}")
    def audit_scribe(self):
        print(f"\n{self.ylw}🧪 [FASE 1] Auditoria de Vacinação (Scribe){self.reset}")
        from doxoade.tools.vulcan.diagnostic.soteria.scribe import SoteriaScribe
        scribe = SoteriaScribe()
        test_code = "void test_func() {\n    int *ptr = malloc(100);\n    *ptr = 10;\n    exit(1);\n}"
        vacinado = scribe.instrument_code(test_code, "audit_sample.c")
        (ARTIFACT_DIR / "audit_sample_vacinado.c").write_text(vacinado)
        v_count = vacinado.count("SOTERIA_ENTER")
        m_count = vacinado.count("soteria_mark")
        if m_count > 0:
            self.log("OK", f"Marcos injetados: {m_count}. Artefato salvo em {ARTIFACT_DIR}/audit_sample_vacinado.c")
        else:
            diff = "".join(difflib.unified_diff(test_code.splitlines(1), vacinado.splitlines(1)))
            self.log("FAIL", "Scribe ignorou as linhas de risco.", f"CÓDIGO ORIGINAL:\n{test_code}\n\nDIFF GERADO:\n{diff}")
            print(f"      {self.red}DEBUG: Regex de Risco usada: {scribe.risk_regex.pattern}{self.reset}")
    def audit_lazarus_path(self):
        print(f"\n{self.ylw}🧪 [FASE 2] Auditoria de Triangulação (Rescue){self.reset}")
        from doxoade.rescue import analyze_crash
        path_sujo = "C:\\Users\\Doxo\\Project\\src\\main.c:120"
        mock_log = f"@SOTERIA_BEGIN@\nTAG_RASTRO_LOC: {path_sujo}\n@SOTERIA_END@"
        dossier = analyze_crash(mock_log, exit_code=1)
        (ARTIFACT_DIR / "mock_dossier.json").write_text(json.dumps(dossier, indent=2))
        if dossier['file'] == "main.c" or "src/main.c" in dossier['file']:
            self.log("OK", f"Caminho Windows resolvido: {dossier['file']} L{dossier['line']}")
        else:
            self.log("FAIL", "Corrupção de caminho detectada.", f"Entrada: {path_sujo}\nResultado no Dossiê: {dossier['file']}")
    def audit_oom_metrics(self):
        print(f"\n{self.ylw}🧪 [FASE 3] Auditoria de Métricas (OOM TNSE){self.reset}")
        from doxoade.rescue import analyze_crash
        oom_log = "TAG_DETAIL: OOM: Pedido 1048576 bytes, restam 933104\n@NEXUS_END@"
        dossier = analyze_crash(oom_log, exit_code=1)
        if "115,472" in dossier['explanation'] or "115472" in dossier['explanation']:
            self.log("OK", "Cálculo de déficit de Arena validado.")
        else:
            self.log("FAIL", "Falha ao extrair/calcular métricas de OOM.", f"Explicação gerada: {dossier['explanation']}")
if __name__ == "__main__":
    audit = NexusAudit()
    audit.audit_scribe()
    audit.audit_lazarus_path()
    audit.audit_oom_metrics()
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/embedded_lazy.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** _make_vulcan_callback, install, uninstall, is_lazy, force_load, __init__, create_module, exec_module, _cb

```python
from __future__ import annotations
import importlib.abc
import importlib.util
import sys
import threading
from pathlib import Path
from typing import Callable, Optional, Union
class _PostExecLoader(importlib.abc.Loader):
    def __init__(self, inner: importlib.abc.Loader, callback: Callable) -> None:
        self._inner = inner
        self._cb = callback
        self._cb_done = False
        self._lock = threading.Lock()
    def create_module(self, spec):
        return self._inner.create_module(spec)
    def exec_module(self, module) -> None:
        self._inner.exec_module(module)
        with self._lock:
            if not self._cb_done:
                self._cb_done = True
                try:
                    self._cb(module)
                except Exception:
                    pass
def _make_vulcan_callback(project_root: str) -> Callable:
    def _cb(_module) -> None:
        try:
            from doxoade.tools.vulcan import meta_finder
            if meta_finder._VULCAN_FINDER_INSTANCE is None:
                meta_finder.install(project_root)
        except Exception:
            pass
    return _cb
def install(project_root: Optional[Union[str, Path]]=None, *, install_vulcan: bool=True) -> bool:
    if 'doxoade' in sys.modules:
        return False
    spec = importlib.util.find_spec('doxoade')
    if spec is None or spec.loader is None:
        raise ImportError("[EmbeddedDoxoadeLazy] 'doxoade' não encontrado. Verifique se o pacote está instalado ou no sys.path do projeto host.")
    loader = spec.loader
    if install_vulcan and project_root is not None:
        root_str = str(Path(project_root).resolve() if not Path(project_root).is_dir() else Path(project_root).resolve())
        loader = _PostExecLoader(loader, _make_vulcan_callback(root_str))
    if not hasattr(loader, 'exec_module'):
        raise ImportError("[EmbeddedDoxoadeLazy] O loader de 'doxoade' não suporta exec_module — lazy loading não é possível para extensões C puras.")
    spec.loader = importlib.util.LazyLoader(loader)
    module = importlib.util.module_from_spec(spec)
    sys.modules['doxoade'] = module
    spec.loader.exec_module(module)
    return True
def uninstall() -> bool:
    if not is_lazy():
        return False
    sys.modules.pop('doxoade', None)
    return True
def is_lazy() -> bool:
    mod = sys.modules.get('doxoade')
    if mod is None:
        return False
    return type(mod).__name__ == '_LazyModule'
def force_load() -> None:
    mod = sys.modules.get('doxoade')
    if mod is None or not is_lazy():
        return
    try:
        _ = mod._embedded_lazy_force_trigger
    except AttributeError:
        pass
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/environment.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** __init__, _setup_structure, purge_unstable, _safe_rmtree, _onerror

```python
import shutil
import os
import stat
import time
from pathlib import Path
class VulcanEnvironment:
    def __init__(self, project_root):
        self.root = Path(project_root)
        self.work_dir = self.root / '.doxoade' / 'vulcan'
        self.foundry = self.work_dir / 'foundry'
        self.bin_dir = self.work_dir / 'bin'
        self.opt_dir = self.work_dir / 'opt_py'
        self.lib_dir = self.work_dir / 'lib_bin'
        self.logs = self.work_dir / 'audit.log'
        self.staging = self.work_dir / 'staging'
        self._setup_structure()
    def _setup_structure(self):
        for folder in [self.foundry, self.bin_dir, self.staging, self.lib_dir, self.opt_dir]:
            folder.mkdir(parents=True, exist_ok=True)
        init_file = self.work_dir / '__init__.py'
        if not init_file.exists():
            init_file.write_text("
    def purge_unstable(self):
        for target in [self.foundry, self.bin_dir, self.lib_dir, self.opt_dir]:
            if target.exists():
                self._safe_rmtree(target)
        self._setup_structure()
    @staticmethod
    def _safe_rmtree(target: Path) -> None:
        def _onerror(func, path, _exc_info):
            try:
                os.chmod(path, stat.S_IWRITE)
                func(path)
            except Exception:
                return
        try:
            shutil.rmtree(target, onerror=_onerror)
            return
        except Exception:
            pass
        try:
            suffix = int(time.time())
            parked = target.with_name(f'{target.name}.purge_pending_{suffix}')
            if parked.exists():
                shutil.rmtree(parked, ignore_errors=True)
            target.rename(parked)
        except Exception:
            return
    purge_all = purge_unstable
vulcan_env = None
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/forge.py`
- **Complexity:** 185 | **Status:** stable
- **Functions:** enrich_pyx, _strip_pyx_source, assess_file_for_vulcan, transform_to_optimized_pyx, __init__, visit_Constant, visit_BinOp, visit_Call, visit_Attribute, visit_Return, get_purity_report, __init__, visit_FunctionDef, __init__, visit_Call, __init__, _sanitize_identifier, _is_blacklisted, visit_Import, visit_ImportFrom, visit_arg, visit_Attribute, visit_Assign, visit_AugAssign, visit_Name, visit_AnnAssign, _transform_funcdef, visit_FunctionDef, visit_AsyncFunctionDef, generate_source, _optimize_branchless, _forge_node, _forge_function, _identify_hot_vars, is_self_referential, __init__, visit_For, visit_FunctionDef, get_cdef_block, _is_type_checking_test, _is_numeric_constant, _is_float_literal, visit_IfExp
- **⚠️ Technical Debt:** 0 tags, 4 ProDeNov violations

```python
import ast
import re
from pathlib import Path
from typing import Set
_BLACKLIST = frozenset({'click', 'rich', 'colorama', 'progressbar', 'prompt_toolkit', 'curses', 'ansi', 'ansitowin32', 'initialise', 'win32', 'winterm', '_winconsole', 'psutil', 'sqlite3', 'radon', 'pathspec', '__main__', 'doxcolors', 'termui'})
_CYTHON_RESERVED_IDENTIFIERS = frozenset({'include', 'cdef', 'cimport', 'cpdef', 'ctypedef', 'extern', 'gil', 'nogil', 'public', 'readonly'})
_SEMANTIC_COMMENT_PREFIXES = ('
_STUB_HEADER = """
class _Stub:
    def __getattr__(self, _): return _Stub()
    def __call__(self, *a, **kw): return _Stub()
import sys
import os
import datetime
import json
"""
NATIVE_KERNELS = {
    'nexus_raw_search', 'nexus_asm_vec_search', 'nexus_asm_cmov', 
    'nexus_asm_popcount', 'nexus_path_normalize', 'nexus_get_filename' }
NATIVE_RESERVED = {
    'nexus_asm_cmov', 'nexus_asm_popcount', 'nexus_asm_vec_search', 
    'nexus_asm_crc32', 'nexus_raw_search', 'nexus_path_normalize' }
def enrich_pyx(source_code):
    tree = ast.parse(source_code)
    enricher = SmartEnricher()
    enricher.visit(tree)
def _strip_pyx_source(code: str) -> str:
    lines_out = []
    for line in code.splitlines():
        stripped = line.strip()
        if any((stripped.startswith(p) for p in _SEMANTIC_COMMENT_PREFIXES)):
            lines_out.append(line)
        elif stripped.startswith('
            continue
        else:
            lines_out.append(line)
    result = '\n'.join(lines_out)
    result = _BLANK_RE.sub('\n\n', result)
    return result.strip() + '\n'
def assess_file_for_vulcan(file_path: str) -> tuple[bool, str, list[str]]:
    p = Path(file_path)
    if p.name in _SKIP_FILENAMES:
        return (False, 'Arquivo de entrada/namespace', [f"O arquivo {p.name} é reservado para o interpretador."])
    project_root = _find_project_root(str(p.parent)) if '_find_project_root' in globals() else None
    if project_root:
        blacklist = Path(project_root) / '.doxoade' / 'vulcan' / 'forge_blacklist.txt'
        if blacklist.exists():
            try:
                bl_entries = {
                    line.strip().replace('\\', '/')
                    for line in blacklist.read_text(encoding='utf-8').splitlines()
                    if line.strip() and not line.strip().startswith('
                }
                rel_path = str(p.relative_to(project_root)).replace('\\', '/')
                if rel_path in bl_entries:
                    return (False, 'Blacklist do projeto', [f"Arquivo excluído via forge_blacklist.txt: {rel_path}"])
            except Exception:
                pass
    try:
        source = p.read_text(encoding='utf-8', errors='ignore')
        tree = ast.parse(source)
    except Exception as e:
        return (False, 'Falha de AST', [str(e)])
    node_count = sum(1 for _ in ast.walk(tree))
    found_risky = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                mod = a.name.split('.')[0]
                if mod in _RISKY_IMPORTS: found_risky.append(mod)
        elif isinstance(node, ast.ImportFrom) and node.module:
            mod = node.module.split('.')[0]
            if mod in _RISKY_IMPORTS: found_risky.append(mod)
    found_risky = sorted(list(set(found_risky)))
    risky_hits = len(found_risky)
    if risky_hits >= 2 and node_count > 3000:
        return (False, 'ALTO RISCO ESTRUTURAL', [
            f"Densidade Lógica: {node_count} nodes (Limite para APIs sensíveis: 3000)",
            f"Vetores de Risco: {', '.join(found_risky)}",
            "Diagnóstico: Módulos que gerenciam processos ou threads (subprocess/threading) "
            "em arquivos grandes podem causar Deadlocks Nativo se vulcanizados."
        ])
    if node_count > 10000:
        return (False, 'COMPLEXIDADE EXTREMA', [f"O arquivo possui {node_count} nodes (Máximo: 10000)"])
    return (True, "Elegível", [])
class BodyPurityScanner(ast.NodeVisitor):
    def __init__(self):
        self.score = 100
        self.details = []
        self.c_calls = 0
        self.py_objs = 0
        self.is_pure_c = True
        self.forbidden_nodes = (
            ast.Dict, ast.List, ast.Set, ast.Str, ast.JoinedStr, 
            ast.Yield, ast.YieldFrom, ast.Await, ast.With,
            ast.Constant 
        )
    def visit_Constant(self, node):
        if isinstance(node.value, (str, bytes, dict, list, tuple)):
            self.is_pure_c = False
        self.generic_visit(node)
    def visit_BinOp(self, node):
        self.is_pure_c = False
        self.generic_visit(node)
    def visit_Call(self, node):
        self.is_pure_c = False
        func_name = ""
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        if func_name.startswith('nexus_'):
            self.c_calls += 1
            self.details.append(f"   [+] Kernel Nativo: {func_name} (Otimização Tier 1)")
        else:
            self.py_objs += 1
            self.score -= 5
            self.details.append(f"   [-] Chamada Python: {func_name} (Causa overhead de GIL)")
        self.generic_visit(node)
    def visit_Attribute(self, node):
        if node.attr == 'name' and isinstance(node.ctx, ast.Load):
            return ast.Call(
                func=ast.Name(id='nexus_get_filename', ctx=ast.Load()),
                args=[node.value],
                keywords=[]
            )
        return self.generic_visit(node)
    def visit_Return(self, node):
        if node.value is not None:
            self.is_pure_c = False
        self.generic_visit(node)
    def get_purity_report(self):
        bonus = self.c_calls * 10
        malus = self.py_objs * 5
        final_score = min(100, max(0, 50 + bonus - malus))
        rank = "LIXO"
        color = "\x1b[31m" 
        if self.score > 90: rank = "ADAMANTIUM"; color = "\x1b[35m" 
        elif self.score > 75: rank = "AÇO VALIRIANO"; color = "\x1b[34m" 
        elif self.score > 50: rank = "BRONZE"; color = "\x1b[33m" 
        return {
            'score': max(0, self.score),
            'rank': rank,
            'color': color,
            'details': self.details
        }
class VulcanAutoTyper(ast.NodeVisitor):
    def __init__(self, hot_names):
        self.suggestions = {} 
        self.hot_names = hot_names
    def visit_FunctionDef(self, node):
        args = {arg.arg for arg in node.args.args}
        if node.args.vararg: args.add(node.args.vararg.arg)
        if node.args.kwarg: args.add(node.args.kwarg.arg)
        existing_locals = set()
        for child in ast.walk(node):
            if isinstance(child, ast.Assign):
                for target in child.targets:
                    if isinstance(target, ast.Name):
                        existing_locals.add(target.id)
            elif isinstance(child, ast.AugAssign) and isinstance(child.target, ast.Name):
                existing_locals.add(child.target.id)
            elif isinstance(child, ast.For) and isinstance(child.target, ast.Name):
                existing_locals.add(child.target.id)
        promoted = {}
        for child in ast.walk(node):
            if isinstance(child, ast.For) and isinstance(child.target, ast.Name):
                var = child.target.id
                is_range = (isinstance(child.iter, ast.Call) and
                            getattr(child.iter.func, "id", "") == "range")
                if is_range and var not in args and var != "self":
                    if var not in promoted:
                        promoted[var] = "int"
            if isinstance(child, ast.Assign) and isinstance(child.value, ast.Constant):
                for target in child.targets:
                    if isinstance(target, ast.Name):
                        var = target.id
                        if var not in args and var != "self" and var not in promoted:
                            val = child.value.value
                            if isinstance(val, bool): continue
                            if isinstance(val, int) or var in self.hot_names:
                                promoted[var] = "long"
        plain_assigned = set()
        for child in ast.walk(node):
            if isinstance(child, ast.Assign):
                for target in child.targets:
                    if isinstance(target, ast.Name):
                        plain_assigned.add(target.id)
            elif isinstance(child, ast.AugAssign) and isinstance(child.target, ast.Name):
                plain_assigned.add(child.target.id)
        for_range_targets = set()
        for child in ast.walk(node):
            if isinstance(child, ast.For) and isinstance(child.target, ast.Name):
                if isinstance(child.iter, ast.Call) and getattr(child.iter.func, "id", "") == "range":
                    for_range_targets.add(child.target.id)
        final_promoted = {}
        for var, ctype in promoted.items():
            if var in plain_assigned and var not in for_range_targets:
                continue  
            final_promoted[var] = ctype
        self.suggestions[node.name] = final_promoted
        self.generic_visit(node)
class PurityMeter(ast.NodeVisitor):
    def __init__(self):
        self.py_calls = 0
        self.c_kernels = 0
    def visit_Call(self, node):
        name = ast.unparse(node.func)
        if 'nexus_' in name: self.c_kernels += 1
        else: self.py_calls += 1
        self.generic_visit(node)
class VulcanForge(ast.NodeTransformer):
    def __init__(self, target_path: str='', env_root: str = None):
        super().__init__()  
        self.original_imports: list = []
        self.blacklist: Set[str] = _BLACKLIST
        self._blacklisted_names: Set[str] = set()
        self._name_rewrites: list[dict[str, str]] = []
        self.target_path = target_path
        self._env_root = env_root
        self.blacklist = {'click', 'rich', 'colorama', 'progressbar', 'click_echo'}
        self.hot_names = {'n', 'i', 'j', 'k', 'idx', 'count', 'size', 'offset', 'delta', 'last_id', 'current_id', 'doc_id'}
    @staticmethod
    def _sanitize_identifier(name: str) -> str:
        if name in _CYTHON_RESERVED_IDENTIFIERS:
            return f'_{name}'
        return name
    def _is_blacklisted(self, module: str) -> bool:
        if not module:
            return False
        parts = module.replace('-', '_').split('.')
        return any((p in self.blacklist for p in parts))
    def visit_Import(self, node):
        kept = []
        for alias in node.names:
            root = alias.name.split('.')[0]
            if root in self.blacklist:
                self._blacklisted_names.add(alias.asname or root)
            else:
                kept.append(alias)
        if not kept:
            return None
        node.names = kept
        self.original_imports.append(ast.unparse(node))
        return node
    def visit_ImportFrom(self, node):
        if node.module == "__future__":
            return None
        if node.level and node.level > 0:
            try:
                p = Path(self.target_path).resolve()
                parts = list(p.parts)
                base_idx = None
                if "doxoade" in parts:
                    base_idx = parts.index("doxoade")
                if base_idx is None and self._env_root:
                    root_parts = list(Path(self._env_root).resolve().parts)
                    if root_parts and parts[:len(root_parts)] == root_parts:
                        base_idx = len(root_parts)
                if base_idx is None:
                    cur = p.parent
                    while cur != cur.parent:
                        if not (cur / "__init__.py").exists():
                            base_idx = len(list(cur.parts))
                            break
                        cur = cur.parent
                if base_idx is not None:
                    pkg_hierarchy = parts[base_idx:-1]
                    for _ in range(node.level - 1):
                        if pkg_hierarchy:
                            pkg_hierarchy.pop()
                    if pkg_hierarchy:
                        base_prefix = ".".join(pkg_hierarchy)
                        if node.module:
                            node.module = f"{base_prefix}.{node.module}"
                        else:
                            node.module = base_prefix
                        node.level = 0
            except Exception:
                pass
        if node.level and node.level > 0:
            stubs = []
            for alias in node.names:
                stub_name = alias.asname or alias.name
                if stub_name == "*":
                    continue
                self._blacklisted_names.add(stub_name)
                stubs.append(ast.Assign(
                    targets=[ast.Name(id=stub_name, ctx=ast.Store())],
                    value=ast.Call(func=ast.Name(id="_Stub", ctx=ast.Load()), args=[], keywords=[]),
                    lineno=node.lineno,
                ))
            return stubs if stubs else None
        if node.module and self._is_blacklisted(node.module):
            for alias in node.names:
                self._blacklisted_names.add(alias.asname or alias.name)
            stubs = []
            for alias in node.names:
                stub_name = alias.asname or alias.name
                if stub_name == "*":
                    continue
                stubs.append(ast.Assign(
                    targets=[ast.Name(id=stub_name, ctx=ast.Store())],
                    value=ast.Call(func=ast.Name(id="_Stub", ctx=ast.Load()), args=[], keywords=[]),
                    lineno=node.lineno,
                ))
            return stubs if stubs else None
        if node.module:
            self.original_imports.append(ast.unparse(node))
        return node
    def visit_arg(self, node):
        node.annotation = None
        if isinstance(node.arg, str):
            node.arg = self._sanitize_identifier(node.arg)
        return node
    def visit_Attribute(self, node):
        if node.attr == 'name' and isinstance(node.ctx, ast.Load):
            return ast.Call(
                func=ast.Name(id='nexus_get_filename', ctx=ast.Load()),
                args=[node.value],
                keywords=[]
            )
        return self.generic_visit(node)
    def visit_Assign(self, node):
        if len(node.targets) == 1 and isinstance(node.targets[0], ast.Attribute) and (node.targets[0].attr in _CYTHON_RESERVED_IDENTIFIERS):
            attr_node = node.targets[0]
            if attr_node.attr in _CYTHON_RESERVED_IDENTIFIERS:
                self.generic_visit(node)
                return ast.Expr(value=ast.Call(
                    func=ast.Name(id='setattr', ctx=ast.Load()),
                    args=[attr_node.value, ast.Constant(value=attr_node.attr), node.value],
                    keywords=[]
                ))
        self.generic_visit(node)
        return node
    def visit_AugAssign(self, node):
        self.generic_visit(node)
        if isinstance(node.target, ast.Attribute) and node.target.attr in _CYTHON_RESERVED_IDENTIFIERS:
            obj = node.target.value
            attr = node.target.attr
            new_value = ast.BinOp(left=ast.Call(func=ast.Name(id='getattr', ctx=ast.Load()), args=[obj, ast.Constant(value=attr)], keywords=[]), op=node.op, right=node.value)
            return ast.Expr(value=ast.Call(func=ast.Name(id='setattr', ctx=ast.Load()), args=[obj, ast.Constant(value=attr), new_value], keywords=[]))
        return node
    def visit_Name(self, node):
        if self._name_rewrites and node.id in self._name_rewrites[-1]:
            node.id = self._name_rewrites[-1][node.id]
        return node
    def visit_AnnAssign(self, node):
        if node.value is None:
            node.annotation = ast.Name(id='object', ctx=ast.Load())
            return node
        is_dataclass_field = isinstance(node.value, ast.Call) and isinstance(getattr(node.value, 'func', None), ast.Name) and (node.value.func.id in ('field', 'Field', 'dataclass_field'))
        if is_dataclass_field:
            node.annotation = ast.Name(id='object', ctx=ast.Load())
            return node
        return ast.Assign(targets=[node.target], value=node.value, lineno=node.lineno)
    def _transform_funcdef(self, node):
        node.returns = None
        node.decorator_list = []
        name_map: dict[str, str] = {}
        args = [*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs]
        if node.args.vararg:
            args.append(node.args.vararg)
        if node.args.kwarg:
            args.append(node.args.kwarg)
        for arg in args:
            rewritten = self._sanitize_identifier(arg.arg)
            if rewritten != arg.arg:
                name_map[arg.arg] = rewritten
        if name_map:
            self._name_rewrites.append(name_map)
        try:
            self.generic_visit(node)
        finally:
            if name_map:
                self._name_rewrites.pop()
        return node
    def visit_FunctionDef(self, node):
        return self._transform_funcdef(node)
    def visit_AsyncFunctionDef(self, node):
        return self._transform_funcdef(node)
    def generate_source(self, file_path: str) -> str:
        p = Path(file_path)
        raw_source = p.read_text(encoding='utf-8', errors='ignore')
        future_imports = re.findall(r'^(from\s+__future__\s+import\s+.+)$', raw_source, re.M)
        clean_source = re.sub(r'^(from\s+__future__\s+import\s+.+)$', '', raw_source, flags=re.M)
        tree = ast.parse(clean_source)
        tree = ast.parse(clean_source)
        tree = self.visit(tree)
        type_checking_imports = []
        def _is_type_checking_test(test_node):
            if isinstance(test_node, ast.Name) and test_node.id == 'TYPE_CHECKING':
                return True
            if (isinstance(test_node, ast.Attribute) and
                test_node.attr == 'TYPE_CHECKING'):
                return True
            if (isinstance(test_node, ast.BoolOp) and
                all(_is_type_checking_test(v) for v in test_node.values)):
                return True
            return False
        for stmt in list(tree.body):
            if isinstance(stmt, ast.If) and _is_type_checking_test(stmt.test):
                for inner in stmt.body:
                    if isinstance(inner, ast.ImportFrom):
                        if inner.level and inner.level > 0 and self._env_root:
                            try:
                                p = Path(self.target_path).resolve()
                                parts = list(p.parts)
                                base_idx = None
                                if "doxoade" in parts:
                                    base_idx = parts.index("doxoade")
                                if base_idx is None:
                                    root_parts = list(Path(self._env_root).resolve().parts)
                                    if root_parts and parts[:len(root_parts)] == root_parts:
                                        base_idx = len(root_parts)
                                if base_idx is not None:
                                    pkg_hierarchy = parts[base_idx:-1]
                                    for _ in range(inner.level - 1):
                                        if pkg_hierarchy:
                                            pkg_hierarchy.pop()
                                    if pkg_hierarchy:
                                        base_prefix = ".".join(pkg_hierarchy)
                                        if inner.module:
                                            inner.module = f"{base_prefix}.{inner.module}"
                                        else:
                                            inner.module = base_prefix
                                        inner.level = 0
                            except Exception:
                                pass
                        if not inner.level and inner.module:
                            type_checking_imports.append(ast.unparse(inner))
                    elif isinstance(inner, ast.Import):
                        type_checking_imports.append(ast.unparse(inner))
        ast.fix_missing_locations(tree)
        typer = VulcanAutoTyper(self.hot_names)
        typer.visit(tree)
        meter = PurityMeter()
        meter.visit(tree)
        self._local_funcs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        pyx_lines = []
        p_score = 100 - (meter.py_calls * 5) + (meter.c_kernels * 10)
        p_score = max(0, min(100, p_score))
        pyx_lines.append(f"
        if future_imports:
            pyx_lines.extend(future_imports)
        pyx_lines.extend([
            "
            "
            "
            "import sys, os, json, struct, zlib, re, time, hashlib, base64, io, collections, functools, itertools, math",
            "import datetime",
            "",
            "class _Stub:",
            "    def __getattr__(self, _): return _Stub()",
            "    def __call__(self, *a, **kw): return _Stub()",
            "",
            "Fore = _Stub()",
            "Style = _Stub()",
            "Back = _Stub()",
        ])
        stub_targets = set(self.blacklist) 
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module in self.blacklist:
                for alias in node.names:
                    stub_targets.add(alias.asname or alias.name)
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in self.blacklist:
                        stub_targets.add(alias.asname or alias.name)
        pyx_lines.append("\n
        pyx_lines.append("class _Stub:")
        pyx_lines.append("    def __getattr__(self, _): return _Stub()")
        pyx_lines.append("    def __call__(self, *a, **kw): return _Stub()")
        for name in sorted(stub_targets):
            if name not in {'Fore', 'Style', 'Back'}:
                pyx_lines.append(f"{name} = _Stub()")
        pyx_lines.append('\n
        pyx_lines.append('cdef extern from "nexus_kernels.h" nogil:')
        pyx_lines.append('    ctypedef unsigned char uint8_t')
        pyx_lines.append('    ctypedef unsigned long long uint64_t')
        pyx_lines.append('    ctypedef long long int64_t')
        pyx_lines.append('    int64_t nexus_asm_cmov(int64_t selector, int64_t val_true, int64_t val_false)')
        pyx_lines.append('    double nexus_asm_cmov_double(int64_t selector, double val_true, double val_false)')
        pyx_lines.append('    long nexus_asm_popcount(long value)')
        pyx_lines.append('    int nexus_encode_varint_branchless(uint64_t n, uint8_t* out)')
        pyx_lines.append('    int64_t nexus_asm_vec_search(const uint8_t* buf, int64_t len, int64_t target)')
        pyx_lines.append('    int64_t nexus_raw_search(const uint8_t* h, int64_t hl, const uint8_t* n, int64_t nl)')
        pyx_lines.append('    void nexus_path_normalize(char* path)')
        pyx_lines.append('    const char* nexus_get_filename(const char* path)')
        pyx_body_str = "\n".join(pyx_lines)
        missing_imports = set()
        top_level_imports = {}
        for node in tree.body:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    name = alias.asname or alias.name.split('.')[0]
                    top_level_imports[name] = ast.unparse(node)
            elif isinstance(node, ast.ImportFrom) and node.module and not self._is_blacklisted(node.module):
                for alias in node.names:
                    if alias.name == '*':
                        continue
                    name = alias.asname or alias.name
                    top_level_imports[name] = ast.unparse(node)
        for name, import_stmt in top_level_imports.items():
            if name in pyx_body_str and f"import {name}" not in pyx_body_str:
                if name not in {imp.split()[-1].split('.')[0].split('(')[0] for imp in missing_imports}:
                    missing_imports.add(import_stmt)
        if missing_imports:
            header_marker = "import datetime"
            insert_idx = next(
                (i for i, line in enumerate(pyx_lines) if line == header_marker),
                len(pyx_lines)
            )
            for imp in sorted(missing_imports):
                pyx_lines.insert(insert_idx + 1, imp)
                insert_idx += 1
        optimized_functions = []
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                func_code = self._forge_node(node)
                if node.name in typer.suggestions:
                    decls = [f"    cdef {ctype} {name}" for name, ctype in typer.suggestions[node.name].items()]
                    lines = func_code.split('\n')
                    for idx, line in enumerate(lines):
                        if "def " in line:
                            func_code = "\n".join(lines[:idx+1] + decls + lines[idx+1:])
                            break
                optimized_functions.append(node.name)
                pyx_lines.append(func_code)
            elif isinstance(node, ast.ClassDef):
                pyx_lines.append(f"class {node.name}:")
                for sub in node.body:
                    if isinstance(sub, ast.FunctionDef):
                        m_code = self._forge_node(sub, indent="    ")
                        if sub.name in typer.suggestions:
                            decls = [f"        cdef {t} {v}" for v, t in typer.suggestions[sub.name].items()]
                            lines = m_code.split('\n')
                            for idx, line in enumerate(lines):
                                if "def " in line:
                                    m_code = "\n".join(lines[:idx+1] + decls + lines[idx+1:])
                                    break
                        pyx_lines.append(m_code)
                    else:
                        pyx_lines.append("    " + ast.unparse(sub).replace("\n", "\n    "))
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                if not (hasattr(node, 'module') and node.module in self.blacklist):
                    pyx_lines.append(ast.unparse(node))
            else:
                pyx_lines.append(ast.unparse(node))
        pyx_lines.append("\n
        for func_name in optimized_functions:
            pyx_lines.append(f"{func_name} = {func_name}_vulcan_optimized")
        return "\n".join(pyx_lines)
    def _optimize_branchless(self, node):
        if isinstance(node, ast.IfExp):
            return ast.Call(
                func=ast.Name(id='nexus_asm_cmov', ctx=ast.Load()),
                args=[node.test, node.body, node.orelse],
                keywords=[]
            )
        return node
    def _forge_node(self, node, indent=""):
        name = node.name if indent else f"{node.name}_vulcan_optimized"
        forbidden = {'kwargs', 'args', 'self', 'cls'}
        arg_names = {a.arg for a in node.args.args}
        if node.args.vararg: arg_names.add(node.args.vararg.arg)
        if node.args.kwarg: arg_names.add(node.args.kwarg.arg)
        class BranchlessTransformer(ast.NodeTransformer):
            def _is_numeric_constant(self, n):
                if isinstance(n, ast.Constant):
                    return isinstance(n.value, (int, bool, float))
                return False
            def _is_float_literal(self, n):
                return isinstance(n, ast.Constant) and isinstance(n.value, float)
            def visit_IfExp(self, n):
                if self._is_numeric_constant(n.body) and self._is_numeric_constant(n.orelse):
                    if self._is_float_literal(n.body) or self._is_float_literal(n.orelse):
                        kernel = "nexus_asm_cmov_double"
                    else:
                        kernel = "nexus_asm_cmov"
                    return ast.Call(
                        func=ast.Name(id=kernel, ctx=ast.Load()),
                        args=[n.test, n.body, n.orelse],
                        keywords=[]
                    )
                return n
        node = BranchlessTransformer().visit(node)
        for arg in node.args.args: arg.annotation = None
        node.returns = None
        args_str = ast.unparse(node.args)
        if node.name == "encode_varint":
            return "\n".join([
                f"{indent}def {name}(long n):", 
                f"{indent}    cdef unsigned char[10] buf", 
                f"{indent}    cdef int length = nexus_encode_varint_branchless(n, buf)", 
                f"{indent}    return bytearray(buf[:length])"
            ])
        is_search_loop = False
        _name_lower = name.lower()
        _looks_like_search = any(
            kw in _name_lower for kw in
            ('search', 'find', 'contains', 'match', 'scan', 'locate', 'index_of')
        )
        if _looks_like_search:
            for child in ast.walk(node):
                if isinstance(child, ast.Compare):
                    if isinstance(child.left, ast.Subscript):
                        is_search_loop = True
                        break
        if is_search_loop and len(node.args.args) >= 2:
            arg_data = node.args.args[0].arg
            arg_pat = node.args.args[1].arg
            search_code = [
                f"{indent}def {name}({args_str}):",
                f"{indent}    cdef long pos = -1",
                f"{indent}    cdef const uint8_t* ptr_data = <const uint8_t*> {arg_data}", 
                f"{indent}    cdef long len_data = len({arg_data})",
                f"{indent}    cdef const uint8_t* ptr_pat = <const uint8_t*> {arg_pat}", 
                f"{indent}    cdef long len_pat = len({arg_pat})",
                f"{indent}    with nogil:",
                f"{indent}        if len_pat == 1:",
                f"{indent}            pos = nexus_asm_vec_search(ptr_data, len_data, <int64_t>ptr_pat[0])",
                f"{indent}        else:",
                f"{indent}            pos = nexus_raw_search(ptr_data, len_data, ptr_pat, len_pat)",
                f"{indent}    return pos"
            ]
            return "\n".join(search_code)
        scanner = BodyPurityScanner()
        non_trivial_body = [
            stmt for stmt in node.body
            if not (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant))
        ]
        if not non_trivial_body:
            return f"{indent}def {name}({args_str}):\n{indent}    pass\n"
        scanner.visit(node)
        is_nogil_candidate = scanner.is_pure_c and not any(arg.arg in {"self", "cls"} for arg in node.args.args)
        has_return_value = any(
            isinstance(child, ast.Return) and child.value is not None
            for child in ast.walk(node)
        )
        if has_return_value:
            is_nogil_candidate = False
        non_trivial_body = [
            stmt for stmt in node.body
            if not (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant))
        ]
        if not non_trivial_body:
            return f"{indent}def {name}({args_str}):\n{indent}    pass"
        code = [f"{indent}def {name}({args_str}):"]
        non_trivial_body = [
            stmt for stmt in node.body
            if not (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant))
        ]
        if not non_trivial_body:
            return f"{indent}def {name}({args_str}):\n{indent}    pass\n"
        if is_nogil_candidate:
            code.append(f"{indent}    with nogil:")
            indent += "    "
        for stmt in node.body:
            if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant): continue
            line = ast.unparse(stmt).replace("\n", "\n" + indent + "    ")
            code.append(f"{indent}    {line}")
        return "\n".join(code)
    def _forge_function(self, node):
        func_name = f"{node.name}_vulcan_optimized"
        hot_vars = self._identify_hot_vars(node)
        args = ast.unparse(node.args)
        lines = [f"def {func_name}({args}):"]
        if hot_vars:
            lines.append("    
            for var, ctype in hot_vars.items():
                lines.append(f"    cdef {ctype} {var}")
        body_code = ""
        for stmt in node.body:
            if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
                continue
            body_code += "    " + ast.unparse(stmt).replace("\n", "\n    ") + "\n"
        lines.append(body_code)
        return "\n".join(lines)
    def _identify_hot_vars(self, node):
        vars_found = {}
        for sub in ast.walk(node):
            if isinstance(sub, ast.Assign):
                for target in sub.targets:
                    if isinstance(target, ast.Name):
                        if target.id in self.hot_names and not target.id.startswith('_'):
                            vars_found[target.id] = "long"
        return vars_found
    @staticmethod
    def is_self_referential(path):
        return "doxoade/tools/vulcan" in path.replace("\\", "/")
class SmartEnricher(ast.NodeVisitor):
    def __init__(self):
        self.vars_to_type = {} 
    def visit_For(self, node):
        if isinstance(node.target, ast.Name):
            self.vars_to_type[node.target.id] = "Py_ssize_t" 
        self.generic_visit(node)
    def visit_FunctionDef(self, node):
        integers = {'n', 'i', 'j', 'k', 'idx', 'count', 'size', 'length', 'offset', 'delta', 'attempt', 'retries'}
        infra_counters = {'attempt', 'retries', 'attempt_no', 'timeout', 'returncode', 'step'}
        for arg in node.args.args:
            if arg.arg.lower() in infra_counters:
                self.vars_to_type[arg.arg] = "int" 
        for child in ast.walk(node):
            if isinstance(child, ast.Assign):
                if isinstance(child.value, ast.Constant) and type(child.value.value) is int:
                    for target in child.targets:
                        if isinstance(target, ast.Name):
                            self.vars_to_type[target.id] = "long"
            if isinstance(child, ast.For):
                if isinstance(child.target, ast.Name):
                    self.vars_to_type[child.target.id] = "Py_ssize_t"
    def get_cdef_block(self):
        return [f"    cdef {ctype} {name}" for name, ctype in self.vars_to_type.items()]
def transform_to_optimized_pyx(source_code):
    tree = ast.parse(source_code)
    header = [
        "
        "
        "
        "
        "
        "import sys, os",
        "from libc.stdint cimport int64_t"
    ]
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            enricher = SmartEnricher()
            enricher.visit(node)
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/guards.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** apply_abyss_protocol, __init__, verify_no_pointers, visit_BinOp, get_safety_directives

```python
import ast
class VulcanSafetyGuard(ast.NodeTransformer):
    def __init__(self, test_phase: bool=True):
        self.test_phase = test_phase
        self.violations = []
    def verify_no_pointers(self, pyx_code: str) -> bool:
        import re
        pointer_pattern = '\\b(int|double|float|char|void)\\s*\\*'
        for line in pyx_code.splitlines():
            clean_line = line.split('
            if re.search(pointer_pattern, clean_line):
                if '[:]' not in clean_line:
                    self.violations.append(f"Regra 1 violada: Uso de memória bruta em '{line.strip()}'")
        return len(self.violations) == 0
    def visit_BinOp(self, node):
        if isinstance(node.op, ast.Div):
            return self.generic_visit(node)
        return self.generic_visit(node)
    def get_safety_directives(self) -> str:
        return '\n
def apply_abyss_protocol(pyx_source: str, tree: ast.AST) -> tuple:
    guard = VulcanSafetyGuard(test_phase=True)
    if not guard.verify_no_pointers(pyx_source):
        raise RuntimeError(f'Aegis Vulcan Block: {guard.violations[0]}')
    safe_tree = guard.visit(tree)
    ast.fix_missing_locations(safe_tree)
    safe_code = ast.unparse(safe_tree)
    directives = '
    final_source = guard.get_safety_directives() + directives + safe_code
    return (final_source, safe_tree)
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/hermes_data.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** compress_to_hbd1

```python
import re
import struct
from pathlib import Path
from doxoade.tools.hermes_systems.hermes_dynamic_scanner import build_dynamic_dictionary
def compress_to_hbd1(source_file: str, dest_file: str) -> dict:
    source_path = Path(source_file)
    text = source_path.read_text(encoding='utf-8')
    orig_bytes = text.encode('utf-8')
    orig_sz = len(orig_bytes)
    dynamic_encoder = build_dynamic_dictionary(source_path, existing_encoder={}, max_new_tokens=254)
    sorted_patterns = sorted(dynamic_encoder.keys(), key=len, reverse=True)
    payload = orig_bytes
    valid_patterns = []
    for pattern in sorted_patterns:
        pat_bytes = pattern.encode('utf-8')
        if len(pat_bytes) <= 2: continue
        valid_patterns.append(pat_bytes)
        if len(valid_patterns) >= 254: break
    replace_map = {}
    tokens_data = bytearray()
    for i, pat_bytes in enumerate(valid_patterns):
        replace_map[pat_bytes] = bytes([0xFF, i])
        tokens_data += struct.pack('<H', len(pat_bytes))
        tokens_data += pat_bytes
    if valid_patterns:
        combined_re = re.compile(b'|'.join(re.escape(p) for p in valid_patterns))
        payload = combined_re.sub(lambda m: replace_map[m.group(0)], payload)
    token_count = len(valid_patterns)
    header = (
        b"HBD1" +
        struct.pack('<B', 1) +
        struct.pack('<H', token_count) +
        struct.pack('<I', orig_sz) +
        tokens_data +
        struct.pack('<I', len(payload))
    )
    final_data = header + payload
    Path(dest_file).write_bytes(final_data)
    return {
        'original_bytes': orig_sz,
        'compressed_bytes': len(final_data),
        'tokens': token_count,
        'ratio': 1 - (len(final_data) / orig_sz) if orig_sz > 0 else 0
    }
```

### ⚡ [Hades] `doxoade/tools/vulcan/hybrid_benchmark.py`
- **Complexity:** 107 | **Status:** stable
- **Functions:** _speedup_bar, run_benchmark, speedup_label, status_color, best_speedup, avg_speedup, __init__, run, _benchmark_file, _bench_pair, _find_binary, _load_py_module, _load_binary, _collect_py_files, _print_table, _print_json, generate_fixture, _infer_arg, _derive_module_name, _ann_class_name, __enter__, __exit__, _find_pkg_root
- **⚠️ Technical Debt:** 0 tags, 4 ProDeNov violations

```python
from __future__ import annotations
import hashlib
import importlib.util
import json
import re
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Optional
from doxoade.tools.doxcolors import Fore, Style
@dataclass
class FunctionBenchResult:
    file_name: str
    func_name: str
    py_ms: Optional[float] = None
    cy_ms: Optional[float] = None
    speedup: Optional[float] = None
    error: Optional[str] = None
    status: str = 'OK'
    @property
    def speedup_label(self) -> str:
        if self.speedup is None:
            return 'N/A'
        return f'{self.speedup:.2f}×'
    @property
    def status_color(self) -> str:
        if self.status != 'OK':
            return '\x1b[33m'
        if self.speedup and self.speedup >= 5.0:
            return '\x1b[32m'
        if self.speedup and self.speedup >= 1.5:
            return '\x1b[36m'
        return '\x1b[37m'
@dataclass
class FileBenchResult:
    file_path: str
    functions: list[FunctionBenchResult] = field(default_factory=list)
    @property
    def best_speedup(self) -> Optional[float]:
        valids = [f.speedup for f in self.functions if f.speedup is not None]
        return max(valids) if valids else None
    @property
    def avg_speedup(self) -> Optional[float]:
        valids = [f.speedup for f in self.functions if f.speedup is not None]
        return sum(valids) / len(valids) if valids else None
class HybridBenchmark:
    def __init__(self, project_root: str | Path, runs: int=200):
        self.root = Path(project_root).resolve()
        self.bin_dir = self.root / '.doxoade' / 'vulcan' / 'bin'
        self.runs = runs
        self._ext = '.pyd' if os.name == 'nt' else '.so'
        self._prober = FunctionProber()
    def run(self, target: str | Path, output_json: bool=False, min_speedup: float=1.1) -> list[FileBenchResult]:
        target_path = Path(target).resolve()
        py_files = self._collect_py_files(target_path)
        all_results: list[FileBenchResult] = []
        for py_file in py_files:
            binary = self._find_binary(py_file)
            if not binary:
                continue
            try:
                file_result = self._benchmark_file(py_file, binary)
            except BaseException as exc:
                file_result = FileBenchResult(file_path=str(py_file))
                file_result.functions.append(FunctionBenchResult(file_name=py_file.name, func_name='<crash>', status='ERROR', error=f'benchmark abortado: {type(exc).__name__}: {exc}'))
            if file_result.functions:
                all_results.append(file_result)
        if output_json:
            self._print_json(all_results)
        else:
            self._print_table(all_results, min_speedup=min_speedup)
        return all_results
    def _benchmark_file(self, py_file: Path, binary: Path) -> FileBenchResult:
        result = FileBenchResult(file_path=str(py_file))
        py_module = self._load_py_module(py_file)
        if py_module is None:
            result.functions.append(FunctionBenchResult(file_name=py_file.name, func_name='<module>', status='ERROR', error='falha ao carregar módulo Python'))
            return result
        cy_module, load_err = self._load_binary(binary)
        if cy_module is None:
            result.functions.append(FunctionBenchResult(file_name=py_file.name, func_name='<binary>', status='ERROR', error=f'falha ao carregar {binary.name}: {load_err[:200]}'))
            return result
        cy_funcs = {name.replace('_vulcan_optimized', ''): getattr(cy_module, name) 
                   for name in dir(cy_module) 
                   if name.endswith('_vulcan_optimized') and callable(getattr(cy_module, name))}
        for orig_name, cy_func in cy_funcs.items():
            py_func = getattr(py_module, orig_name, None)
            if py_func is None or not callable(py_func):
                continue
            try:
                bench = self._bench_pair(py_file.name, orig_name, py_func, cy_func)
                result.functions.append(bench)
            except Exception as e:
                import traceback
                print(f"\n{Fore.RED}🚨 [DEBUG INTERNO: BENCHMARK]{Style.RESET_ALL}")
                print(f"Falha na função: {Fore.CYAN}{orig_name}{Fore.RESET}")
                print(f"{Fore.YELLOW}Rastro do Erro:{Style.RESET_ALL}")
                print(traceback.format_exc()) 
                result.functions.append(FunctionBenchResult(
                    file_name=py_file.name, func_name=orig_name, 
                    status='WARMUP_FAIL', error=str(e)
                ))
                continue
        return result
    def _bench_pair(self, file_name: str, func_name: str, py_func: Callable, cy_func: Callable) -> FunctionBenchResult:
        result = FunctionBenchResult(file_name=file_name, func_name=func_name)
        try:
            fixture = self._prober.generate_fixture(py_func)
        except Exception as e:
            result.status = 'WARMUP_FAIL'
            result.error = f'fixture: {e}'
            return result
        import io as _io, sys as _sys
        class _SuppressIO:
            def __enter__(self):
                self._old_stdout = _sys.stdout
                self._old_stderr = _sys.stderr
                _sys.stdout = _io.StringIO()
                _sys.stderr = _io.StringIO()
                return self
            def __exit__(self, *_):
                _sys.stdout = self._old_stdout
                _sys.stderr = self._old_stderr
        try:
            with _SuppressIO():
                for _ in range(3):
                    py_func(*fixture)
                    try:
                        cy_func(*fixture)
                    except TypeError as te:
                        te_msg = str(te)
                        if 'argument' in te_msg and 'given' in te_msg and (len(fixture) > 1):
                            cy_func(*fixture[:1])
                        else:
                            raise
        except SystemExit:
            result.status = 'WARMUP_FAIL'
            result.error = 'função encerra processo (click/sys.exit)'
            return result
        except Exception as e:
            result.status = 'WARMUP_FAIL'
            result.error = f'warmup: {e}'
            return result
        cy_fixture = fixture
        try:
            with _SuppressIO():
                cy_func(*fixture)
        except TypeError as te:
            if 'argument' in str(te) and 'given' in str(te) and (len(fixture) > 1):
                cy_fixture = fixture[:len(fixture) - 1]
        try:
            with _SuppressIO():
                t0 = time.perf_counter()
                for _ in range(self.runs):
                    py_func(*fixture)
                result.py_ms = (time.perf_counter() - t0) * 1000 / self.runs
        except SystemExit:
            result.status = 'ERROR'
            result.error = 'python exec: sys.exit durante medição'
            return result
        except Exception as e:
            result.status = 'ERROR'
            result.error = f'python exec: {e}'
            return result
        try:
            with _SuppressIO():
                t0 = time.perf_counter()
                for _ in range(self.runs):
                    cy_func(*cy_fixture)
                result.cy_ms = (time.perf_counter() - t0) * 1000 / self.runs
        except SystemExit:
            result.status = 'ERROR'
            result.error = 'cython exec: sys.exit durante medição'
            return result
        if result.cy_ms and result.cy_ms > 0:
            result.speedup = result.py_ms / result.cy_ms
        else:
            result.speedup = None
            result.status = 'ERROR'
            result.error = 'cy_ms = 0'
        return result
    def _find_binary(self, py_file: Path) -> Optional[Path]:
        abs_path = str(py_file.resolve()).replace("\\", "/")
        path_hash = hashlib.sha256(abs_path.encode()).hexdigest()[:6]
        stem = py_file.stem
        prefix = f'v_{stem}_{path_hash}'
        if not self.bin_dir.exists():
            return None
        for ext in ('.pyd', '.so'):
            candidates = list(self.bin_dir.glob(f'{prefix}*{ext}'))
            if candidates:
                return max(candidates, key=lambda p: p.stat().st_mtime)
        for ext in ('.pyd', '.so'):
            candidates = [p for p in self.bin_dir.glob(f'v_{stem}_*{ext}') if re.match(f'v_{re.escape(stem)}_[0-9a-f]{{6}}', p.stem.split('.')[0])]
            if candidates:
                return max(candidates, key=lambda p: p.stat().st_mtime)
        return None
    @staticmethod
    def _load_py_module(py_file: Path):
        import sys as _sys
        project_markers = {'pyproject.toml', 'setup.py', 'setup.cfg'}
        root = py_file.parent
        while root != root.parent:
            if any(((root / m).exists() for m in project_markers)):
                if str(root) not in _sys.path:
                    _sys.path.insert(0, str(root))
                break
            root = root.parent
        def _derive_module_name(p):
            parts = []
            cur = p
            while True:
                parts.insert(0, cur.stem if cur == p else cur.name)
                parent = cur.parent
                if parent == cur:
                    return None
                if not (parent / '__init__.py').exists():
                    if str(parent) in _sys.path or any((Path(sp) == parent for sp in _sys.path)):
                        return '.'.join(parts)
                    return None
                cur = parent
        mod_name = _derive_module_name(py_file)
        if mod_name:
            try:
                import importlib as _il
                return _il.import_module(mod_name)
            except Exception:
                import traceback
                traceback.print_exc()
                pass
        package_dir = py_file.parent
        package_name = f'_bench_pkg_{py_file.parent.name}'
        bench_name = f'{package_name}.{py_file.stem}'
        added_paths = []
        created_init = False
        try:
            def _find_pkg_root(p):
                markers = {'pyproject.toml', 'setup.py', 'setup.cfg'}
                for parent in [p, *p.parents]:
                    if any(((parent / m).exists() for m in markers)):
                        return parent
                    if (parent / '__init__.py').exists() and parent.parent != parent:
                        continue
                    if not (parent / '__init__.py').exists():
                        return parent
                return p.parent
            pkg_root = _find_pkg_root(py_file)
            for inject_dir in [str(pkg_root), str(package_dir.parent), str(package_dir)]:
                if inject_dir not in _sys.path:
                    _sys.path.insert(0, inject_dir)
                    added_paths.append(inject_dir)
            init_file = package_dir / '__init__.py'
            if not init_file.exists():
                try:
                    init_file.write_text('', encoding='utf-8')
                    created_init = True
                except Exception:
                    pass
            spec = importlib.util.spec_from_file_location(bench_name, str(py_file), submodule_search_locations=[str(package_dir)])
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                module.__package__ = package_name
                _sys.modules.setdefault(package_name, module)
                _sys.modules[bench_name] = module
                try:
                    spec.loader.exec_module(module)
                    return module
                except Exception:
                    pass
                finally:
                    _sys.modules.pop(bench_name, None)
                    _sys.modules.pop(package_name, None)
            spec2 = importlib.util.spec_from_file_location(f'_bench_py_{py_file.stem}', str(py_file))
            if spec2 and spec2.loader:
                m2 = importlib.util.module_from_spec(spec2)
                spec2.loader.exec_module(m2)
                return m2
        except Exception:
            return None
        finally:
            for p in added_paths:
                try:
                    _sys.path.remove(p)
                except ValueError:
                    pass
            if created_init:
                try:
                    init_file.unlink(missing_ok=True)
                except Exception:
                    pass
        return None
    @staticmethod
    def _load_binary(binary: Path):
        import sys as _sys
        raw_stem = binary.stem
        module_name = raw_stem.split('.')[0]
        try:
            spec = importlib.util.spec_from_file_location(module_name, str(binary))
            if not spec or not spec.loader:
                return (None, 'spec_from_file_location retornou None')
            module = importlib.util.module_from_spec(spec)
            _sys.modules[module_name] = module
            spec.loader.exec_module(module)
            return (module, None)
        except (ImportError, ModuleNotFoundError) as e:
            err_msg = str(e)
            if 'relative import' in err_msg or 'attempted relative' in err_msg:
                return (None, 'binário desatualizado — imports relativos embutidos. Recompile: --hybrid --force')
            return (None, f'{type(e).__name__}: {e}')
        except TypeError as e:
            err_msg = str(e)
            if 'is a field but has no type annotation' in err_msg:
                return (None, 'binário desatualizado — dataclass field sem anotação (forge antigo). Recompile: --hybrid --force')
            return (None, f'TypeError: {e}')
        except Exception as e:
            return (None, f'{type(e).__name__}: {e}')
        finally:
            _sys.modules.pop(module_name, None)
    @staticmethod
    def _collect_py_files(target: Path) -> list[Path]:
        _IGNORE_DIRS = frozenset({'venv', '.git', '__pycache__', 'build', 'dist', '.doxoade'})
        _IGNORE_STEMS = frozenset({'__init__', '__main__', 'setup', 'hybrid_forge', 'hybrid_optimizer', 'hybrid_benchmark', 'forge', 'compiler', 'autopilot', 'bridge', 'advisor'})
        if target.is_file():
            return [target] if target.stem not in _IGNORE_STEMS else []
        files = []
        for root, dirs, filenames in os.walk(str(target)):
            dirs[:] = [d for d in dirs if d not in _IGNORE_DIRS]
            for f in filenames:
                p = Path(root) / f
                if p.suffix == '.py' and p.stem not in _IGNORE_STEMS:
                    files.append(p)
        return files
    @staticmethod
    def _print_table(results: list[FileBenchResult], min_speedup: float=1.1):
        if not results:
            print('\n  [VULCAN] Nenhuma funcao benchmarkada.')
            print("  Dica: execute '--hybrid' antes do benchmark.")
            import inspect
            bin_dir_path = None
            try:
                frame = inspect.currentframe()
                outer = frame.f_back.f_locals if frame and frame.f_back else {}
                self_obj = outer.get('self')
                if self_obj and hasattr(self_obj, 'bin_dir'):
                    bin_dir_path = self_obj.bin_dir
            except Exception:
                pass
            print('\n\x1b[33m  Nenhuma função benchmarkada. Execute --hybrid primeiro.\x1b[0m')
            if bin_dir_path:
                if bin_dir_path.exists():
                    binaries = list(bin_dir_path.glob('*.pyd')) + list(bin_dir_path.glob('*.so'))
                    if binaries:
                        print(f'\x1b[36m  Binários encontrados em {bin_dir_path}:\x1b[0m')
                        for b in sorted(binaries)[:10]:
                            print(f'    {b.name}')
                        print('\x1b[33m  (hash do path não coincide — tente passar o diretório raiz)\x1b[0m')
                    else:
                        print(f'\x1b[33m  bin_dir vazio: {bin_dir_path}\x1b[0m')
                else:
                    print(f'\x1b[33m  bin_dir não existe: {bin_dir_path}\x1b[0m')
            return
        RESET = '\x1b[0m'
        BOLD = '\x1b[1m'
        CYAN = '\x1b[36m'
        DIM = '\x1b[2m'
        print(f"\n{CYAN}{'─' * 70}{RESET}")
        print(f'{BOLD}  VULCAN HYBRID BENCHMARK{RESET}')
        print(f"{CYAN}{'─' * 70}{RESET}")
        print(f"  {'Arquivo':<20} {'Função':<35} {'Py ms':>7} {'Cy ms':>7} {'Speedup':>8}  Status")
        print(f"{DIM}  {'─' * 20} {'─' * 35} {'─' * 7} {'─' * 7} {'─' * 8}  {'─' * 12}{RESET}")
        regressions = 0
        total_speedup = 0.0
        total_ok = 0
        for file_res in results:
            fname = Path(file_res.file_path).name[:20]
            for f in file_res.functions:
                col = f.status_color
                spd = f.speedup_label
                py_s = f'{f.py_ms:.3f}' if f.py_ms is not None else 'N/A'
                cy_s = f'{f.cy_ms:.3f}' if f.cy_ms is not None else 'N/A'
                err = f' ({f.error[:120]})' if f.error else ''
                print(f'  {fname:<20} {f.func_name:<35} {py_s:>7} {cy_s:>7} {col}{spd:>8}{RESET}  {f.status}{DIM}{err}{RESET}')
                if f.speedup:
                    total_speedup += f.speedup
                    total_ok += 1
                    if f.speedup < min_speedup and f.status == 'OK':
                        print(f"  {DIM}{'':20} {'':35} {'':7} {'':7} \x1b[33m{'':>8}  ⚠ REGRESSÃO: speedup {f.speedup:.2f}× < {min_speedup}× — candidato a exclusão{RESET}")
        print(f"{CYAN}{'─' * 70}{RESET}")
        if total_ok > 0:
            avg = total_speedup / total_ok
            bar = _speedup_bar(avg)
            regressions = sum((1 for fr in results for f in fr.functions if f.speedup and f.speedup < min_speedup and (f.status == 'OK')))
            print(f'  {BOLD}Speedup médio : {avg:.2f}×  {bar}{RESET}')
            print(f'  Funções OK    : {total_ok}')
            if regressions:
                print(f'  \x1b[33m⚠ Regressões  : {regressions} função(ões) abaixo de {min_speedup}×{RESET}')
                print(f'  \x1b[33m  Use --save para persistir e excluir do próximo --hybrid{RESET}')
        stale_bins = [f'{Path(fr.file_path).name}' for fr in results for f in fr.functions if f.status == 'ERROR' and f.error and ('desatualizado' in (f.error or '') or 'Recompile' in (f.error or ''))]
        if stale_bins:
            unique_stale = sorted(set(stale_bins))
            print(f'  \x1b[33m⚠ Binários desatualizados: {len(unique_stale)} arquivo(s){RESET}')
            for s in unique_stale[:5]:
                print(f'    \x1b[33m└─ {s}{RESET}')
            print(f'  \x1b[36m  → doxoade vulcan ignite <path> --hybrid --force{RESET}')
        print(f"{CYAN}{'─' * 70}{RESET}\n")
    @staticmethod
    def _print_json(results: list[FileBenchResult]):
        data = []
        for file_res in results:
            for f in file_res.functions:
                data.append({'file': file_res.file_path, 'func': f.func_name, 'py_ms': f.py_ms, 'cy_ms': f.cy_ms, 'speedup': f.speedup, 'status': f.status, 'error': f.error})
        print(json.dumps(data, indent=2, ensure_ascii=False))
class FunctionProber:
    _SAMPLE_CODE = "import os\nimport sys\ndef hello(name: str) -> str:\n    return f'hello {name}'\nclass Foo:\n    def __init__(self):\n        self.x = 0\n    def bar(self, n):\n        total = 0\n        for i in range(n):\n            total += i\n        return total\n"
    _SAMPLE_FINDINGS = [{'severity': 'WARNING', 'category': 'UNUSED', 'message': 'unused var x', 'file': 'test.py', 'line': 10, 'finding_hash': 'abc123'}, {'severity': 'ERROR', 'category': 'SYNTAX', 'message': 'invalid syntax', 'file': 'test.py', 'line': 20, 'finding_hash': 'def456'}]
    NATIVE_RESERVED = {
        'nexus_asm_cmov', 'nexus_asm_popcount', 
        'nexus_raw_search', 'nexus_path_normalize', 'nexus_get_filename'
    }
    def generate_fixture(self, func: Callable) -> tuple:
        import inspect
        try:
            sig = inspect.signature(func)
            params = list(sig.parameters.values())
        except (ValueError, TypeError):
            return ()
        args = []
        for p in params:
            if p.name in ('self', 'cls'):
                continue
            if p.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
                continue
            args.append(self._infer_arg(p.name, p.annotation, p.default))
        return tuple(args)
    def _infer_arg(self, param_name, name=None, annotation=None, default=None) -> Any:
        import inspect as _insp
        import ast
        from pathlib import Path
        if _insp.isclass(annotation):
            ann_str = annotation.__name__.lower()
        else:
            ann_str = str(annotation).lower()
        if default is not None and default is not _insp.Parameter.empty: return default
        p_name = str(param_name).lower()
        n_name = str(name).lower() if name else p_name
        if p_name in {'iterations', 'n', 'count', 'total', 'limit', 'retries', 'size', 'len', 'length'}:
            return 1000 
        ann_str = ""
        if annotation:
            if _insp.isclass(annotation):
                ann_str = annotation.__name__.lower()
            else:
                ann_str = str(annotation).lower()
        if 'bytes' in ann_str or p_name in {'data', 'pattern', 'buf', 'buffer'}:
            return b"nexus_test_sample_data_standard_buffer_elite"
        if 'state' in p_name or 'state' in ann_str:
            return type('MockState', (), {
                'findings': [], 'summary': {}, 
                'register_finding': lambda *a: None,
                'sync_summary': lambda *a: None
            })()
        if p_name in ('tree', 'node', 'module', 'func_node', 'func'):
            return ast.parse("def mock(): pass").body[0]
        if p_name == 'state' or 'state' in str(annotation).lower():
            return type('MockState', (), {'findings': [], 'summary': {}, 'register_finding': lambda *a: None})()
        n = name.lower()
        def _ann_class_name(ann) -> str:
            if ann is _insp.Parameter.empty or ann is None: return ''
            if isinstance(ann, type): return ann.__name__
            s = str(ann).strip().strip('\'"<>')
            return s.split('.')[-1].strip('\'"<> ')
        ann_name = _ann_class_name(annotation)
        if n == 'state' or ann_name in ('CheckState',):
            try:
                state_obj = type('CheckState', (), {'root': '.', 'target_path': '.', 'target_files': [], 'findings': list(self._SAMPLE_FINDINGS), 'alb_files': [], 'summary': {'errors': 1, 'warnings': 1, 'critical': 0}, 'is_full_power': False, 'clones_active': False, 'register_finding': lambda self_inner, f: self_inner.findings.append(f), 'sync_summary': lambda self_inner: None})()
                state_obj.findings = list(self._SAMPLE_FINDINGS)
                return state_obj
            except Exception: pass
        if n in ('tree', 'node', 'module'): return ast.parse(self._SAMPLE_CODE)
        if 'func_node' in n or n == 'func':
            import ast
            return ast.parse('def f(): pass').body[0]
        if n in ('content', 'source', 'code', 'text', 'pyx_code', 'pyx_source'):
            return self._SAMPLE_CODE
        if n in ('file_path', 'path', 'src', 'filename', 'file'):
            return __file__
        if n in ('findings', 'items', 'results', 'all_findings'):
            return list(self._SAMPLE_FINDINGS)
        if n in ('lines', 'content_lines', 'file_lines'):
            return self._SAMPLE_CODE.splitlines()
        if n in ('templates',):
            return []
        if n in ('line_number', 'lineno', 'line', 'line_num'):
            return 5
        if n in ('context_lines', 'context'):
            return 2
        if n in ('complexity', 'hits', 'count', 'n', 'size'):
            return 10
        if n in ('is_test_mode', 'allow_imports', 'force', 'show_code'):
            return False
        if n in ('project_root', 'project_path', 'root_path'):
            return str(Path(__file__).resolve().parents[3])
        if n in ('taint_map', 'tainted', 'imports'):
            return {'x': 'input', 'y': 'sys.argv'}
        if 'config' in n or n.endswith('_cfg') or n.endswith('_conf'):
            return {'ignore_patterns': [], 'extensions': ['.py'], 'exclude_dirs': [], 'max_file_size': 1048576, 'project_root': str(Path(__file__).resolve().parents[0])}
        if n in ('ignore_patterns', 'patterns'):
            return []
        if n in ('extensions', 'exts'):
            return ['.py']
        if n in ('exclude_dirs', 'skip_dirs'):
            return []
        if n.endswith(('_name', '_key', '_label', '_tag', '_id', '_slug')):
            return 'sample'
        if 'int'   in ann_str: return 0
        if 'float' in ann_str: return 0.0
        if 'bytes' in ann_str or p_name in {'data', 'pattern', 'buf', 'buffer'}:
            return b"nexus_test_buffer_sample_data"
        if 'str'   in ann_str: return "nexus_sample_text"
        if 'list'  in ann_str: return []
        if 'dict'  in ann_str: return {}
        if p_name in {'data', 'pattern', 'buf', 'buffer'}:
            return b"nexus_test_buffer_data"
        return None
def _speedup_bar(speedup: float) -> str:
    filled = min(int(speedup * 2), 20)
    bar = '█' * filled + '░' * (20 - filled)
    if speedup >= 10:
        color = '\x1b[32m'
    elif speedup >= 3:
        color = '\x1b[36m'
    else:
        color = '\x1b[37m'
    return f'{color}[{bar}]\x1b[0m'
def run_benchmark(project_root: str | Path, target: str | Path, runs: int=200, output_json: bool=False, min_speedup: float=1.1) -> list[FileBenchResult]:
    bench = HybridBenchmark(project_root=project_root, runs=runs)
    return bench.run(target=target, output_json=output_json, min_speedup=min_speedup)
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/hybrid_forge.py`
- **Complexity:** 69 | **Status:** stable
- **Functions:** scan, _has_unbound_locals, _score_function, _call_name, _dec_name, _extract_source, __init__, generate, _build_pyx, _transform_function, __init__, run, _post_compile_watch, _compile, _collect_files, _log_progress, _log, _print_summary

```python
from __future__ import annotations
import ast
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
_SCORE_FOR_LOOP = 3
_SCORE_COMPREHENSION = 2
_SCORE_ARITHMETIC_LOOP = 3
_SCORE_AST_WALK = 2
_SCORE_COLLECTION_ACCESS = 1
_PENALTY_IO = -999
_PENALTY_SUBPROCESS = -999
_PENALTY_ASYNC = -999
_PENALTY_GLOBAL_MUTÁVEL = -3
_MIN_SCORE = 4
_IO_NAMES = frozenset(map(sys.intern, {'open', 'socket', 'connect', 'send', 'recv', 'read', 'write', 'readline', 'readlines', 'urlopen', 'urlretrieve', 'requests', 'subprocess', 'Popen', 'run', 'call', 'check_output', 'sleep', 'Thread', 'Process', 'Queue', 'print', 'input'}))
_BAD_DECORATORS = frozenset(map(sys.intern, {'click', 'command', 'group', 'option', 'argument', 'route', 'app', 'staticmethod', 'classmethod', 'property', 'lru_cache', 'cache', 'wraps'}))
_PYX_HEADER = '
_PYX_HEADER_AGGRESSIVE = '
_PYX_STUB = "class _Stub:\n    def __init__(self, *a, **kw): pass\n    def __call__(self, *a, **kw): return _Stub()\n    def __getattr__(self, _): return _Stub()\n    def __add__(self, o): return o if isinstance(o, str) else _Stub()\n    def __radd__(self, o): return o if isinstance(o, str) else _Stub()\n    def __str__(self): return ''\n    def __bool__(self): return False\n"
@dataclass(slots=True)
class FunctionScore:
    name: str
    lineno: int
    score: int
    eligible: bool
    reasons: list[str] = field(default_factory=list)
    source: str = ''
@dataclass(slots=True)
class FileScanResult:
    file_path: str
    total_score: int
    candidates: list[FunctionScore] = field(default_factory=list)
    skipped: list[FunctionScore] = field(default_factory=list)
class HybridScanner:
    def scan(self, file_path: str) -> FileScanResult:
        path = Path(file_path)
        result = FileScanResult(file_path=str(path), total_score=0)
        try:
            source = path.read_text(encoding='utf-8', errors='ignore')
            tree = ast.parse(source, filename=str(path))
        except Exception as exc:
            result.skipped.append(FunctionScore(name=sys.intern('<parse_error>'), lineno=0, score=0, eligible=False, reasons=[str(exc)]))
            return result
        lines = source.splitlines()
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            fs = self._score_function(node, lines)
            if fs.eligible:
                result.candidates.append(fs)
                result.total_score += fs.score
            else:
                result.skipped.append(fs)
        result.candidates.sort(key=lambda f: f.score, reverse=True)
        return result
    @staticmethod
    def _has_unbound_locals(node: ast.FunctionDef) -> list[str]:
        all_names: list = []
        for child in ast.walk(node):
            if isinstance(child, ast.Name):
                all_names.append((child.lineno, child.col_offset, sys.intern(child.id), sys.intern(type(child.ctx).__name__)))
        all_names.sort()
        builtins_names: set = {sys.intern(k) for k in (dir(__builtins__) if not isinstance(__builtins__, dict) else __builtins__.keys())}
        defined: set = builtins_names | {sys.intern('True'), sys.intern('False'), sys.intern('None'), sys.intern('self'), sys.intern('cls')}
        for arg in node.args.args + node.args.posonlyargs + node.args.kwonlyargs + node.args.kw_defaults:
            if isinstance(arg, ast.arg):
                defined.add(sys.intern(arg.arg))
        if node.args.vararg:
            defined.add(sys.intern(node.args.vararg.arg))
        if node.args.kwarg:
            defined.add(sys.intern(node.args.kwarg.arg))
        problems: list = []
        store_ctx = sys.intern('Store')
        load_ctx = sys.intern('Load')
        for _line, _col, name, ctx in all_names:
            if ctx is store_ctx:
                defined.add(name)
            elif ctx is load_ctx:
                if name not in defined:
                    has_later_store = any((n is name and c is store_ctx and ((l, co) > (_line, _col)) for l, co, n, c in all_names))
                    if has_later_store and name not in problems:
                        problems.append(name)
        return problems
    def _score_function(self, node: ast.FunctionDef, lines: list[str]) -> FunctionScore:
        score = 0
        reasons = []
        node_name = sys.intern(node.name)
        if isinstance(node, ast.AsyncFunctionDef):
            return FunctionScore(node_name, node.lineno, _PENALTY_ASYNC, False, [sys.intern('async: inelegível')])
        unbound = self._has_unbound_locals(node)
        if unbound:
            return FunctionScore(node_name, node.lineno, 0, False, [f"unbound local(s): {', '.join(unbound[:3])} — corrigir antes de compilar"])
        for dec in node.decorator_list:
            dec_name = self._dec_name(dec)
            if dec_name and dec_name.split('.')[0] in _BAD_DECORATORS:
                return FunctionScore(node_name, node.lineno, _PENALTY_IO, False, [f'decorator inelegível: {dec_name}'])
        has_loop = False
        inner_arith = False
        inner_ast = False
        inner_coll = False
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                fname = self._call_name(child)
                if fname and fname.split('.')[0] in _IO_NAMES:
                    return FunctionScore(node_name, node.lineno, _PENALTY_IO, False, [f'I/O detectado: {fname}'])
            if isinstance(child, (ast.For, ast.While)):
                has_loop = True
                score += _SCORE_FOR_LOOP
                reasons.append(sys.intern('for/while loop'))
            if isinstance(child, (ast.ListComp, ast.DictComp, ast.SetComp, ast.GeneratorExp)):
                score += _SCORE_COMPREHENSION
                reasons.append(sys.intern('comprehension'))
            if has_loop and isinstance(child, (ast.BinOp, ast.AugAssign)):
                if isinstance(getattr(child, 'op', None), (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Pow, ast.FloorDiv)):
                    if not inner_arith:
                        inner_arith = True
                        score += _SCORE_ARITHMETIC_LOOP
                        reasons.append(sys.intern('aritmética em loop'))
            if has_loop and isinstance(child, ast.Call):
                cname = self._call_name(child)
                if cname in ('ast.walk', 'isinstance', 'type'):
                    if not inner_ast:
                        inner_ast = True
                        score += _SCORE_AST_WALK
                        reasons.append(sys.intern('ast.walk/isinstance em loop'))
            if has_loop and isinstance(child, ast.Subscript):
                if not inner_coll:
                    inner_coll = True
                    score += _SCORE_COLLECTION_ACCESS
                    reasons.append(sys.intern('acesso a coleção em loop'))
            if isinstance(child, ast.Global):
                score += _PENALTY_GLOBAL_MUTÁVEL
                reasons.append(sys.intern('global mutável: -3'))
        eligible = score >= _MIN_SCORE
        src = self._extract_source(node, lines)
        _PATH_ONLY_CALLS = frozenset(map(sys.intern, {'dirname', 'abspath', 'normpath', 'join', 'basename', 'splitext', 'exists', 'isfile', 'isdir'}))
        path_calls = sum((1 for child in ast.walk(node) if isinstance(child, ast.Call) and self._call_name(child) in _PATH_ONLY_CALLS))
        total_calls = sum((1 for child in ast.walk(node) if isinstance(child, ast.Call)))
        if total_calls > 0 and path_calls / total_calls > 0.6:
            return FunctionScore(node_name, node.lineno, 0, False, [sys.intern('os.path-heavy: já é C, sem ganho')])
        return FunctionScore(name=node_name, lineno=node.lineno, score=score, eligible=eligible, reasons=reasons, source=src)
    @staticmethod
    def _call_name(node: ast.Call) -> Optional[str]:
        try:
            func = node.func
            if isinstance(func, ast.Name):
                return sys.intern(func.id)
            if isinstance(func, ast.Attribute):
                obj = func.value
                obj_name = obj.id if isinstance(obj, ast.Name) else ''
                if obj_name:
                    return sys.intern(f'{obj_name}.{func.attr}')
                return sys.intern(func.attr)
        except Exception:
            pass
        return None
    @staticmethod
    def _dec_name(node: ast.expr) -> Optional[str]:
        try:
            if isinstance(node, ast.Name):
                return sys.intern(node.id)
            if isinstance(node, ast.Attribute):
                return sys.intern(node.attr)
            if isinstance(node, ast.Call):
                return HybridScanner._dec_name(node.func)
        except Exception:
            pass
        return None
    @staticmethod
    def _extract_source(node: ast.FunctionDef, lines: list[str]) -> str:
        try:
            start = node.lineno - 1
            end = getattr(node, 'end_lineno', node.lineno + 10)
            return '\n'.join(lines[start:end])
        except Exception:
            return ''
class HybridForge:
    def __init__(self, foundry_dir: str | Path):
        self.foundry = Path(foundry_dir)
        self.foundry.mkdir(parents=True, exist_ok=True)
    def generate(self, scan_result, aggressive_funcs=None):
        import re
        import hashlib
        from pathlib import Path
        if not scan_result.candidates:
            return None
        abs_path = Path(scan_result.file_path).resolve()
        path_hash = hashlib.sha256(str(abs_path).encode()).hexdigest()[:6]
        safe_stem = re.sub('[^a-zA-Z0-9_]', '_', abs_path.stem)
        module_name = f'v_{safe_stem}_{path_hash}'
        output_file = self.foundry / f'{module_name}.pyx'
        try:
            pyx_content = self._build_pyx(scan_result.candidates, module_name, aggressive_funcs=aggressive_funcs or frozenset())
            output_file.write_text(pyx_content, encoding='utf-8')
            return output_file
        except Exception as exc:
            print(f'\x1b[31m[HYBRIDFORGE] Erro ao gerar .pyx para {abs_path.name}: {exc}\x1b[0m')
            return None
    def _build_pyx(self, candidates, module_name, aggressive_funcs=frozenset()):
        has_aggressive = bool(aggressive_funcs & {f.name for f in candidates})
        header = _PYX_HEADER_AGGRESSIVE if has_aggressive else _PYX_HEADER
        sections =[
            header,
            _PYX_STUB,
            f"
            f"
            f"
            "",
        ]
        for fs in candidates:
            is_aggressive = fs.name in aggressive_funcs
            transformed = self._transform_function(fs, aggressive=is_aggressive)
            if transformed:
                sections.append(transformed)
                sections.append('')
        return '\n'.join(sections)
    def _transform_function(self, fs, aggressive=False):
        import ast
        if not fs.source:
            return None
        try:
            tree = ast.parse(fs.source)
        except SyntaxError:
            return None
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            node.decorator_list = []
            node.returns = None
            for arg in (*node.args.args, *node.args.posonlyargs, *node.args.kwonlyargs):
                arg.annotation = None
            if node.args.vararg:
                node.args.vararg.annotation = None
            if node.args.kwarg:
                node.args.kwarg.annotation = None
            if not node.name.endswith('_vulcan_optimized'):
                node.name = f'{node.name}_vulcan_optimized'
            ast.fix_missing_locations(node)
            try:
                code = ast.unparse(node)
            except Exception:
                return None
            mode_tag = '[AGGRESSIVE]' if aggressive else '[STANDARD]'
            comment = f"
            return f'{comment}\n{code}'
        return None
class HybridIgnite:
    def __init__(self, project_root: str | Path):
        self.root = Path(project_root).resolve()
        self.foundry = self.root / '.doxoade' / 'vulcan' / 'foundry'
        self.bin_dir = self.root / '.doxoade' / 'vulcan' / 'bin'
        self.foundry.mkdir(parents=True, exist_ok=True)
        self.bin_dir.mkdir(parents=True, exist_ok=True)
        self._scanner = HybridScanner()
        self._forge = HybridForge(self.foundry)
    def run(self, target, force=False, on_progress=None, registry=None, watch=True):
        from pathlib import Path
        target_path = Path(target).resolve()
        files = self._collect_files(target_path)
        report = {'files_scanned': 0, 'files_with_hits': 0, 'functions_compiled': 0, 'functions_skipped': 0, 'functions_excluded': 0, 'functions_aggressive': 0, 'total_score': 0, 'modules_generated': [], 'errors': [], 'watch_results': []}
        for py_file in files:
            report['files_scanned'] += 1
            scan = self._scanner.scan(str(py_file))
            if not scan.candidates:
                report['functions_skipped'] += len(scan.skipped)
                continue
            aggressive_funcs = frozenset()
            if registry is not None:
                excluded = registry.excluded_funcs_for_file(str(py_file))
                aggressive_funcs = registry.aggressive_funcs_for_file(str(py_file))
                before = len(scan.candidates)
                scan.candidates = [c for c in scan.candidates if c.name not in excluded]
                excl_n = before - len(scan.candidates)
                report['functions_excluded'] += excl_n
                report['functions_aggressive'] += len([c for c in scan.candidates if c.name in aggressive_funcs])
                if excl_n:
                    self._log(on_progress, f'   \x1b[31m↷ {py_file.name}: {excl_n} função(ões) excluída(s) pelo registry\x1b[0m')
                agg_active = aggressive_funcs & {c.name for c in scan.candidates}
                if agg_active:
                    self._log(on_progress, f"   \x1b[35m⬡ {py_file.name}: retry-agressivo → {', '.join(sorted(agg_active))}\x1b[0m")
            if not scan.candidates:
                report['functions_skipped'] += len(scan.skipped)
                continue
            report['files_with_hits'] += 1
            report['functions_compiled'] += len(scan.candidates)
            report['functions_skipped'] += len(scan.skipped)
            report['total_score'] += scan.total_score
            self._log_progress(on_progress, scan)
            generated = self._forge.generate(scan, aggressive_funcs=aggressive_funcs)
            if not generated:
                report['errors'].append(f'forge falhou: {py_file.name}')
                continue
            module_name = generated.stem
            report['modules_generated'].append(module_name)
            ok, err = self._compile(module_name)
            if ok:
                self._log(on_progress, f'   \x1b[32m✔\x1b[0m {py_file.name} → {module_name} ({len(scan.candidates)} funcs, score={scan.total_score})')
                if watch and registry is not None:
                    wr = self._post_compile_watch(py_file, module_name, registry)
                    if wr:
                        report['watch_results'].append(wr)
            else:
                report['errors'].append(f'{module_name}: {err}')
                self._log(on_progress, f'   \x1b[31m✘\x1b[0m {py_file.name}: {str(err)[:80]}')
        self._print_summary(report, on_progress)
        return report
    def _post_compile_watch(self, py_file, module_name, registry):
        try:
            from .performance_watcher import PerformanceWatcher
            watcher = PerformanceWatcher(project_root=self.root, foundry=self.foundry, bin_dir=self.bin_dir)
            wr = watcher.evaluate(py_file, module_name, update_registry=True)
            return wr
        except Exception:
            return None
    def _compile(self, module_name: str) -> tuple[bool, Optional[str]]:
        try:
            from .environment import VulcanEnvironment
            from .compiler import VulcanCompiler
            env = VulcanEnvironment(self.root)
            compiler = VulcanCompiler(env)
            return compiler.compile(module_name)
        except Exception as exc:
            return (False, str(exc))
    @staticmethod
    def _collect_files(target: Path) -> list[Path]:
        _IGNORE = frozenset({'__init__', '__main__', 'setup', 'forge', 'compiler', 'autopilot', 'bridge', 'advisor', 'environment', 'core', 'pitstop', 'diagnostic', 'guards', 'lab', 'sentinel', 'meta_finder', 'runtime', 'auto_repair', 'artifact_manager', 'compiler_safe'})
        _IGNORE_DIRS = frozenset({'venv', '.git', '__pycache__', 'build', 'dist', '.doxoade', 'tests', 'pytest_temp_dir'})
        if target.is_file() and target.suffix == '.py':
            return [target] if target.stem not in _IGNORE else []
        files = []
        for root, dirs, filenames in os.walk(str(target)):
            dirs[:] = [d for d in dirs if d not in _IGNORE_DIRS]
            for fname in filenames:
                if not fname.endswith('.py'):
                    continue
                stem = Path(fname).stem
                if stem in _IGNORE:
                    continue
                files.append(Path(root) / fname)
        return files
    @staticmethod
    def _log_progress(callback, scan: FileScanResult):
        if not callback:
            return
        path = Path(scan.file_path).name
        lines = [f'   \x1b[33m[HYBRID]\x1b[0m {path} — {len(scan.candidates)} candidato(s):']
        for f in scan.candidates:
            lines.append(f"     • {f.name:<35} score={f.score:>2}  ({', '.join(f.reasons[:3])})")
        callback('\n'.join(lines))
    @staticmethod
    def _log(callback, msg: str):
        if callback:
            callback(msg)
        else:
            print(msg)
    @staticmethod
    def _print_summary(report: dict, callback):
        lines = [f"\n\x1b[36m{'─' * 55}\x1b[0m", '  \x1b[1mHYBRIDFORGE — RESUMO\x1b[0m', f"  Arquivos escaneados  : {report['files_scanned']}", f"  Arquivos com ganho   : {report['files_with_hits']}", f"  Funções compiladas   : {report['functions_compiled']}", f"  Funções ignoradas    : {report['functions_skipped']}", f"  Score acumulado      : {report['total_score']}", f"  Módulos gerados      : {len(report['modules_generated'])}"]
        if report['errors']:
            lines.append(f"  Erros                : {len(report['errors'])}")
            for e in report['errors'][:5]:
                lines.append(f'    └─ {e}')
        lines.append(f"\x1b[36m{'─' * 55}\x1b")
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/hybrid_optimizer.py`
- **Complexity:** 62 | **Status:** stable
- **Functions:** optimize_pyx_file, add, finalize, optimize, _validate, _process_source, _validate
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
from __future__ import annotations
import ast
import re
from dataclasses import dataclass, field
from pathlib import Path
_INT_HINTS = frozenset({'i', 'j', 'k', 'n', 'idx', 'index', 'count', 'pos', 'start', 'end', 'total', 'length', 'size', 'step', 'lineno', 'line_num', 'line_number', 'col', 'offset'})
_FLOAT_HINTS = frozenset({'score', 'weight', 'ratio', 'prob', 'value', 'val', 'acc', 'accumulator', 'mean', 'avg', 'rate', 'delta', 'elapsed', 'duration', 'time_s', 'speedup'})
_BOOL_HINTS = frozenset({'found', 'ok', 'valid', 'eligible', 'enabled', 'active', 'has_loop', 'is_stale', 'changed', 'done', 'success'})
_RE_INT_INIT = re.compile('^(\\s+)(\\w+)\\s*=\\s*0\\s*$')
_RE_FLOAT_INIT = re.compile('^(\\s+)(\\w+)\\s*=\\s*0\\.0\\s*$')
_RE_FOR_RANGE = re.compile('^(\\s*)for\\s+(\\w+)\\s+in\\s+range\\s*\\(')
_RE_LEN_ASSIGN = re.compile('^(\\s+)(\\w+)\\s*=\\s*len\\s*\\((.+?)\\)\\s*$')
_RE_ISINSTANCE = re.compile('isinstance\\s*\\(\\s*\\w+\\s*,\\s*(\\w+)\\s*\\)')
_RE_LIST_INIT = re.compile('^(\\s+)(\\w+)\\s*=\\s*\\[\\s*\\]\\s*$')
_RE_DICT_INIT = re.compile('^(\\s+)(\\w+)\\s*=\\s*\\{\\s*\\}\\s*$')
@dataclass
class OptimizationReport:
    module_name: str
    transformations: list[str] = field(default_factory=list)
    lines_added: int = 0
    estimated_gain: str = '~2×'
    def add(self, description: str):
        self.transformations.append(description)
        self.lines_added += 1
    def finalize(self):
        n = len(self.transformations)
        if n == 0:
            self.estimated_gain = '~2× (sem cdef)'
        elif n < 3:
            self.estimated_gain = '~5-10×'
        elif n < 8:
            self.estimated_gain = '~10-30×'
        else:
            self.estimated_gain = '~30-100×'
class HybridOptimizer:
    def optimize(self, pyx_source: str, module_name: str='unknown') -> tuple[str, OptimizationReport]:
        report = OptimizationReport(module_name=module_name)
        try:
            tree = ast.parse(pyx_source)
            source_lines = pyx_source.splitlines()
            insertions: dict[int, list[tuple[str, str, str]]] = {}
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if not node.body:
                        continue
                    first_stmt = node.body[0]
                    if first_stmt.lineno == node.lineno:
                        continue
                    args = set()
                    for arg in node.args.posonlyargs + node.args.args + node.args.kwonlyargs:
                        args.add(arg.arg)
                    if node.args.vararg:
                        args.add(node.args.vararg.arg)
                    if node.args.kwarg:
                        args.add(node.args.kwarg.arg)
                    globals_nonlocals = set()
                    for child in ast.walk(node):
                        if isinstance(child, (ast.Global, ast.Nonlocal)):
                            for name in child.names:
                                globals_nonlocals.add(name)
                    blocked_names = args | globals_nonlocals
                    cdefs = {}
                    for child in ast.walk(node):
                        if isinstance(child, ast.For) and isinstance(child.iter, ast.Call):
                            if isinstance(child.iter.func, ast.Name) and child.iter.func.id in ('range', 'xrange'):
                                if isinstance(child.target, ast.Name) and child.target.id not in blocked_names:
                                    cdefs[child.target.id] = 'Py_ssize_t'
                        if isinstance(child, ast.Assign) and len(child.targets) == 1:
                            target = child.targets[0]
                            if isinstance(target, ast.Name) and target.id not in blocked_names:
                                var = target.id
                                val = child.value
                                if isinstance(val, ast.Constant):
                                    if type(val.value) is int and val.value == 0:
                                        if var in _INT_HINTS or var.startswith('count') or var.endswith('_count') or var.startswith('total') or var.endswith('_total'):
                                            cdefs[var] = 'long'
                                    elif type(val.value) is float and val.value == 0.0:
                                        if var in _FLOAT_HINTS or var.endswith('_s') or var.endswith('_ms') or var.endswith('_pct'):
                                            cdefs[var] = 'double'
                                    elif type(val.value) is bool:
                                        if var in _BOOL_HINTS:
                                            cdefs[var] = 'bint'
                                elif isinstance(val, ast.Call) and isinstance(val.func, ast.Name):
                                    if val.func.id == 'len':
                                        if var in _INT_HINTS | {'n', 'total', 'count', 'size', 'length'}:
                                            cdefs[var] = 'Py_ssize_t'
                                    elif val.func.id == 'float':
                                        cdefs[var] = 'double'
                                    elif val.func.id == 'int':
                                        cdefs[var] = 'long'
                    if cdefs:
                        def_line_str = source_lines[node.lineno - 1]
                        base_indent = def_line_str[:len(def_line_str) - len(def_line_str.lstrip())]
                        body_indent = base_indent + '    '
                        stmt_line_str = source_lines[first_stmt.lineno - 1]
                        if not body_indent:
                            body_indent = '    '
                        if ast.get_docstring(node):
                            insert_lineno = getattr(first_stmt, 'end_lineno', first_stmt.lineno) + 1
                        else:
                            insert_lineno = first_stmt.lineno
                        if insert_lineno not in insertions:
                            insertions[insert_lineno] = []
                        for var, ctype in cdefs.items():
                            insertions[insert_lineno].append((body_indent, ctype, var))
            if not insertions:
                report.finalize()
                return (pyx_source, report)
            out_lines = source_lines[:]
            for lineno in sorted(insertions.keys(), reverse=True):
                idx = max(0, min(lineno - 1, len(out_lines)))
                for indent, ctype, var in insertions[lineno]:
                    out_lines.insert(idx, f'{indent}cdef {ctype} {var}')
                    report.add(f'cdef {ctype} {var}')
            enriched = '\n'.join(out_lines) + '\n'
            self._validate(enriched)
            report.finalize()
            return (enriched, report)
        except Exception as exc:
            report.transformations = [f'revertido: {exc}']
            report.estimated_gain = '~2× (fallback)'
            return (pyx_source, report)
    @staticmethod
    def _validate(source: str) -> None:
        lines = []
        for line in source.splitlines():
            stripped = line.lstrip()
            if stripped.startswith('cdef ') or stripped.startswith('
                continue
            lines.append(line)
        ast.parse('\n'.join(lines))
    def _process_source(self, source: str, report: OptimizationReport) -> str:
        lines = source.splitlines()
        result = []
        _buf_i = []
        in_function = False
        func_indent = 0
        in_loop = False
        loop_indent = 0
        loop_cdefs_done: set[str] = set()
        func_cdefs_done: set[str] = set()
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            if stripped.startswith('def ') and (not stripped.startswith('def _Stub')):
                in_function = True
                func_indent = indent
                in_loop = False
                loop_cdefs_done = set()
                func_cdefs_done = set()
                result.append(line)
                _buf_i.append(1)
                continue
            if in_function and stripped and (indent <= func_indent) and (not stripped.startswith('
                if not stripped.startswith('def '):
                    in_function = False
                    in_loop = False
            if not in_function:
                result.append(line)
                _buf_i.append(1)
                continue
            inner_indent = ' ' * indent
            m = _RE_FOR_RANGE.match(line)
            if m:
                var = m.group(2)
                if var not in loop_cdefs_done and var not in func_cdefs_done:
                    ctype = 'int' if len(var) <= 2 else 'Py_ssize_t'
                    result.append(f'{inner_indent}cdef {ctype} {var}')
                    report.add(f'cdef {ctype} {var}  
                    loop_cdefs_done.add(var)
                in_loop = True
                loop_indent = indent
                result.append(line)
                _buf_i.append(1)
                continue
            if in_loop and stripped and (indent <= loop_indent) and (not _RE_FOR_RANGE.match(line)):
                in_loop = False
                loop_cdefs_done = set()
            m = _RE_INT_INIT.match(line)
            if m:
                var = m.group(2)
                if var in _INT_HINTS or var.startswith('count') or var.startswith('total') or var.endswith('_count') or var.endswith('_total'):
                    if var not in func_cdefs_done:
                        result.append(f'{inner_indent}cdef long {var} = 0')
                        report.add(f'cdef long {var} = 0  
                        func_cdefs_done.add(var)
                        _buf_i.append(1)
                        continue
            m = _RE_FLOAT_INIT.match(line)
            if m:
                var = m.group(2)
                if var in _FLOAT_HINTS or var.endswith('_s') or var.endswith('_ms'):
                    if var not in func_cdefs_done:
                        result.append(f'{inner_indent}cdef double {var} = 0.0')
                        report.add(f'cdef double {var} = 0.0  
                        func_cdefs_done.add(var)
                        _buf_i.append(1)
                        continue
            m = _RE_LEN_ASSIGN.match(line)
            if m and (not in_loop):
                var = m.group(2)
                expr = m.group(3)
                if var not in func_cdefs_done and var in _INT_HINTS | {'n', 'total', 'count'}:
                    result.append(f'{inner_indent}cdef int {var} = len({expr})')
                    report.add(f'cdef int {var} = len(...)  
                    func_cdefs_done.add(var)
                    _buf_i.append(1)
                    continue
            m = _RE_LIST_INIT.match(line)
            if m:
                var = m.group(2)
                lookahead = '\n'.join(lines[i + 1:i + 20])
                if f'{var}.append(' in lookahead:
                    result.append(line)
                    result.append(f'{inner_indent}
                    _buf_i.append(1)
                    continue
            bool_match = re.match('^(\\s+)(\\w+)\\s*=\\s*(True|False)\\s*$', line)
            if bool_match:
                var = bool_match.group(2)
                if var in _BOOL_HINTS and var not in func_cdefs_done:
                    val = bool_match.group(3)
                    result.append(f"{inner_indent}cdef bint {var} = {('1' if val == 'True' else '0')}")
                    report.add(f'cdef bint {var}  
                    func_cdefs_done.add(var)
                    _buf_i.append(1)
                    continue
            result.append(line)
            _buf_i.append(1)
        return '\n'.join(result)
    @staticmethod
    def _validate(source: str) -> None:
        python_only = '\n'.join((line for line in source.splitlines() if not line.strip().startswith('cdef ') and (not line.strip().startswith('
        try:
            ast.parse(python_only)
        except SyntaxError as e:
            raise SyntaxError(f'Python inválido após otimização: {e}') from e
def optimize_pyx_file(pyx_path: Path) -> tuple[Path, OptimizationReport]:
    optimizer = HybridOptimizer()
    module_name = pyx_path.stem
    try:
        source = pyx_path.read_text(encoding='utf-8')
        enriched, report = optimizer.optimize(source, module_name)
        if enriched != source:
            pyx_path.write_text(enriched, encoding='utf-8')
        return (pyx_path, report)
    except Exception as exc:
        report = OptimizationReport(module_name=module_name)
        report.transformations = [f'optimize_pyx_file falhou: {exc}']
        report.estimated_gain = '~2× (fallback)'
        return (pyx_path, report)
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/import_translate.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** __init__, find_spec

```python
import importlib.util
from pathlib import Path
class ImportTranslator:
    def __init__(self, base_dir: Path, mapping: dict[str, str]):
        self.base_dir = base_dir
        self.mapping = mapping
    def find_spec(self, fullname, path, target=None):
        for src, dst in self.mapping.items():
            if fullname == src or fullname.startswith(src + '.'):
                rel = fullname[len(src):].lstrip('.')
                real_mod = f'{dst}.{rel}' if rel else dst
                try:
                    return importlib.util.find_spec(real_mod)
                except ModuleNotFoundError:
                    return None
        return None
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/indent_fixer.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** perform_indent_surgery

```python
import re
import os
def perform_indent_surgery(file_path):
    if not os.path.exists(file_path): return False
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()
    new_lines = []
    changed = False
    for i, line in enumerate(lines):
        match = re.match(r"^(\s{1,3})(import|from|_dox|chief_heartbeat|try:|except|finally)", line)
        if match:
            correct_indent = ""
            for prev_idx in range(i - 1, -1, -1):
                prev_line = lines[prev_idx]
                if prev_line.strip() and not prev_line.strip().startswith('
                    indent_match = re.match(r"^(\s*)", prev_line)
                    correct_indent = indent_match.group(1) if indent_match else ""
                    if prev_line.strip().endswith(':'):
                        correct_indent += "    "
                    break
            cleaned_line = correct_indent + line.lstrip()
            if cleaned_line != line:
                new_lines.append(cleaned_line)
                changed = True
                continue
        new_lines.append(line)
    if changed:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
        return True
    return False
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/lab.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** __init__, verify, get_report

```python
import time
class VulcanEquivalenceLab:
    def __init__(self, func_name):
        self.func_name = func_name
        self.stats = {'py_time': 0.0, 'native_time': 0.0, 'speedup': 0.0}
    def verify(self, py_func, native_func, *args, **kwargs):
        t0 = time.perf_counter()
        py_result = py_func(*args, **kwargs)
        self.stats['py_time'] = time.perf_counter() - t0
        try:
            t1 = time.perf_counter()
            native_result = native_func(*args, **kwargs)
            self.stats['native_time'] = time.perf_counter() - t1
        except Exception as e:
            return (False, f'Crash em Tempo de Execução Nativa: {e}')
        if py_result != native_result:
            return (False, f'Divergência Lógica: Python({py_result}) != Native({native_result})')
        if self.stats['native_time'] > 0:
            self.stats['speedup'] = self.stats['py_time'] / self.stats['native_time']
        return (True, py_result)
    def get_report(self):
        return self.stats
```

### ⚡ [Hades] `doxoade/tools/vulcan/lazy_loader.py`
- **Complexity:** 61 | **Status:** stable
- **Functions:** analyze_module_safety, install, uninstall, get_finder, load_policy, save_policy, __init__, _set, acquire, release, is_loading, __init__, __bool__, __repr__, analyze_source, analyze_file, _check_stmt, _check_call, _is_main_guard, __init__, __repr__, __init__, add, remove, validate, allows, to_dict, from_dict, __init__, create_module, exec_module, __init__, _should_lazy, find_spec, invalidate_caches, _delegate, pause, resume, mark_loaded, get_stats

```python
from __future__ import annotations
import ast
import fnmatch
import importlib.abc
import importlib.machinery
import importlib.util
import sys
import threading
import time
from pathlib import Path
from typing import Optional
class _LoadGuard:
    def __init__(self) -> None:
        self._local = threading.local()
    def _set(self) -> set[str]:
        if not hasattr(self._local, 'loading'):
            self._local.loading = set()
        return self._local.loading
    def acquire(self, name: str) -> bool:
        s = self._set()
        if name in s:
            return False
        s.add(name)
        return True
    def release(self, name: str) -> None:
        self._set().discard(name)
    def is_loading(self, name: str) -> bool:
        return name in self._set()
_load_guard = _LoadGuard()
class SafetyResult:
    SAFE = 'safe'
    WARNING = 'warning'
    UNSAFE = 'unsafe'
    def __init__(self, level: str, reasons: list[str]) -> None:
        self.level = level
        self.reasons = reasons
        self.safe = level == self.SAFE
    def __bool__(self) -> bool:
        return self.safe
    def __repr__(self) -> str:
        return f'SafetyResult({self.level!r}, {self.reasons!r})'
class _SafetyAnalyzer:
    _UNSAFE_CALLS: frozenset[tuple[str, str]] = frozenset({('atexit', 'register'), ('signal', 'signal'), ('signal', 'set_wakeup_fd'), ('sys', 'setprofile'), ('sys', 'settrace'), ('faulthandler', 'enable'), ('faulthandler', 'register')})
    _WARNING_CALLS: frozenset[tuple[str, str]] = frozenset({('threading', 'Thread'), ('threading', 'Timer'), ('multiprocessing', 'Process'), ('concurrent.futures', 'ThreadPoolExecutor'), ('concurrent.futures', 'ProcessPoolExecutor')})
    def analyze_source(self, source: str, filename: str='<unknown>') -> SafetyResult:
        try:
            tree = ast.parse(source, filename=filename)
        except SyntaxError as e:
            return SafetyResult(SafetyResult.WARNING, [f'SyntaxError ao parsear ({e}) — análise incompleta'])
        reasons: list[str] = []
        for node in ast.iter_child_nodes(tree):
            self._check_stmt(node, reasons)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Subscript) and isinstance(target.value, ast.Attribute) and isinstance(target.value.value, ast.Name) and (target.value.value.id == 'sys') and (target.value.attr == 'modules'):
                        reasons.append(f'L{node.lineno}: sys.modules[...] = ... [UNSAFE — monkey-patch direto]')
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                fn = node.func
                if fn.attr in ('insert', 'append', 'remove') and isinstance(fn.value, ast.Attribute) and isinstance(fn.value.value, ast.Name) and (fn.value.value.id == 'sys') and (fn.value.attr == 'meta_path'):
                    reasons.append(f'L{node.lineno}: sys.meta_path.{fn.attr}() [UNSAFE — modifica import machinery]')
        level = SafetyResult.SAFE
        for r in reasons:
            if 'UNSAFE' in r:
                level = SafetyResult.UNSAFE
                break
            if 'WARNING' in r and level == SafetyResult.SAFE:
                level = SafetyResult.WARNING
        return SafetyResult(level, reasons)
    def analyze_file(self, path: Path) -> SafetyResult:
        try:
            source = path.read_text(encoding='utf-8', errors='replace')
        except OSError as e:
            return SafetyResult(SafetyResult.WARNING, [f'Não foi possível ler {path}: {e}'])
        return self.analyze_source(source, str(path))
    def _check_stmt(self, node: ast.AST, reasons: list[str]) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            self._check_call(node.value, node.lineno, reasons)
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            value = getattr(node, 'value', None)
            if value and isinstance(value, ast.Call):
                self._check_call(value, getattr(node, 'lineno', 0), reasons)
        if isinstance(node, ast.If):
            if not self._is_main_guard(node.test):
                for child in ast.iter_child_nodes(node):
                    self._check_stmt(child, reasons)
        if isinstance(node, (ast.Try, ast.With)):
            for child in ast.iter_child_nodes(node):
                self._check_stmt(child, reasons)
    def _check_call(self, call: ast.Call, lineno: int, reasons: list[str]) -> None:
        func = call.func
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
            pair = (func.value.id, func.attr)
            if pair in self._UNSAFE_CALLS:
                reasons.append(f'L{lineno}: {func.value.id}.{func.attr}() [UNSAFE]')
                return
            if pair in self._WARNING_CALLS:
                reasons.append(f'L{lineno}: {func.value.id}.{func.attr}() [WARNING — objeto criado em módulo level]')
        if isinstance(func, ast.Attribute) and func.attr == 'start' and isinstance(func.value, ast.Call):
            inner = func.value.func
            if isinstance(inner, ast.Attribute) and isinstance(inner.value, ast.Name):
                if (inner.value.id, inner.attr) in self._WARNING_CALLS:
                    reasons.append(f'L{lineno}: {inner.value.id}.{inner.attr}(...).start() [WARNING — thread iniciada em módulo level]')
    @staticmethod
    def _is_main_guard(node: ast.expr) -> bool:
        return isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], ast.Eq) and isinstance(node.left, ast.Name) and (node.left.id == '__name__') and (len(node.comparators) == 1) and isinstance(node.comparators[0], ast.Constant) and (node.comparators[0].value == '__main__')
_safety_analyzer = _SafetyAnalyzer()
def analyze_module_safety(module_name: str, search_paths: list[Path] | None=None, project_root: Path | None=None) -> SafetyResult:
    if project_root and (module_name.endswith('.py') or '/' in module_name or '\\' in module_name):
        candidate = (project_root / module_name).resolve()
        if candidate.exists():
            return _safety_analyzer.analyze_file(candidate)
        return SafetyResult(SafetyResult.WARNING, [f'Arquivo não encontrado: {candidate}'])
    try:
        spec = importlib.util.find_spec(module_name)
        if spec and spec.origin:
            if spec.origin.endswith('.py'):
                return _safety_analyzer.analyze_file(Path(spec.origin))
            if spec.origin.endswith(('.pyd', '.so', '.dll')):
                return SafetyResult(SafetyResult.SAFE, ['Extensão C — LazyLoader não intercepta (sem exec_module).'])
    except (ModuleNotFoundError, ValueError, AttributeError):
        pass
    parts = module_name.split('.')
    rel = Path(*parts[:-1]) / (parts[-1] + '.py') if len(parts) > 1 else Path(parts[0] + '.py')
    roots = []
    if project_root:
        roots.append(project_root)
    roots.extend(search_paths or [Path(p) for p in sys.path if p])
    for base in roots:
        candidate = base / rel
        if candidate.exists():
            return _safety_analyzer.analyze_file(candidate)
    return SafetyResult(SafetyResult.WARNING, ['Arquivo .py não encontrado — análise impossível'])
class ValidationResult:
    STATUS_OK = 'ok'
    STATUS_PROTECTED = 'protected'
    STATUS_INACTIVE = 'inactive'
    def __init__(self, status: str, reason: str='') -> None:
        self.status = status
        self.reason = reason
        self.ok = status == self.STATUS_OK
    def __repr__(self) -> str:
        return f'ValidationResult({self.status!r}, {self.reason!r})'
class AccessPolicy:
    MODE_WHITELIST = 'whitelist'
    MODE_BLACKLIST = 'blacklist'
    def __init__(self, mode: str=MODE_WHITELIST, patterns: list[str] | None=None) -> None:
        self.mode = mode
        self.patterns = list(patterns or [])
        self._lock = threading.Lock()
    def add(self, pattern: str) -> bool:
        with self._lock:
            if pattern not in self.patterns:
                self.patterns.append(pattern)
                return True
            return False
    def remove(self, pattern: str) -> bool:
        with self._lock:
            before = len(self.patterns)
            self.patterns = [p for p in self.patterns if p != pattern]
            return len(self.patterns) < before
    def validate(self, pattern: str) -> ValidationResult:
        if pattern in _NEVER_LAZY:
            return ValidationResult(ValidationResult.STATUS_PROTECTED, f"'{pattern}' está em _NEVER_LAZY (módulo crítico). O finder ignora este módulo independentemente da política.")
        for prefix in _NEVER_LAZY_PREFIXES:
            if pattern == prefix or pattern.startswith(prefix + '.') or pattern.startswith(prefix + '_'):
                return ValidationResult(ValidationResult.STATUS_PROTECTED, f"'{pattern}' tem prefixo protegido '{prefix}'. O finder ignora este módulo independentemente da política.")
        return ValidationResult(ValidationResult.STATUS_OK)
    def allows(self, module_name: str) -> bool:
        with self._lock:
            patterns = self.patterns
        matched = any((module_name == p or module_name.startswith(p + '.') or fnmatch.fnmatchcase(module_name, p) for p in patterns))
        return matched if self.mode == self.MODE_WHITELIST else not matched
    def to_dict(self) -> dict:
        return {'mode': self.mode, 'patterns': list(self.patterns)}
    @classmethod
    def from_dict(cls, d: dict) -> 'AccessPolicy':
        return cls(mode=d.get('mode', cls.MODE_WHITELIST), patterns=d.get('patterns', []))
_NEVER_LAZY: frozenset[str] = frozenset({'sys', 'builtins', '_thread', '_io', '_abc', '_warnings', '_codecs', '_signal', '_collections', '_functools', '_operator', '_heapq', '_bisect', '_random', '_struct', '_datetime', '_weakref', '_weakrefset', '_sre', '_locale', 'importlib', 'importlib.abc', 'importlib.machinery', 'importlib.util', 'importlib._bootstrap', 'importlib._bootstrap_external', '_frozen_importlib', '_frozen_importlib_external', 'abc', 'types', 'warnings', 'codecs', 'io', 'os', 'os.path', 'posixpath', 'ntpath', 'genericpath', 'pathlib', 'threading', 'functools', 'operator', 'contextlib', 'collections', 'collections.abc', 'fnmatch', 'json', 're', 'ast', 'dis', '_doxoade_vulcan_runtime', '_doxoade_vulcan_embedded', '_doxoade_vulcan_lazy', 'click', 'click.core', 'click.decorators', 'click.exceptions', 'click.formatting', 'click.globals', 'click.termui', 'click.types', 'click.utils', 'logging', 'logging.handlers'})
_NEVER_LAZY_PREFIXES: tuple[str, ...] = ('_frozen', 'encodings', 'importlib', '_doxoade', 'doxoade', '_collections_abc')
class _LoadGuardedLoader(importlib.abc.Loader):
    def __init__(self, lazy_loader: importlib.util.LazyLoader, name: str) -> None:
        self._lazy = lazy_loader
        self._name = name
    def create_module(self, spec):
        return self._lazy.create_module(spec)
    def exec_module(self, module) -> None:
        if not _load_guard.acquire(self._name):
            return
        try:
            self._lazy.exec_module(module)
        finally:
            _load_guard.release(self._name)
class VulcanLazyFinder(importlib.abc.MetaPathFinder):
    def __init__(self, policy: AccessPolicy) -> None:
        self.policy = policy
        self._active = True
        self._lock = threading.Lock()
        self._stats: dict[str, dict] = {}
    def _should_lazy(self, fullname: str) -> bool:
        if not self._active:
            return False
        if fullname in _NEVER_LAZY:
            return False
        for prefix in _NEVER_LAZY_PREFIXES:
            if fullname == prefix or fullname.startswith(prefix + '.') or fullname.startswith(prefix + '_'):
                return False
        if _load_guard.is_loading(fullname):
            return False
        return self.policy.allows(fullname)
    def find_spec(self, fullname, path, target=None):
        if fullname in sys.modules:
            return None
        if not self._should_lazy(fullname):
            return None
        t0 = time.monotonic()
        spec = self._delegate(fullname, path, target)
        dt = (time.monotonic() - t0) * 1000
        if spec is None or spec.loader is None:
            return None
        if not hasattr(spec.loader, 'exec_module'):
            return None
        try:
            inner = importlib.util.LazyLoader(spec.loader)
            spec.loader = _LoadGuardedLoader(inner, fullname)
        except Exception:
            return None
        with self._lock:
            e = self._stats.setdefault(fullname, {'hits': 0, 'loaded': False, 'defer_ms': 0.0, 'load_ms': 0.0})
            e['hits'] += 1
            e['defer_ms'] += dt
        return spec
    def invalidate_caches(self) -> None:
        for f in sys.meta_path:
            if f is not self:
                fn = getattr(f, 'invalidate_caches', None)
                if callable(fn):
                    try:
                        fn()
                    except Exception:
                        pass
    def _delegate(self, fullname, path, target):
        for finder in sys.meta_path:
            if finder is self:
                continue
            fn = getattr(finder, 'find_spec', None)
            if not callable(fn):
                continue
            try:
                spec = fn(fullname, path, target)
                if spec is not None:
                    return spec
            except Exception:
                continue
        return None
    def pause(self) -> None:
        self._active = False
    def resume(self) -> None:
        self._active = True
    def mark_loaded(self, module_name: str, load_ms: float=0.0) -> None:
        with self._lock:
            if module_name in self._stats:
                self._stats[module_name]['loaded'] = True
                self._stats[module_name]['load_ms'] += load_ms
    def get_stats(self) -> dict[str, dict]:
        with self._lock:
            return {k: dict(v) for k, v in self._stats.items()}
_installed_finder: Optional[VulcanLazyFinder] = None
_install_lock = threading.Lock()
def install(policy: Optional[AccessPolicy]=None, position: int=0) -> VulcanLazyFinder:
    global _installed_finder
    with _install_lock:
        if _installed_finder is not None and _installed_finder in sys.meta_path:
            return _installed_finder
        finder = VulcanLazyFinder(policy or AccessPolicy())
        sys.meta_path.insert(position, finder)
        _installed_finder = finder
        return finder
def uninstall() -> bool:
    global _installed_finder
    with _install_lock:
        if _installed_finder is None:
            return False
        try:
            sys.meta_path.remove(_installed_finder)
        except ValueError:
            pass
        _installed_finder = None
        return True
def get_finder() -> Optional[VulcanLazyFinder]:
    return _installed_finder
def load_policy(config_path: Path) -> AccessPolicy:
    import json
    try:
        if config_path.exists():
            return AccessPolicy.from_dict(json.loads(config_path.read_text(encoding='utf-8')))
    except Exception:
        pass
    return AccessPolicy()
def save_policy(policy: AccessPolicy, config_path: Path) -> bool:
    import json
    try:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(json.dumps(policy.to_dict(), indent=2, ensure_ascii=False), encoding='utf-8')
        return True
    except Exception:
        return False
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/lib_forge.py`
- **Complexity:** 51 | **Status:** stable
- **Functions:** __init__, compile_library, _find_in_venv, _get_site_packages_dirs, _copy_sources, _optimize_sources, _print_opt_summary, _promote_to_lib_bin, _ignore, process_file
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import shutil
import sys
import tempfile
import os
import concurrent.futures
import threading
from pathlib import Path
from doxoade.commands.vulcan_cmd.vulcan_cmd_forge import ignite
_thread_local = threading.local()
class LibForge:
    _NATIVE_HEAVY_LIBS = frozenset({'numpy', 'pandas', 'scipy', 'torch', 'tensorflow', 'cv2', 'opencv-python', 'matplotlib', 'pygame', 'kivy', 'pyqt5', 'pyside2', 'pyside6', 'grpcio', 'cryptography', 'pillow', 'pil', 'lxml', 'sqlalchemy'})
    def __init__(self, project_root: str):
        self.root = Path(project_root)
        self.lib_bin_dir = self.root / '.doxoade' / 'vulcan' / 'lib_bin'
        self.lib_bin_dir.mkdir(parents=True, exist_ok=True)
    def compile_library(self, lib_name: str, run_optimizer: bool=True, simd_ctx=None) -> tuple[bool, str]:
        if lib_name.lower() in self._NATIVE_HEAVY_LIBS:
            return (False, f"[EVASÃO DE RISCO] A biblioteca '{lib_name}' possui núcleo nativo (C/C++).\n   O Vulcan bloqueou a forja desta biblioteca para evitar degradação\n   de performance causada pelo overhead da C-API (Paradoxo Cython).")
        with tempfile.TemporaryDirectory(prefix=f'vulcan_lib_{lib_name}_') as temp_dir:
            work_dir = Path(temp_dir)
            _simd_cflags: list[str] = []
            _simd_label = ''
            if simd_ctx is not None:
                try:
                    caps = simd_ctx.effective_caps()
                    _simd_cflags = list(caps.cflags)
                    _simd_label = caps.best.upper()
                    print(f"   > [SIMD] {_simd_label} — flags: {' '.join(_simd_cflags)}")
                except Exception as exc:
                    print(f'   > [SIMD] Falha ao resolver caps ({exc}) — compilando sem SIMD.')
                    _simd_cflags = []
            print(f"   > Localizando '{lib_name}' no site-packages...")
            source_path = self._find_in_venv(lib_name)
            if not source_path:
                return (False, f"Biblioteca '{lib_name}' não encontrada no site-packages.")
            print(f'   > Encontrada em: {source_path}')
            print('   > Copiando fontes .py para área temporária de trabalho...')
            try:
                work_copy = self._copy_sources(source_path, work_dir)
            except Exception as e:
                return (False, f'Falha ao copiar fontes: {e}')
            py_count = sum((1 for _ in work_copy.rglob('*.py')))
            print(f'   > {py_count} arquivo(s) .py copiado(s) para análise.')
            if py_count == 0:
                return (False, f"'{lib_name}' não possui arquivos .py copiáveis.")
            opt_stats: dict = {'files_processed': 0, 'files_optimized': 0, 'files_skipped': 0, 'bytes_saved': 0, 'docstrings_removed': 0, 'dead_branches': 0, 'imports_removed': 0, 'locals_minified': 0}
            if run_optimizer:
                print('   > [OPT] Otimizando fontes (dead code, imports, docstrings, locals)...')
                opt_stats = self._optimize_sources(work_copy)
                self._print_opt_summary(opt_stats)
            else:
                print('   > [OPT] Otimização de fontes ignorada (run_optimizer=False).')
            from .hybrid_forge import HybridIgnite
            from .object_reduction import reduce_source
            from .hybrid_optimizer import optimize_pyx_file
            base_ignite = HybridIgnite(self.root)
            files = base_ignite._collect_files(work_copy)
            modules_generated = []
            functions_compiled = 0
            functions_skipped = 0
            errors: list[str] = []
            compile_lock = threading.Lock()
            max_workers = os.cpu_count() or 3
            simd_suffix = f' + SIMD {_simd_label}' if _simd_label else ''
            print(f'   > Forjando candidatos em PARALELO ({max_workers} workers{simd_suffix})...')
            def process_file(py_file: Path):
                if not hasattr(_thread_local, 'ignite'):
                    _thread_local.ignite = HybridIgnite(self.root)
                local_ignite = _thread_local.ignite
                try:
                    scan = local_ignite._scanner.scan(str(py_file))
                except Exception as e:
                    return (False, None, 0, f'{py_file.name}: Falha no scanner ({e})')
                skipped_list = getattr(scan, 'skipped', [])
                if not getattr(scan, 'candidates', None):
                    return (False, None, len(skipped_list), None)
                try:
                    for candidate in scan.candidates:
                        if hasattr(candidate, 'name') and isinstance(candidate.name, str):
                            candidate.name = sys.intern(candidate.name)
                except Exception:
                    pass
                try:
                    pyx_path = local_ignite._forge.generate(scan)
                except Exception as e:
                    return (False, None, 0, f'{py_file.name}: Falha ao gerar .pyx ({e})')
                if not pyx_path:
                    return (False, None, 0, f'{py_file.name}: Arquivo .pyx não retornou')
                try:
                    source = pyx_path.read_text(encoding='utf-8')
                    red_result = reduce_source(source, pyx_path, level=1, is_pyx=True)
                    if getattr(red_result, 'has_changes', False):
                        pyx_path.write_text(red_result.transformed, encoding='utf-8')
                except Exception:
                    pass
                try:
                    optimized_pyx_path, _ = optimize_pyx_file(pyx_path)
                    if optimized_pyx_path:
                        pyx_path = optimized_pyx_path
                except Exception:
                    pass
                with compile_lock:
                    if _simd_cflags:
                        try:
                            ok, err = local_ignite._compile(pyx_path.stem, extra_cflags=_simd_cflags)
                        except TypeError:
                            ok, err = local_ignite._compile(pyx_path.stem)
                    else:
                        ok, err = local_ignite._compile(pyx_path.stem)
                if ok:
                    return (True, pyx_path.stem, len(scan.candidates), py_file.name)
                else:
                    return (False, None, 0, f'{py_file.name}: {err}')
            with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = {executor.submit(process_file, f): f for f in files}
                for future in concurrent.futures.as_completed(futures):
                    try:
                        success, mod_stem, count, extra = future.result()
                        if success:
                            modules_generated.append(mod_stem)
                            functions_compiled += count
                            print(f'     ✔ {extra} compilado ({count} funções otimizadas)')
                        elif extra:
                            errors.append(extra)
                        else:
                            functions_skipped += count
                    except Exception as e:
                        errors.append(f'Erro crítico na thread: {e}')
            if not modules_generated:
                if errors:
                    return (False, f'Compilação falhou em todos os módulos.\nErros ({len(errors)}):\n' + '\n'.join(errors[:3]))
                return (False, f"Nenhuma função elegível encontrada em '{lib_name}' ({functions_skipped} descartadas por I/O ou estado mutável).")
            print(f'   > Promovendo {len(modules_generated)} binários para lib_bin...')
            bin_dir = self.root / '.doxoade' / 'vulcan' / 'bin'
            moved, failed = self._promote_to_lib_bin(bin_dir, modules_generated)
            bytes_saved = opt_stats.get('bytes_saved', 0)
            simd_line = f'\n   SIMD aplicado    : {_simd_label}' if _simd_label else ''
            summary = f"Biblioteca '{lib_name}' forjada com sucesso!\n   Binários gerados : {len(moved)}\n   Funções nativas  : {functions_compiled}\n   Falhas no link   : {len(failed)}\n   Fontes otimizados: {opt_stats.get('files_optimized', 0)}/{opt_stats.get('files_processed', 0)} arquivos ({bytes_saved:,} bytes economizados){simd_line}"
            return (True, summary)
    def _find_in_venv(self, lib_name: str) -> Path | None:
        import sys
        import importlib.util
        from pathlib import Path
        site_dirs = self._get_site_packages_dirs()
        old_path = list(sys.path)
        for d in reversed(site_dirs):
            if d not in sys.path:
                sys.path.insert(0, d)
        try:
            variants_to_try = [lib_name, lib_name.replace('-', '_'), lib_name.replace('_', '-')]
            for variant in variants_to_try:
                try:
                    spec = importlib.util.find_spec(variant)
                    if spec is not None:
                        if spec.submodule_search_locations:
                            return Path(next(iter(spec.submodule_search_locations)))
                        elif spec.origin:
                            return Path(spec.origin).parent
                except Exception:
                    pass
        finally:
            sys.path = old_path
        base = lib_name.lower()
        name_variants = {lib_name, base, base.replace('-', '_'), base.replace('_', '-'), lib_name.replace('-', '_'), lib_name.replace('_', '-')}
        for sp in site_dirs:
            sp_path = Path(sp)
            if not sp_path.is_dir():
                continue
            for variant in name_variants:
                candidate = sp_path / variant
                if candidate.is_dir() and (candidate / '__init__.py').exists():
                    return candidate
            try:
                for item in sp_path.iterdir():
                    if not item.is_dir():
                        continue
                    if item.name.lower() not in {v.lower() for v in name_variants}:
                        continue
                    if (item / '__init__.py').exists():
                        return item
            except PermissionError:
                continue
        return None
    @staticmethod
    def _get_site_packages_dirs() -> list[str]:
        import os
        import site
        from pathlib import Path
        import sys
        dirs: list[str] = []
        venv = os.environ.get('VIRTUAL_ENV')
        if venv:
            venv_path = Path(venv)
            win_site = venv_path / 'Lib' / 'site-packages'
            if win_site.exists():
                dirs.append(str(win_site))
            lib_path = venv_path / 'lib'
            if lib_path.exists():
                for p in lib_path.glob('python*/site-packages'):
                    if p.is_dir():
                        dirs.append(str(p))
        try:
            dirs.extend(site.getsitepackages())
        except AttributeError:
            pass
        try:
            user_sp = site.getusersitepackages()
            if user_sp and user_sp not in dirs:
                dirs.append(user_sp)
        except AttributeError:
            pass
        for p in sys.path:
            if ('site-packages' in p or 'dist-packages' in p) and p not in dirs:
                dirs.append(p)
        seen = set()
        return [x for x in dirs if not (x in seen or seen.add(x))]
    @staticmethod
    def _copy_sources(source_path: Path, work_dir: Path) -> Path:
        dest = work_dir / source_path.name
        _SKIP_DIRS = frozenset({'__pycache__', 'tests', 'test', 'testing', 'docs', 'doc', 'examples', 'benchmarks'})
        _SKIP_SUFFIXES = frozenset({'.pyc', '.pyo', '.pyd', '.so', '.pyx', '.pxd', '.c', '.h', '.cpp'})
        def _ignore(dir_: str, names: list[str]) -> set[str]:
            ignored: set[str] = set()
            for name in names:
                p = Path(dir_) / name
                if p.is_dir() and (name in _SKIP_DIRS or name.startswith('test_') or name.endswith('_test')):
                    ignored.add(name)
                elif p.is_file() and p.suffix in _SKIP_SUFFIXES:
                    ignored.add(name)
            return ignored
        shutil.copytree(str(source_path), str(dest), ignore=_ignore)
        return dest
    @staticmethod
    def _optimize_sources(work_copy: Path) -> dict:
        try:
            from .lib_optimizer import LibOptimizer
            optimizer = LibOptimizer()
            return optimizer.optimize_directory(work_copy)
        except Exception as exc:
            print(f'   > [OPT] Optimizer falhou ({exc}) — compilando fontes não-otimizados.')
            return {'files_processed': 0, 'files_optimized': 0, 'files_skipped': 0, 'bytes_saved': 0, 'docstrings_removed': 0, 'dead_branches': 0, 'imports_removed': 0, 'locals_minified': 0}
    @staticmethod
    def _print_opt_summary(stats: dict) -> None:
        if stats['files_optimized'] == 0:
            print(f"   > [OPT] Sem transformações aplicadas ({stats['files_skipped']} arquivo(s) sem ganho).")
            return
        parts = []
        if stats['docstrings_removed']:
            parts.append(f"{stats['docstrings_removed']} docstrings")
        if stats['dead_branches']:
            parts.append(f"{stats['dead_branches']} dead branches")
        if stats['imports_removed']:
            parts.append(f"{stats['imports_removed']} imports não usados")
        if stats['locals_minified']:
            parts.append(f"{stats['locals_minified']} vars locais")
        detail = f"({', '.join(parts)})" if parts else ''
        saved_kb = stats['bytes_saved'] / 1024
        print(f"   > [OPT] {stats['files_optimized']}/{stats['files_processed']} arquivo(s) otimizados — {saved_kb:.1f} KB economizados {detail}")
    def _promote_to_lib_bin(self, bin_dir: Path, modules: list[str]) -> tuple[list, list]:
        moved, failed = ([], [])
        ext = '.pyd' if sys.platform == 'win32' else '.so'
        for mod in modules:
            candidates = list(bin_dir.glob(f'{mod}*{ext}'))
            if candidates:
                src = candidates[0]
                dst = self.lib_bin_dir / src.name
                try:
                    shutil.move(str(src), str(dst))
                    moved.append(dst)
                    print(f'   > ✔ {src.name} instalado em lib_bin/')
                except Exception as e:
                    failed.append(f'{mod}: {e}')
            else:
                failed.append(f'{mod}: binário não encontrado em {bin_dir}')
        return (moved, failed)
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/lib_optimizer.py`
- **Complexity:** 79 | **Status:** stable
- **Functions:** _worker_optimize_file, _call_name, bytes_saved, was_changed, _uses_structural_meta, optimize_file, optimize_directory, _has_scope_accessor, compact_lines_safely, __init__, _strip, visit_Module, visit_FunctionDef, visit_ClassDef, __init__, _always_false, _always_true, visit_If, visit_While, __init__, process, _collect_used_names, __init__, visit_Import, __init__, _combine, generic_visit, __init__, visit_FunctionDef, _minify, _all_names_in, _gen_name, __init__, visit_Name, visit_arg, visit_FunctionDef, visit_Lambda, __init__, _get_alias, visit_ImportFrom, visit_Import, visit_Name, __init__, _short_name_generator, get_indent, __init__, visit_Call, visit_Global, visit_Nonlocal, visit_Name, visit_Import, visit_ImportFrom
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
from __future__ import annotations
import ast
import os
import string
import itertools
import concurrent.futures
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
try:
    _ast_unparse = ast.unparse
except AttributeError:
    try:
        import astor
        _ast_unparse = astor.to_source
    except Exception:
        _ast_unparse = None
@dataclass
class FileOptReport:
    path: str
    original_bytes: int = 0
    final_bytes: int = 0
    docstrings_removed: int = 0
    dead_branches: int = 0
    imports_removed: int = 0
    locals_minified: int = 0
    skipped: bool = False
    skip_reason: str = ''
    @property
    def bytes_saved(self) -> int:
        return max(0, self.original_bytes - self.final_bytes)
    @property
    def was_changed(self) -> bool:
        return not self.skipped and self.bytes_saved > 0
_opt_thread_local = __import__('threading').local()
def _worker_optimize_file(path: Path) -> FileOptReport:
    if not hasattr(_opt_thread_local, 'optimizer'):
        _opt_thread_local.optimizer = LibOptimizer()
    return _opt_thread_local.optimizer.optimize_file(path)
class LibOptimizer:
    _SCOPE_ACCESSORS = frozenset({'locals', 'vars', 'exec', 'eval', 'globals', 'dir', 'inspect'})
    def _uses_structural_meta(self, tree: ast.AST) -> bool:
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and n.attr in {'_fields', '__dataclass_fields__', '__slots__'}:
                return True
            if isinstance(n, ast.Call):
                if isinstance(n.func, ast.Name) and n.func.id in {'namedtuple', 'dataclass'}:
                    return True
        return False
    def optimize_file(self, path: Path) -> FileOptReport:
        report = FileOptReport(path=str(path))
        try:
            source = path.read_text(encoding='utf-8', errors='ignore')
        except Exception as exc:
            report.skipped = True
            report.skip_reason = f'leitura falhou: {exc}'
            return report
        report.original_bytes = len(source.encode('utf-8'))
        try:
            tree = ast.parse(source, filename=str(path))
        except SyntaxError as exc:
            report.skipped = True
            report.skip_reason = f'parse error: {exc}'
            return report
        has_scope_access = self._has_scope_accessor(tree)
        uses_structural_meta = any((isinstance(n, ast.Attribute) and n.attr == '_fields' for n in ast.walk(tree)))
        total_mutations = 0
        try:
            ds = DocstringRemover()
            tree = ds.visit(tree)
            report.docstrings_removed = ds.count
            total_mutations += ds.count
            db = DeadBranchEliminator()
            tree = db.visit(tree)
            report.dead_branches = db.count
            total_mutations += db.count
            ui = UnusedImportRemover()
            tree = ui.process(tree)
            report.imports_removed = ui.count
            total_mutations += ui.count
            if not uses_structural_meta:
                ic = ImportCombiner()
                tree = ic.visit(tree)
                total_mutations += ic.count
            if not uses_structural_meta:
                ga = GlobalImportAliaser()
                tree = ga.visit(tree)
                total_mutations += len(ga.import_map)
            uses_structural_meta = self._uses_structural_meta(tree)
            if not has_scope_access and (not uses_structural_meta):
                mn = LocalNameMinifier()
                tree = mn.visit(tree)
                report.locals_minified = mn.count
                total_mutations += mn.count
            ast.fix_missing_locations(tree)
            if total_mutations == 0:
                report.final_bytes = report.original_bytes
                return report
            if not _ast_unparse:
                raise RuntimeError('ast.unparse indisponível.')
            optimized = _ast_unparse(tree)
            optimized = self.compact_lines_safely(optimized)
            ast.parse(optimized)
            path.write_text(optimized, encoding='utf-8')
            report.final_bytes = len(optimized.encode('utf-8'))
        except Exception as exc:
            try:
                path.write_text(source, encoding='utf-8')
            except Exception:
                pass
            report.skipped = True
            report.skip_reason = f'otimização revertida: {exc}'
            report.final_bytes = report.original_bytes
        return report
    def optimize_directory(self, directory: Path) -> dict:
        files = sorted(directory.rglob('*.py'))
        max_workers = min(os.cpu_count() or 2, len(files)) if files else 1
        files_processed = 0
        files_optimized = 0
        files_skipped = 0
        bytes_saved = 0
        docstrings_removed = 0
        dead_branches = 0
        imports_removed = 0
        locals_minified = 0
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(_worker_optimize_file, f): f for f in files}
            for future in concurrent.futures.as_completed(futures):
                try:
                    r: FileOptReport = future.result()
                except Exception:
                    files_skipped += 1
                    files_processed += 1
                    continue
                files_processed += 1
                files_optimized += 1 if r.was_changed else 0
                files_skipped += 1 if r.skipped else 0
                bytes_saved += r.bytes_saved
                docstrings_removed += r.docstrings_removed
                dead_branches += r.dead_branches
                imports_removed += r.imports_removed
                locals_minified += r.locals_minified
        summary = {'files_processed': files_processed, 'files_optimized': files_optimized, 'files_skipped': files_skipped, 'bytes_saved': bytes_saved, 'docstrings_removed': docstrings_removed, 'dead_branches': dead_branches, 'imports_removed': imports_removed, 'locals_minified': locals_minified}
        return {**summary, 'summary': summary}
    def _has_scope_accessor(self, tree: ast.AST) -> bool:
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                name = _call_name(node)
                if name and name in self._SCOPE_ACCESSORS:
                    return True
        return False
    @staticmethod
    def compact_lines_safely(code: str) -> str:
        lines = code.split('\n')
        if not lines:
            return ''
        out_lines = []
        current_line = lines[0]
        def get_indent(s):
            return len(s) - len(s.lstrip())
        compound_keywords = ('if ', 'for ', 'while ', 'def ', 'class ', 'try:', 'with ', 'elif ', 'else:', 'except', 'finally:', '@', 'async ', 'match ', 'case ')
        in_multiline = False
        for i in range(1, len(lines)):
            nxt = lines[i]
            if not nxt.strip():
                continue
            if nxt.count('"""') % 2 != 0 or nxt.count("'''") % 2 != 0:
                in_multiline = not in_multiline
            curr_indent = get_indent(current_line)
            nxt_indent = get_indent(nxt)
            is_compound_curr = current_line.lstrip().startswith(compound_keywords)
            is_compound_nxt = nxt.lstrip().startswith(compound_keywords)
            ends_with_colon = current_line.rstrip().endswith(':')
            has_triple = '"""' in current_line or "'''" in current_line or '"""' in nxt or ("'''" in nxt)
            if curr_indent == nxt_indent and curr_indent > 0 and (not has_triple) and (not ends_with_colon) and (not is_compound_curr) and (not is_compound_nxt) and (curr_indent <= 8):
                current_line = current_line + '; ' + nxt.lstrip()
            else:
                out_lines.append(current_line)
                current_line = nxt
        out_lines.append(current_line)
        return '\n'.join(out_lines)
class DocstringRemover(ast.NodeTransformer):
    def __init__(self):
        self.count = 0
    def _strip(self, node):
        if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) and isinstance(node.body[0].value.value, str):
            node.body.pop(0)
            self.count += 1
            if not node.body:
                node.body.append(ast.Pass())
        return node
    def visit_Module(self, node):
        self.generic_visit(node)
        return self._strip(node)
    def visit_FunctionDef(self, node):
        self.generic_visit(node)
        return self._strip(node)
    visit_AsyncFunctionDef = visit_FunctionDef
    def visit_ClassDef(self, node):
        self.generic_visit(node)
        return self._strip(node)
class DeadBranchEliminator(ast.NodeTransformer):
    def __init__(self):
        self.count = 0
    def _always_false(self, test):
        return isinstance(test, ast.Constant) and (not bool(test.value)) and (test.value is not True)
    def _always_true(self, test):
        return isinstance(test, ast.Constant) and bool(test.value) and (not isinstance(test.value, str))
    def visit_If(self, node):
        self.generic_visit(node)
        if self._always_false(node.test):
            self.count += 1
            return node.orelse if node.orelse else None
        if self._always_true(node.test):
            self.count += 1
            return node.body
        return node
    def visit_While(self, node):
        self.generic_visit(node)
        if self._always_false(node.test):
            self.count += 1
            return None
        return node
class UnusedImportRemover:
    _SIDE_EFFECT_KEEP = frozenset({'__future__', 'logging', 'warnings', 'traceback', 'atexit', 'signal', 'site', 'antigravity', 'this'})
    def __init__(self):
        self.count = 0
    def process(self, tree):
        used = self._collect_used_names(tree)
        transformer = _ImportTransformer(used, self._SIDE_EFFECT_KEEP)
        res = transformer.visit(tree)
        self.count = transformer.count
        return res
    @staticmethod
    def _collect_used_names(tree):
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                names.add(node.id)
            elif isinstance(node, ast.Attribute):
                names.add(node.attr)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.isidentifier():
                names.add(node.value)
        return names
class _ImportTransformer(ast.NodeTransformer):
    def __init__(self, used_names, side_effects):
        self._used = used_names
        self._side_effects = side_effects
        self.count = 0
    def visit_Import(self, node):
        kept = []
        for alias in node.names:
            root = alias.name.split('.')[0]
            if root in self._side_effects:
                kept.append(alias)
                continue
            bound = alias.asname if alias.asname else alias.name
            if bound.split('.')[0] in self._used:
                kept.append(alias)
            else:
                self.count += 1
        if not kept:
            return None
        node.names = kept
        return node
class ImportCombiner(ast.NodeTransformer):
    def __init__(self):
        self.count = 0
    def _combine(self, body):
        new_body = []
        curr_import = None
        for stmt in body:
            if not isinstance(stmt, ast.AST):
                new_body.append(stmt)
                continue
            if type(stmt) is ast.Import:
                if curr_import is None:
                    curr_import = stmt
                    new_body.append(curr_import)
                else:
                    curr_import.names.extend(stmt.names)
                    self.count += 1
            else:
                curr_import = None
                new_body.append(self.visit(stmt))
        return new_body
    def generic_visit(self, node):
        for field, old_value in ast.iter_fields(node):
            if isinstance(old_value, list):
                setattr(node, field, self._combine(old_value))
            elif isinstance(old_value, ast.AST):
                setattr(node, field, self.visit(old_value))
        return node
class LocalNameMinifier(ast.NodeTransformer):
    _PROTECTED = frozenset({'self', 'cls', 'True', 'False', 'None', 'len', 'range', 'enumerate', 'zip', 'map', 'filter', 'sorted', 'reversed', 'sum', 'min', 'max', 'abs', 'round', 'any', 'all', 'isinstance', 'issubclass', 'type', 'id', 'hash', 'repr', 'str', 'int', 'float', 'bool', 'list', 'dict', 'set', 'tuple', 'bytes', 'bytearray', 'memoryview', 'object', 'super', 'hasattr', 'getattr', 'setattr', 'delattr', 'vars', 'dir', 'open', 'print', 'input', 'format', 'bin', 'hex', 'oct', 'chr', 'ord', 'iter', 'next', 'callable', 'Exception', 'ValueError', 'TypeError', 'KeyError', 'IndexError', 'AttributeError', 'StopIteration', 'RuntimeError', 'OSError', 'IOError', 'FileNotFoundError', 'ImportError', 'NameError', 'NotImplementedError', 'OverflowError', 'ZeroDivisionError', 'BaseException', 'GeneratorExit', 'SystemExit', 'KeyboardInterrupt'})
    def __init__(self):
        self.count = 0
    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        self.generic_visit(node)
        self._minify(node)
        return node
    visit_AsyncFunctionDef = visit_FunctionDef
    def _minify(self, func: ast.FunctionDef):
        for child in ast.walk(func):
            if child is func:
                continue
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                return
        protected = set(self._PROTECTED)
        for arg in func.args.args + func.args.posonlyargs + func.args.kwonlyargs:
            protected.add(arg.arg)
        if func.args.vararg:
            protected.add(func.args.vararg.arg)
        if func.args.kwarg:
            protected.add(func.args.kwarg.arg)
        string_refs: set[str] = set()
        for child in ast.walk(func):
            if isinstance(child, ast.Constant) and isinstance(child.value, str):
                string_refs.add(child.value)
        candidates: set[str] = set()
        for child in ast.walk(func):
            if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Store):
                name = child.id
                if name not in protected and (not name.startswith('_')) and (not name.startswith('__')) and (name not in string_refs) and (len(name) > 2):
                    candidates.add(name)
        if not candidates:
            return
        existing_names = self._all_names_in(func)
        mapping: dict[str, str] = {}
        counter = 0
        for original in sorted(candidates):
            new = self._gen_name(counter)
            while new in existing_names or new in protected:
                counter += 1
                new = self._gen_name(counter)
            mapping[original] = new
            existing_names.add(new)
            counter += 1
        if not mapping:
            return
        _NameRenamer(mapping).generic_visit(func)
        self.count += len(mapping)
    @staticmethod
    def _all_names_in(func: ast.FunctionDef) -> set[str]:
        names: set[str] = set()
        for child in ast.walk(func):
            if isinstance(child, ast.Name):
                names.add(child.id)
            elif isinstance(child, ast.arg):
                names.add(child.arg)
        return names
    @staticmethod
    def _gen_name(n: int) -> str:
        chars = 'abcdefghijklmnopqrstuvwxyz'
        result = ''
        n += 1
        while n > 0:
            n -= 1
            result = chars[n % 26] + result
            n //= 26
        return f'_{result}'
class _NameRenamer(ast.NodeTransformer):
    def __init__(self, mapping: dict[str, str]):
        self._m = mapping
    def visit_Name(self, node: ast.Name) -> ast.Name:
        if node.id in self._m:
            node.id = self._m[node.id]
        return node
    def visit_arg(self, node: ast.arg) -> ast.arg:
        return node
    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        return node
    visit_AsyncFunctionDef = visit_FunctionDef
    def visit_Lambda(self, node: ast.Lambda) -> ast.Lambda:
        return node
class GlobalImportAliaser(ast.NodeTransformer):
    def __init__(self):
        self.import_map = {}
        self.counter = 1
    def _get_alias(self):
        alias = f'Ia{self.counter}'
        self.counter += 1
        return alias
    def visit_ImportFrom(self, node):
        if getattr(node, '_framework_safe', False):
            return node
        for alias in node.names:
            if alias.name == '*':
                continue
            orig = alias.asname or alias.name
            if len(orig) > 6:
                new_alias = self._get_alias()
                alias.asname = new_alias
                self.import_map[orig] = new_alias
        return node
    def visit_Import(self, node):
        for alias in node.names:
            orig = alias.asname or alias.name
            if len(orig) > 6:
                new_alias = self._get_alias()
                alias.asname = new_alias
                self.import_map[orig] = new_alias
        return node
    def visit_Name(self, node):
        if getattr(node, '_framework_safe', False):
            return node
        if node.id in self.import_map:
            node.id = self.import_map[node.id]
        return node
class SafeLocalNameMinifier(ast.NodeTransformer):
    def __init__(self):
        super().__init__()
        self._name_generator = self._short_name_generator()
        self.scope_maps = []
        self.count = 0
    def _short_name_generator(self):
        chars = string.ascii_lowercase
        yield from (f'_{c}' for c in chars)
        for length in itertools.count(2):
            for p in itertools.product(chars, repeat=length):
                yield f"_{''.join(p)}"
    class _VarCollector(ast.NodeVisitor):
        def __init__(self, excluded_names):
            self.local_vars = set()
            self.excluded = set(excluded_names)
            self.is_unsafe = False
            self.globals_nonlocals = set()
        def visit_Call(self, node):
            if isinstance(node.func, ast.Name) and node.func.id in {'locals', 'vars', 'eval', 'exec'}:
                self.is_unsafe = True
            self.generic_visit(node)
        def visit_Global(self, node):
            self.globals_nonlocals.update(node.names)
        def visit_Nonlocal(self, node):
            self.globals_nonlocals.update(node.names)
        def visit_Name(self, node):
            if isinstance(node.ctx, ast.Store) and node.id not in self.excluded:
                self.local_vars.add(node.id)
        def visit_Import(self, node):
            for alias in node.names:
                if alias.name != '*':
                    name = alias.asname or alias.name
                    if name not in self.excluded:
                        self.local_vars.add(name)
        def visit_ImportFrom(self, node):
            for alias in node.names:
                if alias.name != '*':
                    name = alias.asname or alias.name
                    if name not in self.excluded:
                        self.local_vars.add(name)
def _call_name(node: ast.Call) -> Optional[str]:
    try:
        if isinstance(node.func, ast.Name):
            return node.func.id
        if isinstance(node.func, ast.Attribute):
            return node.func.attr
    except Exception:
        pass
    return None
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/meta_finder.py`
- **Complexity:** 71 | **Status:** stable
- **Functions:** is_binary_candidate, try_load_pyd, _ensure_vulcan_dirs, _setup_logger, validate_pyd_for_export, install, uninstall, __init__, create_module, exec_module, __init__, _get_path_hash, _is_binary_valid, _find_project_binary, _resolve_py_path, _build_ram_index, find_spec, _find_hbc6, _debug_enabled, _dlog, find_spec, _resolve_py_path_as_spec, _get_mtime, _is_stale, _make_spec, is_binary_valid_for_host
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import time
import sys
import struct
import os
import logging
import importlib.util
import importlib.abc
import importlib.machinery
import hashlib
import ctypes
from pathlib import Path
from doxoade.tools.vulcan.vulcan_safe_loader import SafeExtensionLoader
from doxoade.tools.vulcan.runtime import VulcanLoader
GENERIC_NAMES = {'core', 'common', 'base', 'helpers', 'config'}
_VULCAN_FINDER_INSTANCE = None
def is_binary_candidate(fullname: str, pyd_path: Path) -> bool:
    basename = fullname.rsplit('.', 1)[-1]
    safe_full = fullname.replace('.', '__')
    stem_base = pyd_path.stem.split('.')[0]
    if basename in GENERIC_NAMES:
        return stem_base.startswith(f'v_{basename}') or stem_base.startswith(f'v{safe_full}')
    return (stem_base.startswith(f'v{basename}') or
            stem_base == f'v{basename}' or
            stem_base.startswith(f'v_{safe_full}') or
            stem_base == f'v{safe_full}')
def try_load_pyd(self, fullname, py_path, bin_path):
    try:
        loader = SafeExtensionLoader(fullname, bin_path, py_path)
        spec = importlib.machinery.ModuleSpec(name=fullname, loader=loader, origin=bin_path, is_package=False)
        if py_path:
            spec.submodule_search_locations = [os.path.dirname(py_path)]
        return spec
    except Exception as e:
        self.logger.debug(f'[SAFE-FALLBACK] .pyd ignorado → {fullname} ({e})')
        return None
def _ensure_vulcan_dirs(project_root: str) -> Path:
    base = Path(project_root) / '.doxoade' / 'vulcan'
    logs = base / 'logs'
    base.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    return base
def _setup_logger(logfile: str, level: int = logging.INFO):
    logger = logging.getLogger('vulcan.meta_finder')
    if logger.handlers:
        return logger
    logger.setLevel(level)
    fmt = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
    fh = logging.FileHandler(logfile, encoding='utf-8')
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger
class HBC6BridgeLoader(importlib.abc.Loader):
    def __init__(self, fullname: str, hbc6_path: str, gd_path: str):
        self.fullname = fullname
        self.hbc6_path = hbc6_path
        self.gd_path = gd_path
    def create_module(self, spec):
        return None
    def exec_module(self, module):
        module.__file__ = self.hbc6_path
        module.__loader__ = self
        try:
            from doxoade.tools.hermes_systems.native.hermes_bridge import load_module
            code_obj = load_module(self.hbc6_path, self.gd_path)
            if code_obj is None:
                raise ImportError("Motor C retornou NULL (HBC6 inválido)")
            from doxoade.tools.aegis.aegis_core import nexus_exec
            nexus_exec(code_obj, module.__dict__)
        except Exception as e:
            raise ImportError(f"[Vulcan Tier 0] Falha no Motor C (HBC6) para {self.fullname}: {e}")
class VulcanMetaFinder(importlib.abc.MetaPathFinder):
    BYPASS = ('doxoade.tools.vulcan', 'encodings', 'codecs', 'mercury_core', '')
    _path_hash_cache: dict[str, str] = {}
    _mtime_cache: dict[str, tuple[float, float]] = {}
    _MTIME_TTL = 2.0
    def __init__(self, project_root: str, logger=None):
        self.project_root = Path(project_root).resolve()
        self.build_dir = self.project_root / '.doxoade' / 'hermes' / 'build'  
        self.logger = logger or logging.getLogger(__name__)
        self.lib_bin_dir = self.project_root / '.doxoade' / 'vulcan' / 'lib_bin'
        self.bin_dir = self.project_root / '.doxoade' / 'vulcan' / 'bin'
        self._spec_cache: dict[str, object] = {}
        self._ext = '.pyd' if os.name == 'nt' else '.so'
        self._host_validity_cache: dict[str, bool] = {}
        self._build_ram_index()
        self._dlog('[VULCAN DEBUG] MetaFinder initialized with RAM Cache.')
    def _get_path_hash(self, path_str: str) -> str:
        if path_str in self._path_hash_cache:
            return self._path_hash_cache[path_str]
        try:
            content = Path(path_str).read_text(encoding='utf-8', errors='ignore').replace('\r\n', '\n')
            h = hashlib.sha256(content.encode('utf-8')).hexdigest()[:6]
        except Exception:
            h = "000000"
        self._path_hash_cache[path_str] = h
        return h
    def _is_binary_valid(self, bin_path: Path, py_path: str | Path) -> bool:
        bin_p = Path(bin_path)
        if not bin_p.exists():
            return False
        if not self.is_binary_valid_for_host(bin_p):
            return False
        if self._is_stale(str(py_path), str(bin_p)):
            return False
        return True
    def _find_project_binary(self, py_path: str):
        if not py_path:
            return None
        abs_path = Path(py_path).resolve()
        path_hash = self._get_path_hash(str(abs_path))
        stem = abs_path.stem
        hbc6_name = f"{stem}_{path_hash}.hbc6"
        if hasattr(self, '_hbc6_files') and hbc6_name in self._hbc6_files:
            return self.hbc6_dir / hbc6_name
        if hasattr(self, '_hbc6_files') and f"{stem}.hbc6" in self._hbc6_files:
            return self.hbc6_dir / f"{stem}.hbc6"
        candidate_name = f"v_{stem}_{path_hash}{self._ext}"
        if candidate_name in self._bin_files:
            return self.bin_dir / candidate_name
        for name in self._lib_bin_files:
            if name.endswith(f"_{path_hash}{self._ext}"):
                return self.lib_bin_dir / name
        return None
    def _resolve_py_path(self, fullname, path):
        try:
            spec = importlib.machinery.PathFinder.find_spec(fullname, path)
            if spec and spec.origin and spec.origin.endswith('.py'):
                return spec.origin
        except Exception:
            pass
        return None
    def _build_ram_index(self):
        self._bin_files = []
        if self.bin_dir.exists():
            try:
                for f in os.scandir(self.bin_dir):
                    if f.name.endswith(self._ext):
                        self._bin_files.append(f.name)
            except Exception:
                pass
        self._lib_bin_files = []
        if self.lib_bin_dir.exists():
            try:
                for f in os.scandir(self.lib_bin_dir):
                    if f.name.endswith(self._ext):
                        self._lib_bin_files.append(f.name)
            except Exception:
                pass
        self.hbc6_dir = self.project_root / '.doxoade' / 'hermes' / 'build'
        self._hbc6_files = []
        if self.hbc6_dir.exists():
            try:
                for f in os.scandir(self.hbc6_dir):
                    if f.name.endswith('.hbc6'):
                        self._hbc6_files.append(f.name)
            except Exception:
                pass
        if os.environ.get("VULCAN_META_DEBUG") == "1":
            print(f"[VULCAN INDEX] Binários detectados: {len(self._bin_files)} em {self.bin_dir}")
            for b in self._bin_files:
                print(f"   -> {b}")
    def find_spec(self, fullname, path, target=None):
        if any(fullname.startswith(p) for p in self.BYPASS if p):
            return None
        py_path = self._resolve_py_path(fullname, path)
        if not py_path:
            return None
        bin_path = self._find_project_binary(str(py_path))
        if bin_path and self._is_binary_valid(bin_path, py_path):
            from doxoade.tools.vulcan.vulcan_safe_loader import SafeExtensionLoader
            loader = SafeExtensionLoader(fullname, str(bin_path), str(py_path))
            return importlib.util.spec_from_file_location(
                fullname, str(bin_path), loader=loader)
        return None
    def _find_hbc6(self, py_path):
        if not py_path or not Path(py_path).exists():
            return None
        try:
            content_hash = hashlib.sha256(
                Path(py_path).read_bytes()
            ).hexdigest()[:6]
        except Exception:
            return None
        stem = Path(py_path).stem
        hbc6_file = self.build_dir / f"{stem}_{content_hash}.hbc6"
        if hbc6_file.exists():
            return hbc6_file
        candidates = list(self.build_dir.glob(f"{stem}_*.hbc6"))
        if len(candidates) == 1:
            return candidates[0]
        return None
    @staticmethod
    def _debug_enabled() -> bool:
        return (os.environ.get('VULCAN_META_DEBUG', '').strip() == '1' or
                os.environ.get('VULCAN_VERBOSE', '').strip() == '1')
    @classmethod
    def _dlog(cls, msg: str) -> None:
        if cls._debug_enabled():
            print(str(msg), file=sys.stderr)
    def find_spec(self, fullname: str, path, target=None):
        try:
            if any((fullname.startswith(p) for p in self.BYPASS)):
                return None
            cached = self._spec_cache.get(fullname)
            if cached is not None:
                return cached if cached is not False else None
            module_part = fullname.split('.')[-1]
            lib_bin_enabled = os.environ.get('VULCAN_DISABLE_LIB_BIN', '0').strip() != '1'
            if lib_bin_enabled and self._lib_bin_files:
                prefix = f'v_{module_part}_'
                exact = f'v_{module_part}{self._ext}'
                candidate_names = [f for f in self._lib_bin_files if f.startswith(prefix) or f == exact]
                if candidate_names:
                    candidates = [self.lib_bin_dir / f for f in candidate_names]
                    for bin_path in sorted(candidates, key=lambda p: self._get_mtime(str(p)), reverse=True):
                        if not is_binary_candidate(fullname, bin_path):
                            self._dlog(f'\x1b[90m[VULCAN SKIP] {bin_path.name} ≠ {fullname}\x1b[0m')
                            continue
                        if not self.is_binary_valid_for_host(bin_path):
                            continue
                        original_spec = self._resolve_py_path_as_spec(fullname, path)
                        self._dlog(f'[DEBUG] {fullname} → original_spec={original_spec}')
                        if not (original_spec and original_spec.loader):
                            continue
                        expected_hash = self._get_path_hash(original_spec.origin)
                        actual_hash = bin_path.stem.split('.')[0].rsplit('_', 1)[-1]
                        if actual_hash != expected_hash:
                            self._dlog(f'[VULCAN SKIP] hash mismatch {fullname}: esperado={expected_hash}, pyd={actual_hash} ({bin_path.name})')
                            continue
                        try:
                            origin_name = Path(str(original_spec.origin)).name
                        except Exception:
                            origin_name = ''
                        if origin_name == '__init__.py':
                            self._dlog(f'[DEBUG] skip package root for {fullname}')
                            continue
                        native_name = bin_path.stem.split('.')[0]
                        new_spec = importlib.machinery.ModuleSpec(
                            fullname,
                            VulcanLoader(original_spec.loader, bin_path, native_name),
                            origin=original_spec.origin
                        )
                        if getattr(original_spec, 'submodule_search_locations', None) is not None:
                            new_spec.submodule_search_locations = original_spec.submodule_search_locations
                        new_spec.has_location = True
                        self._spec_cache[fullname] = new_spec
                        return new_spec
            py_path = self._resolve_py_path(fullname, path)
            if py_path:
                self._dlog(f"[RESOLVE] {fullname} -> {py_path}")
                bin_path = self._find_project_binary(py_path)
                self._dlog(f"[BINARY] {bin_path}")
                if bin_path and str(bin_path).endswith('.hbc6'):
                    from .vulcan_safe_loader import HBC6BridgeLoader
                    gd_path = self.project_root / '.doxoade' / 'hermes' / 'master.bin'
                    loader = HBC6BridgeLoader(fullname, str(bin_path), str(gd_path))
                    spec = importlib.machinery.ModuleSpec(
                        name=fullname, loader=loader, origin=str(bin_path), is_package=False
                    )
                    spec.has_location = True
                    self._spec_cache[fullname] = spec
                    return spec
                if (bin_path and
                    self.is_binary_valid_for_host(bin_path) and
                    not self._is_stale(py_path, str(bin_path))):
                    original_spec = self._resolve_py_path_as_spec(fullname, path)
                    if original_spec and original_spec.loader:
                        self.logger.info(
                            f"VULCAN HIT: Mapping project file "
                            f"'{fullname}' -> '{bin_path}'"
                        )
                        spec = self._make_spec(fullname, original_spec, Path(bin_path))
                        if spec:
                            self._spec_cache[fullname] = spec
                            return spec
            if py_path:
                try:
                    from doxoade.tools.vulcan.opt_cache import find_opt_py, find_project_root_for
                    origin_path = Path(py_path)
                    opt_root = find_project_root_for(origin_path) or self.project_root
                    opt_path = find_opt_py(opt_root, origin_path)
                    if opt_path and opt_path.exists():
                        original_spec = self._resolve_py_path_as_spec(fullname, path)
                        if original_spec and original_spec.loader:
                            loader = VulcanLoader(original_spec.loader, None, '', opt_path)
                            t2_spec = importlib.machinery.ModuleSpec(
                                fullname, loader, origin=original_spec.origin
                            )
                            t2_spec.has_location = True
                            self._spec_cache[fullname] = t2_spec
                            return t2_spec
                except Exception:
                    pass
            try:
                from doxoade.tools.hermes_systems.hermes_hook import try_load_from_hermes
                hermes_spec = try_load_from_hermes(fullname, str(self.project_root))
                if hermes_spec:
                    self._dlog(f'[HERMES HIT] {fullname} → {hermes_spec.origin}')
                    self._spec_cache[fullname] = hermes_spec
                    return hermes_spec
            except Exception:
                pass
            if fullname.startswith('doxoade.'):
                self._spec_cache[fullname] = False
            return None
        except Exception:
            self.logger.error(f"VulcanMetaFinder.find_spec failure on '{fullname}'", exc_info=True)
            return None
    def _resolve_py_path_as_spec(self, fullname: str, path):
        for finder in sys.meta_path:
            if finder is self:
                continue
            if not hasattr(finder, 'find_spec'):
                continue
            try:
                spec = finder.find_spec(fullname, path, None)
                if spec and spec.origin and (spec.origin not in ('built-in', 'frozen')):
                    return spec
            except Exception:
                continue
        return None
    @classmethod
    def _get_mtime(cls, path: str) -> float:
        now = time.monotonic()
        if path in cls._mtime_cache:
            ts, mtime = cls._mtime_cache[path]
            if now - ts < cls._MTIME_TTL:
                return mtime
        try:
            mtime = Path(path).stat().st_mtime
            cls._mtime_cache[path] = (now, mtime)
            return mtime
        except OSError:
            return 0.0
    def _is_stale(self, py_path: str, bin_path: str) -> bool:
        if not py_path:
            return False
        py_mtime = self._get_mtime(py_path)
        bin_mtime = self._get_mtime(bin_path)
        is_stale = py_mtime > bin_mtime
        if is_stale:
            self.logger.warning(f"STALE: '{Path(bin_path).name}' is older than '{Path(py_path).name}'.")
        return is_stale
    def _make_spec(self, fullname: str, original_spec, bin_path: Path):
        try:
            native_name = bin_path.stem.split('.')[0]
            opt_path = None
            try:
                from doxoade.tools.vulcan.opt_cache import find_opt_py, find_project_root_for
                origin_path = Path(original_spec.origin)
                opt_root = find_project_root_for(origin_path) or self.project_root
                opt_path = find_opt_py(opt_root, origin_path)
            except Exception:
                pass
            loader = VulcanLoader(original_spec.loader, bin_path, native_name, opt_path)
            spec = importlib.machinery.ModuleSpec(fullname, loader, origin=original_spec.origin)
            spec.has_location = True
            return spec
        except Exception:
            self.logger.error(f"Failed to create SAFE spec for '{fullname}' at '{bin_path}'", exc_info=True)
            return None
    def is_binary_valid_for_host(self, bin_path: Path) -> bool:
        bin_str = str(bin_path)
        if bin_str in self._host_validity_cache:
            return self._host_validity_cache[bin_str]
        try:
            if not bin_path.exists() or bin_path.stat().st_size < 1024:
                self._host_validity_cache[bin_str] = False
                return False
            if os.name == 'nt':
                with bin_path.open('rb') as f:
                    if f.read(2) != b'MZ':
                        self._host_validity_cache[bin_str] = False
                        return False
                    f.seek(60)
                    pe_offset = struct.unpack('<I', f.read(4))[0]
                    f.seek(pe_offset + 4)
                    machine = struct.unpack('<H', f.read(2))[0]
                host_bits = struct.calcsize('P') * 8
                if host_bits == 64 and machine != 34404:
                    self._host_validity_cache[bin_str] = False
                    return False
                if host_bits == 32 and machine != 332:
                    self._host_validity_cache[bin_str] = False
                    return False
            self._host_validity_cache[bin_str] = True
            return True
        except Exception:
            self._host_validity_cache[bin_str] = False
            return False
def validate_pyd_for_export(bin_path: str, expected_init_name: str | None = None) -> bool:
    try:
        p = Path(bin_path)
        if not p.exists() or p.stat().st_size < 1024:
            return False
        lib = ctypes.CDLL(str(p))
        if expected_init_name:
            return getattr(lib, f'PyInit_{expected_init_name}', None) is not None
        return True
    except (OSError, Exception):
        return False
def install(project_root: str):
    global _VULCAN_FINDER_INSTANCE
    sys.meta_path = [f for f in sys.meta_path if "VulcanMetaFinder" not in str(f)]
    _ensure_vulcan_dirs(project_root)
    logfile = str(Path(project_root) / '.doxoade' / 'vulcan' / 'logs' / 'meta_finder.log')
    logger = _setup_logger(logfile)
    _VULCAN_FINDER_INSTANCE = VulcanMetaFinder(project_root, logger)
    sys.meta_path.insert(0, _VULCAN_FINDER_INSTANCE)
def uninstall():
    global _VULCAN_FINDER_INSTANCE
    original_len = len(sys.meta_path)
    sys.meta_path[:] = [f for f in sys.meta_path if not isinstance(f, VulcanMetaFinder)]
    if len(sys.meta_path) < original_len and _VULCAN_FINDER_INSTANCE:
        _VULCAN_FINDER_INSTANCE.logger.info('VulcanMetaFinder desinstalado.')
    _VULCAN_FINDER_INSTANCE = None
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/naming.py`
- **Complexity:** 0 | **Status:** stable
- **Functions:** vulcan_binary_name

```python
import sysconfig
def vulcan_binary_name(module_name: str, hash6: str):
    tag = sysconfig.get_config_var('EXT_SUFFIX')
    safe = module_name.replace('.', '__')
    return f'v_{safe}_{hash6}{tag}'
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/native/accelerator.c`
- **Complexity:** 0 | **Status:** truncated

```c
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
extern long long nexus_asm_fast_tag_check(const char* buf, size_t len, char target);
extern long long nexus_asm_structural_weight(const char* buf, size_t len);
static void *nexus_memmem(const void *haystack, size_t h_len, const void *needle, size_t n_len) {
    if (n_len == 0) return (void *)haystack;
    if (h_len < n_len) return NULL;
    const unsigned char *h = (const unsigned char *)haystack;
    const unsigned char *n = (const unsigned char *)needle;
    for (size_t i = 0; i <= h_len - n_len; i++) {
        if (h[i] == n[0] && memcmp(&h[i], n, n_len) == 0) return (void *)&h[i];
    }
    return NULL;
}
static int fast_search_in_file(const char *filename, const char **patterns, int num_patterns) {
    FILE *fp = fopen(filename, "rb");
    if (!fp) return 0;
    char buffer[8192];
    size_t bytes_read = fread(buffer, 1, sizeof(buffer), fp);
    fclose(fp);
    if (bytes_read == 0) return 0;
    for (int i = 0; i < num_patterns; i++) {
        if (nexus_memmem(buffer, bytes_read, patterns[i], strlen(patterns[i])) != NULL) return 1;
    }
    return 0;
}
static PyObject* vulcan_native_strip(PyObject* self, PyObject* args) {
    const char *input;
    Py_ssize_t len;
    if (!PyArg_ParseTuple(args, "s#", &input, &len)) return NULL;
    char *output = (char *)malloc(len + 1);
    if (!output) return PyErr_NoMemory();
    const char *p_in = input;
    char *p_out = output;
    int in_comment = 0;
    while (*p_in) {
        if (!in_comment && *p_in == '#' && strncmp(p_in, "# cython:", 8) != 0) {
            in_comment = 1;
        }
        if (in_comment) {
            if (*p_in == '\n') {
                in_comment = 0;
                *p_out++ = *p_in;
            }
        } else {
            if (*p_in == '\n' && *(p_in + 1) == '\n') {
                p_in++;
                continue;
            }
            *p_out++ = *p_in;
        }
        p_in++;
    }
    *p_out = '\0';
    PyObject *result = PyUnicode_FromString(output);
    free(output); 
    return result;
}
static PyObject* vulcan_fast_scan(PyObject* self, PyObject* args) {
    PyObject *file_list;
    if (!PyArg_ParseTuple(args, "O", &file_list)) return NULL;
    const char *patterns[] = {"@click.", "[VULCAN-SKIP]", "import click"};
    PyObject *result_list = PyList_New(0);
    Py_ssize_t n = PyList_Size(file_list);
    for (Py_ssize_t i = 0; i < n; i++) {
        PyObject *item = PyList_GetItem(file_list, i);
        const char *filename = PyUnicode_AsUTF8AndSize(item, NULL);
        if (fast_search_in_file(filename, patterns, 3)) PyList_Append(result_list, item);
    }
    return result_list;
}
static PyObject* vulcan_native_diagnose(PyObject* self, PyObject* args) {
    const char *buf;
    Py_ssize_t len;
    if (!PyArg_ParseTuple(args, "y#", &buf, &len)) return NULL;
    long long packed = nexus_asm_structural_weight(buf, (size_t)len);
    return Py_BuildValue("{sI,sI}", "nodes", (unsigned int)(packed & 0xFFFFFFFF), "loops", (unsigned int)(packed >> 32));
}
static PyObject* vulcan_zero_alloc_diagnose(PyObject* self, PyObject* args) {
    const char *buffer;
    Py_ssize_t length;
    if (!PyArg_ParseTuple(args, "s#", &buffer, &length)) return NULL;
    uint32_t n=0, l=0, d=0, cur_d=0;
    const char *p = buffer;
    const char *end = buffer + length;
    while (p < end) {
        char c = *p;
        if (c=='(' || c=='[' || c=='{' || c=='=') n++;
        else if (c==':') { cur_d++; if (cur_d > d) d = cur_d; }
        else if (c=='\n') cur_d = 0;
        if (c == 'f' && (p+3 < end) && p[1]=='o' && p[2]=='r' && p[3]==' ') { l++; p+=3; }
        p++;
    }
    return Py_BuildValue("{sI,sI,sI}", "nodes", n, "loops", l, "depth", d);
}
static PyObject* vulcan_asm_check(PyObject* self, PyObject* args) {
    const char *buf;
    Py_ssize_t len;
    char target;
    if (!PyArg_ParseTuple(args, "s#c", &buf, &len, &target)) return NULL;
    return nexus_asm_fast_tag_check(buf, (size_t)len, target) ? Py_True : Py_False;
}
static PyObject* vulcan_get_hot_vars(PyObject* self, PyObject* args) {
    const char *code;
    Py_ssize_t len;
    if (!PyArg_ParseTuple(args, "y#", &code, &len)) return NULL;
    PyObject *var_set = PySet_New(NULL);
    const char *p = code;
    const char *end = code + len;
    while (p < end) {
        if ((*p == 'f' && memcmp(p, "for ", 4) == 0) || (*p == '=')) {
            const char *start = p;
            if (*p == '=') {
                start--;
                while (start > code && (*start == ' ' || *start == '\t')) start--;
                const char *v_end = start + 1;
                while (start > code && *start != ' ' && *start != '\n' && *start != '\t') start--;
                PyObject *v = PyUnicode_FromStringAndSize(start + 1, v_end - start - 1);
                PySet_Add(var_set, v);
                Py_DECREF(v);
            }
        }
        p++;
    }
    return var_set;
}
static PyMethodDef VulcanMethods[] = {
    {"native_strip",        vulcan_native_strip,        METH_VARARGS, "Limpa código .pyx em C"},
    {"fast_scan",           vulcan_fast_scan,           METH_VARARGS, "Scan de Smart Skip"},
    {"native_diagnose",     vulcan_native_diagnose,     METH_VARARGS, "Raio-X de Hardware via ASM"},
    {"zero_alloc_diagnose", vulcan_zero_alloc_diagnose, METH_VARARGS, "Diagnóstico sem RAM"},
    {"asm_check",           vulcan_asm_check,           METH_VARARGS, "Busca SSE2"},
    {"get_hot_vars",        vulcan_get_hot_vars,        METH_VARARGS, "variaveis "},
    {"fast_scan",           vulcan_fast_scan,           METH_VARARGS, "Scan de arquivos para Smart Skip"},
    {"native_strip",        vulcan_native_strip,        METH_VARARGS, "Limpeza C-Level"},
    {"load_hermes_data",    vulcan_load_hermes_data,    METH_VARARGS, "Expande arquivos .hbd1 via Dicionário na velocidade da RAM"},
    {NULL, NULL, 0, NULL}
};
static struct PyModuleDef vulcan_acc_module = {
    PyModuleDef_HEAD_INIT, "vulcan_accelerator", "Nexus Hardware Accelerator", -1, VulcanMethods
};
PyMODINIT_FUNC PyInit_vulcan_accelerator(void) {
    return PyModule_Create(&vulcan_acc_module);
}
static PyObject* vulcan_fast_read_strip(PyObject* self, PyObject* args) {
    const char *filename;
    if (!PyArg_ParseTuple(args, "s", &filename)) return NULL;
    FILE *f = fopen(filename, "rb");
    if (!f) return PyErr_SetFromErrno(PyExc_IOError);
    fseek(f, 0, SEEK_END);
    long size = ftell(f);
    fseek(f, 0, SEEK_SET);
    char *raw_buf = (char *)malloc(size + 1);
    if (!raw_buf) {
        fclose(f);
        return PyErr_NoMemory();
    }
    size_t bytes_read = fread(raw_buf, 1, size, f);
    fclose(f);
    raw_buf[bytes_read] = '\0';
    char *clean_buf = (char *)malloc(size + 1);
    if (!clean_buf) {
        free(raw_buf);
        return PyErr_NoMemory();
    }
    const char *p_in = raw_buf;
    char *p_out = clean_buf;
    int in_comment = 0;
    while (*p_in) {
        if (!in_comment && *p_in == '#' && strncmp(p_in, "# cython:", 8) != 0) {
            in_comment = 1;
        }
        if (in_comment) {
            if (*p_in == '\n') {
                in_comment = 0;
                *p_out++ = *p_in; 
            }
        } else {
            if (*p_in == '\n' && (*(p_in + 1) == '\n' || *(p_in + 1) == '\r')) {
                p_in++;
                continue;
            }
            *p_out++ = *p_in;
        }
        p_in++;
    }
    *p_out = '\0';
    PyObject *py_string = PyUnicode_FromString(clean_buf);
    free(raw_buf);
    free(clean_buf);
    return py_string;
}
static PyObject* vulcan_load_hermes_data(PyObject* self, PyObject* args) {
    const char* path;
    if (!PyArg_ParseTuple(args, "s", &path)) return NULL;
    FILE* f = fopen(path, "rb");
    if (!f) return PyErr_SetFromErrno(PyExc_FileNotFoundError);
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    uint8_t* data = (uint8_t*)malloc(sz);
    if (!data) { fclose(f); return PyErr_NoMemory(); }
    fread(data, 1, sz, f);
    fclose(f);
    if (sz < 39 || memcmp(data, "HBD1", 4) != 0) {
        free(data);
        return PyErr_Format(PyExc_ValueError, "Arquivo HBD1 inválido ou corrompido");
    }
    uint16_t tk_count = (uint16_t)(data[5] | (data[6] << 8));
    const uint8_t* bitmap = data + 7;
    size_t off = 39; 
    char* dict_strs[256] = {0};
    int dict_lens[256] = {0};
    for (int i = 0; i < tk_count; i++) {
        if (off + 4 > (size_t)sz) break;
        uint16_t tid = (uint16_t)(data[off] | (data[off+1] << 8)); off += 2;
        uint16_t plen = (uint16_t)(data[off] | (data[off+1] << 8)); off += 2;
        dict_strs[tid] = (char*)malloc(plen + 1);
        memcpy(dict_strs[tid], data + off, plen);
        dict_strs[tid][plen] = '\0';
        dict_lens[tid] = plen;
        off += plen;
    }
    if (off + 4 > (size_t)sz) { free(data); return PyErr_Format(PyExc_ValueError, "Payload HBD1 truncado"); }
    uint32_t payload_sz = (uint32_t)(data[off] | (data[off+1]<<8) | (data[off+2]<<16) | (data[off+3]<<24));
    off += 4;
    const uint8_t* payload = data + off;
    size_t out_cap = payload_sz * 4; 
    char* out = (char*)malloc(out_cap);
    size_t out_pos = 0;
    for (uint32_t i = 0; i < payload_sz; i++) {
        uint8_t c = payload[i];
        if (c >= 0x80 && (bitmap[c >> 3] & (1 << (c & 7)))) {
            int l = dict_lens[c];
            if (out_pos + l >= out_cap) { out_cap *= 2; out = (char*)realloc(out, out_cap); }
            memcpy(out + out_pos, dict_strs[c], l);
            out_pos += l;
        } else {
            if (out_pos + 1 >= out_cap) { out_cap *= 2; out = (char*)realloc(out, out_cap); }
            out[out_pos++] = c;
        }
    }
    PyObject* result = PyUnicode_DecodeUTF8(out, out_pos, "strict");
    free(out);
    free(data);
    for(int i = 0; i < 256; i++) { if(dict_strs[i]) free(dict_strs[i]); }
    return result;
}
```

### ⚡ [Hades] `doxoade/tools/vulcan/native/build_auto.py`
- **Complexity:** 18 | **Status:** stable
- **Functions:** ensure_decoder_built, __init__, _get_source_hash, _load_cache, _save_cache, needs_rebuild, _detect_gcc, _get_python_paths, build, build_with_gcc
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
#!/usr/bin/env python3
import os
import sys
import json
import hashlib
import subprocess
import sysconfig
from pathlib import Path
from datetime import datetime
class HermesNativeBuilder:
    def __init__(self, project_root: str):
        self.root = Path(project_root).resolve()
        self.native_dir = self.root / 'doxoade' / 'tools' / 'hermes_systems' / 'native'
        self.source_file = self.native_dir / 'hermes_decoder.c'
        self.cache_file = self.native_dir / '.build_cache.json'
        self.output_ext = '.pyd' if os.name == 'nt' else '.so'
        self.output_file = self.native_dir / f'hermes_decoder{self.output_ext}'
    def _get_source_hash(self) -> str:
        if not self.source_file.exists():
            return ''
        return hashlib.sha256(self.source_file.read_bytes()).hexdigest()
    def _load_cache(self) -> dict:
        if not self.cache_file.exists():
            return {}
        try:
            return json.loads(self.cache_file.read_text())
        except Exception:
            return {}
    def _save_cache(self, cache: dict):
        self.cache_file.write_text(json.dumps(cache, indent=2))
    def needs_rebuild(self) -> bool:
        if not self.output_file.exists():
            return True
        cache = self._load_cache()
        return self._get_source_hash() != cache.get('source_hash', '')
    def _detect_gcc(self) -> str:
        try:
            from doxoade.tools.metalcraft.metal_toolchain import NexusToolchain
            tc = NexusToolchain()
            if tc.detect():
                return tc.compiler_path
        except Exception:
            pass
        import shutil
        gcc = shutil.which('gcc')
        if gcc:
            return gcc
        return None
    def _get_python_paths(self):
        include_dir = sysconfig.get_path('include')
        prefix = sys.prefix
        if os.name == 'nt':
            lib_dir = Path(prefix) / 'libs'
            version = f"{sys.version_info.major}{sys.version_info.minor}"
            mingw_lib = lib_dir / f'libpython{version}.dll.a'
            if mingw_lib.exists():
                return include_dir, str(lib_dir), f'python{version}'
            msvc_lib = lib_dir / f'python{version}.lib'
            if msvc_lib.exists():
                return include_dir, str(lib_dir), f'python{version}'
            return include_dir, str(lib_dir), f'python{version}'
        else:
            ldlib = sysconfig.get_config_var('LDLIBRARY') or ''
            lib_dir = sysconfig.get_config_var('LIBDIR') or ''
            lib_name = sysconfig.get_config_var('LDLIBRARY') or 'python'
            if lib_name.startswith('lib'):
                lib_name = lib_name[3:]
            if lib_name.endswith('.so'):
                lib_name = lib_name[:-3]
            return include_dir, lib_dir, lib_name
    def build(self, use_metalcraft: bool = False) -> bool:
        return self.build_with_gcc()
    def build_with_gcc(self) -> bool:
        if not self.needs_rebuild():
            print(f"  ✔ Decoder C já compilado (cache hit)")
            return True
        gcc = self._detect_gcc()
        if not gcc:
            print(f"  ✘ GCC não encontrado. Instale w64devkit.")
            return False
        print(f"  🔨 [Native] Compilando via w64devkit (N2808 baseline)...")
        print(f"     GCC: {gcc}")
        include_dir, lib_dir, lib_name = self._get_python_paths()
        cmd = [
            gcc,
            '-O2',                    
            '-shared',                
            '-static-libgcc',         
            '-fPIC',                  
            '-march=westmere',        
            '-msse4.2',               
            f'-I{include_dir}',       
            str(self.source_file),
            '-o', str(self.output_file),
        ]
        if lib_dir:
            cmd.append(f'-L{lib_dir}')
            cmd.append(f'-l{lib_name}')
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
                encoding='utf-8',
                errors='replace'
            )
            if result.returncode != 0:
                print(f"  ✘ Falha na compilação:")
                stderr_lines = result.stderr.strip().split('\n')
                for line in stderr_lines[-15:]:
                    print(f"     {line}")
                return False
            if not self.output_file.exists():
                print(f"  ✘ Compilação concluída mas arquivo não gerado")
                return False
            cache = {
                'source_hash': self._get_source_hash(),
                'build_time': datetime.now().isoformat(),
                'output_size': self.output_file.stat().st_size,
                'compiler': gcc,
            }
            self._save_cache(cache)
            size_kb = self.output_file.stat().st_size / 1024
            print(f"  ✔ Compilação bem-sucedida!")
            print(f"     Output: {self.output_file.name} ({size_kb:.1f} KB)")
            return True
        except subprocess.TimeoutExpired:
            print(f"  ✘ Timeout na compilação (>60s)")
            return False
        except Exception as e:
            print(f"  ✘ Erro: {e}")
            return False
def ensure_decoder_built(project_root: str) -> bool:
    builder = HermesNativeBuilder(project_root)
    return builder.build()
if __name__ == '__main__':
    project_root = Path.cwd().resolve()
    print(f"\n🔨 Hermes Native Decoder - Auto-Build\n")
    builder = HermesNativeBuilder(str(project_root))
    success = builder.build()
    if success:
        print(f"\n✔ Decoder pronto para uso!")
    else:
        print(f"\n✘ Falha na compilação")
        sys.exit(1)
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/native/build_mercury.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** build_mercury
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
#!/usr/bin/env python3
import sys
import subprocess
import sysconfig
from pathlib import Path
def build_mercury():
    print("🔨 Compilando Mercury Core Engine...")
    from doxoade.tools.janus_systems import Janus
    info = Janus.get_info()
    gcc = info.compiler_path if info else "gcc"
    print(f"GCC: {gcc}")
    python_include = sysconfig.get_path('include')
    python_libs_dir = Path(sys.base_prefix) / 'libs'
    python_version = f"{sys.version_info.major}{sys.version_info.minor}"
    source = Path(__file__).parent / 'mercury_core_v2.c'
    output = Path(__file__).parent / 'mercury_core.pyd'
    cmd = [
        gcc,
        '-O2',
        '-shared',
        '-static-libgcc',
        '-fPIC',
        '-march=westmere',
        '-msse4.2',
        f'-I{python_include}',
        str(source),
        '-o', str(output),
        f'-L{python_libs_dir}',
        f'-lpython{python_version}',
    ]
    print(f"Comando: {' '.join(cmd)}")
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=60,
            encoding='utf-8', errors='replace'
        )
        if result.returncode != 0:
            print("✘ Erro na compilação:")
            print(result.stderr)
            return False
        if not output.exists():
            print("✘ Compilação concluída mas arquivo não gerado")
            return False
        size_kb = output.stat().st_size / 1024
        print("✔ Compilação bem-sucedida!")
        print(f"   Output: {output.name} ({size_kb:.1f} KB)")
        return True
    except subprocess.TimeoutExpired:
        print("✘ Timeout na compilação (>60s)")
        return False
    except Exception as e:
        print(f"✘ Erro: {e}")
        return False
if __name__ == '__main__':
    success = build_mercury()
    sys.exit(0 if success else 1)
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/native/build_mercury_v2.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** find_gcc, build_mercury

```python
#!/usr/bin/env python3
import os
import sys
import subprocess
import sysconfig
from pathlib import Path
def find_gcc() -> str | None:
    from doxoade.tools.janus_systems import Janus
    info = Janus.get_info()
    return info.compiler_path if info else None
def build_mercury() -> bool:
    root = Path(__file__).resolve().parent
    src = root / 'mercury_core.c'
    if os.name == 'nt':
        out = root / 'mercury_core.dll'
    else:
        out = root / 'mercury_core.so'
    gcc = find_gcc()
    if not gcc:
        print("✘ GCC não encontrado. Instale w64devkit ou adicione gcc ao PATH.")
        return False
    if not src.exists():
        print(f"✘ Arquivo fonte não encontrado: {src}")
        return False
    cmd = [
        gcc,
        '-O3',                    
        '-shared',                
        '-static-libgcc',         
        '-fPIC',                  
        '-march=westmere',        
        '-msse4.2',               
        '-funroll-loops',         
        str(src),
        '-o', str(out),
    ]
    print(f"🔨 Compilando Mercury Core Engine v3.0...")
    print(f"   GCC: {gcc}")
    print(f"   Source: {src.name}")
    print(f"   Output: {out.name}")
    print(f"   Otimizações: Zero-Allocation, Branchless, SSE4.2")
    print(f"   Modo: DLL pura (ctypes) — zero Python.h")
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        size_kb = out.stat().st_size / 1024
        print(f"✔ Sucesso! Motor nativo v3.0 gerado: {out.name}")
        print(f"   Tamanho: {size_kb:.1f} KB")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✘ Erro na compilação:")
        print(f"   stdout: {e.stdout}")
        print(f"   stderr: {e.stderr}")
        return False
if __name__ == '__main__':
    success = build_mercury()
    sys.exit(0 if success else 1)
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/native/fast_search.s`
- **Complexity:** 0 | **Status:** corrupt

```asm
# fast_search.s - Motor de Busca SSE2 Ultra-Veloce
# ABI: Windows x64 (RCX = buf, RDX = len, R8 = target_char)
# Otimizado para Intel Atom N2808
.text
.globl nexus_asm_fast_tag_check
nexus_asm_fast_tag_check:
    # 1. Setup Inicial
    testq %rdx, %rdx            # Se len == 0, sai fora
    jz .not_found
    # 2. BROADCAST: Preenche XMM0 com 16 cópias do target_char
    # Isso é Zero-Allocation: preparamos o alvo no "ar" (registradores)
    movd %r8d, %xmm0            # Move target (R8) para XMM0
    punpcklbw %xmm0, %xmm0      # 1 -> 2 bytes
    punpcklwd %xmm0, %xmm0      # 2 -> 4 bytes
    pshufd $0, %xmm0, %xmm0     # 4 -> 16 bytes (Broadcast completo)
.loop_simd:
    cmpq $16, %rdx              # Temos 16 bytes para processar?
    jl .scalar_tail             # Se não, vai para o resto (limpeza)
    # 3. LEITURA VETORIAL: Carrega 16 bytes do arquivo sem alocar nada
    movdqu (%rcx), %xmm1        # Carrega 16 bytes (unaligned para seguranca)
    # 4. COMPARAÇÃO PARALELA: Compara 16 bytes simultaneamente
    pcmpeqb %xmm0, %xmm1        # Compara XMM1 com XMM0 (Target)
    # 5. EXTRAÇÃO DE MÁSCARA: Transforma resultado em bits (1 bit por caractere)
    pmovmskb %xmm1, %eax        # Se houver match, EAX terá bits em 1
    testl %eax, %eax            # Algum caractere bateu?
    jnz .found                  # Se sim, pula para o sucesso
    # 6. AVANÇO DE PONTEIRO: Pula 16 bytes de uma vez
    addq $16, %rcx
    subq $16, %rdx
    jmp .loop_simd
.scalar_tail:
    # Processa os bytes restantes (< 16) um por um
    testq %rdx, %rdx
    jz .not_found
    cmpb (%rcx), %r8b
    je .found
    incq %rcx
    decq %rdx
    jmp .scalar_tail
.found:
    movq $1, %rax               # Retorna 1 (True) no registrador RAX
    ret
.not_found:
    xorq %rax, %rax             # Retorna 0 (False)
    ret
# Adicione ao seu fast_search.s
.globl nexus_asm_structural_weight
# Windows x64 ABI: RCX=buf, RDX=len
# Retorna: RAX (nodes), RDX (loops), R8 (depth) via ponteiros ou compactado
nexus_asm_structural_weight:
    xorq %rax, %rax             # Contador de Nodes ( ( [ { = )
    xorq %r8, %r8              # Contador de Loops ( f w )
.weight_loop:
    cmpq $0, %rdx
    jz .weight_done
    movb (%rcx), %bl
    # Check de Nodes: ( [ { = 
    cmpb $40, %bl   # '('
    je .is_node
    cmpb $91, %bl   # '['
    je .is_node
    cmpb $123, %bl
    je .is_node
    cmpb $61, %bl
    je .is_node
    jmp .check_loop
.is_node:
    incq %rax
    jmp .next_byte
.check_loop:
    # Check de Loops: 'f' (for) ou 'w' (while)
    cmpb $102, %bl  # 'f'
    je .is_loop
    cmpb $119, %bl  # 'w'
    je .is_loop
    jmp .next_byte
.is_loop:
    incq %r8
.next_byte:
    incq %rcx
    decq %rdx
    jmp .weight_loop
.weight_done:
    # Retorna o peso combinado em RAX (Bits 0-31: Nodes, Bits 32-63: Loops)
    shlq $32, %r8
    orq %r8, %rax
    ret
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/native/mercury_core.c`
- **Complexity:** 21 | **Status:** stable_c_cpp
- **Functions:** mercury_free, load_dictionary_contiguous, mercury_decode_hbd1, free_dictionary, mercury_version

```c
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>
#ifdef _WIN32
    #define MERCURY_EXPORT __declspec(dllexport)
#else
    #define MERCURY_EXPORT __attribute__((visibility("default")))
#endif
typedef struct {
    char* buffer;
    char* pointers[256];
    int   lengths[256];
    int   count;
} TokenDictionary;
static int load_dictionary_contiguous(
    const uint8_t* data,
    size_t         data_size,
    size_t*        offset,
    uint16_t       tk_count,
    TokenDictionary* dict
) {
    if (tk_count > 254) return -1;
    size_t total_token_size = 0;
    size_t temp_offset = *offset;
    for (int i = 0; i < tk_count; i++) {
        if (temp_offset + 2 > data_size) return -1;
        uint16_t plen = (uint16_t)(data[temp_offset] | (data[temp_offset + 1] << 8));
        temp_offset += 2 + plen;
        total_token_size += plen;
    }
    dict->buffer = (char*)malloc(total_token_size > 0 ? total_token_size : 1);
    if (!dict->buffer) return -1;
    dict->count = tk_count;
    char* current = dict->buffer;
    for (int i = 0; i < tk_count; i++) {
        if (*offset + 2 > data_size) {
            free(dict->buffer);
            dict->buffer = NULL;
            return -1;
        }
        uint16_t plen = (uint16_t)(data[*offset] | (data[*offset + 1] << 8));
        *offset += 2;
        if (*offset + plen > data_size) {
            free(dict->buffer);
            dict->buffer = NULL;
            return -1;
        }
        memcpy(current, data + *offset, plen);
        dict->pointers[i] = current;
        dict->lengths[i]  = plen;
        current += plen;
        *offset += plen;
    }
    return 0;
}
static void free_dictionary(TokenDictionary* dict) {
    if (dict->buffer) {
        free(dict->buffer);
        dict->buffer = NULL;
    }
}
MERCURY_EXPORT char* mercury_decode_hbd1(
    const char* input_data,
    size_t      input_size,
    size_t*     out_size
) {
    if (!input_data || input_size < 11 || !out_size) return NULL;
    const uint8_t* data = (const uint8_t*)input_data;
    if (memcmp(data, "HBD1", 4) != 0) return NULL;
    uint16_t tk_count = (uint16_t)(data[5] | (data[6] << 8));
    uint32_t orig_sz  = (uint32_t)(data[7] | (data[8] << 8) | (data[9] << 16) | (data[10] << 24));
    size_t offset = 11;
    TokenDictionary dict;
    if (load_dictionary_contiguous(data, input_size, &offset, tk_count, &dict) != 0) {
        return NULL; 
    }
    if (offset + 4 > input_size) {
        free_dictionary(&dict);
        return NULL;
    }
    uint32_t payload_size = (uint32_t)(data[offset] | (data[offset+1] << 8) |
                                       (data[offset+2] << 16) | (data[offset+3] << 24));
    offset += 4;
    if (offset + payload_size > input_size) {
        free_dictionary(&dict);
        return NULL;
    }
    char* out_buf = (char*)malloc(orig_sz > 0 ? orig_sz + 1 : 1);
    if (!out_buf) {
        free_dictionary(&dict);
        return NULL;
    }
    const uint8_t* payload = data + offset;
    size_t out_pos = 0;
    size_t i = 0;
    while (i < payload_size) {
        uint8_t c = payload[i];
        if (c == 0xFF && i + 1 < payload_size) {
            uint8_t idx = payload[i+1];
            if (idx < dict.count) {
                size_t tok_len = dict.lengths[idx];
                if (out_pos + tok_len > orig_sz) {
                    free(out_buf);
                    free_dictionary(&dict);
                    return NULL; 
                }
                memcpy(out_buf + out_pos, dict.pointers[idx], tok_len);
                out_pos += tok_len;
                i += 2;
                continue;
            }
        }
        if (out_pos + 1 > orig_sz) {
            free(out_buf);
            free_dictionary(&dict);
            return NULL; 
        }
        out_buf[out_pos++] = c;
        i++;
    }
    out_buf[out_pos] = '\0';
    *out_size = out_pos;
    free_dictionary(&dict);
    return out_buf;
}
MERCURY_EXPORT void mercury_free(void* ptr) {
    if (ptr) free(ptr);
}
MERCURY_EXPORT const char* mercury_version() {
    return "Mercury Core Engine v3.1 (HBD1 Fix)";
}
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/native/mercury_core_v2.c`
- **Complexity:** 25 | **Status:** stable_c_cpp
- **Functions:** mercury_free, PRINCIPAL, free_dictionary, TOKENS, mercury_version

```c
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>
#ifdef _WIN32
    #define MERCURY_EXPORT __declspec(dllexport)
#else
    #define MERCURY_EXPORT __attribute__((visibility("default")))
#endif
typedef struct {
    char* buffer;           
    char* pointers[256];    
    int   lengths[256];     
    int   count;            
} TokenDictionary;
static int load_dictionary_contiguous(
    const uint8_t* data,
    size_t         data_size,
    size_t*        offset,
    TokenDictionary* dict
) {
    if (*offset + 2 > data_size) return -1;
    uint16_t tk_count = (uint16_t)(data[*offset] | (data[*offset + 1] << 8));
    *offset += 2;
    if (tk_count > 254) return -1;
    size_t total_token_size = 0;
    size_t temp_offset = *offset;
    for (int i = 0; i < tk_count; i++) {
        if (temp_offset + 2 > data_size) return -1;
        uint16_t plen = (uint16_t)(data[temp_offset] | (data[temp_offset + 1] << 8));
        temp_offset += 2 + plen;
        total_token_size += plen;
    }
    dict->buffer = (char*)malloc(total_token_size > 0 ? total_token_size : 1);
    if (!dict->buffer) return -1;
    dict->count = tk_count;
    char* current = dict->buffer;
    for (int i = 0; i < tk_count; i++) {
        if (*offset + 2 > data_size) {
            free(dict->buffer);
            dict->buffer = NULL;
            return -1;
        }
        uint16_t plen = (uint16_t)(data[*offset] | (data[*offset + 1] << 8));
        *offset += 2;
        if (*offset + plen > data_size) {
            free(dict->buffer);
            dict->buffer = NULL;
            return -1;
        }
        memcpy(current, data + *offset, plen);
        dict->pointers[i] = current;
        dict->lengths[i]  = plen;
        current += plen;
        *offset += plen;
    }
    return 0;
}
static void free_dictionary(TokenDictionary* dict) {
    if (dict->buffer) {
        free(dict->buffer);
        dict->buffer = NULL;
    }
}
MERCURY_EXPORT char* mercury_decode_hbd1(
    const char* input_data,
    size_t      input_size,
    size_t*     out_size
) {
    if (!input_data || input_size < 11 || !out_size) return NULL;
    const uint8_t* data = (const uint8_t*)input_data;
    if (memcmp(data, "HBD1", 4) != 0) return NULL;
    uint32_t orig_sz = (uint32_t)(data[7]  | (data[8]  << 8) |
                                  (data[9]  << 16) | (data[10] << 16) << 8);
    TokenDictionary dict = {0};
    size_t offset = 11;
    if (load_dictionary_contiguous(data, input_size, &offset, &dict) != 0) {
        return NULL;
    }
    if (offset + 4 > input_size) {
        free_dictionary(&dict);
        return NULL;
    }
    uint32_t payload_sz = (uint32_t)(data[offset]      | (data[offset + 1] << 8) |
                                     (data[offset + 2] << 16) | (data[offset + 3] << 24));
    offset += 4;
    if (offset + payload_sz > input_size) {
        free_dictionary(&dict);
        return NULL;
    }
    size_t out_cap = (orig_sz > 0) ? (orig_sz + 1) : (payload_sz * 4 + 1);
    char* out = (char*)malloc(out_cap);
    if (!out) {
        free_dictionary(&dict);
        return NULL;
    }
    char*              dst = out;
    const uint8_t*     src = data + offset;
    const uint8_t*     end = src + payload_sz;
    char*              out_end = out + out_cap;
    while (src < end) {
        uint8_t c = *src++;
        if (c == 0xFF) {
            if (src < end) {
                uint8_t tid = *src++;
                if (tid < dict.count) {
                    int len = dict.lengths[tid];
                    if (dst + len > out_end) {
                        size_t new_cap = out_cap * 2;
                        char* new_buf = (char*)realloc(out, new_cap);
                        if (!new_buf) {
                            free(out);
                            free_dictionary(&dict);
                            return NULL;
                        }
                        dst = new_buf + (dst - out);
                        out_end = new_buf + new_cap;
                        out = new_buf;
                        out_cap = new_cap;
                    }
                    memcpy(dst, dict.pointers[tid], len);
                    dst += len;
                }
            }
        } else {
            if (dst + 1 > out_end) {
                size_t new_cap = out_cap * 2;
                char* new_buf = (char*)realloc(out, new_cap);
                if (!new_buf) {
                    free(out);
                    free_dictionary(&dict);
                    return NULL;
                }
                dst = new_buf + (dst - out);
                out_end = new_buf + new_cap;
                out = new_buf;
                out_cap = new_cap;
            }
            *dst++ = (char)c;
        }
    }
    *dst = '\0';
    *out_size = (size_t)(dst - out);
    free_dictionary(&dict);
    return out;
}
MERCURY_EXPORT void mercury_free(void* ptr) {
    if (ptr) free(ptr);
}
MERCURY_EXPORT const char* mercury_version(void) {
    return "Mercury Core Engine v3.0 (DLL Pura — Zero Python.h — Branchless)";
}
```

### ⚡ [Atena] `doxoade/tools/vulcan/native/nexus_asm.h`
- **Complexity:** 1 | **Status:** stable_c_cpp

```c
#ifndef NEXUS_ASM_H
#define NEXUS_ASM_H
#include <stdint.h>
uint64_t nexus_asm_crc32(const uint8_t* buf, int64_t len);
int64_t nexus_asm_search_char(const uint8_t* buf, int64_t len, int64_t target);
int64_t nexus_asm_cmov(int64_t selector, int64_t val_true, int64_t val_false);
int64_t nexus_asm_vec_search(const uint8_t* buf, int64_t len, int64_t target);
long nexus_asm_popcount(long value);
#endif
```

### ⚡ [Unknown] `doxoade/tools/vulcan/native/nexus_asm.s`
- **Complexity:** 0 | **Status:** unknown

```asm
.text
# ---------------------------------------------------------------------------
# nexus_asm_search_char: Busca um byte em um buffer (16 bytes por ciclo)
# Windows x64: RCX=buf, RDX=len, R8=target_char
# ---------------------------------------------------------------------------
.globl nexus_asm_search_char
nexus_asm_search_char:
    movd %r8d, %xmm0        # Move o caractere alvo para o registrador SIMD
    pxor %xmm1, %xmm1       # Limpa xmm1
    pshufb %xmm1, %xmm0     # Distribui o caractere por todos os 16 bytes de xmm0
    xor %rax, %rax          # Índice = 0
search_loop:
    cmp %rdx, %rax
    jge not_found           # Se índice >= len, sai
    # Carrega 16 bytes do buffer
    movdqu (%rcx, %rax), %xmm2
    # Compara os 16 bytes com o alvo simultaneamente
    pcmpeqb %xmm0, %xmm2
    pmovmskb %xmm2, %r9d    # Gera uma máscara de bits dos resultados
    test %r9d, %r9d
    jnz found_match         # Se houver algum bit 1, achamos!
    add $16, %rax           # Pula 16 bytes de uma vez
    jmp search_loop
found_match:
    bsf %r9d, %r10d         # Acha a posição do primeiro bit setado
    add %r10, %rax
    ret
not_found:
    mov $-1, %rax
    ret
# ---------------------------------------------------------------------------
# nexus_asm_simd_match: Compara dois blocos de 16 bytes em um ciclo.
# Retorna 1 se forem idênticos, 0 se houver diferença.
# ---------------------------------------------------------------------------
.globl nexus_asm_simd_match
nexus_asm_simd_match:
    # RCX = ptr1, RDX = ptr2
    movdqu (%rcx), %xmm0    # Carrega 16 bytes do bloco 1
    movdqu (%rdx), %xmm1    # Carrega 16 bytes do bloco 2
    pcmpeqb %xmm1, %xmm0    # Compara byte a byte (SIMD)
    pmovmskb %xmm0, %eax    # Move a máscara de resultado para EAX
    xor $0xFFFF, %ax        # Inverte: se for 0, todos os bytes casaram
    setz %al                # Retorna 1 se AX era 0
    movzx %al, %rax
    ret
# ---------------------------------------------------------------------------
# nexus_asm_vec_search: Busca um byte em 16 posições simultaneamente (SSE4.2)
# ---------------------------------------------------------------------------
.globl nexus_asm_vec_search
nexus_asm_vec_search:
    test %rdx, %rdx
    jz vec_not_found
    # 1. Prepara o registrador de comparação
    movd %r8d, %xmm0        # Move o caractere para o início do xmm0
    pxor %xmm1, %xmm1       
    pshufb %xmm1, %xmm0     # Broadcast: espalha o caractere por todos os 16 bytes
    xor %rax, %rax          # rax = offset atual
vec_loop:
    # Verifica se faltam pelo menos 16 bytes
    mov %rdx, %r11
    sub %rax, %r11
    cmp $16, %r11
    jl scalar_fallback      # Se faltar menos de 16, vai pro modo lento final
    # 2. Carga e Comparação Atômica
    movdqu (%rcx, %rax), %xmm2 # Carrega 16 bytes da memória (unaligned)
    pcmpeqb %xmm0, %xmm2       # Compara os 16 de uma vez!
    pmovmskb %xmm2, %r10d      # Move os bits de resultado para r10d
    test %r10d, %r10d
    jnz vec_found              # Se não for zero, achamos um match!
    add $16, %rax              # Pula 16 bytes
    jmp vec_loop
vec_found:
    bsf %r10d, %r9d            # Bit Scan Forward: acha a posição do primeiro '1'
    add %r9, %rax
    ret
scalar_fallback:
    # Processa os últimos bytes um por um para evitar leitura fora do buffer
    cmp %rdx, %rax
    jge vec_not_found
    movzbl (%rcx, %rax), %r11d
    cmp %r8b, %r11b
    je scalar_done
    inc %rax
    jmp scalar_fallback
scalar_done:
    ret
vec_not_found:
    mov $-1, %rax
    ret
# ---------------------------------------------------------------------------
# nexus_asm_crc32: Hashing de Hardware SSE4.2
# Windows x64: RCX=buf, RDX=len
# ---------------------------------------------------------------------------
.globl nexus_asm_crc32
nexus_asm_crc32:
    xor %rax, %rax
    test %rdx, %rdx
    jz crc_end
crc_loop:
    cmp $8, %rdx
    jl crc_tail
    crc32q (%rcx), %rax     # Aceleração SSE4.2 do N2808
    add $8, %rcx
    sub $8, %rdx
    jnz crc_loop
crc_tail:
    test %rdx, %rdx
    jz crc_end
    crc32b (%rcx), %eax
    inc %rcx
    dec %rdx
    jnz crc_tail
crc_end:
    ret
```

### ⚡ [Atena] `doxoade/tools/vulcan/native/nexus_core.c`
- **Complexity:** 6 | **Status:** stable_c_cpp
- **Functions:** nexus_get_filename, nexus_find_in_buffer

```c
#define _GNU_SOURCE
#include <stdint.h>
#include <string.h>
int32_t nexus_find_in_buffer(const char* buffer, int32_t buf_len, const char* pattern, int32_t pat_len) {
    if (pat_len == 0 || buf_len < pat_len) return -1;
    char* found = (char*)memmem(buffer, buf_len, pattern, pat_len);
    if (found) {
        return (int32_t)(found - buffer);
    }
    return -1;
}
const char* nexus_get_filename(const char* path) {
    if (!path) return "";
    const char* last_slash = NULL;
    const char* p = path;
    while (*p) {
        if (*p == '/' || *p == '\\') {
            last_slash = p;
        }
        p++;
    }
    return last_slash ? (last_slash + 1) : path;
}
```

### ⚡ [Atena] `doxoade/tools/vulcan/native/nexus_kernels.c`
- **Complexity:** 17 | **Status:** stable_c_cpp
- **Functions:** Unix, memmem, NOGIL, nexus_starts_with_branchless, nexus_raw_search, nexus_asm_cmov, nexus_asm_cmov_double, nexus_branchless_div, nexus_select_int, nexus_branchless_select

```c
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdlib.h>
void *nexus_internal_memmem(const void *haystack, size_t h_len, const void *needle, size_t n_len) {
    if (n_len == 0) return (void *)haystack;
    if (h_len < n_len) return NULL;
    const unsigned char *h = (const unsigned char *)haystack;
    const unsigned char *n = (const unsigned char *)needle;
    for (size_t i = 0; i <= h_len - n_len; i++) {
        if (h[i] == n[0] && memcmp(&h[i], n, n_len) == 0) {
            return (void *)&h[i];
        }
    }
    return NULL;
}
int64_t nexus_raw_search(const uint8_t* haystack, int64_t h_len, const uint8_t* needle, int64_t n_len) {
    if (n_len <= 0 || h_len < n_len) return -1;
    void* pos = nexus_internal_memmem(haystack, h_len, needle, n_len);
    if (pos) return (int64_t)((uint8_t*)pos - haystack);
    return -1;
}
int64_t nexus_select_int(int64_t condition, int64_t a, int64_t b) {
    return (a & -condition) | (b & ~-condition);
}
int32_t nexus_starts_with_branchless(const uint8_t* data, const uint8_t* prefix, int32_t len) {
    return (memcmp(data, prefix, len) == 0);
}
int64_t nexus_branchless_select(int64_t selector, int64_t val_a, int64_t val_b) {
    return selector ? val_a : val_b;
}
double nexus_branchless_div(double a, double b) {
    return a / (b + (b == 0)); 
}
void nexus_path_normalize(char* path) {
    if (!path) return;
    for (char* p = path; *p; p++) {
        if (*p == '\\') *p = '/'; 
    }
}
int64_t nexus_nogil_scan(const uint8_t* data, int64_t size, uint8_t target) {
    if (!data || size <= 0) return -1;
    for (int64_t i = 0; i < size; i++) {
        if (data[i] == target) return i;
    }
    return -1;
}
int64_t nexus_asm_cmov(int64_t selector, int64_t val_a, int64_t val_b) {
    return nexus_branchless_select(selector, val_a, val_b);
}
double nexus_asm_cmov_double(long long selector, double val_true, double val_false) {
    return selector ? val_true : val_false;
}
```

### ⚡ [Atena] `doxoade/tools/vulcan/native/nexus_kernels.h`
- **Complexity:** 26 | **Status:** stable_c_cpp
- **Functions:** nexus_encode_varint_branchless, nexus_starts_with_branchless, nexus_get_filename, nexus_raw_search, nexus_asm_cmov, nexus_branchless_div, nexus_asm_popcount, nexus_path_normalize, nexus_asm_vec_search, nexus_select_int, nexus_branchless_select

```c
#ifndef NEXUS_ASM_H
#define NEXUS_ASM_H
#include <stdint.h>
#include <stddef.h>
#include <string.h>
uint64_t nexus_asm_crc32(const uint8_t* buf, int64_t len);
int64_t nexus_asm_search_char(const uint8_t* buf, int64_t len, int64_t target);
double nexus_asm_cmov_double(long long selector, double val_true, double val_false);
static inline int64_t nexus_asm_vec_search(const uint8_t* buf, int64_t len, int64_t target) {
    if (!buf || len <= 0) return -1;
    for (int64_t i = 0; i < len; i++) {
        if (buf[i] == (uint8_t)target) return i;
    }
    return -1;
}
static inline long nexus_asm_popcount(long value) {
    #ifdef _MSC_VER
        return (long)__popcnt((unsigned int)value);
    #else
        return (long)__builtin_popcountl((unsigned long)value);
    #endif
}
static inline void *nexus_internal_memmem(const void *h, size_t hl, const void *n, size_t nl) {
    if (nl == 0) return (void *)h;
    if (hl < nl) return NULL;
    const unsigned char *haystack = (const unsigned char *)h;
    const unsigned char *needle = (const unsigned char *)n;
    for (size_t i = 0; i <= hl - nl; i++) {
        if (haystack[i] == needle[0] && memcmp(&haystack[i], needle, nl) == 0) {
            return (void *)&haystack[i];
        }
    }
    return NULL;
}
static inline int64_t nexus_raw_search(const uint8_t* h, int64_t hl, const uint8_t* n, int64_t nl) {
    if (nl <= 0 || hl < nl) return -1;
    const unsigned char *haystack = (const unsigned char *)h;
    const unsigned char *needle = (const unsigned char *)n;
    for (size_t i = 0; i <= (size_t)(hl - nl); i++) {
        if (haystack[i] == needle[0] && memcmp(&haystack[i], needle, (size_t)nl) == 0) {
            return (int64_t)i;
        }
    }
    return -1;
}
static inline int64_t nexus_branchless_select(int64_t selector, int64_t val_a, int64_t val_b) {
    return selector ? val_a : val_b;
}
static inline int64_t nexus_asm_cmov(int64_t selector, int64_t val_true, int64_t val_false) {
    return selector ? val_true : val_false;
}
static inline int64_t nexus_select_int(int64_t condition, int64_t a, int64_t b) {
    return (a & -condition) | (b & ~-condition);
}
static inline double nexus_branchless_div(double a, double b) {
    return a / (b + (b == 0)); 
}
static inline int32_t nexus_starts_with_branchless(const uint8_t* data, const uint8_t* prefix, int32_t len) {
    return (memcmp(data, prefix, len) == 0);
}
static inline void nexus_path_normalize(char* path) {
    if (!path) return;
    for (; *path; path++) if (*path == '\\') *path = '/';
}
static inline const char* nexus_get_filename(const char* path) {
    if (!path) return "";
    const char* last = path;
    for (const char* p = path; *p; p++) {
        if (*p == '/' || *p == '\\') last = p + 1;
    }
    return last;
}
static inline int nexus_encode_varint_branchless(uint64_t n, uint8_t* out) {
    uint32_t bits = n ? 64 - __builtin_clzll(n) : 1;
    uint32_t bytes = (bits + 6) / 7;
    switch(bytes) {
        case 9: out[8] = (uint8_t)((n >> 56) | 0x80);
        case 8: out[7] = (uint8_t)((n >> 49) | 0x80);
        case 7: out[6] = (uint8_t)((n >> 42) | 0x80);
        case 6: out[5] = (uint8_t)((n >> 35) | 0x80);
        case 5: out[4] = (uint8_t)((n >> 28) | 0x80);
        case 4: out[3] = (uint8_t)((n >> 21) | 0x80);
        case 3: out[2] = (uint8_t)((n >> 14) | 0x80);
        case 2: out[1] = (uint8_t)((n >> 7) | 0x80);
        case 1: out[0] = (uint8_t)(n & 0x7F);
    }
    out[bytes-1] &= 0x7F;
    return (int)bytes;
}
#endif
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/native/soteria_scribe_advance.c`
- **Complexity:** 0 | **Status:** truncated

```c
#include <windows.h>
#include <string.h>
#include <stdio.h>
#include <stdint.h>
#define MAX_MARKER_SIZE 512
#define MAX_FUNC_NAME   256
const char* PY_TRIGGER       = "def ";
const char* PY_ASYNC_TRIGGER = "async def ";
const char* C_MARKER         = "    SOTERIA_ENTER(\"%s\");\n";
const char* PY_MARKER        = "\nchief_heartbeat('SHADOW', 'ENTER', {'f': '%s'})\n";
void extract_name(const char* src, char* dest, int max_len) {
    if (max_len <= 0) {
        if (max_len == 0) return;
        dest[0] = '\0';
        return;
    }
    int i = 0;
    while (src[i] != '(' && src[i] != ' ' && src[i] != '\0' && i < max_len - 1) {
        dest[i] = src[i];
        i++;
    }
    dest[i] = '\0';
}
__declspec(dllexport) int vax_process_buffer(
    const char* input,
    char* output,
    int in_len,
    int out_len,      
    int is_c_lang
) {
    if (!input || !output || in_len <= 0 || out_len <= 0) return -1;
    int out_pos = 0;
    int line_start = 1;
    char func_name[MAX_FUNC_NAME];
    char injection[MAX_MARKER_SIZE];
    for (int i = 0; i < in_len; i++) {
        if (out_pos >= out_len - 1) break;
        output[out_pos++] = input[i];
        if (line_start) {
            int trigger_found = 0;
            int offset = 0;
            if (!is_c_lang) {
                if (i + 4 <= in_len && strncmp(&input[i], PY_TRIGGER, 4) == 0) {
                    offset = 4;
                    trigger_found = 1;
                } else if (i + 11 <= in_len && strncmp(&input[i], "async def ", 11) == 0) {
                    offset = 11;  
                    trigger_found = 1;
                }
                if (trigger_found) {
                    extract_name(&input[i + offset], func_name, MAX_FUNC_NAME);
                    snprintf(injection, MAX_MARKER_SIZE, PY_MARKER, func_name);
                    while (i < in_len && input[i] != ':' && out_pos < out_len - 1) {
                        output[out_pos++] = input[++i];
                    }
                    int inj_len = (int)strlen(injection);
                    if (out_pos + inj_len < out_len) {
                        memcpy(&output[out_pos], injection, inj_len);
                        out_pos += inj_len;
                    }
                }
            } else {
                if (input[i] == '{') {
                    int has_soteria = 0;
                    int lookahead_pos = i + 1;
                    while (lookahead_pos < in_len && (input[lookahead_pos] == ' ' || 
                           input[lookahead_pos] == '\t' || input[lookahead_pos] == '\n' || 
                           input[lookahead_pos] == '\r')) {
                        lookahead_pos++;
                    }
                    if (lookahead_pos + 13 < in_len && 
                        strncmp(&input[lookahead_pos], "SOTERIA_ENTER", 13) == 0) {
                        has_soteria = 1;
                    }
                    if (!has_soteria) {
                        const char* tag = "\n    SOTERIA_ENTER(\"native_func\");";
                        int tag_len = (int)strlen(tag);
                        if (out_pos + tag_len < out_len) {
                            memcpy(&output[out_pos], tag, tag_len);
                            out_pos += tag_len;
                        }
                    }
                }
            }
        }
        line_start = (input[i] == '\n');
    }
    if (out_pos < out_len) {
        output[out_pos] = '\0';
    } else {
        output[out_len - 1] = '\0';
    }
    return out_pos;
}
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/native/vls_scanner.c`
- **Complexity:** 3 | **Status:** stable_c_cpp
- **Functions:** vls_filter_bitmaps

```c
#include <stdint.h>
#include <stdio.h>
__declspec(dllexport) int vls_filter_bitmaps(
    const uint64_t* bitmaps, 
    int32_t* results, 
    int total_count, 
    uint64_t mask
) {
    int match_count = 0;
    for (int i = 0; i < total_count; i++) {
        if ((bitmaps[i] & mask) == mask) {
            results[match_count++] = i + 1; 
        }
    }
    return match_count;
}
```

### ⚡ [Unknown] `doxoade/tools/vulcan/native/warp_math.s`
- **Complexity:** 0 | **Status:** unknown

```asm
# ---------------------------------------------------------------------------
# Nexus Warp Math - SSE4.2 Optimization for N2808
# Função: nexus_fast_hash (Calcula um checksum simples de 64 bits em ASM)
# ---------------------------------------------------------------------------
.text
.globl nexus_fast_hash
.type nexus_fast_hash, @function
nexus_fast_hash:
    # rcx = buffer, rdx = len
    xor %rax, %rax
    test %rdx, %rdx
    jz end_hash
loop_hash:
    # Usa a instrução CRC32 (disponível no SSE4.2 do seu Atom)
    crc32b (%rcx), %eax
    inc %rcx
    dec %rdx
    jnz loop_hash
end_hash:
    ret
```

### ⚡ [Atena] `doxoade/tools/vulcan/nexus_math.c`
- **Complexity:** 7 | **Status:** stable_c_cpp
- **Functions:** __declspec

```c
#include <stdint.h>
#ifdef _WIN32
    #define EXPORT __declspec(dllexport)
#else
    #define EXPORT
#endif
EXPORT int nexus_encode_varint_branchless(uint64_t n, uint8_t* out) {
    uint32_t bits = n ? 64 - __builtin_clzll(n) : 1;
    uint32_t bytes = (bits + 6) / 7;
    switch(bytes) {
        case 5: out[4] = (uint8_t)(n >> 28); n |= 0x08000000;
        case 4: out[3] = (uint8_t)((n >> 21) | 0x80);
        case 3: out[2] = (uint8_t)((n >> 14) | 0x80);
        case 2: out[1] = (uint8_t)((n >> 7) | 0x80);
        case 1: out[0] = (uint8_t)(n & 0x7F);
    }
    if (bytes > 1) out[bytes-1] &= 0x7F; 
    else out[0] &= 0x7F;
    return bytes;
}
```

### ⚡ [Poseidon] `doxoade/tools/vulcan/object_allocation_scanner.py`
- **Complexity:** 41 | **Status:** stable
- **Functions:** scan_file, scan_source, scan_pyx, render_report, score, total_score, auto_fixable, estimated_allocs_per_call, total_score, hot_functions, all_auto_fixable, __init__, visit_For, visit_While, in_loop, __init__, _snippet, _in_loop, _report, _add, visit_FunctionDef, visit_For, visit_While, visit_BinOp, visit_AugAssign, visit_Call, visit_Lambda, visit_Assign, visit_Return, visit_Try, visit_List, visit_Expr, _check_tuple_unpack, visit_Assign2

```python
from __future__ import annotations
import ast
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
class AllocPattern(str, Enum):
    LIST_CONCAT = 'list_concat'
    TUPLE_UNPACK = 'tuple_unpack'
    DICT_TEMP = 'dict_temp'
    LIST_COMP_RETURN = 'list_comp_return'
    STR_CONCAT = 'str_concat'
    BOXED_NUMERIC = 'boxed_numeric'
    RANGE_ENUMERATE = 'range_enumerate'
    ZIP_TEMP = 'zip_temp'
    SLICE_COPY = 'slice_copy'
    EXCEPTION_FLOW = 'exception_flow'
    KWARGS_DICT = 'kwargs_dict'
    LAMBDA_HOTPATH = 'lambda_hotpath'
    NESTED_LIST_FLAT = 'nested_list_flat'
class ReduceStrategy(str, Enum):
    TYPED_MEMORYVIEW = 'typed_memoryview'
    CDEF_STRUCT = 'cdef_struct'
    CDEF_VAR = 'cdef_var'
    PREALLOCATE = 'preallocate'
    INDEX_LOOP = 'index_loop'
    BYTEARRAY_BUFFER = 'bytearray_buffer'
    INLINE_CDEF = 'inline_cdef'
    NUMPY_ARRAY = 'numpy_array'
    EXPLICIT_PARAMS = 'explicit_params'
    CONDITIONAL_FLOW = 'conditional_flow'
    YIELD_STREAM = 'yield_stream'
@dataclass
class AllocationSite:
    pattern: AllocPattern
    strategy: ReduceStrategy
    lineno: int
    col: int
    func_name: str
    snippet: str
    in_loop: bool = False
    cost: int = 1
    confidence: str = 'medium'
    auto_fix: bool = False
    @property
    def score(self) -> int:
        base = self.cost * (3 if self.in_loop else 1)
        if self.confidence == 'high':
            base += 2
        if self.confidence == 'medium':
            base += 1
        return base
@dataclass
class FunctionAllocReport:
    func_name: str
    lineno: int
    sites: list[AllocationSite] = field(default_factory=list)
    @property
    def total_score(self) -> int:
        return sum((s.score for s in self.sites))
    @property
    def auto_fixable(self) -> list[AllocationSite]:
        return [s for s in self.sites if s.auto_fix]
    @property
    def estimated_allocs_per_call(self) -> int:
        return sum((s.cost * (3 if s.in_loop else 1) for s in self.sites))
@dataclass
class ModuleAllocReport:
    path: Path
    functions: list[FunctionAllocReport] = field(default_factory=list)
    @property
    def total_score(self) -> int:
        return sum((f.total_score for f in self.functions))
    @property
    def hot_functions(self) -> list[FunctionAllocReport]:
        return sorted([f for f in self.functions if f.total_score > 3], key=lambda f: f.total_score, reverse=True)
    @property
    def all_auto_fixable(self) -> list[AllocationSite]:
        return [s for f in self.functions for s in f.auto_fixable]
class _LoopDepthTracker(ast.NodeVisitor):
    def __init__(self):
        self._depth = 0
        self._loop_lines: set[int] = set()
    def visit_For(self, node):
        self._depth += 1
        self._loop_lines.update(range(node.lineno, getattr(node, 'end_lineno', node.lineno) + 1))
        self.generic_visit(node)
        self._depth -= 1
    def visit_While(self, node):
        self._depth += 1
        self._loop_lines.update(range(node.lineno, getattr(node, 'end_lineno', node.lineno) + 1))
        self.generic_visit(node)
        self._depth -= 1
    def in_loop(self, lineno: int) -> bool:
        return lineno in self._loop_lines
class ObjectAllocationScanner(ast.NodeVisitor):
    def __init__(self, source_lines: list[str]):
        self._lines = source_lines
        self._current_func: str = '<module>'
        self._current_func_lineno: int = 0
        self._loop_tracker = _LoopDepthTracker()
        self._func_reports: dict[str, FunctionAllocReport] = {}
        self._loop_stack: list[ast.AST] = []
    def _snippet(self, node: ast.AST) -> str:
        lineno = getattr(node, 'lineno', 0)
        if 0 < lineno <= len(self._lines):
            return self._lines[lineno - 1].strip()[:80]
        return ''
    def _in_loop(self) -> bool:
        return len(self._loop_stack) > 0
    def _report(self) -> FunctionAllocReport:
        key = self._current_func
        if key not in self._func_reports:
            self._func_reports[key] = FunctionAllocReport(func_name=key, lineno=self._current_func_lineno)
        return self._func_reports[key]
    def _add(self, node: ast.AST, pattern: AllocPattern, strategy: ReduceStrategy, cost: int=1, confidence: str='medium', auto_fix: bool=False):
        self._report().sites.append(AllocationSite(pattern=pattern, strategy=strategy, lineno=getattr(node, 'lineno', 0), col=getattr(node, 'col_offset', 0), func_name=self._current_func, snippet=self._snippet(node), in_loop=self._in_loop(), cost=cost, confidence=confidence, auto_fix=auto_fix))
    def visit_FunctionDef(self, node: ast.FunctionDef):
        prev_func = self._current_func
        prev_lineno = self._current_func_lineno
        self._current_func = node.name
        self._current_func_lineno = node.lineno
        args = node.args
        if args.kwarg:
            self._add(node, AllocPattern.KWARGS_DICT, ReduceStrategy.EXPLICIT_PARAMS, cost=2, confidence='medium')
        self.generic_visit(node)
        self._current_func = prev_func
        self._current_func_lineno = prev_lineno
    visit_AsyncFunctionDef = visit_FunctionDef
    def visit_For(self, node: ast.For):
        self._loop_stack.append(node)
        self.generic_visit(node)
        self._loop_stack.pop()
    def visit_While(self, node: ast.While):
        self._loop_stack.append(node)
        self.generic_visit(node)
        self._loop_stack.pop()
    def visit_BinOp(self, node: ast.BinOp):
        if isinstance(node.op, ast.Add) and isinstance(node.left, ast.List) and isinstance(node.right, ast.List) and self._in_loop():
            self._add(node, AllocPattern.LIST_CONCAT, ReduceStrategy.PREALLOCATE, cost=2, confidence='high', auto_fix=True)
        self.generic_visit(node)
    _NUMERIC_VAR_RE = re.compile('^(?:score|total|count|num|n|idx|size|len|sum|acc|result|alloc|cost|hits|weight|rate|delta|offset|pos|step|total_\\w+|\\w+_count|\\w+_n|\\w+_score|\\w+_total|[ijk]|[ijk]\\d*)$', re.IGNORECASE)
    def visit_AugAssign(self, node: ast.AugAssign):
        if not (isinstance(node.op, ast.Add) and self._in_loop()):
            self.generic_visit(node)
            return
        target_name = ''
        if isinstance(node.target, ast.Name):
            target_name = node.target.id
        if self._NUMERIC_VAR_RE.match(target_name):
            self.generic_visit(node)
            return
        if isinstance(node.value, ast.Constant) and (not isinstance(node.value.value, str)):
            self.generic_visit(node)
            return
        is_str_literal = isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)
        is_fstring = isinstance(node.value, ast.JoinedStr)
        if is_str_literal or is_fstring:
            self._add(node, AllocPattern.STR_CONCAT, ReduceStrategy.BYTEARRAY_BUFFER, cost=2, confidence='high', auto_fix=False)
        elif isinstance(node.value, ast.Name):
            rhs_name = node.value.id
            if self._NUMERIC_VAR_RE.match(rhs_name):
                self.generic_visit(node)
                return
            self._add(node, AllocPattern.STR_CONCAT, ReduceStrategy.BYTEARRAY_BUFFER, cost=2, confidence='low', auto_fix=False)
        self.generic_visit(node)
    def visit_Call(self, node: ast.Call):
        if self._in_loop():
            func = node.func
            if isinstance(func, ast.Name) and func.id in ('int', 'float', 'bool', 'complex'):
                self._add(node, AllocPattern.BOXED_NUMERIC, ReduceStrategy.CDEF_VAR, cost=1, confidence='high', auto_fix=True)
            elif isinstance(func, ast.Name) and func.id == 'dict':
                self._add(node, AllocPattern.DICT_TEMP, ReduceStrategy.CDEF_STRUCT, cost=3, confidence='medium')
            elif isinstance(func, ast.Name) and func.id == 'enumerate' and node.args and isinstance(node.args[0], ast.Call) and isinstance(node.args[0].func, ast.Name) and (node.args[0].func.id == 'range'):
                self._add(node, AllocPattern.RANGE_ENUMERATE, ReduceStrategy.INDEX_LOOP, cost=1, confidence='high', auto_fix=True)
            elif isinstance(func, ast.Name) and func.id == 'zip':
                self._add(node, AllocPattern.ZIP_TEMP, ReduceStrategy.INDEX_LOOP, cost=1, confidence='high', auto_fix=True)
        self.generic_visit(node)
    def visit_Lambda(self, node: ast.Lambda):
        if self._in_loop():
            self._add(node, AllocPattern.LAMBDA_HOTPATH, ReduceStrategy.INLINE_CDEF, cost=2, confidence='medium')
        self.generic_visit(node)
    def visit_Assign(self, node: ast.Assign):
        if self._in_loop():
            if isinstance(node.value, ast.Subscript):
                sl = node.value.slice
                if isinstance(sl, ast.Slice):
                    value_node = node.value.value
                    is_str_method_result = isinstance(value_node, ast.Call) and isinstance(value_node.func, ast.Attribute) and (value_node.func.attr in ('hexdigest', 'digest', 'decode', 'encode', 'strip', 'lstrip', 'rstrip', 'lower', 'upper', 'replace', 'split', 'join', 'format'))
                    is_attr_access = isinstance(value_node, ast.Attribute) and value_node.attr in ('name', 'stem', 'suffix', 'parent')
                    has_step = sl.step is not None
                    if not (is_str_method_result or is_attr_access or has_step):
                        self._add(node, AllocPattern.SLICE_COPY, ReduceStrategy.TYPED_MEMORYVIEW, cost=2, confidence='high', auto_fix=True)
        self.generic_visit(node)
    def visit_Return(self, node: ast.Return):
        if isinstance(node.value, ast.ListComp):
            self._add(node, AllocPattern.LIST_COMP_RETURN, ReduceStrategy.YIELD_STREAM, cost=3, confidence='medium', auto_fix=False)
        self.generic_visit(node)
    def visit_Try(self, node: ast.Try):
        if self._in_loop() and node.handlers:
            for handler in node.handlers:
                if len(node.body) == 1:
                    self._add(node, AllocPattern.EXCEPTION_FLOW, ReduceStrategy.CONDITIONAL_FLOW, cost=3, confidence='medium')
                    break
        self.generic_visit(node)
    def visit_List(self, node: ast.List):
        if self._in_loop():
            for elt in node.elts:
                if isinstance(elt, ast.List):
                    self._add(node, AllocPattern.NESTED_LIST_FLAT, ReduceStrategy.NUMPY_ARRAY, cost=len(node.elts), confidence='medium')
                    break
        self.generic_visit(node)
    def visit_Expr(self, node: ast.Expr):
        self.generic_visit(node)
    def _check_tuple_unpack(self, targets):
        for t in targets:
            if isinstance(t, ast.Tuple) and self._in_loop():
                return True
        return False
    def visit_Assign2(self, node: ast.Assign):
        pass
def scan_file(path: Path) -> ModuleAllocReport:
    try:
        source = path.read_text(encoding='utf-8', errors='ignore')
        return scan_source(source, path)
    except Exception:
        return ModuleAllocReport(path=path)
def scan_source(source: str, path: Path | None=None) -> ModuleAllocReport:
    report = ModuleAllocReport(path=path or Path('<source>'))
    try:
        tree = ast.parse(source)
        lines = source.splitlines()
        scanner = ObjectAllocationScanner(lines)
        scanner.visit(tree)
        report.functions = list(scanner._func_reports.values())
    except SyntaxError:
        pass
    except Exception:
        pass
    return report
def scan_pyx(pyx_source: str, path: Path | None=None) -> ModuleAllocReport:
    cleaned = '\n'.join((line if not line.lstrip().startswith(('cdef ', 'cpdef ', 'ctypedef ')) else 'pass  
    return scan_source(cleaned, path)
_STRATEGY_LABELS = {ReduceStrategy.TYPED_MEMORYVIEW: 'typed memoryview (double[::1])', ReduceStrategy.CDEF_STRUCT: 'cdef struct', ReduceStrategy.CDEF_VAR: 'cdef tipado (elimina boxing)', ReduceStrategy.PREALLOCATE: 'array pré-alocado', ReduceStrategy.INDEX_LOOP: 'loop por índice (elimina zip/enumerate)', ReduceStrategy.BYTEARRAY_BUFFER: 'bytearray buffer + join', ReduceStrategy.INLINE_CDEF: 'cdef inline (elimina lambda)', ReduceStrategy.NUMPY_ARRAY: 'np.ndarray tipado', ReduceStrategy.EXPLICIT_PARAMS: 'parâmetros explícitos (elimina **kwargs)', ReduceStrategy.CONDITIONAL_FLOW: 'if/else (elimina try/except como fluxo)', ReduceStrategy.YIELD_STREAM: 'yield / buffer pré-alocado'}
_PATTERN_LABELS = {AllocPattern.LIST_CONCAT: 'list concat em loop', AllocPattern.TUPLE_UNPACK: 'tuple unpack em loop', AllocPattern.DICT_TEMP: 'dict temporário em loop', AllocPattern.LIST_COMP_RETURN: 'list comprehension retornada', AllocPattern.STR_CONCAT: 'str += em loop', AllocPattern.BOXED_NUMERIC: 'boxing numérico em loop', AllocPattern.RANGE_ENUMERATE: 'enumerate(range()) em loop', AllocPattern.ZIP_TEMP: 'zip() em loop', AllocPattern.SLICE_COPY: 'slice copy em loop', AllocPattern.EXCEPTION_FLOW: 'try/except como controle de fluxo', AllocPattern.KWARGS_DICT: '**kwargs em hot path', AllocPattern.LAMBDA_HOTPATH: 'lambda em loop', AllocPattern.NESTED_LIST_FLAT: 'lista aninhada em loop'}
def render_report(report: ModuleAllocReport, verbose: bool=False) -> None:
    CYAN, GREEN, YELLOW, RED, DIM, RESET = ('\x1b[36m', '\x1b[32m', '\x1b[33m', '\x1b[31m', '\x1b[2m', '\x1b[0m')
    BOLD = '\x1b[1m'
    print(f'\n{CYAN}{BOLD}  ⬡ OBJECT ALLOCATION REPORT — {report.path.name}{RESET}')
    print(f"  {'─' * 55}")
    if not report.hot_functions:
        print(f'  {GREEN}✔ Nenhuma alocação crítica detectada.{RESET}\n')
        return
    print(f'  Score total : {BOLD}{report.total_score}{RESET}')
    print(f'  Funções     : {len(report.functions)} analisadas, {len(report.hot_functions)} com alocações críticas')
    print(f'  Auto-fix    : {len(report.all_auto_fixable)} site(s) transformáveis\n')
    for func in report.hot_functions:
        color = RED if func.total_score >= 15 else YELLOW if func.total_score >= 7 else CYAN
        print(f'  {color}{BOLD}{func.func_name}{RESET}  (linha {func.lineno})  score={func.total_score}  ~{func.estimated_allocs_per_call} allocs/call')
        for site in sorted(func.sites, key=lambda s: s.score, reverse=True):
            in_loop_tag = f' {YELLOW}[LOOP]{RESET}' if site.in_loop else ''
            fix_tag = f' {GREEN}[AUTO]{RESET}' if site.auto_fix else ''
            conf_color = GREEN if site.confidence == 'high' else YELLOW if site.confidence == 'medium' else DIM
            print(f'    {conf_color}●{RESET} L{site.lineno:<4} {_PATTERN_LABELS.get(site.pattern, site.pattern.value):<38}{in_loop_tag}{fix_tag}')
            if verbose:
                print(f'         → {DIM}{_STRATEGY_LABELS.get(site.strategy, site.strategy.value)}{RESET}')
                if site.snippet:
                    print(f'         {DIM}{site.snippet}{RESET}')
        print()
    from collections import Counter
    strategy_counts = Counter((s.strategy for f in report.functions for s in f.sites))
    if strategy_counts:
        print(f'  {CYAN}Estratégias recomendadas:{RESET}')
        for strat, count in strategy_counts.most_common(5):
            print(f'    {count}x  {_STRATEGY_LABELS.get(strat, strat.value)}')
    print()
if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print('Uso: python object_allocation_scanner.py <arquivo.py> [--verbose]')
        sys.exit(1)
    path = Path(sys.argv[1])
    verbose = '--verbose' in sys.argv or '-v' in sys.argv
    report = scan_file(path)
    render_report(report, verbose=verbose)
```

### ⚡ [Poseidon] `doxoade/tools/vulcan/object_reduction.py`
- **Complexity:** 42 | **Status:** stable
- **Functions:** _backup_file, reduce_file, reduce_source, reduce_pyx_file, has_changes, summary, __init__, transform, _line, _set_line, _fix_boxed_numeric, _fix_enumerate_range, _fix_zip, _fix_str_concat, _fix_slice_memoryview, __init__, inject, _build_cdef_block, _insert_after_docstring

```python
from __future__ import annotations
import datetime
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from .object_allocation_scanner import AllocPattern, AllocationSite, ModuleAllocReport, scan_source, scan_pyx
def _backup_file(path: Path) -> Path:
    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = path.with_name(f'{path.stem}.bak_{ts}{path.suffix}')
    shutil.copy2(path, backup_path)
    return backup_path
@dataclass
class TransformResult:
    source_path: Path
    original_source: str
    transformed: str
    changes: list[str] = field(default_factory=list)
    allocs_removed: int = 0
    level: int = 1
    backup_path: Optional[Path] = None
    @property
    def has_changes(self) -> bool:
        return bool(self.changes)
    def summary(self) -> str:
        if not self.changes:
            return 'sem transformações'
        bak = f' | backup → {self.backup_path.name}' if self.backup_path else ''
        return f'{len(self.changes)} transformação(ões), ~{self.allocs_removed} alloc(s) eliminada(s){bak}'
class _TextTransformer:
    def __init__(self, source: str, sites: list[AllocationSite], is_pyx: bool=False):
        self.lines = source.splitlines(keepends=True)
        self.sites = sorted(sites, key=lambda s: s.lineno)
        self.changes: list[str] = []
        self.allocs_removed = 0
        self._is_pyx = is_pyx
    def transform(self) -> str:
        for site in self.sites:
            if not site.auto_fix:
                continue
            try:
                if site.pattern == AllocPattern.BOXED_NUMERIC:
                    if self._is_pyx:
                        self._fix_boxed_numeric(site)
                elif site.pattern == AllocPattern.RANGE_ENUMERATE:
                    self._fix_enumerate_range(site)
                elif site.pattern == AllocPattern.ZIP_TEMP:
                    self._fix_zip(site)
                elif site.pattern == AllocPattern.STR_CONCAT:
                    self._fix_str_concat(site)
                elif site.pattern == AllocPattern.SLICE_COPY:
                    self._fix_slice_memoryview(site)
            except Exception:
                continue
        return ''.join(self.lines)
    def _line(self, lineno: int) -> str:
        if 0 < lineno <= len(self.lines):
            return self.lines[lineno - 1]
        return ''
    def _set_line(self, lineno: int, new: str):
        if 0 < lineno <= len(self.lines):
            self.lines[lineno - 1] = new
    def _fix_boxed_numeric(self, site: AllocationSite):
        line = self._line(site.lineno)
        original = line
        new = re.sub('\\bint\\(([^)]+)\\)', '<int>(\\1)', line)
        new = re.sub('\\bfloat\\(([^)]+)\\)', '<double>(\\1)', new)
        new = re.sub('\\bbool\\(([^)]+)\\)', '<bint>(\\1)', new)
        if new != original:
            self._set_line(site.lineno, new)
            self.changes.append(f'L{site.lineno}: boxing numérico → cast C  ({original.strip()[:50]})')
            self.allocs_removed += site.cost
    def _fix_enumerate_range(self, site: AllocationSite):
        line = self._line(site.lineno)
        original = line
        m = re.match('^(\\s*)for\\s+(\\w+)\\s*,\\s*(\\w+)\\s+in\\s+enumerate\\(range\\(([^)]+)\\)\\)\\s*:', line)
        if m:
            indent, idx_var, val_var, n = m.groups()
            new = f'{indent}for {idx_var} in range({n}):\n'
            self._set_line(site.lineno, new)
            self.changes.append(f'L{site.lineno}: enumerate(range({n})) → range({n})')
            self.allocs_removed += site.cost
            return
        m2 = re.match('^(\\s*)for\\s+(\\w+)\\s*,\\s*(\\w+)\\s+in\\s+enumerate\\(([^)]+)\\)\\s*:', line)
        if m2:
            indent, idx_var, val_var, seq = m2.groups()
            new = f'{indent}__{seq.strip()}_len = len({seq.strip()})\n{indent}for {idx_var} in range(__{seq.strip()}_len):  
            self._set_line(site.lineno, f'{indent}for {idx_var} in range(len({seq.strip()})):  
            self.changes.append(f'L{site.lineno}: enumerate({seq.strip()}) → range+index')
            self.allocs_removed += site.cost
    def _fix_zip(self, site: AllocationSite):
        line = self._line(site.lineno)
        original = line
        m = re.match('^(\\s*)for\\s+(.+?)\\s+in\\s+zip\\(([^,]+),\\s*([^)]+)\\)\\s*:', line)
        if m:
            indent, vars_str, seq_a, seq_b = m.groups()
            vars_list = [v.strip() for v in vars_str.split(',')]
            if len(vars_list) == 2:
                va, vb = vars_list
                sa, sb = (seq_a.strip(), seq_b.strip())
                new = f'{indent}for _zi in range(min(len({sa}), len({sb}))):  
                self._set_line(site.lineno, new)
                self.changes.append(f'L{site.lineno}: zip({sa}, {sb}) → index loop')
                self.allocs_removed += site.cost
    def _fix_str_concat(self, site: AllocationSite):
        line = self._line(site.lineno)
        m = re.match('^(\\s*)(\\w+)\\s*\\+=\\s*(.+)', line.rstrip('\n'))
        if not m:
            return
        indent, var, rhs = m.groups()
        rhs_stripped = rhs.strip()
        is_str_rhs = rhs_stripped.startswith(('"', "'", 'f"', "f'", 'b"', "b'")) or rhs_stripped.startswith('"""') or rhs_stripped.startswith("'''")
        if not is_str_rhs:
            return
        new = f'{indent}_buf_{var}.append({rhs_stripped})  
        self._set_line(site.lineno, new)
        self.changes.append(f'L{site.lineno}: {var} += ... → buffer.append (requer init do buffer)')
        self.allocs_removed += site.cost
    def _fix_slice_memoryview(self, site: AllocationSite):
        line = self._line(site.lineno)
        if '
            new = line.rstrip('\n') + '  
            self._set_line(site.lineno, new)
            self.changes.append(f'L{site.lineno}: slice copy marcado → usar memoryview')
            self.allocs_removed += site.cost
class _CythonDirectiveInjector:
    _INT_NAMES = re.compile('\\b(i|j|k|n|m|idx|count|size|length|pos|offset|step|start|end|total)\\b')
    _FLOAT_NAMES = re.compile('\\b(x|y|z|val|value|result|acc|score|weight|prob|rate|ratio|delta|eps)\\b')
    def __init__(self, pyx_source: str, report: ModuleAllocReport):
        self._source = pyx_source
        self._report = report
    def inject(self) -> tuple[str, list[str]]:
        changes: list[str] = []
        lines = self._source.splitlines()
        result_lines: list[str] = []
        i = 0
        while i < len(lines):
            line = lines[i]
            m = re.match('^((?:cpdef|cdef|def)\\s+\\w[\\w\\s]*\\s+)?def\\s+(\\w+)\\s*\\(', line)
            if not m:
                m = re.match('^(cpdef|cdef)\\s+\\w+\\s+(\\w+)\\s*\\(', line)
            if m:
                func_name = m.group(2) if m.lastindex >= 2 else None
                func_report = next((f for f in self._report.functions if f.func_name == func_name), None)
                result_lines.append(line)
                i += 1
                if func_report and func_report.sites:
                    injected = self._build_cdef_block(func_report, lines, i)
                    if injected:
                        result_lines, i = self._insert_after_docstring(result_lines, lines, i, injected)
                        changes.append(f'{func_name}: injetadas {len(injected)} variável(is) cdef')
                continue
            result_lines.append(line)
            i += 1
        return ('\n'.join(result_lines), changes)
    def _build_cdef_block(self, func_report, all_lines: list[str], body_start: int) -> list[str]:
        body_src = '\n'.join(all_lines[body_start:body_start + 80])
        cdef_vars: list[str] = []
        seen: set[str] = set()
        for m in re.finditer('\\bfor\\s+(\\w+)\\s+in\\s+range\\(', body_src):
            var = m.group(1)
            if var not in seen:
                cdef_vars.append(f'        cdef Py_ssize_t {var}')
                seen.add(var)
        for m in re.finditer('\\b(\\w+)\\s*[+\\-\\*\\/]?=\\s*[\\d\\.\\(\\-]', body_src):
            var = m.group(1)
            if var in seen or var.startswith('_'):
                continue
            if self._INT_NAMES.match(var):
                cdef_vars.append(f'        cdef long {var} = 0')
                seen.add(var)
            elif self._FLOAT_NAMES.match(var):
                cdef_vars.append(f'        cdef double {var} = 0.0')
                seen.add(var)
        for site in func_report.sites:
            if site.pattern != AllocPattern.BOXED_NUMERIC:
                continue
            m = re.search('\\b(int|float|double)\\((\\w+)\\)', site.snippet)
            if m:
                typ, var = m.groups()
                if var not in seen:
                    ctype = {'int': 'long', 'float': 'double', 'double': 'double'}.get(typ, 'double')
                    cdef_vars.append(f'        cdef {ctype} {var}')
                    seen.add(var)
        return cdef_vars
    def _insert_after_docstring(self, result_lines: list[str], all_lines: list[str], i: int, cdef_block: list[str]) -> tuple[list[str], int]:
        if i < len(all_lines):
            stripped = all_lines[i].strip()
            if stripped.startswith(('"""', "'''")):
                delim = stripped[:3]
                result_lines.append(all_lines[i])
                i += 1
                if not stripped[3:].rstrip().endswith(delim) or len(stripped) <= 6:
                    while i < len(all_lines):
                        result_lines.append(all_lines[i])
                        if delim in all_lines[i] and i > 0:
                            i += 1
                            break
                        i += 1
        result_lines.extend((line + '\n' for line in cdef_block))
        return (result_lines, i)
def reduce_file(path: Path, level: int=2, dry_run: bool=False) -> TransformResult:
    source = path.read_text(encoding='utf-8', errors='ignore')
    is_pyx = path.suffix == '.pyx'
    report = scan_pyx(source, path) if is_pyx else scan_source(source, path)
    all_sites = [s for f in report.functions for s in f.sites]
    transformer = _TextTransformer(source, all_sites, is_pyx=is_pyx)
    transformed = transformer.transform()
    changes = transformer.changes[:]
    allocs = transformer.allocs_removed
    if level >= 2 and is_pyx:
        injector = _CythonDirectiveInjector(transformed, report)
        transformed, cdef_changes = injector.inject()
        changes.extend(cdef_changes)
        allocs += len(cdef_changes) * 2
    result = TransformResult(source_path=path, original_source=source, transformed=transformed, changes=changes, allocs_removed=allocs, level=level)
    if not dry_run and result.has_changes:
        result.backup_path = _backup_file(path)
        path.write_text(transformed, encoding='utf-8')
    return result
def reduce_source(source: str, path: Path | None=None, level: int=2, is_pyx: bool=False) -> TransformResult:
    path = path or Path('<source>')
    report = scan_pyx(source, path) if is_pyx else scan_source(source, path)
    all_sites = [s for f in report.functions for s in f.sites]
    transformer = _TextTransformer(source, all_sites, is_pyx=is_pyx)
    transformed = transformer.transform()
    changes = transformer.changes[:]
    allocs = transformer.allocs_removed
    if level >= 2 and is_pyx:
        injector = _CythonDirectiveInjector(transformed, report)
        transformed, cdef_changes = injector.inject()
        changes.extend(cdef_changes)
        allocs += len(cdef_changes) * 2
    return TransformResult(source_path=path, original_source=source, transformed=transformed, changes=changes, allocs_removed=allocs, level=level)
def reduce_pyx_file(pyx_path: Path, level: int=2) -> tuple[Path, TransformResult]:
    result = reduce_file(pyx_path, level=level)
    return (pyx_path, result)
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/opt_benchmark.py`
- **Complexity:** 58 | **Status:** stable
- **Functions:** _timed_load, _callable_pairs, _bench_callable, bench_file, _collect_targets, run_opt_bench, _ns, _bar, _speedup_label, _render_file_entry, _render_summary, render_results, _write_csv, compact_lines_safely, callable_count, avg_speedup, max_speedup, _run, _pair, __init__, _short_name_generator, visit_Import, visit_ImportFrom, visit_FunctionDef, visit_Name, get_indent, __init__, visit_Call, visit_Global, visit_Nonlocal, visit_Name, visit_Import, visit_ImportFrom, visit_FunctionDef, visit_ClassDef

```python
from __future__ import annotations
import gc
import importlib.util
import sys
import time
import ast
import string
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
@dataclass
class FuncResult:
    name: str
    pure_ns: float
    opt_ns: float
    speedup: float
    gain_pct: float
    calls: int
    error: Optional[str] = None
@dataclass
class FileResult:
    path: Path
    opt_path: Optional[Path]
    pure_load_ns: float
    opt_load_ns: float
    load_speedup: float
    pure_size_b: int
    opt_size_b: int
    size_saved_b: int
    funcs: list[FuncResult] = field(default_factory=list)
    error: Optional[str] = None
    @property
    def callable_count(self) -> int:
        return len(self.funcs)
    @property
    def avg_speedup(self) -> float:
        valid = [f.speedup for f in self.funcs if f.error is None and f.speedup > 0]
        return sum(valid) / len(valid) if valid else 1.0
    @property
    def max_speedup(self) -> float:
        valid = [f.speedup for f in self.funcs if f.error is None and f.speedup > 0]
        return min(valid) if valid else 1.0
def _timed_load(py_path: Path, mod_name: str) -> tuple[object, float]:
    spec = importlib.util.spec_from_file_location(mod_name, str(py_path))
    if not spec or not spec.loader:
        raise ImportError(f'Não foi possível criar spec para {py_path}')
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    gc.collect()
    gc.disable()
    try:
        t0 = time.perf_counter_ns()
        spec.loader.exec_module(mod)
        elapsed = time.perf_counter_ns() - t0
    finally:
        gc.enable()
        sys.modules.pop(mod_name, None)
    return (mod, elapsed)
def _callable_pairs(pure_mod, opt_mod) -> list[tuple[str, object, object]]:
    pairs = []
    for attr in dir(pure_mod):
        if attr.startswith('_'):
            continue
        p = getattr(pure_mod, attr, None)
        o = getattr(opt_mod, attr, None)
        if callable(p) and callable(o) and (p is not o):
            pairs.append((attr, p, o))
    return pairs
_PROBE_ARGS: dict[int, tuple] = {0: (), 1: (None,), 2: (None, None), 3: (None, None, None)}
def _bench_callable(name: str, pure_fn, opt_fn, rounds: int, calls: int) -> FuncResult:
    import inspect
    try:
        sig = inspect.signature(pure_fn)
        nreq = sum((1 for p in sig.parameters.values() if p.default is inspect.Parameter.empty and p.kind not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)))
    except (ValueError, TypeError):
        nreq = 0
    args = _PROBE_ARGS.get(nreq, tuple((None for _ in range(nreq))))
    def _run(fn) -> float:
        best = float('inf')
        for _ in range(rounds):
            gc.disable()
            t0 = time.perf_counter_ns()
            for _ in range(calls):
                try:
                    fn(*args)
                except Exception:
                    pass
            elapsed = time.perf_counter_ns() - t0
            gc.enable()
            best = min(best, elapsed)
        return best / calls
    try:
        pure_ns = _run(pure_fn)
        opt_ns = _run(opt_fn)
        speedup = opt_ns / pure_ns if pure_ns > 0 else 1.0
        return FuncResult(name=name, pure_ns=pure_ns, opt_ns=opt_ns, speedup=speedup, gain_pct=(1.0 - speedup) * 100.0, calls=calls * rounds)
    except Exception as exc:
        return FuncResult(name=name, pure_ns=0, opt_ns=0, speedup=1.0, gain_pct=0.0, calls=0, error=str(exc))
def bench_file(py_path: Path, opt_path: Optional[Path], project_root: Path, *, rounds: int=3, calls: int=100) -> FileResult:
    pure_size = py_path.stat().st_size if py_path.exists() else 0
    opt_size = opt_path.stat().st_size if opt_path and opt_path.exists() else 0
    if not opt_path or not opt_path.exists():
        return FileResult(path=py_path, opt_path=None, pure_load_ns=0, opt_load_ns=0, load_speedup=1.0, pure_size_b=pure_size, opt_size_b=0, size_saved_b=0, error="opt_py não encontrado — execute 'doxoade vulcan opt' antes")
    try:
        rel = py_path.relative_to(project_root)
        parent_parts = list(rel.parent.parts)
        pkg_name = '.'.join(parent_parts)
    except ValueError:
        pkg_name = ''
    stem = py_path.stem
    if pkg_name:
        pure_mod_name = f'{pkg_name}._bench_pure_{stem}'
        opt_mod_name = f'{pkg_name}._bench_opt_{stem}'
    else:
        pure_mod_name = f'_bench_pure_{stem}'
        opt_mod_name = f'_bench_opt_{stem}'
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    try:
        pure_mod, pure_load = _timed_load(py_path, pure_mod_name)
        opt_mod, opt_load = _timed_load(opt_path, opt_mod_name)
    except Exception as exc:
        return FileResult(path=py_path, opt_path=opt_path, pure_load_ns=0, opt_load_ns=0, load_speedup=1.0, pure_size_b=pure_size, opt_size_b=opt_size, size_saved_b=pure_size - opt_size, error=f'Erro de carregamento: {exc}')
    load_speedup = opt_load / pure_load if pure_load > 0 else 1.0
    pairs = _callable_pairs(pure_mod, opt_mod)
    func_results = [_bench_callable(name, p, o, rounds, calls) for name, p, o in pairs]
    return FileResult(path=py_path, opt_path=opt_path, pure_load_ns=pure_load, opt_load_ns=opt_load, load_speedup=load_speedup, pure_size_b=pure_size, opt_size_b=opt_size, size_saved_b=pure_size - opt_size, funcs=func_results)
def _collect_targets(target: Path, project_root: Path) -> list[tuple[Path, Optional[Path]]]:
    from doxoade.tools.vulcan.opt_cache import find_opt_py, find_project_root_for
    def _pair(p: Path):
        root = find_project_root_for(p) or project_root
        return (p, find_opt_py(root, p))
    if target.is_file() and target.suffix == '.py':
        return [_pair(target)]
    if target.is_dir():
        return [_pair(p) for p in sorted(target.rglob('*.py')) if not p.name.startswith('_')]
    return []
def run_opt_bench(target: Path | str, project_root: Path | str, *, rounds: int=3, calls: int=100) -> list[FileResult]:
    target = Path(target).resolve()
    project_root = Path(project_root).resolve()
    pairs = _collect_targets(target, project_root)
    return [bench_file(py, opt, project_root=project_root, rounds=rounds, calls=calls) for py, opt in pairs]
def _ns(ns: float) -> str:
    if ns < 1000:
        return f'{ns:.0f} ns'
    if ns < 1000000:
        return f'{ns / 1000:.1f} µs'
    return f'{ns / 1000000:.2f} ms'
def _bar(ratio: float, width: int=20) -> str:
    gain = 1.0 - ratio
    fill = min(width, max(0, int(abs(gain) * width)))
    if gain > 0:
        return f"\x1b[32m{'█' * fill}\x1b[90m{'░' * (width - fill)}\x1b[0m"
    return f"\x1b[31m{'█' * fill}\x1b[90m{'░' * (width - fill)}\x1b[0m"
def _speedup_label(speedup: float) -> str:
    gain = (1.0 - speedup) * 100
    if gain > 0:
        return f'\x1b[32m▲ {gain:.1f}% mais rápido\x1b[0m'
    if gain < -0.5:
        return f'\x1b[31m▼ {abs(gain):.1f}% mais lento\x1b[0m'
    return '\x1b[90m≈ sem diferença significativa\x1b[0m'
def _render_file_entry(r: 'FileResult', *, verbose: bool, show_funcs: bool) -> list[float]:
    name = r.path.name
    print(f'\n  \x1b[1m{name}\x1b[0m')
    if r.error:
        print(f'    \x1b[31m✘ {r.error}\x1b[0m')
        return []
    pct_saved = r.size_saved_b / r.pure_size_b * 100 if r.pure_size_b else 0
    print(f'    Tamanho   : {r.pure_size_b:>6} B  →  {r.opt_size_b:>6} B   \x1b[32m(-{r.size_saved_b} B, -{pct_saved:.1f}%)\x1b[0m')
    print(f'    Carga     : {_ns(r.pure_load_ns):>10}  →  {_ns(r.opt_load_ns):>10}   {_bar(r.load_speedup)}  {_speedup_label(r.load_speedup)}')
    valid_funcs = [f for f in r.funcs if f.error is None]
    if not valid_funcs:
        print('    Callables : nenhum callable testável encontrado')
        return []
    print(f'    Callables : {r.callable_count:>3} medidos   ganho médio: {_speedup_label(r.avg_speedup)}')
    if show_funcs and verbose:
        for fn in sorted(valid_funcs, key=lambda x: x.speedup):
            print(f'      {fn.name:<30} puro={_ns(fn.pure_ns):>10}  opt={_ns(fn.opt_ns):>10}  {_bar(fn.speedup)}  {_speedup_label(fn.speedup)}')
    return [f.speedup for f in valid_funcs]
def _render_summary(results: list['FileResult'], all_speedups: list[float], total_pure: int, total_opt: int, total_saved: int, sep: str, head: str, rst: str) -> None:
    print(f'\n{sep}')
    print(f'{head}  RESUMO{rst}')
    if total_pure:
        pct = total_saved / total_pure * 100 if total_pure else 0
        print(f'  Código     : {total_pure:>7} B  →  {total_opt:>7} B   \x1b[32m(-{total_saved} B, -{pct:.1f}%)\x1b[0m')
    if all_speedups:
        global_avg = sum(all_speedups) / len(all_speedups)
        global_best = min(all_speedups)
        print(f'  Speedup    : médio {_speedup_label(global_avg)}   melhor {_speedup_label(global_best)}')
    files_ok = sum((1 for r in results if not r.error))
    files_err = len(results) - files_ok
    print(f'  Arquivos   : {files_ok} ok  {files_err} erro(s)')
    if files_err:
        print(f"\n  \x1b[33m⚠  {files_err} arquivo(s) sem opt_py — execute 'doxoade vulcan opt <alvo>' para gerar.\x1b[0m")
    print(sep)
def render_results(results: list[FileResult], *, verbose: bool=False, show_funcs: bool=True, csv_out: Optional[Path]=None) -> None:
    SEP = '\x1b[36m' + '─' * 62 + '\x1b[0m'
    HEAD = '\x1b[1;36m'
    RST = '\x1b[0m'
    print(f'\n{HEAD}  ⬡ VULCAN OPT-BENCH — Python Puro vs Otimizado{RST}')
    print(SEP)
    all_speedups = []
    total_pure = total_opt = total_saved = 0
    for r in results:
        speedups = _render_file_entry(r, verbose=verbose, show_funcs=show_funcs)
        all_speedups.extend(speedups)
        if not r.error:
            total_pure += r.pure_size_b
            total_opt += r.opt_size_b
            total_saved += r.size_saved_b
    _render_summary(results, all_speedups, total_pure, total_opt, total_saved, SEP, HEAD, RST)
    if csv_out:
        _write_csv(results, csv_out)
        print(f'  CSV salvo em: {csv_out}')
def _write_csv(results: list[FileResult], path: Path) -> None:
    import csv
    rows = []
    for r in results:
        if r.error:
            rows.append({'file': r.path.name, 'func': '', 'pure_ns': '', 'opt_ns': '', 'speedup': '', 'gain_pct': '', 'error': r.error})
            continue
        for f in r.funcs:
            rows.append({'file': r.path.name, 'func': f.name, 'pure_ns': f'{f.pure_ns:.2f}', 'opt_ns': f'{f.opt_ns:.2f}', 'speedup': f'{f.speedup:.4f}', 'gain_pct': f'{f.gain_pct:.2f}', 'error': f.error or ''})
    with path.open('w', newline='', encoding='utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else [])
        writer.writeheader()
        writer.writerows(rows)
class SafeLocalNameMinifier(ast.NodeTransformer):
    def __init__(self):
        super().__init__()
        self._name_generator = self._short_name_generator()
        self.scope_maps = []
    def _short_name_generator(self):
        chars = string.ascii_lowercase
        yield from (f'_{c}' for c in chars)
        import itertools
        for length in itertools.count(2):
            for p in itertools.product(chars, repeat=length):
                yield f"_{''.join(p)}"
    class _VarCollector(ast.NodeVisitor):
        def __init__(self, excluded_names):
            self.local_vars = set()
            self.excluded = set(excluded_names)
            self.is_unsafe = False
            self.globals_nonlocals = set()
        def visit_Call(self, node):
            if isinstance(node.func, ast.Name) and node.func.id in {'locals', 'vars', 'eval', 'exec'}:
                self.is_unsafe = True
            self.generic_visit(node)
        def visit_Global(self, node):
            self.globals_nonlocals.update(node.names)
        def visit_Nonlocal(self, node):
            self.globals_nonlocals.update(node.names)
        def visit_Name(self, node):
            if isinstance(node.ctx, ast.Store) and node.id not in self.excluded:
                self.local_vars.add(node.id)
        def visit_Import(self, node):
            for alias in node.names:
                if alias.name != '*':
                    name = alias.asname or alias.name
                    if name not in self.excluded:
                        self.local_vars.add(name)
        def visit_ImportFrom(self, node):
            for alias in node.names:
                if alias.name != '*':
                    name = alias.asname or alias.name
                    if name not in self.excluded:
                        self.local_vars.add(name)
        def visit_FunctionDef(self, node):
            pass
        def visit_ClassDef(self, node):
            pass
    def visit_Import(self, node):
        if self.scope_maps:
            current_map = self.scope_maps[-1]
            for alias in node.names:
                orig_name = alias.asname or alias.name
                if orig_name in current_map and '.' not in alias.name:
                    alias.asname = current_map[orig_name]
        return node
    def visit_ImportFrom(self, node):
        if self.scope_maps:
            current_map = self.scope_maps[-1]
            for alias in node.names:
                orig_name = alias.asname or alias.name
                if orig_name in current_map:
                    alias.asname = current_map[orig_name]
        return node
    def visit_FunctionDef(self, node):
        excluded = set()
        args = node.args
        for arg in args.args + getattr(args, 'kwonlyargs', []) + getattr(args, 'posonlyargs', []):
            excluded.add(arg.arg)
        if args.vararg:
            excluded.add(args.vararg.arg)
        if args.kwarg:
            excluded.add(args.kwarg.arg)
        collector = self._VarCollector(excluded)
        for stmt in node.body:
            collector.visit(stmt)
        rename_map = {}
        if not collector.is_unsafe:
            safe_targets = collector.local_vars - collector.globals_nonlocals
            for var in sorted(safe_targets):
                rename_map[var] = next(self._name_generator)
        self.scope_maps.append(rename_map)
        node.body = [self.visit(stmt) for stmt in node.body]
        self.scope_maps.pop()
        return node
    def visit_Name(self, node):
        if self.scope_maps:
            current_map = self.scope_maps[-1]
            if node.id in current_map:
                node.id = current_map[node.id]
        return node
def compact_lines_safely(code: str) -> str:
    lines = code.split('\n')
    if not lines:
        return ''
    out_lines = []
    current_line = lines[0]
    def get_indent(s):
        return len(s) - len(s.lstrip())
    compound_keywords = ('if ', 'for ', 'while ', 'def ', 'class ', 'try:', 'with ', 'elif ', 'else:', 'except', 'finally:', '@', 'async ', 'match ', 'case ')
    in_multiline = False
    for i in range(1, len(lines)):
        nxt = lines[i]
        if not nxt.strip():
            continue
        if nxt.count('"""') % 2 != 0 or nxt.count("'''") % 2 != 0:
            in_multiline = not in_multiline
        curr_indent = get_indent(current_line)
        nxt_indent = get_indent(nxt)
        is_compound_curr = current_line.lstrip().startswith(compound_keywords)
        is_compound_nxt = nxt.lstrip().startswith(compound_keywords)
        ends_with_colon = current_line.rstrip().endswith(':')
        if curr_indent == nxt_indent and curr_indent > 0 and (not in_multiline) and (not ends_with_colon) and (not is_compound_curr) and (not is_compound_nxt):
            current_line = current_line + '; ' + nxt.lstrip()
        else:
            out_lines.append(current_line)
            current_line = nxt
    out_lines.append(current_line)
    return '\n'.join(out_lines)
```

### ⚡ [Hades] `doxoade/tools/vulcan/opt_cache.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** opt_dir, opt_module_name, is_opt_stale, find_opt_py, find_project_root_for, generate_opt_py, generate_opt_py_batch

```python
from __future__ import annotations
import hashlib
import shutil
import tempfile
from pathlib import Path
from typing import Optional
_OPT_SUBDIR = 'opt_py'
def opt_dir(project_root: Path) -> Path:
    d = Path(project_root) / '.doxoade' / 'vulcan' / _OPT_SUBDIR
    d.mkdir(parents=True, exist_ok=True)
    return d
def opt_module_name(source_path: Path) -> str:
    abs_hash = hashlib.sha256(str(source_path.resolve()).encode()).hexdigest()[:6]
    return f'opt_{source_path.stem}_{abs_hash}'
def is_opt_stale(opt_path: Path, source_path: Path) -> bool:
    try:
        return source_path.stat().st_mtime > opt_path.stat().st_mtime
    except OSError:
        return True
def find_opt_py(project_root: Path, source_path: Path) -> Optional[Path]:
    d = Path(project_root) / '.doxoade' / 'vulcan' / _OPT_SUBDIR
    if not d.exists():
        return None
    candidate = d / f'{opt_module_name(source_path)}.py'
    if not candidate.exists():
        return None
    if is_opt_stale(candidate, source_path):
        return None
    return candidate
def find_project_root_for(source_path: Path) -> Optional[Path]:
    cur = Path(source_path).resolve().parent
    while True:
        if (cur / '.doxoade' / 'vulcan').exists():
            return cur
        parent = cur.parent
        if parent == cur:
            return None
        cur = parent
def generate_opt_py(project_root: Path, source_path: Path) -> Optional[Path]:
    try:
        from doxoade.tools.vulcan.lib_optimizer import LibOptimizer
        src = Path(source_path).resolve()
        if not src.exists():
            return None
        d = opt_dir(Path(project_root))
        name = f'{opt_module_name(src)}.py'
        dest = d / name
        if dest.exists() and (not is_opt_stale(dest, src)):
            return dest
        with tempfile.TemporaryDirectory(prefix='vulcan_opt_') as tmp:
            tmp_file = Path(tmp) / src.name
            shutil.copy2(str(src), str(tmp_file))
            optimizer = LibOptimizer()
            optimizer.optimize_file(tmp_file)
            shutil.copy(str(tmp_file), str(dest))
        return dest
    except Exception:
        return None
def generate_opt_py_batch(project_root: Path, source_paths: list[Path]) -> dict[str, Optional[Path]]:
    results: dict[str, Optional[Path]] = {}
    for src in source_paths:
        results[str(src)] = generate_opt_py(project_root, src)
    return results
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/optimizer_pyx.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** optimize_pyx_file

```python
from pathlib import Path
def optimize_pyx_file(pyx_path: Path) -> Path:
    try:
        text = pyx_path.read_text(encoding='utf-8')
        lines = []
        last_blank = False
        for line in text.splitlines():
            if not line.strip():
                if last_blank:
                    continue
                last_blank = True
            else:
                last_blank = False
            lines.append(line.rstrip())
        optimized = '\n'.join(lines) + '\n'
        pyx_path.write_text(optimized, encoding='utf-8')
        return pyx_path
    except Exception:
        return pyx_path
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/performance_watcher.py`
- **Complexity:** 33 | **Status:** stable
- **Functions:** gained, regressed, ok, regressions, errors, render_cli, __init__, evaluate, evaluate_all_compiled, _measure, _time_func, _make_args, _load_py_functions, _import_compiled, _find_source_for, _update_registry

```python
from __future__ import annotations
import importlib
import importlib.util
import inspect
import sys
import timeit
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
from .regression_registry import RegressionRegistry, STATUS_AGGRESSIVE, MIN_SPEEDUP_DEFAULT
from doxoade.commands.git_systems.save import save
DEFAULT_RUNS = 500
DEFAULT_WARMUP = 10
MIN_RUNTIME_US = 0.5
@dataclass
class FuncMeasurement:
    name: str
    speedup: Optional[float]
    py_time_us: Optional[float]
    cy_time_us: Optional[float]
    status: str
    note: str = ''
    @property
    def gained(self) -> bool:
        return self.speedup is not None and self.speedup >= MIN_SPEEDUP_DEFAULT
    @property
    def regressed(self) -> bool:
        return self.speedup is not None and self.speedup < MIN_SPEEDUP_DEFAULT
@dataclass
class WatchResult:
    file_path: str
    module_name: str
    functions: List[FuncMeasurement] = field(default_factory=list)
    registry_summary: Dict[str, int] = field(default_factory=dict)
    @property
    def ok(self) -> List[FuncMeasurement]:
        return [f for f in self.functions if f.gained]
    @property
    def regressions(self) -> List[FuncMeasurement]:
        return [f for f in self.functions if f.regressed]
    @property
    def errors(self) -> List[FuncMeasurement]:
        return [f for f in self.functions if f.status == 'ERROR']
    def render_cli(self) -> None:
        G = '\x1b[32m'
        R = '\x1b[31m'
        Y = '\x1b[33m'
        C = '\x1b[36m'
        DIM = '\x1b[2m'
        B = '\x1b[1m'
        RST = '\x1b[0m'
        src = Path(self.file_path).name
        print(f'\n  {B}{C}⬡ VULCAN WATCHER — {src}{RST}')
        print(f'  Módulo  : {self.module_name}')
        print(f'  Funções : {len(self.functions)}  {G}OK: {len(self.ok)}{RST}  {R}Regressões: {len(self.regressions)}{RST}  {Y}Erros: {len(self.errors)}{RST}')
        if not self.functions:
            print(f'  {DIM}Nenhuma função avaliada.{RST}\n')
            return
        print(f"\n  {'FUNÇÃO':<38} {'PY (μs)':>10} {'CY (μs)':>10} {'SPEEDUP':>9}  STATUS")
        print(f"  {'─' * 38} {'─' * 10} {'─' * 10} {'─' * 9}  {'─' * 20}")
        for m in sorted(self.functions, key=lambda x: x.speedup or 0):
            if m.speedup is None:
                color = DIM
                spd_s = '   n/a'
                py_s = '   n/a'
                cy_s = '   n/a'
            else:
                color = G if m.gained else R
                spd_s = f'{m.speedup:>6.2f}x'
                py_s = f'{m.py_time_us:>9.2f}' if m.py_time_us else '   n/a'
                cy_s = f'{m.cy_time_us:>9.2f}' if m.cy_time_us else '   n/a'
            print(f'  {m.name:<38} {DIM}{py_s}{RST} {DIM}{cy_s}{RST} {color}{spd_s}{RST}  {color}{m.status:<20}{RST}' + (f'  {DIM}{m.note}{RST}' if m.note else ''))
        if self.registry_summary:
            rs = self.registry_summary
            print(f"\n  {B}Registry atualizado:{RST}  {R}Excluídas: {rs.get('excluded', 0)}{RST}  {Y}Retry-Agressivo: {rs.get('retry_aggressive', 0)}{RST}  {G}Promovidas: {rs.get('promoted', 0)}{RST}")
        print()
class PerformanceWatcher:
    def __init__(self, project_root: 'str | Path', *, runs: int=DEFAULT_RUNS, min_speedup: float=MIN_SPEEDUP_DEFAULT, foundry: 'str | Path | None'=None, bin_dir: 'str | Path | None'=None):
        self.project_root = Path(project_root).resolve()
        self.runs = runs
        self.min_speedup = min_speedup
        self.foundry = Path(foundry) if foundry else self.project_root / '.doxoade' / 'vulcan' / 'foundry'
        self.bin_dir = Path(bin_dir) if bin_dir else self.project_root / '.doxoade' / 'vulcan' / 'bin'
        self.registry = RegressionRegistry(project_root)
    def evaluate(self, py_file: 'str | Path', module_name: str, *, update_registry: bool=True) -> WatchResult:
        py_file = Path(py_file).resolve()
        result = WatchResult(file_path=str(py_file), module_name=module_name)
        py_funcs = self._load_py_functions(py_file)
        if not py_funcs:
            return result
        cy_mod = self._import_compiled(module_name)
        if cy_mod is None:
            for name in py_funcs:
                result.functions.append(FuncMeasurement(name=name, speedup=None, py_time_us=None, cy_time_us=None, status='ERROR', note='módulo compilado não encontrado'))
            return result
        for func_name, py_func in py_funcs.items():
            cy_name = f'{func_name}_vulcan_optimized'
            cy_func = getattr(cy_mod, cy_name, None)
            if cy_func is None:
                result.functions.append(FuncMeasurement(name=func_name, speedup=None, py_time_us=None, cy_time_us=None, status='UNMEASURABLE', note=f'{cy_name} não encontrado no .so'))
                continue
            measurement = self._measure(func_name, py_func, cy_func)
            result.functions.append(measurement)
        if update_registry:
            summary = self._update_registry(py_file, result)
            result.registry_summary = summary
        return result
    def evaluate_all_compiled(self, *, update_registry: bool=True) -> List[WatchResult]:
        results = []
        if not self.foundry.exists():
            return results
        for so_file in self.foundry.glob('*.so'):
            module_name = so_file.stem
            py_file = self._find_source_for(module_name)
            if py_file is None:
                continue
            results.append(self.evaluate(py_file, module_name, update_registry=update_registry))
        return results
    def _measure(self, func_name: str, py_func: Callable, cy_func: Callable) -> FuncMeasurement:
        args, kwargs = self._make_args(py_func)
        py_us = self._time_func(py_func, args, kwargs)
        cy_us = self._time_func(cy_func, args, kwargs)
        if py_us is None or cy_us is None:
            return FuncMeasurement(name=func_name, speedup=None, py_time_us=py_us, cy_time_us=cy_us, status='ERROR', note='exceção durante medição')
        if py_us < MIN_RUNTIME_US:
            return FuncMeasurement(name=func_name, speedup=None, py_time_us=py_us, cy_time_us=cy_us, status='UNMEASURABLE', note=f'função muito rápida para medir ({py_us:.3f}μs)')
        speedup = py_us / cy_us if cy_us > 0 else float('inf')
        status = 'OK' if speedup >= self.min_speedup else 'REGRESSION'
        return FuncMeasurement(name=func_name, speedup=speedup, py_time_us=py_us, cy_time_us=cy_us, status=status)
    def _time_func(self, func: Callable, args: tuple, kwargs: dict) -> Optional[float]:
        try:
            for _ in range(DEFAULT_WARMUP):
                func(*args, **kwargs)
            t = timeit.timeit(lambda: func(*args, **kwargs), number=self.runs)
            return t / self.runs * 1000000
        except Exception:
            return None
    @staticmethod
    def _make_args(func: Callable) -> Tuple[tuple, dict]:
        try:
            sig = inspect.signature(func)
        except (ValueError, TypeError):
            return ((), {})
        args = []
        kwargs = {}
        _defaults: Dict[type, Any] = {int: 1, float: 1.0, str: 'a', list: [], dict: {}, bool: True, bytes: b'a', tuple: ()}
        for name, param in sig.parameters.items():
            if name in ('self', 'cls'):
                continue
            ann = param.annotation
            val = _defaults.get(ann, 1)
            if param.default is inspect.Parameter.empty:
                if param.kind in (inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.POSITIONAL_ONLY):
                    args.append(val)
                elif param.kind == inspect.Parameter.KEYWORD_ONLY:
                    kwargs[name] = val
        return (tuple(args), kwargs)
    @staticmethod
    def _load_py_functions(py_file: Path) -> Dict[str, Callable]:
        spec = importlib.util.spec_from_file_location('_vulcan_py_orig', py_file)
        if spec is None or spec.loader is None:
            return {}
        try:
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            resolved = str(py_file.resolve())
            return {name: obj for name, obj in vars(mod).items() if inspect.isfunction(obj) and (not name.startswith('_')) and hasattr(obj, '__code__') and (Path(obj.__code__.co_filename).resolve() == Path(resolved))}
        except Exception:
            return {}
    def _import_compiled(self, module_name: str) -> Optional[Any]:
        search_dirs = []
        for d in (self.bin_dir, self.foundry):
            s = str(d)
            if s not in search_dirs:
                search_dirs.append(s)
        inserted = []
        for d in search_dirs:
            if d not in sys.path:
                sys.path.insert(0, d)
                inserted.append(d)
        try:
            if module_name in sys.modules:
                del sys.modules[module_name]
            return importlib.import_module(module_name)
        except Exception:
            return None
        finally:
            for d in inserted:
                try:
                    sys.path.remove(d)
                except ValueError:
                    pass
    def _find_source_for(self, module_name: str) -> Optional[Path]:
        parts = module_name.split('_')
        if len(parts) < 3 or parts[0] != 'v':
            return None
        stem_parts = parts[1:-1]
        stem = '_'.join(stem_parts)
        for py_file in self.project_root.rglob(f'{stem}.py'):
            return py_file
        return None
    def _update_registry(self, py_file: Path, result: WatchResult) -> dict:
        summary = {'excluded': 0, 'retry_aggressive': 0, 'promoted': 0, 'ok': 0}
        for m in result.functions:
            if m.status == 'OK' and m.speedup is not None and (m.speedup >= self.min_speedup):
                promoted = self.registry.record_success(str(py_file), m.name)
                summary['promoted' if promoted else 'ok'] += 1
            elif m.status == 'REGRESSION' and m.speedup is not None:
                new_status = self.registry.record_regression(str(py_file), m.name, m.speedup)
                summary['retry_aggressive' if new_status == STATUS_AGGRESSIVE else 'excluded'] += 1
        self.registry.save()
        return summary
```

### ⚡ [Zeus] `doxoade/tools/vulcan/pitstop.py`
- **Complexity:** 81 | **Status:** stable
- **Functions:** _forge_to_pyx, _batch_setup_content, _tail, _extract_real_error, _compile_single, _parallel_compile, compile_batch, _parse_batch_errors, __init__, _load, save, _content_hash, is_stale, mark_compiled, invalidate, stats, __init__, _load_cache, save_cache, get_content_hash, run_ignition, _forge_task, process_parallel, run_warp_drive, _prepare_build_env, _resolve_python, run, run_streaming, _filter_stale, _phase_forge, _phase_batch_compile, _resolve_workers, warmup_info, _compile_consumer
- **⚠️ Technical Debt:** 0 tags, 4 ProDeNov violations

```python
from __future__ import annotations
import traceback
import click
import sys
import time
import os
import hashlib
import json
import concurrent.futures
from doxoade.tools.doxcolors import Fore, Style
from concurrent.futures import ThreadPoolExecutor as TPE, as_completed
from pathlib import Path
from queue import Empty, Queue
from typing import Callable
from .artifact_manager import ensure_dirs
from .environment import VulcanEnvironment as VulEnv
_BATCH_SIZE: int = int(os.environ.get('DOXOADE_PITSTOP_BATCH', '8'))
_BATCH_TIMEOUT: int = 300
_QUEUE_SENTINEL = object()
class WarmupCache:
    def __init__(self, cache_path: Path) -> None:
        import threading
        self._path = cache_path
        self._data: dict[str, dict] = self._load()
        self._lock = threading.Lock()
    def _load(self) -> dict:
        try:
            if self._path.exists():
                return json.loads(self._path.read_text(encoding='utf-8'))
        except Exception as e:
            print(f'\x1b[31m ■ Erro: {e}')
            traceback.print_tb(e.__traceback__)
        return {}
    def save(self) -> None:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            with self._lock:
                self._path.write_text(json.dumps(self._data, indent=2), encoding='utf-8')
        except Exception as e:
            print(f'\x1b[31m ■ Erro: {e}')
            traceback.print_tb(e.__traceback__)
    def _content_hash(self, path: Path) -> str | None:
        try:
            with open(path, 'rb', buffering=1024 * 1024) as f:
                return hashlib.sha256(f.read()).hexdigest()[:20]
        except OSError:
            return None
    def is_stale(self, py_path: str, bin_dir: Path) -> bool:
        abs_path = Path(py_path).resolve()
        content_hash = self._content_hash(abs_path)
        if content_hash is None:
            return True
        entry = self._data.get(str(abs_path), {})
        if entry.get('hash') != content_hash:
            return True
        path_hash = hashlib.sha256(str(abs_path).encode()).hexdigest()[:6]
        ext = '.pyd' if os.name == 'nt' else '.so'
        return not (bin_dir / f'v_{abs_path.stem}_{path_hash}{ext}').exists()
    def mark_compiled(self, py_path: str) -> None:
        abs_path = Path(py_path).resolve()
        content_hash = self._content_hash(abs_path)
        if content_hash is None:
            return
        with self._lock:
            self._data[str(abs_path)] = {'hash': content_hash, 'compiled_at': time.time()}
    def invalidate(self, py_path: str) -> None:
        with self._lock:
            self._data.pop(str(Path(py_path).resolve()), None)
    def stats(self) -> dict:
        return {'entries': len(self._data), 'path': str(self._path)}
def _forge_to_pyx(task: dict) -> dict:
    import hashlib
    import re
    import ast
    import time
    import sys
    from pathlib import Path
    from .forge import VulcanForge as VForge, assess_file_for_vulcan as AFVul
    t_start = time.perf_counter()
    file_path = Path(task['file_path'])
    foundry = Path(task['foundry'])
    abs_path = file_path.resolve()
    content_hash = abs_path.read_text(encoding='utf-8', errors='ignore').replace('\r\n', '\n')
    path_hash = hashlib.sha256(content_hash.encode('utf-8')).hexdigest()[:6]
    _safe_stem = re.sub('[^a-zA-Z0-9_]', '_', abs_path.stem)
    module_name = f'v_{_safe_stem}_{path_hash}'
    pyx_path = foundry / f'{module_name}.pyx'
    eligible, reason, _ = AFVul(str(abs_path)) 
    if not eligible:
        return {'name': abs_path.name, 'ok': False, 'err': f'pulado: {reason}', 'skip': True}
    try:
        with open(abs_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        tree = ast.parse(content) 
        node_count = sum(1 for _ in ast.walk(tree))
        sys.stdout.write(f"   [FORGE] {file_path.name:<25} | Densidade: {node_count:>4} nodes...")
        sys.stdout.flush()
        forge = VForge(str(abs_path), env_root=task.get('project_root', ''))
        pyx_code = forge.generate_source(str(abs_path))
        if not pyx_code:
             return {'ok': False, 'file': str(file_path), 'err': 'pyx_code vazio'}
        use_soteria = task.get('use_soteria', False)
        if use_soteria:
            try:
                from .diagnostic.soteria.scribe import SoteriaScribe
                scribe = SoteriaScribe()
                pyx_code = scribe.instrument_pyx(pyx_code, str(file_path))
            except Exception as se:
                sys.stdout.write(f" [Scribe Error: {se}]")
        pyx_path.write_text(pyx_code, encoding='utf-8')
        project_root = task.get('project_root')
        if project_root:
            try:
                from doxoade.tools.vulcan.opt_cache import generate_opt_py
                generate_opt_py(Path(project_root), abs_path)
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _forge_to_pyx: {e}")
        duration_ms = (time.perf_counter() - t_start) * 1000
        sys.stdout.write(f" [{duration_ms:.1f}ms]\n")
        sys.stdout.flush()
        return {
            'ok': True, 
            'file': str(file_path), 
            'file_path': str(abs_path), 
            'module_name': module_name, 
            'nodes': node_count,
            'forge_ms': duration_ms
        }
    except Exception as e:
        import traceback
        sys.stdout.write(" [ERRO]\n")
        return {
            'ok': False, 
            'module_name': module_name,
            'err': str(e), 
            'traceback': traceback.format_exc(),
            'file': str(file_path),
            'file_path': str(abs_path) 
        }
def _batch_setup_content(entries: list[dict], extra_args: list[str], nthreads: int) -> str:
    ext_lines = []
    for entry in entries:
        name = entry['module_name']
        ext_lines.append(
            f'    Extension("{name}", ["{name}.c"], extra_compile_args={extra_args!r}, include_dirs=["."]),'
        )
    exts_block = '\n'.join(ext_lines)
    return f'''
from setuptools import setup, Extension
setup(ext_modules=[
{exts_block}
])
'''
def _tail(text: str, n: int=12) -> str:
    lines = [ln for ln in (text or '').splitlines() if ln.strip()]
    return '\n'.join(lines[-n:]) if lines else '(vazio)'
def _extract_real_error(stderr: str, stdout: str, module_name: str) -> str:
    NOISE_PATTERNS = ('return fut.result(', 'concurrent.futures', 'Future.result', '_base.py', 'raise exception', 'if self._exception')
    lines = (stderr or '').splitlines() + (stdout or '').splitlines()
    module_lines = [ln for ln in lines if module_name in ln and ln.strip() and (not any((p in ln for p in NOISE_PATTERNS)))]
    error_lines = [ln for ln in lines if any((kw in ln for kw in ('error:', 'fatal error:', 'undefined', 'cannot find'))) and (not any((p in ln for p in NOISE_PATTERNS))) and ln.strip()]
    best = module_lines[:6] or error_lines[:6] or []
    if best:
        return '\n'.join(best)
    clean = [ln for ln in lines if ln.strip() and (not any((p in ln for p in NOISE_PATTERNS)))]
    return '\n'.join(clean[-8:]) if clean else '(sem saída de erro)'
def _compile_single(name: str, foundry_str: str, bin_dir_str: str, build_env: dict, python_exe: str, worker_id: int=0) -> tuple[str, bool, str | None]:
    import os as _os
    import shutil as _shutil
    import subprocess as _subprocess
    from pathlib import Path as _Path
    foundry_path = _Path(foundry_str)
    bin_dir = _Path(bin_dir_str)
    ext = '.pyd' if _os.name == 'nt' else '.so'
    extra_args = ['-O2'] if _os.name == 'nt' else ['-O3', '-ffast-math']
    import tempfile as _tf
    build_tmp = _Path(_tf.gettempdir()) / f'vk_{worker_id}'
    (build_tmp / 'Release').mkdir(parents=True, exist_ok=True)
    setup_name = f'_solo_{name}_w{worker_id}_setup.py'
    setup_path = foundry_path / setup_name
    setup_content = f'from setuptools import setup, Extension\nfrom Cython.Build import cythonize\ntry:\n    import numpy as np; _incdirs = [np.get_include()]\nexcept ImportError:\n    _incdirs = []\next = Extension("{name}", ["{name}.pyx"], extra_compile_args={extra_args!r}, include_dirs=_incdirs)\nsetup(ext_modules=cythonize(ext, language_level=3, quiet=True))\n'
    setup_path.write_text(setup_content, encoding='utf-8')
    cmd = [python_exe, setup_name, 'build_ext', '--inplace', '--build-temp', str(build_tmp)]
    if _os.name == 'nt':
        cmd.append('--compiler=mingw32')
    try:
        proc = _subprocess.run(cmd, cwd=str(foundry_path), env=build_env, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=180)
        if proc.returncode == 0:
            bin_file = next(foundry_path.glob(f'{name}*{ext}'), None)
            if bin_file:
                dst = bin_dir / bin_file.name
                _shutil.move(str(bin_file), str(dst))
                return (name, True, None)
            return (name, False, f'exit=0 mas binário ausente: {name}')
        else:
            return (name, False, _extract_real_error(proc.stderr, proc.stdout, name))
    except _subprocess.TimeoutExpired:
        return (name, False, 'Timeout (>180s)')
    except Exception as exc:
        return (name, False, f'Exceção: {exc}')
    finally:
        try:
            setup_path.unlink(missing_ok=True)
        except Exception as e:
            import traceback
            print(f'\x1b[31m ■ Erro: {e}')
            traceback.print_tb(e.__traceback__)
        try:
            _shutil.rmtree(str(build_tmp), ignore_errors=True)
        except Exception as e:
            import traceback
            print(f'\x1b[31m ■ Erro: {e}')
            traceback.print_tb(e.__traceback__)
def _parallel_compile(entries: list[dict], foundry_path: Path, bin_dir: Path, build_env: dict, python_exe: str, n_workers: int, label: str='paralelo') -> dict[str, tuple[bool, str | None]]:
    from concurrent.futures import ThreadPoolExecutor, as_completed as _as_completed
    results: dict[str, tuple[bool, str | None]] = {}
    foundry_str = str(foundry_path)
    bin_dir_str = str(bin_dir)
    print(f'      \x1b[33m⚡ [{label}] {len(entries)} módulo(s) × {n_workers} processo(s) GCC...\x1b[0m')
    tasks = [(e['module_name'], foundry_str, bin_dir_str, build_env, python_exe, i % n_workers) for i, e in enumerate(entries)]
    try:
        with ThreadPoolExecutor(max_workers=n_workers) as pool:
            futures = {pool.submit(_compile_single, *task): task[0] for task in tasks}
            for future in _as_completed(futures):
                try:
                    mod_name, ok, err = future.result(timeout=200)
                except Exception as exc:
                    mod_name = futures[future]
                    ok, err = (False, f'Worker crash: {exc}')
                results[mod_name] = (ok, err)
                mark = '\x1b[32m✔\x1b[0m' if ok else '\x1b[31m✘\x1b[0m'
                print(f'      {mark} {mod_name}')
    except KeyboardInterrupt:
        raise
    return results
def compile_batch(entries: list[dict], foundry_path: Path, bin_dir: Path, build_env: dict, python_exe: str, max_gcc_jobs: int=0) -> dict[str, tuple[bool, str | None]]:
    if not entries:
        return {}
    n_workers = max(1, max_gcc_jobs) if max_gcc_jobs > 0 else max(1, os.cpu_count() or 2)
    ext = '.pyd' if os.name == 'nt' else '.so'
    if os.name == 'nt':
        return _parallel_compile(entries, foundry_path, bin_dir, build_env, python_exe, n_workers, label='PITSTOP:PARALLEL')
    extra_args = ['-O3', '-ffast-math']
    nthreads = max(1, min(len(entries), os.cpu_count() or 2))
    setup_path = foundry_path / '_pitstop_batch_setup.py'
    setup_path.write_text(_batch_setup_content(entries, extra_args, nthreads), encoding='utf-8')
    cmd = [python_exe, setup_path.name, 'build_ext', '--inplace']
    env = build_env.copy()
    if n_workers > 0:
        env['MAKEFLAGS'] = f'-j{n_workers}'
    results: dict[str, tuple[bool, str | None]] = {}
    batch_exit = 1
    import subprocess
    try:
        proc = subprocess.run(cmd, cwd=str(foundry_path), env=env, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=_BATCH_TIMEOUT)
        batch_exit = proc.returncode
    except subprocess.TimeoutExpired:
        for entry in entries:
            results[entry['module_name']] = (False, 'Timeout no lote de compilação')
        return results
    except Exception as exc:
        for entry in entries:
            results[entry['module_name']] = (False, f'Exceção no batch: {exc}')
        return results
    finally:
        try:
            setup_path.unlink(missing_ok=True)
        except Exception as e:
            import traceback
            print(f'\x1b[31m ■ Erro: {e}')
            traceback.print_tb(e.__traceback__)
    rescued: set[str] = set()
    import shutil
    for entry in entries:
        name = entry['module_name']
        bin_file = next(foundry_path.glob(f'{name}*{ext}'), None)
        if bin_file:
            try:
                shutil.move(str(bin_file), str(bin_dir / bin_file.name))
                results[name] = (True, None)
                rescued.add(name)
            except Exception as e:
                results[name] = (False, f'Move: {e}')
    if batch_exit == 0:
        for entry in entries:
            if entry['module_name'] not in results:
                results[entry['module_name']] = (False, 'Binário não encontrado')
        return results
    needs_retry = [e for e in entries if e['module_name'] not in rescued]
    if needs_retry:
        parallel_res = _parallel_compile(needs_retry, foundry_path, bin_dir, build_env, python_exe, n_workers, label=f'fallback batch exit={batch_exit}')
        results.update(parallel_res)
    return results
def _parse_batch_errors(stderr: str, stdout: str, entries: list[dict]) -> dict[str, tuple[bool, str | None]]:
    results: dict[str, tuple[bool, str | None]] = {}
    stderr_lines = stderr.splitlines()
    for entry in entries:
        name = entry['module_name']
        relevant = [ln for ln in stderr_lines if name in ln]
        if relevant:
            results[name] = (False, '\n'.join(relevant[-6:]))
    return results
class PitstopEngine:
    def __init__(self, env: VulEnv, pid_registry: dict | None=None) -> None:
        self.env = env
        self.root = env.root
        self._pid_registry: dict = pid_registry or {}
        cache_path = self.root / '.doxoade' / 'vulcan' / 'pitstop_cache.json'
        self.cache = WarmupCache(cache_path)
        self._build_env: dict = self._prepare_build_env()
        self._python_exe: str = self._resolve_python()
    def _load_cache(self):
        if self.cache_path.exists():
            try: return json.loads(self.cache_path.read_text(encoding='utf-8'))
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _load_cache: {e}")
                return {}
        return {}
    def save_cache(self):
        self.cache_file.write_text(json.dumps(self.cache, indent=2))
    def get_content_hash(self, path):
        try:
            with open(path, 'rb') as f:
                return hashlib.sha256(f.read()).hexdigest()[:16]
        except Exception as e:
            import logging as _dox_log
            _dox_log.error(f"[INFRA] get_content_hash: {e}")
            return None
    def run_ignition(self, targets, compiler):
        import shutil
        import doxoade.tools.vulcan as vulcan_core
        core_dir = Path(vulcan_core.__file__).parent
        kernel_src = core_dir / 'nexus_math.c'
        kernel_dst = self.env.foundry / 'nexus_math.c'
        if kernel_src.exists():
            shutil.copy2(kernel_src, kernel_dst)
            print(f"   [LOGISTICS] Kernel {kernel_src.name} entregue à foundry.")
        else:
            kernel_dst.write_text("
        click.echo(f"{Fore.CYAN}[DIAG] Core Path: {core_dir}{Style.RESET_ALL}")
        print(f"\x1b[94m[*] [LOGISTICS] Provisionando kernel: {kernel_src.name}\x1b[0m")
        if kernel_src.exists():
            shutil.copy2(kernel_src, kernel_dst)
            click.echo(f"{Fore.GREEN}   ✔ Kernel provisionado em: {kernel_dst}{Style.RESET_ALL}")
        else:
            raise FileNotFoundError(f"Erro Crítico: Kernel não encontrado no Core: {kernel_src}")
        click.echo(f"{Fore.CYAN}🚀 [NEXUS WARP] Iniciando Forja Paralela (N2808 Optimized)...{Style.RESET_ALL}")
        stale_modules = []
        start_time = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            future_to_file = {executor.submit(self._forge_task, t): t for t in targets}
            for future in concurrent.futures.as_completed(future_to_file):
                f_path = future_to_file[future]
                res = future.result()
                if res['status'] == 'FORGED':
                    stale_modules.append(res['module_name'])
                    click.echo(f"   {Fore.YELLOW}• {Path(f_path).name} -> Pyx gerado.{Style.RESET_ALL}")
                elif res['status'] == 'ERROR':
                    click.echo(f"   {Fore.RED}✘ Falha no Forge: {Path(f_path).name} ({res['msg']}){Style.RESET_ALL}")
        if stale_modules:
            click.echo(f"\n{Fore.CYAN}🔨 [HAMMER] Compilando {len(stale_modules)} módulos em lote único...{Style.RESET_ALL}")
            if compiler.compile_batch(stale_modules):
                self.cache_path.write_text(json.dumps(self.cache, indent=2))
                duration = time.time() - start_time
                click.echo(f"{Fore.SUCCESS}✅ Warp concluído em {duration:.2f}s.{Style.RESET_ALL}")
                return True
        else:
            click.echo(f"{Fore.GREEN}✨ Todos os binários estão sincronizados (Cache Hit).{Style.RESET_ALL}")
            return True
        return False
    def _forge_task(self, file_path):
        from .forge import VulcanForge
        abs_path = os.path.abspath(file_path)
        c_hash = self.get_content_hash(abs_path)
        if self.cache.get(abs_path) == c_hash:
            return {'status': 'CACHED'}
        try:
            forge = VulcanForge(abs_path)
            pyx_code = forge.generate_source(abs_path)
            module_name = f"v_{Path(file_path).stem}_{c_hash[:6]}"
            from .environment import VulcanEnvironment
            env = VulcanEnvironment('.')
            (env.foundry / f"{module_name}.pyx").write_text(pyx_code, encoding='utf-8')
            self.cache[abs_path] = c_hash
            return {'status': 'FORGED', 'module_name': module_name}
        except Exception as e:
            return {'status': 'ERROR', 'msg': str(e)}
    def process_parallel(self, targets, compiler):
        click.echo = __import__('click').echo
        click.echo(f"{Fore.CYAN}🚀 [NEXUS WARP] Sincronizando Forja...{Style.RESET_ALL}")
        to_compile = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            future_to_file = {executor.submit(self._forge_task, t): t for t in targets}
            for future in concurrent.futures.as_completed(future_to_file):
                file_path = future_to_file[future]
                try:
                    res = future.result()
                    if res['status'] == 'STALE':
                        to_compile.append(res['module_name'])
                        click.echo(f"   {Fore.YELLOW}• {Path(file_path).name} -> Metal fundido.{Style.RESET_ALL}")
                    else:
                        click.echo(f"   {Fore.STABLE}• {Path(file_path).name} -> Mantido em Cache.{Style.RESET_ALL}")
                except Exception as e:
                    click.echo(f"   {Fore.RED}✘ Erro no Forge: {file_path} ({e}){Style.RESET_ALL}")
        if to_compile:
            click.echo(f"\n{Fore.CYAN}🔨 [BATCH HAMMER] Fundindo {len(to_compile)} módulos em lote único...{Style.RESET_ALL}")
            success = compiler.compile_batch(to_compile)
            if success:
                self.save_cache()
                return True
        return False
    def run_warp_drive(self, targets):
        click.echo = __import__('click').echo
        click.echo(f"{Fore.CYAN}🚀 [NEXUS WARP] Iniciando Forja Paralela...{Style.RESET_ALL}")
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(self._forge_task, t) for t in targets]
            for future in concurrent.futures.as_completed(futures):
                pass  
    def _prepare_build_env(self):
        from .compiler import VulcanCompiler
        compiler = VulcanCompiler(self.env)
        compiler._ensure_pch()
        return compiler._prepare_pitstop_env()
    def _resolve_python(self) -> str:
        core_root = Path(__file__).resolve().parents[3]
        candidate = core_root / 'venv' / 'Scripts' / 'python.exe' if os.name == 'nt' else sys.executable
        return str(candidate) if Path(candidate).exists() else sys.executable
    def run(self, candidates, force_recompile=False, max_workers=None, streaming=False, use_soteria=False, on_result=None):
        ensure_dirs(str(self.root))
        self.env.foundry.mkdir(parents=True, exist_ok=True)
        self.env.bin_dir.mkdir(parents=True, exist_ok=True)
        self.use_soteria = use_soteria
        n_workers = self._resolve_workers(max_workers)
        from .compiler import VulcanCompiler
        compiler = VulcanCompiler(self.env, pid_registry=self._pid_registry)
        compiler.use_soteria = self.use_soteria
        stats: dict = {'total': len(candidates), 'cached': 0, 'stale': 0, 'success': 0, 'failed': 0, 'skipped': 0, 'forge_time': 0.0, 'compile_time': 0.0, 'total_time': 0.0}
        t_start = time.perf_counter()
        if not force_recompile:
            stale, cached_count = self._filter_stale(candidates)
            stats['cached'] = cached_count
        else:
            stale = candidates
        stats['stale'] = len(stale)
        if not stale:
            stats['total_time'] = time.perf_counter() - t_start
            return stats
        t_forge = time.perf_counter()
        forge_out = self._phase_forge(stale, n_workers) 
        stats['forge_time'] = round(time.perf_counter() - t_forge, 3)
        ready: list[dict] = []
        for r in forge_out:
            file_path = r.get('file_path', 'unknown')
            if r.get('skip'):
                stats['skipped'] += 1
                if on_result: on_result(file_path, True, "Ignorado (Smart Skip)")
            elif not r['ok']:
                stats['failed'] += 1
                if on_result: on_result(file_path, False, f"Falha no Forge: {r.get('err')}")
                print(f"   {Fore.RED}✘ Falha no Forge [{r.get('name')}]: {r.get('err')}{Fore.RESET}")
            else:
                ready.append(r)
        if not ready:
            self.cache.save()
            stats['total_time'] = round(time.perf_counter() - t_start, 3)
            return stats
        t_compile = time.perf_counter()
        compile_results = self._phase_batch_compile(ready, n_workers, compiler)
        stats['compile_time'] = round(time.perf_counter() - t_compile, 3)
        print(f"\n{Fore.CYAN}{Style.BRIGHT}🌡️  MAPA DE CALOR: CUSTO DE FUNDIÇÃO (N2808){Style.RESET_ALL}")
        header = f"{'MÓDULO':<25} │ {'NODES':>6} │ {'TRANS':>8} │ {'LINK':>8} │ {'VELOCIDADE'}"
        print(header)
        print("─" * 70)
        sorted_ready = sorted(ready, key=lambda x: (
            compiler.detailed_telemetry.get(x['module_name'], {}).get('transpile_ms', 0) +
            compiler.detailed_telemetry.get(x['module_name'], {}).get('link_ms', 0)
        ), reverse=True)
        for entry in sorted_ready:
            name = entry['module_name']
            file_ptr = entry.get('file_path') or entry.get('file') 
            m = compiler.detailed_telemetry.get(name, {})
            nodes = entry.get('nodes', 0)
            f_ms = entry.get('forge_ms', 0)
            t_ms = m.get('transpile_ms', 0)
            l_ms = m.get('link_ms', 0)
            total_s = (f_ms + t_ms + l_ms) / 1000
            v_fundicao = (nodes / total_s) if total_s > 0 else 0
            color = Fore.WHITE
            if total_s > 30: color = Fore.RED + Style.BRIGHT
            elif total_s > 10: color = Fore.YELLOW
            v_color = Fore.GREEN if v_fundicao > 100 else Fore.RED
            print(f"{color}{name[:25]:<25}{Style.RESET_ALL} │ "
                  f"{nodes:6d} │ {t_ms:7.0f}ms │ {l_ms:7.0f}ms │ "
                  f"{v_color}{v_fundicao:5.1f} n/s{Fore.RESET}")
            res_pair = compile_results.get(name)
            ok = res_pair[0] if res_pair else False
            err = res_pair[1] if res_pair else "Falha na fundição"
            if ok:
                stats['success'] += 1
                if file_ptr: 
                    self.cache.mark_compiled(file_ptr)
                if on_result: on_result(file_ptr, True, f"OK ({v_fundicao:.1f} n/s)")
            else:
                stats['failed'] += 1
                if file_ptr: 
                    self.cache.invalidate(file_ptr)
                if on_result: on_result(file_ptr, False, err)
        stats['total_time'] = round(time.perf_counter() - t_start, 3)
        self.cache.save()
        return stats
    def run_streaming(self, candidates: list[dict], max_workers: int | None=None, force_recompile: bool=False, on_result: Callable[[str, bool, str | None], None] | None=None) -> dict:
        import threading
        ensure_dirs(str(self.root))
        self.env.foundry.mkdir(parents=True, exist_ok=True)
        self.env.bin_dir.mkdir(parents=True, exist_ok=True)
        n_workers = self._resolve_workers(max_workers)
        if not force_recompile:
            stale, cached_count = self._filter_stale(candidates)
        else:
            stale, cached_count = (candidates, 0)
        stats: dict = {'total': len(candidates), 'cached': cached_count, 'stale': len(stale), 'success': 0, 'failed': 0, 'skipped': 0, 'forge_time': 0.0, 'compile_time': 0.0, 'total_time': 0.0}
        if not stale:
            return stats
        t_start = time.perf_counter()
        forge_queue: Queue[dict | object] = Queue()
        compile_results_store: dict = {}
        compile_lock = threading.Lock()
        def _compile_consumer() -> None:
            batch: list[dict] = []
            t_compile_acc = 0.0
            while True:
                try:
                    item = forge_queue.get(timeout=0.3)
                except Empty:
                    if batch:
                        t0 = time.perf_counter()
                        res = compile_batch(batch, self.env.foundry, self.env.bin_dir, self._build_env, self._python_exe, n_workers)
                        t_compile_acc += time.perf_counter() - t0
                        with compile_lock:
                            compile_results_store.update(res)
                        batch = []
                    continue
                if item is _QUEUE_SENTINEL:
                    if batch:
                        t0 = time.perf_counter()
                        res = compile_batch(batch, self.env.foundry, self.env.bin_dir, self._build_env, self._python_exe, n_workers)
                        t_compile_acc += time.perf_counter() - t0
                        with compile_lock:
                            compile_results_store.update(res)
                    with compile_lock:
                        compile_results_store['__compile_time__'] = t_compile_acc
                    break
                batch.append(item)
                if len(batch) >= _BATCH_SIZE:
                    t0 = time.perf_counter()
                    res = compile_batch(batch, self.env.foundry, self.env.bin_dir, self._build_env, self._python_exe, n_workers)
                    t_compile_acc += time.perf_counter() - t0
                    with compile_lock:
                        compile_results_store.update(res)
                    batch = []
        import threading
        compiler_thread = threading.Thread(target=_compile_consumer, daemon=True)
        compiler_thread.start()
        t_forge = time.perf_counter()
        forge_tasks = [{
            'file_path': c['file'],
            'foundry': str(self.env.foundry),
            'project_root': str(self.env.root),  
        } for c in stale]
        with TPE(max_workers=n_workers) as executor:
            futures = {executor.submit(_forge_to_pyx, task): task for task in forge_tasks}
            for future in as_completed(futures):
                try:
                    result = future.result()
                except Exception as exc:
                    task = futures[future]
                    result = {'ok': False, 'file': task['file_path'], 'module_name': '', 'err': str(exc)}
                if result.get('skip') or not result['ok']:
                    key = 'skipped' if result.get('skip') else 'failed'
                    stats[key] += 1
                    if on_result:
                        on_result(result['file'], False, result.get('err'))
                else:
                    forge_queue.put(result)
        stats['forge_time'] = round(time.perf_counter() - t_forge, 3)
        forge_queue.put(_QUEUE_SENTINEL)
        compiler_thread.join(timeout=_BATCH_TIMEOUT + 30)
        stats['compile_time'] = round(compile_results_store.pop('__compile_time__', 0.0), 3)
        for c in stale:
            file_path = c['file']
            abs_path = str(Path(file_path).resolve())
            path_hash = hashlib.sha256(abs_path.encode()).hexdigest()[:6]
            stem = Path(file_path).stem
            module_name = f'v_{stem}_{path_hash}'
            ok, err = compile_results_store.get(module_name, (False, None))
            if ok:
                stats['success'] += 1
                self.cache.mark_compiled(file_path)
                if on_result:
                    on_result(file_path, True, None)
            elif module_name not in compile_results_store:
                pass
            else:
                stats['failed'] += 1
                self.cache.invalidate(file_path)
                if on_result:
                    on_result(file_path, False, err)
        stats['total_time'] = round(time.perf_counter() - t_start, 3)
        self.cache.save()
        return stats
    def _filter_stale(self, candidates: list[dict]) -> tuple[list[dict], int]:
        stale, cached = ([], 0)
        for c in candidates:
            if self.cache.is_stale(c['file'], self.env.bin_dir):
                stale.append(c)
            else:
                cached += 1
        if cached:
            print(f'   \x1b[36m↷ PitStop cache quente: {cached} módulo(s) sem mudança → ignorado(s)\x1b[0m')
        return (stale, cached)
    def _phase_forge(self, candidates: list[dict], n_workers: int) -> list[dict]:
        import click
        results: list[dict] = []
        tasks = [{
            'file_path': c['file'],
            'foundry': str(self.env.foundry),
            'use_soteria': self.use_soteria,
            'project_root': str(self.env.root),
        } for c in candidates]
        with TPE(max_workers=n_workers) as executor:
            futures = {executor.submit(_forge_to_pyx, t): Path(t['file_path']).name for t in tasks}
            with click.progressbar(as_completed(futures), 
                                 length=len(tasks),
                                 label='  [VULCAN:FORGE]',
                                 show_pos=True, 
                                 item_show_func=lambda f: futures.get(f, '') if f else '') as bar:
                for future in bar:
                    results.append(future.result())
        return results
    def _phase_batch_compile(self, ready, n_workers, compiler):
        import click
        from concurrent.futures import ThreadPoolExecutor
        module_names = [r['module_name'] for r in ready]
        print(f"   {Fore.YELLOW}⚙ Gerando fontes C (Cython Core)...{Fore.RESET}\n{module_names}")
        compiler.transpile_batch(module_names) 
        results = {}
        max_linkers = 2 
        print(f"   {Fore.CYAN}🚀 [WARP DRIVE] Fundindo {len(ready)} binários em {max_linkers} núcleos...{Fore.RESET}")
        with ThreadPoolExecutor(max_workers=max_linkers) as executor:
            future_to_mod = {executor.submit(compiler._run_gcc_direct, r['module_name']): r['module_name'] for r in ready}
            with click.progressbar(length=len(ready), label='  [VULCAN:LINK ]') as bar:
                while future_to_mod:
                    for future in list(future_to_mod.keys()):
                        if future.done():
                            mod_name = future_to_mod.pop(future)
                            try:
                                ok = future.result()
                                results[mod_name] = (ok, None if ok else "Falha no GCC")
                            except Exception as e:
                                results[mod_name] = (False, str(e))
                            bar.update(1)
                    time.sleep(0.05)
        return results
    @staticmethod
    def _resolve_workers(max_workers: int | None) -> int:
        if isinstance(max_workers, int) and max_workers > 0:
            return max_workers
        env_val = os.environ.get('DOXOADE_PITSTOP_NTHREADS', '').strip()
        if env_val.isdigit() and int(env_val) > 0:
            return int(env_val)
        cpu = os.cpu_count() or 2
        return max(2, min(8, cpu))
    def warmup_info(self) -> dict:
        n = self._resolve_workers(None)
        return {'python_exe': self._python_exe, 'foundry': str(self.env.foundry), 'bin_dir': str(self.env.bin_dir), 'batch_size': _BATCH_SIZE, 'workers': n, 'parallel_strategy': 'ProcessPoolExecutor (Windows)' if os.name == 'nt' else 'batch+fallback (Linux/macOS)', 'cache': self.cache.stats(), 'build_env_keys': sorted((k for k in self._build_env if k not in os.environ))}
```

### ⚡ [Hades] `doxoade/tools/vulcan/probe_import.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** main

```python
import sys, json, importlib, traceback
def main():
    if len(sys.argv) < 2:
        print(json.dumps({'ok': False, 'error': 'missing module argument'}))
        sys.exit(1)
    module_to_probe = sys.argv[1]
    result = {'module': module_to_probe, 'ok': False, 'error': None}
    try:
        importlib.import_module(module_to_probe)
        result['ok'] = True
    except Exception as e:
        print(f'\x1b[31m [!] Erro: {e}') 
        result['error'] = {'type': type(e).__name__, 'message': str(e), 'traceback': traceback.format_exc()}
    sys.stdout.write(json.dumps(result))
    sys.stdout.flush()
    sys.exit(0 if result['ok'] else 1)
if __name__ == '__main__':
    main()
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/purity_analyzer.py`
- **Complexity:** 76 | **Status:** stable
- **Functions:** analyze_file, aggregate_corpus, classify_calls_in_file, aggregate_call_events, to_dict, to_dict, __init__, _check_args_annotated, _in_loop, _call_name, _is_numeric_literal, visit_For, visit_While, visit_Subscript, visit_AugAssign, visit_IfExp, visit_Call, visit_Attribute, visit_Try, _compute_score, _grade, _grade, get_report, to_dict, __init__, set_local_funcs, visit_For, visit_While, visit_AugAssign, _in_loop, _loop_var, visit_Call, _classify, get_events

```python
from __future__ import annotations
import ast
from dataclasses import dataclass, field, asdict
from typing import Optional
POSITIVE_WEIGHTS = {
    "numeric_loops":          12,
    "indexed_access":          6,
    "local_arithmetic":        8,
    "branchless_candidates":   5,
    "native_kernels_used":    15,
}
NEGATIVE_WEIGHTS = {
    "python_calls_in_loop":   10,
    "dict_lookups_in_loop":    8,
    "string_ops_in_loop":      8,
    "io_calls":               20,
    "dynamic_attrs":          25,
    "exceptions_in_loop":     15,
}
_SAFE_CALLS = frozenset({
    "len", "range", "enumerate", "zip", "min", "max", "abs", "round",
    "int", "float", "bool", "isinstance", "type",
})
_IO_CALLS = frozenset({
    "print", "input", "open", "write", "read", "flush", "close",
    "send", "recv", "connect", "accept",
})
_STRING_METHODS = frozenset({
    "format", "join", "split", "strip", "lstrip", "rstrip",
    "lower", "upper", "replace", "startswith", "endswith",
    "encode", "decode", "find", "rfind", "count", "splitlines",
})
@dataclass
class FunctionHeadroom:
    file: str
    name: str
    lineno: int
    end_lineno: int
    n_nodes: int
    score: int
    grade: str
    color: str
    numeric_loops: int = 0
    indexed_access: int = 0
    local_arithmetic: int = 0
    branchless_candidates: int = 0
    native_kernels_used: int = 0
    python_calls_in_loop: int = 0
    dict_lookups_in_loop: int = 0
    string_ops_in_loop: int = 0
    io_calls: int = 0
    dynamic_attrs: int = 0
    exceptions_in_loop: int = 0
    args_annotated: bool = False
    returns_annotated: bool = False
    has_loops: bool = False
    max_loop_depth: int = 0
    def to_dict(self) -> dict:
        return asdict(self)
@dataclass
class FileHeadroomReport:
    file: str
    total_functions: int = 0
    total_score: int = 0
    avg_score: float = 0.0
    functions: list[FunctionHeadroom] = field(default_factory=list)
    def to_dict(self) -> dict:
        return {
            "file": self.file,
            "total_functions": self.total_functions,
            "total_score": self.total_score,
            "avg_score": round(self.avg_score, 2),
            "functions": [f.to_dict() for f in self.functions],
        }
class OptimizationHeadroomAnalyzer(ast.NodeVisitor):
    def __init__(self, file_path: str, func_node: ast.FunctionDef):
        self.file = file_path
        self.func = func_node
        self.numeric_loops = 0
        self.indexed_access = 0
        self.local_arithmetic = 0
        self.branchless_candidates = 0
        self.native_kernels_used = 0
        self.python_calls_in_loop = 0
        self.dict_lookups_in_loop = 0
        self.string_ops_in_loop = 0
        self.io_calls = 0
        self.dynamic_attrs = 0
        self.exceptions_in_loop = 0
        self.loop_depth = 0
        self.max_loop_depth = 0
        self._annotated_args = self._check_args_annotated(func_node)
        self._annotated_return = func_node.returns is not None
        self._has_loops = False
    @staticmethod
    def _check_args_annotated(node: ast.FunctionDef) -> bool:
        all_args = (list(node.args.posonlyargs) + list(node.args.args)
                    + list(node.args.kwonlyargs))
        if not all_args:
            return False
        return all(a.annotation is not None for a in all_args)
    def _in_loop(self) -> bool:
        return self.loop_depth > 0
    @staticmethod
    def _call_name(node: ast.Call) -> str:
        if isinstance(node.func, ast.Name):
            return node.func.id
        if isinstance(node.func, ast.Attribute):
            return node.func.attr
        return ""
    @staticmethod
    def _is_numeric_literal(node) -> bool:
        return (isinstance(node, ast.Constant)
                and isinstance(node.value, (int, float))
                and not isinstance(node.value, bool))
    def visit_For(self, node: ast.For):
        self._has_loops = True
        self.loop_depth += 1
        self.max_loop_depth = max(self.max_loop_depth, self.loop_depth)
        is_range = (isinstance(node.iter, ast.Call)
                    and isinstance(node.iter.func, ast.Name)
                    and node.iter.func.id == "range")
        if is_range and isinstance(node.target, ast.Name):
            self.numeric_loops += 1
        self.generic_visit(node)
        self.loop_depth -= 1
    def visit_While(self, node: ast.While):
        self._has_loops = True
        self.loop_depth += 1
        self.max_loop_depth = max(self.max_loop_depth, self.loop_depth)
        self.generic_visit(node)
        self.loop_depth -= 1
    def visit_Subscript(self, node: ast.Subscript):
        if self._in_loop():
            if isinstance(node.slice, ast.Name) and isinstance(node.value, ast.Name):
                self.indexed_access += 1
            elif self._is_numeric_literal(node.slice) and isinstance(node.value, ast.Name):
                self.indexed_access += 1
            if isinstance(node.value, ast.Name) and isinstance(node.slice, ast.Name):
                name_lower = node.value.id.lower()
                if any(t in name_lower for t in ("dict", "map", "lookup", "cache")):
                    self.dict_lookups_in_loop += 1
        self.generic_visit(node)
    def visit_AugAssign(self, node: ast.AugAssign):
        if self._in_loop():
            if isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)):
                if isinstance(node.target, ast.Name):
                    if isinstance(node.value, ast.Name):
                        self.local_arithmetic += 1
                    elif self._is_numeric_literal(node.value):
                        self.local_arithmetic += 1
        self.generic_visit(node)
    def visit_IfExp(self, node: ast.IfExp):
        if self._in_loop():
            if self._is_numeric_literal(node.body) and self._is_numeric_literal(node.orelse):
                self.branchless_candidates += 1
        self.generic_visit(node)
    def visit_Call(self, node: ast.Call):
        func_name = self._call_name(node)
        if func_name.startswith("nexus_"):
            self.native_kernels_used += 1
            self.generic_visit(node)
            return
        if func_name in _IO_CALLS:
            self.io_calls += 1
            self.generic_visit(node)
            return
        if self._in_loop():
            if func_name in _SAFE_CALLS:
                pass
            elif func_name in _STRING_METHODS:
                self.string_ops_in_loop += 1
            else:
                self.python_calls_in_loop += 1
        self.generic_visit(node)
    def visit_Attribute(self, node: ast.Attribute):
        if self._in_loop() and node.attr in _STRING_METHODS:
            self.string_ops_in_loop += 1
        if isinstance(node.value, ast.Name) and node.value.id in ("getattr", "setattr", "hasattr", "delattr"):
            self.dynamic_attrs += 1
        self.generic_visit(node)
    def visit_Try(self, node: ast.Try):
        if self._in_loop() and node.handlers:
            self.exceptions_in_loop += 1
        self.generic_visit(node)
    def _compute_score(self) -> int:
        positive = sum(getattr(self, a) * w for a, w in POSITIVE_WEIGHTS.items())
        negative = sum(getattr(self, a) * w for a, w in NEGATIVE_WEIGHTS.items())
        if positive == 0:
            return 0
        net = max(0, positive - negative // 2)
        return min(100, net)
    @staticmethod
    def _grade(score: int) -> tuple[str, str]:
        if score >= 80:
            return "ADAMANTIUM", "\x1b[35m"
        if score >= 40:
            return "STEEL", "\x1b[34m"
        if score >= 15:
            return "BRONZE", "\x1b[33m"
        return "SLAG", "\x1b[31m"
    @staticmethod
    def _grade(score: int) -> tuple[str, str]:
        if score >= 80:
            return "ADAMANTIUM", "\x1b[35m"
        if score >= 50:
            return "STEEL", "\x1b[34m"
        if score >= 20:
            return "BRONZE", "\x1b[33m"
        return "SLAG", "\x1b[31m"
    def get_report(self) -> FunctionHeadroom:
        score = self._compute_score()
        grade, color = self._grade(score)
        n_nodes = sum(1 for _ in ast.walk(self.func))
        return FunctionHeadroom(
            file=self.file, name=self.func.name,
            lineno=self.func.lineno,
            end_lineno=getattr(self.func, "end_lineno", self.func.lineno),
            n_nodes=n_nodes, score=score, grade=grade, color=color,
            numeric_loops=self.numeric_loops,
            indexed_access=self.indexed_access,
            local_arithmetic=self.local_arithmetic,
            branchless_candidates=self.branchless_candidates,
            native_kernels_used=self.native_kernels_used,
            python_calls_in_loop=self.python_calls_in_loop,
            dict_lookups_in_loop=self.dict_lookups_in_loop,
            string_ops_in_loop=self.string_ops_in_loop,
            io_calls=self.io_calls,
            dynamic_attrs=self.dynamic_attrs,
            exceptions_in_loop=self.exceptions_in_loop,
            args_annotated=self._annotated_args,
            returns_annotated=self._annotated_return,
            has_loops=self._has_loops,
            max_loop_depth=self.max_loop_depth,
        )
def analyze_file(file_path: str, *, include_methods: bool = False) -> FileHeadroomReport:
    from pathlib import Path
    report = FileHeadroomReport(file=str(file_path))
    try:
        source = Path(file_path).read_text(encoding="utf-8", errors="ignore")
        tree = ast.parse(source)
    except Exception:
        return report
    functions: list[FunctionHeadroom] = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            a = OptimizationHeadroomAnalyzer(str(file_path), node)
            a.visit(node)
            functions.append(a.get_report())
        elif isinstance(node, ast.ClassDef) and include_methods:
            for sub in node.body:
                if isinstance(sub, ast.FunctionDef):
                    a = OptimizationHeadroomAnalyzer(str(file_path), sub)
                    a.visit(sub)
                    functions.append(a.get_report())
    functions.sort(key=lambda f: f.score, reverse=True)
    report.functions = functions
    report.total_functions = len(functions)
    report.total_score = sum(f.score for f in functions)
    report.avg_score = report.total_score / len(functions) if functions else 0.0
    return report
def aggregate_corpus(file_reports: list[FileHeadroomReport]) -> dict:
    from collections import Counter
    grade_counter = Counter()
    score_buckets = Counter()
    positive_totals = Counter()
    negative_totals = Counter()
    high_score_functions = []
    low_score_functions = []
    for fr in file_reports:
        for f in fr.functions:
            grade_counter[f.grade] += 1
            bucket = (f.score // 10) * 10
            score_buckets[f"{bucket}-{bucket + 9}"] += 1
            for attr in POSITIVE_WEIGHTS:
                positive_totals[attr] += getattr(f, attr)
            for attr in NEGATIVE_WEIGHTS:
                negative_totals[attr] += getattr(f, attr)
            if f.score >= 80:
                high_score_functions.append(f)
            elif f.score < 25:
                low_score_functions.append(f)
    high_pos = Counter()
    high_neg = Counter()
    for f in high_score_functions:
        for attr in POSITIVE_WEIGHTS:
            if getattr(f, attr) > 0:
                high_pos[attr] += 1
        for attr in NEGATIVE_WEIGHTS:
            if getattr(f, attr) > 0:
                high_neg[attr] += 1
    low_pos = Counter()
    low_neg = Counter()
    for f in low_score_functions:
        for attr in POSITIVE_WEIGHTS:
            if getattr(f, attr) > 0:
                low_pos[attr] += 1
        for attr in NEGATIVE_WEIGHTS:
            if getattr(f, attr) > 0:
                low_neg[attr] += 1
    return {
        "total_files": len(file_reports),
        "total_functions": sum(fr.total_functions for fr in file_reports),
        "grade_distribution": dict(grade_counter),
        "score_histogram": dict(sorted(score_buckets.items())),
        "positive_totals": dict(positive_totals),
        "negative_totals": dict(negative_totals),
        "high_score_patterns": {
            "count": len(high_score_functions),
            "positive_factors": dict(high_pos),
            "negative_factors": dict(high_neg),
        },
        "low_score_patterns": {
            "count": len(low_score_functions),
            "positive_factors": dict(low_pos),
            "negative_factors": dict(low_neg),
        },
    }
CALL_CATEGORY_HOIST = "HOIST"       
CALL_CATEGORY_BATCH = "BATCH"       
CALL_CATEGORY_BUFFER = "BUFFER"     
CALL_CATEGORY_SAFE = "SAFE"         
CALL_CATEGORY_INLINE = "INLINE"     
CALL_CATEGORY_NATIVE = "NATIVE"     
CALL_CATEGORY_BLOCKED = "BLOCKED"   
CALL_CATEGORY_UNKNOWN = "UNKNOWN"   
@dataclass
class CallInLoopEvent:
    file: str
    func_name: str
    lineno: int
    call_target: str          
    call_repr: str            
    loop_var: Optional[str]   
    loop_depth: int           
    category: str             
    reason: str               
    args_depend_on_loop: bool 
    in_accumulator: bool      
    def to_dict(self) -> dict:
        return asdict(self)
_SAFE_BUILTINS = frozenset({
    "len", "isinstance", "issubclass", "type", "id",
    "range", "enumerate", "zip", "map", "filter",
    "int", "float", "bool", "str", "bytes", "bytearray",
    "min", "max", "abs", "round", "sum", "any", "all",
    "sorted", "reversed", "list", "tuple", "set", "dict", "frozenset",
    "ord", "chr", "hex", "bin", "oct",
})
_IO_FUNCS = frozenset({
    "print", "input", "open", "write", "read", "flush", "close",
    "send", "recv", "connect", "accept", "urlopen", "urlretrieve",
    "sleep", "wait", "waitpid", "poll", "select",
})
_ACCUMULATOR_METHODS = frozenset({"append", "extend", "insert", "add", "update", "push"})
_STRING_METHODS = frozenset({
    "format", "join", "split", "strip", "lstrip", "rstrip",
    "lower", "upper", "replace", "startswith", "endswith",
    "encode", "decode", "find", "rfind", "count", "splitlines",
})
class CallClassifier(ast.NodeVisitor):
    def __init__(self, file_path: str, func_node: ast.FunctionDef):
        self.file = file_path
        self.func = func_node
        self.func_name = func_node.name
        self._events: list[CallInLoopEvent] = []
        self._loop_stack: list[Optional[str]] = []
        self._accumulator_stack: list[bool] = []
        self._local_funcs: set[str] = set()
    def set_local_funcs(self, funcs: set[str]) -> None:
        self._local_funcs = funcs
    def visit_For(self, node: ast.For):
        loop_var = node.target.id if isinstance(node.target, ast.Name) else None
        self._loop_stack.append(loop_var)
        self.generic_visit(node)
        self._loop_stack.pop()
    def visit_While(self, node: ast.While):
        self._loop_stack.append(None)
        self.generic_visit(node)
        self._loop_stack.pop()
    def visit_AugAssign(self, node: ast.AugAssign):
        self._accumulator_stack.append(True)
        self.generic_visit(node)
        self._accumulator_stack.pop()
    def _in_loop(self) -> bool:
        return len(self._loop_stack) > 0
    def _loop_var(self) -> Optional[str]:
        for v in reversed(self._loop_stack):
            if v is not None:
                return v
        return None
    def visit_Call(self, node: ast.Call):
        if not self._in_loop():
            self.generic_visit(node)
            return
        target_name = ""
        call_repr = ""
        if isinstance(node.func, ast.Name):
            target_name = node.func.id
            call_repr = f"{target_name}(...)"
        elif isinstance(node.func, ast.Attribute):
            target_name = node.func.attr
            obj_name = ""
            if isinstance(node.func.value, ast.Name):
                obj_name = node.func.value.id
            call_repr = f"{obj_name}.{target_name}(...)"
        else:
            call_repr = "<complex>(...)"
        loop_var = self._loop_var()
        args_depend_on_loop = False
        if loop_var:
            for arg in list(node.args) + [kw.value for kw in node.keywords]:
                if any(
                    isinstance(n, ast.Name) and n.id == loop_var
                    for n in ast.walk(arg)
                ):
                    args_depend_on_loop = True
                    break
        in_accumulator = any(self._accumulator_stack)
        category, reason = self._classify(
            target_name=target_name,
            args_depend_on_loop=args_depend_on_loop,
            in_accumulator=in_accumulator,
            call_node=node,
        )
        self._events.append(CallInLoopEvent(
            file=self.file,
            func_name=self.func_name,
            lineno=node.lineno,
            call_target=target_name,
            call_repr=call_repr,
            loop_var=loop_var,
            loop_depth=len(self._loop_stack),
            category=category,
            reason=reason,
            args_depend_on_loop=args_depend_on_loop,
            in_accumulator=in_accumulator,
        ))
        self.generic_visit(node)
    def _classify(
        self,
        target_name: str,
        args_depend_on_loop: bool,
        in_accumulator: bool,
        call_node: ast.Call,
    ) -> tuple[str, str]:
        if target_name.startswith("nexus_"):
            return CALL_CATEGORY_NATIVE, "kernel nativo já ligado"
        if target_name in _IO_FUNCS:
            return CALL_CATEGORY_BLOCKED, f"I/O: {target_name}"
        if target_name in _STRING_METHODS:
            return CALL_CATEGORY_BLOCKED, f"string method: {target_name}"
        if target_name in _SAFE_BUILTINS:
            return CALL_CATEGORY_SAFE, f"builtin otimizável: {target_name}"
        if in_accumulator and args_depend_on_loop:
            return CALL_CATEGORY_BATCH, "padrão acc.append(f(x)) — batchable"
        if not args_depend_on_loop:
            return CALL_CATEGORY_HOIST, "args independentes do loop — pode mover"
        if target_name in self._local_funcs:
            return CALL_CATEGORY_INLINE, f"função local: {target_name}"
        return CALL_CATEGORY_UNKNOWN, f"precisa análise: {target_name}"
    def get_events(self) -> list[CallInLoopEvent]:
        return self._events
def classify_calls_in_file(file_path: str) -> list[CallInLoopEvent]:
    from pathlib import Path
    try:
        source = Path(file_path).read_text(encoding="utf-8", errors="ignore")
        tree = ast.parse(source)
    except Exception:
        return []
    local_funcs = {
        n.name for n in tree.body if isinstance(n, ast.FunctionDef)
    }
    events: list[CallInLoopEvent] = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            clf = CallClassifier(str(file_path), node)
            clf.set_local_funcs(local_funcs)
            clf.visit(node)
            events.extend(clf.get_events())
    return events
def aggregate_call_events(all_events: list[CallInLoopEvent]) -> dict:
    from collections import Counter
    by_category = Counter()
    by_target = Counter()
    targets_by_category: dict[str, Counter] = {}
    for ev in all_events:
        by_category[ev.category] += 1
        by_target[ev.call_target] += 1
        if ev.category not in targets_by_category:
            targets_by_category[ev.category] = Counter()
        targets_by_category[ev.category][ev.call_target] += 1
    func_roi: dict[tuple[str, str], dict] = {}
    for ev in all_events:
        key = (ev.file, ev.func_name)
        if key not in func_roi:
            func_roi[key] = {
                "file": ev.file,
                "func_name": ev.func_name,
                "total_calls": 0,
                "refactorable": 0,
                "blocked": 0,
                "unknown": 0,
            }
        func_roi[key]["total_calls"] += 1
        if ev.category in (CALL_CATEGORY_HOIST, CALL_CATEGORY_BATCH,
                           CALL_CATEGORY_SAFE, CALL_CATEGORY_NATIVE):
            func_roi[key]["refactorable"] += 1
        elif ev.category == CALL_CATEGORY_BLOCKED:
            func_roi[key]["blocked"] += 1
        else:
            func_roi[key]["unknown"] += 1
    roi_list = sorted(
        func_roi.values(),
        key=lambda x: (-x["refactorable"], x["blocked"]),
    )
    return {
        "total_calls": len(all_events),
        "by_category": dict(by_category),
        "by_target_top": dict(by_target.most_common(30)),
        "targets_per_category": {
            cat: dict(counter.most_common(10))
            for cat, counter in targets_by_category.items()
        },
        "roi_by_function": roi_list[:50],
    }
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/refactor_exec.py`
- **Complexity:** 40 | **Status:** stable
- **Functions:** _get_unsafe_offsets, _get_sole_body_offsets, _build_fetch_ranges, _in_ranges, _inject_import, apply_alexandria_patch, apply_refactor, offset, line_offset, __init__, visit_Call
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import re
import ast
import io
import shutil
import difflib
import tokenize
from pathlib import Path
from collections import defaultdict
_PASSTHROUGH_RE = re.compile(r'(?:(?:[a-zA-Z_]\w*\.)*)_cursor$')
_FETCH_CHAIN_RE = re.compile(
    r'(?:[a-zA-Z_]\w*\.)+execute\s*\(.*?\)\s*\.fetch(?:one|all|many)\s*\(',
    re.DOTALL
)
_COMBINED = re.compile(
    r'(?P<exec>(?:[a-zA-Z_]\w*\.)+execute\s*\()'
    r'|(?P<commit>\b[\w.]+?\.commit\s*\(\))'
)
IMPORT_WRITE = "from doxoade.tools.alexandria.engine import alexandria_write\n"
IMPORT_READ  = "from doxoade.tools.alexandria.engine import alexandria_read\n"
IMPORT_BOTH  = (
    "from doxoade.tools.alexandria.engine import alexandria_write, alexandria_read\n"
)
BLACKLIST = {
    'core_database.py', 'nexus_db.py', 'db_utils.py', 
    'engine.py', 'manager.py', 'db_refactorer.py', 'refactor_exec.py'
}
def _get_unsafe_offsets(src: str) -> set:
    lines = src.splitlines(keepends=True)
    def offset(row, col):
        return sum(len(lines[r]) for r in range(row - 1)) + col
    unsafe = set()
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type in (tokenize.STRING, tokenize.COMMENT):
                unsafe.update(range(offset(*tok.start), offset(*tok.end)))
    except tokenize.TokenError:
        pass
    return unsafe
def _get_sole_body_offsets(src: str) -> set:
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return set()
    lines = src.splitlines(keepends=True)
    def line_offset(n):
        return sum(len(lines[i]) for i in range(n - 1))
    sole = set()
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if len(node.body) == 1:
            stmt = node.body[0]
            for ln in range(stmt.lineno, stmt.end_lineno + 1):
                start = line_offset(ln)
                sole.update(range(start, start + len(lines[ln - 1])))
    return sole
def _build_fetch_ranges(src: str) -> list[tuple[int, int]]:
    ranges = []
    exec_opener = re.compile(r'(?:[a-zA-Z_]\w*\.)+execute\s*\(')
    fetch_suffix = re.compile(r'\s*\.\s*fetch(?:one|all|many)\s*\(')
    pos = 0
    while pos < len(src):
        m = exec_opener.search(src, pos)
        if not m:
            break
        depth = 1
        i = m.end()
        while i < len(src) and depth:
            if src[i] == '(':
                depth += 1
            elif src[i] == ')':
                depth -= 1
            i += 1
        fm = fetch_suffix.match(src, i)
        if fm:
            j = fm.end()
            depth2 = 1
            while j < len(src) and depth2:
                if src[j] == '(':
                    depth2 += 1
                elif src[j] == ')':
                    depth2 -= 1
                j += 1
            ranges.append((m.start(), j))
            pos = j
        else:
            pos = m.end()
    return ranges
def _in_ranges(pos: int, ranges: list[tuple[int, int]]) -> bool:
    return any(s <= pos < e for s, e in ranges)
def _inject_import(src: str) -> str:
    if IMPORT_WRITE.strip() in src:
        return src
    lines = src.splitlines(keepends=True)
    insert_idx = 0
    in_docstring = False
    for i, line in enumerate(lines):
        s = line.strip()
        if not in_docstring and (s.startswith('"""') or s.startswith("'''")):
            if s.count('"""') == 2 or s.count("'''") == 2:
                continue
            in_docstring = True
            continue
        if in_docstring:
            if s.count('"""') >= 1 or s.count("'''") >= 1:
                in_docstring = False
            continue
        if s.startswith('
            insert_idx = i + 1
            continue
        break
    lines.insert(insert_idx, IMPORT_WRITE)
    return "".join(lines)
def apply_alexandria_patch(file_path: Path, dry_run: bool = True) -> tuple[bool, str, str]:
    if file_path.name in BLACKLIST:
        return False, "Arquivo Core protegido (ignorado).", ""
    try:
        source = file_path.read_text(encoding='utf-8')
        tree = ast.parse(source)
    except Exception as e:
        return False, f"Falha de AST: {e}", ""
    visitor = ExecuteWriteVisitor()
    visitor.visit(tree)
    needs_import_fix = ('alexandria_write' in source) and (IMPORT_WRITE.strip() not in source)
    if not visitor.replacements and not needs_import_fix:
        return False, "Nenhuma chamada de escrita e imports estão consistentes.", ""
    lines = source.splitlines(keepends=True)
    changes_count = 0
    if visitor.replacements:
        reps_by_line = defaultdict(list)
        for rep in visitor.replacements:
            reps_by_line[rep['lineno']].append(rep)
        for lineno, reps in reps_by_line.items():
            line_idx = lineno - 1
            line_str = lines[line_idx]
            reps.sort(key=lambda x: x['col_start'], reverse=True)
            for r in reps:
                start = r['col_start']
                end = r['col_end']
                line_str = line_str[:start] + 'alexandria_write' + line_str[end:]
                changes_count += 1
            lines[line_idx] = line_str
    new_source = "".join(lines)
    new_source = _inject_import(new_source)
    try:
        ast.parse(new_source)
    except SyntaxError as e:
        return False, f"Cirurgia gerou SyntaxError na linha {e.lineno}. Abortando.", ""
    orig_lines = source.splitlines(keepends=True)
    new_lines_list = new_source.splitlines(keepends=True)
    diff = "".join(difflib.unified_diff(orig_lines, new_lines_list, fromfile=file_path.name, tofile=file_path.name))
    msg_parts = []
    if changes_count > 0:
        msg_parts.append(f"{changes_count} remapeamento(s)")
    if needs_import_fix:
        msg_parts.append("Auto-Heal de Import ativado")
    status_msg = " + ".join(msg_parts)
    if dry_run:
        return True, f"Simulado: {status_msg}.", diff
    backup_path = file_path.with_suffix('.py.bak')
    shutil.copy2(file_path, backup_path)
    file_path.write_text(new_source, encoding='utf-8')
    return True, f"Aplicado: {status_msg} em {file_path.name}", diff
class ExecuteWriteVisitor(ast.NodeVisitor):
    def __init__(self):
        self.replacements = []
    def visit_Call(self, node):
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'execute':
            if node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                sql = node.args[0].value.strip().upper()
                if sql.startswith(('INSERT', 'UPDATE', 'DELETE', 'CREATE', 'ALTER', 'DROP')):
                    self.replacements.append({
                        'lineno': node.func.lineno,
                        'col_start': node.func.value.col_offset,
                        'col_end': node.func.end_col_offset
                    })
        self.generic_visit(node)
def apply_refactor(file_path: Path, dry_run: bool = True) -> tuple[bool, str]:
    if file_path.name in BLACKLIST:
        return False, "Arquivo Core protegido (ignorado)."
    try:
        source = file_path.read_text(encoding='utf-8')
        tree = ast.parse(source)
    except Exception as e:
        return False, f"Falha de AST: {e}"
    visitor = ExecuteWriteVisitor()
    visitor.visit(tree)
    if not visitor.replacements:
        return False, "Sem mudanças (apenas SELECTs ou queries dinâmicas)."
    lines = source.splitlines(keepends=True)
    changes_count = 0
    reps_by_line = defaultdict(list)
    for rep in visitor.replacements:
        reps_by_line[rep['lineno']].append(rep)
    for lineno, reps in reps_by_line.items():
        line_idx = lineno - 1
        line_str = lines[line_idx]
        reps.sort(key=lambda x: x['col_start'], reverse=True)
        for r in reps:
            start = r['col_start']
            end = r['col_end']
            line_str = line_str[:start] + 'alexandria_write' + line_str[end:]
            changes_count += 1
        lines[line_idx] = line_str
    new_source = "".join(lines)
    new_source = _inject_import(new_source)
    try:
        ast.parse(new_source)
    except SyntaxError as e:
        return False, f"A cirurgia gerou SyntaxError na linha {e.lineno}. Abortando."
    if dry_run:
        return True, f"Simulado: {changes_count} comando(s) de escrita remapeado(s)."
    backup_path = file_path.with_suffix('.py.bak')
    shutil.copy2(file_path, backup_path)
    file_path.write_text(new_source, encoding='utf-8')
    return True, f"Aplicado: {changes_count} chamadas em {file_path.name} (Backup salvo)"
```

### ⚡ [Poseidon] `doxoade/tools/vulcan/regression_registry.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** __init__, to_dict, from_dict, __repr__, __init__, make_key, _file_prefix, _load, save, is_excluded, needs_aggressive, excluded_funcs_for_file, aggressive_funcs_for_file, get_entry, has_any, record_regression, record_success, update_from_benchmark, clear_excluded, clear_all, purge_missing_files, report, render_cli

```python
from __future__ import annotations
import hashlib
import json
import time
from collections import Counter
from pathlib import Path
from typing import Dict, FrozenSet, Optional
STATUS_AGGRESSIVE = 'retry_aggressive'
STATUS_EXCLUDED = 'excluded'
MIN_SPEEDUP_DEFAULT = 1.1
_REGISTRY_FILE = 'regression_registry.json'
class RegressionEntry:
    __slots__ = ('file_path', 'func_name', 'speedup', 'attempts', 'status', 'last_updated')
    def __init__(self, file_path: str, func_name: str, speedup: float, attempts: int=1, status: str=STATUS_AGGRESSIVE, last_updated: float=0.0):
        self.file_path = str(Path(file_path).resolve())
        self.func_name = func_name
        self.speedup = speedup
        self.attempts = attempts
        self.status = status
        self.last_updated = last_updated or time.time()
    def to_dict(self) -> dict:
        return {'file_path': self.file_path, 'func_name': self.func_name, 'speedup': round(self.speedup, 4), 'attempts': self.attempts, 'status': self.status, 'last_updated': self.last_updated}
    @classmethod
    def from_dict(cls, d: dict) -> 'RegressionEntry':
        return cls(file_path=d['file_path'], func_name=d['func_name'], speedup=d['speedup'], attempts=d.get('attempts', 1), status=d.get('status', STATUS_AGGRESSIVE), last_updated=d.get('last_updated', 0.0))
    def __repr__(self) -> str:
        return f'RegressionEntry({self.func_name!r}, speedup={self.speedup:.2f}x, attempts={self.attempts}, status={self.status!r})'
class RegressionRegistry:
    def __init__(self, project_root: 'str | Path'):
        self.root = Path(project_root).resolve()
        self._path = self.root / '.doxoade' / 'vulcan' / _REGISTRY_FILE
        self._data: Dict[str, RegressionEntry] = {}
        self._load()
    @staticmethod
    def make_key(file_path: str, func_name: str) -> str:
        h = hashlib.sha256(str(Path(file_path).resolve()).encode()).hexdigest()[:8]
        return f'{h}:{func_name}'
    @staticmethod
    def _file_prefix(file_path: str) -> str:
        return hashlib.sha256(str(Path(file_path).resolve()).encode()).hexdigest()[:8]
    def _load(self) -> None:
        if not self._path.exists():
            return
        try:
            raw = json.loads(self._path.read_text(encoding='utf-8'))
            self._data = {k: RegressionEntry.from_dict(v) for k, v in raw.items()}
        except Exception:
            self._data = {}
    def save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        try:
            self._path.write_text(json.dumps({k: v.to_dict() for k, v in self._data.items()}, indent=2, ensure_ascii=False), encoding='utf-8')
        except Exception:
            pass
    def is_excluded(self, file_path: str, func_name: str) -> bool:
        e = self._data.get(self.make_key(file_path, func_name))
        return e is not None and e.status == STATUS_EXCLUDED
    def needs_aggressive(self, file_path: str, func_name: str) -> bool:
        e = self._data.get(self.make_key(file_path, func_name))
        return e is not None and e.status == STATUS_AGGRESSIVE
    def excluded_funcs_for_file(self, file_path: str) -> FrozenSet[str]:
        prefix = self._file_prefix(file_path)
        return frozenset((e.func_name for k, e in self._data.items() if k.startswith(f'{prefix}:') and e.status == STATUS_EXCLUDED))
    def aggressive_funcs_for_file(self, file_path: str) -> FrozenSet[str]:
        prefix = self._file_prefix(file_path)
        return frozenset((e.func_name for k, e in self._data.items() if k.startswith(f'{prefix}:') and e.status == STATUS_AGGRESSIVE))
    def get_entry(self, file_path: str, func_name: str) -> Optional[RegressionEntry]:
        return self._data.get(self.make_key(file_path, func_name))
    def has_any(self) -> bool:
        return bool(self._data)
    def record_regression(self, file_path: str, func_name: str, speedup: float) -> str:
        key = self.make_key(file_path, func_name)
        existing = self._data.get(key)
        if existing is None:
            entry = RegressionEntry(file_path=file_path, func_name=func_name, speedup=speedup, attempts=1, status=STATUS_AGGRESSIVE)
        else:
            entry = existing
            entry.speedup = speedup
            entry.attempts += 1
            entry.last_updated = time.time()
            entry.status = STATUS_EXCLUDED if entry.attempts >= 2 else STATUS_AGGRESSIVE
        self._data[key] = entry
        return entry.status
    def record_success(self, file_path: str, func_name: str) -> bool:
        key = self.make_key(file_path, func_name)
        if key in self._data:
            del self._data[key]
            return True
        return False
    def update_from_benchmark(self, results, min_speedup: float=MIN_SPEEDUP_DEFAULT) -> dict:
        summary = {'excluded': 0, 'retry_aggressive': 0, 'promoted': 0, 'ok': 0}
        for file_res in results:
            fp = file_res.file_path
            for func in file_res.functions:
                if getattr(func, 'status', None) != 'OK' or func.speedup is None:
                    continue
                if func.speedup >= min_speedup:
                    promoted = self.record_success(fp, func.func_name)
                    summary['promoted' if promoted else 'ok'] += 1
                else:
                    new_status = self.record_regression(fp, func.func_name, func.speedup)
                    summary['retry_aggressive' if new_status == STATUS_AGGRESSIVE else 'excluded'] += 1
        self.save()
        return summary
    def clear_excluded(self) -> int:
        before = len(self._data)
        self._data = {k: v for k, v in self._data.items() if v.status != STATUS_EXCLUDED}
        self.save()
        return before - len(self._data)
    def clear_all(self) -> int:
        n = len(self._data)
        self._data = {}
        self.save()
        return n
    def purge_missing_files(self) -> int:
        before = len(self._data)
        self._data = {k: v for k, v in self._data.items() if Path(v.file_path).exists()}
        self.save()
        return before - len(self._data)
    def report(self) -> dict:
        counts = Counter((e.status for e in self._data.values()))
        return {'total': len(self._data), 'excluded': counts.get(STATUS_EXCLUDED, 0), 'retry_aggressive': counts.get(STATUS_AGGRESSIVE, 0), 'registry_path': str(self._path), 'entries': sorted([e.to_dict() for e in self._data.values()], key=lambda x: x['speedup'])}
    def render_cli(self) -> None:
        R = '\x1b[31m'
        Y = '\x1b[33m'
        G = '\x1b[32m'
        C = '\x1b[36m'
        DIM = '\x1b[2m'
        B = '\x1b[1m'
        RST = '\x1b[0m'
        r = self.report()
        print(f'\n{B}{C}  ⬡ VULCAN — REGRESSION REGISTRY{RST}')
        print(f"  Arquivo : {DIM}{r['registry_path']}{RST}")
        print(f"  Total   : {r['total']} entrada(s)   {R}Excluídas: {r['excluded']}{RST}   {Y}Retry-Agressivo: {r['retry_aggressive']}{RST}")
        if not r['entries']:
            print(f'\n  {G}✔ Nenhuma regressão registrada.{RST}\n')
            return
        print(f"\n  {'FUNÇÃO':<38} {'SPEEDUP':>8}  {'STATUS':<20} {'TENTATIVAS':>10}  ARQUIVO")
        print(f"  {'─' * 38} {'─' * 8}  {'─' * 20} {'─' * 10}  {'─' * 30}")
        for e in r['entries']:
            color = R if e['status'] == STATUS_EXCLUDED else Y
            fname = Path(e['file_path']).name[:30]
            print(f"  {e['func_name']:<38} {color}{e['speedup']:>7.2f}x{RST}  {color}{e['status']:<20}{RST} {e['attempts']:>10}  {DIM}{fname}{RST}")
        print()
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/runtime.py`
- **Complexity:** 81 | **Status:** stable
- **Functions:** _vlog, _load_isolated_module, _binary_ext, _is_binary_valid_for_host, _is_binary_stale, _find_pyd_for_source, _safe_call, install_meta_finder, uninstall_meta_finder, find_vulcan_project_root, load_vulcan_binary, _resolve_opt_path, _load_opt_module, _inject_opt_callables, _activate_tier2, _activate_tier1, _probe_resolve_root, _probe_dir_count, activate_vulcan, _probe_vulcan_dirs, _probe_finder_stats, _probe_dir_entry, probe_embedded, wrapper, __init__, create_module, exec_module, _overlay_opt_py, _inject_pyd, __init__, _resolve_original_spec, find_spec, _find_or_generate_opt, _required_params

```python
from __future__ import annotations
import hashlib
import importlib.abc
import importlib.machinery
import importlib.util
import inspect
import os
import struct
import sys
from pathlib import Path
from types import ModuleType
from typing import MutableMapping, Optional
_OPTIMIZED_SUFFIX = '_vulcan_optimized'
_BINARY_EXT = '.pyd' if os.name == 'nt' else '.so'
_VERBOSE = os.environ.get('VULCAN_VERBOSE', '').strip() == '1'
def _vlog(msg: str) -> None:
    if _VERBOSE:
        sys.stderr.write(f'[VULCAN:REDIRECT] {msg}\n')
def _load_isolated_module(path: Path, native_name: str, package_name: str = "") -> Optional[ModuleType]:
    if not path.exists():
        return None
    try:
        full_module_name = f"{package_name}.{native_name}" if package_name else native_name
        if full_module_name in sys.modules:
            return sys.modules[full_module_name]
        spec = importlib.util.spec_from_file_location(full_module_name, str(path))
        if not spec or not spec.loader:
            return None
        mod = importlib.util.module_from_spec(spec)
        mod.__package__ = package_name
        sys.modules[full_module_name] = mod
        try:
            spec.loader.exec_module(mod)
        except ImportError as e:
            sys.modules.pop(full_module_name, None)
            raise RuntimeError(f"Constraint de import relativo do Cython: {e}")
        return mod
    except Exception as e:
        sys.modules.pop(full_module_name, None)
        raise e
def _binary_ext() -> str:
    return _BINARY_EXT
def _is_binary_valid_for_host(bin_path: Path) -> bool:
    try:
        if not bin_path.exists() or bin_path.stat().st_size < 4096:
            return False
        with bin_path.open('rb') as f:
            head = f.read(64)
        if os.name == 'nt':
            if not head.startswith(b'MZ'):
                return False
            with bin_path.open('rb') as f:
                f.seek(60)
                e_lfanew = struct.unpack('<I', f.read(4))[0]
                f.seek(e_lfanew + 4)
                machine = struct.unpack('<H', f.read(2))[0]
            host_bits = struct.calcsize('P') * 8
            if host_bits == 64 and machine != 34404:
                return False
            if host_bits == 32 and machine != 332:
                return False
        elif not head.startswith(b'ELF'):
            return False
        return True
    except Exception:
        return False
def _is_binary_stale(bin_path: Path, source_path: Optional[Path]) -> bool:
    if not source_path or not source_path.exists():
        return False
    try:
        return source_path.stat().st_mtime > bin_path.stat().st_mtime
    except OSError:
        return False
def _find_pyd_for_source(bin_dir: Path, source_path: Path) -> Optional[Path]:
    stem = source_path.stem
    ext = _binary_ext()
    try:
        content = source_path.read_text(encoding='utf-8', errors='ignore').replace('\r\n', '\n')
        abs_hash = hashlib.sha256(content.encode('utf-8')).hexdigest()[:6]
    except:
        abs_hash = "000000"
    _vlog(f'LOOKUP {stem} hash={abs_hash} in {bin_dir}')
    candidate = bin_dir / f'v_{stem}_{abs_hash}{ext}'
    if candidate.exists():
        return candidate
    matches = sorted(bin_dir.glob(f'v_{stem}_*{ext}'), key=lambda p: p.stat().st_mtime, reverse=True)
    if matches:
        return matches[0]
    legacy = bin_dir / f'v_{stem}{ext}'
    if legacy.exists():
        return legacy
    return None
def _safe_call(py_fn, native_fn):
    def wrapper(*args, **kwargs):
        try:
            return native_fn(*args, **kwargs)
        except TypeError:
            return py_fn(*args, **kwargs)
        except Exception:
            return py_fn(*args, **kwargs)
    wrapper.__name__ = getattr(py_fn, '__name__', '')
    wrapper.__doc__ = getattr(py_fn, '__doc__', '')
    return wrapper
class VulcanLoader(importlib.abc.Loader):
    def __init__(self, original_loader, bin_path, native_module_name, opt_py_path=None):
        self._original_loader = original_loader
        self._bin_path = bin_path
        self._native_name = native_module_name
        self._opt_py_path = opt_py_path
    def create_module(self, spec) -> Optional[ModuleType]:
        if hasattr(self._original_loader, 'create_module'):
            return self._original_loader.create_module(spec)
        return None
    def exec_module(self, module: ModuleType) -> None:
        if not getattr(module, '__file__', None):
            origin = getattr(module.__spec__, 'origin', None)
            if origin:
                module.__file__ = str(origin)
        if not getattr(module, '__loader__', None):
            module.__loader__ = self._original_loader
        try:
            self._original_loader.exec_module(module)
        except Exception as e:
            _vlog(f"FATAL: Falha na base Tier 3 para {module.__name__} - {e}")
            raise
        if self._opt_py_path and Path(self._opt_py_path).exists():
            self._overlay_opt_py(module)
        if self._bin_path and Path(self._bin_path).exists():
            self._inject_pyd(module)
    def _overlay_opt_py(self, module: ModuleType) -> None:
        try:
            pkg = getattr(module, '__package__', '')
            opt_stem = Path(self._opt_py_path).stem
            opt_mod = _load_isolated_module(Path(self._opt_py_path), opt_stem, package_name=pkg)
            if not opt_mod: return
            replaced = 0
            for attr in dir(opt_mod):
                if attr.startswith('__'): continue
                opt_obj = getattr(opt_mod, attr, None)
                orig_obj = getattr(module, attr, None)
                if opt_obj is None or orig_obj is None: continue
                if not (callable(opt_obj) and callable(orig_obj)): continue
                try:
                    if inspect.isfunction(opt_obj) and inspect.isfunction(orig_obj):
                        def _required_params(fn):
                            return {
                                n for n, p in inspect.signature(fn).parameters.items()
                                if p.default is inspect.Parameter.empty
                                   and p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)
                            }
                        if _required_params(orig_obj) != _required_params(opt_obj):
                            continue
                except (ValueError, TypeError): pass
                setattr(module, attr, opt_obj)
                replaced += 1
            _vlog(f'OPT  {module.__name__} ← {Path(self._opt_py_path).name} ({replaced} funcs)')
        except Exception as exc:
            _vlog(f'OPT-FAIL {module.__name__} — {exc}')
    def _inject_pyd(self, module: ModuleType) -> None:
        try:
            pkg = getattr(module, '__package__', '')
            native_mod = _load_isolated_module(Path(self._bin_path), self._native_name, package_name=pkg)
            if not native_mod:
                _vlog(f'SKIP {module.__name__} — não foi possível isolar.')
                return
            injected = []
            for attr in dir(native_mod):
                if not attr.endswith(_OPTIMIZED_SUFFIX): continue
                orig_name = attr[:-len(_OPTIMIZED_SUFFIX)]
                if not hasattr(module, orig_name): continue
                py_fn = getattr(module, orig_name)
                native_fn = getattr(native_mod, attr)
                try:
                    inspect.signature(py_fn)
                    inspect.signature(native_fn)
                    setattr(module, orig_name, native_fn)
                except (ValueError, TypeError):
                    setattr(module, orig_name, _safe_call(py_fn, native_fn))
                injected.append(orig_name)
            if not injected:
                for attr in dir(native_mod):
                    if not attr.startswith('_') and hasattr(module, attr):
                        native_func = getattr(native_mod, attr)
                        if callable(native_func):
                            setattr(module, attr, native_func)
                            injected.append(attr)
            if injected:
                _vlog(f"HIT DIRECT {module.__name__} ← {Path(self._bin_path).name} ({len(injected)} funções)")
                module.__file__ = str(self._bin_path)
            else:
                _vlog(f'LOAD {module.__name__} ← {Path(self._bin_path).name} (sem funções integradas)')
        except Exception as exc:
            _vlog(f'FAIL {module.__name__} ← {Path(self._bin_path).name} — {exc}')
class VulcanBinaryFinder(importlib.abc.MetaPathFinder):
    _BYPASS_PREFIXES = (
        'doxoade.tools.', 'doxoade.database.', 'doxoade.rescue',
        'encodings.', 'codecs.', '_', 'builtins',
        'importlib', 'sys', 'os', 'pathlib', 'abc',
    )
    _VULCAN_FINDER_MARKER = True
    def __init__(self, project_root: str | Path):
        self.project_root = Path(project_root).resolve()
        self.bin_dir = self.project_root / '.doxoade' / 'vulcan' / 'bin'
        self._cache: dict[str, tuple | None] = {}
    def _resolve_original_spec(self, fullname: str, path):
        for finder in sys.meta_path:
            if finder is self or getattr(finder, '_VULCAN_FINDER_MARKER', False) or "Shadow" in str(finder):
                continue
            if hasattr(finder, 'find_spec'):
                try:
                    spec = finder.find_spec(fullname, path, None)
                    if spec and spec.origin and (spec.origin not in ('built-in', 'frozen')):
                        if str(spec.origin).endswith('.py'):
                            return spec
                except Exception:
                    continue
        return None
    def find_spec(self, fullname: str, path, target=None):
        if any(fullname.startswith(p) for p in self._BYPASS_PREFIXES): return None
        original_spec = self._resolve_original_spec(fullname, path)
        if not original_spec or not original_spec.loader: return None
        source = Path(original_spec.origin)
        bin_path = _find_pyd_for_source(self.bin_dir, source) if self.bin_dir.exists() else None
        opt_path = self._find_or_generate_opt(source)
        if not bin_path and not opt_path:
            return None
        if bin_path:
            if not _is_binary_valid_for_host(bin_path) or _is_binary_stale(bin_path, source):
                bin_path = None
        native_name = bin_path.stem.split('.')[0] if bin_path else ""
        _vlog(f'INTERCEPT {fullname} → ' + (bin_path.name if bin_path else 'None') + (' + OPT' if opt_path else ''))
        loader = VulcanLoader(
            original_loader=original_spec.loader,
            bin_path=bin_path,
            native_module_name=native_name,
            opt_py_path=opt_path,
        )
        new_spec = importlib.machinery.ModuleSpec(fullname, loader, origin=original_spec.origin)
        new_spec.has_location = True
        return new_spec
    def _find_or_generate_opt(self, source_path: Path) -> Optional[Path]:
        try:
            from doxoade.tools.vulcan.opt_cache import find_opt_py, generate_opt_py, find_project_root_for
            root = find_project_root_for(source_path) or self.project_root
            return find_opt_py(root, source_path) or generate_opt_py(root, source_path)
        except Exception:
            return None
_installed_finders: dict[str, VulcanBinaryFinder] = {}
def install_meta_finder(project_root: str | Path) -> VulcanBinaryFinder:
    root_str = str(Path(project_root).resolve())
    for existing in sys.meta_path:
        if isinstance(existing, VulcanBinaryFinder) or getattr(existing, '_VULCAN_FINDER_MARKER', False):
            if str(getattr(existing, 'project_root', '')) == root_str:
                return existing
    finder = VulcanBinaryFinder(root_str)
    sys.meta_path.insert(0, finder)
    _installed_finders[root_str] = finder
    return finder
def uninstall_meta_finder(project_root: str | Path | None = None) -> None:
    root_str = str(Path(project_root).resolve()) if project_root else None
    sys.meta_path[:] = [
        f for f in sys.meta_path
        if not (
            isinstance(f, VulcanBinaryFinder)
            and (root_str is None or str(f.project_root) == root_str)
        )
    ]
    if root_str:
        _installed_finders.pop(root_str, None)
    else:
        _installed_finders.clear()
def find_vulcan_project_root(start: str | Path) -> Optional[Path]:
    current = Path(start).resolve()
    if current.is_file():
        current = current.parent
    for node in [current, *current.parents]:
        if (node / '.doxoade' / 'vulcan' / 'bin').exists():
            return node
    return None
def load_vulcan_binary(module_name: str, project_root: str | Path) -> Optional[ModuleType]:
    root = Path(project_root).resolve()
    bin_dir = root / '.doxoade' / 'vulcan' / 'bin'
    ext = _binary_ext()
    bin_path = bin_dir / f'{module_name}{ext}'
    if not bin_path.exists():
        matches = sorted(
            bin_dir.glob(f'{module_name}*{ext}'),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if not matches:
            return None
        bin_path = matches[0]
    if not _is_binary_valid_for_host(bin_path):
        return None
    old_path = sys.path.copy()
    try:
        root_str = str(root)
        if root_str not in sys.path:
            sys.path.insert(0, root_str)
        venv = root / 'venv'
        if venv.exists():
            if os.name == 'nt':
                sp = venv / 'Lib' / 'site-packages'
            else:
                pyver = f'python{sys.version_info.major}.{sys.version_info.minor}'
                sp = venv / 'lib' / pyver / 'site-packages'
            if sp.exists():
                sp_str = str(sp)
                if sp_str not in sys.path:
                    sys.path.insert(1, sp_str)
        spec = importlib.util.spec_from_file_location(module_name, str(bin_path))
        if not spec or not spec.loader:
            return None
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        return module
    except Exception:
        return None
    finally:
        sys.path = old_path
def _resolve_opt_path(source_path: Path, root: Path) -> Optional[Path]:
    try:
        local_oc = _load_local_module(
            root / '.doxoade' / 'vulcan' / 'opt_cache.py',
            '_vulcan_local_opt_cache',
        )
        if local_oc:
            find = getattr(local_oc, 'find_opt_py', None)
            gen = getattr(local_oc, 'generate_opt_py', None)
            fpr = getattr(local_oc, 'find_project_root_for', None)
            opt_root = (fpr(source_path) if fpr else None) or root
            cached = find(opt_root, source_path) if find else None
            if cached:
                return cached
            return gen(opt_root, source_path) if gen else None
    except Exception:
        pass
    try:
        from doxoade.tools.vulcan.opt_cache import find_opt_py, find_project_root_for, generate_opt_py
        opt_root = find_project_root_for(source_path) or root
        return find_opt_py(opt_root, source_path) or generate_opt_py(opt_root, source_path)
    except Exception:
        return None
def _load_opt_module(opt_path: Path, source_path: Path, globs: MutableMapping) -> Optional[ModuleType]:
    spec = importlib.util.spec_from_file_location(f'_vulcan_opt_{source_path.stem}', str(opt_path))
    if not spec or not spec.loader:
        return None
    opt_mod = importlib.util.module_from_spec(spec)
    for k, v in globs.items():
        try:
            setattr(opt_mod, k, v)
        except (AttributeError, TypeError):
            pass
    spec.loader.exec_module(opt_mod)
    return opt_mod
def _inject_opt_callables(opt_mod: ModuleType, globs: MutableMapping) -> int:
    replaced = 0
    for attr in dir(opt_mod):
        if attr.startswith('__'):
            continue
        opt_obj = getattr(opt_mod, attr, None)
        orig_obj = globs.get(attr)
        if opt_obj and orig_obj and callable(opt_obj) and callable(orig_obj):
            globs[attr] = opt_obj
            replaced += 1
    return replaced
def _activate_tier2(globs: MutableMapping[str, object], source_path: Path, root: Path) -> int:
    try:
        opt_path = _resolve_opt_path(source_path, root)
        if not opt_path or not opt_path.exists():
            return 0
        opt_mod = _load_opt_module(opt_path, source_path, globs)
        if not opt_mod:
            return 0
        return _inject_opt_callables(opt_mod, globs)
    except Exception:
        return 0
def _activate_tier1(
    globs: MutableMapping[str, object],
    source_path: Path,
    root: Path,
    optimized_suffix: str,
) -> int:
    bin_dir = root / '.doxoade' / 'vulcan' / 'bin'
    bin_path = _find_pyd_for_source(bin_dir, source_path)
    if not bin_path:
        return 0
    if not _is_binary_valid_for_host(bin_path):
        return 0
    if _is_binary_stale(bin_path, source_path):
        return 0
    native_name = bin_path.stem.split('.')[0]
    module = load_vulcan_binary(native_name, root)
    if not module:
        return 0
    injected = 0
    for attr in dir(module):
        if not attr.endswith(optimized_suffix):
            continue
        orig_name = attr[:-len(optimized_suffix)]
        globs[orig_name] = getattr(module, attr)
        injected += 1
    return injected
def _probe_resolve_root(project_root: Optional[str | Path]) -> Optional[Path]:
    if project_root:
        return Path(project_root).resolve()
    main = sys.modules.get('__main__')
    main_file = getattr(main, '__file__', None)
    return find_vulcan_project_root(main_file) if main_file else None
def _probe_dir_count(directory: Optional[Path], pattern: str) -> int:
    if directory and directory.exists():
        return len(list(directory.glob(pattern)))
    return 0
def activate_vulcan(
    globs: MutableMapping[str, object],
    source_file: str,
    *,
    project_root: str | Path | None = None,
    optimized_suffix: str = _OPTIMIZED_SUFFIX,
) -> bool:
    root = Path(project_root).resolve() if project_root else find_vulcan_project_root(source_file)
    if not root:
        return False
    install_meta_finder(root)
    source_path = Path(source_file)
    injected = _activate_tier2(globs, source_path, root)
    injected += _activate_tier1(globs, source_path, root, optimized_suffix)
    return injected > 0
def _probe_vulcan_dirs(root: Optional[Path]) -> tuple:
    if not root:
        return (None, None, None)
    return (
        root / '.doxoade' / 'vulcan' / 'bin',
        root / '.doxoade' / 'vulcan' / 'lib_bin',
        root / '.doxoade' / 'vulcan' / 'opt_py',
    )
def _probe_finder_stats() -> dict:
    finders = [f for f in sys.meta_path if getattr(f, '_VULCAN_FINDER_MARKER', False)]
    return {
        'finder_installed': bool(finders),
        'finder_count': len(finders),
        'meta_path': [type(f).__name__ for f in sys.meta_path],
    }
def _probe_dir_entry(directory: Optional[Path], pattern: str, label: str) -> dict:
    return {
        f'{label}_dir': str(directory) if directory else None,
        f'{label}_exists': bool(directory and directory.exists()),
        f'{label}_count': _probe_dir_count(directory, pattern),
    }
def probe_embedded(project_root: str | Path | None = None) -> dict:
    root = _probe_resolve_root(project_root)
    ext = _binary_ext()
    bin_dir, lib_dir, opt_dir = _probe_vulcan_dirs(root)
    result = {'project_root': str(root) if root else None}
    result.update(_probe_finder_stats())
    result.update(_probe_dir_entry(bin_dir, f'*{ext}', 'bin'))
    result.update(_probe_dir_entry(lib_dir, f'*{ext}', 'lib_bin'))
    result.update(_probe_dir_entry(opt_dir, 'opt_*.py', 'opt_py'))
    return result
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/sentinel.py`
- **Complexity:** 1 | **Status:** stable
- **Functions:** verify_stability

```python
def verify_stability(py_func, native_func, *args, **kwargs):
    try:
        expected_result = py_func(*args, **kwargs)
        actual_result = native_func(*args, **kwargs)
        if expected_result == actual_result:
            return (True, actual_result)
        else:
            return (False, expected_result)
    except Exception as e:
        import traceback
        print(f'\x1b[31m ■ Erro: {e}')
        traceback.print_tb(e.__traceback__)
        return (False, None)
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/shadow_loader.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** find_spec, __init__, exec_module

```python
import os
import ast
import importlib.abc
import importlib.machinery
from doxoade.tools.aegis.shadow_scribe import NexusShadowScribe
class ShadowFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if not fullname.startswith('doxoade') and not os.environ.get('SHADOW_ALL'):
            return None
        origin = importlib.machinery.PathFinder.find_spec(fullname, path)
        if origin and origin.origin and origin.origin.endswith('.py'):
            origin.loader = ShadowLoader(fullname, origin.origin)
            return origin
        return None
class ShadowLoader(importlib.abc.Loader):
    def __init__(self, fullname, path):
        self.fullname = fullname
        self.path = path
    def exec_module(self, module):
        from doxoade.tools.aegis.aegis_utils import restricted_safe_exec
        with open(self.path, 'r', encoding='utf-8', errors='ignore') as f:
            source = f.read()
        tree = ast.parse(source)
        vax = NexusShadowScribe(os.path.basename(self.path))
        vax.visit(tree)
        ast.fix_missing_locations(tree)
        code = compile(tree, self.path, 'exec')
        from doxoade.tools.telemetry_tools.logger import chief_heartbeat
        module.__dict__['chief_heartbeat'] = chief_heartbeat
        restricted_safe_exec(code, module.__dict__)
```

### ⚡ [Hades] `doxoade/tools/vulcan/shadow_runtime.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** is_shadow_enabled, install_shadow_runtime, default, __init__, find_spec, __init__, exec_module

```python
import os
import sys
import ast
import json
import importlib.abc
import importlib.util
import importlib.machinery
try:
    pass  
except Exception as e:
    import sys as exc_sys
    from traceback import print_tb as exc_trace
    _, exc_obj, exc_tb = exc_sys.exc_info()
    exc_trace(exc_tb)
    from doxoade.rescue import activate_protocol
    import traceback
    activate_protocol(traceback.format_exc())
SHADOW_BLACKLIST = {
    'doxoade.tools.aegis',
    'doxoade.tools.vulcan',
    'doxoade.tools.telemetry_tools',
    'doxoade.tools.horus_scribe',
    'doxoade.rescue',
    'doxoade.database',
    'doxoade.tools.filesystem',
    'toml', 'ast', 'inspect',
    'json', 'shutil', 'importlib',
    'click.core', 'click.decorators', 'click.globals', 'click.formatting',
}
_INSTALLED = False
_INSTALLED_SHADOW = False
def is_shadow_enabled(project_root: str) -> bool:
    env_val = os.environ.get('DOXOADE_SHADOW')
    if env_val is not None:
        return env_val == '1'
    try:
        import toml
        toml_path = os.path.join(project_root, 'pyproject.toml')
        if os.path.exists(toml_path):
            config = toml.load(toml_path)
            return config.get('tool', {}).get('doxoade', {}).get('shadow_runtime', True)
    except Exception:
        pass
    return True
class ASTEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, ast.AST):
            return ast.dump(obj)
        if isinstance(obj, type):
            return obj.__name__  
        if hasattr(obj, '__dict__'):
            return str(obj)  
        return super().default(obj)
class ShadowFinder(importlib.abc.MetaPathFinder):
    def __init__(self, project_root):
        self.project_root = project_root
        self._in_progress = set()
    def find_spec(self, fullname, path, target=None):
        if fullname.startswith('doxoade.tools'):
            return None
        if not (fullname.startswith('doxoade.commands') or fullname.startswith('doxoade.API')):
            if not fullname.startswith('doxoade'):
                pass
            else:
                return None
        if fullname in SHADOW_BLACKLIST or fullname in self._in_progress:
            return None
        if not (fullname.startswith('doxoade') or fullname.startswith('commands')):
            return None
        self._in_progress.add(fullname)
        try:
            origin = importlib.machinery.PathFinder.find_spec(fullname, path)
            if origin and origin.origin and origin.origin.endswith('.py'):
                origin.loader = ShadowLoader(fullname, origin.origin)
                return origin
        finally:
            self._in_progress.remove(fullname)
        return None
class ShadowLoader(importlib.abc.Loader):
    def __init__(self, fullname, path):
        self.fullname, self.path = fullname, path
    def exec_module(self, module):
        from doxoade.tools.aegis.aegis_core import nexus_exec
        with open(self.path, 'r', encoding='utf-8', errors='ignore') as f:
            source = f.read()
        module.__dict__.update({
            '__file__': self.path, '__name__': self.fullname,
            '__package__': self.fullname.rpartition('.')[0],
            '__builtins__': __builtins__
        })
        try:
            tree = ast.parse(source, filename=self.path)
            from doxoade.tools.aegis.shadow_scribe import NexusShadowScribe
            vax = NexusShadowScribe(os.path.basename(self.path))
            vax.visit(tree)
            ast.fix_missing_locations(tree)
            code = compile(tree, self.path, 'exec')
            from doxoade.tools.telemetry_tools.logger import chief_heartbeat
            module.__dict__['chief_heartbeat'] = chief_heartbeat
            os.environ['DOXOADE_AUTHORIZED_RUN'] = '1' 
            try:
                nexus_exec(code, module.__dict__)
            finally:
                os.environ['DOXOADE_AUTHORIZED_RUN'] = '0' 
        except Exception:
            os.environ['DOXOADE_AUTHORIZED_RUN'] = '0'
            nexus_exec(source, module.__dict__)
def install_shadow_runtime(project_root):
    global _INSTALLED_SHADOW
    if _INSTALLED_SHADOW: return
    sys.meta_path = [f for f in sys.meta_path if "ShadowFinder" not in str(f)]
    finder_instance = ShadowFinder(project_root)
    pos = 1 if len(sys.meta_path) > 0 else 0
    sys.meta_path.insert(pos, finder_instance)
    _INSTALLED_SHADOW = True
```

### ⚡ [Anúbis] `doxoade/tools/vulcan/simd_compiler.py`
- **Complexity:** 19 | **Status:** stable
- **Functions:** compile_with_simd, enrich_pyx, estimate_gain, get_simd_report, effective_caps, gcc_flags, msvc_flags, cflags, __init__, __enter__, __exit__, __init__, enrich, _inject_nogil_hints, __init__, caps, env_context, enrich_pyx, compile_module, _compile_internal, _compile_subprocess, compile_batch, compile_library
- **⚠️ Technical Debt:** 1 tags, 0 ProDeNov violations

```python
from __future__ import annotations
import os
import re
import shutil
import subprocess
import sys
import textwrap
from dataclasses import dataclass, field
from pathlib import Path
from doxoade.tools.vulcan.cpu_flags import simd_compile_flags
from .simd_detector import SIMDCapabilities, detect as detect_simd
_BEST_TO_CPU_LEVEL: dict[str, str] = {'avx512f': 'AVX512', 'avx2': 'AVX2', 'avx': 'AVX', 'sse4.2': 'SSE4', 'sse4.1': 'SSE4', 'sse2': 'SSE2', 'neon': 'SCALAR', 'none': 'SCALAR'}
@dataclass
class SIMDContext:
    caps: SIMDCapabilities = field(default_factory=detect_simd)
    level_cap: str = 'auto'
    enrich_pyx: bool = True
    verbose: bool = False
    _LEVEL_ORDER = ['none', 'sse2', 'sse4.1', 'sse4.2', 'avx', 'avx2', 'avx512f']
    def effective_caps(self) -> SIMDCapabilities:
        if self.level_cap in ('auto', 'native'):
            return self.caps
        cap_idx = self._LEVEL_ORDER.index(self.level_cap) if self.level_cap in self._LEVEL_ORDER else 99
        from dataclasses import replace
        kwargs = {}
        pairs = [('sse2', 1), ('sse4_1', 2), ('sse4_2', 3), ('avx', 4), ('avx2', 5), ('avx512f', 6)]
        for attr, idx in pairs:
            kwargs[attr] = getattr(self.caps, attr) and idx <= cap_idx
        return replace(self.caps, **kwargs)
    def gcc_flags(self) -> list[str]:
        eff = self.effective_caps()
        if self.level_cap == 'native':
            return eff.native_flags
        return eff.gcc_flags
    def msvc_flags(self) -> list[str]:
        return self.effective_caps().msvc_flags
    def cflags(self) -> list[str]:
        eff = self.effective_caps()
        if self.level_cap == 'native':
            return eff.native_flags
        level_str = _BEST_TO_CPU_LEVEL.get(eff.best, 'SCALAR')
        base: list[str] = list(simd_compile_flags(level_str))
        caps_flags = eff.msvc_flags if os.name == 'nt' else eff.gcc_flags
        seen = set(base)
        for f in caps_flags:
            if f not in seen:
                base.append(f)
                seen.add(f)
        return base
class SIMDEnvironment:
    def __init__(self, ctx: SIMDContext):
        self._ctx = ctx
        self._backup: dict[str, str | None] = {}
    def __enter__(self) -> 'SIMDEnvironment':
        flags = ' '.join(self._ctx.cflags())
        env_keys = ['CFLAGS', 'CXXFLAGS']
        for key in env_keys:
            self._backup[key] = os.environ.get(key)
            existing = os.environ.get(key, '')
            new_val = (existing + ' ' + flags).strip()
            os.environ[key] = new_val
        os.environ['VULCAN_SIMD_LEVEL'] = self._ctx.effective_caps().best
        os.environ['VULCAN_SIMD_FLAGS'] = flags
        return self
    def __exit__(self, *_):
        for key, val in self._backup.items():
            if val is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = val
        os.environ.pop('VULCAN_SIMD_LEVEL', None)
        os.environ.pop('VULCAN_SIMD_FLAGS', None)
class SIMDPyxEnricher:
    _HEADER_TMPL = textwrap.dedent('    
    _REPLACEMENTS = [('\\blist\\b(\\s+\\w+)\\b', 'double[::1]\\1'), ('np\\.ndarray\\s+(\\w+)', 'np.ndarray[np.float64_t, ndim=1] \\1'), ('for\\s+(\\w+)\\s+in\\s+range\\s*\\(\\s*len\\s*\\((\\w+)\\)\\s*\\):', 'for \\1 in range(len(\\2)):  
    def __init__(self, caps: SIMDCapabilities):
        self._caps = caps
    def enrich(self, pyx_path: Path) -> Path:
        try:
            source = pyx_path.read_text(encoding='utf-8', errors='ignore')
        except Exception:
            return pyx_path
        if '[VULCAN-SIMD]' in source:
            return pyx_path
        source = re.sub('^
        flags_str = ' '.join(self._caps.gcc_flags) if os.name != 'nt' else ' '.join(self._caps.msvc_flags)
        header = self._HEADER_TMPL.format(level=self._caps.best, flags=flags_str)
        source = header + source
        for pattern, repl in self._REPLACEMENTS:
            try:
                source = re.sub(pattern, repl, source)
            except Exception:
                pass
        source = self._inject_nogil_hints(source)
        pyx_path.write_text(source, encoding='utf-8')
        return pyx_path
    def _inject_nogil_hints(self, source: str) -> str:
        lines = source.splitlines(keepends=True)
        result = []
        for i, line in enumerate(lines):
            result.append(line)
            if re.match('\\s*(cpdef|cdef)\\s+\\w.*\\(.*\\[.*\\].*\\):', line):
                indent = len(line) - len(line.lstrip())
                result.append(' ' * indent + '    
        return ''.join(result)
@dataclass
class CompileResult:
    module_name: str
    ok: bool
    error: str = ''
    simd_level: str = 'none'
    flags_used: list[str] = field(default_factory=list)
    pyx_enriched: bool = False
    bin_path: str = ''
    duration_ms: int = 0
class SIMDForge:
    def __init__(self, project_root: str | Path, ctx: SIMDContext | None=None):
        self._root = Path(project_root).resolve()
        self._ctx = ctx or SIMDContext()
        self._enricher = SIMDPyxEnricher(self._ctx.effective_caps())
    @property
    def caps(self) -> SIMDCapabilities:
        return self._ctx.effective_caps()
    def env_context(self) -> SIMDEnvironment:
        return SIMDEnvironment(self._ctx)
    def enrich_pyx(self, pyx_path: Path) -> Path:
        if self._ctx.enrich_pyx:
            return self._enricher.enrich(pyx_path)
        return pyx_path
    def compile_module(self, module_name: str, pyx_path: Path, bin_dir: Path | None=None, extra_flags: list[str] | None=None) -> CompileResult:
        import time
        t0 = time.monotonic()
        bin_dir = bin_dir or self._root / '.doxoade' / 'vulcan' / 'bin'
        bin_dir.mkdir(parents=True, exist_ok=True)
        enriched = False
        if self._ctx.enrich_pyx:
            try:
                self.enrich_pyx(pyx_path)
                enriched = True
            except Exception:
                pass
        flags = self.caps.cflags() + (extra_flags or [])
        ok, err = self._compile_internal(module_name, pyx_path, bin_dir, flags)
        if not ok:
            ok, err = self._compile_subprocess(module_name, pyx_path, bin_dir, flags)
        duration = int((time.monotonic() - t0) * 1000)
        ext = '.pyd' if os.name == 'nt' else '.so'
        candidates = list(bin_dir.glob(f'*{module_name}*{ext}'))
        bin_path = str(candidates[0]) if candidates else ''
        return CompileResult(module_name=module_name, ok=ok, error=err, simd_level=self.caps.best, flags_used=flags, pyx_enriched=enriched, bin_path=bin_path, duration_ms=duration)
    def _compile_internal(self, module_name: str, pyx_path: Path, bin_dir: Path, flags: list[str]) -> tuple[bool, str]:
        try:
            from .hybrid_forge import HybridIgnite
            ignite = HybridIgnite(str(self._root))
            with SIMDEnvironment(self._ctx):
                ok, err = ignite._compile(module_name)
            return (ok, str(err) if err else '')
        except Exception as e:
            return (False, str(e))
    def _compile_subprocess(self, module_name: str, pyx_path: Path, bin_dir: Path, flags: list[str]) -> tuple[bool, str]:
        try:
            import tempfile
            setup_content = textwrap.dedent(f'            from setuptools import setup, Extension\n            from Cython.Build import cythonize\n            import os\n\n            extra = {flags!r}\n            ext = Extension(\n                name="{module_name}",\n                sources=[r"{pyx_path}"],\n                extra_compile_args=extra,\n                extra_link_args=[],\n            )\n            setup(\n                name="{module_name}",\n                ext_modules=cythonize(\n                    [ext],\n                    compiler_directives={self.caps.cython_directives!r},\n                    quiet=True,\n                ),\n                script_args=["build_ext", "--inplace",\n                             "--build-lib", r"{bin_dir}"],\n            )\n            ')
            with tempfile.TemporaryDirectory() as tmp:
                setup_py = Path(tmp) / 'setup.py'
                setup_py.write_text(setup_content, encoding='utf-8')
                env = os.environ.copy()
                env['CFLAGS'] = ' '.join(flags)
                proc = subprocess.run([sys.executable, str(setup_py)], capture_output=True, text=True, timeout=120, cwd=str(pyx_path.parent), env=env)
                if proc.returncode != 0:
                    return (False, (proc.stderr or proc.stdout)[-500:])
                ext_suffix = '.pyd' if os.name == 'nt' else '.so'
                for built in Path(pyx_path.parent).glob(f'*{module_name}*{ext_suffix}'):
                    dest = bin_dir / built.name
                    shutil.copy2(built, dest)
                    return (True, '')
            return (False, 'binário não encontrado após compilação')
        except Exception as e:
            return (False, str(e))
    def compile_batch(self, targets: list[tuple[str, Path]], bin_dir: Path | None=None, max_workers: int | None=None) -> list[CompileResult]:
        from concurrent.futures import ThreadPoolExecutor, as_completed
        workers = max_workers or min(8, os.cpu_count() or 2)
        results: list[CompileResult] = []
        with SIMDEnvironment(self._ctx):
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = {pool.submit(self.compile_module, name, path, bin_dir): name for name, path in targets}
                for fut in as_completed(futures):
                    try:
                        results.append(fut.result())
                    except Exception as e:
                        name = futures[fut]
                        results.append(CompileResult(module_name=name, ok=False, error=str(e)))
        return results
    def compile_library(self, lib_name: str) -> tuple[bool, str]:
        try:
            from .lib_forge import LibForge
            forge = LibForge(str(self._root))
            with SIMDEnvironment(self._ctx):
                ok, msg = forge.compile_library(lib_name)
            simd_tag = f' [SIMD:{self.caps.best}]'
            return (ok, msg + (simd_tag if ok else ''))
        except Exception as e:
            return (False, str(e))
def compile_with_simd(module_path: str | Path, project_root: str | Path, level_cap: str='auto', enrich: bool=True) -> tuple[bool, str]:
    path = Path(module_path).resolve()
    forge = SIMDForge(project_root, SIMDContext(level_cap=level_cap, enrich_pyx=enrich))
    result = forge.compile_module(path.stem, path)
    return (result.ok, result.error or f'OK [SIMD:{result.simd_level}]')
def enrich_pyx(pyx_path: Path, caps: SIMDCapabilities | None=None) -> Path:
    caps = caps or detect_simd()
    enricher = SIMDPyxEnricher(caps)
    return enricher.enrich(pyx_path)
def estimate_gain(caps: SIMDCapabilities | None=None) -> str:
    caps = caps or detect_simd()
    gains = {'avx512f': '30–60% em operações vetorizadas (512-bit lanes)', 'avx2': '20–45% em operações vetorizadas (256-bit lanes)', 'avx': '15–30% em operações vetorizadas (256-bit float)', 'sse4.2': '10–20% em operações escalares e comparação de strings', 'sse4.1': '8–15% em operações de ponto flutuante', 'sse2': '5–10% vs código escalar base', 'neon': '20–40% em operações vetorizadas ARM (128-bit)', 'none': '0% — nenhuma extensão vetorial disponível'}
    return gains.get(caps.best, 'ganho desconhecido')
def get_simd_report(caps: SIMDCapabilities | None=None) -> dict:
    caps = caps or detect_simd()
    return {**caps.to_dict(), 'estimated_gain': estimate_gain(caps), 'cython_directives': caps.cython_directives, 'define_macros': caps.define_macros}
```

### ⚡ [Hades] `doxoade/tools/vulcan/simd_detector.py`
- **Complexity:** 94 | **Status:** stable
- **Functions:** _detect_cpuinfo, _detect_proc_cpuinfo, _cpuid, _detect_cpuid, _detect_windows_kernel32, _cpuid_windows_inline, _cpuid_via_c_probe, _cpuid_via_model_string, _get_cpu_model_name, _detect_gcc_march_flags, _windows_cpu_vendor, _detect_sysctl, _detect_fallback, detect, _refine_via_model_string, invalidate_cache, best, level, gcc_flags, native_flags, msvc_flags, cflags, cython_directives, define_macros, to_dict, __str__, pf, sysctl_bool

```python
from __future__ import annotations
import os
import platform
import sys
from dataclasses import dataclass
from functools import lru_cache
@dataclass(frozen=True)
class SIMDCapabilities:
    mmx: bool = False
    sse: bool = False
    sse2: bool = False
    sse3: bool = False
    ssse3: bool = False
    sse4_1: bool = False
    sse4_2: bool = False
    avx: bool = False
    avx2: bool = False
    avx512f: bool = False
    fma: bool = False
    bmi1: bool = False
    bmi2: bool = False
    popcnt: bool = False
    neon: bool = False
    sve: bool = False
    arch: str = 'unknown'
    vendor: str = 'unknown'
    @property
    def best(self) -> str:
        if self.avx512f:
            return 'avx512f'
        if self.avx2:
            return 'avx2'
        if self.avx:
            return 'avx'
        if self.sse4_2:
            return 'sse4.2'
        if self.sse4_1:
            return 'sse4.1'
        if self.sse2:
            return 'sse2'
        if self.neon:
            return 'neon'
        return 'none'
    @property
    def level(self) -> int:
        _map = {'avx512f': 6, 'avx2': 5, 'avx': 4, 'sse4.2': 3, 'sse4.1': 2, 'sse2': 1, 'neon': 1}
        return _map.get(self.best, 0)
    @property
    def gcc_flags(self) -> list[str]:
        flags = ['-O3', '-funroll-loops']
        if self.avx512f:
            flags += ['-mavx512f', '-mavx512cd', '-mfma', '-mavx2']
        elif self.avx2:
            flags += ['-mavx2', '-mfma']
        elif self.avx:
            flags.append('-mavx')
        elif self.sse4_2:
            flags += ['-msse4.2', '-msse4.1']
        elif self.sse4_1:
            flags.append('-msse4.1')
        elif self.sse2:
            flags.append('-msse2')
        if self.fma and (not self.avx2):
            flags.append('-mfma')
        if self.bmi2:
            flags.append('-mbmi2')
        if self.bmi1 and (not self.bmi2):
            flags.append('-mbmi')
        if self.popcnt:
            flags.append('-mpopcnt')
        if self.neon:
            flags += ['-mfpu=neon', '-mfloat-abi=hard']
        return flags
    @property
    def native_flags(self) -> list[str]:
        return ['-O3', '-march=native', '-funroll-loops', '-ffast-math']
    @property
    def msvc_flags(self) -> list[str]:
        flags = ['/O2', '/GL', '/Gy']
        if self.avx512f:
            flags.append('/arch:AVX512')
        elif self.avx2:
            flags.append('/arch:AVX2')
        elif self.avx:
            flags.append('/arch:AVX')
        elif self.sse2:
            flags.append('/arch:SSE2')
        return flags
    @property
    def cflags(self) -> list[str]:
        if os.name == 'nt':
            return self.msvc_flags
        return self.gcc_flags
    @property
    def cython_directives(self) -> dict:
        base = {'boundscheck': False, 'wraparound': False, 'cdivision': True, 'nonecheck': False, 'language_level': 3}
        if self.level >= 4:
            base['initializedcheck'] = False
            base['overflowcheck'] = False
        return base
    @property
    def define_macros(self) -> list[tuple[str, str | None]]:
        macros: list[tuple] = []
        if self.sse2:
            macros.append(('VULCAN_HAS_SSE2', None))
        if self.avx:
            macros.append(('VULCAN_HAS_AVX', None))
        if self.avx2:
            macros.append(('VULCAN_HAS_AVX2', None))
        if self.avx512f:
            macros.append(('VULCAN_HAS_AVX512F', None))
        if self.fma:
            macros.append(('VULCAN_HAS_FMA', None))
        if self.neon:
            macros.append(('VULCAN_HAS_NEON', None))
        return macros
    def to_dict(self) -> dict:
        return {'arch': self.arch, 'vendor': self.vendor, 'best': self.best, 'level': self.level, 'flags': {'sse2': self.sse2, 'sse4_1': self.sse4_1, 'sse4_2': self.sse4_2, 'avx': self.avx, 'avx2': self.avx2, 'avx512f': self.avx512f, 'fma': self.fma, 'bmi1': self.bmi1, 'bmi2': self.bmi2, 'neon': self.neon}, 'gcc_flags': self.gcc_flags, 'msvc_flags': self.msvc_flags}
    def __str__(self) -> str:
        active = [k for k, v in self.to_dict()['flags'].items() if v]
        return f"SIMDCapabilities(arch={self.arch}, best={self.best}, active=[{', '.join(active)}])"
def _detect_cpuinfo() -> SIMDCapabilities | None:
    try:
        import cpuinfo
        info = cpuinfo.get_cpu_info()
        flags_raw = set(info.get('flags', []))
        return SIMDCapabilities(mmx='mmx' in flags_raw, sse='sse' in flags_raw, sse2='sse2' in flags_raw, sse3='sse3' in flags_raw, ssse3='ssse3' in flags_raw, sse4_1='sse4_1' in flags_raw, sse4_2='sse4_2' in flags_raw, avx='avx' in flags_raw, avx2='avx2' in flags_raw, avx512f='avx512f' in flags_raw, fma='fma' in flags_raw, bmi1='bmi1' in flags_raw, bmi2='bmi2' in flags_raw, popcnt='popcnt' in flags_raw, neon='neon' in flags_raw, arch=info.get('arch_string_raw', platform.machine()), vendor=info.get('vendor_id_raw', ''))
    except Exception:
        return None
def _detect_proc_cpuinfo() -> SIMDCapabilities | None:
    if sys.platform not in ('linux', 'linux2'):
        return None
    try:
        with open('/proc/cpuinfo', 'r', encoding='utf-8', errors='ignore') as fh:
            text = fh.read().lower()
        flags_set: set[str] = set()
        vendor = ''
        for line in text.splitlines():
            if line.startswith('flags'):
                parts = line.split(':', 1)
                if len(parts) == 2:
                    flags_set.update(parts[1].split())
            elif line.startswith('vendor_id'):
                parts = line.split(':', 1)
                vendor = parts[1].strip() if len(parts) == 2 else ''
        if not flags_set:
            return None
        return SIMDCapabilities(mmx='mmx' in flags_set, sse='sse' in flags_set, sse2='sse2' in flags_set, sse3='sse3' in flags_set or 'pni' in flags_set, ssse3='ssse3' in flags_set, sse4_1='sse4_1' in flags_set, sse4_2='sse4_2' in flags_set, avx='avx' in flags_set, avx2='avx2' in flags_set, avx512f='avx512f' in flags_set, fma='fma' in flags_set, bmi1='bmi1' in flags_set, bmi2='bmi2' in flags_set, popcnt='popcnt' in flags_set, neon='neon' in flags_set, arch=platform.machine(), vendor=vendor)
    except Exception:
        return None
def _cpuid(leaf: int, subleaf: int=0) -> tuple[int, int, int, int]:
    import ctypes, ctypes.util
    machine = platform.machine().lower()
    if machine not in ('x86_64', 'amd64', 'i386', 'i686'):
        return (0, 0, 0, 0)
    try:
        import ctypes.util
        libc_name = ctypes.util.find_library('c')
        if not libc_name:
            return (0, 0, 0, 0)
        raise NotImplementedError('inline cpuid skipped — usar /proc/cpuinfo')
    except Exception:
        return (0, 0, 0, 0)
def _detect_cpuid() -> SIMDCapabilities | None:
    try:
        import subprocess, tempfile, textwrap
        probe_src = textwrap.dedent('\n        
        machine = platform.machine().lower()
        if machine not in ('x86_64', 'amd64', 'i386', 'i686'):
            return None
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, 'probe_simd.c')
            exe = os.path.join(tmp, 'probe_simd' + ('.exe' if os.name == 'nt' else ''))
            with open(src, 'w') as fh:
                fh.write(probe_src)
            compiler = 'cl' if os.name == 'nt' else 'gcc'
            compile_args = [compiler, src, f'/Fe{exe}', '/nologo'] if os.name == 'nt' else [compiler, src, '-o', exe, '-O0']
            r = subprocess.run(compile_args, capture_output=True, timeout=15)
            if r.returncode != 0:
                return None
            r2 = subprocess.run([exe], capture_output=True, text=True, timeout=5)
            if r2.returncode != 0:
                return None
            flags: dict[str, bool] = {}
            for line in r2.stdout.splitlines():
                k, _, v = line.partition('=')
                flags[k.strip()] = v.strip() == '1'
        return SIMDCapabilities(sse2=flags.get('sse2', False), sse4_1=flags.get('sse4_1', False), sse4_2=flags.get('sse4_2', False), avx=flags.get('avx', False), avx2=flags.get('avx2', False), avx512f=flags.get('avx512f', False), fma=flags.get('fma', False), bmi1=flags.get('bmi1', False), bmi2=flags.get('bmi2', False), popcnt=flags.get('popcnt', False), arch=platform.machine())
    except Exception:
        return None
def _detect_windows_kernel32() -> SIMDCapabilities | None:
    if os.name != 'nt':
        return None
    try:
        import ctypes
        k32 = ctypes.windll.kernel32
        _pf = k32.IsProcessorFeaturePresent
        _pf.restype = ctypes.c_bool
        _pf.argtypes = [ctypes.c_uint]
        def pf(n: int) -> bool:
            try:
                return bool(_pf(n))
            except Exception:
                return False
        sse2 = pf(10)
        sse4_1 = pf(37)
        sse4_2 = pf(38)
        if not sse2:
            return None
        avx, avx2, avx512f, fma, bmi1, bmi2, popcnt = _cpuid_windows_inline()
        if avx is None:
            avx = pf(39)
            avx2 = pf(40)
            avx512f = pf(44)
            fma = avx2
            bmi1 = avx2
            bmi2 = avx2
            popcnt = sse4_2
        _gcc = _detect_gcc_march_flags()
        if _gcc:
            fma = _gcc.get('fma', fma)
            bmi1 = _gcc.get('bmi', bmi1)
            bmi2 = _gcc.get('bmi2', bmi2)
        vendor = _windows_cpu_vendor()
        return SIMDCapabilities(sse2=sse2, sse4_1=sse4_1, sse4_2=sse4_2, avx=avx or False, avx2=avx2 or False, avx512f=avx512f or False, fma=fma or False, bmi1=bmi1 or False, bmi2=bmi2 or False, popcnt=popcnt or sse4_2, arch=platform.machine(), vendor=vendor)
    except Exception:
        return None
def _cpuid_windows_inline() -> tuple:
    result = _cpuid_via_c_probe()
    if result[0] is not None:
        return result
    return _cpuid_via_model_string()
def _cpuid_via_c_probe() -> tuple:
    import subprocess, tempfile, shutil, os
    PROBE_SRC = '\n
    compilers = []
    if shutil.which('gcc'):
        compilers.append(('gcc', ['gcc', '-O1', '{src}', '-o', '{exe}']))
    if shutil.which('x86_64-w64-mingw32-gcc'):
        compilers.append(('mingw64', ['x86_64-w64-mingw32-gcc', '-O1', '{src}', '-o', '{exe}']))
    if shutil.which('cl'):
        compilers.append(('msvc', ['cl', '/nologo', '/O1', '{src}', '/Fe{exe}']))
    if not compilers:
        return (None,) * 7
    try:
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, 'cpuid_probe.c')
            exe = os.path.join(tmp, 'cpuid_probe.exe')
            with open(src, 'w') as fh:
                fh.write(PROBE_SRC)
            compiled = False
            last_err = ''
            for name, cmd_tmpl in compilers:
                cmd = [part.replace('{src}', src).replace('{exe}', exe) for part in cmd_tmpl]
                try:
                    r = subprocess.run(cmd, capture_output=True, timeout=20, cwd=tmp)
                    if r.returncode == 0 and os.path.exists(exe):
                        compiled = True
                        break
                    last_err = (r.stderr or r.stdout or b'').decode('utf-8', errors='ignore')
                except Exception as e:
                    last_err = str(e)
            if not compiled:
                return (None,) * 7
            r2 = subprocess.run([exe], capture_output=True, text=True, timeout=5)
            if r2.returncode != 0:
                return (None,) * 7
            flags: dict[str, bool] = {}
            for line in r2.stdout.splitlines():
                k, _, v = line.partition('=')
                flags[k.strip()] = v.strip() == '1'
            if not flags:
                return (None,) * 7
            return (flags.get('avx', None), flags.get('avx2', None), flags.get('avx512f', None), flags.get('fma', None), flags.get('bmi1', None), flags.get('bmi2', None), flags.get('popcnt', None))
    except Exception:
        return (None,) * 7
def _cpuid_via_model_string() -> tuple:
    name = _get_cpu_model_name()
    if not name:
        return (None,) * 7
    name = name.lower()
    import re
    intel_match = re.search('i[3579]-(\\d{4,5}[a-z]*)', name)
    if intel_match:
        model_str = intel_match.group(1)
        digits = re.match('(\\d+)', model_str).group(1)
        if len(digits) == 5:
            gen = int(digits[:2])
        else:
            gen = int(digits[0])
        if gen >= 12:
            return (True, True, False, True, True, True, True)
        if gen == 11:
            return (True, True, True, True, True, True, True)
        if gen >= 8:
            return (True, True, False, True, True, True, True)
        if gen >= 6:
            return (True, True, False, True, True, True, True)
        if gen >= 4:
            return (True, True, False, True, True, True, True)
        if gen >= 2:
            return (True, False, False, False, False, False, True)
    if 'xeon' in name:
        if re.search('(platinum|gold|silver|bronze)\\s*\\d{4}', name):
            return (True, True, True, True, True, True, True)
        if re.search('e[57]-\\d{4}\\s*v[4-9]', name):
            return (True, True, False, True, True, True, True)
        if re.search('e[57]-\\d{4}\\s*v3', name):
            return (True, True, False, True, True, True, True)
        return (True, False, False, False, False, False, True)
    if 'ultra' in name and 'core' in name:
        return (True, True, False, True, True, True, True)
    if any((x in name for x in ('ryzen', 'threadripper', 'epyc'))):
        zen4 = bool(re.search('ryzen\\s*[579]\\s*[789]\\d{3}', name)) or 'zen 4' in name
        return (True, True, zen4, True, True, True, True)
    if re.search('amd\\s*fx', name):
        return (True, False, False, False, False, False, True)
    if 'intel' in name and 'avx' in name:
        has_avx2 = 'avx2' in name
        return (True, has_avx2, False, has_avx2, has_avx2, has_avx2, True)
    return (None,) * 7
def _get_cpu_model_name() -> str:
    if os.name == 'nt':
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 'HARDWARE\\DESCRIPTION\\System\\CentralProcessor\\0')
            name, _ = winreg.QueryValueEx(key, 'ProcessorNameString')
            winreg.CloseKey(key)
            return str(name).strip()
        except Exception:
            pass
    try:
        with open('/proc/cpuinfo', 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if line.startswith('model name'):
                    return line.split(':', 1)[1].strip()
    except Exception:
        pass
    return platform.processor()
def _detect_gcc_march_flags() -> dict | None:
    import shutil, subprocess
    if not shutil.which('gcc'):
        return None
    try:
        r = subprocess.run(['gcc', '-march=native', '-Q', '--help=target'], capture_output=True, text=True, timeout=8)
        if r.returncode != 0:
            return None
        result: dict[str, bool] = {}
        for line in r.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) >= 2:
                flag = parts[0].lstrip('-')
                val = parts[-1]
                result[flag] = val == '[enabled]'
        return result if result else None
    except Exception:
        return None
def _windows_cpu_vendor() -> str:
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 'HARDWARE\\DESCRIPTION\\System\\CentralProcessor\\0')
        vendor, _ = winreg.QueryValueEx(key, 'VendorIdentifier')
        winreg.CloseKey(key)
        return str(vendor)
    except Exception:
        return 'unknown'
def _detect_sysctl() -> SIMDCapabilities | None:
    if sys.platform != 'darwin':
        return None
    try:
        import subprocess
        def sysctl_bool(key: str) -> bool:
            try:
                r = subprocess.run(['sysctl', '-n', key], capture_output=True, text=True, timeout=3)
                return r.stdout.strip() == '1'
            except Exception:
                return False
        machine = platform.machine().lower()
        if machine == 'arm64':
            return SIMDCapabilities(neon=True, arch='arm64', vendor='Apple')
        return SIMDCapabilities(sse2=sysctl_bool('hw.optional.sse2'), sse4_1=sysctl_bool('hw.optional.sse4_1'), sse4_2=sysctl_bool('hw.optional.sse4_2'), avx=sysctl_bool('hw.optional.avx1_0'), avx2=sysctl_bool('hw.optional.avx2_0'), avx512f=sysctl_bool('hw.optional.avx512f'), fma=sysctl_bool('hw.optional.fma'), arch=platform.machine(), vendor='Intel')
    except Exception:
        return None
def _detect_fallback() -> SIMDCapabilities:
    machine = platform.machine().lower()
    if machine in ('x86_64', 'amd64'):
        return SIMDCapabilities(sse2=True, arch=machine, vendor='unknown')
    if machine in ('aarch64', 'arm64'):
        return SIMDCapabilities(neon=True, arch=machine, vendor='unknown')
    if machine.startswith('arm'):
        return SIMDCapabilities(arch=machine, vendor='unknown')
    return SIMDCapabilities(arch=machine, vendor='unknown')
@lru_cache(maxsize=1)
def detect() -> SIMDCapabilities:
    strategies = [('py-cpuinfo', _detect_cpuinfo), ('/proc/cpuinfo', _detect_proc_cpuinfo), ('kernel32', _detect_windows_kernel32), ('sysctl', _detect_sysctl), ('cpuid-probe', _detect_cpuid)]
    candidates: list[SIMDCapabilities] = []
    for name, fn in strategies:
        try:
            caps = fn()
            if caps is not None:
                candidates.append(caps)
        except Exception:
            continue
    if not candidates:
        return _detect_fallback()
    best = max(candidates, key=lambda c: c.level)
    if best.level <= 3 and platform.machine().lower() in ('x86_64', 'amd64'):
        refined = _refine_via_model_string(best)
        if refined.level > best.level:
            best = refined
    return best
def _refine_via_model_string(base: SIMDCapabilities) -> SIMDCapabilities:
    try:
        inferred = _cpuid_via_model_string()
        avx, avx2, avx512f, fma, bmi1, bmi2, popcnt = inferred
        if avx is None:
            return base
        from dataclasses import replace
        return replace(base, avx=avx or base.avx, avx2=avx2 or base.avx2, avx512f=avx512f or base.avx512f, fma=fma or base.fma, bmi1=bmi1 or base.bmi1, bmi2=bmi2 or base.bmi2, popcnt=popcnt or base.popcnt)
    except Exception:
        return base
def invalidate_cache() -> None:
    detect.cache_clear()
if __name__ == '__main__':
    import json
    caps = detect()
    print(json.dumps(caps.to_dict(), indent=2))
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/site_packages.py`
- **Complexity:** 22 | **Status:** stable
- **Functions:** _find_active_venv_site_packages, ensure_venv_in_syspath, site_packages_dirs_for_listing, _sp_from_venv_root

```python
from __future__ import annotations
import os
import site
import sys
from pathlib import Path
_VENV_NAMES = ('venv', 'Venv', '.venv', 'env', 'Env')
def _find_active_venv_site_packages() -> list[str]:
    from pathlib import Path as _P
    def _sp_from_venv_root(venv_root: _P) -> list[str]:
        result: list[str] = []
        win_sp = venv_root / 'Lib' / 'site-packages'
        if win_sp.is_dir():
            result.append(str(win_sp))
        lib = venv_root / 'lib'
        if lib.is_dir():
            for p in sorted(lib.glob('python*/site-packages')):
                if p.is_dir():
                    result.append(str(p))
        return result
    venv_env = os.environ.get('VIRTUAL_ENV')
    if venv_env:
        venv_path = _P(venv_env)
        if venv_path.is_dir():
            dirs = _sp_from_venv_root(venv_path)
            if dirs:
                return dirs
    search_start = _P(os.getcwd())
    current = search_start
    for _ in range(6):
        for venv_name in _VENV_NAMES:
            candidate = current / venv_name
            if candidate.is_dir():
                dirs = _sp_from_venv_root(candidate)
                if dirs:
                    return dirs
        parent = current.parent
        if parent == current:
            break
        current = parent
    return []
    'Retorna os diretórios site-packages do venv dado.'
    dirs: list[str] = []
    venv_path = Path(venv)
    win_site = venv_path / 'Lib' / 'site-packages'
    if win_site.is_dir():
        dirs.append(str(win_site))
    lib_path = venv_path / 'lib'
    if lib_path.is_dir():
        for p in sorted(lib_path.glob('python*/site-packages')):
            if p.is_dir():
                dirs.append(str(p))
    return dirs
def ensure_venv_in_syspath() -> list[str]:
    injected: list[str] = []
    for d in _find_active_venv_site_packages():
        if d not in sys.path:
            sys.path.insert(0, d)
            injected.append(d)
    return injected
_INJECTED_AT_IMPORT = ensure_venv_in_syspath()
def site_packages_dirs_for_listing() -> list[str]:
    dirs = _find_active_venv_site_packages()
    if dirs:
        return dirs
    try:
        dirs.extend(site.getsitepackages())
    except AttributeError:
        pass
    try:
        user_sp = site.getusersitepackages()
        if user_sp:
            dirs.append(user_sp)
    except AttributeError:
        pass
    for p in sys.path:
        if 'site-packages' in p or 'dist-packages' in p:
            dirs.append(p)
    seen: set[str] = set()
    return [d for d in dirs if d and (not (d in seen or seen.add(d)))]
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/template_manager.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** __init__, get_template, list_versions, rollback_stub

```python
from pathlib import Path
class StubVault:
    def __init__(self):
        self.vault_dir = Path(__file__).resolve().parent.parent / "templates" / "vulcan"
    def get_template(self, version: str = "latest") -> str:
        target = self.vault_dir / f"embedded_{version}.py"
        if not target.exists():
            raise FileNotFoundError(f"Template versão '{version}' não encontrado no cofre.")
        return target.read_text(encoding="utf-8")
    def list_versions(self) -> list:
        if not self.vault_dir.exists():
            return []
        versions = []
        for f in self.vault_dir.glob("embedded_*.py"):
            versions.append(f.stem.replace("embedded_", ""))
        return sorted(versions)
    def rollback_stub(self, project_root: Path, target_version: str):
        vulcan_dir = project_root / ".doxoade" / "vulcan"
        stub_path = vulcan_dir / "vulcan_embedded.py"
        if not vulcan_dir.exists():
            raise FileNotFoundError(f"O projeto '{project_root.name}' não possui o motor Vulcan ativo.")
        old_code = self.get_template(target_version)
        stub_path.write_text(old_code, encoding="utf-8")
        return stub_path
```

### ⚡ [Dionísio] `doxoade/tools/vulcan/vulcan_safe_loader.py`
- **Complexity:** 6 | **Status:** stable
- **Functions:** __init__, exec_module, _iter_python_tiers, _find_opt_py, __init__, create_module, exec_module

```python
from __future__ import annotations
import importlib.machinery
import importlib.util
import os
import sys
import importlib.abc
from pathlib import Path
from typing import Optional
class SafeExtensionLoader(importlib.machinery.ExtensionFileLoader):
    def __init__(self, fullname: str, path: str, py_fallback: Optional[str]=None):
        super().__init__(fullname, path)
        self._py_fallback = py_fallback
    def exec_module(self, module) -> None:
        _t1: Optional[Exception] = None
        try:
            return super().exec_module(module)
        except Exception as _e:
            _t1 = _e
            sys.modules.pop(module.__name__, None)
        if not self._py_fallback or not os.path.exists(self._py_fallback):
            raise ImportError(f"[Vulcan] Tier 1 falhou e sem fallback .py para '{module.__name__}'. Erro original: {_t1}") from _t1
        for _, py_path in self._iter_python_tiers():
            if not py_path or not os.path.exists(py_path):
                continue
            try:
                spec = importlib.util.spec_from_file_location(module.__name__, py_path)
                if not spec or not spec.loader:
                    continue
                py_mod = importlib.util.module_from_spec(spec)
                sys.modules[module.__name__] = py_mod
                spec.loader.exec_module(py_mod)
                module.__dict__.update(py_mod.__dict__)
                return
            except Exception:
                sys.modules.pop(module.__name__, None)
                continue
        raise ImportError(f"[Vulcan] Todos os 3 tiers falharam para '{module.__name__}'. Verifique o módulo ou execute 'doxoade vulcan doctor'.") from _t1
    def _iter_python_tiers(self):
        opt = self._find_opt_py(self._py_fallback)
        yield ('tier2:opt', opt)
        yield ('tier3:pure', self._py_fallback)
    @staticmethod
    def _find_opt_py(py_fallback: str) -> Optional[str]:
        try:
            from doxoade.tools.vulcan.opt_cache import find_opt_py, find_project_root_for
            src = Path(py_fallback)
            root = find_project_root_for(src)
            if not root:
                return None
            result = find_opt_py(root, src)
            return str(result) if result else None
        except Exception:
            return None
class HBC6BridgeLoader(importlib.abc.Loader):
    def __init__(self, fullname: str, hbc6_path: str, gd_path: str):
        self.fullname = fullname
        self.hbc6_path = hbc6_path
        self.gd_path = gd_path
    def create_module(self, spec):
        return None
    def exec_module(self, module):
        module.__file__ = self.hbc6_path
        module.__loader__ = self
        try:
            from doxoade.tools.hermes_systems.native.hermes_bridge import load_module
            code_obj = load_module(self.hbc6_path, self.gd_path)
            if code_obj is None:
                raise ImportError("Motor C retornou NULL (HBC6 inválido)")
            from doxoade.tools.aegis.aegis_core import nexus_exec
            nexus_exec(code_obj, module.__dict__)
        except Exception as e:
            raise ImportError(f"[Vulcan Tier 0] Falha no Motor C (HBC6) para {self.fullname}: {e}")
```
