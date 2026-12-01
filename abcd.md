# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-01T21:57:57.520203+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 1
- **Files in Report:** 1
- **Avg Complexity:** 9.00
- **Debt Tags:** 0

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

### ⚡ [Hades] `tests/probe_tokens.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** run_command_with_progress, run_probe
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
# -*- coding: utf-8 -*-
import os
import sys
import subprocess
import time
from pathlib import Path
from datetime import datetime
TARGET_DIR = "doxoade/commands/intelligence_systems/"
OUTPUT_BASE = Path(".doxoade") / "probe_tokens_output"
OUTPUT_BASE.mkdir(parents=True, exist_ok=True)
CONFIGS = [
    ("1. Base (Sem flags)", ""),
    ("2. Minificação Padrão", "-nd -ns -nc -cb"),
    ("3. + Opt-Val Apply", "-nd -ns -nc -cb --opt-val-apply"),
    ("4. + Minify Keys (ULTIMATE)", "-nd -ns -nc -cb --opt-val-apply --minify-keys"),
]
TIMEOUT_SECONDS = 300  
def run_command_with_progress(cmd: str, config_name: str) -> tuple[bool, str]:
    print(f"\n{'='*70}")
    print(f"▶ {config_name}")
    print(f"  Comando: {cmd}")
    print(f"  Timeout: {TIMEOUT_SECONDS}s")
    print(f"{'='*70}\n")
    start_time = time.time()
    output_lines = []
    try:
        process = subprocess.Popen(
            cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding='utf-8',
            errors='replace',
            bufsize=1  
        )
        for line in process.stdout:
            elapsed = time.time() - start_time
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] ({elapsed:5.1f}s) {line.rstrip()}")
            output_lines.append(line)
            if elapsed > TIMEOUT_SECONDS:
                print(f"\n[TIMEOUT] Processo excedeu {TIMEOUT_SECONDS}s. Terminando...")
                process.terminate()
                try: process.wait(timeout=5)
                except subprocess.TimeoutExpired: process.kill()
                return False, "".join(output_lines)
        process.wait()
        elapsed = time.time() - start_time
        if process.returncode == 0:
            print(f"\n[OK] Concluído em {elapsed:.2f}s")
            return True, "".join(output_lines)
        else:
            print(f"\n[ERRO] Processo falhou com código {process.returncode}")
            return False, "".join(output_lines)
    except Exception as e:
        print(f"\n[EXCEÇÃO] {type(e).__name__}: {e}")
        return False, str(e)
def run_probe():
    print("[TESTE] Iniciando Sonda de Benchmark de Tokens...\n")
    print(f"Target: {TARGET_DIR}")
    print(f"Output: {OUTPUT_BASE}")
    print(f"Configurações: {len(CONFIGS)}")
    print(f"Timeout por config: {TIMEOUT_SECONDS}s\n")
    results = []
    base_size = 0
    for name, flags in CONFIGS:
        safe_name = name.split('.')[0].strip().replace(' ', '_').replace('(', '').replace(')', '')
        output_file = OUTPUT_BASE / f"out_{safe_name}.md"
        cmd = f'doxoade intelligence "{TARGET_DIR}" --md -s {flags} -o "{output_file}"'
        success, output = run_command_with_progress(cmd, name)
        if not success:
            print(f"  [ERRO] Falha na execução da configuração: {name}")
            results.append({
                "name": name,
                "bytes": 0,
                "tokens": 0,
                "savings": 0,
                "status": "FAILED"
            })
            continue
        if output_file.exists():
            size_bytes = output_file.stat().st_size
            est_tokens = size_bytes // 4
            if "Base" in name: base_size = size_bytes
            savings = ((base_size - size_bytes) / base_size * 100) if base_size > 0 else 0
            results.append({
                "name": name,
                "bytes": size_bytes,
                "tokens": est_tokens,
                "savings": savings,
                "status": "OK"
            })
            print(f"  [OK] {size_bytes:,} bytes (~{est_tokens:,} tokens) | Economia: {savings:.1f}%\n")
        else:
            print(f"  [ERRO] Arquivo de saída não gerado: {output_file}\n")
            results.append({
                "name": name,
                "bytes": 0,
                "tokens": 0,
                "savings": 0,
                "status": "NO_OUTPUT"
            })
    print("\n" + "=" * 80)
    print("📊 RELATÓRIO DE ECONOMIA DE TOKENS")
    print("=" * 80)
    print(f"{'Configuração':<35} | {'Status':<10} | {'Bytes':>10} | {'Tokens (est)':>12} | {'Economia':>8}")
    print("-" * 80)
    for r in results:
        status_icon = "✔" if r["status"] == "OK" else "✘"
        print(f"{r['name']:<35} | {status_icon} {r['status']:<8} | {r['bytes']:>10,} | {r['tokens']:>12,} | {r['savings']:>7.1f}%")
    print("=" * 80)
    report_file = OUTPUT_BASE / "probe_report.json"
    import json
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "target": TARGET_DIR,
            "timeout": TIMEOUT_SECONDS,
            "results": results
        }, f, indent=2, ensure_ascii=False)
    print(f"\n[INFO] Relatório salvo em: {report_file}")
if __name__ == "__main__": run_probe()
```
