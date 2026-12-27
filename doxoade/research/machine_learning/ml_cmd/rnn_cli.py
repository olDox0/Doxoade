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


@rnn_cli.command("train")
@click.option("--epochs", "-e", default=5, help="Número de epochs")
@click.option("--batch-size", "-b", default=8, help="Tamanho do batch")
@click.option("--hidden-size", "-h", default=32, help="Dimensão do hidden state")
@click.option("--learning-rate", "-lr", default=0.01, help="Taxa de aprendizado")
@click.option("--output", "-o", default=".doxoade/models/gru_command_predictor.npz",
              help="Caminho de saída do modelo")
@click.option("--max-ram", default=500.0, help="Limite de RAM em MB")
@click.option("--log-level", default="epoch", type=click.Choice(['batch', 'epoch', 'silent']),
              help="Nível de logging (batch=detalhado, epoch=resumo, silent=só final)")
def train(epochs: int, batch_size: int, hidden_size: int, learning_rate: float,
          output: str, max_ram: float, log_level: str):
    """Treina o modelo GRU no command_history com telemetria detalhada."""
    from datetime import datetime
    import json
    
    click.echo(f"\n[INFO] Treinando CommandPredictor (GRU)")
    click.echo("=" * 70)
    click.echo(f"  epochs: {epochs}")
    click.echo(f"  batch_size: {batch_size}")
    click.echo(f"  hidden_size: {hidden_size}")
    click.echo(f"  learning_rate: {learning_rate}")
    click.echo(f"  output: {output}")
    click.echo(f"  max_ram: {max_ram}MB")
    click.echo(f"  log_level: {log_level}")

    try:
        # Prepara log file
        log_dir = Path(".doxoade/logs/ml")
        log_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_dir / f"gru_train_{timestamp}.jsonl"
        
        # Inicializa gerador
        click.echo(f"\n{Fore.CYAN}[1/4] Inicializando gerador de sequências...{Style.RESET_ALL}")
        gen = CommandSequenceGenerator(seq_len=3, batch_size=batch_size, min_freq=2)
        vocab = gen.build_vocab()
        stats = gen.get_stats()

        click.echo(f"  vocab_size: {stats['vocab_size']}")
        click.echo(f"  total_commands: {stats['total_commands']}")

        if stats['vocab_size'] < 10:
            click.echo(f"{Fore.RED}[ER] Vocabulário muito pequeno ({stats['vocab_size']}). "
                       f"Reduza min_freq ou verifique command_history.{Style.RESET_ALL}")
            sys.exit(1)

        # Inicializa modelo
        click.echo(f"\n{Fore.CYAN}[2/4] Inicializando modelo...{Style.RESET_ALL}")
        predictor = CommandPredictor(
            vocab_size=stats['vocab_size'],
            hidden_size=hidden_size,
            seq_len=3,
            learning_rate=learning_rate,
            max_ram_mb=max_ram,
        )

        # Treino com telemetria
        click.echo(f"\n{Fore.CYAN}[3/4] Treinando...{Style.RESET_ALL}")
        t0 = time.perf_counter()
        
        all_metrics = []
        
        for epoch in range(epochs):
            epoch_losses = []
            epoch_grad_norms = []
            batch_count = 0

            for X_batch, y_batch in gen.stream_batches():
                target_ids = y_batch[:, -1]

                metrics = predictor.train_batch(X_batch, target_ids)
                
                epoch_losses.append(metrics['loss'])
                epoch_grad_norms.append(metrics['grad_norm'])
                batch_count += 1

                # CORREÇÃO: medir RAM em CADA batch (não só no log)
                ram_mb = get_ram_mb()

                # Log por batch (se log_level='batch')
                if log_level == 'batch' and batch_count % 100 == 0:
                    click.echo(
                        f"  [Epoch {epoch+1}/{epochs}, Batch {batch_count}] "
                        f"loss={metrics['loss']:.4f} | "
                        f"grad_norm={metrics['grad_norm']:.4f} | "
                        f"lr={metrics['learning_rate']:.2e} | "
                        f"RAM={ram_mb:.1f}MB"
                    )

                # Salva métrica no log file
                log_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'epoch': epoch + 1,
                    'batch': batch_count,
                    'loss': metrics['loss'],
                    'grad_norm': metrics['grad_norm'],
                    'learning_rate': metrics['learning_rate'],
                    'ram_mb': ram_mb,
                }
                with open(log_file, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(log_entry) + '\n')

                # Monitor de RAM (agora ram_mb sempre existe)
                if ram_mb > max_ram:
                    click.echo(f"{Fore.RED}[ER] RAM excedeu limite ({ram_mb:.1f}MB > {max_ram}MB). "
                               f"Abortando.{Style.RESET_ALL}")
                    sys.exit(1)

            # Log por epoch
            avg_loss = np.mean(epoch_losses) if epoch_losses else float('inf')
            avg_grad_norm = np.mean(epoch_grad_norms) if epoch_grad_norms else 0.0
            elapsed = time.perf_counter() - t0
            
            if log_level in ['batch', 'epoch']:
                click.echo(
                    f"  [Epoch {epoch+1}/{epochs}] "
                    f"loss={avg_loss:.4f} | "
                    f"grad_norm={avg_grad_norm:.4f} | "
                    f"lr={learning_rate:.2e} | "
                    f"batches={batch_count} | "
                    f"tempo={elapsed:.1f}s"
                )

            all_metrics.append({
                'epoch': epoch + 1,
                'loss': float(avg_loss),
                'grad_norm': float(avg_grad_norm),
                'learning_rate': float(learning_rate),
                'batches': batch_count,
                'elapsed_s': float(elapsed),
            })

        # Salvamento
        click.echo(f"\n{Fore.CYAN}[4/4] Salvando modelo...{Style.RESET_ALL}")
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        predictor.save(str(output_path))

        elapsed_total = time.perf_counter() - t0
        click.echo(f"\n{Fore.GREEN}[OK] Treino concluído em {elapsed_total:.1f}s{Style.RESET_ALL}")
        click.echo(f"  Modelo salvo em: {output_path}")
        click.echo(f"  Log de treino: {log_file}")
        click.echo(f"  RAM final: {get_ram_mb():.1f}MB")
        
        # Resumo final
        click.echo(f"\n{Fore.CYAN}[RESUMO]{Style.RESET_ALL}")
        click.echo(f"  Loss inicial: {all_metrics[0]['loss']:.4f}")
        click.echo(f"  Loss final: {all_metrics[-1]['loss']:.4f}")
        click.echo(f"  Redução: {(1 - all_metrics[-1]['loss']/all_metrics[0]['loss'])*100:.1f}%")
        click.echo(f"  Grad norm médio: {np.mean([m['grad_norm'] for m in all_metrics]):.4f}")

    except Exception as e:
        click.echo(f"\n{Fore.RED}[ER] Falha no treino: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)


@rnn_cli.command("infer")
@click.option("--context", "-c", required=True, help="Contexto (3 comandos separados por vírgula)")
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
        # Carrega modelo
        click.echo(f"\n{Fore.CYAN}[1/3] Carregando modelo...{Style.RESET_ALL}")
        if not Path(model).exists():
            click.echo(f"{Fore.RED}[ER] Modelo não encontrado: {model}{Style.RESET_ALL}")
            click.echo(f"{Fore.YELLOW}[INFO] Execute 'doxoade ml-rnn train' primeiro.{Style.RESET_ALL}")
            sys.exit(1)

        # Carrega vocabulário (precisa do gerador)
        gen = CommandSequenceGenerator(seq_len=3, batch_size=1)
        vocab = gen.build_vocab()
        reverse_vocab = gen.reverse_vocab

        # Carrega modelo
        predictor = CommandPredictor(vocab_size=len(vocab), hidden_size=32, seq_len=3)
        predictor.load(model)

        # Parseia contexto
        click.echo(f"\n{Fore.CYAN}[2/3] Processando contexto...{Style.RESET_ALL}")
        context_cmds = [c.strip().lower() for c in context.split(',')]
        if len(context_cmds) != 3:
            click.echo(f"{Fore.RED}[ER] Contexto deve ter exatamente 3 comandos (separados por vírgula){Style.RESET_ALL}")
            sys.exit(1)

        context_ids = []
        for cmd in context_cmds:
            if cmd not in vocab:
                click.echo(f"{Fore.YELLOW}[WARN] Comando '{cmd}' não está no vocabulário. "
                           f"Usando ID 0 (UNK).{Style.RESET_ALL}")
                context_ids.append(0)
            else:
                context_ids.append(vocab[cmd])

        context_ids_arr = np.array([context_ids], dtype=np.float32)
        click.echo(f"  Contexto: {context_cmds}")
        click.echo(f"  IDs: {context_ids}")

        # Predição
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
        params = predictor.get_params()
    else:
        click.echo(f"\n{Fore.CYAN}Carregando modelo de {model}...{Style.RESET_ALL}")
        gen = CommandSequenceGenerator(seq_len=3, batch_size=1)
        vocab = gen.build_vocab()
        predictor = CommandPredictor(vocab_size=len(vocab), hidden_size=32, seq_len=3)
        predictor.load(model)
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
