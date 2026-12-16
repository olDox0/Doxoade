# doxoade/research/machine_learning/ml_experiments/exp_temporal_analysis.py
"""
Experimento E4: Análise Temporal do Uso do Doxoade.
Objetivo: Identificar padrões temporais de uso dos comandos.
Dados: command_history (38.323 registros).
"""
import sys
import sqlite3
import numpy as np
from pathlib import Path
from collections import Counter, defaultdict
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
            cpu_percent, peak_memory_mb
        FROM command_history
        WHERE timestamp IS NOT NULL
    """).fetchall()
    conn.close()
    
    return rows


def extract_temporal_features(rows):
    """Extrai features temporais de cada comando."""
    from datetime import datetime
    
    features = []
    
    for row in rows:
        ts = row['timestamp']
        
        # Parse ISO 8601 com timezone
        try:
            # datetime.fromisoformat() suporta formato ISO 8601 com timezone (Python 3.7+)
            dt = datetime.fromisoformat(ts)
            
            # Converter para hora local (opcional, mas útil para análise)
            # Se quiser UTC, remova a linha abaixo
            # dt_local = dt.astimezone()
            
            features.append({
                'command': row['command_name'],
                'timestamp': ts,
                'year': dt.year,
                'month': dt.month,
                'day': dt.day,
                'hour': dt.hour,
                'day_of_week': dt.weekday(),  # 0=segunda, 6=domingo
                'exit_code': row['exit_code'] or 0,
                'duration_ms': row['duration_ms'] or 0,
            })
        except Exception as e:
            # Skip registros com timestamp inválido
            continue
    
    return features


def analyze_hourly_patterns(features):
    """Analisa padrões por hora do dia."""
    print("\n[1/6] Padrões por Hora do Dia:")
    print("-" * 70)
    
    hourly_counts = Counter()
    hourly_errors = Counter()
    
    for f in features:
        hour = f['hour']
        hourly_counts[hour] += 1
        if f['exit_code'] != 0:
            hourly_errors[hour] += 1
    
    # Top 5 horas mais ativas
    print("\n  Top 5 horas mais ativas:")
    for hour, count in hourly_counts.most_common(5):
        error_rate = hourly_errors[hour] / count * 100 if count > 0 else 0
        print(f"    {hour:02d}:00 - {hour:02d}:59 : {count:>6} comandos ({error_rate:.1f}% erros)")
    
    # Top 5 horas com mais erros
    print("\n  Top 5 horas com mais erros:")
    error_hours = [(h, hourly_errors[h], hourly_counts[h]) for h in hourly_errors.keys()]
    error_hours.sort(key=lambda x: x[1], reverse=True)
    for hour, errors, total in error_hours[:5]:
        error_rate = errors / total * 100 if total > 0 else 0
        print(f"    {hour:02d}:00 - {hour:02d}:59 : {errors:>4} erros ({error_rate:.1f}% taxa)")


def analyze_weekly_patterns(features):
    """Analisa padrões por dia da semana."""
    print("\n[2/6] Padrões por Dia da Semana:")
    print("-" * 70)
    
    day_names = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
    daily_counts = Counter()
    daily_errors = Counter()
    
    for f in features:
        day = f['day_of_week']
        daily_counts[day] += 1
        if f['exit_code'] != 0:
            daily_errors[day] += 1
    
    print("\n  Distribuição por dia da semana:")
    for day in range(7):
        count = daily_counts[day]
        errors = daily_errors[day]
        error_rate = errors / count * 100 if count > 0 else 0
        bar = '█' * (count // 100)
        print(f"    {day_names[day]:<8} : {count:>6} comandos ({error_rate:.1f}% erros) {bar}")


def analyze_monthly_patterns(features):
    """Analisa padrões por mês."""
    print("\n[3/6] Padrões por Mês:")
    print("-" * 70)
    
    month_names = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    monthly_counts = Counter()
    monthly_errors = Counter()
    
    for f in features:
        month = f['month']
        monthly_counts[month] += 1
        if f['exit_code'] != 0:
            monthly_errors[month] += 1
    
    print("\n  Distribuição por mês:")
    for month in range(1, 13):
        count = monthly_counts[month]
        errors = monthly_errors[month]
        error_rate = errors / count * 100 if count > 0 else 0
        bar = '█' * (count // 100)
        print(f"    {month_names[month-1]:<4} : {count:>6} comandos ({error_rate:.1f}% erros) {bar}")


def analyze_command_patterns(features):
    """Analisa comandos mais usados por período."""
    print("\n[4/6] Comandos Mais Usados por Período:")
    print("-" * 70)
    
    # Comandos mais usados no total
    command_counts = Counter(f['command'] for f in features)
    print("\n  Top 10 comandos mais usados (total):")
    for cmd, count in command_counts.most_common(10):
        print(f"    {cmd:<30} : {count:>6} vezes")
    
    # Comandos mais usados por hora (pico)
    print("\n  Comandos mais usados no horário de pico:")
    hourly_commands = defaultdict(Counter)
    for f in features:
        hourly_commands[f['hour']][f['command']] += 1
    
    # Encontrar hora de pico
    peak_hour = max(hourly_commands.keys(), key=lambda h: sum(hourly_commands[h].values()))
    print(f"    Hora de pico: {peak_hour:02d}:00")
    for cmd, count in hourly_commands[peak_hour].most_common(5):
        print(f"      {cmd:<30} : {count:>6} vezes")


def analyze_error_patterns(features):
    """Analisa padrões de erro."""
    print("\n[5/6] Padrões de Erro:")
    print("-" * 70)
    
    total = len(features)
    errors = sum(1 for f in features if f['exit_code'] != 0)
    error_rate = errors / total * 100 if total > 0 else 0
    
    print(f"\n  Taxa de erro geral: {errors}/{total} ({error_rate:.2f}%)")
    
    # Comandos com maior taxa de erro
    command_errors = defaultdict(lambda: {'total': 0, 'errors': 0})
    for f in features:
        cmd = f['command']
        command_errors[cmd]['total'] += 1
        if f['exit_code'] != 0:
            command_errors[cmd]['errors'] += 1
    
    print("\n  Top 10 comandos com maior taxa de erro:")
    error_rates = []
    for cmd, data in command_errors.items():
        if data['total'] >= 10:  # Apenas comandos com pelo menos 10 execuções
            rate = data['errors'] / data['total'] * 100
            error_rates.append((cmd, rate, data['errors'], data['total']))
    
    error_rates.sort(key=lambda x: x[1], reverse=True)
    for cmd, rate, errors, total in error_rates[:10]:
        print(f"    {cmd:<30} : {rate:>5.1f}% ({errors}/{total})")


def analyze_trends(features):
    """Analisa tendências temporais."""
    print("\n[6/6] Tendências Temporais:")
    print("-" * 70)
    
    # Agrupar por mês
    monthly_data = defaultdict(lambda: {'count': 0, 'errors': 0, 'duration': []})
    
    for f in features:
        key = f"{f['year']}-{f['month']:02d}"
        monthly_data[key]['count'] += 1
        if f['exit_code'] != 0:
            monthly_data[key]['errors'] += 1
        if f['duration_ms'] > 0:
            monthly_data[key]['duration'].append(f['duration_ms'])
    
    print("\n  Evolução mensal (últimos 6 meses):")
    sorted_months = sorted(monthly_data.keys())[-6:]
    for month in sorted_months:
        data = monthly_data[month]
        count = data['count']
        errors = data['errors']
        error_rate = errors / count * 100 if count > 0 else 0
        avg_duration = np.mean(data['duration']) if data['duration'] else 0
        print(f"    {month} : {count:>6} comandos, {error_rate:>5.1f}% erros, {avg_duration:>8.0f}ms avg")


def run_experiment():
    print("\n[INFO] Experimento E4: Análise Temporal do Uso do Doxoade")
    print("=" * 70)
    
    # 1. Carregar dados
    print("\n[1/6] Carregando command_history...")
    rows = load_command_history()
    print(f"  → {len(rows)} registros carregados")
    
    # 2. Extrair features temporais
    print("\n[2/6] Extraindo features temporais...")
    features = extract_temporal_features(rows)
    print(f"  → {len(features)} registros com timestamp válido")
    
    # 3. Análises
    analyze_hourly_patterns(features)
    analyze_weekly_patterns(features)
    analyze_monthly_patterns(features)
    analyze_command_patterns(features)
    analyze_error_patterns(features)
    analyze_trends(features)
    
    print(f"\n[OK] Experimento E4 concluído.\n")


if __name__ == "__main__":
    run_experiment()