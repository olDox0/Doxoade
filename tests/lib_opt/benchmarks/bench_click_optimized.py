# doxoade/tests/lib_opt/benchmarks/bench_click_optimized.py
import sys
from pathlib import Path
OPT_CLICK_PATH = Path('C:\\Users\\olDox222\\AppData\\Local\\Temp\\vulcan_opt_click_x2zf56oi')
sys.path.insert(0, str(OPT_CLICK_PATH))
sys.modules.pop('click', None)
from _bench_common import run
if __name__ == '__main__':
    t = run()
    print(f"[OPTIMIZED CLICK] tempo total: {t:.4f}s")
