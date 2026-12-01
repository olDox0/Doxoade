# probe_md.py
"""Sonda: de onde vêm os bytes do dossiê? (ProDeNov §3.1.6)"""
import json, os, collections, sys

path = sys.argv[1] if len(sys.argv) > 1 else 'doxly'
d = json.load(open(path, encoding='utf-8'))
by_ext = collections.Counter()
count  = collections.Counter()
top    = []

for f in d['codebase_map']:
    src = f.get('source_minified') or ''
    ext = os.path.splitext(f['path'])[1].lower() or '(sem ext)'
    by_ext[ext] += len(src)
    count[ext]  += 1
    top.append((len(src), f['path']))

total = sum(by_ext.values())
print(f"TOTAL SOURCE: {total:,} bytes | {len(d['codebase_map'])} arquivos\n")
for ext, n in by_ext.most_common():
    print(f"  {ext:<12} {n:>10,} bytes  {n/total*100:5.1f}%  ({count[ext]} arq)")
print("\nTOP 10 MAIORES:")
for size, p in sorted(top, reverse=True)[:10]:
    print(f"  {size:>10,}  {p}")
