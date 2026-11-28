# -*- coding: utf-8 -*-
# doxoade/tools/consult_reader_probe.py
"""
Sonda forense do ConsultDocReaderView (ProDeNov §3.1.6 — Anti Long Shot).

Objetivo: isolar ONDE nasce a fragmentação de texto no Reader:
  (A) no arquivo consult_active_doc.md gravado pelo run_read.py, ou
  (B) no splitter de markdown do Lua (style_line_markdown).

Como:
  1. Imprime repr() das primeiras linhas do .md que o Reader leu.
  2. Verifica paridade de fences ``` (ímpar = bloco aberto vaza estilo).
  3. Simula em Python o style_line_markdown do 08c e marca linhas onde o
     texto visível < 50% do texto original (FRAGMENT-RISK).
  4. Com --path, compara linha-a-linha contra o content no FTS5 e aponta
     o primeiro índice de divergência (arquivo vs banco).

Uso:
  python doxoade/tools/consult_reader_probe.py --md "<caminho do consult_active_doc.md>"
  python doxoade/tools/consult_reader_probe.py --md ... --path python/basic/30_days/day_10_loops
"""
from __future__ import annotations

import argparse
import math
import re
import sqlite3
import sys
from pathlib import Path

RE_HEADER = re.compile(r"^(#+)\s+(.+)$")
RE_QUOTE = re.compile(r"^>\s?(.*)$")
RE_LIST = re.compile(r"^([-*+])\s+(.*)$")


def visible_text(line: str) -> str:
    """Porte fiel do style_line_markdown do 08c: retorna o texto que o Lua desenha."""
    if not line:
        return ""
    m = RE_HEADER.match(line)
    if m:
        return m.group(2)
    m = RE_QUOTE.match(line)
    if m:
        return m.group(1)
    out = []
    m = RE_LIST.match(line)
    if m:
        out.append("• ")
        line = m.group(2)
    pos, n = 0, len(line)
    while pos < n:
        a = line.find("`", pos)
        c = line.find("**", pos)
        a = a if a >= 0 else math.inf
        c = c if c >= 0 else math.inf
        nxt = min(a, c, math.inf)
        if nxt == math.inf:
            out.append(line[pos:])
            break
        if nxt > pos:
            out.append(line[pos:nxt])
        if nxt == a:
            d = line.find("`", int(a) + 1)
            if d >= 0:
                out.append(line[int(a) + 1:d])
                pos = d + 1
            else:
                out.append(line[int(a) + 1:])
                break
        else:
            d = line.find("**", int(c) + 2)
            if d >= 0:
                out.append(line[int(c) + 2:d])
                pos = d + 2
            else:
                out.append(line[int(nxt):])
                break
    return "".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Sonda forense do Reader Consult")
    ap.add_argument("--md", type=str, required=True, help="Caminho do consult_active_doc.md")
    ap.add_argument("--path", type=str, default=None, help="path no FTS5 para comparar")
    ap.add_argument("--lines", type=int, default=30, help="nº de linhas iniciais a imprimir")
    args = ap.parse_args()

    md_path = Path(args.md)
    if not md_path.exists():
        print(f"❌ Arquivo não encontrado: {md_path}")
        return 1
    raw = md_path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()

    print("=" * 72)
    print(f"🔬 SONDA READER — {md_path}")
    print(f"   linhas: {len(lines)} | bytes: {len(raw.encode('utf-8', 'ignore'))}")
    fences = sum(1 for l in lines if l.lstrip().startswith("```"))
    print(f"   fences ``` : {fences} ({'PAR ✔' if fences % 2 == 0 else 'ÍMPAR ❌ — bloco aberto vaza estilo'})")
    print("=" * 72)

    print(f"\n📄 REPR das primeiras {args.lines} linhas:")
    for i, l in enumerate(lines[:args.lines], 1):
        print(f"   {i:4d} | {l!r}")

    print("\n⚠️  LINHAS COM FRAGMENT-RISK (texto visível < 50% do original):")
    risks = 0
    for i, l in enumerate(lines, 1):
        s = l.strip()
        if not s or s.startswith("```"):
            continue
        vis = visible_text(l).strip()
        ratio = (len(vis) / len(s)) if s else 1.0
        if ratio < 0.5:
            risks += 1
            if risks <= 15:
                print(f"   {i:4d} | ratio={ratio:.2f} | original={l!r}")
                print(f"        | visível ={vis!r}")
    if risks == 0:
        print("   nenhuma — o splitter Lua NÃO é o suspeito; olhe o arquivo/banco.")
    else:
        print(f"   total: {risks} linha(s) em risco.")

    if args.path:
        db = Path.home() / ".doxoade" / "consult_docs_fts5.db"
        if not db.exists():
            print(f"\n❌ Banco não encontrado: {db}")
            return 1
        conn = sqlite3.connect(str(db), timeout=15.0)
        row = conn.execute(
            "SELECT content FROM docs WHERE path = ? LIMIT 1;", (args.path,)
        ).fetchone()
        conn.close()
        if not row or not row[0]:
            print(f"\n❌ path não localizado no banco: {args.path}")
            return 1
        db_lines = row[0].splitlines()
        print(f"\n🆚 COMPARAÇÃO ARQUIVO vs BANCO ({args.path}):")
        print(f"   arquivo={len(lines)} linhas | banco={len(db_lines)} linhas")
        # o run_read.py pode prependar '# 📖 title'; alinha pelo primeiro índice comum
        offset = 0
        if lines and db_lines and lines[0] != db_lines[0]:
            for cand in range(0, min(4, len(lines))):
                if cand < len(db_lines) or lines[cand] in db_lines[:4]:
                    offset = cand
                    break
        first_div = None
        for i in range(max(len(lines) - offset, len(db_lines))):
            f_l = lines[i + offset] if (i + offset) < len(lines) else None
            d_l = db_lines[i] if i < len(db_lines) else None
            if f_l != d_l:
                first_div = i
                break
        if first_div is None:
            print("   ✔ idênticos — fragmentação nasce NO RENDER LUA.")
        else:
            print(f"   ❌ primeira divergência no índice {first_div} (offset {offset}):")
            print(f"      arquivo: {lines[first_div + offset] if (first_div + offset) < len(lines) else None!r}")
            print(f"      banco  : {db_lines[first_div] if first_div < len(db_lines) else None!r}")
    print("\n" + "=" * 72)
    return 0


if __name__ == "__main__":
    sys.exit(main())
