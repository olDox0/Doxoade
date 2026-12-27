# Estratégias da Fase 6: ML Leve para Ambiente Amaranth

**Data**: 2026-12-27  
**Status**: 📋 Planejamento  
**Ambiente Alvo**: Amaranth (Win10, 2GB RAM útil, Celeron dual-core)  
**Restrição Crítica**: Zero frameworks pesados (PyTorch/TensorFlow), zero compilação Vulcan

---

## 🎯 Objetivo da Fase 6

Implementar Redes Neurais Recorrentes (RNN/GRU) para análise sequencial, respeitando rigidamente o limite de 2GB de RAM e CPU dual-core do Amaranth.

**Caso de Uso Principal**: Previsão do próximo comando do usuário baseado no `command_history` (38.000+ registros).

---

## 🧠 Estratégia Central: "Cirurgia de Código"

**Princípio**: Não instalar nada. Extrair apenas a matemática pura dos repositórios clonados, descartando dataloaders pesados, logs verbosos e wrappers de framework.

### Repositórios Base (em `ml_clones/`)

| Repositório | Foco | Componentes a Extrair |
|-------------|------|----------------------|
| **nanoGPT** | Transformers minimalistas | `model.py` (arquitetura pura), `train.py` (loop de treino) |
| **numpy-ml** | ML do zero em NumPy | `neural_nets/layers.py` (RNN/LSTM/GRU), `optimizers.py` |
| **micrograd** | Autodiff minimalista | `engine.py` (backpropagation puro) |
| **ML-From-Scratch** | Implementações didáticas | `supervised_learning.py` (redes recorrentes) |

---

## 📐 Subfases da Fase 6

### Subfase 6A: Auditoria e Extração Cirúrgica (Dias 1-2)

**Ação**: Analisar os repositórios em `ml_clones/` e isolar a matemática pura de RNN/GRU.

**Por que GRU?**
- Tem ~33% menos parâmetros que LSTM
- Elimina o "cell state", economizando RAM
- Performance similar para sequências curtas (comandos)

**Entregável**: `doxoade/ml_core/from_scratch/gated_recurrent_unit.py`
- Apenas classes `GRU` e matemática NumPy
- Zero dependências externas
- ~200-300 linhas de código

**Critério de Sucesso**:
- Arquivo importa sem erros
- Forward pass funciona em tensor de entrada (batch=1, seq_len=10, features=50)
- Consumo de RAM < 50MB durante forward

---

### Subfase 6B: Otimização para o Amaranth (Dias 3-4)

**Técnicas de Sobrevivência**:

1. **Quantização de Precisão**
   ```python
   # Forçar float32 (não float64)
   weights = np.array(weights, dtype=np.float32)
   # Economia: 50% de RAM vs float64
   ```

2. **Micro-batching**
   ```python
   # Nunca carregar dataset inteiro
   for batch in data_generator(batch_size=8):
       loss = gru.train_step(batch)
   ```

3. **Garbage Collection Explícito**
   ```python
   import gc
   for epoch in range(epochs):
       train_epoch()
       gc.collect()  # Liberar RAM entre epochs
   ```

4. **Lazy Loading de Dados**
   ```python
   # Ler command_history linha a linha do SQLite
   def command_stream():
       conn = sqlite3.connect(DB_FILE)
       cursor = conn.execute("SELECT command_name FROM command_history")
       for row in cursor:
           yield row[0]
       conn.close()
   ```

**Entregável**: Classe `AmaranthGRU` com métodos:
- `forward(x)` - forward pass
- `backward(grad)` - backward pass
- `train_micro_batch(batch)` - treino em lote

**Critério de Sucesso**:
- Treino de 1 epoch em 5000 comandos < 5 minutos
- Pico de RAM < 200MB
- Sem `MemoryError`

---

### Subfase 6C: Dataset Leve e Gerador de Sequências (Dias 5-6)

**Ação**: Criar gerador que lê `command_history` sem carregar tudo na RAM.

**Por que `command_history`?**
- 38.000+ registros
- Vocabulário minúsculo (~50 comandos únicos)
- Mantém matriz de pesos pequena

**Entregável**: `doxoade/ml_core/data/sequence_generator.py`

```python
class CommandSequenceGenerator:
    def __init__(self, db_path, seq_len=5):
        self.db_path = db_path
        self.seq_len = seq_len
        self.vocab = self._build_vocab()
    
    def _build_vocab(self):
        # Lê comandos únicos do SQLite (lazy)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("SELECT DISTINCT command_name FROM command_history")
        vocab = {cmd: i for i, (cmd,) in enumerate(cursor)}
        conn.close()
        return vocab
    
    def stream_batches(self, batch_size=8):
        # Gera batches sem carregar tudo
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("SELECT command_name FROM command_history ORDER BY timestamp")
        
        buffer = []
        for (cmd,) in cursor:
            buffer.append(self.vocab[cmd])
            if len(buffer) >= self.seq_len + 1:
                yield buffer[:self.seq_len], buffer[1:]
                buffer = buffer[1:]
        
        conn.close()
```

**Critério de Sucesso**:
- Gerador produz 1000 batches sem `MemoryError`
- Tempo de geração < 10 segundos

---

### Subfase 6D: CLI de Treinamento/Inferência (Dias 7-8)

**Comando**: `doxoade ml-rnn train --target command_history --epochs 10 --batch 16`

**Entregável**: `doxoade/ml_cmd/rnn_cli.py`

**Restrições**:
- Exibir aviso se RAM > 500MB
- Abortar se RAM > 1GB
- Log de progresso a cada 100 iterações

**Critério de Sucesso**:
- CLI executa sem erros
- Modelo treinado salva em `.doxoade/models/gru_command_predictor.pkl`
- Inferência retorna top-3 comandos sugeridos

---

### Subfase 6E: Validação no Amaranth (Dia 9)

**Ação**: Rodar treinamento e inferência no próprio Amaranth.

**Critérios de Sucesso**:
1. Treinamento de 10 epochs conclui sem `MemoryError`
2. Pico de RAM < 500MB
3. Acurácia > baseline aleatório (prova de conceito)
4. Tempo total < 30 minutos

---

## 🚨 Riscos e Mitigações

| Risco | Probabilidade | Mitigação |
|-------|---------------|-----------|
| OOM durante treino | Alta | Micro-batching + GC explícito + monitor de RAM |
| Lentidão extrema | Média | Reduzir seq_len para 3, batch_size para 4 |
| Convergência lenta | Média | Learning rate scheduler + early stopping |
| NumPy não otimizado | Baixa | Usar operações vetoriais, evitar loops Python |

---

## 📊 Métricas de Sucesso da Fase 6

| Métrica | Target | Amaranth Reality |
|---------|--------|------------------|
| Pico de RAM (treino) | < 500MB | Monitorar com `psutil` |
| Tempo de 1 epoch | < 5 min | Cronômetro |
| Acurácia (top-3) | > 30% | Validação em holdout |
| Tamanho do modelo | < 10MB | `pickle` do `.pkl` |
| Tempo de inferência | < 100ms | Cronômetro |

---

## 🔗 Integração com Subsistemas

| Subsistema | Integração | Benefício |
|------------|-----------|-----------|
| **Zeus** (CLI) | Sugestão de próximo comando | UX melhorada |
| **Hades** (DB) | Leitura de `command_history` | Dados reais |
| **Lázaro** (crash) | Detecção de padrões de erro | Prevenção |

---

## 📚 Referências Técnicas

- **nanoGPT**: https://github.com/karpathy/nanoGPT (arquitetura minimalista)
- **numpy-ml**: https://github.com/ddbourgin/numpy-ml (RNN/GRU em NumPy puro)
- **micrograd**: https://github.com/karpathy/micrograd (autodiff)
- **ML-From-Scratch**: https://github.com/eriklindernoren/ML-From-Scratch (didático)

---

**Próximo Passo**: Iniciar Subfase 6A (auditoria dos repositórios clonados)

**Última atualização**: 2026-12-27
