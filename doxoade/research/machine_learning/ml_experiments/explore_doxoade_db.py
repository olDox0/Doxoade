# doxoade/research/machine_learning/ml_experiments/explore_doxoade_db.py
"""
Explorador do Banco Doxoade (300MB, 10 meses).
Objetivo: Mapear volume real e distribuições antes de escolher experimentos.
"""
import sys
import sqlite3
from pathlib import Path

project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE


def fmt_size(b):
    for u in ['B', 'KB', 'MB', 'GB']:
        if b < 1024: return f"{b:.2f} {u}"
        b /= 1024


def explore():
    print(f"\n[INFO] Banco Doxoade")
    print("=" * 70)
    print(f"  Caminho: {GLOBAL_DB_FILE}")
    print(f"  Tamanho: {fmt_size(GLOBAL_DB_FILE.stat().st_size)}")
    
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    # 1. Contagem por tabela
    print(f"\n[1] Volume por Tabela:")
    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).fetchall()
    
    counts = {}
    for t in tables:
        try:
            c = conn.execute(f"SELECT COUNT(*) FROM {t['name']}").fetchone()[0]
            counts[t['name']] = c
            bar = '█' * min(50, c // 200) if c > 0 else ''
            print(f"  • {t['name']:<25} {c:>10,} {bar}")
        except Exception as e:
            print(f"  • {t['name']:<25} [ER] {e}")
    
    # 2. Distribuição temporal (operational_logs)
    print(f"\n[2] Distribuição Temporal (operational_logs):")
    try:
        rows = conn.execute("""
            SELECT strftime('%Y-%m', timestamp) as month, COUNT(*) as count
            FROM operational_logs
            GROUP BY month ORDER BY month
        """).fetchall()
        for r in rows:
            bar = '█' * min(50, r['count'] // 500)
            print(f"  {r['month']} | {r['count']:>8,} | {bar}")
    except Exception as e:
        print(f"  [ER] {e}")
    
    # 3. Top subsystems
    print(f"\n[3] Top Subsystems (operational_logs):")
    try:
        rows = conn.execute("""
            SELECT subsystem, COUNT(*) as count
            FROM operational_logs GROUP BY subsystem
            ORDER BY count DESC LIMIT 15
        """).fetchall()
        for r in rows:
            print(f"  • {r['subsystem']:<25} {r['count']:>8,}")
    except Exception as e:
        print(f"  [ER] {e}")
    
    # 4. Top actions
    print(f"\n[4] Top Actions (operational_logs):")
    try:
        rows = conn.execute("""
            SELECT action, COUNT(*) as count
            FROM operational_logs GROUP BY action
            ORDER BY count DESC LIMIT 15
        """).fetchall()
        for r in rows:
            print(f"  • {r['action']:<30} {r['count']:>8,}")
    except Exception as e:
        print(f"  [ER] {e}")
    
    # 5. Command history stats
    print(f"\n[5] Comandos Mais Usados (command_history):")
    try:
        rows = conn.execute("""
            SELECT command_name, COUNT(*) as count,
                   AVG(duration_ms) as avg_ms,
                   AVG(exit_code) as avg_exit
            FROM command_history
            GROUP BY command_name ORDER BY count DESC LIMIT 15
        """).fetchall()
        print(f"  {'Comando':<25} {'Uso':>8} {'Avg(ms)':>10} {'Avg Exit':>10}")
        print(f"  {'-'*55}")
        for r in rows:
            avg_ms = r['avg_ms'] if r['avg_ms'] else 0
            print(f"  {r['command_name']:<25} {r['count']:>8,} {avg_ms:>10.1f} {r['avg_exit']:>10.2f}")
    except Exception as e:
        print(f"  [ER] {e}")
    
    # 6. Knowledge lexicon categories
    print(f"\n[6] Categorias do Knowledge Lexicon:")
    try:
        rows = conn.execute("""
            SELECT category, COUNT(*) as count
            FROM knowledge_lexicon GROUP BY category
            ORDER BY count DESC
        """).fetchall()
        for r in rows:
            cat = r['category'] if r['category'] else 'NULL'
            print(f"  • {cat:<25} {r['count']:>6,}")
    except Exception as e:
        print(f"  [ER] {e}")
    
    # 7. Open incidents severity
    print(f"\n[7] Severidade dos Incidentes Abertos:")
    try:
        rows = conn.execute("""
            SELECT severity, COUNT(*) as count
            FROM open_incidents GROUP BY severity
            ORDER BY count DESC
        """).fetchall()
        for r in rows:
            sev = r['severity'] if r['severity'] else 'NULL'
            print(f"  • {sev:<25} {r['count']:>6,}")
    except Exception as e:
        print(f"  [ER] {e}")
    
    # 8. Open incidents categories
    print(f"\n[8] Categorias dos Incidentes:")
    try:
        rows = conn.execute("""
            SELECT category, COUNT(*) as count
            FROM open_incidents GROUP BY category
            ORDER BY count DESC
        """).fetchall()
        for r in rows:
            print(f"  • {r['category']:<25} {r['count']:>6,}")
    except Exception as e:
        print(f"  [ER] {e}")
    
    conn.close()
    print(f"\n[OK] Exploração concluída.\n")


if __name__ == "__main__":
    explore()
