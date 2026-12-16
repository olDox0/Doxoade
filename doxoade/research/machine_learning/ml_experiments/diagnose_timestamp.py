# doxoade/research/machine_learning/ml_experiments/diagnose_timestamp.py
"""
Diagnóstico do formato de timestamp no command_history.
"""
import sys
import sqlite3
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE


def diagnose():
    print("\n[INFO] Diagnóstico de Timestamp")
    print("=" * 70)
    
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    # 1. Verificar amostras de timestamp
    print("\n[1] Amostras de timestamp (primeiros 10):")
    rows = conn.execute("""
        SELECT id, command_name, timestamp
        FROM command_history
        WHERE timestamp IS NOT NULL
        LIMIT 10
    """).fetchall()
    
    for row in rows:
        print(f"  ID {row['id']}: {row['command_name']:<20} | {row['timestamp']}")
    
    # 2. Verificar formatos distintos
    print("\n[2] Formatos distintos de timestamp:")
    rows = conn.execute("""
        SELECT DISTINCT timestamp
        FROM command_history
        WHERE timestamp IS NOT NULL
        LIMIT 20
    """).fetchall()
    
    for row in rows[:10]:
        ts = row['timestamp']
        print(f"  {ts}")
    
    # 3. Testar parsing manual
    print("\n[3] Teste de parsing:")
    from datetime import datetime
    
    test_timestamps = [
        "2026-12-13T21:18:43.123456+00:00",
        "2026-12-13T21:18:43.123456Z",
        "2026-12-13T21:18:43+00:00",
        "2026-12-13 21:18:43",
    ]
    
    for ts in test_timestamps:
        try:
            # Tentar parse ISO
            dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
            print(f"  ✓ {ts} → {dt}")
        except Exception as e:
            print(f"  ✗ {ts} → {e}")
    
    conn.close()
    print(f"\n[OK] Diagnóstico concluído.\n")


if __name__ == "__main__":
    diagnose()