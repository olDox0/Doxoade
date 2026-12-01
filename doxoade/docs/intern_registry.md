---

2026.12.01 - Dox. Lazarus - deu lock-in na hora de rodar teste de sistema, se não fosse o logging adicionado nunca se saberia o problema. evidencia: ```

(venv) C:\Users\olDox222\Documents\A20251122\DOSSIER\Altonomo\Projetos_E_Programas\Projeto OADE\doxoade>python tests/probe_tokens.py
[TESTE] Iniciando Sonda de Benchmark de Tokens...

Target: doxoade/commands/intelligence_systems/
Output: .doxoade\probe_tokens_output
Configurações: 4
Timeout por config: 300s


======================================================================
▶ 1. Base (Sem flags)
  Comando: doxoade intelligence "doxoade/commands/intelligence_systems/" --md -s  -o ".doxoade\probe_tokens_output\out_1.md"
  Timeout: 300s
======================================================================

[01:21:30] (  6.2s)
[01:21:30] (  6.2s)                                            [SYSTEM CRASH DETECTED]
[01:21:30] (  6.2s)
[01:21:30] (  6.2s) ______________________________________________________________________________________________________________
[01:21:30] (  6.2s)                                              [RELATÓRIO SOB ERRO]
[01:21:30] (  6.2s)
[01:21:30] (  6.2s)   🆔 ID EVENTO   : C13F6FFF             📅 HORÁRIO : 2026-12-01 01:21:29
[01:21:30] (  6.2s)   🚀 INVOCAÇÃO   : doxoade              🚪 EXIT CODE : 1
[01:21:30] (  6.2s)
[01:21:30] (  6.2s)   ■ CAUSA RAIZ (Necropsia de Sistema):
[01:21:30] (  6.2s)     STATUS : FALHA_DE_CONTRATO
[01:21:30] (  6.2s)     LAUDO  : AttributeError: o código assumiu uma garantia que o contrato não oferece (chave/atributo/índice inexistente). 'tuple' object has no attribute 'params'
[01:21:30] (  6.2s)
[01:21:30] (  6.2s)   ■ CENA DO CRIME (Triangulação de Código):
[01:21:30] (  6.2s)     ALVO FONTE  : intelligence.py | COORDENADA: C:\Users\olDox222\Documents\A20251122\DOSSIER\Altonomo\Projetos_E_Programas\Projeto OADE\doxoade\doxoade\commands\intelligence_systems\intelligence.py:152
[01:21:30] (  6.2s)          150 | ignore_spec = get_ignore_spec(root, extra_patterns=extra_patterns)
[01:21:30] (  6.2s)          151 |
[01:21:30] (  6.2s)      >>  152 | with ExecutionLogger('intelligence', root, ctx.params):
[01:21:30] (  6.2s)          153 | console.print("[bold gold3]🔍 Doxoade Chief Insight v95.6 (Qwen Ready)[/bold gold3]")
[01:21:30] (  6.2s)          154 | if level and level > 0:
[01:21:30] (  6.2s)
[01:21:30] (  6.2s)   ■ CADEIA DE ENVOLVIMENTO (Anatomia da Queda):
[01:21:30] (  6.3s)     [0] [PY] ↳ intelligence              (intelligence.py:121)
[01:21:30] (  6.3s)          119 | scan_paths = paths if paths else ('.',)
[01:21:30] (  6.3s)          120 | try:
[01:21:30] (  6.3s)      >>  121 | _run_dossier_scan(
[01:21:30] (  6.3s)          122 | scan_paths, output, docs, source, compact_imports, no_comments, no_spaces,
[01:21:30] (  6.3s)          123 | no_docstrings, compact_blocks, concatenate, focus, ai_export, md, opt_val,
[01:21:30] (  6.3s)     [1] [PY] ↳ _run_dossier_scan         (intelligence.py:152)
[01:21:30] (  6.3s)          150 | ignore_spec = get_ignore_spec(root, extra_patterns=extra_patterns)
[01:21:30] (  6.3s)          151 |
[01:21:30] (  6.3s)      >>  152 | with ExecutionLogger('intelligence', root, ctx.params):
[01:21:30] (  6.3s)          153 | console.print("[bold gold3]🔍 Doxoade Chief Insight v95.6 (Qwen Ready)[/bold gold3]")
[01:21:30] (  6.3s)          154 | if level and level > 0:
[01:21:30] (  6.3s)
[01:21:30] (  6.3s) ______________________________________________________________________________________________________________
[01:21:30] (  6.3s)                                            [OPÇÕES DE INTERVENÇÃO]
[01:21:30] (  6.3s)
[01:21:30] (  6.3s)
[01:21:30] (  6.3s)   1.  [GIT]  Diff intelligence.py                         2.  [EDIT] Abrir no Doxly (Lite XL) Linha 152
[01:21:30] (  6.3s)   3.  [INFO] Ver logs brutos                              4.  [DEBUG] Diagnóstico Pipeline
[01:21:30] (  6.3s)   5.  [IO]    Analisar Dados e Memória                    6.  [CODE]  Console Interativo
[01:21:30] (  6.3s)   7.  [HORUS] Ver Timeline NSR (Shadow)                   0.  [EXIT] Encerrar sessão
[01:21:30] (  6.3s)   8.  [FIX]  Dry-Run da Correção (Anúbis)
[01:21:30] (  6.3s)
3
[01:22:18] ( 54.5s)   Sua decisão (ex: 34):

 ``` codigo: ```
# -*- coding: utf-8 -*-
# tests/probe_tokens.py
"""
Sonda de Benchmark de Tokens (Eixo D - Simplificado).
Compara o tamanho em bytes (e tokens estimados) de diferentes configurações de minificação.
"""
import os
import sys
import subprocess
import time
from pathlib import Path
from datetime import datetime

TARGET_DIR = "doxoade/commands/intelligence_systems/"
OUTPUT_BASE = Path(".doxoade") / "probe_tokens_output"
OUTPUT_BASE.mkdir(parents=True, exist_ok=True)

# Configurações simplificadas (Eixo A pulado)
CONFIGS = [
    ("1. Base (Sem flags)", ""),
    ("2. Minificação Padrão", "-nd -ns -nc -cb"),
    ("3. + Opt-Val Apply", "-nd -ns -nc -cb --opt-val-apply"),
    ("4. + Minify Keys (ULTIMATE)", "-nd -ns -nc -cb --opt-val-apply --minify-keys"),
]

# Timeout máximo por configuração (em segundos)
TIMEOUT_SECONDS = 300  # 5 minutos

def run_command_with_progress(cmd: str, config_name: str) -> tuple[bool, str]:
    """
    Executa um comando com streaming de output em tempo real.
    Retorna (sucesso, output_completo).
    """
    print(f"\n{'='*70}")
    print(f"▶ {config_name}")
    print(f"  Comando: {cmd}")
    print(f"  Timeout: {TIMEOUT_SECONDS}s")
    print(f"{'='*70}\n")
    
    start_time = time.time()
    output_lines = []
    
    try:
        # Usa Popen para streaming em tempo real
        process = subprocess.Popen(
            cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding='utf-8',
            errors='replace',
            bufsize=1  # Line-buffered
        )
        
        # Lê output em tempo real
        for line in process.stdout:
            elapsed = time.time() - start_time
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            # Mostra progresso com timestamp
            print(f"[{timestamp}] ({elapsed:5.1f}s) {line.rstrip()}")
            output_lines.append(line)
            
            # Timeout check
            if elapsed > TIMEOUT_SECONDS:
                print(f"\n[TIMEOUT] Processo excedeu {TIMEOUT_SECONDS}s. Terminando...")
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                return False, "".join(output_lines)
        
        # Aguarda conclusão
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
        # Sanitiza nome para arquivo
        safe_name = name.split('.')[0].strip().replace(' ', '_').replace('(', '').replace(')', '')
        output_file = OUTPUT_BASE / f"out_{safe_name}.md"
        
        # Monta comando com caminho escapado
        cmd = f'doxoade intelligence "{TARGET_DIR}" --md -s {flags} -o "{output_file}"'
        
        # Executa com progresso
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
            # Estimativa grosseira: 1 token ≈ 4 bytes em código/Markdown
            est_tokens = size_bytes // 4
            
            if "Base" in name:
                base_size = size_bytes
                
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

    # Relatório Final
    print("\n" + "=" * 80)
    print("📊 RELATÓRIO DE ECONOMIA DE TOKENS")
    print("=" * 80)
    print(f"{'Configuração':<35} | {'Status':<10} | {'Bytes':>10} | {'Tokens (est)':>12} | {'Economia':>8}")
    print("-" * 80)
    for r in results:
        status_icon = "✔" if r["status"] == "OK" else "✘"
        print(f"{r['name']:<35} | {status_icon} {r['status']:<8} | {r['bytes']:>10,} | {r['tokens']:>12,} | {r['savings']:>7.1f}%")
    print("=" * 80)
    
    # Salva relatório em JSON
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

if __name__ == "__main__":
    run_probe()
 ```

---

 
