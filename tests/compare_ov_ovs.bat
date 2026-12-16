@echo off
REM Roda -ov e -ovs apenas na fixture minima e compara os JSONs
setlocal

set FIXTURE=tests\fixtures\semantic_small.py
set OUTDIR=tests\_compare_out
if exist %OUTDIR% rmdir /s /q %OUTDIR%
mkdir %OUTDIR%

echo === [1/3] Rodando -ov (classico) ===
doxoade intelligence %FIXTURE% --md -s -nd -ns -nc -cb -ov -o %OUTDIR%\out_ov
if errorlevel 1 (echo FALHOU -ov & exit /b 1)

echo === [2/3] Rodando -ovs (semantico) ===
doxoade intelligence %FIXTURE% --md -s -nd -ns -nc -cb -ovs -o %OUTDIR%\out_ovs
if errorlevel 1 (echo FALHOU -ovs & exit /b 1)

echo === [3/3] Comparando ===
python 
import json, sys
a = json.load(open("tests/_compare_out/out_ov.optval.json"))
b = json.load(open("tests/_compare_out/out_ovs.optval.json"))
ta = sum(r["total"] for r in a); tb = sum(r["total"] for r in b)
print(f"OV : {ta} candidatos em {len(a)} arquivo(s)")
print(f"OVS: {tb} candidatos em {len(b)} arquivo(s)")
ma = {c["original"]: c["suggested"] for r in a for c in r["candidates"]}
mb = {c["original"]: c["suggested"] for r in b for c in r["candidates"]}
for k in sorted(set(ma) | set(mb)):
    print(f"  {k:<24}  ov={ma.get(k)!r:<12}  ovs={mb.get(k)!r:<12}")
exit()

endlocal
