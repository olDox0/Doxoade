# Handoff: Fase 6 - GRU Leve para Amaranth (CommandPredictor)
**Data**: 2026-12-27
**Status**: ✅ Concluído e Validado (6A–6E)
**Ambiente Alvo**: Amaranth (Win10, 2GB RAM útil, Celeron dual-core)

## 🎯 Resumo Executivo
Implementada do zero em NumPy puro (`float32`) a arquitetura **GRU + Embedding + Softmax** (`CommandPredictor`) com gerador lazy em SQLite (`CommandSequenceGenerator`) e CLI dedicada (`rnn_cli.py`) para previsão do próximo comando a partir do `command_history`.

## 🏗️ Componentes Entregues
1. **`ml_core/from_scratch/gated_recurrent_unit.py`** (`GRUCell`, `GRU`) — 6/6 auto-testes
2. **`ml_core/from_scratch/amaranth_gru.py`** (`AmaranthGRU`) — 7/7 auto-testes
3. **`ml_core/data/sequence_generator.py`** (`CommandSequenceGenerator` com `LIMIT/OFFSET` lazy) — 6/6 auto-testes
4. **`ml_core/from_scratch/command_predictor.py`** (`CommandPredictor` + `.npz` com `vocab_json` embutido) — 7/7 auto-testes
5. **`ml_cmd/rnn_cli.py`** (`train` com holdout 80/20 + early stopping, `infer`, `self-test`, `inspect`)

## 📊 Métricas Validadas (39.139 comandos, vocab=229, hidden=32, 21.125 params)
| Métrica | Meta | Resultado |
|---------|------|-----------|
| RAM (treino / inferência) | < 500 MB | **35,5 MB / 34,4 MB** |
| Tempo (5 epochs + holdout) | < 30 min | **926,1s (15,4 min)** |
| Holdout Top-1 / Top-3 | Top-3 > 30% | **60,35% / 67,08%** |
| Val Loss (epoch 1 → 5) | Queda estável | **3,1930 → 2,3471** |
| Tamanho do modelo (`.npz`) | < 10 MB | **0,11 MB** |
| Latência de inferência | < 100 ms | **4,80 ms** |

## 📌 Observações e Próximos Passos
- Em 5 epochs, o `val_loss` ainda estava em queda (sem platô); treinos com mais epochs ou scheduler de LR podem aproximar/superar o baseline Markov-3 (`~73,8%` citado no `ADR001.md`).
- Modelo atual pronto em `.doxoade/models/gru_command_predictor.npz` para eventual integração no autocomplete do Zeus.

