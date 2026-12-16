# doxoade/research/machine_learning/ml_experiments/exp_contextual_errors.py
"""
Experimento E4b: Análise Contextual de Erros.
Objetivo: Correlacionar taxa de erro com comandos/projetos ao longo do tempo.
Dados: command_history (38.323 registros).
"""
import sys
import sqlite3
import numpy as np
from pathlib import Path
from collections import defaultdict, Counter
from datetime import datetime

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE


def load_command_history():
    """Carrega command_history do banco."""
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    rows = conn.execute("""
        SELECT 
            id, command_name, timestamp, exit_code, duration_ms,
            working_dir
        FROM command_history
        WHERE timestamp IS NOT NULL
    """).fetchall()
    conn.close()
    
    return rows


def extract_contextual_features(rows):
    """Extrai features contextuais de cada comando."""
    features = []
    
    for row in rows:
        ts = row['timestamp']
        
        try:
            dt = datetime.fromisoformat(ts)
            
            features.append({
                'command': row['command_name'],
                'timestamp': ts,
                'year': dt.year,
                'month': dt.month,
                'day': dt.day,
                'exit_code': row['exit_code'] or 0,
                'working_dir': row['working_dir'] or '',
            })
        except Exception:
            continue
    
    return features


def analyze_errors_by_command_month(features):
    """Analisa taxa de erro por comando e mês."""
    print("\n[1/5] Taxa de Erro por Comando × Mês:")
    print("-" * 70)
    
    # Agrupar por comando e mês
    cmd_month_data = defaultdict(lambda: {'total': 0, 'errors': 0})
    
    for f in features:
        key = (f['command'], f"{f['year']}-{f['month']:02d}")
        cmd_month_data[key]['total'] += 1
        if f['exit_code'] != 0:
            cmd_month_data[key]['errors'] += 1
    
    # Top 10 comandos mais usados
    cmd_totals = Counter()
    for (cmd, month), data in cmd_month_data.items():
        cmd_totals[cmd] += data['total']
    
    top_commands = [cmd for cmd, _ in cmd_totals.most_common(10)]
    
    print(f"\n  Top 10 comandos mais usados:")
    for cmd in top_commands:
        total = cmd_totals[cmd]
        errors = sum(cmd_month_data[(cmd, m)]['errors'] for m in set(m for (c, m) in cmd_month_data.keys() if c == cmd))
        error_rate = errors / total * 100 if total > 0 else 0
        print(f"    {cmd:<30} {total:>6} usos ({error_rate:>5.1f}% erros)")
    
    # Matriz comando × mês (apenas comandos com > 100 usos)
    print(f"\n  Matriz de taxa de erro (comando × mês):")
    months = sorted(set(f"{f['year']}-{f['month']:02d}" for f in features))
    
    # Filtrar comandos com pelo menos 100 usos
    significant_commands = [cmd for cmd, total in cmd_totals.items() if total >= 100]
    
    print(f"\n  {'Comando':<25}", end='')
    for month in months[-6:]:  # Últimos 6 meses
        print(f" {month:<7}", end='')
    print()
    print("  " + "-" * 65)
    
    for cmd in significant_commands[:10]:
        print(f"  {cmd:<25}", end='')
        for month in months[-6:]:
            key = (cmd, month)
            if key in cmd_month_data:
                data = cmd_month_data[key]
                error_rate = data['errors'] / data['total'] * 100 if data['total'] > 0 else 0
                print(f" {error_rate:>5.1f}%", end='')
            else:
                print(f"    -  ", end='')
        print()


def analyze_errors_by_project(features):
    """Analisa taxa de erro por projeto (working_dir)."""
    print("\n[2/5] Taxa de Erro por Projeto:")
    print("-" * 70)
    
    # Extrair nome do projeto do working_dir
    project_data = defaultdict(lambda: {'total': 0, 'errors': 0, 'commands': Counter()})
    
    for f in features:
        # Extrair nome do projeto (último diretório significativo)
        working_dir = f['working_dir']
        parts = working_dir.replace('\\', '/').split('/')
        
        # Tentar identificar projeto (procurar por marcadores)
        project = 'unknown'
        for i, part in enumerate(parts):
            if part in ['Projeto OADE', 'Projetos_E_Programas'] and i + 1 < len(parts):
                project = parts[i + 1]
                break
            elif part and part not in ['Documents', 'DOSSIER', 'Altonomo', '']:
                project = part
        
        project_data[project]['total'] += 1
        project_data[project]['commands'][f['command']] += 1
        if f['exit_code'] != 0:
            project_data[project]['errors'] += 1
    
    # Top 10 projetos
    print(f"\n  Top 10 projetos por uso:")
    for project, data in sorted(project_data.items(), key=lambda x: x[1]['total'], reverse=True)[:10]:
        error_rate = data['errors'] / data['total'] * 100 if data['total'] > 0 else 0
        top_cmd = data['commands'].most_common(1)[0][0] if data['commands'] else 'N/A'
        print(f"    {project:<30} {data['total']:>6} comandos ({error_rate:>5.1f}% erros) [top: {top_cmd}]")


def analyze_temporal_trends(features):
    """Analisa tendências temporais de erros."""
    print("\n[3/5] Tendências Temporais de Erros:")
    print("-" * 70)
    
    # Agrupar por mês
    monthly_data = defaultdict(lambda: {'total': 0, 'errors': 0, 'commands': Counter()})
    
    for f in features:
        key = f"{f['year']}-{f['month']:02d}"
        monthly_data[key]['total'] += 1
        monthly_data[key]['commands'][f['command']] += 1
        if f['exit_code'] != 0:
            monthly_data[key]['errors'] += 1
    
    print(f"\n  Evolução mensal:")
    print(f"  {'Mês':<10} {'Comandos':>10} {'Erros':>8} {'Taxa':>8} {'Top Comando':<25}")
    print("  " + "-" * 65)
    
    for month in sorted(monthly_data.keys()):
        data = monthly_data[month]
        error_rate = data['errors'] / data['total'] * 100 if data['total'] > 0 else 0
        top_cmd = data['commands'].most_common(1)[0][0] if data['commands'] else 'N/A'
        print(f"  {month:<10} {data['total']:>10} {data['errors']:>8} {error_rate:>7.1f}% {top_cmd:<25}")


def analyze_error_clusters(features):
    """Identifica clusters de erros (períodos com alta taxa de erro)."""
    print("\n[4/5] Clusters de Erros (períodos críticos):")
    print("-" * 70)
    
    # Agrupar por semana
    weekly_data = defaultdict(lambda: {'total': 0, 'errors': 0, 'commands': Counter()})
    
    for f in features:
        dt = datetime.fromisoformat(f['timestamp'])
        week_key = f"{dt.year}-W{dt.isocalendar()[1]:02d}"
        weekly_data[week_key]['total'] += 1
        weekly_data[week_key]['commands'][f['command']] += 1
        if f['exit_code'] != 0:
            weekly_data[week_key]['errors'] += 1
    
    # Identificar semanas com taxa de erro > 5%
    critical_weeks = []
    for week, data in weekly_data.items():
        if data['total'] >= 50:  # Pelo menos 50 comandos na semana
            error_rate = data['errors'] / data['total'] * 100
            if error_rate > 5.0:
                top_cmds = data['commands'].most_common(3)
                critical_weeks.append({
                    'week': week,
                    'total': data['total'],
                    'errors': data['errors'],
                    'error_rate': error_rate,
                    'top_commands': top_cmds,
                })
    
    critical_weeks.sort(key=lambda x: x['error_rate'], reverse=True)
    
    print(f"\n  Semanas com taxa de erro > 5% (mínimo 50 comandos):")
    for cw in critical_weeks[:10]:
        print(f"\n  {cw['week']}: {cw['error_rate']:.1f}% erros ({cw['errors']}/{cw['total']})")
        print(f"    Comandos mais usados:")
        for cmd, count in cw['top_commands']:
            print(f"      • {cmd}: {count} usos")


def correlate_commands_with_errors(features):
    """Correlaciona comandos específicos com picos de erro."""
    print("\n[5/5] Correlação Comandos × Erros:")
    print("-" * 70)
    
    # Para cada comando, calcular taxa de erro por mês
    cmd_month_errors = defaultdict(lambda: defaultdict(lambda: {'total': 0, 'errors': 0}))
    
    for f in features:
        month = f"{f['year']}-{f['month']:02d}"
        cmd_month_errors[f['command']][month]['total'] += 1
        if f['exit_code'] != 0:
            cmd_month_errors[f['command']][month]['errors'] += 1
    
    # Identificar comandos com picos de erro
    print(f"\n  Comandos com picos de erro (>10% em algum mês):")
    
    for cmd, months_data in cmd_month_errors.items():
        peak_months = []
        for month, data in months_data.items():
            if data['total'] >= 20:  # Pelo menos 20 usos no mês
                error_rate = data['errors'] / data['total'] * 100
                if error_rate > 10.0:
                    peak_months.append((month, error_rate, data['total']))
        
        if peak_months:
            peak_months.sort(key=lambda x: x[1], reverse=True)
            print(f"\n    {cmd}:")
            for month, rate, total in peak_months[:3]:
                print(f"      • {month}: {rate:.1f}% erros ({total} usos)")


def run_experiment():
    print("\n[INFO] Experimento E4b: Análise Contextual de Erros")
    print("=" * 70)
    
    # 1. Carregar dados
    print("\n[1/5] Carregando command_history...")
    rows = load_command_history()
    print(f"  → {len(rows)} registros carregados")
    
    # 2. Extrair features contextuais
    print("\n[2/5] Extraindo features contextuais...")
    features = extract_contextual_features(rows)
    print(f"  → {len(features)} registros com timestamp válido")
    
    # 3. Análises
    analyze_errors_by_command_month(features)
    analyze_errors_by_project(features)
    analyze_temporal_trends(features)
    analyze_error_clusters(features)
    correlate_commands_with_errors(features)
    
    print(f"\n[OK] Experimento E4b concluído.\n")


if __name__ == "__main__":
    run_experiment()