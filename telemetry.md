# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-11T20:17:20.852320+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 15
- **Files in Report:** 15
- **Avg Complexity:** 29.27
- **Debt Tags:** 0
- **Graph Edges:** 0 (Depth: 1)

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

### ⚡ [Dionísio] `doxoade/commands/telemetry_systems/Blitzplan_Shadow_Telemetry_v1.md`
- **Complexity:** 9 | **Status:** stable_md
- **Functions:** 📋 BLITZPLAN — Integração do Shadow Profiling & Chrono-Matrix no Ecossistema Doxoade, 1. Requisição & Diagnóstico Forense (W5H — ProDeNov §1.1), 2. Matriz de Contingência (Planos A, B e C — ProDeNov §1.2.1), 3. Arquitetura dos Arquivos & Limites (ProDeNov §2.1), 4. Tasklist de Implementação & Checklist de Regressão (ProDeNov §1.2 e §1.3), Fase 1: Fundação do Módulo, Fase 2: Roteamento CLI & Orquestração, Fase 3: Checklist de Teste e Anti-Regressão

````markdown
# 📋 BLITZPLAN — Integração do Shadow Profiling & Chrono-Matrix no Ecossistema Doxoade
**Documento:** `doxoade/docs/Protocols/Blitzplan_Shadow_Telemetry_v1.md`  
**Conformidade:** `ProDeNov.md` (Itens 1.0 a 1.4, 2.1, 5.6 e 6.1)  
**Subsistemas:** `Horus` (Observabilidade) / `Apolo` (UI/UX) / `Hades` (Persistência) / `Zeus` (CLI)  
**Data:** 25/09/2026 — 03:57 AM BRT  
---
## 1. Requisição & Diagnóstico Forense (W5H — ProDeNov §1.1)
| Pergunta | Definição do Projeto |
| :--- | :--- |
| **O quê? (What)** | Promover o protótipo de **Shadow Timeline Profiler** validado em `consult` para o núcleo do Doxoade, integrando-o ao pacote recém-estruturado `telemetry_systems` e viabilizando inspeção temporal para qualquer comando do sistema. |
| **Onde? (Where)** | `doxoade/commands/telemetry_systems/` (como motor central `shadow_matrix.py`), com pontes em `doxoade/cli.py` e no comando `telemetry`. |
| **Quem? (Who)** | Subsistemas **Horus** (amostragem multi-thread 200Hz), **Apolo** (densidade visual CP437 `░▒▓█`), e **Hades** (armazenamento NSR em `.doxoade/shadow_profiling/`). |
| **Quando? (When)** | Disparado sob demanda com a flag global `--shadow-prof` / `-P` em qualquer comando, ou inspecionado retroativamente com `doxoade telemetry --matrix`. |
| **Quanto? (Cost/Impact)** | ~5ms de intervalo de tick; <0.8% de overhead de CPU durante o tracking; retenção circular de dumps para não acumular mais de 10MB no disco. |
| **Por quê? (Why)** | O Doxoade cresceu e 87.9% da memória é consumida no boot de subsistemas legados. É indispensável quantificar **onde e quando** ocorre a retenção de memória e a saturação de I/O para orientar o *Lazy Loading* e o particionamento de processos. |
| **Consequências?** | Capacidade de engenharia de ponta: decisões de arquitetura e refatoração passam a ser embasadas em métricas temporais reais (CPU Normalizado, Memória Tripartite e Throughput de I/O de Disco em KB/s). |
---
## 2. Matriz de Contingência (Planos A, B e C — ProDeNov §1.2.1)
* **Plano A (Principal — Adotado):**
  * Centralizar o motor em `doxoade/commands/telemetry_systems/shadow_matrix.py`.
  * Atualizar o `telemetry.py` para ler os arquivos `.json` de `.doxoade/shadow_profiling/` quando invocado com `--matrix` ou `--timeline`.
  * Criar o comando orquestrador `doxoade profile <comando> [args]` (ex: `doxoade profile check`, `doxoade profile consult index`), que executa o comando filho encapsulado no profiler sem poluir a sintaxe dos módulos individuais.
* **Plano B (Intermediário — Fallback):**
  * Caso subprocessos ou comandos que utilizam `sys.exit()` impeçam a coleta final no mesmo processo, o `ShadowProfiler` captura o encerramento via `atexit` / `sys.unraisablehook` e força o flush do dump antes da terminação do interpretador.
* **Plano C (Degradação Graciosa):**
  * Se o ambiente de execução não possuir a biblioteca `psutil` instalada (ex.: em containers mínimos ou Android/Termux puro), o profiler degrada suavemente para medições internas via `tracemalloc`, `os.times()` e `time.perf_counter()`, mantendo o HUD funcional sem quebrar o CLI.
---
## 3. Arquitetura dos Arquivos & Limites (ProDeNov §2.1)
```
doxoade/commands/telemetry_systems/
├── __init__.py               # Manifesto do pacote
├── telemetry.py              # CLI do comando 'telemetry' (suporte a --matrix/--timeline)
├── telemetry_io.py           # Renderizador legado e visualizador do histórico DB
├── telemetry_utils.py        # Agregadores analíticos e cálculo de gargalos
├── shadow_matrix.py          # 🆕 O Motor Central: 200Hz Multi-thread, CP437, RAM Tripartite, I/O KB/s
└── cmd_profile.py            # 🆕 Comando Zeus 'doxoade profile <cmd>'
```
*Todos os arquivos respeitam o limite de 50KB por módulo, utilizam caminhos relativos no cabeçalho e importação segura de bibliotecas.*
---
## 4. Tasklist de Implementação & Checklist de Regressão (ProDeNov §1.2 e §1.3)
### Fase 1: Fundação do Módulo
- [ ] **T1.1:** Criar `doxoade/commands/telemetry_systems/shadow_matrix.py` (migração e aprimoramento do laboratório `consult`).
- [ ] **T1.2:** Implementar política de retenção / expurgo circular (manter no máximo os últimos 20 dumps para proteger o disco).
- [ ] **T1.3:** Criar `doxoade/commands/telemetry_systems/__init__.py` exportando `ShadowProfiler` e `telemetry`.
### Fase 2: Roteamento CLI & Orquestração
- [ ] **T2.1:** Criar `doxoade/commands/telemetry_systems/cmd_profile.py` (`doxoade profile`).
- [ ] **T2.2:** Adicionar opções `--matrix` e `--timeline` ao comando `doxoade telemetry`.
- [ ] **T2.3:** Registrar o comando `profile` no `_lazy_map` do `doxoade/cli.py`.
### Fase 3: Checklist de Teste e Anti-Regressão
- [ ] **C3.1:** Executar `doxoade panel --fast` (Garantir 0 erros de sintaxe ou imports).
- [ ] **C3.2:** Testar comando encapsulado: `doxoade profile consult search --deep asyncio`.
- [ ] **C3.3:** Testar comando nativo pesado: `doxoade profile check`.
- [ ] **C3.4:** Testar visualização retroativa: `doxoade telemetry --matrix`.
- [ ] **C3.5:** Validar exibição e integridade dos blocos CP437 no terminal sem falha de decodificação.
---
Se o plano estiver aprovado, daremos início imediato à **Fase 1**.
````

### ⚡ [Zeus] `doxoade/commands/telemetry_systems/cmd_profile.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** cmd_profile

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import sys
import json
from pathlib import Path
import click
from doxoade.tools.doxcolors import Fore, Style
from .shadow_matrix import ShadowMatrix
@click.command(
    "profile",
    context_settings=dict(
        ignore_unknown_options=True,
        allow_extra_args=True,
    ),
    help="🦅 Executa qualquer comando do Doxoade sob o Shadow Profiler (Chrono-Matrix)."
)
@click.option('--json', 'as_json', is_flag=True, help='Emite o relatório em JSON puro no stdout.')
@click.option('--output', '-o', type=click.Path(dir_okay=False, writable=True), default=None, help='Salva o dossiê JSON completo em um arquivo especificado.')
@click.pass_context
def cmd_profile(ctx: click.Context, as_json: bool, output: str | None):
    args = ctx.args
    if not args:
        click.echo(ctx.get_help())
        click.echo(f"\n{Fore.YELLOW}💡 Exemplos de uso:{Style.RESET_ALL}")
        click.echo(f"   doxoade profile consult search --deep asyncio")
        click.echo(f"   doxoade profile -o timeline_data.json consult search --deep asyncio\n")
        return
    target_label = " ".join(args)
    from doxoade.cli import cli as root_cli
    with ShadowMatrix(target_name=target_label, enabled=True) as profiler:
        exit_code = 0
        try:
            root_cli.main(args=list(args), standalone_mode=False)
        except SystemExit as se:
            exit_code = se.code if isinstance(se.code, int) else (1 if se.code else 0)
        except click.ClickException as ce:
            ce.show()
            exit_code = ce.exit_code
        except Exception as e:
            click.secho(f"\n[ERRO PROFILE] Falha na execução do comando: {e}", fg="red")
            exit_code = 1
        finally:
            try:
                from doxoade.chronos import chronos_recorder
                duration_ms = (time.perf_counter() - (chronos_recorder._perf_start or time.perf_counter())) * 1000
                chronos_recorder.end_command(exit_code, duration_ms)
            except Exception:
                pass
    if output:
        out_path = Path(output).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(profiler.report_data, indent=2), encoding="utf-8")
        click.secho(f"\n✔ Dossiê de profiling gravado em: {out_path}", fg="green")
        if not as_json:
            profiler.render_hud()
    elif as_json:
        click.echo(json.dumps(profiler.report_data, indent=2))
    else:
        profiler.render_hud()
    if exit_code != 0:
        ctx.exit(exit_code)
```

### ⚡ [Hades] `doxoade/commands/telemetry_systems/shadow_matrix.py`
- **Complexity:** 40 | **Status:** stable
- **Functions:** _generate_shaded_ribbon, _render_composition_bar, encode, __init__, _sampler_loop, __enter__, __exit__, _compile_full_matrix, _persist_matrix, _prune_old_dumps, load_last_dump, render_data_hud, render_hud
- **⚠️ Technical Debt:** 0 tags, 3 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import sys
import os
import time
import json
import tracemalloc
import threading
from pathlib import Path
from collections import defaultdict
from typing import Dict, Any, List, Optional, Tuple
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
MAX_PERSISTED_DUMPS = 20
class CompactSeriesEncoder(json.JSONEncoder):
    def encode(self, o):
        if isinstance(o, (list, tuple)):
            if o and all(isinstance(x, (int, float)) for x in o):
                return "[" + ", ".join(f"{x:.1f}" if isinstance(x, float) else str(x) for x in o) + "]"
        return super().encode(o)
def _generate_shaded_ribbon(values: List[float], width: int = 24) -> str:
    if not values:
        return "[dim]░[/dim]" * width
    if len(values) > width:
        chunk_size = len(values) / width
        resampled = []
        for i in range(width):
            start_idx = int(i * chunk_size)
            end_idx = max(start_idx + 1, int((i + 1) * chunk_size))
            sub = values[start_idx:end_idx]
            resampled.append(sum(sub) / len(sub) if sub else 0.0)
        values = resampled
    elif len(values) < width:
        values = [values[0]] * (width - len(values)) + values
    min_val = min(values)
    max_val = max(values)
    val_range = max_val - min_val
    if val_range <= 0.0001:
        return "[dim green]░[/dim green]" * width
    result = []
    for v in values:
        norm = (v - min_val) / val_range
        if norm <= 0.25:
            result.append("[green]░[/green]")
        elif norm <= 0.55:
            result.append("[yellow]▒[/yellow]")
        elif norm <= 0.85:
            result.append("[bold red]▓[/bold red]")
        else:
            result.append("[bold white on red]█[/bold white on red]")
    return "".join(result)
def _render_composition_bar(boot_pct: float, heap_pct: float, native_pct: float, width: int = 40) -> str:
    w_boot = int(round((boot_pct / 100.0) * width))
    w_heap = int(round((heap_pct / 100.0) * width))
    w_native = max(0, width - (w_boot + w_heap))
    return (
        f"[bold blue]{'█' * w_boot}[/bold blue]"
        f"[bold yellow]{'█' * w_heap}[/bold yellow]"
        f"[bold cyan]{'█' * w_native}[/bold cyan]"
    )
class ShadowMatrix:
    def __init__(self, target_name: str, enabled: bool = True, sample_rate_hz: int = 200):
        self.target_name = target_name
        self.enabled = enabled
        self.interval = 1.0 / sample_rate_hz
        self.start_wall_time = 0.0
        self.elapsed_ms = 0.0
        self.num_cpus = os.cpu_count() or 1
        self.proc = psutil.Process() if HAS_PSUTIL else None
        self.boot_rss_mb = 0.0
        if self.proc:
            try:
                self.boot_rss_mb = round(self.proc.memory_info().rss / (1024 * 1024), 2)
            except Exception:
                pass
        self.timeline_ticks: List[float] = []
        self.timeline_proc_cpu: List[float] = []
        self.timeline_total_cpu: List[float] = []
        self.timeline_rss_ram: List[float] = []
        self.timeline_heap_ram: List[float] = []
        self.timeline_native_ram: List[float] = []
        self.timeline_read_speed_kbps: List[float] = []
        self.timeline_write_speed_kbps: List[float] = []
        self.timeline_locs: List[str] = []
        self._samples = defaultdict(int)
        self._stop_event = threading.Event()
        self._sampler_thread: Optional[threading.Thread] = None
        self.last_cputimes = None
        self.last_wall_tick = 0.0
        self.last_io_counters = None
        self.init_io_counters = None
        self.tracked_files: List[str] = []
        self.output_dir = Path.home() / ".doxoade" / "shadow_profiling"
        self.report_data: Dict[str, Any] = {}
    def _sampler_loop(self):
        t0 = self.start_wall_time
        while not self._stop_event.is_set():
            t_now = time.perf_counter()
            elapsed_ms = (t_now - t0) * 1000.0
            dt = t_now - self.last_wall_tick if self.last_wall_tick > 0 else self.interval
            self.last_wall_tick = t_now
            proc_cpu = 0.0
            total_cpu_pct = 0.0
            rss_val = self.boot_rss_mb
            heap_val = 0.0
            read_speed_kbps = 0.0
            write_speed_kbps = 0.0
            if self.proc:
                try:
                    ct = self.proc.cpu_times()
                    if self.last_cputimes and dt > 0:
                        u_delta = ct.user - self.last_cputimes.user
                        s_delta = ct.system - self.last_cputimes.system
                        proc_cpu = ((u_delta + s_delta) / dt) * 100.0
                        total_cpu_pct = proc_cpu / self.num_cpus
                    self.last_cputimes = ct
                    rss_val = self.proc.memory_info().rss / (1024 * 1024)
                    curr_io = self.proc.io_counters()
                    if self.last_io_counters and dt > 0:
                        r_bytes = max(0, curr_io.read_bytes - self.last_io_counters.read_bytes)
                        w_bytes = max(0, curr_io.write_bytes - self.last_io_counters.write_bytes)
                        read_speed_kbps = (r_bytes / 1024.0) / dt
                        write_speed_kbps = (w_bytes / 1024.0) / dt
                    self.last_io_counters = curr_io
                except Exception:
                    pass
            try:
                curr_traced, _ = tracemalloc.get_traced_memory()
                heap_val = curr_traced / (1024 * 1024)
            except Exception:
                heap_val = 0.0
            native_val = max(0.0, rss_val - (self.boot_rss_mb + heap_val))
            frames = sys._current_frames()
            active_locations = []
            IGNORE_NOISE = {"chronos.py", "threading.py", "shadow_matrix.py", "aegis_core.py"}
            for tid, frame in frames.items():
                if self._sampler_thread and tid == self._sampler_thread.ident:
                    continue
                code = frame.f_code
                filename = code.co_filename.replace("\\", "/")
                if any(noise in filename for noise in IGNORE_NOISE):
                    continue
                if "doxoade" in filename and "site-packages" not in filename:
                    rel_file = filename.split("doxoade/")[-1]
                    key = (rel_file, frame.f_lineno, code.co_name)
                    self._samples[key] += 1
                    active_locations.append(f"{rel_file}:{frame.f_lineno}")
            loc_summary = active_locations[0] if active_locations else "idle"
            self.timeline_ticks.append(round(elapsed_ms, 1))
            self.timeline_proc_cpu.append(round(proc_cpu, 1))
            self.timeline_total_cpu.append(round(total_cpu_pct, 1))
            self.timeline_rss_ram.append(round(rss_val, 2))
            self.timeline_heap_ram.append(round(heap_val, 2))
            self.timeline_native_ram.append(round(native_val, 2))
            self.timeline_read_speed_kbps.append(round(read_speed_kbps, 1))
            self.timeline_write_speed_kbps.append(round(write_speed_kbps, 1))
            self.timeline_locs.append(loc_summary)
            time.sleep(self.interval)
    def __enter__(self):
        if not self.enabled:
            return self
        self.output_dir.mkdir(parents=True, exist_ok=True)
        try:
            tracemalloc.start()
        except Exception:
            pass
        if self.proc:
            try:
                self.boot_rss_mb = round(self.proc.memory_info().rss / (1024 * 1024), 2)
                self.last_cputimes = self.proc.cpu_times()
                self.init_io_counters = self.proc.io_counters()
                self.last_io_counters = self.init_io_counters
            except Exception:
                pass
        self.start_wall_time = time.perf_counter()
        self.last_wall_tick = self.start_wall_time
        self._stop_event.clear()
        self._sampler_thread = threading.Thread(target=self._sampler_loop, daemon=True)
        self._sampler_thread.start()
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        if not self.enabled:
            return
        self._stop_event.set()
        if self._sampler_thread:
            self._sampler_thread.join(timeout=0.6)
        self.elapsed_ms = (time.perf_counter() - self.start_wall_time) * 1000.0
        try:
            tracemalloc.stop()
        except Exception:
            pass
        if self.proc:
            try:
                open_files = self.proc.open_files()
                self.tracked_files = [
                    f.path for f in open_files
                    if not f.path.endswith((".pyd", ".dll", ".so"))
                ][:8]
            except Exception:
                pass
        self._compile_full_matrix()
        self._persist_matrix()
        self._prune_old_dumps()
    def _compile_full_matrix(self):
        total_samples = sum(self._samples.values())
        hot_paths = []
        for (rel_file, lineno, func_name), hits in self._samples.items():
            pct = (hits / total_samples * 100.0) if total_samples > 0 else 0.0
            est_ms = (hits / total_samples) * self.elapsed_ms if total_samples > 0 else 0.0
            avg_per_hit_ms = est_ms / hits if hits > 0 else 0.0
            hot_paths.append({
                "file": rel_file,
                "line": lineno,
                "func": func_name,
                "hits": hits,
                "pct": round(pct, 1),
                "est_ms": round(est_ms, 2),
                "avg_ms": round(avg_per_hit_ms, 3)
            })
        hot_paths.sort(key=lambda x: x["hits"], reverse=True)
        peak_proc_cpu = max(self.timeline_proc_cpu) if self.timeline_proc_cpu else 0.0
        avg_proc_cpu = sum(self.timeline_proc_cpu) / len(self.timeline_proc_cpu) if self.timeline_proc_cpu else 0.0
        peak_total_cpu = max(self.timeline_total_cpu) if self.timeline_total_cpu else 0.0
        avg_total_cpu = sum(self.timeline_total_cpu) / len(self.timeline_total_cpu) if self.timeline_total_cpu else 0.0
        peak_rss = max(self.timeline_rss_ram) if self.timeline_rss_ram else self.boot_rss_mb
        avg_rss = sum(self.timeline_rss_ram) / len(self.timeline_rss_ram) if self.timeline_rss_ram else self.boot_rss_mb
        avg_heap = sum(self.timeline_heap_ram) / len(self.timeline_heap_ram) if self.timeline_heap_ram else 0.0
        peak_heap = max(self.timeline_heap_ram) if self.timeline_heap_ram else 0.0
        avg_native = sum(self.timeline_native_ram) / len(self.timeline_native_ram) if self.timeline_native_ram else 0.0
        total_comp = self.boot_rss_mb + avg_heap + avg_native
        pct_boot = (self.boot_rss_mb / total_comp) * 100.0 if total_comp > 0 else 100.0
        pct_heap = (avg_heap / total_comp) * 100.0 if total_comp > 0 else 0.0
        pct_native = (avg_native / total_comp) * 100.0 if total_comp > 0 else 0.0
        total_read_mb = 0.0
        total_write_mb = 0.0
        read_ops = 0
        write_ops = 0
        if self.proc and self.init_io_counters and self.last_io_counters:
            try:
                total_read_mb = (self.last_io_counters.read_bytes - self.init_io_counters.read_bytes) / (1024.0 * 1024.0)
                total_write_mb = (self.last_io_counters.write_bytes - self.init_io_counters.write_bytes) / (1024.0 * 1024.0)
                read_ops = self.last_io_counters.read_count - self.init_io_counters.read_count
                write_ops = self.last_io_counters.write_count - self.init_io_counters.write_count
            except Exception:
                pass
        peak_read_speed = max(self.timeline_read_speed_kbps) if self.timeline_read_speed_kbps else 0.0
        avg_read_speed = sum(self.timeline_read_speed_kbps) / len(self.timeline_read_speed_kbps) if self.timeline_read_speed_kbps else 0.0
        peak_write_speed = max(self.timeline_write_speed_kbps) if self.timeline_write_speed_kbps else 0.0
        avg_write_speed = sum(self.timeline_write_speed_kbps) / len(self.timeline_write_speed_kbps) if self.timeline_write_speed_kbps else 0.0
        chrono_phases = []
        if self.timeline_locs:
            step = max(1, len(self.timeline_locs) // 6)
            for i in range(0, len(self.timeline_locs), step):
                window = self.timeline_locs[i:i + step]
                dominant = max(set(window), key=window.count)
                t_start = self.timeline_ticks[i]
                t_end = self.timeline_ticks[min(i + step - 1, len(self.timeline_ticks) - 1)]
                chrono_phases.append({
                    "start_ms": t_start,
                    "end_ms": t_end,
                    "focus": dominant
                })
        self.report_data = {
            "target": self.target_name,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "wall_time_ms": round(self.elapsed_ms, 2),
            "hardware": {
                "num_cpus": self.num_cpus,
                "total_samples": total_samples,
                "sample_rate_hz": int(1.0 / self.interval)
            },
            "cpu": {
                "peak_proc_cpu": round(peak_proc_cpu, 1),
                "avg_proc_cpu": round(avg_proc_cpu, 1),
                "peak_total_cpu": round(peak_total_cpu, 1),
                "avg_total_cpu": round(avg_total_cpu, 1),
                "ribbon": _generate_shaded_ribbon(self.timeline_proc_cpu)
            },
            "memory": {
                "boot_base_mb": self.boot_rss_mb,
                "avg_rss_mb": round(avg_rss, 2),
                "peak_rss_mb": round(peak_rss, 2),
                "delta_mb": round(peak_rss - self.boot_rss_mb, 2),
                "avg_heap_mb": round(avg_heap, 2),
                "peak_heap_mb": round(peak_heap, 2),
                "avg_native_mb": round(avg_native, 2),
                "composition_pct": {
                    "boot": round(pct_boot, 1),
                    "heap": round(pct_heap, 1),
                    "native": round(pct_native, 1)
                },
                "ribbon_rss": _generate_shaded_ribbon(self.timeline_rss_ram),
                "ribbon_heap": _generate_shaded_ribbon(self.timeline_heap_ram)
            },
            "disk": {
                "total_read_mb": round(total_read_mb, 2),
                "total_write_mb": round(total_write_mb, 2),
                "read_ops": read_ops,
                "write_ops": write_ops,
                "peak_read_speed_kbps": round(peak_read_speed, 1),
                "avg_read_speed_kbps": round(avg_read_speed, 1),
                "peak_write_speed_kbps": round(peak_write_speed, 1),
                "avg_write_speed_kbps": round(avg_write_speed, 1),
                "ribbon_read_speed": _generate_shaded_ribbon(self.timeline_read_speed_kbps),
                "ribbon_write_speed": _generate_shaded_ribbon(self.timeline_write_speed_kbps),
                "active_files": self.tracked_files
            },
            "chrono_phases": chrono_phases,
            "hot_paths": hot_paths[:10],
            "series": {
                "ticks_ms": self.timeline_ticks,
                "proc_cpu_pct": self.timeline_proc_cpu,
                "total_cpu_pct": self.timeline_total_cpu,
                "rss_ram_mb": self.timeline_rss_ram,
                "heap_ram_mb": self.timeline_heap_ram,
                "native_ram_mb": self.timeline_native_ram,
                "read_speed_kbps": self.timeline_read_speed_kbps,
                "write_speed_kbps": self.timeline_write_speed_kbps
            }
        }
    def _persist_matrix(self):
        try:
            safe_target = self.target_name.replace(" ", "_").replace("/", "_").replace("\\", "_")
            filename = f"timeline_{int(time.time())}_{safe_target}.json"
            dump_path = self.output_dir / filename
            payload = json.dumps(self.report_data, indent=2, cls=CompactSeriesEncoder)
            dump_path.write_text(payload, encoding="utf-8")
            self.report_data["dump_path"] = str(dump_path)
        except Exception:
            pass
    def _prune_old_dumps(self):
        try:
            files = sorted(self.output_dir.glob("timeline_*.json"), key=lambda f: f.stat().st_mtime)
            if len(files) > MAX_PERSISTED_DUMPS:
                to_delete = files[:-MAX_PERSISTED_DUMPS]
                for f in to_delete:
                    f.unlink(missing_ok=True)
        except Exception:
            pass
    @classmethod
    def load_last_dump(cls) -> Optional[Dict[str, Any]]:
        dump_dir = Path.home() / ".doxoade" / "shadow_profiling"
        if not dump_dir.exists():
            return None
        files = sorted(dump_dir.glob("timeline_*.json"), key=lambda f: f.stat().st_mtime, reverse=True)
        if not files:
            return None
        try:
            return json.loads(files[0].read_text(encoding="utf-8"))
        except Exception:
            return None
    @classmethod
    def render_data_hud(cls, data: Dict[str, Any], console: Optional[Console] = None):
        if not data:
            return
        c = console or Console()
        wall = data.get("wall_time_ms", 0.0)
        hw = data.get("hardware", {})
        cpu = data.get("cpu", {})
        mem = data.get("memory", {})
        disk = data.get("disk", {})
        target = data.get("target", "EXECUÇÃO")
        c.print(f"\n[bold magenta]🦅 SHADOW TIMELINE & FORENSIC MATRIX: {target.upper()}[/bold magenta] "
                f"[dim]({wall:.1f}ms | {hw.get('num_cpus', 1)} CPUs | {hw.get('total_samples', 0)} Amostras a {hw.get('sample_rate_hz', 200)}Hz)[/dim]")
        res_table = Table(box=None, padding=(0, 2), show_header=False)
        res_table.add_column("Recurso", style="bold cyan", width=16)
        res_table.add_column("Ribbon (░▒▓█)", width=28)
        res_table.add_column("Detalhamento de Uso", style="white")
        res_table.add_row(
            "CPU PROCESSO",
            cpu.get("ribbon", ""),
            f"Pico: [bold red]{cpu.get('peak_proc_cpu', 0)}%[/bold red] de 1 Core | Méd: {cpu.get('avg_proc_cpu', 0)}%"
        )
        res_table.add_row(
            "CPU TOTAL (PC)",
            _generate_shaded_ribbon(data.get("series", {}).get("total_cpu_pct", [])),
            f"Pico: [bold yellow]{cpu.get('peak_total_cpu', 0)}%[/bold yellow] da máquina | Méd: {cpu.get('avg_total_cpu', 0)}%"
        )
        res_table.add_row(
            "RAM RSS (TOTAL)",
            mem.get("ribbon_rss", ""),
            f"Início: {mem.get('boot_base_mb', 0)}MB ➔ Pico: [bold green]{mem.get('peak_rss_mb', 0)}MB[/bold green] (Δ {mem.get('delta_mb', 0):+.2f}MB)"
        )
        res_table.add_row(
            "HEAP COMANDO",
            mem.get("ribbon_heap", ""),
            f"Média: [bold yellow]{mem.get('avg_heap_mb', 0)}MB[/bold yellow] | Pico: [bold yellow]{mem.get('peak_heap_mb', 0)}MB[/bold yellow]"
        )
        res_table.add_row(
            "TAXA DISK READ",
            disk.get("ribbon_read_speed", ""),
            f"Pico: [bold cyan]{disk.get('peak_read_speed_kbps', 0)} KB/s[/bold cyan] | Méd: {disk.get('avg_read_speed_kbps', 0)} KB/s"
        )
        res_table.add_row(
            "TAXA DISK WRITE",
            disk.get("ribbon_write_speed", ""),
            f"Pico: [bold magenta]{disk.get('peak_write_speed_kbps', 0)} KB/s[/bold magenta] | Méd: {disk.get('avg_write_speed_kbps', 0)} KB/s"
        )
        c.print(Panel(
            res_table,
            title="[bold magenta]⚡ Consumo de Recursos no Tempo (░ Baixo | ▒ Médio | ▓ Alto | █ Saturado)[/bold magenta]",
            border_style="magenta"
        ))
        active_files = disk.get("active_files", [])
        io_files_str = "\n".join([f"    [dim]↳ {f}[/dim]" for f in active_files]) if active_files else "    [dim]Nenhum descritor mantido aberto diretamente[/dim]"
        io_panel_content = (
            f"  [bold]Volume Total Transferido:[/bold]  Lidos: [bold cyan]{disk.get('total_read_mb', 0)} MB[/bold cyan] | "
            f"Gravados: [bold magenta]{disk.get('total_write_mb', 0)} MB[/bold magenta]\n"
            f"  [bold]Operações Físicas (Syscalls):[/bold] [bold cyan]{disk.get('read_ops', 0)}[/bold cyan] Leituras | "
            f"[bold magenta]{disk.get('write_ops', 0)}[/bold magenta] Gravações\n\n"
            f"  [bold yellow]📂 Alvos de I/O Abertos Durante a Execução:[/bold yellow]\n{io_files_str}"
        )
        c.print(Panel(
            io_panel_content,
            title="[bold blue]💾 Diagnóstico Forense de I/O de Disco (Throughput & Syscalls)[/bold blue]",
            border_style="blue"
        ))
        comp = mem.get("composition_pct", {"boot": 100, "heap": 0, "native": 0})
        comp_bar = _render_composition_bar(comp.get("boot", 0), comp.get("heap", 0), comp.get("native", 0), width=36)
        mem_panel_content = (
            f"  [bold]Distribuição Proporcional Média:[/bold]  {comp_bar}\n\n"
            f"  [bold blue]■ BOOT BASE (Doxoade Core):[/bold blue]  [white]{mem.get('boot_base_mb', 0)} MB[/white] "
            f"[dim]({comp.get('boot', 0)}%) — Carga inicial da VM, Vulcan e subsistemas[/dim]\n"
            f"  [bold yellow]■ HEAP DINÂMICO (Comando):[/bold yellow]   [white]{mem.get('avg_heap_mb', 0)} MB[/white] "
            f"[dim]({comp.get('heap', 0)}%) — Estruturas do algoritmo sob teste (pico: {mem.get('peak_heap_mb', 0)}MB)[/dim]\n"
            f"  [bold cyan]■ CACHES & NATIVOS (C/OS):[/bold cyan]   [white]{mem.get('avg_native_mb', 0)} MB[/white] "
            f"[dim]({comp.get('native', 0)}%) — Páginas SQLite WAL, buffers C e I/O[/dim]"
        )
        c.print(Panel(
            mem_panel_content,
            title="[bold cyan]🧠 Decomposição Estrutural da Memória RAM[/bold cyan]",
            border_style="cyan"
        ))
        phases = data.get("chrono_phases", [])
        if phases:
            c.print("[bold yellow]⏱️  Evolução Cronológica (Slices Temporais do Processamento):[/bold yellow]")
            phase_lines = []
            for p in phases:
                focus_clean = p['focus'] if p['focus'] != "idle" else "[dim]I/O / SQLite Native Wait / Idle[/dim]"
                phase_lines.append(f"  [cyan]{p['start_ms']:>6.0f}ms - {p['end_ms']:>6.0f}ms[/cyan] ➔ [white bold]{focus_clean}[/white bold]")
            c.print("\n".join(phase_lines))
        paths = data.get("hot_paths", [])
        if paths:
            c.print("\n[bold red]🔥 Hotspots e Gargalos de Código Triangulados:[/bold red]")
            t_hot = Table(header_style="bold magenta", border_style="dim white", expand=False)
            t_hot.add_column("Arquivo:Linha", style="cyan", no_wrap=True)
            t_hot.add_column("Função", style="bold yellow")
            t_hot.add_column("Hits", justify="right", style="green")
            t_hot.add_column("% Atividade", justify="right", style="bold red")
            t_hot.add_column("Tempo Est.", justify="right", style="white")
            t_hot.add_column("Média/Hit", justify="right", style="dim white")
            for item in paths:
                t_hot.add_row(
                    f"{item['file']}:{item['line']}",
                    item["func"],
                    str(item["hits"]),
                    f"{item['pct']:.1f}%",
                    f"{item['est_ms']:.1f}ms",
                    f"{item['avg_ms']:.2f}ms"
                )
            c.print(t_hot)
        dump = data.get("dump_path")
        if dump:
            c.print(f"[dim]💾 Dossiê NSR temporal persistido em: {dump}[/dim]\n")
    def render_hud(self, console: Optional[Console] = None):
        if not self.enabled or not self.report_data:
            return
        self.render_data_hud(self.report_data, console=console)
```

### ⚡ [Zeus] `doxoade/commands/telemetry_systems/telemetry_io.py`
- **Complexity:** 36 | **Status:** stable
- **Functions:** draw_bar, render_resource_line, render_disk_detail, _lib_short, _proj_short, _short, _colorize_line, _colorize_hot_line, render_hot_lines, render_lib_hot_lines, _read_context, _render_predecessor_block, render_flow_map, render_critical_chain, render_stats_table, render_vulcan_stats

```python
import os
import re
import linecache
from click import echo
from doxoade.tools.doxcolors import Fore, Style
from doxoade.commands.telemetry_systems.telemetry_utils import format_bytes
from doxoade.commands.telemetry_systems.telemetry_utils import bottleneck_score
def draw_bar(value, max_val, width=10, color=Fore.GREEN):
    percent = min(1.0, value / max_val) if max_val > 0 else 0
    fill = int(width * percent)
    return f"{color}{'█' * fill}{Style.DIM}{'░' * (width - fill)}{Style.RESET_ALL}"
def render_resource_line(label, val, formatted_val, bar_color, max_ref, status):
    bar = draw_bar(val, max_ref, 10, bar_color)
    echo(f'   {Style.BRIGHT}{label:<10}{Style.NORMAL} {bar} {formatted_val:>10} │ {status}')
def render_disk_detail(read_mb, write_mb, status):
    total = read_mb + write_mb
    bar = draw_bar(total, 50, 10, Fore.BLUE)
    r_str = f'{Fore.CYAN}R:{format_bytes(read_mb)}{Fore.RESET}'
    w_str = f'{Fore.YELLOW}W:{format_bytes(write_mb)}{Fore.RESET}'
    echo(f"   {Style.BRIGHT}{'DISK I/O':<10}{Style.NORMAL} {bar} {r_str} / {w_str} │ {status}")
def _lib_short(fname: str) -> str:
    norm = fname.replace('\\', '/')
    for marker in ('site-packages/', 'dist-packages/'):
        idx = norm.find(marker)
        if idx >= 0:
            after = norm[idx + len(marker):]
            parts = after.split('/')
            return '/'.join(parts[:2]) if len(parts) >= 2 else after
    return norm.split('/')[-1]
def _proj_short(fname: str) -> str:
    return fname.replace('\\', '/').split('/')[-1]
def _short(fname: str, layer: str) -> str:
    return _lib_short(fname) if layer == 'lib' else _proj_short(fname)
_RE_DEF = re.compile('^(\\s*)(async\\s+)?(def\\s+)(\\w+)')
_RE_CLASS = re.compile('^(\\s*)(class\\s+)(\\w+)')
_RE_IMPORT = re.compile('^(\\s*)(from\\s+\\S+\\s+import\\s+|import\\s+)')
_RE_RETURN = re.compile('^(\\s*)(return\\b)')
_RE_DECO = re.compile('^(\\s*)(@\\w+)')
_RE_COMMENT = re.compile('^(\\s*)(#.*)')
_RE_SELF = re.compile('\\bself\\b')
_RE_STR_SQ = re.compile("'[^']*'")
_RE_STR_DQ = re.compile('"[^"]*"')
def _colorize_line(text: str) -> str:
    m = _RE_COMMENT.match(text)
    if m:
        return f'{m.group(1)}{Style.DIM}{Fore.WHITE}{m.group(2)}{Style.RESET_ALL}'
    m = _RE_DECO.match(text)
    if m:
        rest = text[m.end():]
        return f'{m.group(1)}{Fore.YELLOW}{m.group(2)}{Style.RESET_ALL}{Style.DIM}{rest}{Style.RESET_ALL}'
    m = _RE_DEF.match(text)
    if m:
        indent = m.group(1)
        async_kw = m.group(2) or ''
        def_kw = m.group(3)
        fname = m.group(4)
        rest = text[m.end():]
        return f'{indent}{Fore.CYAN}{async_kw}{def_kw}{Style.RESET_ALL}{Style.BRIGHT}{Fore.GREEN}{fname}{Style.RESET_ALL}{Style.DIM}{rest}{Style.RESET_ALL}'
    m = _RE_CLASS.match(text)
    if m:
        indent = m.group(1)
        class_kw = m.group(2)
        cname = m.group(3)
        rest = text[m.end():]
        return f'{indent}{Fore.CYAN}{class_kw}{Style.RESET_ALL}{Style.BRIGHT}{Fore.YELLOW}{cname}{Style.RESET_ALL}{Style.DIM}{rest}{Style.RESET_ALL}'
    m = _RE_IMPORT.match(text)
    if m:
        indent = m.group(1)
        kw_part = m.group(2)
        rest = text[m.end():]
        return f'{indent}{Fore.BLUE}{kw_part}{Style.RESET_ALL}{Style.DIM}{rest}{Style.RESET_ALL}'
    m = _RE_RETURN.match(text)
    if m:
        indent = m.group(1)
        kw = m.group(2)
        rest = text[m.end():]
        return f'{indent}{Fore.MAGENTA}{kw}{Style.RESET_ALL}{Style.DIM}{rest}{Style.RESET_ALL}'
    return f'{Style.DIM}{text}{Style.RESET_ALL}'
def _colorize_hot_line(text: str) -> str:
    out = text
    out = _RE_STR_SQ.sub(lambda m: f'{Fore.GREEN}{m.group()}{Fore.WHITE}', out)
    out = _RE_STR_DQ.sub(lambda m: f'{Fore.GREEN}{m.group()}{Fore.WHITE}', out)
    out = _RE_SELF.sub(f'{Fore.CYAN}self{Fore.WHITE}', out)
    return f'{Style.BRIGHT}{Fore.WHITE}{out}{Style.RESET_ALL}'
def render_hot_lines(line_data):
    if not line_data:
        return
    echo(f'     {Fore.RED}🔥 Hot Lines (Gargalos):{Style.RESET_ALL}')
    for item in line_data[:6]:
        fname, lineno, hits = (item['file'], item['line'], item['hits'])
        abs_fname = os.path.abspath(fname)
        content = linecache.getline(abs_fname, lineno).strip()
        echo(f'       {Fore.YELLOW}{fname}:{lineno:<4}{Style.RESET_ALL} ({hits:>2} hits) > {Style.DIM}{content}{Style.RESET_ALL}')
def render_lib_hot_lines(line_data):
    if not line_data:
        return
    echo(f'     {Fore.BLUE}📦 Hot Lines (Libs):{Style.RESET_ALL}')
    for item in line_data[:6]:
        fname, lineno, hits = (item['file'], item['line'], item['hits'])
        abs_fname = os.path.abspath(fname)
        content = linecache.getline(abs_fname, lineno).strip()
        short = _lib_short(fname)
        echo(f'       {Fore.CYAN}{short}:{lineno:<4}{Style.RESET_ALL} ({hits:>2} hits) > {Style.DIM}{content}{Style.RESET_ALL}')
def _read_context(abs_fname: str, lineno: int, before: int, after: int):
    prev_lines = []
    for i in range(max(1, lineno - before), lineno):
        text = linecache.getline(abs_fname, i).rstrip()
        if text.strip():
            prev_lines.append((i, text))
    hot_text = linecache.getline(abs_fname, lineno).rstrip()
    next_lines = []
    after_count = max(1, after)
    for i in range(lineno + 1, lineno + after_count + 1):
        text = linecache.getline(abs_fname, i).rstrip()
        if text or not next_lines:
            if text.strip():
                next_lines.append((i, text))
        if len(next_lines) >= after_count:
            break
    return (prev_lines, hot_text, next_lines)
def _render_predecessor_block(fname: str, lineno: int, hits: int, layer: str, indent: str, context_before: int=3, context_after: int=2):
    abs_f = os.path.abspath(fname)
    short = _short(fname, layer)
    color = Fore.GREEN if layer == 'proj' else Fore.BLUE
    prev_lines, hot_text, next_lines = _read_context(abs_f, lineno, context_before, context_after)
    parent_fn = None
    for _, text in reversed(prev_lines):
        m = _RE_DEF.match(text) or _RE_CLASS.match(text)
        if m:
            parent_fn = m.group(0).strip()
            break
    parent_hint = f'  {Style.DIM}← {parent_fn}{Style.RESET_ALL}' if parent_fn else ''
    echo(f'{indent}{Style.DIM}┌─ contexto · {color}{short}:{lineno}{Style.RESET_ALL}{parent_hint}')
    for i, text in prev_lines:
        colored = _colorize_line(text)
        echo(f'{indent}{Style.DIM}│  {i:4} │{Style.RESET_ALL} {colored}')
    echo(f'{indent}{Style.DIM}│{Style.RESET_ALL}')
    echo(f'{indent}{color}▶  {short}:{lineno}{Style.RESET_ALL}  {Style.BRIGHT}{Fore.RED}◄ {hits:,} hits{Style.RESET_ALL}')
    hot_colored = _colorize_hot_line(hot_text)
    echo(f'{indent}   {Style.BRIGHT}{color}{lineno:4} │{Style.RESET_ALL} {hot_colored}')
    if next_lines:
        echo(f'{indent}{Style.DIM}│{Style.RESET_ALL}')
        for i, text in next_lines:
            colored = _colorize_line(text)
            echo(f'{indent}{Style.DIM}│  {i:4} │{Style.RESET_ALL} {colored}')
    echo(f"{indent}{Style.DIM}└{'─' * 48}{Style.RESET_ALL}")
def render_flow_map(flow_data: dict, io_read_mb: float=0.0, io_write_mb: float=0.0):
    proj = flow_data.get('proj', {})
    libs = flow_data.get('libs', {})
    total_hits = flow_data.get('total_hits', 1) or 1
    BOX_W = 52
    SEP = '─' * BOX_W
    echo(f'\n   {Fore.CYAN}🔀 Fluxo de Dados entre Arquivos:{Style.RESET_ALL}')
    if proj:
        echo(f'   {Style.DIM}┌─ PROJETO {SEP[:BOX_W - 10]}┐{Style.RESET_ALL}')
        for fname, stat in sorted(proj.items(), key=lambda x: x[1]['hits'], reverse=True)[:5]:
            bar = draw_bar(stat['hits'], total_hits, 10, Fore.GREEN)
            short = _proj_short(fname)
            score = bottleneck_score(stat)
            echo(f"   {Style.DIM}│{Style.RESET_ALL}  {Fore.GREEN}{short:<20}{Style.RESET_ALL} {bar} {stat['hits']:>5} hits  {Style.DIM}score:{score:.0f}{Style.RESET_ALL}")
        echo(f'   {Style.DIM}└{SEP}┘{Style.RESET_ALL}')
    if proj and libs:
        io_label = ''
        if io_read_mb > 0 or io_write_mb > 0:
            io_label = f'  {Style.DIM}(I/O  {Fore.CYAN}R:{format_bytes(io_read_mb)}{Style.RESET_ALL}{Style.DIM} / {Fore.YELLOW}W:{format_bytes(io_write_mb)}{Style.RESET_ALL}{Style.DIM}){Style.RESET_ALL}'
        echo(f"   {'':>24}{Fore.YELLOW}▼ chama{Style.RESET_ALL}{io_label}")
    if libs:
        echo(f'   {Style.DIM}┌─ LIBS {SEP[:BOX_W - 7]}┐{Style.RESET_ALL}')
        for fname, stat in sorted(libs.items(), key=lambda x: x[1]['hits'], reverse=True)[:5]:
            bar = draw_bar(stat['hits'], total_hits, 10, Fore.BLUE)
            short = _lib_short(fname)
            score = bottleneck_score(stat)
            echo(f"   {Style.DIM}│{Style.RESET_ALL}  {Fore.BLUE}{short:<20}{Style.RESET_ALL} {bar} {stat['hits']:>5} hits  {Style.DIM}score:{score:.0f}{Style.RESET_ALL}")
        echo(f'   {Style.DIM}└{SEP}┘{Style.RESET_ALL}')
    proj_hits = flow_data.get('proj_hits', 0)
    lib_hits = flow_data.get('lib_hits', 0)
    if total_hits > 0:
        proj_pct = proj_hits / total_hits * 100
        lib_pct = lib_hits / total_hits * 100
        echo(f'\n   {Style.DIM}Distribuição de hits: {Fore.GREEN}projeto {proj_pct:.0f}%{Style.RESET_ALL}{Style.DIM} │ {Fore.BLUE}libs {lib_pct:.0f}%{Style.RESET_ALL}')
def render_critical_chain(chain: list, context_before: int=3, context_after: int=2):
    if not chain:
        return
    echo(f'\n   {Fore.RED}🔴 Caminho Crítico (Gargalo Dominante):{Style.RESET_ALL}')
    current_layer = None
    for step in chain:
        fname = step['file']
        lineno = step['line']
        hits = step['hits']
        layer = step['layer']
        if layer != current_layer:
            current_layer = layer
            layer_label = 'PROJ' if layer == 'proj' else 'LIB'
            layer_color = Fore.GREEN if layer == 'proj' else Fore.BLUE
            echo(f"\n   {layer_color}{Style.BRIGHT}[{layer_label}]{Style.RESET_ALL}{Style.DIM} {'─' * 40}{Style.RESET_ALL}")
        _render_predecessor_block(fname, lineno, hits, layer, indent='     ', context_before=context_before, context_after=context_after)
        echo('')
def render_stats_table(stats):
    header = f"""{'COMANDO':<15} | {'QTD':<5} | {'T-AVG(ms)':<10} | {'RAM(MB)':<8} | {'I/O R':<8} | {"I/O W":<8}"""
    echo(Fore.CYAN + Style.BRIGHT + '\n=== 📈 DASHBOARD DE PERFORMANCE INDUSTRIAL ===')
    echo(header + '\n' + '-' * len(header))
    for cmd, data in sorted(stats.items(), key=lambda x: sum(x[1]['dur']) / len(x[1]['dur']), reverse=True):
        avg = lambda x: sum(x) / len(x) if x else 0
        echo(f"{Fore.WHITE}{cmd:<15}{Style.RESET_ALL} | {len(data['dur']):<5} | {avg(data['dur']):<10.0f} | {avg(data['ram']):<8.1f} | {avg(data['io_r']):<8.2f} | {avg(data['io_w']):<8.2f}")
def render_vulcan_stats(stats, verbose=False):
    if not stats:
        return
    echo(f'   {Fore.MAGENTA}⚡ Vulcan Embedded Telemetry:{Style.RESET_ALL}')
    limit = 5 if verbose else 2
    for fn, data in sorted(stats.items(), key=lambda x: x[1].get('total_ms', 0), reverse=True)[:limit]:
        hits = data.get('hits', 0)
        fb = data.get('fallbacks', 0)
        total_ms = data.get('total_ms', 0.0)
        avg = total_ms / hits if hits > 0 else 0
        fb_str = f'{Fore.RED}{fb} fb{Style.RESET_ALL}' if fb > 0 else f'{Fore.GREEN}0 fb{Style.RESET_ALL}'
        fn_disp = fn[:35] + '..' if len(fn) > 37 else fn
        echo(f'     {Fore.CYAN}⬡{Style.RESET_ALL} {fn_disp:<38} │ {hits:>4} hits | {fb_str} │ Avg: {avg:.3f}ms')
```

### ⚡ [Hades] `doxoade/commands/telemetry_systems/telemetry_utils.py`
- **Complexity:** 24 | **Status:** stable
- **Functions:** parse_json_safe, format_bytes, get_resource_status, aggregate_command_stats, _is_lib_path, aggregate_file_stats, build_flow_data, bottleneck_score, find_critical_chain

```python
import json
_LIB_MARKERS = ('site-packages/', 'site-packages\\', 'dist-packages/', 'dist-packages\\', 'venv/Lib/', 'venv\\Lib\\', 'venv/lib/', 'venv\\lib\\')
def parse_json_safe(data):
    if not data:
        return {}
    try:
        return json.loads(data)
    except Exception as e:
        import sys as _dox_sys, os as _dox_os
        exc_obj, exc_tb = _dox_sys.exc_info()
        f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        print(f'\x1b[1;34m[ FORENSIC ]\x1b[0m \x1b[1mFile: {f_name} | L: {line_n} | Func: parse_json_safe\x1b[0m')
        print(f'\x1b[31m  ■ Type: {type(e).__name__} | Value: {e}\x1b[0m')
        return {}
def format_bytes(size_mb):
    bytes_val = size_mb * 1024 * 1024
    if bytes_val < 1024:
        return f'{bytes_val:.0f} B'
    if bytes_val < 1024 * 1024:
        return f'{bytes_val / 1024:.1f} KB'
    return f'{size_mb:.1f} MB'
def get_resource_status(cpu, ram, io_total):
    status = {'cpu': 'Ocioso', 'ram': 'Leve', 'io': 'Baixo'}
    if cpu > 80:
        status['cpu'] = 'Crítico'
    elif cpu > 50:
        status['cpu'] = 'Alto'
    if ram > 400:
        status['ram'] = 'Pesado'
    elif ram > 150:
        status['ram'] = 'Moderado'
    if io_total > 50:
        status['io'] = 'Intenso'
    elif io_total > 1:
        status['io'] = 'Ativo'
    elif io_total > 0.01:
        status['io'] = 'Mínimo'
    return status
def aggregate_command_stats(rows):
    stats = {}
    for row in rows:
        cmd = row['command_name'] or 'unknown'
        if cmd not in stats:
            stats[cmd] = {'dur': [], 'cpu': [], 'ram': [], 'io_r': [], 'io_w': []}
        if row['duration_ms']:
            stats[cmd]['dur'].append(row['duration_ms'])
        if row['cpu_percent']:
            stats[cmd]['cpu'].append(row['cpu_percent'])
        if row['peak_memory_mb']:
            stats[cmd]['ram'].append(row['peak_memory_mb'])
        stats[cmd]['io_r'].append(row['io_read_mb'] or 0)
        stats[cmd]['io_w'].append(row['io_write_mb'] or 0)
    return stats
def _is_lib_path(fname: str) -> bool:
    norm = fname.replace('\\', '/')
    return any((m.replace('\\', '/') in norm for m in _LIB_MARKERS))
def aggregate_file_stats(hot_data: list) -> dict:
    stats: dict = {}
    for item in hot_data:
        fname = item['file']
        hits = item['hits']
        if fname not in stats:
            stats[fname] = {'hits': 0, 'hot_lines': []}
        stats[fname]['hits'] += hits
        stats[fname]['hot_lines'].append((item['line'], hits))
    for fname in stats:
        stats[fname]['hot_lines'].sort(key=lambda x: x[1], reverse=True)
    return stats
def build_flow_data(proj_data: list, lib_data: list) -> dict:
    real_proj: list = []
    auto_libs: list = []
    for item in proj_data or []:
        if _is_lib_path(item['file']):
            auto_libs.append(item)
        else:
            real_proj.append(item)
    all_libs = auto_libs + (lib_data or [])
    proj_stats = aggregate_file_stats(real_proj)
    lib_stats = aggregate_file_stats(all_libs)
    proj_hits = sum((v['hits'] for v in proj_stats.values()))
    lib_hits = sum((v['hits'] for v in lib_stats.values()))
    return {'proj': proj_stats, 'libs': lib_stats, 'total_hits': proj_hits + lib_hits, 'proj_hits': proj_hits, 'lib_hits': lib_hits}
def bottleneck_score(file_stat: dict, io_mb: float=0.0) -> float:
    return file_stat['hits'] * 1.0 + io_mb * 2.0
def find_critical_chain(flow_data: dict, max_steps: int=4) -> list:
    chain = []
    proj_limit = (max_steps + 1) // 2
    for fname, stat in sorted(flow_data.get('proj', {}).items(), key=lambda x: x[1]['hits'], reverse=True)[:proj_limit]:
        for lineno, hits in stat['hot_lines'][:1]:
            chain.append({'file': fname, 'line': lineno, 'hits': hits, 'layer': 'proj'})
    lib_limit = max(1, max_steps - len(chain))
    for fname, stat in sorted(flow_data.get('libs', {}).items(), key=lambda x: x[1]['hits'], reverse=True)[:lib_limit]:
        for lineno, hits in stat['hot_lines'][:1]:
            chain.append({'file': fname, 'line': lineno, 'hits': hits, 'layer': 'lib'})
    return chain
```

### ⚡ [Zeus] `doxoade/tools/telemetry_tools/logger.py`
- **Complexity:** 20 | **Status:** stable
- **Functions:** _patched_json_dumps, chief_heartbeat, default, __init__, add_finding, __enter__, __exit__

```python
# -*- coding: utf-8 -*-
import os
import ast
import sys
import json
import time
import click
import hashlib
import inspect
from threading import RLock
from datetime import datetime
from doxoade.tools.alexandria.engine import alexandria_write
_CHIEF_CONN = None
_HEARTBEAT_LOCK = RLock()
_HEARTBEAT_CACHE = {}
_LOG_BUFFER = []
_LAST_FLUSH_TIME = time.monotonic()
BUFFER_SIZE_LIMIT = 100   
BUFFER_TIME_LIMIT = 5.0  
THROTTLE_INTERVAL = 2.0
class ASTEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, ast.AST):
            return ast.dump(obj)
        if isinstance(obj, type):
            return obj.__name__
        if hasattr(obj, '__dict__'):
            return str(obj)
        return super().default(obj)
_original_json_dumps = json.dumps
def _patched_json_dumps(obj, *args, **kwargs):
    if 'cls' not in kwargs:
        kwargs['cls'] = ASTEncoder
    return _original_json_dumps(obj, *args, **kwargs)
json.dumps = _patched_json_dumps
def chief_heartbeat(subsystem: str, action: str, details: dict):
    try:
        now_time = time.monotonic()
        subsystem_upper = subsystem.upper()
        action_upper = action.upper()
        cache_key = f"{subsystem_upper}:{action_upper}"
        if (subsystem_upper in ["VULCAN", "SHADOW"]) and ("IN" in action_upper or "ENTER" in action_upper):
            frame = inspect.currentframe()
            try:
                caller = frame.f_back.f_back.f_back
                if caller:
                    details['caller_context'] = {
                        'func': caller.f_code.co_name,
                        'file': os.path.basename(caller.f_code.co_filename),
                        'line': caller.f_lineno
                    }
            except Exception:
                pass
            finally:
                del frame 
        details_str = str(details.get('caller_context', '')) + str(details.get('category', ''))
        current_hash = hashlib.md5(details_str.encode('utf-8', 'ignore')).hexdigest()
        with _HEARTBEAT_LOCK:
            if cache_key in _HEARTBEAT_CACHE:
                last_logged, last_details_hash = _HEARTBEAT_CACHE[cache_key]
                if (now_time - last_logged) < THROTTLE_INTERVAL:
                    if current_hash == last_details_hash:
                        return
            _HEARTBEAT_CACHE[cache_key] = (now_time, current_hash)
        from doxoade.tools.alexandria.engine import alexandria_write
        alexandria_write(
            'INSERT INTO operational_logs (timestamp, subsystem, action, data, pid) VALUES (?, ?, ?, ?, ?)',
            (datetime.now().isoformat(), subsystem_upper, action_upper,
             json.dumps(details, ensure_ascii=False, cls=ASTEncoder),  
             os.getpid())
        )
        if os.getpid() % 100 == 0:
            alexandria_write(
                'DELETE FROM operational_logs WHERE id NOT IN (SELECT id FROM operational_logs ORDER BY id DESC LIMIT 2000)'
            )
    except Exception as e:
        if os.environ.get('VULCAN_VERBOSE') == '1':
            print(f"\x1b[33m [LOG-FAIL] {subsystem}:{action} -> {e}\x1b[0m")
class ExecutionLogger:
    def __init__(self, command_name, path, arguments):
        self.command_name = command_name
        self.path = path
        self.arguments = arguments
        self.start_time = time.monotonic()
        self.results = {'summary': {'critical': 0, 'errors': 0, 'warnings': 0, 'info': 0}, 'findings': []}
        self.is_json_output = '--format=json' in sys.argv or (isinstance(arguments, dict) and arguments.get('output_format') == 'json')
        self.start_dt = datetime.now().strftime('%H:%M:%S')
        if not self.is_json_output:
            from doxoade.tools.doxcolors import Fore, Style
            click.echo(f"{Fore.CYAN}{Style.DIM}[{self.start_dt}] Executando {command_name}...{Style.RESET_ALL}")
    def add_finding(self, severity, message, category='UNCATEGORIZED', file=None, line=None, **kwargs):
        severity = severity.upper()
        category = category.upper()
        f_path = os.path.relpath(file, self.path) if file and os.path.isabs(file) else file
        finding_hash = None
        if f_path and line and message:
            unique_str = f"{f_path}:{line}:{message}"
            finding_hash = hashlib.sha256(unique_str.encode('utf-8', 'ignore')).hexdigest()
        finding = {
            'severity': severity, 'category': category, 'message': message,
            'hash': finding_hash, 'file': f_path, 'line': line
        }
        finding.update(kwargs)
        self.results['findings'].append(finding)
        sev_key = severity.lower() if severity.lower() in self.results['summary'] else 'info'
        self.results['summary'][sev_key] = self.results['summary'].get(sev_key, 0) + 1
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        import json
        import zlib
        import click
        import traceback
        from doxoade.rescue import activate_protocol
        execution_time_ms = (time.monotonic() - self.start_time) * 1000
        exit_code = 0
        if exc_type is not None:
            if issubclass(exc_type, SystemExit):
                exit_code = exc_val.code if isinstance(exc_val.code, int) else (1 if exc_val.code else 0)
            elif not issubclass(exc_type, KeyboardInterrupt):
                exit_code = 1 
        if os.environ.get('DOXOADE_RESCUE') == '0':
            return 
        if exc_type is not None and (not issubclass(exc_type, (SystemExit, KeyboardInterrupt))):
            if not issubclass(exc_type, (click.exceptions.Exit, click.exceptions.Abort)):
                error_data = ''.join(traceback.format_exception(exc_type, exc_val, exc_tb))
                from doxoade.rescue import activate_protocol
                activate_protocol(error_data, exit_code=exit_code)
        compressed_payload = None
        try:
            payload_data = {
                "input": {"args": self.arguments},
                "output": {
                    "summary": self.results['summary'],
                    "findings": self.results['findings'][:100] 
                }
            }
            raw_payload = json.dumps(payload_data, ensure_ascii=False).encode('utf-8')
            compressed_payload = zlib.compress(raw_payload)
        except Exception: pass
        try:
            from doxoade.tools.db_utils import _log_execution, stop_persistence_worker
            _log_execution(
                self.command_name, self.path, self.results,
                self.arguments, execution_time_ms,
                exit_code=exit_code, payload=compressed_payload
            )
            stop_persistence_worker()
        except Exception: pass
        if not self.is_json_output:
            from doxoade.tools.doxcolors import Fore, Style
            duration = (time.monotonic() - self.start_time)
            color = Fore.GREEN if exit_code == 0 else Fore.RED
            label = "✔ Sucesso" if exit_code == 0 else "✘ Falha"
            click.echo(f'{color}{Style.DIM}[{self.command_name}] {label} em {duration:.3f}s{Style.RESET_ALL}')
```

### ⚡ [Hades] `doxoade/chronos.py`
- **Complexity:** 24 | **Status:** stable
- **Functions:** __init__, _scan_tree, run, stop, get_stats, _check_memory_safety, __init__, run, stop, get_hot_lines, __init__, start_command, _atexit_flush, end_command, check_vulcan_efficiency
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import uuid
import time
import threading
import sys
import pstats
import platform
import os
import json
import io
import cProfile
import collections
import atexit
from datetime import datetime, timezone
from doxoade.tools.doxcolors import Fore
from doxoade.core_database import get_db_connection
from doxoade.tools.alexandria.engine import alexandria_write
from doxoade.commands.git_systems.git_workflow import release
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
class ResourceMonitor(threading.Thread):
    def __init__(self, pid):
        super().__init__()
        self.pid = pid
        self.running = True
        self.daemon = True
        self.peaks = {'cpu_percent': 0.0, 'memory_mb': 0.0, 'io_read_start': 0, 'io_write_start': 0, 'io_read_max': 0, 'io_write_max': 0}
    def _scan_tree(self, parent_proc):
        cpu_total = 0.0
        mem_total = 0.0
        r_total = 0
        w_total = 0
        try:
            children = parent_proc.children(recursive=False)
            procs = [parent_proc] + children if children else [parent_proc]
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            procs = [parent_proc]
        for p in procs:
            try:
                cpu_total += p.cpu_percent(interval=None)
                mem_total += p.memory_info().rss
                io_c = p.io_counters()
                r_total += io_c.read_bytes
                w_total += io_c.write_bytes
            except (psutil.NoSuchProcess, psutil.AccessDenied, AttributeError):
                continue
        return (cpu_total, mem_total / (1024 * 1024), r_total, w_total)
    def run(self):
        if not HAS_PSUTIL:
            return
        try:
            parent = psutil.Process(self.pid)
            parent.cpu_percent(interval=None)
            try:
                io_init = parent.io_counters()
                self.peaks['io_read_start'] = io_init.read_bytes
                self.peaks['io_write_start'] = io_init.write_bytes
            except Exception:
                pass
            while self.running:
                cpu, mem, r_tree, w_tree = self._scan_tree(parent)
                if cpu > self.peaks['cpu_percent']:
                    self.peaks['cpu_percent'] = cpu
                if mem > self.peaks['memory_mb']:
                    self.peaks['memory_mb'] = mem
                if r_tree > self.peaks['io_read_max']:
                    self.peaks['io_read_max'] = r_tree
                if w_tree > self.peaks['io_write_max']:
                    self.peaks['io_write_max'] = w_tree
                time.sleep(0.25)
            _, _, r_end, w_end = self._scan_tree(parent)
            self.peaks['io_read_end'] = r_end
            self.peaks['io_write_end'] = w_end
        except (psutil.NoSuchProcess, Exception):
            pass
    def stop(self):
        self.running = False
    def get_stats(self):
        read_bytes = max(0, self.peaks['io_read_max'] - self.peaks['io_read_start'])
        write_bytes = max(0, self.peaks['io_write_max'] - self.peaks['io_write_start'])
        return {'cpu': round(self.peaks['cpu_percent'], 1), 'ram': round(self.peaks['memory_mb'], 1), 'read': round(read_bytes / (1024 * 1024), 3), 'write': round(write_bytes / (1024 * 1024), 3)}
    def _check_memory_safety(self, mem_mb):
        RAM_SAFETY_THRESHOLD = 1024.0
        if mem_mb > RAM_SAFETY_THRESHOLD:
            print(f'\n🚨 {Fore.RED}[AEGIS MEMORY GUARD]{Fore.RESET} Doxoade excedeu limite de segurança (1GB).')
            print('   > Abortando tarefa para evitar instabilidade no Windows.')
            os._exit(1)
class CodeSampler(threading.Thread):
    _NOISE_SUFFIXES = frozenset({'<frozen', 'chronos.py', 'threading.py', 'shadow_matrix.py'})
    def __init__(self, interval=0.025):  
        super().__init__(daemon=True)
        self.interval = interval
        self.running = True
        self.samples = collections.defaultdict(int)
        self.main_thread_id = threading.main_thread().ident
        self.target_thread_id = getattr(chronos_recorder, 'main_thread_id', None) or threading.main_thread().ident
    def run(self):
        lib_path = os.path.dirname(os.__file__).lower().replace('\\', '/')
        noise_check = self._NOISE_SUFFIXES
        while self.running:
            time.sleep(self.interval)
            try:
                frame = sys._current_frames().get(self.main_thread_id)
                while frame:
                    filename = frame.f_code.co_filename
                    norm_file = filename.lower().replace('\\', '/')
                    if any((x in norm_file for x in noise_check)) or norm_file.startswith(lib_path):
                        frame = frame.f_back
                        continue
                    self.samples[os.path.abspath(filename), frame.f_lineno] += 1
                    break
            except Exception:
                import sys as dox_exc_sys
                _, exc_obj, exc_tb = dox_exc_sys.exc_info()
                fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                line_number = exc_tb.tb_lineno
                print(f'\x1b[0m \x1b[1m Filename: {fname}   ■ Line: {line_number} \x1b[31m ■ Exception type: {e} ■ Exception value: {exc_obj} \x1b[0m')
    def stop(self):
        self.running = False
    def get_hot_lines(self, limit=10):
        return sorted(self.samples.items(), key=lambda item: item[1], reverse=True)[:limit]
class ChronosRecorder:
    def __init__(self):
        self.session_uuid = str(uuid.uuid4())
        self.monitor = None
        self.profiler = None
        self.sampler = None
        self.system_context = {}
        self._ended = False
        self._perf_start = None
    def start_command(self, ctx):
        if ctx.invoked_subcommand:
            self.cmd_name = ctx.invoked_subcommand
        else:
            self.cmd_name = ctx.command.name if ctx else 'unknown'
        self.system_context = {'os': platform.system(), 'release': platform.release(), 'arch': platform.machine(), 'python': platform.python_version(), 'processor': platform.processor(), 'cores': psutil.cpu_count() if HAS_PSUTIL else 1}
        self.monitor = ResourceMonitor(os.getpid())
        self.monitor.start()
        self.profiler = cProfile.Profile()
        try:
            self.profiler.enable()
        except ValueError:
            self.profiler = None
            import sys as _sys
            _sys.stderr.write(" \x1b[90m[CHRONOS] Profiler passivo (Flow Ativo).\x1b[0m\n")
        self.sampler = CodeSampler(interval=0.01)
        self.sampler.start()
        self.start_timestamp = datetime.now(timezone.utc).isoformat()
        self.full_cmd = ' '.join(sys.argv)
        self.work_dir = os.getcwd()
        self._perf_start = time.perf_counter()
        self._ended = False
        atexit.register(self._atexit_flush)
    def _atexit_flush(self):
        if self._ended or self._perf_start is None:
            return
        duration_ms = (time.perf_counter() - self._perf_start) * 1000
        exc_type, exc_val, _ = sys.exc_info()
        inferred_code = 0
        if exc_type is not None:
            if issubclass(exc_type, SystemExit):
                inferred_code = exc_val.code if isinstance(exc_val.code, int) else 1 if exc_val.code else 0
            else:
                inferred_code = 1 
        self.end_command(exit_code=inferred_code, duration_ms=duration_ms)
    def end_command(self, exit_code, duration_ms):
        from doxoade.tools.alexandria.engine import alexandria_write
        if self._ended:
            return
        self._ended = True
        if not self.monitor:
            return
        self.monitor.stop()
        self.sampler.stop()
        resources = self.monitor.get_stats()
        hot_lines = self.sampler.get_hot_lines()
        profile_text = ""
        if self.profiler is not None:
            try:
                self.profiler.disable()
                s = io.StringIO()
                ps = pstats.Stats(self.profiler, stream=s).sort_stats('cumulative')
                ps.print_stats(15)
                profile_text = s.getvalue()
            except Exception:
                pass
        top_funcs = []
        for line in profile_text.splitlines():
            if '(' in line and ')' in line and (os.getcwd() in line):
                top_funcs.append(line.strip())
        line_profile_data = []
        for (fname, lineno), hits in hot_lines:
            line_profile_data.append({'file': fname.replace('\\', '/'), 'line': lineno, 'hits': hits})
        if hasattr(self, 'vulcan_stats'):
            self.system_context['vulcan_stats'] = self.vulcan_stats
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='command_history'")
            if not cursor.fetchone():
                conn.close()
                return
            alexandria_write('''
                INSERT INTO command_history 
                (session_uuid, timestamp, command_name, full_command_line, working_dir,
                 exit_code, duration_ms, cpu_percent, peak_memory_mb,
                 io_read_mb, io_write_mb, line_profile_data, system_info)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.session_uuid, self.start_timestamp, self.cmd_name, self.full_cmd, self.work_dir,
                exit_code, duration_ms, resources['cpu'], resources['ram'],
                resources['read'], resources['write'], 
                json.dumps(line_profile_data), json.dumps(self.system_context)
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            from traceback import print_tb as exc_trace
            import sys as dox_exc_sys
            dox_exc_sys.stderr.write(f"\n\x1b[31m[CHRONOS ERROR] Falha ao persistir telemetria: {e}\x1b[0m\n")
            _, exc_obj, exc_tb = dox_exc_sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            line_number = exc_tb.tb_lineno
            print(f'\x1b[0m \x1b[1m Filename: {fname}   ■ Line: {line_number} \x1b[31m ■ Exception type: {e} ■ Exception value: {exc_obj} \x1b[0m')
            exc_trace(exc_tb)
    def check_vulcan_efficiency(self, func_name, py_time, native_time):
        gain = py_time / native_time
        if gain < 1.1:
            pass
chronos_recorder = ChronosRecorder()
```

### ⚡ [Zeus] `doxoade/cli.py`
- **Complexity:** 57 | **Status:** stable
- **Functions:** cli, process_result, selftest_cmd, main, __init__, resolve_command, parse_args, _load_cache, _sanitize, _rebuild_cache, list_commands, format_commands, get_command, _print_fatal_import, patch_param, patched_get_help_record, patched_format_commands, ganesha_parse_args
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import sys
import os
import time
import click
import json
import inspect
import traceback
from pathlib import Path
from importlib import import_module
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.doxcolors import init as init_colors
from doxoade.tools.command_metadata import COMMAND_META, format_help
from doxoade.tools.ganesha_systems import install_ganesha_hook
install_ganesha_hook()
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception as e:
        try:
            from doxoade.tools.error_info import format_traceback
            format_traceback(e, "Encoding Reconfiguration")
        except Exception:
            traceback.print_exception(e)
class DoxoadeLazyGroup(click.Group):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._cache_path = Path(".doxoade/help_cache.json")
        self._help_cache = self._load_cache()
        self._lazy_map = {
            'android': 'doxoade.commands.android:android_group',
            'apicheck': 'doxoade.commands.apicheck:apicheck',
            'asm': 'doxoade.commands.asm_cmd:asm_group',
            'audit': 'doxoade.commands.audit_cmd:audit',
            'auto': 'doxoade.commands.auto:auto',
            'backup': 'doxoade.commands.backup_systems.backup_cmd:backup',
            'blacklist': 'doxoade.commands.hermes_blacklist_cmd:blacklist_group',
            'branch': 'doxoade.commands.git_systems.git_branch:branch',
            'canonize': 'doxoade.commands.canonize:canonize',
            'check': 'doxoade.commands.check:check',
            'clean': 'doxoade.commands.clean:clean',
            'compress': 'doxoade.commands.compress_systems.compress_cmd:compress_file_cmd',
            'consult': 'doxoade.commands.consult_systems.cmd_consult:consult_group',
            'config': 'doxoade.commands.config:config_group',
            'create-pipeline': 'doxoade.commands.utils:create_pipeline',
            'db-query': 'doxoade.commands.db_query:db_query',
            'db': 'doxoade.commands.db_cmd:db_group',
            'debug': 'doxoade.commands.debug:debug',
            'deepcheck': 'doxoade.commands.deepcheck:deepcheck',
            'dependece': 'doxoade.commands.dependency_mod.cmd_dep_mod:dependece_group',
            'diagnose': 'doxoade.commands.diagnose:diagnose',
            'diff': 'doxoade.commands.diff:diff',
            'doctor': 'doxoade.commands.vulcan_cmd.vulcan_command:doctor',
            'doxcolors': 'doxoade.commands.doxcolors_systems.colors_command:doxcolors_cmd',
            'encoding': 'doxoade.commands.encoding:encoding',
            'engine': 'doxoade.commands.engine_cmd:engine_group',
            'fix': 'doxoade.commands.fix:fix',
            'flow': 'doxoade.commands.run:flow_command',
            'git': 'doxoade.commands.git_systems.git_cmd:git_group',
            'git-clean': 'doxoade.commands.git_systems.git_clean:git_clean',
            'git-new': 'doxoade.commands.git_systems.git_new:git_new',
            'git-search': 'doxoade.commands.git_systems.git_search:git_search',
            'global-health': 'doxoade.commands.global_health:global_health',
            'gui': 'doxoade.commands.gui_cmd:gui_group',
            'guicheck': 'doxoade.commands.guicheck:guicheck',
            'hack': 'doxoade.commands.hacking:hack',
            'health': 'doxoade.commands.health:health',
            'hermes':'doxoade.commands.cmd_hermes:hermes_group',
            'history': 'doxoade.commands.history:history',
            'horus': 'doxoade.commands.horus_cmd:horus_group',
            'ide': 'doxoade.commands.mobile_ide:ide',
            'impact-analysis': 'doxoade.commands.impact_analysis:impact_analysis',
            'init': 'doxoade.commands.init_systems.init_cmd:init',
            'install': 'doxoade.commands.install:install',
            'intelligence': 'doxoade.commands.intelligence_systems.intelligence:intelligence',
            'izanami': 'doxoade.commands.izanami_cmd:izanami_group',
            'janus': 'doxoade.commands.janus_cmd:janus_group',
            'kvcheck': 'doxoade.commands.kvcheck:kvcheck',
            'linux': 'doxoade.commands.linux_systems.linux_cmd:linux_group',
            'lan-git': 'doxoade.commands.lan_git.cli_lan_git:lan_git_cli',
            'lua': 'doxoade.commands.lua_cmd.lua_commands:lua_group',
            'doxly': 'doxoade.commands.lite_xl_systems.cmd_lite_xl:lite_xl_group',
            'lite-xl': 'doxoade.commands.lite_xl_systems.cmd_lite_xl:cmd_open',
            'log': 'doxoade.commands.utils:log',
            'macrothon': 'doxoade.commands.macrothon_systems.macrothon_builder:macrothon_group',
            'maestro': 'doxoade.commands.maestro:maestro',
            'merge': 'doxoade.commands.git_systems.git_merge:merge',
            'metal': 'doxoade.commands.janus_cmd.metalcraft:metal_group',
            'mirror': 'doxoade.commands.mirror:mirror',
            'mk': 'doxoade.commands.utils:mk',
            'mlearn': 'doxoade.research.machine_learning.ml_cmd.clones_cli:clones_cli',
            'mody': 'doxoade.commands.moddify:moddify',
            'moduloid': 'doxoade.commands.moduloid_systems.moduloid_acervo:moduloid_group',
            'note': 'doxoade.commands.note_systems.note_cmd:note',
            'os-cmd': 'doxoade.commands.os_cmd:os_group',
            'panel': 'doxoade.commands.panel_command:panel_command',
            'pedia': 'doxoade.commands.pedia:pedia',
            'purge-history': 'doxoade.commands.purge_history:purge_history',
            'pr': 'doxoade.commands.git_systems.git_pr:pr',
            'profile': 'doxoade.commands.telemetry_systems.cmd_profile:cmd_profile',
            'project': 'doxoade.commands.terminal_sys.project_cmd:project_group',
            'python': 'doxoade.commands.python:python',
            'rebuild': 'doxoade.commands.rebuild:rebuild',
            'refactor': 'doxoade.commands.refactor_systems.refactor_command:refactor_group',
            'regret': 'doxoade.commands.regret_systems.cmd_regret:regret_group',
            'release': 'doxoade.commands.git_systems.git_workflow:release',
            'rescue': 'doxoade.commands.rescue_cmd:rescue',
            'retro-forward': 'doxoade.commands.retro_forward_cmd:retro_forward_group',
            'rewind': 'doxoade.commands.backup_systems.rewind:rewind',
            'risk': 'doxoade.commands.risk:risk',
            'run': 'doxoade.commands.run:run',
            'reveng': 'doxoade.commands.reveng_sys.reveng_cmd:reveng_cmd',
            'save': 'doxoade.commands.git_systems.save:save',
            'search': 'doxoade.commands.search:search',
            'security': 'doxoade.commands.security_systems.security_cmd:security',
            'self-test': 'doxoade.commands.self_test:self_test',
            'setup-health': 'doxoade.commands.utils:setup_health_cmd',
            'show-trace': 'doxoade.commands.utils:show_trace',
            'style': 'doxoade.commands.style:style',
            'sync': 'doxoade.commands.git_systems.git_workflow:sync',
            'sysutils-gui': 'doxoade.commands.sysutils_gui_cmd:cmd_sysutils_gui',
            'telemetry': 'doxoade.commands.telemetry_systems.telemetry:telemetry',
            'terminal': 'doxoade.commands.terminal_sys.shell_cmd:terminal',
            'termux-config': 'doxoade.commands.termux_command:termux_config',
            'test': 'doxoade.commands.test:test',
            'timeline': 'doxoade.commands.timeline_systems.timeline_cli:timeline',
            'typhon': 'doxoade.commands.typhon_systems.typhon_cmd:typhon',
            'vault': 'doxoade.commands.vault_cmd:vault_group',
            'venvkeeper': 'doxoade.commands.venvkeeper_systems.venvkeeper:venvkeeper',
            'venv': 'doxoade.commands.terminal_sys.venv_cmd:venv_cmd',
            'vulcan': 'doxoade.commands.vulcan_cmd.vulcan_command:vulcan_group',
            'webcheck': 'doxoade.commands.webcheck:webcheck',
            'websys': 'doxoade.commands.web_systems.cmd_web:web_cmd',
            'wsl': 'doxoade.commands.linux_systems.linux_cmd:linux_group',
        }
    def resolve_command(
        self, ctx: click.Context, args: list
    ):
        cmd_name = click.utils.make_str(args[0]) if args else None
        cmd = self.get_command(ctx, cmd_name)
        if cmd is not None:
            return cmd_name, cmd, args[1:]
        from doxoade.tools.ganesha_systems.ganesha_advisor import GaneshaAdvisor
        GaneshaAdvisor.show_command_suggestion(ctx, self, cmd_name)
        ctx.exit(1)
    def parse_args(self, ctx: click.Context, args: list) -> list:
        if not args or args[0].startswith('-'):
            try:
                return super().parse_args(ctx, args)
            except click.exceptions.UsageError as e:
                error_msg = str(e)
                if "No such option:" in error_msg:
                    wrong_option = error_msg.split("No such option:")[-1].strip()
                    from doxoade.tools.ganesha_systems.ganesha_advisor import GaneshaAdvisor
                    GaneshaAdvisor.show_option_suggestion(ctx, ctx.command, wrong_option)
                    GaneshaAdvisor.show_usage_suggestion(ctx.command, args)
                    ctx.exit(1)
                elif "Missing argument" in error_msg or "Got unexpected extra argument" in error_msg:
                    from doxoade.tools.ganesha_systems.ganesha_advisor import GaneshaAdvisor
                    GaneshaAdvisor.show_usage_suggestion(ctx.command, args)
                    ctx.exit(1)
                raise
        return super().parse_args(ctx, args)
    def _load_cache(self):
        if self._cache_path.exists():
            return json.loads(self._cache_path.read_text())
        return {}
    def _sanitize(self, text: str) -> str:
        import re
        text = re.sub(r'\s*\([^)]*\)', '', text)
        return text.strip()
    def _rebuild_cache(self, force=False):
        import ast
        if '--refresh-help' in sys.argv or force:
            self._help_cache = {}
        base_dir = Path(__file__).resolve().parent.parent
        for name, path in self._lazy_map.items():
            mod_path, attr = path.split(':')
            file_path = base_dir / (mod_path.replace('.', os.sep) + '.py')
            if not file_path.exists():
                self._help_cache[name] = "Comando embutido ou indisponível."
                continue
            try:
                content = file_path.read_text(encoding='utf-8', errors='ignore')
                tree = ast.parse(content)
                doc = None
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        if node.name == attr:
                            doc = ast.get_docstring(node)
                            break
                if doc:
                    raw_doc = doc.strip().split('\n')[0]
                    self._help_cache[name] = self._sanitize(raw_doc)
                else:
                    self._help_cache[name] = ""
            except Exception:
                self._help_cache[name] = ""
        try:
            self._cache_path.parent.mkdir(parents=True, exist_ok=True)
            self._cache_path.write_text(json.dumps(self._help_cache, indent=2), encoding='utf-8')
        except Exception:
            pass
    def list_commands(self, ctx):
        return sorted(self._lazy_map.keys())
    def format_commands(self, ctx, formatter):
        if '--refresh-help' in sys.argv:
            self._rebuild_cache(force=True)
        elif not self._help_cache:
            self._rebuild_cache()
        import textwrap
        with formatter.section("Comandos Disponíveis"):
            for name in sorted(self._lazy_map.keys()):
                desc = self._help_cache.get(name, "")
                color = Fore.CYAN
                if any(x in name for x in ['hack', 'security', 'audit']): color = Fore.RED
                elif any(x in name for x in ['db', 'config', 'venv']): color = Fore.YELLOW
                colored_name = f"  {color}{name:<20}{Style.RESET_ALL}"
                wrapped_desc = textwrap.wrap(desc, width=75)
                if not wrapped_desc:
                    formatter.write(f"{colored_name}\n")
                else:
                    formatter.write(f"{colored_name}{wrapped_desc[0]}\n")
                    for line in wrapped_desc[1:]:
                        formatter.write(f"  {' ':<20}{line}\n")
    def get_command(self, ctx, name):
        if name not in self._lazy_map:
            return None
        module_path, attr_name = self._lazy_map[name].split(':')
        import importlib.util
        try:
            spec = importlib.util.find_spec(module_path)
            if spec and spec.origin:
                with open(spec.origin, 'r', encoding='utf-8') as f:
                    compile(f.read(), spec.origin, 'exec')
        except SyntaxError:
            from doxoade.rescue import activate_protocol
            activate_protocol(traceback.format_exc())
            return None
        except Exception:
            pass
        try:
            try:
                mod = import_module(module_path)
                cmd = getattr(mod, attr_name)
            except ImportError as e:
                from doxoade.tools.route_corrector import RouteCorrector
                corrector = RouteCorrector()
                broken_route = f"{module_path}:{attr_name}"
                analysis = corrector.analyze_broken_route(broken_route)
                report = corrector.format_report(analysis)
                print(report, file=sys.stderr)
                print(f"[ FATAL ] Erro na Matriz de Comando: '{cmd}'", file=sys.stderr)
                print(f" ■ SUBSISTEMA : Intelligence Router", file=sys.stderr)
                print(f" ■ CAUSA      : {e}", file=sys.stderr)
                print(f"\n🐘 [GANESHA AUDITOR] O comando '{cmd}' está registrado, mas sua rota está corrompida!", file=sys.stderr)
                print(f"   ↳ Rota definida:  {module_path}:{attr_name}", file=sys.stderr)
                print(f"   ↳ Erro no import: {e}", file=sys.stderr)
                if analysis['suggestions']:
                    print(f"\n💡 Dica: Verifique a linha correspondente em cli.py e corrija para uma das rotas sugeridas.", file=sys.stderr)
                else:
                    print(f"   💡 Dica: Verifique o mapeamento em cli.py ou execute a auditoria de integridade.", file=sys.stderr)
                sys.exit(1)
            import re
            base_help = getattr(cmd, 'help', None) or self._help_cache.get(name, "")
            if base_help:
                clean_help = re.sub(r'\x1b\[[0-9;]*m', '', base_help)
                clean_help = self._sanitize(clean_help)
                cmd.help = f"{Fore.CYAN}{Style.BRIGHT}{clean_help}{Style.RESET_ALL}"
            def patch_param(p):
                orig_fn = p.get_help_record
                def patched_get_help_record(ctx_inner):
                    record = orig_fn(ctx_inner)
                    if record:
                        opts, help_txt = record
                        colored_opts = f"{Fore.YELLOW}{opts}{Style.RESET_ALL}"
                        colored_help = f"{Fore.WHITE}{Style.DIM}{help_txt}{Style.RESET_ALL}"
                        return (colored_opts, colored_help)
                    return record
                p.get_help_record = patched_get_help_record
                p._dox_patched = True
            for param in cmd.params:
                if not getattr(param, '_dox_patched', False):
                    patch_param(param)
            if isinstance(cmd, click.Group) and not getattr(cmd, '_dox_group_patched', False):
                orig_format_commands = cmd.format_commands
                def patched_format_commands(ctx_inner, formatter):
                    commands = []
                    for sub_name in cmd.list_commands(ctx_inner):
                        sub_cmd = cmd.get_command(ctx_inner, sub_name)
                        if sub_cmd is None:
                            continue
                        help_str = sub_cmd.get_short_help_str(limit=80)
                        if not help_str or help_str == "No help available.":
                            cb = getattr(sub_cmd, 'callback', None)
                            if cb:
                                while hasattr(cb, '__wrapped__'):
                                    cb = cb.__wrapped__
                                if cb:
                                    help_str = inspect.getdoc(cb)
                                if not help_str and cb and hasattr(cb, '__module__'):
                                    try:
                                        import ast
                                        mod_inner = sys.modules.get(cb.__module__)
                                        if mod_inner and hasattr(mod_inner, '__file__'):
                                            fpath = mod_inner.__file__
                                            if fpath.endswith(('.pyd', '.so', '.pyc')):
                                                fpath = os.path.splitext(fpath)[0] + '.py'
                                            if os.path.exists(fpath):
                                                source = open(fpath, 'r', encoding='utf-8', errors='ignore').read()
                                                tree = ast.parse(source)
                                                for node in ast.walk(tree):
                                                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                                                        if (hasattr(cb, '__name__') and node.name == cb.__name__) or \
                                                           (hasattr(sub_cmd, 'name') and node.name == sub_cmd.name):
                                                            help_str = ast.get_docstring(node)
                                                            break
                                    except Exception:
                                        pass
                        if not help_str:
                            help_str = "Sem descrição."
                        else:
                            lines = [line for line in str(help_str).strip().split('\n') if line.strip()]
                            help_str = self._sanitize(lines[0]) if lines else "Sem descrição."
                        colored_sub_name = f"{Fore.CYAN}{sub_name}{Style.RESET_ALL}"
                        colored_sub_desc = f"{Style.DIM}{help_str}{Style.RESET_ALL}"
                        commands.append((colored_sub_name, colored_sub_desc))
                    if commands:
                        with formatter.section("Commands"):
                            formatter.write_dl(commands)
                cmd.format_commands = patched_format_commands
                cmd._dox_group_patched = True
            if not getattr(cmd, '_ganesha_hooked', False):
                original_parse_args = cmd.parse_args
                def ganesha_parse_args(ctx_inner, args_inner):
                    try:
                        return original_parse_args(ctx_inner, args_inner)
                    except click.exceptions.UsageError as e:
                        error_msg = str(e)
                        if "No such option:" in error_msg:
                            wrong_option = error_msg.split("No such option:")[-1].strip()
                            from doxoade.tools.ganesha_systems.ganesha_advisor import GaneshaAdvisor
                            GaneshaAdvisor.show_option_suggestion(ctx_inner, cmd, wrong_option)
                            GaneshaAdvisor.show_usage_suggestion(cmd, args_inner)
                            ctx_inner.exit(1)
                        elif "Missing argument" in error_msg or "Got unexpected extra argument" in error_msg:
                            from doxoade.tools.ganesha_systems.ganesha_advisor import GaneshaAdvisor
                            GaneshaAdvisor.show_usage_suggestion(cmd, args_inner)
                            ctx_inner.exit(1)
                        raise
                cmd.parse_args = ganesha_parse_args
                cmd._ganesha_hooked = True
            return cmd
        except Exception as e:
            if not ctx.resilient_parsing:
                from doxoade.rescue import activate_protocol
                activate_protocol(traceback.format_exc(), exit_code=1)
            self._print_fatal_import(name, e)
            return None
    def _print_fatal_import(self, cmd_name, e):
        _, _, exc_tb = sys.exc_info()
        traceback.print_tb(exc_tb)
        print(f"\033[1;31m\n[ FATAL ] Erro na Matriz de Comando: '{cmd_name}'\033[0m")
        print("\033[1;34m ■ SUBSISTEMA :\033[0m Intelligence Router")
        print(f"\033[1;34m ■ CAUSA      :\033[0m {e}")
@click.group(cls=DoxoadeLazyGroup, invoke_without_command=True)
@click.option('--guard', is_flag=True, help='Verificação de integridade Aegis.')
@click.option('--refresh-help', is_flag=True, help='Força a atualização do cache de descrições.')
@click.option('--pure', is_flag=True, help='Inicia sem Shadow Runtime nem MetaFinder (modo mínimo).')
@click.pass_context
def cli(ctx, guard, refresh_help, pure):
    if not ctx.invoked_subcommand:
        click.echo(ctx.get_help())
        return
    from doxoade.tools.log_filter import CLILogFilter
    CLILogFilter.suppress_db_traces()
    from doxoade.tools.system_utils import auto_vaccinate_env
    auto_vaccinate_env()
    init_colors(autoreset=True)
    ctx.ensure_object(dict)
    from doxoade.tools.db_utils import start_persistence_worker
    start_persistence_worker()
    from doxoade.core_database import init_db
    try:
        init_db()
    except Exception as e:
        click.secho(f'Falha na integridade da base: {e}', fg='red')
        try:
            from doxoade.tools.error_info import format_traceback
            format_traceback(e, "init_db")
        except Exception:
            traceback.print_exception(e)
        sys.exit(1)
    if ctx.invoked_subcommand:
        from doxoade.chronos import chronos_recorder
        ctx.obj['start_time'] = time.perf_counter()
        chronos_recorder.start_command(ctx)
    else:
        click.echo(ctx.get_help())
@cli.result_callback()
def process_result(result, **kwargs):
    ctx = click.get_current_context()
    if ctx.obj and 'start_time' in ctx.obj:
        duration_ms = (time.perf_counter() - ctx.obj['start_time']) * 1000
        exit_code = 0 if sys.exc_info()[0] is None else 1
        from doxoade.chronos import chronos_recorder
        try:
            chronos_recorder.end_command(exit_code, duration_ms)
        except Exception as e:
            try:
                from doxoade.tools.error_info import format_traceback
                format_traceback(e, "process_result - chronos")
            except Exception:
                traceback.print_exception(e)
@cli.command('selftest')
@click.option('--verbose', '-v', is_flag=True)
def selftest_cmd(verbose):
    from doxoade.tools.ganesha_systems.ganesha_selftest import run_all as ganesha_run_all
    import sys
    ok = ganesha_run_all(verbose=verbose)
    sys.exit(0 if ok else 1)
def main():
    os.environ['DOXOADE_AUTHORIZED_RUN'] = '1'
    from doxoade.tools.ganesha_systems import install_ganesha_hook
    install_ganesha_hook()
    if sys.stdout.encoding != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception as e:
            try:
                from doxoade.tools.error_info import format_traceback
                format_traceback(e, "Encoding Reconfiguration")
            except Exception:
                traceback.print_exception(e)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    venv_candidates = [
        os.path.join(project_root, 'venv', 'Lib', 'site-packages'),
        os.path.join(project_root, 'venv', 'lib', 'site-packages'),
    ]
    for venv_path in venv_candidates:
        if os.path.exists(venv_path) and venv_path not in sys.path:
            sys.path.insert(0, venv_path)
            break
    vulcan_bin = os.path.join(os.getcwd(), '.doxoade', 'vulcan', 'bin')
    if os.path.exists(vulcan_bin) and vulcan_bin not in sys.path:
        sys.path.insert(0, vulcan_bin)
    _exit_code = 0
    try:
        cli(obj={})
    except KeyboardInterrupt:
        click.secho('\n[!] Operação cancelada pelo usuário.', fg='yellow')
        _exit_code = 130
    except SystemExit as se:
        _exit_code = se.code if isinstance(se.code, int) else (1 if se.code else 0)
        if _exit_code not in (0, 130):
            from doxoade.rescue import activate_protocol
            error_data = traceback.format_exc()
            if "NoneType" in error_data or not error_data.strip():
                error_data = f"SystemExit: O comando encerrou prematuramente com código {_exit_code}"
            activate_protocol(error_data, exit_code=_exit_code)
        sys.exit(_exit_code)
    except Exception:
        from doxoade.rescue import activate_protocol
        activate_protocol(traceback.format_exc())
        sys.exit(1)
    finally:
        from doxoade.tools.db_utils import stop_persistence_worker
        stop_persistence_worker()
if __name__ == '__main__':
    main()
```

### ⚡ [Zeus] `doxoade/commands/git_systems/git_workflow.py`
- **Complexity:** 25 | **Status:** stable
- **Functions:** _format_git_status, _analyze_impact, release, sync

```python
import sys
import click
from doxoade.tools.doxcolors import Fore, Style
from doxoade.tools.git import _run_git_command
from doxoade.tools.telemetry_tools.logger import ExecutionLogger
from doxoade.commands.git_systems.git_branch import branch
__version__ = '34.2 Alfa (Safe Sync)'
def _format_git_status(status_line):
    if not status_line.strip():
        return ''
    parts = status_line.split('\t')
    if len(parts) < 2:
        return status_line
    code = parts[0][0]
    file = parts[1]
    if code == 'A':
        return f'{Fore.GREEN}[NOVO] {file}{Style.RESET_ALL}'
    if code == 'M':
        return f'{Fore.YELLOW}[MODIFICADO] {file}{Style.RESET_ALL}'
    if code == 'D':
        return f'{Fore.RED}[DELETADO] {file} (PERIGO!){Style.RESET_ALL}'
    if code == 'R':
        return f'{Fore.CYAN}[RENOMEADO] {file}{Style.RESET_ALL}'
    return f'[{code}] {file}'
def _analyze_impact(remote, branch):
    click.echo(Fore.WHITE + '\n🔍 [SAFE MODE] Analisando impacto da sincronização...')
    _run_git_command(['fetch', remote])
    remote_ref = f'{remote}/{branch}'
    incoming_changes = _run_git_command(['diff', '--name-status', f'HEAD..{remote_ref}'], capture_output=True)
    outgoing_changes = _run_git_command(['diff', '--name-status', f'{remote_ref}..HEAD'], capture_output=True)
    has_danger = False
    click.echo(Fore.CYAN + '\n📥 [INCOMING] O que o SERVIDOR fará no seu PC (Pull):')
    if incoming_changes and incoming_changes.strip():
        for line in incoming_changes.splitlines():
            formatted = _format_git_status(line)
            click.echo(f'   {formatted}')
            if '[DELETADO]' in formatted:
                has_danger = True
    else:
        click.echo(Fore.WHITE + Style.DIM + '   (Nenhuma alteração vinda do servidor)')
    click.echo(Fore.MAGENTA + '\n📤 [OUTGOING] O que VOCÊ fará no Servidor (Push):')
    if outgoing_changes and outgoing_changes.strip():
        for line in outgoing_changes.splitlines():
            formatted = _format_git_status(line)
            click.echo(f'   {formatted}')
            if '[DELETADO]' in formatted:
                has_danger = True
    else:
        click.echo(Fore.WHITE + Style.DIM + '   (Nenhuma alteração local para enviar)')
    if has_danger:
        click.echo(Fore.RED + Style.BRIGHT + '\n🚨 ALERTA: Existem arquivos marcados para DELEÇÃO!')
        click.echo(Fore.RED + '   Verifique se isso é intencional antes de prosseguir.')
    click.echo(Fore.WHITE + '-' * 60)
    if click.confirm(Fore.YELLOW + 'Deseja aplicar estas alterações (Pull + Push)?'):
        return True
    return False
@click.command('release')
@click.pass_context
@click.argument('version')
@click.argument('message')
@click.option('--remote', default='origin', help='Nome do remote Git.')
def release(ctx, version, message, remote):
    with ExecutionLogger('release', '.', ctx.params) as logger:
        click.echo(Fore.CYAN + f'--- [RELEASE] Criando tag Git para versão {version} ---')
        if not _run_git_command(['tag', version, '-a', '-m', message]):
            logger.add_finding('error', 'Falha ao criar a tag Git local.')
            sys.exit(1)
        click.echo(Fore.GREEN + f"[OK] Tag Git '{version}' criada com sucesso.")
        if _run_git_command(['push', remote, version]):
            click.echo(Fore.GREEN + f"[OK] Tag '{version}' enviada para o remote '{remote}'.")
        else:
            logger.add_finding('warning', f"Falha ao enviar a tag para o remote '{remote}'.")
@click.command('sync')
@click.pass_context
@click.option('--remote', default='origin', help='Nome do remote Git.')
@click.option('--force', is_flag=True, help='Força o envio das alterações (git push --force).')
@click.option('--safe', is_flag=True, help='Modo seguro: Analisa e pede confirmação antes de alterar arquivos.')
def sync(ctx, remote, force, safe):
    with ExecutionLogger('sync', '.', ctx.params) as logger:
        click.echo(Fore.CYAN + f"--- [SYNC] Sincronizando branch com o remote '{remote}' ---")
        current_branch = _run_git_command(['branch', '--show-current'], capture_output=True)
        if not current_branch:
            current_branch = _run_git_command(['rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True)
        if not current_branch or 'HEAD' in current_branch:
            logger.add_finding('error', 'Não foi possível determinar o branch atual (Detached HEAD?).')
            sys.exit(1)
        current_branch = current_branch.strip()
        if safe:
            if not _analyze_impact(remote, current_branch):
                click.echo(Fore.YELLOW + '\n[SYNC] Operação cancelada pelo usuário.')
                sys.exit(0)
        click.echo(Fore.YELLOW + '\nPasso 1: Puxando as últimas alterações (git pull)...')
        if not _run_git_command(['pull', '--no-edit', remote, current_branch]):
            click.echo(Fore.RED + "[AVISO] 'git pull' falhou (possível divergência de histórico).")
            if not force:
                logger.add_finding('error', "Falha ao executar 'git pull'. Use --force se deseja sobrescrever o remote (CUIDADO).")
                sys.exit(1)
            else:
                click.echo(Fore.YELLOW + '   > Ignorando falha no pull devido à flag --force.')
        else:
            click.echo(Fore.GREEN + '[OK] Repositório local atualizado.')
        click.echo(Fore.YELLOW + '\nPasso 2: Enviando alterações locais (git push)...')
        status_output = _run_git_command(['status', '-sb'], capture_output=True) or ''
        is_ahead = 'ahead' in status_output
        if force:
            click.echo(Fore.RED + Style.BRIGHT + f"   > [ATENÇÃO] Modo FORCE ativado. Sobrescrevendo histórico no remote '{remote}'...")
            push_args = ['push', '--force', remote, current_branch]
        else:
            push_args = ['push', remote, current_branch]
        if not is_ahead and (not force) and ('behind' not in status_output):
            click.echo(Fore.GREEN + '[OK] Nenhum commit local novo para enviar.')
        elif not _run_git_command(push_args):
            logger.add_finding('error', "Falha ao executar 'git push'.")
            sys.exit(1)
        else:
            msg_success = '[OK] Envio forçado concluído com sucesso.' if force else '[OK] Commits locais enviados com sucesso.'
            click.echo(Fore.GREEN + msg_success)
```

### ⚡ [Zeus] `doxoade/core_database.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** get_db_connection, _m_v1_v3_core, _m_v4_v9_incidents, _m_v10_v14_genesis, _m_v15_chronos, _m_v19_payloads, _m_v20_nexus_vault, _m_v21_operational_logs, _m_v22_moduloid_acervo, _m_v23_hades_optimization_and_lexicon, _m_v24_lexicon_expansion, _m_v132_lexicon_expansion, _m_v134_incident_schema_repair, _apply_incremental_patches, _log_execution, init_db, get_db_stats, optimize_database, get_db_path, start_persistence_worker, get_active_db_path, _resolve_db_logic, _validate_dynamic_payload, alexandria_write

```python
# -*- coding: utf-8 -*-
import click
import zlib
import json
import time
import sys
import os
from pathlib import Path
import sqlite3 as real_sqlite3
import doxoade.tools.aegis.nexus_db as sqlite3  
from doxoade.tools.core_locator import CORE_ROOT, GLOBAL_DATA_DIR, GLOBAL_DB_FILE
from doxoade.tools.error_info             import formated_traceback
from doxoade.tools.alexandria.engine      import alexandria_write
from doxoade.tools.telemetry_tools.logger import chief_heartbeat
from doxoade.tools.filesystem             import _find_project_root
DOXOADE_INSTALL_DIR = Path(__file__).resolve().parents[1]
current_exec = os.environ.get("DOXOADE_PROJECT_ROOT", os.getcwd())
TARGET_ROOT = Path(_find_project_root(current_exec))
PROJECT_ROOT = Path(__file__).resolve().parents[1] 
BASE_DIR = Path(__file__).resolve().parent
PACKAGE_ROOT = Path(__file__).resolve().parent
DOXOADE_GLOBAL_DIR = Path.home() / ".doxoade"
DB_DIR = GLOBAL_DATA_DIR
DB_FILE = GLOBAL_DB_FILE
DB_VERSION = 135
_CACHED_DB_PATH = None
_LOG_QUEUE = None
if os.environ.get("VULCAN_VERBOSE") == "1":
    click.echo(f"[DB-TRACE] 📡 Beacon travou o DB Global em: {DB_FILE}")
    click.echo(f"[DB-TRACE] 🏭 Core Root detectado em: {CORE_ROOT}")
def get_db_connection():
    if not DB_FILE.parent.exists():
        DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    import doxoade.tools.aegis.nexus_db as sqlite3
    import inspect
    try:
        stack = inspect.stack()
        caller_path = stack[1].filename if len(stack) > 1 else "unknown"
        caller_name = os.path.basename(caller_path)
    except Exception:
        caller_name = "internal"
    db_verbose = os.environ.get("DOXOADE_DATABASE_VERBOSE") == "1"
    quiet_boot = os.environ.get("DOXOADE_QUIET_BOOT") == "1"
    if db_verbose and not quiet_boot:
        print(f"\x1b[90m[DB-TRACE] Conexão aberta por: {caller_name}\x1b[0m")
        print(f"\x1b[90m[HADES:CONNECT] {DB_FILE}\x1b[0m")
    t0 = time.perf_counter()
    conn = sqlite3.connect(str(DB_FILE), check_same_thread=False, timeout=30.0)
    try:
        from doxoade.tools.telemetry_tools.logger import chief_heartbeat
        chief_heartbeat("HADES", "DB_CONNECTION_OPEN", {"path": str(DB_FILE), "by": caller_name})
    except Exception:
        pass
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA cache_size=-4000")
    if os.environ.get("DOXOADE_HORUS_ACTIVE") == "1":
        conn.execute("PRAGMA synchronous=FULL")
    else:
        conn.execute("PRAGMA synchronous=NORMAL")
    conn.row_factory = sqlite3.Row
    return conn
def _m_v1_v3_core(cursor):
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS events (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, doxoade_version TEXT,\n        command TEXT NOT NULL, project_path TEXT NOT NULL, execution_time_ms REAL, status TEXT\n    );')
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS findings (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, event_id INTEGER NOT NULL, severity TEXT NOT NULL,\n        message TEXT NOT NULL, details TEXT, file TEXT, line INTEGER, finding_hash TEXT,\n        category TEXT, FOREIGN KEY (event_id) REFERENCES events (id)\n    );')
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS solutions (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, finding_hash TEXT NOT NULL UNIQUE,\n        stable_content TEXT NOT NULL, commit_hash TEXT NOT NULL, project_path TEXT NOT NULL,\n        timestamp TEXT NOT NULL, file_path TEXT NOT NULL, message TEXT, error_line INTEGER\n    );')
def _m_v4_v9_incidents(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS open_incidents (
            finding_hash TEXT PRIMARY KEY,
            file_path TEXT NOT NULL,
            commit_hash TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            project_path TEXT NOT NULL DEFAULT '',
            message TEXT NOT NULL DEFAULT '',
            line INTEGER,
            severity TEXT DEFAULT 'WARNING',
            category TEXT
        );
    """)
def _m_v10_v14_genesis(cursor):
    cursor.execute("\n    CREATE TABLE IF NOT EXISTS solution_templates (\n        id INTEGER PRIMARY KEY AUTOINCREMENT,\n        problem_pattern TEXT NOT NULL UNIQUE,\n        solution_template TEXT NOT NULL,\n        category TEXT NOT NULL,\n        confidence INTEGER DEFAULT 1,\n        created_at TEXT NOT NULL,\n        type TEXT DEFAULT 'HARDCODED',\n        diff_pattern TEXT\n    );")
def _m_v15_chronos(cursor):
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS command_history (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, session_uuid TEXT NOT NULL,\n        timestamp TEXT NOT NULL, command_name TEXT NOT NULL,\n        full_command_line TEXT NOT NULL, working_dir TEXT NOT NULL,\n        exit_code INTEGER, duration_ms REAL, cpu_percent REAL DEFAULT 0,\n        peak_memory_mb REAL DEFAULT 0, io_read_mb REAL DEFAULT 0,\n        io_write_mb REAL DEFAULT 0, profile_data TEXT, system_info TEXT,\n        line_profile_data TEXT\n    );')
    cursor.execute('\n    CREATE TABLE IF NOT EXISTS file_audit (\n        id INTEGER PRIMARY KEY AUTOINCREMENT, command_id INTEGER NOT NULL,\n        file_path TEXT NOT NULL, operation_type TEXT NOT NULL,\n        diff_content TEXT, backup_path TEXT,\n        FOREIGN KEY (command_id) REFERENCES command_history (id)\n    );')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_cmd_hist_ts ON command_history(timestamp);')
def _m_v19_payloads(cursor):
    try:
        cursor.execute('ALTER TABLE command_history ADD COLUMN compressed_payload BLOB;')
    except Exception as e:
        import sys as _dox_sys, os as _dox_os
        from traceback import print_tb as exc_trace
        exc_obj, exc_tb = _dox_sys.exc_info()
        f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        exc_trace(exc_tb)
        print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: _m_v19_payloads\033[0m")
        print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
def _m_v20_nexus_vault(cursor):
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vault_config (
            key TEXT PRIMARY KEY,
            value TEXT,
            salt TEXT
        );
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vault_session (
            id INTEGER PRIMARY KEY,
            unlocked_until TEXT, -- Timestamp de expiração
            session_key TEXT
        );
    ''')
def _m_v21_operational_logs(cursor):
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operational_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            subsystem TEXT NOT NULL,
            action TEXT NOT NULL,
            data TEXT,
            pid INTEGER
        );
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_op_logs_ts ON operational_logs(timestamp);')
def _m_v22_moduloid_acervo(cursor):
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS moduloid_acervo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            category TEXT,
            filename TEXT,
            docstring TEXT,
            capabilities TEXT, -- JSON com lista de funções extraídas
            version INTEGER DEFAULT 1,
            last_updated DATETIME,
            origin_project TEXT
        );
    ''')
def _m_v23_hades_optimization_and_lexicon(cursor):
    click.secho("⚒️  [HADES] Injetando Motores de Performance e Acervo...", fg='cyan')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_findings_hash ON findings(finding_hash);')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_findings_event ON findings(event_id);')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_path ON events(project_path);')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS knowledge_lexicon (
            finding_hash TEXT PRIMARY KEY,
            message TEXT NOT NULL,
            category TEXT,
            first_seen TEXT,
            last_seen TEXT,
            occurrence_count INTEGER DEFAULT 1,
            solution_id INTEGER,
            tags TEXT,
            FOREIGN KEY (solution_id) REFERENCES solutions(id)
        );
    ''')
    cursor.execute('ANALYZE;')
def _m_v24_lexicon_expansion(cursor):
    try:
        cursor.execute('ALTER TABLE knowledge_lexicon ADD COLUMN snippet_broken TEXT;')
        cursor.execute('ALTER TABLE knowledge_lexicon ADD COLUMN snippet_fixed TEXT;')
        cursor.execute('ALTER TABLE knowledge_lexicon ADD COLUMN diff_patch TEXT;')
    except Exception as e: print(e)
def _m_v132_lexicon_expansion(cursor):
    click.secho("💎 [HADES] Expandindo Córtex de Conhecimento...", fg='cyan')
    cols = [
        ('knowledge_lexicon', 'snippet_broken', 'TEXT'),
        ('knowledge_lexicon', 'snippet_fixed', 'TEXT'),
        ('knowledge_lexicon', 'diff_patch', 'TEXT')
    ]
    for table, col, col_type in cols:
        try:
            cursor.execute(f'ALTER TABLE {table} ADD COLUMN {col} {col_type};')
        except sqlite3.OperationalError: pass
def _m_v134_incident_schema_repair(cursor):
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_incidents_hash ON open_incidents(finding_hash);')
def _apply_incremental_patches(cursor, current_version):
    alterations = [
        (2, 'ALTER TABLE findings ADD COLUMN category TEXT;'),
        (6, "ALTER TABLE solutions ADD COLUMN message TEXT NOT NULL DEFAULT '';"),
        (12, 'ALTER TABLE open_incidents ADD COLUMN category TEXT;'),
        (135, "ALTER TABLE open_incidents ADD COLUMN severity TEXT DEFAULT 'WARNING';"),
    ]
    for ver, sql in alterations:
        if current_version < ver:
            try:
                cursor.execute(sql)
            except sqlite3.OperationalError:
                pass  
def _log_execution(command_name, path, results, arguments, execution_time_ms, exit_code=0):
    start_persistence_worker()
    from datetime import datetime, timezone
    import uuid
    payload_data = {
        "input": {
            "cwd": os.path.abspath(path),
            "args": arguments,
            "full_argv": sys.argv
        },
        "output": {
            "findings": results.get('findings', []), 
            "summary": results.get('summary', {})
        }
    }
    json_bytes = json.dumps(payload_data).encode('utf-8')
    compressed = zlib.compress(json_bytes, level=6)
    _ts = datetime.now(timezone.utc).isoformat()
    _session = uuid.uuid4().hex
    _query = '''
        INSERT INTO command_history 
        (session_uuid, timestamp, command_name, full_command_line, working_dir, exit_code, duration_ms, compressed_payload)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    '''
    _params = (
        _session, _ts, command_name, " ".join(sys.argv), 
        os.path.abspath(path), exit_code, execution_time_ms, compressed
    )
    _LOG_QUEUE.put((_query, _params))
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY)")
        cursor.execute("SELECT version FROM schema_version")
        row = cursor.fetchone()
        if not row:
            current_version = 0
            cursor.execute("INSERT INTO schema_version (version) VALUES (0)")
            _m_v1_v3_core(cursor)
            _m_v4_v9_incidents(cursor)
            _m_v10_v14_genesis(cursor)
            _m_v15_chronos(cursor)
            _m_v19_payloads(cursor)
            _m_v20_nexus_vault(cursor)
            _m_v21_operational_logs(cursor)
            _m_v22_moduloid_acervo(cursor)
            _m_v23_hades_optimization_and_lexicon(cursor)
            _m_v24_lexicon_expansion(cursor)
            _m_v132_lexicon_expansion(cursor)
            _m_v134_incident_schema_repair(cursor)
            cursor.execute("UPDATE schema_version SET version = 135")
            conn.commit()
            current_version = 135
        else:
            current_version = row[0]
        _apply_incremental_patches(cursor, current_version)
        conn.commit()
    except Exception as e:
        from doxoade.tools.error_info import formated_traceback
        formated_traceback(e, "erro no database - init_db")
    finally:
        conn.close()
def get_db_stats():
    conn = get_db_connection()
    stats = {}
    try:
        stats['integrity'] = alexandria_write("PRAGMA integrity_check").fetchone()[0]
        stats['page_count'] = alexandria_write("PRAGMA page_count").fetchone()[0]
        stats['page_size'] = alexandria_write("PRAGMA page_size").fetchone()[0]
        stats['freelist_count'] = alexandria_write("PRAGMA freelist_count").fetchone()[0]
        stats['size_mb'] = round((stats['page_count'] * stats['page_size']) / (1024 * 1024), 2)
        stats['bloat_pct'] = round((stats['freelist_count'] / stats['page_count']) * 100, 2) if stats['page_count'] > 0 else 0
        tables = ['events', 'findings', 'command_history', 'knowledge_lexicon']
        stats['counts'] = {}
        for t in tables:
            try:
                stats['counts'][t] = alexandria_write(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            except Exception as e:
                import sys as _dox_sys, os as _dox_os
                from traceback import print_tb as exc_trace
                exc_obj, exc_tb = _dox_sys.exc_info()
                f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                line_n = exc_tb.tb_lineno
                exc_trace(exc_tb)
                print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: get_db_stats\033[0m")
                print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
    finally:
        if conn:
            conn.close()
    return stats
def optimize_database():
    conn = get_db_connection()
    try:
        click.secho("🧹 [HADES] Iniciando compactação e recalibração...", fg='cyan')
        alexandria_write("VACUUM")
        alexandria_write("ANALYZE")
        return True
    except Exception as e:
        click.echo(f"Erro na otimização: {e}")
        return False
    finally:
        conn.close()
def get_db_path():
    return GLOBAL_DB_FILE
def start_persistence_worker():
    from .tools.db_utils import start_persistence_worker as start_real
    start_real()
def get_active_db_path():
    return GLOBAL_DB_FILE
def _resolve_db_logic():
    return GLOBAL_DB_FILE
def _validate_dynamic_payload(payload: str, mode: str):
    if os.environ.get('DOXOADE_AUTHORIZED_RUN') == '1':
        return 
    payload_clean = payload.replace(" ", "").replace("\t", "").lower()
def alexandria_write(query, params=()):
    from doxoade.tools.alexandria.engine import alexandria
    q = query.strip().upper()
    if q.startswith(('SELECT', 'PRAGMA', 'EXPLAIN')):
        from doxoade.core_database import get_db_connection
        conn = get_db_connection()
        try:
            return conn.execute(query, params)
        finally:
            pass  
    alexandria.enqueue(query, params)
DB_FILE = get_active_db_path()
```

### ⚡ [Zeus] `doxoade/rescue.py`
- **Complexity:** 111 | **Status:** stable
- **Functions:** _collect_fixes_for_crime, _fix_workflow, _extract_contract, _recover_syntax_source, _direct_report, _correct_crime_scene, _read_trace, _mine_traceback, _get_snippet, _open_npp, _view_align, _find_production_source, get_code_context, _find_remedy_in_lexicon, analyze_crash, _interactive_inspection, _render_io_analysis, _render_tactical_dossier, activate_protocol, _walk, show_keys, __getattr__
- **⚠️ Technical Debt:** 0 tags, 3 ProDeNov violations

```python
# -*- coding: utf-8 -*-
# doxoade/doxoade/rescue.py
import os
import subprocess
import click
import re
import sys
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

try:
    from doxoade.tools.doxcolors import Fore, Style, Back
except Exception:
    class _NoColor:
        def __getattr__(self, _): return ''
    Fore = _NoColor(); Style = _NoColor()

from doxoade.tools.aegis.aegis_utils import restricted_safe_exec

# --- CONSTANTES TÁTICAS (Chief-Gold Standard) ---
C, M, Y, R, W, G, RST = (Fore.CYAN+Style.BRIGHT, Fore.MAGENTA+Style.BRIGHT, 
                         Fore.YELLOW+Style.BRIGHT, Fore.RED+Style.BRIGHT, 
                         Fore.WHITE+Style.BRIGHT, Fore.GREEN+Style.BRIGHT, Style.RESET_ALL)

WIN_SIGNALS = {
  3221225477: ("AccessViolation (0xc0000005)", "Tentativa ilegal de violar a RAM física."),
  3221225481: ("DivideByZero", "Erro aritmético de hardware."),
  3221225621: ("StackOverflow", "A pilha de recursão explodiu."),
  3221226505: ("StackBufferOverrun (0xc0000409)", "A integridade da pilha foi destruída (Stack Smashing).")
}

_CONTRACT_ERRORS = {'KeyError', 'AttributeError', 'IndexError'}

_LAUDOS = {
  'ModuleNotFoundError':('Falha de Suprimentos', 'Módulo inexistente no ambiente.'),
  'FileNotFoundError':  ('Recurso Ausente',      'Arquivo/diretório não localizado.'),
  'IndentationError':   ('Violação de Gramática','Recuo de blocos inconsistente.'),
  'PermissionError':    ('Bloqueio de Aegis',    'Permissão negada pelo sistema.'),
  
  'AttributeError': ('Falha de Contrato',    'Atributo inexistente no objeto.'),
  'SyntaxError':    ('Violação de Gramática','Código possui erro de sintaxe'),
  'ImportError':    ('Falha de Suprimentos', 'Módulo/símbolo não pôde ser importado.'),
  'IndexError':     ('Falha de Contrato',    'Índice fora dos limites garantidos.'),
  'KeyError':       ('Falha de Contrato',    'Chave inexistente em estrutura de dados.'),
}

# ──────────────────────────── AUXILIARES ───────────────────────────

def _collect_fixes_for_crime(info):
    try:
        import contextlib, io as _io
        from doxoade.commands.check_systems.check_io import CheckIO
        from doxoade.commands.check_systems.check_state import CheckState
        from doxoade.commands.check_systems.check_engine import run_audit_engine
        io_ = CheckIO(info['file'])
        state = CheckState(root=io_.project_root, target_path=io_.target_abs, is_full_power=True)
        buf = _io.StringIO()
        with contextlib.redirect_stdout(buf):  # mantém o Lázaro limpo
            run_audit_engine(state, io_, full_power=True)
        return [f for f in state.findings
                if f.get('line') == info.get('line') and f.get('suggestion_action')]
    except Exception:
        return []

def _fix_workflow(info):
    fixes = _collect_fixes_for_crime(info)
    with open(info['file'], 'r', encoding='utf-8', errors='replace') as fh:
        lines = fh.readlines()
    # Candidato extra: correção de contrato (chave errada → chave real)
    ct = info.get('contract') or {}
    if ct.get('hint') and info.get('line'):
        idx = info['line'] - 1
        if idx < len(lines):
            fixes = list(fixes) + [{
                'line': info['line'],
                'suggestion_action': 'FIX_CONTRACT_KEY',
                'suggestion_content': lines[idx].strip().replace(ct['assumed'], ct['hint']),
            }]
    if not fixes:
        print(f"  {Y}⚠ Nenhuma correção automática mapeada para a linha do crime.{RST}")
        return
    for f in fixes:  # --- DRY-RUN ---
        idx = f['line'] - 1
        orig = lines[idx].rstrip('\n') if idx < len(lines) else ''
        indent = orig[:len(orig) - len(orig.lstrip())]          # ← preserva o recuo
        print(f"\n  {C}■ DRY-RUN [{f['suggestion_action']}] {os.path.basename(info['file'])}:{f['line']}{RST}")
        print(f"    {R}- {orig}{RST}")
        print(f"    {G}+ {indent}{f['suggestion_content'].strip()}{RST}")   # ← prévia fiel
    if input(f"\n  {W}Aplicar correções? [y/N]: {RST}").strip().lower() != 'y':
        print(f"  {Y}✔ Dry-run encerrado sem alterações.{RST}")
        return
    for f in fixes:  # --- APLICAÇÃO ---
        idx = f['line'] - 1
        if idx >= len(lines):
            continue
        indent = lines[idx][:len(lines[idx]) - len(lines[idx].lstrip())]
        lines[idx] = indent + f['suggestion_content'].strip() + '\n'
    new_src = ''.join(lines)
    try:
        compile(new_src, info['file'], 'exec')  # Ma'at: nunca salvar código quebrado
    except SyntaxError as e:
        print(f"  {R}✘ Correção abortada: geraria SyntaxError ({e}).{RST}")
        return
    with open(info['file'], 'w', encoding='utf-8') as fh:
        fh.write(new_src)
    print(f"  {G}✔ Correção aplicada em {os.path.basename(info['file'])}. Ma'at restaurada.{RST}")

def _extract_contract(crime):
    if not crime:
        return None
    m = re.search(r"([\w\.]+)\[['\"](.+?)['\"]\]", crime.get('code', ''))
    if not m:
        return None
    target, assumed = m.group(1), m.group(2)
    contract = {'target': target, 'assumed': assumed, 'keys': [], 'hint': None}
    try:
        import ast, difflib
        with open(crime['file'], 'r', encoding='utf-8', errors='ignore') as f:
            tree = ast.parse(f.read())
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) \
               and node.lineno <= crime['line'] <= (node.end_lineno or node.lineno):
                if target.endswith('params'):  # contrato Click: args da função
                    contract['keys'] = [a.arg for a in node.args.args if a.arg not in ('self', 'cls', 'ctx')]
                else:                          # contrato de dict: literal atribuído ao alvo
                    var_name = target.split('.')[-1]
                    for sub in ast.walk(node):
                        if isinstance(sub, ast.Assign) and isinstance(sub.value, ast.Dict):
                            if any(isinstance(t, ast.Name) and t.id == var_name for t in sub.targets):
                                contract['keys'] = [str(k.value) for k in sub.value.keys if isinstance(k, ast.Constant)]
                break
    except Exception:
        pass
    if contract['keys']:
        close = difflib.get_close_matches(assumed, contract['keys'], n=1, cutoff=0.4)
        contract['hint'] = close[0] if close else None
    return contract

def _recover_syntax_source(frames: list, crime: Optional[dict]) -> Optional[str]:
    if not crime:
        return None
    if crime.get('file') not in ('<unknown>', '<string>', '<stdin>', '<frozen>'):
        return None

    PATTERNS = (
        r"open\(\s*['\"]([^'\"]+\.py)['\"]",
        r"Path\(\s*['\"]([^'\"]+\.py)['\"]\s*\)\.read",
        r"compile\([^,]+,\s*['\"]([^'\"]+\.py)['\"]",
        r"py_compile\.compile\(\s*['\"]([^'\"]+\.py)['\"]",
    )

    for frame in reversed(frames):
        if frame.get('file') == crime.get('file'):
            continue
        code = frame.get('code', '')
        for pat in PATTERNS:
            m = re.search(pat, code)
            if m:
                return m.group(1)
    return None

def _direct_report(trace, mined, exit_code: int = 1):
    mined = mined or {}
    crime = mined.get('crime')
    sep = '_' * 110
    evento = hashlib.md5(trace.encode('utf-8', 'ignore')).hexdigest()[:8].upper()
    laudo, _desc = _LAUDOS.get(mined.get('error_type', ''), ('Falha Desconhecida', ''))

    out = sys.stderr
    out.write(f"\n{C}{sep}{RST}\n")
    out.write(f"  {W}🆔 ID EVENTO : {RST}{Y}{evento:<12}{RST} "
              f"{W}🚪 EXIT CODE : {RST}{Y}{exit_code}{RST}\n")
    out.write(f"  {C}■ CAUSA RAIZ : {RST}{R}{laudo}{RST} "
              f"{W}({mined.get('error_type', '?')}: {mined.get('error_msg', '')}){RST}\n")
    if crime:
        out.write(f"  {C}■ CENA DO CRIME : {RST}{Y}{os.path.basename(crime['file'])}{RST}"
                  f" | {Y}COORDENADA: {crime['file']}:{crime['line']}{RST}\n")
        snip = _get_snippet(crime['file'], crime['line'], ctx=1)
        if snip:
            out.write(snip + '\n')
    ct = _extract_contract(crime)
    if ct and ct.get('hint'):
        out.write(f"{G}   ✔ contrato real oferece '{ct['hint']}' "
                  f"(não '{ct['assumed']}'){RST}\n")
    out.write(f"{sep}\n")
    out.write(f"{R}--- [LOG BRUTO] ---{RST}\n{trace}\n{R}-------------------{RST}\n")
    out.flush()
    sys.exit(exit_code if exit_code is not None else 1)

def _correct_crime_scene(info: dict, trace: str) -> dict:
    mined = _mine_traceback(trace)
    crime = (mined or {}).get('crime')
    if not crime:
        return info

    info['file'] = crime['file']
    info['line'] = crime['line']
    info['chain'] = [(fr['ctx'], f"{fr['file']}:{fr['line']}") for fr in mined.get('frames', [])]

    # ⚖️ ESCLARECIMENTO DE CONTRATO (Ma'at / Hera)
    if mined.get('error_type') in _CONTRACT_ERRORS:
        info['technical_error'] = 'FALHA_DE_CONTRATO'
        info['explanation'] = (
            f"{mined['error_type']}: o código assumiu uma garantia que o contrato não oferece "
            f"(chave/atributo/índice inexistente). {mined['error_msg']}"
        )
        info['contract'] = _extract_contract(crime)
        
    return info

def _read_trace(trace):
    if trace and os.path.exists(str(trace)):
        with open(trace, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()
    return trace or ''

def _mine_traceback(trace):
    if not trace:
        return None
    frames = [{
        'file': m.group('file'), 'line': int(m.group('line')),
        'ctx': (m.group('ctx') or '<compile>').strip(),
        'code': m.group('code').strip(),
    } for m in re.finditer(
        r'File "(?P<file>.+?)", line (?P<line>\d+)(?:, in (?P<ctx>.+?))?\s*\n\s*(?P<code>.+)',
        trace)]
    err = re.search(r'\n([A-Za-z_]+(?:Error|Exception)): (.+)', trace)
    if not err:
        err = re.search(r'\n([A-Za-z_]+): (.+)', trace)
    if not err:
        return None
    # Lista de exclusão de infraestrutura/sandbox interno
    FRAMEWORK_IGN = ('tools/aegis', 'tools\\aegis', 'aegis_utils.py', 'aegis_core.py', 
                     'commands/run.py', 'commands\\run.py', 'rescue.py', '<frozen')
    
    user_frames = [
        f for f in frames 
        if not any(ign in f['file'].replace('\\', '/') for ign in FRAMEWORK_IGN)
    ]
    
    # Elege o frame do usuário mais profundo; se não houver, cai para o último frame
    crime = user_frames[-1] if user_frames else (frames[-1] if frames else None)

    # FIX: syntax-recovery — ast.parse sem filename= reporta <unknown>
    if crime and crime.get('file') in ('<unknown>', '<string>', '<stdin>', '<frozen>'):
        recovered = _recover_syntax_source(frames, crime)
        if recovered:
            p = Path(recovered)
            if not p.is_absolute():
                candidate = Path.cwd() / recovered
                if candidate.exists():
                    recovered = str(candidate)
            crime = {**crime, 'file': recovered}
            try:
                with open(recovered, 'r', encoding='utf-8', errors='replace') as fh:
                    lines = fh.readlines()
                if 0 < crime['line'] <= len(lines):
                    crime['code'] = lines[crime['line'] - 1].strip()
            except Exception:
                pass

    out = {
        'frames': frames,
        'crime': crime,
        'error_type': err.group(1),
        'error_msg': err.group(2).strip(),
        'message': err.group(2).strip(),
    }
    # Chaves legadas (compatibilidade com consumers antigos)
    if crime:
        out.update({'file': crime['file'], 'line': crime['line'],
                    'context': crime['ctx'], 'code': crime['code']})
    else:
        out.update({'file': None, 'line': None, 'context': None, 'code': None})
    return out

def _get_snippet(file_path, line, ctx=2):
    try:
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
        out = []
        for i in range(max(0, line - ctx - 1), min(len(lines), line + ctx)):
            marker = '>>' if i == line - 1 else '  '
            out.append(f'     {marker} {i + 1:>4} | {lines[i].rstrip()}')
        return '\n'.join(out)
    except Exception:
        return '     (snippet indisponível)'

def _open_npp(file_path, line):
    try:
        from doxoade.tools.editor_dispatch import EditorDispatcher
        EditorDispatcher.open_at_line(file_path, line=line)
    except Exception:
        pass
    try:
        os.startfile(file_path)
        return True
    except Exception:
        return False

def _view_align(text, width):
    import re
    # Regex que remove os códigos ANSI para contar o tamanho real visível
    ansi_escape = re.compile(r'\x1b\[[0-9;]*m')
    clean_text = ansi_escape.sub('', text)
    padding = width - len(clean_text)
    return text + (" " * max(0, padding))


_FIND_SOURCE_CACHE: dict[str, Optional[Path]] = {}

def _find_production_source(filename: str) -> Optional[Path]:
    if not filename or len(filename) < 3 or filename in ["N/A", "NATIVO"]:
        return None
    
    if filename in _FIND_SOURCE_CACHE:
        return _FIND_SOURCE_CACHE[filename]
    
    p = Path(filename)
    if p.exists():
        _FIND_SOURCE_CACHE[filename] = p
        return p
    
    # [FIX] Walk limitado (profundidade 4) + skip de dirs pesados
    skip_dirs = {
        ".doxoade", "venv", ".venv", "build", "dist",
        "__pycache__", "shadow", "node_modules", ".git",
        "thirdparty", "site-packages", ".pytest_cache",
    }
    base = Path.cwd()
    
    def _walk(base: Path, depth: int = 0, max_depth: int = 4):
        if depth > max_depth:
            return
        try:
            for entry in base.iterdir():
                if entry.is_dir():
                    if entry.name.lower() in skip_dirs:
                        continue
                    yield from _walk(entry, depth + 1, max_depth)
                elif entry.name == p.name:
                    yield entry
        except (PermissionError, OSError, KeyboardInterrupt):
            return
    
    try:
        candidates = list(_walk(base))
    except KeyboardInterrupt:
        _FIND_SOURCE_CACHE[filename] = None
        return None
    
    result = candidates[0] if candidates else None
    _FIND_SOURCE_CACHE[filename] = result
    return result
    
def get_code_context(filepath: str, linenum: int, context_lines: int = 2) -> Optional[str]:
    path = _find_production_source(filepath)
    if not path or linenum <= 0: return None
    try:
        lines = path.read_text(encoding='utf-8', errors='ignore').splitlines()
        start = max(0, linenum - context_lines - 1)
        end = min(len(lines), linenum + context_lines)
        ctx = ""
        for i in range(start, end):
            is_target = (i == linenum - 1)
            marker = " >> " if is_target else "    "
            color = R if is_target else Style.DIM
            ctx += f"    {color}{marker}{i+1:4} | {lines[i].strip()}{RST}\n"
        return ctx.rstrip()
    except Exception as e:
        import sys as _dox_sys, os as _dox_os
        from traceback import print_tb as exc_trace
        exc_obj, exc_tb = _dox_sys.exc_info()
        f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        exc_trace(exc_tb)
        print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: get_code_context\033[0m")
        print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")

# ─────────────────────────── CORE ENGINE ───────────────────────────

def _find_remedy_in_lexicon(error_msg):
    try:
        from doxoade.core_database import get_db_connection
        conn = get_db_connection()
        # Busca semântica simples: o erro atual contém o padrão do acervo?
        query = "SELECT snippet_fixed FROM knowledge_lexicon WHERE ? LIKE '%' || message || '%'"
        res = conn.execute(query, (error_msg,)).fetchone()
        conn.close()
        return res[0] if res else None
    except Exception as e:
        import sys as _dox_sys, os as _dox_os
        from traceback import print_tb as exc_trace
        exc_type, exc_obj, exc_tb = _dox_sys.exc_info()
        f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        line_n = exc_tb.tb_lineno
        exc_trace(exc_tb)
        print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: _find_remedy_in_lexicon\033[0m")
        print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")

def analyze_crash(traceback_text: str, exit_code: int = None) -> Dict[str, Any]:
    from .tools.vulcan.diagnostic.soteria.analyze_crash import CrashProcessor
    processor = CrashProcessor(project_root=".")
    info = processor.process(traceback_text, exit_code)
    if "Errno 2" in traceback_text and " " in os.getcwd():
        info['explanation'] = (
            info.get('explanation', '')
            + "\n\n\x1b[43;1m ⚠ ALERTA DE ROOT PLAGUE \x1b[0m\n"
              "Detectado espaço no caminho do projeto e falha de localização de arquivo.\n"
              "Sugestão: Use aspas duplas ou verifique o mapeamento de volumes no Warden."
        )
    return info

def _interactive_inspection(d: dict):
    from doxoade.tools.doxcolors import Fore, Style
    print("\n\x1b[42;1m 💻 CONSOLE INTERATIVO LAZARUS v2.0 \x1b[0m")
    print(f"{Style.DIM}Snapshot 'info' ativo. Dica: Use ':' no final para blocos multilinhas.")
    print(f"Use 'exit' para voltar.{Style.RESET_ALL}")
    
    context = {
        'info': d, 'vars': d.get('variables', {}), 'chain': d.get('chain', []),
        'io': d.get('io_history', []), 'print': print, 'hex': hex, 'len': len
    }
    
    def show_keys():
        print(f"Chaves em 'info': {list(d.keys())}")
    context['keys'] = show_keys
    
    while True:
        try:
            line = input(f"{Fore.GREEN}inspect>{Style.RESET_ALL} ").strip()
            if line.lower() in ['exit', 'quit', '0']: break
            if not line: continue

            # --- [ MODO MULTILINHAS ] ---
            if line.endswith(':'):
                lines = [line]
                while True:
                    next_line = input(f"{Fore.BLUE}...{Style.RESET_ALL} ")
                    if not next_line: break # Linha vazia finaliza o bloco
                    lines.append(next_line)
                user_code = "\n".join(lines)
            else:
                user_code = line

            # Execução do bloco ou linha única
            restricted_safe_exec(user_code, context, allow_imports=True)
#            restricted_safe_exec(user_code, {"__builtins__": __builtins__}, context)
            
        except Exception as e:
            print(f"{Fore.RED}Erro no comando: {e}{Style.RESET_ALL}")

def _render_io_analysis(d: dict):
    C, M, Y, R, W, G, RST = (Fore.CYAN+Style.BRIGHT, Fore.MAGENTA+Style.BRIGHT,
                             Fore.YELLOW+Style.BRIGHT, Fore.RED+Style.BRIGHT,
                             Fore.WHITE+Style.BRIGHT, Fore.GREEN+Style.BRIGHT, Style.RESET_ALL)
    
    print('\n' + Fore.MAGENTA + Style.BRIGHT + '_' * 110 + RST)
    print(f"{M}■ ANÁLISE DE ESTADO E I/O (Soteria-Link):{RST}")

    # 1. Variáveis Python (Snapshot do momento do erro)
    if d.get('variables'):
        print(f"\n    {C}Variable Table (Snapshot Python):{RST}")
        for k, v in d['variables'].items():
            val_str = str(v)
            if len(val_str) > 60: val_str = val_str[:57] + "..."
            print(f"      {Fore.BLUE}{k:<18} {W}│ {Style.DIM}{val_str}")

    # 2. Histórico de I/O Nativo (C/C++)
    if d.get('io_history'):
        print(f"\n    {Y}Native IO Trace (Fluxo de Dados):{RST}")
        for ev in d['io_history']:
            print(f"      {W}➔ {ev}")

    # 3. Inventário de Memória (Hades Arena)
    if d.get('inventory'):
        print(f"\n    {G}Memory Inventory (Alocações Ativas):{RST}")
        for obj, size in d['inventory']:
            print(f"      {W}● {obj:<25} {M}{size:>8} bytes")
    
    if not any([d.get('variables'), d.get('io_history'), d.get('inventory')]):
        print(f"\n    {Style.DIM}(Nenhum dado de estado ou I/O capturado para este incidente){RST}")

def _render_tactical_dossier(d: dict):
    w = 110
    C, M, Y, R, W, G, RST = (Fore.CYAN+Style.BRIGHT, Fore.MAGENTA+Style.BRIGHT, 
                             Fore.YELLOW+Style.BRIGHT, Fore.RED+Style.BRIGHT, 
                             Fore.WHITE+Style.BRIGHT, Fore.GREEN+Style.BRIGHT, Style.RESET_ALL)

    DIM = Style.DIM
    
    # --- [CÁLCULO DE FORMATAÇÃO DO EXIT CODE] ---
    exit_raw = d.get('exit_code')
    is_nt_error = exit_raw is not None and (exit_raw > 255 or exit_raw < -1)
    if is_nt_error:
        # Se for erro de hardware, brilha em Vermelho
        exit_display = f"{Fore.RED}0x{exit_raw & 0xFFFFFFFF:08X}{RST}"
    else:
        exit_display = f"{Fore.YELLOW}{exit_raw}{RST}"

    print('\n' + Fore.CYAN + Style.BRIGHT + '_' * 110 + RST)
    print(Fore.CYAN + Style.BRIGHT + '[RELATÓRIO SOB ERRO]'.center(110) + RST + '\n')
    
    # Linha 1 do Header
    print(f"  {W}🆔 ID EVENTO   : {RST}{Fore.YELLOW}{d.get('id', 'N/A'):<20} {W}📅 HORÁRIO : {RST}{Fore.YELLOW}{d.get('timestamp', 'N/A')}")
    # Linha 2 do Header (Invocação + Exit Code)
    print(f"  {W}🚀 INVOCAÇÃO   : {RST}{Fore.YELLOW}{d.get('invocation', 'doxoade'):<20} {W}🚪 EXIT CODE : {RST}{Fore.YELLOW}{exit_display}{RST}")

    # --- SEÇÃO 2: DIAGNÓSTICO TÉCNICO ---
    print(f"\n  {C}■ CAUSA RAIZ (Necropsia de Sistema):{RST}")
    print(f"    {W}STATUS : {R}{d.get('technical_error', 'SYSTEM_FAULT')}{RST}")
    print(f"    {W}LAUDO  : {W}{d.get('explanation', 'Sem detalhes técnicos disponíveis.')}{RST}")
    
    # Análise Especial do Chief para NULL Pointers ou Corrupções
    sot = d.get('soteria', {})
    if sot.get('REG_RAX'):
        print(f"\n  {M}■ EVIDÊNCIAS DE HARDWARE (CPU Snapshot):{RST}")
        # Exibe os 4 registradores principais
        print(f"    RAX: {Y}{sot.get('REG_RAX', 'N/A')}{RST} | RBX: {Y}{sot.get('REG_RBX', 'N/A')}{RST}")
        print(f"    RCX: {Y}{sot.get('REG_RCX', 'N/A')}{RST} | RDX: {Y}{sot.get('REG_RDX', 'N/A')}{RST}")

    # --- SEÇÃO 3: EVIDÊNCIAS DE HARDWARE ---
    if sot.get('RIP'):
        print(f"\n  {M}■ EVIDÊNCIAS DE HARDWARE (CPU Snapshot):{RST}")
        # Formatação em grid para leitura rápida
        print(f"    RIP: {Y}{sot.get('RIP'):<18}{RST} | RSP: {Y}{sot.get('RSP', 'N/A')}{RST}")
        print(f"    RAX: {Y}{sot.get('RAX', '0x0'):<18}{RST} | RBX: {Y}{sot.get('RBX', '0x0')}{RST}")
        print(f"    RCX: {Y}{sot.get('RCX', '0x0'):<18}{RST} | RDX: {Y}{sot.get('RDX', '0x0')}{RST}")
    if sot.get('REG_RIP'):
        print(f"\n  {M}■ EVIDÊNCIAS DE HARDWARE (CPU Snapshot):{RST}")
        print(f"    {W}RAX (Acumulador) : {Y}{sot.get('REG_REG_RAX', 'N/A')}{RST}")
        print(f"    {W}RIP (Instrução) : {Y}{sot.get('REG_RIP', 'N/A')}{RST} | {W}RAX (Acumulador) : {Y}{sot.get('REG_RAX', 'N/A')}")
        print(f"    {W}RSP (Pilha)       : {Y}{sot.get('REG_RSP', 'N/A')}{RST}")

    # --- SEÇÃO 4: INVENTÁRIO DE ARENA (A Mesa do Crime) ---
    if d.get('inventory'):
        print(f"\n  {C}■ INVENTÁRIO DE OBJETOS (Uso da Memória Arena):{RST}")
        from collections import Counter
        counts = Counter([obj[0] for obj in d['inventory']])
        for tipo, qty in counts.items():
            # Barra visual de impacto proporcional (limitada a 20 chars)
            bar_size = min(qty, 20)
            bar = f"{C}{'█' * bar_size}{DIM}{'░' * (20 - bar_size)}"
            print(f"    {W}• {tipo:<20} {bar} {RST}{qty:>3} instâncias")

    if d.get('inventory_raw'):
        print(f"\n  {C}■ INVENTÁRIO DE ARENA (Objetos na RAM):{RST}")
        for item in d['inventory_raw']:
            # Formata: "memory_block | 1024 bytes"
            print(f"    {W}• {item}{RST}")

    # --- SEÇÃO 5: CENA DO CRIME (Lazarus Protocol) ---
    print(f"\n  {C}■ CENA DO CRIME (Triangulação de Código):{RST}")
    file_path = d.get('file', 'NATIVO')
    line_num = d.get('line', 0)
    print(f"    {W}ALVO FONTE  : {RST}{Fore.YELLOW}{os.path.basename(file_path)}{RST} | {W}COORDENADA: {RST}{Fore.YELLOW}{file_path}:{line_num}{RST}")
    
    context = get_code_context(file_path, line_num)
    if context: 
        print(context)
    else:
        print(f"    {DIM}(O código-fonte original não pôde ser resgatado para este frame){RST}")

    # --- SEÇÃO 5.5: CONTRATO DA FRONTEIRA (Hera) ---
    ct = d.get('contract')
    if ct:
        print(f"\n  {M}■ CONTRATO DA FRONTEIRA (o que a interface realmente oferece):{RST}")
        print(f"    {W}ALVO            : {RST}{Y}{ct['target']}{RST}")
        if ct['keys']:
            print(f"    {W}CHAVES VÁLIDAS ({len(ct['keys']):>2}) : {RST}{G}{', '.join(ct['keys'])}{RST}")
        print(f"    {R}✘ ASSUMIDO       : '{ct['assumed']}'{RST}")
        if ct.get('hint'):
            print(f"    {G}✔ VOCÊ QUIS DIZER : '{ct['hint']}'{RST}")

    # --- SEÇÃO 6: CADEIA DE ENVOLVIMENTO ---
    if d.get('chain'):
        print(f"\n  {C}■ CADEIA DE ENVOLVIMENTO (Anatomia da Queda):{RST}")
        for idx, (func_name, loc) in enumerate(d['chain']):
            f_p, l_n = loc.rsplit(':', 1)
            is_py = ".py" in f_p.lower()
            label = "[PY]" if is_py else "[C]"
            color_f = Fore.YELLOW if is_py else G
            
            print(f"    {DIM}[{idx}]{RST} {M}{label}{RST} ↳ {color_f}{func_name:<25}{RST} ({os.path.basename(f_p)}:{l_n})")
            
            # [UPGRADE] Solicita 2 linhas de contexto para gerar o snippet de 5 linhas
            snip = get_code_context(f_p, int(l_n), context_lines=2)
            if snip:
                print(f"{snip}")

    # --- SEÇÃO 7: IO_DEBUG ---
    if d.get('io_history'):
        print(f"\n  {C}■ RASTRO DE OPERAÇÕES (Enriquecido com IO_Content):{RST}")
        for ev in d['io_history'][-10:]:
            # Exemplo de saída: ➔ Operation: printf | Data: "Corrompendo a Zona..."
            print(f"    {W}➔ {ev}{RST}")

    error_raw = d.get('explanation', '')
    remedy = _find_remedy_in_lexicon(error_raw)
    if remedy:
        print(f"\n  {G}💡 [ACERVO] SOLUÇÃO SUGERIDA:{RST}")
        print(f"    {W}Baseado em correções anteriores, tente:{RST}")
        print(f"    {Y}{remedy}{RST}")
        print(f"    {Style.DIM}" + "─" * 40 + RST)

def activate_protocol(error_text: str, exit_code: int = None, trace=None, **kwargs):
    from .tools.telemetry_tools.logger import chief_heartbeat
    import sys as _sys, os as _os, re
    context_vars = kwargs.get('context', {})
    trace_text = _read_trace(trace) or error_text or ''
    if not error_text:
        return

    # ═══════════════════════════════════════════════════════════════
    # [FIX] Guardas contra falsos positivos
    # ═══════════════════════════════════════════════════════════════

    # 1. KeyboardInterrupt não é crash — não ativar dossiê forense
    if "KeyboardInterrupt" in str(error_text):
        print(f"\n\x1b[33m[!] Interrompido pelo usuário.\x1b[0m")
        return

    # 2. Exit code de programa normal não é crash
    #    (testes, validação, retorno != 0 por motivo lógico)
    if exit_code is not None:
        if _os.name == 'nt':
            # Windows: exit normal é 0..0xC0000000-1
            # Só consideramos crash se exit >= 0xC0000000
            is_crash_exit = exit_code < 0 or exit_code >= 0xC0000000
        else:
            # Unix: exit normal é 0..127 (128+ = killed by signal)
            is_crash_exit = exit_code < 0 or exit_code >= 128

        # Exceção: se há evidência textual FORTE de crash mesmo com exit baixo,
        # ainda ativamos (ex: Sotéria capturou canary violation mas processo
        # saiu com exit 1 por outro motivo).
        strong_crash_evidence = any(
            marker in str(error_text)
            for marker in [
                "AccessViolation",
                "Heap Corruption",
                "Stack Smashing",
                "SIGSEGV",
                "TAG_MOTIVO: 0xC",
                "TAG_MOTIVO: 0xc",
                "TAG_MOTIVO: SIG",
                "DOUBLE_FREE",
                "USE_AFTER_FREE",
                "MEMORY_CORRUPTION",
            ]
        )

        # MEMORY_LEAK_REPORT é um caso especial:
        # É emitido por atexit handler, frequentemente em exit normal.
        # Só é crash se o exit code for de crash OU se é leak REAL
        # (com TAG_LEAK_ENTRY listando alocações específicas).
        has_leak_report_only = (
            "MEMORY_LEAK_REPORT" in str(error_text)
            and "TAG_LEAK_ENTRY" not in str(error_text)
        )

        if has_leak_report_only and not is_crash_exit:
            # Leak report em exit normal — informar mas não entrar em forense
            print(f"\n\x1b[33m[!] Recursos órfãos reportados no exit "
                  f"(código {exit_code}). Não é crash.\x1b[0m")
            return

        if not is_crash_exit and not strong_crash_evidence:
            # Exit normal != 0 mas sem evidência de crash — skip forense
            print(f"\n\x1b[33m[EXIT {exit_code}] Programa encerrou com código "
                  f"{exit_code}. Não é um crash.\x1b[0m")
            return

    # 🛑 BLINDAGEM LAZARUS: Se o motor foi desligado, aborta imediatamente
    if _os.environ.get('DOXOADE_RESCUE') == '0':
        if exit_code and exit_code != 0:
            _sys.exit(exit_code)
        return

    # Agora kwargs existe no escopo e esta linha não vai mais dar NameError
    context_vars = kwargs.get('context', {})
    trace_text = _read_trace(trace) or error_text or ''
    
    if not error_text: 
        return

    # 🏹 0. MODO DE FALHA (default = DIRECT)
    # Regras:
    #   - DOXOADE_MODE=complete  -> força menu interativo (uso explícito em TTY)
    #   - DOXOADE_MODE=direct    -> laudo curto, sem menu (default efetivo)
    #   - Se QUALQUER um dos streams não for TTY -> direct, mesmo sem env
    #     (subprocess com PIPE, CI, redirecionamento, daemon, teste automatizado)
    mode = (_os.environ.get('DOXOADE_MODE') or 'direct').lower()
    non_interactive = (
        not _sys.stdin.isatty()
        or not _sys.stdout.isatty()
        or not _sys.stderr.isatty()
    )
    # Só entra no menu completo se pedido explicitamente E em TTY real
    if mode != 'complete' or non_interactive:
        _direct_report(trace_text, _mine_traceback(trace_text),
                       exit_code=exit_code if exit_code is not None else 1)

    # --- 1. RESOLUÇÃO DE CÓDIGO TÉCNICO ---
    # Se o exit_code não foi passado pelo SO, tentamos extrair do log bruto da Sotéria
    if exit_code is None:
        match = re.search(r"TAG_MOTIVO:\s*(0x[0-9a-fA-F]+|\d+)", error_text)
        if match:
            val = match.group(1)
            exit_code = int(val, 16) if val.startswith('0x') else int(val)
        else:
            exit_code = 1 # Fallback para erro genérico Python

    # --- 2. NECROPSIA (Análise Única) ---
    from .tools.vulcan.diagnostic.soteria.analyze_crash import CrashProcessor
    processor = CrashProcessor(project_root=".")
    # Processamos o erro uma única vez para obter todos os metadados
    info = processor.process(error_text, exit_code)
    
    # Filtro de Aborto: Se for um encerramento normal, não fazemos nada
    if info.get('technical_error') == "NORMAL_EXIT": 
        return

    info = _correct_crime_scene(info, trace_text)

    # --- 3. TELEMETRIA ENRIQUECIDA (Hades Engine) ---
    # Agora o log registra o VEREDITO real (ex: Memory Corruption) em vez de apenas "Process Crash"
    chief_heartbeat("CHIEF", "RESCUE_ACTIVATED", {
        "verdict": info.get('technical_error', 'Process Crash'),
        "target": _os.path.basename(info.get('file', 'NATIVO')),
        "file": info.get('file', 'NATIVO'),        # ← âncora p/ Hórus
        "f": "activate_protocol",                  # ← nome p/ timeline
        "motivo": info.get('technical_error', 'Process Crash'),
        "exit_code": exit_code
    })

    # --- 4. INTERFACE VISUAL ---
    print('\n' + Back.RED + '[SYSTEM CRASH DETECTED]'.center(110) + Style.RESET_ALL)
    
    # Renderiza o dossiê tático (Aquele com as coordenadas do crime)
    _render_tactical_dossier(info)
    
    # 3. Loop de Intervenção
    try:
#        from .tools.vulcan.diagnostic.soteria.analyze_crash import CrashProcessor
#        processor = CrashProcessor(project_root=".")
#        info = processor.process(error_text, exit_code)
        
        while True:
            print('\n' + Fore.CYAN + Style.BRIGHT + '_' * 110 + RST)
            print(Fore.CYAN + Style.BRIGHT + '[OPÇÕES DE INTERVENÇÃO]'.center(110) + RST + '\n\n')
            file_label   = _os.path.basename(info["file"])
            
            opt1                            = f"{Back.RED}1.{RST} {Fore.GREEN} [GIT]  Diff {Y}{file_label}{RST}"
            if file_label == "NATIVO": opt1 = f"{Style.DIM}[1] [GIT]  (Indisponível p/ falha nativa){RST}"

#            opt2 = f"{Back.RED}2.{RST} {Fore.CYAN} [EDIT] Abrir Notepad++ Linha {Y}{info['line']}{RST}"
            opt2 = f"{Back.RED}2.{RST} {Fore.CYAN} [EDIT] Abrir no Doxly (Lite XL) Linha {Y}{info['line']}{RST}"
            opt3 = f"{Back.RED}3.{RST} {Fore.RED} [INFO] Ver logs brutos{RST}"
            opt4 = f"{Back.RED}4.{RST} {RST}{Fore.YELLOW} [DEBUG] Diagnóstico Pipeline{RST}"
            opt5 = f"{Back.RED}5.{RST} {Fore.MAGENTA} [IO]    Analisar Dados e Memória{RST}"
            opt6 = f"{Back.RED}6.{RST} {Fore.GREEN} [CODE]  Console Interativo{RST}"
            opt7 = f"{Back.RED}7.{RST} {Fore.CYAN} [HORUS] Ver Timeline NSR (Shadow){RST}" 
            opt8 = f"{Back.RED}8.{RST} {Fore.YELLOW} [FIX]  Dry-Run da Correção (Anúbis){RST}"
            opt0 = f"{Back.RED}0.{RST} {Fore.LIGHTMAGENTA_EX} [EXIT] Encerrar sessão{RST}"

            # Renderização em Grade 2x2 usando o alinhador inteligente
            # Largura de 55 para caber bem em telas padrão de 110/120 colunas
            print(f"  {_view_align(opt1, 55)} {opt2}")
            print(f"  {_view_align(opt3, 55)} {opt4}")
            print(f"  {_view_align(opt5, 55)} {opt6}")
            print(f"  {_view_align(opt7, 55)} {opt0}")
            print(f"  {opt8}")
#            print(f"  {_view_align(opt0, 55)}")

#            choices = input("\n  Sua decisão (ex: 34): ").strip()
#            if '0' in choices: break

            raw = input("\n  Sua decisão (ex: 34): ").strip()
            # 🛡️ Ignora caracteres que não são opções (evita executar letra por letra)
            choices = [c for c in raw if c in '0123456789fF']
            if not choices:
                continue  # texto sem opção válida → volta ao menu
            if '0' in choices: break

            try:
                for choice in choices:
                    if len(choices) > 1:
                        print(f"\n  {Style.DIM}▶ executando ação [{choice}]...{RST}")
                    # if choice == '1' and file_label != "NATIVO":
                    #     subprocess.run(['git', 'checkout', '--', info['file']], capture_output=True)
                    #     print(f'  {Fore.GREEN}✔ Sucesso: {file_label} restaurado.{Style.RESET_ALL}')
                        
                    elif choice == '2':
                        print(f'  {C}[*] Invocando Doxly (Lite XL) na linha {info["line"]}...{RST}')
                        from doxoade.tools.editor_dispatch import EditorDispatcher
                        ok = EditorDispatcher.open_at_line(info['file'], line=info['line'])
                        if not ok:
                            print(f'  {Fore.YELLOW}⚠ Falha ao disparar Doxly. Tentando fallback...{RST}')
                        print(f'  {G}✔ Editor aberto em {file_label} L{info["line"]}.{RST}')
                        
                    elif choice == '3':
                        print('\n' + Fore.RED+Style.BRIGHT + '_' * 110 + RST)
                        print(f"\n  {Fore.RED+Style.BRIGHT}■ [BRUTE LOG] Soteria Engine:{RST}\n")
                        # Exibição do log sem as tags Sotéria para limpeza visual
                        clean_log = error_text.replace("@SOTERIA_BEGIN@", "").replace("@SOTERIA_END@", "")
                        print(f'\n{R}--- [ INÍCIO DO LOG BRUTO ] ---{RST}')
                        print(f"{Style.DIM}{clean_log}{RST}")
                        print(f'{R}--- [ FIM DO LOG ] ---{RST}')
            #            input(f'\n{Style.DIM}Pressione Enter para prosseguir para a saída...{RST}')
            
                    elif choice == '4':
                        print('\n' + Fore.RED+Style.BRIGHT + '_' * 110 + RST)
                        print(f"\n  {Fore.RED+Style.BRIGHT}■ [PIPELINE PROBE] Hades Engine:{RST}\n")
                        try:
                            from doxoade.core_database import get_db_connection
                            import json
                            conn = get_db_connection()
                            rows = conn.execute('SELECT timestamp, subsystem, action, data FROM operational_logs ORDER BY id DESC LIMIT 12').fetchall()
                            for r in reversed(rows):
                                # FIX: Corrigido de 's11' para '[11:19]'
                                ts = r['timestamp'][11:19] 
                                sys_label = f"{r['subsystem']:<10}"
                                act_label = f"{r['action']:<22}"
                                try:
                                    d_obj = json.loads(r['data'])
                                    # Limpa a visualização do JSON para o terminal
                                    d_str = ", ".join([f'"{k}": {v}' for k, v in d_obj.items()])
                                except Exception as e:
                                    import sys as _dox_sys, os as _dox_os
                                    from traceback import print_tb as exc_trace
                                    exc_obj, exc_tb = _dox_sys.exc_info()
                                    f_name = _dox_os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                                    line_n = exc_tb.tb_lineno
                                    exc_trace(exc_tb)
                                    print(f"\033[1;34m[ FORENSIC ]\033[0m \033[1mFile: {f_name} | L: {line_n} | Func: activate_protocol\033[0m")
                                    print(f"\033[31m  ■ Type: {type(e).__name__} | Value: {e}\033[0m")
                                    d_str = r['data']
                                
                                print(f"  {Style.DIM}[{ts}]{RST} {Fore.YELLOW}{sys_label}{RST} │ {C}{act_label}{RST} >> {W}{d_str}{RST}")
                            conn.close()
                        except Exception as e:
                            print(f"  {R}✘ Falha ao consultar Hades: {e}{RST}")
                            
                    elif choice == '5':                      # ← era: '5' in choices
                        _render_io_analysis(info)
                    elif choice == '6':                      # ← era: '6' in choices
                        _interactive_inspection(info)
                    elif choice == '7':                      # ← era: '7' in choices
                        print('\n' + Fore.CYAN + Style.BRIGHT + '─' * 110 + RST)
                        print(f"\n  {Fore.CYAN + Style.BRIGHT}👁️  INQUÉRITO HÓRUS: Rastro Próximo ao Incidente{RST}\n")
                        try:
                            from .commands.horus_cmd import run_horus_view_logic
                            f_name = _os.path.basename(info.get('file', ''))
                            if f_name == "<string>": f_name = None
                            run_horus_view_logic(limit=50, full=True, focus=f_name)
                        except Exception as e:
                            print(f"  {Fore.RED}✘ Falha ao recuperar rastro tático: {e}{RST}")
                    elif choice in ('8', 'f', 'F'):          # ← agora alcançável
                        _fix_workflow(info)
                break
            except Exception as e:
                from doxoade.tools.error_info import handle_error
                handle_error(e, context="activate_protocol", debug=True)
    except Exception as e:
        # --- [ MODO DE EMERGÊNCIA: SOTÉRIA OFFLINE ] ---
        print("\n\x1b[41m[ CRITICAL ] O Motor de Diagnóstico Sotéria falhou!\x1b[0m")
        print(f"\x1b[33mCausa: {e}\x1b[0m")
        # Criamos um dossiê mínimo para não quebrar a UI
        info = {
            'technical_error': "DIAGNOSTIC_ENGINE_FAILURE",
            'explanation': "Ocorreu um erro interno no Doxoade ao analisar esta falha.",
            'file': "DESCONHECIDO", 'line': 0, 'exit_code': exit_code, 'chain': []
        }
#        from doxoade.tools.error_info import handle_error
 #       handle_error(e, context="activate_protocol", debug=True)

    # --- FOOTER ---
    print('\n' + Fore.CYAN + Style.BRIGHT + '_' * 110 + RST)
    
    # --- O SELO FINAL ---
    # os._exit garante que o Lazarus não tente se auto-diagnosticar ao fechar
# [DOX-UNUSED]     import os
#    _os._exit(1) # obs: vejo que é melhor sys._exit.
    _sys.exit(exit_code if exit_code is not None else 1)

if __name__ == '__main__':
    activate_protocol(sys.argv[1] if len(sys.argv) > 1 else None)
```

### ⚡ [Hades] `doxoade/tools/aegis/nexus_db.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** connect, __getattr__, __init__, execute, __getattr__, __iter__, __init__, row_factory, row_factory, commit, rollback, cursor, __enter__, __exit__, __getattr__

```python
# -*- coding: utf-8 -*-
import sqlite3 as real_sqlite3  
import logging
Error = real_sqlite3.Error
OperationalError = real_sqlite3.OperationalError
IntegrityError = real_sqlite3.IntegrityError
DatabaseError = real_sqlite3.DatabaseError
ProgrammingError = real_sqlite3.ProgrammingError
Row = real_sqlite3.Row
class AegisCursor:
    def __init__(self, cursor):
        self._cursor = cursor
    def execute(self, sql, parameters=()):
        forbidden = ['DROP TABLE', 'TRUNCATE', 'ATTACH DATABASE', 'DETACH DATABASE']
        sql_upper = sql.upper()
        for cmd in forbidden:
            if cmd in sql_upper:
                logging.error(f"Aegis DB Block: Tentativa de executar comando proibido: {cmd}")
                raise PermissionError(f"Aegis DB Firewall: O comando '{cmd}' foi bloqueado por política de segurança.")
        return self._cursor.execute(sql, parameters)
    def __getattr__(self, name):
        return getattr(self._cursor, name)
    def __iter__(self):
        return iter(self._cursor)
class AegisConnection:
    def __init__(self, conn):
        self._conn = conn
    @property
    def row_factory(self):
        return self._conn.row_factory
    @row_factory.setter
    def row_factory(self, value):
        self._conn.row_factory = value
    def commit(self):
        self._conn.commit()
    def rollback(self):
        self._conn.rollback()
    def cursor(self):
        return AegisCursor(self._conn.cursor())
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self._conn.rollback()
        else:
            self._conn.commit()
    def __getattr__(self, name):
        return getattr(self._conn, name)
def connect(*args, **kwargs):
    if 'check_same_thread' not in kwargs:
        kwargs['check_same_thread'] = False
    conn = real_sqlite3.connect(*args, **kwargs)
    return AegisConnection(conn)
def __getattr__(name):
    return getattr(real_sqlite3, name)
```

### ⚡ [Hades] `doxoade/tools/alexandria/engine.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** alexandria_write, __init__, enqueue, _init_db_structure, _worker
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import queue
import sqlite3
import threading
from pathlib import Path
class AlexandriaEngine:
    def __init__(self):
        self.queue = queue.Queue()
        self._thread = None
        self._idle_timeout = 0.1  
        self._lock = threading.Lock()
    def enqueue(self, query, params=()):
        self.queue.put((query, params))
        with self._lock:
            if self._thread is None or not self._thread.is_alive():
                self._thread = threading.Thread(target=self._worker, daemon=True)
                self._thread.start()
    def _init_db_structure(self, cursor: sqlite3.Cursor):
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS operational_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                subsystem TEXT,
                action TEXT,
                data TEXT,
                pid INTEGER,
                level TEXT,
                message TEXT,
                details TEXT
            )
        """)
        cursor.execute("PRAGMA table_info(operational_logs)")
        colunas_existentes = {info[1] for info in cursor.fetchall()}
        colunas_modernas = [
            ("subsystem", "TEXT"),
            ("action", "TEXT"),
            ("data", "TEXT"),
            ("pid", "INTEGER"),
            ("level", "TEXT"),
            ("message", "TEXT"),
            ("details", "TEXT")
        ]
        for nome_coluna, tipo_coluna in colunas_modernas:
            if nome_coluna not in colunas_existentes:
                try:
                    cursor.execute(f"ALTER TABLE operational_logs ADD COLUMN {nome_coluna} {tipo_coluna}")
                except sqlite3.OperationalError:
                    pass
    def _worker(self):
        from doxoade.tools.core_locator import GLOBAL_DB_FILE, GLOBAL_DATA_DIR
        GLOBAL_DATA_DIR.mkdir(parents=True, exist_ok=True)
        os.makedirs(os.path.dirname(str(GLOBAL_DB_FILE)), exist_ok=True)
        conn = sqlite3.connect(str(GLOBAL_DB_FILE), timeout=30.0)
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA synchronous = NORMAL")
        cursor = conn.cursor()
        self._init_db_structure(cursor)
        conn.commit()
        while True:
            try:
                task = self.queue.get(timeout=self._idle_timeout)
                if task is None:
                    break
                batch = [task]
                while not self.queue.empty() and len(batch) < 50:
                    try:
                        batch.append(self.queue.get_nowait())
                    except queue.Empty:
                        break
                try:
                    cursor.execute("BEGIN TRANSACTION")
                    for q, p in batch:
                        cursor.execute(q, p)
                    conn.commit()
                except sqlite3.OperationalError as e:
                    conn.rollback()
                    if "no such column" in str(e) or "has no column" in str(e):
                        self._init_db_structure(cursor)
                        cursor.execute("BEGIN TRANSACTION")
                        for q, p in batch:
                            cursor.execute(q, p)
                        conn.commit()
                    else:
                        raise e
                for _ in batch:
                    self.queue.task_done()
            except queue.Empty:
                break
            except Exception as e:
                try:
                    conn.rollback()
                except Exception:
                    pass
                try:
                    self.queue.task_done()
                except ValueError:
                    pass
        conn.close()
alexandria = AlexandriaEngine()
def alexandria_write(query, params=()):
    alexandria.enqueue(query, params)
```

### ⚡ [Hades] `doxoade/tools/db_utils.py`
- **Complexity:** 21 | **Status:** stable
- **Functions:** _db_worker, start_persistence_worker, stop_persistence_worker, _log_execution, _update_open_incidents, encrypt_payload, _hades_worker, async_db_exec, chief_heartbeat, check_alexandria_compliance

```python
import threading
import queue
import os
import hashlib
from pathlib import Path
from doxoade.core_database import get_db_connection
from .git import _get_git_commit_hash 
_LOG_QUEUE = queue.Queue()
_WORKER_THREAD = None
_HADES_QUEUE = queue.Queue(maxsize=1000)
_STOP_EVENT = threading.Event()
def _db_worker():
    from doxoade.core_database import get_db_connection
    import time
    time.sleep(0.5) 
    conn = get_db_connection()
    try:
        conn.execute("SELECT 1 FROM events LIMIT 1")
    except Exception:
        conn.close()
        return
    conn.execute("PRAGMA busy_timeout = 10000") 
    cursor = conn.cursor()
    batch_buffer = []
    while not _STOP_EVENT.is_set() or not _LOG_QUEUE.empty():
        try:
            item = _LOG_QUEUE.get(timeout=0.5)
            if item is None:
                break
            batch_buffer.append(item)
            if len(batch_buffer) >= 50:
                for query, params in batch_buffer:
                    cursor.execute(query, params)
                conn.commit()
                batch_buffer = []
        except queue.Empty:
            if batch_buffer:
                for query, params in batch_buffer:
                    cursor.execute(query, params)
                conn.commit()
                batch_buffer = []
            continue
    if batch_buffer:
        for query, params in batch_buffer:
            cursor.execute(query, params)
        conn.commit()
    conn.close()
def start_persistence_worker():
    global _WORKER_THREAD
    if _WORKER_THREAD is None or not _WORKER_THREAD.is_alive():
        _STOP_EVENT.clear()
        _WORKER_THREAD = threading.Thread(target=_db_worker, daemon=True)
        _WORKER_THREAD.start()
def stop_persistence_worker():
    global _WORKER_THREAD
    if _WORKER_THREAD:
        _STOP_EVENT.set()
        _LOG_QUEUE.put(None)
        _WORKER_THREAD.join(timeout=3.0)
        _WORKER_THREAD = None
def _log_execution(command_name, path, results, arguments, execution_time_ms, exit_code=0, payload=None):
    start_persistence_worker() 
    from datetime import datetime, timezone
    import json
    import uuid
    import sys
    _ts = datetime.now(timezone.utc).isoformat()
    _p_abs = os.path.abspath(path)
    _session = uuid.uuid4().hex
    _full_cmd = "doxoade " + " ".join(sys.argv[1:])
    _query_events = '''
        INSERT INTO events (timestamp, doxoade_version, command, project_path, execution_time_ms, status)
        VALUES (?, ?, ?, ?, ?, ?)
    '''
    _params_events = (_ts, "85.2", command_name, _p_abs, execution_time_ms, "completed")
    _query_hist = '''
        INSERT INTO command_history 
        (session_uuid, timestamp, command_name, full_command_line, working_dir, 
         exit_code, duration_ms, system_info, compressed_payload)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    '''
    _sys_info = json.dumps({"args": arguments, "summary": results.get('summary', {})})
    _params_hist = (_session, _ts, command_name, _full_cmd, _p_abs, exit_code, execution_time_ms, _sys_info, payload)
    _LOG_QUEUE.put((_query_events, _params_events))
    _LOG_QUEUE.put((_query_hist, _params_hist))
def _update_open_incidents(findings, project_path):
    if not isinstance(findings, list): return
    from doxoade.core_database import get_db_connection
    conn = get_db_connection()
    cursor = conn.cursor()
    project_path_abs = os.path.abspath(project_path)
    current_git_hash = _get_git_commit_hash(project_path_abs) or "local"
    current_hashes = [f.get('finding_hash') for f in findings if isinstance(f, dict) and f.get('finding_hash')]
    if current_hashes:
        placeholders = ', '.join(['?'] * len(current_hashes))
        cursor.execute(f'DELETE FROM open_incidents WHERE project_path = ? AND finding_hash NOT IN ({placeholders})', (project_path_abs, *current_hashes))
    else:
        cursor.execute('DELETE FROM open_incidents WHERE project_path = ?', (project_path_abs,))
    from datetime import datetime, timezone
    for f in findings:
        if not isinstance(f, dict) or not f.get('finding_hash'): continue
        cursor.execute('''
            INSERT OR REPLACE INTO open_incidents 
            (finding_hash, file_path, line, message, severity, category, project_path, timestamp, commit_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            f['finding_hash'], f.get('file'), f.get('line'), 
            f.get('message'), f.get('severity'), f.get('category'), 
            project_path_abs, datetime.now(timezone.utc).isoformat(),
            current_git_hash
        ))
    conn.commit()
    conn.close()
def encrypt_payload(data_bytes, password):
    key = hashlib.sha256(password.encode()).digest()
    return bytes([b ^ key[i % len(key)] for i, b in enumerate(data_bytes)])
def _hades_worker():
    while not _STOP_EVENT.is_set():
        try:
            batch = []
            try:
                while len(batch) < 50:
                    item = _HADES_QUEUE.get(timeout=1.0)
                    if item is None: break
                    batch.append(item)
            except queue.Empty: pass
            if batch:
                conn = get_db_connection()
                for sql, params in batch:
                    conn.execute(sql, params)
                conn.commit()
                conn.close()
        except Exception: pass
threading.Thread(target=_hades_worker, daemon=True).start()
def async_db_exec(sql, params=()):
    try:
        _HADES_QUEUE.put_nowait((sql, params))
    except queue.Full:
        conn = get_db_connection()
        conn.execute(sql, params)
        conn.commit()
        conn.close()
def chief_heartbeat(subsystem: str, action: str, details: dict):
    import json, os
    from datetime import datetime
    from doxoade.core_database import get_db_connection
    data_payload = json.dumps(details, ensure_ascii=False)
    if os.environ.get('DOXOADE_HORUS_ACTIVE') == '1' or subsystem == 'HORUS':
        try:
            conn = get_db_connection()
            conn.execute('''
                INSERT INTO operational_logs (timestamp, subsystem, action, data, pid)
                VALUES (?, ?, ?, ?, ?)
            ''', (datetime.now().isoformat(), subsystem.upper(), action.upper(), data_payload, os.getpid()))
            conn.commit()
            conn.close()
            return
        except Exception as e:
            import logging as _dox_log
            _dox_log.error(f"[INFRA] chief_heartbeat: {e}")
    from .db_utils import _LOG_QUEUE 
    _query = 'INSERT INTO operational_logs (timestamp, subsystem, action, data, pid) VALUES (?, ?, ?, ?, ?)'
    _params = (datetime.now().isoformat(), subsystem.upper(), action.upper(), data_payload, os.getpid())
    _LOG_QUEUE.put((_query, _params))
def check_alexandria_compliance(file_path: Path):
    if is_violating_policy(file_path):
        alexandria_refactor(file_path, dry_run=False)
```

### ⚡ [Anúbis] `doxoade/tools/doxcolors.py`
- **Complexity:** 41 | **Status:** stable
- **Functions:** _force_reset, _ansi_enabled, _ansi_enabled, rgb, hex_to_ansi, safe_print, init, __new__, __new__, gradient_text, decode_effect, pulse, play_animation, apply_tags, load_animation, loader, __init__, step, finish, __init__, update, __init__, _animate, _cleanup_display, start, stop, print, __enter__, __exit__

```python
import os
import sys
import builtins
import time
import threading
import atexit
if not hasattr(builtins, '_doxoade_original_print'):
    builtins._doxoade_original_print = builtins.print
_original_print = builtins._doxoade_original_print
def _force_reset():
    try:
        if os.name == 'nt':
            os.system('')
        sys.stdout.write('\033[0m')
        sys.stdout.flush()
        sys.stderr.write('\033[0m')
        sys.stderr.flush()
    except KeyboardInterrupt:
        pass
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1":
        return True
    if os.name != 'nt':
        return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
    return (hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()) or 'ANSICON' in os.environ or 'WT_SESSION' in os.environ or (os.environ.get('TERM_PROGRAM') == 'vscode')
ANSI_ENABLED = _ansi_enabled()
if os.name == 'nt' and ANSI_ENABLED:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 4)
    except Exception:
        pass
class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not _ansi_enabled():
            return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1":
        return True
    if os.name != 'nt':
        return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
    return (hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()) or 'ANSICON' in os.environ or 'WT_SESSION' in os.environ or (os.environ.get('TERM_PROGRAM') == 'vscode')
ANSI_ENABLED = _ansi_enabled()
if os.name == 'nt' and ANSI_ENABLED:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 4)
    except Exception:
        pass
class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not ANSI_ENABLED: return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')
class Back: 
    BLACK   = AnsiCode('40')
    BLUE    = AnsiCode('44')
    CYAN    = AnsiCode('46')
    GREEN   = AnsiCode('42')
    MAGENTA = AnsiCode('45')
    RED     = AnsiCode('41')
    RESET   = AnsiCode('49')
    WHITE   = AnsiCode('47')
    YELLOW  = AnsiCode('43')
class Fore:
    BLACK   = AnsiCode('30')
    BLUE    = AnsiCode('34')
    CYAN    = AnsiCode('36')
    DIM     = AnsiCode('2') 
    GREEN   = AnsiCode('32')
    MAGENTA = AnsiCode('35')
    RED     = AnsiCode('31')
    RESET   = AnsiCode('0')
    WHITE   = AnsiCode('37')
    YELLOW  = AnsiCode('33')
    LIGHTBLUE_EX    = AnsiCode('94')
    LIGHTCYAN_EX    = AnsiCode('96')
    LIGHTBLACK_EX   = AnsiCode('90')
    LIGHTRED_EX     = AnsiCode('91')
    LIGHTGREEN_EX   = AnsiCode('92')
    LIGHTYELLOW_EX  = AnsiCode('93')
    LIGHTMAGENTA_EX = AnsiCode('95')
    LIGHTWHITE_EX   = AnsiCode('97')
    ORANGE      = AnsiCode('38;2;255;100;0')   
    LIGHTYELLOW = AnsiCode('38;2;255;255;100')   
    EMERALD     = AnsiCode('38;2;38;188;95')   
    GREY        = AnsiCode('38;2;100;100;100')   
    PRIMARY     = AnsiCode('38;2;0;108;255')   
    SUCCESS     = AnsiCode('38;2;38;188;95')   
    ERROR       = AnsiCode('38;2;255;103;0')   
    WARNING     = AnsiCode('38;2;232;170;0')   
    STABLE      = AnsiCode('38;2;176;176;176') 
    VOLATILE    = AnsiCode('38;2;255;0;255')   
    XYZ         = AnsiCode('38;2;255;155;0')   
class Style:
    DIM       = AnsiCode('2')
    NORMAL    = AnsiCode('22')
    BOLD      = AnsiCode('1')
    BRIGHT    = AnsiCode('1')
    RESET_ALL = AnsiCode('0')
    BLINK     = AnsiCode('5')
    ITALIC    = AnsiCode('3')
    HIDDEN    = AnsiCode('?25l')
    SHOW      = AnsiCode('?25h')
def rgb(r, g, b): return AnsiCode(f'38;2;{r};{g};{b}')
def hex_to_ansi(hex_code: str):
    h = hex_code.lstrip('#')
    return rgb(*(int(h[i:i+2], 16) for i in (0, 2, 4)))
class NexusUI:
    @staticmethod
    def gradient_text(text, start_hex="#006CFF", end_hex="#26BC5F"):
        if not ANSI_ENABLED: return text
        h1, h2 = start_hex.lstrip('#'), end_hex.lstrip('#')
        r1, g1, b1 = (int(h1[i:i+2], 16) for i in (0, 2, 4))
        r2, g2, b2 = (int(h2[i:i+2], 16) for i in (0, 2, 4))
        result = ""
        steps = len(text)
        for i, char in enumerate(text):
            r = int(r1 + (r2 - r1) * (i / max(1, steps-1)))
            g = int(g1 + (g2 - g1) * (i / max(1, steps-1)))
            b = int(b1 + (b2 - b1) * (i / max(1, steps-1)))
            result += f"\x1b[38;2;{r};{g};{b}m{char}"
        return result + "\x1b[0m"
    @staticmethod
    def decode_effect(target_text, duration=1.0):
        import string
        import random
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        start_time = time.time()
        while time.time() - start_time < duration:
            current = "".join(random.choice(chars) for _ in range(len(target_text)))
            sys.stdout.write(f"\r{Fore.PRIMARY}{current}{Style.RESET_ALL}")
            sys.stdout.flush()
            time.sleep(0.05)
        sys.stdout.write(f"\r{NexusUI.gradient_text(target_text)}\n")
    @staticmethod
    def pulse(text, hex_color="#FF00FF", speed=1.0):
        pass 
    @staticmethod
    def play_animation(frames, interval=0.1, loops=2):
        if not ANSI_ENABLED: return
        sys.stdout.write("\x1b[?25l") 
        try:
            for loop in range(loops):
                for frame in frames:
                    lines = frame.strip('\n').split('\n')
                    num_lines = len(lines)
                    for line in lines:
                        sys.stdout.write("\r\x1b[2K" + line + "\n")
                    sys.stdout.flush()
                    time.sleep(interval)
                    sys.stdout.write(f"\x1b[{num_lines}A")
            sys.stdout.write(f"\x1b[{num_lines}B\n")
        finally:
            sys.stdout.write("\x1b[?25h") 
            sys.stdout.flush()
    @staticmethod
    def apply_tags(text: str) -> str:
        if not text or not isinstance(text, str):
            return ""
        try:
            return rendered_text
        except Exception:
            return text
    @staticmethod
    def load_animation(file_path, separator="===FRAME==="):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            content = NexusUI.apply_tags(content)
            import re
            raw_parts = re.split(re.escape(separator), content)
            return [p.strip('\r\n') for p in raw_parts if p.strip()]
        except Exception as e:
            import logging as _dox_log
            _dox_log.error(f"[INFRA] load_animation: {e}")
            return []
    @staticmethod
    def loader(file_path, interval=0.1, debug=False, ping_pong=False, color=""):
        frames = NexusUI.load_animation(file_path)
        return AsyncAnimation(frames, interval, debug=debug, ping_pong=ping_pong, base_color=color)
class Spinner:
    frames = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    def __init__(self, message="Processando"):
        self.message = message
        self.idx = 0
    def step(self):
        frame = self.frames[self.idx % len(self.frames)]
        sys.stdout.write(f"\r{Fore.CYAN}{frame}{Fore.RESET} {self.message}...")
        sys.stdout.flush()
        self.idx += 1
    def finish(self, success=True):
        symbol = f"{Fore.SUCCESS}✔" if success else f"{Fore.ERROR}✘"
        sys.stdout.write(f"\r{symbol}{Fore.RESET} {self.message} Finalizado.\n")
class ProgressBar:
    def __init__(self, total, label="Progresso", width=30):
        self.total = total
        self.label = label
        self.width = width
    def update(self, current):
        perc = min(100, int((current / self.total) * 100))
        filled = int((self.width * current) // self.total)
        bar = "█" * filled + "░" * (self.width - filled)
        color = Fore.SUCCESS if perc == 100 else Fore.PRIMARY
        sys.stdout.write(f"\r{self.label} {color}[{bar}] {perc}%{Fore.RESET}")
        sys.stdout.flush()
class AsyncAnimation:
    def __init__(self, frames, interval=0.1, debug=False, ping_pong=False, base_color=""):
        import shutil
        self.interval = interval
        self.running = threading.Event()
        self.lock = threading.Lock()
        self.ping_pong = ping_pong
        self.debug = debug
        self.base_color = base_color
        self.canvas_height = 0
        self.atomic_frames = [] 
        self._force_redraw = False
        if frames:
            term_width = shutil.get_terminal_size().columns
            self.canvas_height = max(len(f.split('\n')) for f in frames)
            for f in frames:
                lines = f.split('\n')
                while len(lines) < self.canvas_height:
                    lines.append("")
                frame_buffer = ""
                for i, line in enumerate(lines):
                    clean_line = line.rstrip()
                    safe_line = clean_line[:term_width - 15]
                    prefix = f"\x1b[90m{i+1:02} |\x1b[0m " if self.debug else ""
                    frame_buffer += f"\r{prefix}{self.base_color}{safe_line}\x1b[0m\x1b[K"
                    if i < self.canvas_height - 1:
                        frame_buffer += "\n"
                self.atomic_frames.append(frame_buffer)
    def _animate(self):
        if hasattr(sys, '_doxoade_current_tracer'):
            sys.settrace(sys._doxoade_current_tracer)
        sys.stdout.write("\x1b[?25l")
        sys.stdout.flush()
        idx = 0
        step = 1
        count = len(self.atomic_frames)
        is_first_draw = True
        up_cmd = f"\x1b[{self.canvas_height - 1}A" if self.canvas_height > 1 else ""
        while self.running.is_set():
            frame_data = self.atomic_frames[idx]
            t_start = time.perf_counter()
            try:
                with self.lock:
                    if not is_first_draw and not self._force_redraw:
                        sys.stdout.write(up_cmd)
                    sys.stdout.write(frame_data)
                    sys.stdout.flush()
                    is_first_draw = False
                    self._force_redraw = False
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _animate: {e}")
                break
            if self.ping_pong and count > 1:
                idx += step
                if idx >= count - 1 or idx <= 0: step *= -1
            else:
                idx = (idx + 1) % count
            t_elapsed = time.perf_counter() - t_start
            time.sleep(max(0, self.interval - t_elapsed))
        self._cleanup_display()
    def _cleanup_display(self):
        with self.lock:
            try:
                if self.canvas_height > 0:
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                    for i in range(self.canvas_height):
                        sys.stdout.write("\x1b[2K")
                        if i < self.canvas_height - 1:
                            sys.stdout.write("\n")
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                sys.stdout.write("\x1b[?25h") 
                sys.stdout.flush()
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _cleanup_display: {e}")
    def start(self):
        if not self.atomic_frames: return
        self.running.set()
        self._thread = threading.Thread(target=self._animate)
        self._thread.start()
    def stop(self):
        if self.running.is_set():
            self.running.clear()
            if self._thread and self._thread.is_alive():
                self._thread.join(timeout=1.0)
    def print(self, text):
        from .doxcolors import NexusUI
        formatted = NexusUI.apply_tags(text)
        with self.lock:
            if self.canvas_height > 0:
                sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                for _ in range(self.canvas_height):
                    sys.stdout.write("\x1b[2K\x1b[B")
                sys.stdout.write(f"\r\x1b[{self.canvas_height}A")
            sys.stdout.write(f"{formatted}\n")
            sys.stdout.flush()
            self._force_redraw = True
    def __enter__(self):
        self.start()
        return self
    def __exit__(self, *args):
        self.stop()
def safe_print(*args, **kwargs):
    try:
        if ANSI_ENABLED:
            _original_print('\x1b[0m', end='')  
        _original_print(*args, **kwargs)
        if ANSI_ENABLED:
            _original_print('\x1b[0m', end='')  
    except RecursionError:
        builtins._doxoade_original_print(*args, **kwargs)
    except Exception:
        try:
            builtins._doxoade_original_print(*args, **kwargs)
        except:
            pass  
builtins.print = safe_print
class DoxColors:
    Fore = Fore; Back = Back; Style = Style; UI = NexusUI
    rgb = staticmethod(rgb); hex = staticmethod(hex_to_ansi)
    AsyncAnimation = AsyncAnimation
colors = DoxColors
def init(autoreset=True):
    if os.name == 'nt' and ANSI_ENABLED:
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 4)
        except Exception as e:
            pass
    if autoreset:
        atexit.register(_force_reset)
```
