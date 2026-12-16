# doxoade/research/machine_learning/ml_experiments/exp_markov_commands.py
"""
Experimento E2a: Predição de Próximos Comandos via Markov Chains.
Objetivo: Dado histórico recente de comandos, prever os próximos mais prováveis.
Dados: command_history (38K+ registros).
Algoritmo: Markov chains de ordem 1, 2, 3 + condicionamento por hora/dia.
Métrica: Top-K accuracy (K=1,3,5) vs baseline marginal.
"""
import sys
import sqlite3
import random
import time
from pathlib import Path
from datetime import datetime
from collections import Counter, defaultdict
from typing import List, Tuple, Dict, Optional

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from doxoade.tools.core_locator import GLOBAL_DB_FILE


# ==========================================
# 1. CARREGAMENTO E PRÉ-PROCESSAMENTO
# ==========================================
def load_command_sequence() -> List[Dict]:
    """Carrega command_history ordenado por timestamp."""
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    
    rows = conn.execute("""
        SELECT command_name, timestamp
        FROM command_history
        WHERE timestamp IS NOT NULL
        ORDER BY timestamp ASC
    """).fetchall()
    conn.close()
    
    sequence = []
    for row in rows:
        try:
            dt = datetime.fromisoformat(row['timestamp'])
            sequence.append({
                'command': row['command_name'],
                'timestamp': row['timestamp'],
                'hour': dt.hour,
                'day_of_week': dt.weekday(),  # 0=seg, 6=dom
            })
        except Exception:
            continue
    
    return sequence


def hour_bucket(hour: int) -> str:
    """Mapeia hora para bucket temporal."""
    if 6 <= hour < 12: return 'manha'
    if 12 <= hour < 18: return 'tarde'
    if 18 <= hour < 24: return 'noite'
    return 'madrugada'


def day_type(dow: int) -> str:
    """Classifica dia em útil/fim_de_semana."""
    return 'fim_de_semana' if dow >= 5 else 'util'


def enrich_context(seq: List[Dict]) -> List[Dict]:
    """Adiciona contexto temporal a cada comando."""
    for item in seq:
        item['hour_bucket'] = hour_bucket(item['hour'])
        item['day_type'] = day_type(item['day_of_week'])
    return seq


# ==========================================
# 2. MODELO DE MARKOV
# ==========================================
class MarkovChain:
    """Markov chain com contexto condicional."""
    
    def __init__(self, order: int, use_time_context: bool = False):
        self.order = order
        self.use_time_context = use_time_context
        # transitions[(context_tuple)] -> Counter(next_command)
        self.transitions: Dict[tuple, Counter] = defaultdict(Counter)
        self.marginal: Counter = Counter()  # baseline
        self.total = 0
    
    def _make_context_key(self, history: List[Dict], idx: int) -> Optional[tuple]:
        """Constrói chave de contexto para o índice atual."""
        if idx < self.order:
            return None
        
        prev_commands = tuple(history[i]['command'] for i in range(idx - self.order, idx))
        
        if self.use_time_context:
            current = history[idx]
            time_ctx = (current['hour_bucket'], current['day_type'])
            return prev_commands + time_ctx
        
        return prev_commands
    
    def fit(self, sequence: List[Dict]) -> None:
        """Treina o modelo na sequência."""
        self.transitions.clear()
        self.marginal.clear()
        self.total = 0
        
        for i in range(len(sequence)):
            cmd = sequence[i]['command']
            self.marginal[cmd] += 1
            self.total += 1
            
            ctx = self._make_context_key(sequence, i)
            if ctx is not None:
                self.transitions[ctx][cmd] += 1
    
    def predict_top_k(self, history: List[Dict], idx: int, k: int = 5) -> List[Tuple[str, float]]:
        """Retorna top-K próximos comandos mais prováveis."""
        ctx = self._make_context_key(history, idx)
        
        if ctx is not None and ctx in self.transitions:
            counter = self.transitions[ctx]
            total_ctx = sum(counter.values())
            if total_ctx > 0:
                top = counter.most_common(k)
                return [(cmd, count / total_ctx) for cmd, count in top]
        
        # Fallback: distribuição marginal
        if self.total > 0:
            top = self.marginal.most_common(k)
            return [(cmd, count / self.total) for cmd, count in top]
        
        return []


# ==========================================
# 3. AVALIAÇÃO
# ==========================================
def evaluate_model(
    model: MarkovChain,
    test_seq: List[Dict],
    full_seq: List[Dict],
    k_values: List[int] = [1, 3, 5]
) -> Dict[str, float]:
    """Avalia modelo no conjunto de teste."""
    hits = {k: 0 for k in k_values}
    total = 0
    
    # test_seq é uma fatia de full_seq; precisamos do offset
    # O índice em full_seq começa em (len(full_seq) - len(test_seq))
    offset = len(full_seq) - len(test_seq)
    
    for i, item in enumerate(test_seq):
        idx_in_full = offset + i
        if idx_in_full < model.order:
            continue
        
        actual = item['command']
        predictions = model.predict_top_k(full_seq, idx_in_full, k=max(k_values))
        predicted_cmds = [cmd for cmd, _ in predictions]
        
        for k in k_values:
            if actual in predicted_cmds[:k]:
                hits[k] += 1
        total += 1
    
    results = {}
    for k in k_values:
        results[f'top_{k}_accuracy'] = hits[k] / total if total > 0 else 0.0
    results['total_evaluated'] = total
    return results


def baseline_marginal(test_seq: List[Dict], train_seq: List[Dict], k_values: List[int]) -> Dict[str, float]:
    """Baseline: sempre prediz os K comandos mais frequentes do treino."""
    marginal = Counter(item['command'] for item in train_seq)
    top_commands = [cmd for cmd, _ in marginal.most_common(max(k_values))]
    
    hits = {k: 0 for k in k_values}
    total = len(test_seq)
    
    for item in test_seq:
        actual = item['command']
        for k in k_values:
            if actual in top_commands[:k]:
                hits[k] += 1
    
    return {f'top_{k}_accuracy': hits[k] / total if total > 0 else 0.0 for k in k_values}


# ==========================================
# 4. ANÁLISE DE PADRÕES
# ==========================================
def analyze_patterns(sequence: List[Dict]) -> None:
    """Analisa padrões interessantes na sequência."""
    print("\n[ANÁLISE] Padrões de uso:")
    print("-" * 70)
    
    # Comandos mais frequentes
    cmd_counts = Counter(item['command'] for item in sequence)
    print(f"\n  Top 10 comandos mais usados ({len(cmd_counts)} únicos):")
    for cmd, count in cmd_counts.most_common(10):
        pct = count / len(sequence) * 100
        print(f"    {cmd:<30} {count:>6} ({pct:>5.1f}%)")
    
    # Padrões de bigramas mais comuns
    bigrams = Counter()
    for i in range(1, len(sequence)):
        prev = sequence[i-1]['command']
        curr = sequence[i]['command']
        bigrams[(prev, curr)] += 1
    
    print(f"\n  Top 10 transições mais comuns ({len(bigrams)} bigramas únicos):")
    for (a, b), count in bigrams.most_common(10):
        print(f"    {a:<20} → {b:<20}  ({count:>5}x)")
    
    # Distribuição por hora
    hour_counts = Counter(hour_bucket(item['hour']) for item in sequence)
    print(f"\n  Distribuição por período do dia:")
    for bucket in ['manha', 'tarde', 'noite', 'madrugada']:
        count = hour_counts.get(bucket, 0)
        pct = count / len(sequence) * 100
        bar = '█' * int(pct / 2)
        print(f"    {bucket:<12} {count:>6} ({pct:>5.1f}%) {bar}")
    
    # Distribuição por dia da semana
    day_names = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']
    dow_counts = Counter(item['day_of_week'] for item in sequence)
    print(f"\n  Distribuição por dia da semana:")
    for i, name in enumerate(day_names):
        count = dow_counts.get(i, 0)
        pct = count / len(sequence) * 100
        bar = '█' * int(pct / 2)
        print(f"    {name:<6} {count:>6} ({pct:>5.1f}%) {bar}")


# ==========================================
# 5. EXPERIMENTO PRINCIPAL
# ==========================================
def run_experiment():
    print("\n[INFO] Experimento E2a: Markov Chains para Predição de Comandos")
    print("=" * 70)
    
    # 1. Carregar dados
    print("\n[1/6] Carregando command_history...")
    t0 = time.perf_counter()
    sequence = load_command_sequence()
    sequence = enrich_context(sequence)
    print(f"  → {len(sequence)} comandos carregados em {(time.perf_counter() - t0)*1000:.1f}ms")
    
    # 2. Análise exploratória
    print("\n[2/6] Análise exploratória...")
    analyze_patterns(sequence)
    
    # 3. Split temporal 80/20
    print("\n[3/6] Dividindo treino/teste (80/20 temporal)...")
    split_idx = int(len(sequence) * 0.8)
    train_seq = sequence[:split_idx]
    test_seq = sequence[split_idx:]
    print(f"  → Treino: {len(train_seq)} comandos")
    print(f"  → Teste:  {len(test_seq)} comandos")
    
    # 4. Treinar modelos
    print("\n[4/6] Treinando modelos de Markov...")
    models = {
        'Markov-1': MarkovChain(order=1, use_time_context=False),
        'Markov-2': MarkovChain(order=2, use_time_context=False),
        'Markov-3': MarkovChain(order=3, use_time_context=False),
        'Markov-1+Time': MarkovChain(order=1, use_time_context=True),
        'Markov-2+Time': MarkovChain(order=2, use_time_context=True),
    }
    
    for name, model in models.items():
        t0 = time.perf_counter()
        model.fit(train_seq)
        elapsed = (time.perf_counter() - t0) * 1000
        n_states = len(model.transitions)
        print(f"  → {name:<20} {elapsed:>8.1f}ms | {n_states:>6} estados")
    
    # 5. Avaliar
    print("\n[5/6] Avaliando no conjunto de teste...")
    k_values = [1, 3, 5]
    
    # Baseline
    baseline = baseline_marginal(test_seq, train_seq, k_values)
    
    # Modelos
    results = {}
    for name, model in models.items():
        t0 = time.perf_counter()
        res = evaluate_model(model, test_seq, sequence, k_values)
        elapsed = (time.perf_counter() - t0) * 1000
        res['inference_time_ms'] = elapsed
        results[name] = res
    
    # 6. Resultados
    print("\n[6/6] Resultados:")
    print("-" * 90)
    header = f"{'Modelo':<20} {'Top-1':>8} {'Top-3':>8} {'Top-5':>8} {'Inferência':>12}"
    print(header)
    print("-" * 90)
    
    # Baseline primeiro
    print(f"{'Baseline (marginal)':<20} ", end='')
    for k in k_values:
        print(f"{baseline[f'top_{k}_accuracy']*100:>7.2f}%", end=' ')
    print(f"{'< 1ms':>12}")
    print("-" * 90)
    
    # Modelos
    for name, res in results.items():
        print(f"{name:<20} ", end='')
        for k in k_values:
            print(f"{res[f'top_{k}_accuracy']*100:>7.2f}%", end=' ')
        print(f"{res['inference_time_ms']:>10.2f}ms")
    
    # Exemplos de predição
    print("\n[EXEMPLOS] Predições em contexto real:")
    print("-" * 70)
    
    model_best = models['Markov-2']  # Usar ordem 2 como exemplo
    sample_indices = random.sample(range(model_best.order + 1, len(sequence)), min(5, len(sequence) - model_best.order - 1))
    
    for idx in sorted(sample_indices)[:5]:
        # Contexto
        context = [sequence[i]['command'] for i in range(max(0, idx-3), idx)]
        actual = sequence[idx]['command']
        predictions = model_best.predict_top_k(sequence, idx, k=5)
        
        print(f"\n  Contexto: {' → '.join(context)}")
        print(f"  Real:     {actual}")
        print(f"  Top-5 predições:")
        for i, (cmd, prob) in enumerate(predictions, 1):
            marker = "✓" if cmd == actual else " "
            print(f"    {marker} {i}. {cmd:<25} ({prob*100:>5.1f}%)")
    
    # Resumo
    print("\n" + "=" * 70)
    best_model = max(results.items(), key=lambda x: x[1]['top_3_accuracy'])
    print(f"\n[RESULTADO] Melhor modelo: {best_model[0]}")
    print(f"  Top-1: {best_model[1]['top_1_accuracy']*100:.2f}%")
    print(f"  Top-3: {best_model[1]['top_3_accuracy']*100:.2f}%")
    print(f"  Top-5: {best_model[1]['top_5_accuracy']*100:.2f}%")
    
    baseline_top3 = baseline['top_3_accuracy'] * 100
    best_top3 = best_model[1]['top_3_accuracy'] * 100
    lift = (best_top3 / baseline_top3 - 1) * 100 if baseline_top3 > 0 else 0
    print(f"\n  Lift vs baseline (Top-3): {lift:+.1f}%")
    
    print(f"\n[OK] Experimento E2a concluído.\n")


if __name__ == "__main__":
    random.seed(42)
    run_experiment()