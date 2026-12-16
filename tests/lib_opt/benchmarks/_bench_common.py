# doxoade/tests/lib_opt/benchmarks/_bench_common.py
import sys
sys.modules.pop('click', None)
from _bench_common import run
if __name__ == '__main__':
    t = run()
    print(f"[PURE CLICK] tempo total: {t:.4f}s")
