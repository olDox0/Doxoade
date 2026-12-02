# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-02T04:16:14.262614+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 1
- **Files in Report:** 1
- **Avg Complexity:** 7.00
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

### ⚡ [Anúbis] `tests/diff_optval.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** parse_md_blocks, main

```python
import re, sys, difflib
from pathlib import Path
BASE_DIR = Path(".doxoade/probe_tokens_output")
def parse_md_blocks(md_path):
    text = Path(md_path).read_text(encoding='utf-8', errors='ignore')
    header_re = re.compile(r'^
    fence_re = re.compile(r'^(`{3,})\w*\n(.*?)^\1\s*$', re.MULTILINE | re.DOTALL)
    headers = list(header_re.finditer(text))
    result = {}
    for i, hm in enumerate(headers):
        path = hm.group(1)
        start = hm.end()
        end = headers[i+1].start() if i+1 < len(headers) else len(text)
        fm = fence_re.search(text[start:end])
        if fm:
            result[path] = fm.group(2)
    return result
def main():
    if len(sys.argv) < 3:
        print("Uso: python tests/diff_optval.py <md_a> <md_b> [filtro_path]")
        print("Ex:  python tests/diff_optval.py out_2.md out_5.md graph_builder")
        return
    pa = Path(sys.argv[1]) if Path(sys.argv[1]).exists() else BASE_DIR / sys.argv[1]
    pb = Path(sys.argv[2]) if Path(sys.argv[2]).exists() else BASE_DIR / sys.argv[2]
    path_filter = sys.argv[3].lower() if len(sys.argv) > 3 else None
    blocks_a, blocks_b = parse_md_blocks(pa), parse_md_blocks(pb)
    common = set(blocks_a) & set(blocks_b)
    if path_filter:
        common = {p for p in common if path_filter in p.lower()}
    if not common:
        print("❌ Nenhum arquivo em comum para comparar.")
        return
    print("=" * 88)
    print(f"📊 ECONOMIA POR ARQUIVO: {pa.name} → {pb.name}")
    print("=" * 88)
    total_a = total_b = 0
    for p in sorted(common):
        la, lb = len(blocks_a[p]), len(blocks_b[p])
        total_a += la; total_b += lb
        delta = la - lb
        pct = (delta / la * 100) if la else 0
        flag = "🟢" if delta > 0 else ("🔴" if delta < 0 else "⚪")
        print(f"{flag} {p:<55} {la:>7} → {lb:>7} | Δ{delta:+6} ({pct:+5.1f}%)")
    print("-" * 88)
    td = total_a - total_b
    print(f"   TOTAL: {total_a} → {total_b} | Δ{td:+} ({(td/total_a*100) if total_a else 0:+.1f}%)")
    target = max(common, key=lambda p: abs(len(blocks_a[p]) - len(blocks_b[p])))
    print("\n" + "=" * 88)
    print(f"🔍 DIFF DETALHADO (maior variação): {target}")
    print("=" * 88)
    diff = difflib.unified_diff(
        blocks_a[target].splitlines(keepends=True),
        blocks_b[target].splitlines(keepends=True),
        fromfile=pa.name, tofile=pb.name, n=2
    )
    sys.stdout.writelines(diff)
if __name__ == "__main__":
    main()
```
