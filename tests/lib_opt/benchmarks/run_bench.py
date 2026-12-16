# doxoade/tests/lib_opt/benchmarks/run_bench.py
import subprocess
import sys
print('== Benchmark Click ==')
subprocess.run([sys.executable, 'bench_click_pure.py'], check=True)
subprocess.run([sys.executable, 'bench_click_optimized.py'], check=True)