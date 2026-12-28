# doxoade/research/machine_learning/ml_cmd/rnn_cli.py
"""
CLI para treino e inferência do CommandPredictor (GRU).

Comandos:
  - train: Treina o modelo no command_history
  - infer: Prediz próximo comando dado um contexto
  - self-test: Executa auto-testes do modelo
  - inspect: Mostra arquitetura e parâmetros

Autor: Dionísio (Lab ML)
Data: 2026-12-27
"""
import sys
import time
import click
import numpy as np
from pathlib import Path

_project_root = Path(__file__).resolve().parents[1]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from ml_core.from_scratch.command_predictor import CommandPredictor, get_ram_mb
from ml_core.data.sequence_generator import CommandSequenceGenerator
from doxoade.tools.doxcolors import Fore, Style


@click.group()
def rnn_cli():
    """CLI para GRU de previsão de comandos."""
    pass

def _evaluate_holdout(
    predictor: CommandPredictor,
    gen: CommandSequenceGenerator,
    start_row: int,
    limit_rows: int,
) -> dict:
    """Avalia loss, Top-1 e Top-3 no split temporal holdout sem acumular na RAM."""
    if limit_rows <= gen.seq_len:
        return {"val_loss": float("inf"), "top1": 0.0, "top3": 0.0, "samples": 0}

    losses = []
    top1_hits = 0
    top3_hits = 0
    total_samples = 0

    for X_batch, y_batch in gen.stream_batches(start_row=start_row, limit_rows=limit_rows):
        target_ids = y_batch[:, -1].astype(int)
        logits, _ = predictor.forward(X_batch)

        shifted = logits - np.max(logits, axis=1, keepdims=True)
        exp_l = np.exp(np.clip(shifted, -500, 500))
        probs = exp_l / np.sum(exp_l, axis=1, keepdims=True)
        batch_loss = -np.mean(np.log(probs[np.arange(len(target_ids)), target_ids] + 1e-10))
        losses.append(float(batch_loss))

        k = min(3, logits.shape[1])
        top3_idx = np.argsort(logits, axis=1)[:, -k:]
        top1_idx = top3_idx[:, -1]
        top1_hits += int(np.sum(top1_idx == target_ids))
        top3_hits += int(np.sum(np.any(top3_idx == target_ids[:, None], axis=1)))
        total_samples += len(target_ids)

    if total_samples == 0:
        return {"val_loss": float("inf"), "top1": 0.0, "top3": 0.0, "samples": 0}

    return {
        "val_loss": float(np.mean(losses)),
        "top1": top1_hits / total_samples,
        "top3": top3_hits / total_samples,
        "samples": total_samples,
    }


@rnn_cli.command("train")
@click.option("--epochs", "-e", default=5, help="Número de epochs")
@click.option("--batch-size", "-b", default=8, help="Tamanho do batch")
@click.option("--hidden-size", "-h", default=32, help="Dimensão do hidden state")
@click.option("--learning-rate", "-lr", default=0.01, help="Taxa de aprendizado")
@click.option("--output", "-o", default=".doxoade/models/gru_command_predictor.npz",
              help="Caminho de saída do modelo")
@click.option("--max-ram", default=500.0, help="Limite de RAM em MB")
@click.option("--val-ratio", default=0.2, type=float,
              help="Fração temporal final para holdout (0 desativa)")
@click.option("--patience", default=3, type=int,
              help="Early stopping em epochs sem melhora no holdout (0 desativa)")
@click.option("--log-level", default="epoch", type=click.Choice(['batch', 'epoch', 'silent']),
              help="Nível de logging (batch=detalhado, epoch=resumo, silent=só final)")
def train(epochs: int, batch_size: int, hidden_size: int, learning_rate: float,
          output: str, max_ram: float, val_ratio: float, patience: int, log_level: str):
    """Treina o modelo GRU no command_history com holdout e telemetria detalhada."""
    from datetime import datetime
    import json

    click.echo(f"\n[INFO] Treinando CommandPredictor (GRU)")
    click.echo("=" * 70)
    click.echo(f"  epochs: {epochs}")
    click.echo(f"  batch_size: {batch_size}")
    click.echo(f"  hidden_size: {hidden_size}")
    click.echo(f"  learning_rate: {learning_rate}")
    click.echo(f"  val_ratio: {val_ratio} | patience: {patience}")
    click.echo(f"  output: {output}")
    click.echo(f"  max_ram: {max_ram}MB")

    try:
        log_dir = Path(".doxoade/logs/ml")
        log_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_dir / f"gru_train_{timestamp}.jsonl"

        click.echo(f"\n{Fore.CYAN}[1/4] Inicializando gerador de sequências...{Style.RESET_ALL}")
        gen = CommandSequenceGenerator(seq_len=3, batch_size=batch_size, min_freq=2)
        vocab = gen.build_vocab()
        stats = gen.get_stats()

        total_cmds = stats['total_commands']
        use_holdout = 0.0 < val_ratio < 1.0
        train_rows = int(total_cmds * (1.0 - val_ratio)) if use_holdout else total_cmds
        val_rows = total_cmds - train_rows

        click.echo(f"  vocab_size: {stats['vocab_size']}")
        click.echo(f"  total_commands: {total_cmds} (treino={train_rows}, holdout={val_rows})")

        if stats['vocab_size'] < 10:
            click.echo(f"{Fore.RED}[ER] Vocabulário muito pequeno ({stats['vocab_size']}).{Style.RESET_ALL}")
            sys.exit(1)

        click.echo(f"\n{Fore.CYAN}[2/4] Inicializando modelo...{Style.RESET_ALL}")
        predictor = CommandPredictor(
            vocab_size=stats['vocab_size'],
            hidden_size=hidden_size,
            seq_len=3,
            learning_rate=learning_rate,
            max_ram_mb=max_ram,
        )

        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        click.echo(f"\n{Fore.CYAN}[3/4] Treinando...{Style.RESET_ALL}")
        t0 = time.perf_counter()
        all_metrics = []
        best_val_loss = float("inf")
        best_holdout = None
        no_improve = 0
        saved_best = False

        for epoch in range(epochs):
            epoch_t0 = time.perf_counter()
            epoch_losses = []
            epoch_grad_norms = []
            batch_count = 0

            with open(log_file, 'a', encoding='utf-8') as log_f:
                for X_batch, y_batch in gen.stream_batches(start_row=0, limit_rows=train_rows):
                    target_ids = y_batch[:, -1]
                    metrics = predictor.train_batch(X_batch, target_ids)

                    epoch_losses.append(metrics['loss'])
                    epoch_grad_norms.append(metrics['grad_norm'])
                    batch_count += 1
                    ram_mb = get_ram_mb()

                    if log_level == 'batch' and batch_count % 100 == 0:
                        click.echo(
                            f"  [Epoch {epoch+1}/{epochs}, Batch {batch_count}] "
                            f"loss={metrics['loss']:.4f} | "
                            f"grad_norm={metrics['grad_norm']:.4f} | "
                            f"lr={metrics['learning_rate']:.2e} | "
                            f"RAM={ram_mb:.1f}MB"
                        )

                    log_entry = {
                        'timestamp': datetime.now().isoformat(),
                        'epoch': epoch + 1,
                        'batch': batch_count,
                        'loss': metrics['loss'],
                        'grad_norm': metrics['grad_norm'],
                        'learning_rate': metrics['learning_rate'],
                        'ram_mb': ram_mb,
                    }
                    log_f.write(json.dumps(log_entry) + '\n')

                    if ram_mb > max_ram:
                        click.echo(f"{Fore.RED}[ER] RAM excedeu limite ({ram_mb:.1f}MB > {max_ram}MB).{Style.RESET_ALL}")
                        sys.exit(1)

            avg_loss = float(np.mean(epoch_losses)) if epoch_losses else float('inf')
            avg_grad_norm = float(np.mean(epoch_grad_norms)) if epoch_grad_norms else 0.0
            epoch_elapsed = time.perf_counter() - epoch_t0

            holdout = None
            if use_holdout and val_rows > gen.seq_len:
                holdout = _evaluate_holdout(predictor, gen, start_row=train_rows, limit_rows=val_rows)
                if holdout["val_loss"] < best_val_loss - 1e-4:
                    best_val_loss = holdout["val_loss"]
                    best_holdout = holdout
                    no_improve = 0
                    predictor.save(str(output_path), vocab=vocab)
                    saved_best = True
                else:
                    no_improve += 1

            if log_level in ['batch', 'epoch']:
                val_str = ""
                if holdout and holdout["samples"] > 0:
                    val_str = (
                        f" | val_loss={holdout['val_loss']:.4f}"
                        f" | top1={holdout['top1']*100:.1f}%"
                        f" | top3={holdout['top3']*100:.1f}%"
                    )
                click.echo(
                    f"  [Epoch {epoch+1}/{epochs}] "
                    f"loss={avg_loss:.4f} | "
                    f"grad_norm={avg_grad_norm:.4f}"
                    f"{val_str} | "
                    f"batches={batch_count} | "
                    f"tempo={epoch_elapsed:.1f}s"
                )

            all_metrics.append({
                'epoch': epoch + 1,
                'loss': avg_loss,
                'grad_norm': avg_grad_norm,
                'learning_rate': float(learning_rate),
                'batches': batch_count,
                'elapsed_s': float(epoch_elapsed),
                'holdout': holdout,
            })

            if use_holdout and patience > 0 and no_improve >= patience:
                click.echo(f"  {Fore.YELLOW}[EARLY STOPPING] Sem melhora por {patience} epoch(s).{Style.RESET_ALL}")
                break

        click.echo(f"\n{Fore.CYAN}[4/4] Finalizando modelo...{Style.RESET_ALL}")
        if not saved_best:
            predictor.save(str(output_path), vocab=vocab)

        elapsed_total = time.perf_counter() - t0
        click.echo(f"\n{Fore.GREEN}[OK] Treino concluído em {elapsed_total:.1f}s{Style.RESET_ALL}")
        click.echo(f"  Modelo salvo em: {output_path}")
        click.echo(f"  Log de treino: {log_file}")
        click.echo(f"  RAM final: {get_ram_mb():.1f}MB")

        click.echo(f"\n{Fore.CYAN}[RESUMO]{Style.RESET_ALL}")
        click.echo(f"  Loss inicial: {all_metrics[0]['loss']:.4f}")
        click.echo(f"  Loss final: {all_metrics[-1]['loss']:.4f}")
        click.echo(f"  Redução: {(1 - all_metrics[-1]['loss']/all_metrics[0]['loss'])*100:.1f}%")
        click.echo(f"  Grad norm médio: {np.mean([m['grad_norm'] for m in all_metrics]):.4f}")
        if best_holdout and best_holdout["samples"] > 0:
            click.echo(f"  Melhor Holdout ({best_holdout['samples']} amostras):")
            click.echo(f"    val_loss: {best_holdout['val_loss']:.4f}")
            click.echo(f"    Top-1: {best_holdout['top1']*100:.2f}%")
            click.echo(f"    Top-3: {best_holdout['top3']*100:.2f}% (meta Fase 6E > 30%)")

    except Exception as e:
        click.echo(f"\n{Fore.RED}[ER] Falha no treino: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)


@rnn_cli.command("infer")
@click.option("--context", "-c", required=True, help="Contexto (comandos separados por vírgula)")
@click.option("--model", "-m", default=".doxoade/models/gru_command_predictor.npz",
              help="Caminho do modelo")
@click.option("--top-k", "-k", default=3, help="Número de sugestões")
def infer(context: str, model: str, top_k: int):
    """Prediz próximo comando dado um contexto."""
    click.echo(f"\n[INFO] Inferência CommandPredictor (GRU)")
    click.echo("=" * 70)
    click.echo(f"  contexto: {context}")
    click.echo(f"  modelo: {model}")
    click.echo(f"  top_k: {top_k}")

    try:
        click.echo(f"\n{Fore.CYAN}[1/3] Carregando modelo...{Style.RESET_ALL}")
        if not Path(model).exists():
            click.echo(f"{Fore.RED}[ER] Modelo não encontrado: {model}{Style.RESET_ALL}")
            click.echo(f"{Fore.YELLOW}[INFO] Execute 'rnn_cli.py train' primeiro.{Style.RESET_ALL}")
            sys.exit(1)

        predictor = CommandPredictor.from_file(model)
        if predictor.vocab is not None and predictor.reverse_vocab is not None:
            vocab = predictor.vocab
            reverse_vocab = predictor.reverse_vocab
        else:
            gen = CommandSequenceGenerator(seq_len=predictor.seq_len, batch_size=1)
            vocab = gen.build_vocab()
            reverse_vocab = gen.reverse_vocab

        click.echo(f"\n{Fore.CYAN}[2/3] Processando contexto...{Style.RESET_ALL}")
        context_cmds = [c.strip().lower() for c in context.split(',')]
        if len(context_cmds) != predictor.seq_len:
            click.echo(f"{Fore.RED}[ER] Contexto deve ter exatamente {predictor.seq_len} comandos (separados por vírgula){Style.RESET_ALL}")
            sys.exit(1)

        context_ids = []
        for cmd in context_cmds:
            if cmd not in vocab:
                click.echo(f"{Fore.YELLOW}[WARN] Comando '{cmd}' não está no vocabulário. Usando ID 0.{Style.RESET_ALL}")
                context_ids.append(0)
            else:
                context_ids.append(vocab[cmd])

        context_ids_arr = np.array([context_ids], dtype=np.float32)
        click.echo(f"  Contexto: {context_cmds}")
        click.echo(f"  IDs: {context_ids}")

        click.echo(f"\n{Fore.CYAN}[3/3] Predizendo...{Style.RESET_ALL}")
        t0 = time.perf_counter()
        top_k_preds = predictor.predict(context_ids_arr, top_k=top_k)
        elapsed = (time.perf_counter() - t0) * 1000

        click.echo(f"\n{Fore.GREEN}[RESULTADO] Top-{top_k} sugestões:{Style.RESET_ALL}")
        for i, (cmd_id, prob) in enumerate(top_k_preds, 1):
            cmd_name = reverse_vocab.get(cmd_id, f"<UNK:{cmd_id}>")
            click.echo(f"  {i}. {cmd_name:<30} (prob={prob:.4f})")

        click.echo(f"\n{Fore.CYAN}[INFO] Tempo de inferência: {elapsed:.2f}ms{Style.RESET_ALL}")
        if elapsed > 100:
            click.echo(f"{Fore.YELLOW}[WARN] Inferência lenta ({elapsed:.2f}ms > 100ms){Style.RESET_ALL}")

    except Exception as e:
        click.echo(f"\n{Fore.RED}[ER] Falha na inferência: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)


@rnn_cli.command("self-test")
def self_test():
    """Executa auto-testes do CommandPredictor."""
    click.echo(f"\n[INFO] Executando auto-testes do CommandPredictor...")
    click.echo("=" * 70)

    from ml_core.from_scratch.command_predictor import test_command_predictor

    try:
        test_command_predictor()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)


@rnn_cli.command("inspect")
@click.option("--model", "-m", default=".doxoade/models/gru_command_predictor.npz",
              help="Caminho do modelo")
def inspect(model: str):
    """Mostra arquitetura e parâmetros do modelo."""
    click.echo(f"\n[INFO] Arquitetura do CommandPredictor (GRU)")
    click.echo("=" * 70)

    if not Path(model).exists():
        click.echo(f"{Fore.YELLOW}[INFO] Modelo não encontrado: {model}{Style.RESET_ALL}")
        click.echo(f"[INFO] Arquitetura padrão:")
        predictor = CommandPredictor(vocab_size=229, hidden_size=32, seq_len=3)
    else:
        click.echo(f"\n{Fore.CYAN}Carregando modelo de {model}...{Style.RESET_ALL}")
        predictor = CommandPredictor.from_file(model)

    params = predictor.get_params()
    click.echo(f"\n{Fore.CYAN}Arquitetura:{Style.RESET_ALL}")
    click.echo(f"  • Embedding: vocab_size ({params['vocab_size']}) → hidden_size ({params['hidden_size']})")
    click.echo(f"  • GRU: hidden_size ({params['hidden_size']}) → hidden_size ({params['hidden_size']})")
    click.echo(f"  • Output projection: hidden_size ({params['hidden_size']}) → vocab_size ({params['vocab_size']})")
    click.echo(f"  • Softmax: logits → probabilidades")

    click.echo(f"\n{Fore.CYAN}Parâmetros:{Style.RESET_ALL}")
    click.echo(f"  • vocab_size: {params['vocab_size']}")
    click.echo(f"  • hidden_size: {params['hidden_size']}")
    click.echo(f"  • seq_len: {params['seq_len']}")
    click.echo(f"  • learning_rate: {params['learning_rate']}")
    click.echo(f"  • total_params: {params['total_params']:,}")
    click.echo(f"  • dtype: {params['dtype']}")
    click.echo(f"  • vocab_embutido: {'sim' if predictor.vocab else 'não'}")

    click.echo(f"\n{Fore.CYAN}Complexidade:{Style.RESET_ALL}")
    click.echo(f"  • Forward: O(seq_len × hidden_size²)")
    click.echo(f"  • Backward (BPTT): O(seq_len × hidden_size²)")
    click.echo(f"  • Inferência: O(seq_len × hidden_size² + vocab_size)")

    click.echo(f"\n{Fore.CYAN}Casos de Uso no Doxoade:{Style.RESET_ALL}")
    click.echo(f"  • Zeus: Autocomplete inteligente de comandos")
    click.echo(f"  • Lázaro: Detecção de padrões de erro sequenciais")
    click.echo(f"  • Horus: Predição de próximos comandos do usuário")

    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")

if __name__ == "__main__":
    rnn_cli()
