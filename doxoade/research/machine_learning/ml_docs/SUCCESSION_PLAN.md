# Plano de Sucessão: ML From Scratch no Doxoade

**Data**: 2026-12-27  
**Status**: 📋 Planejamento  
**Objetivo**: Garantir continuidade do conhecimento ML, documentar decisões e preparar handoff

---

## 🎯 O que é Sucessão?

Sucessão é o processo de garantir que o conhecimento acumulado no projeto ML do Doxoade seja:
1. **Documentado** de forma clara e acessível
2. **Transferível** para outros desenvolvedores ou para o futuro
3. **Reprodutível** sem dependência de conhecimento tácito
4. **Evolucionável** sem quebrar o que já funciona

---

## 📚 Pilares da Sucessão

### Pilar 1: Documentação Viva

**Problema**: Código sem documentação vira "caixa preta" em 6 meses.

**Solução**: Documentação embutida no código + documentos externos.

#### Documentação no Código

```python
class AmaranthGRU:
    """
    Gated Recurrent Unit otimizada para ambiente de baixa memória.
    
    Inspirado em:
    - numpy-ml/neural_nets/layers.py (arquitetura)
    - nanoGPT/model.py (otimizações)
    
    Restrições:
    - Máximo 500MB de RAM durante treino
    - Batch size máximo 16
    - Sequência máxima 10 tokens
    
    Exemplo:
        >>> gru = AmaranthGRU(input_size=50, hidden_size=100)
        >>> output = gru.forward(x)  # x: (batch, seq_len, input_size)
    """
```

#### Documentos Externos

| Documento | Propósito | Localização |
|-----------|-----------|-------------|
| `PHASE_5_HANDOFF.md` | Estado atual da Fase 5 | `ml_docs/` |
| `PHASE_6_STRATEGIES.md` | Estratégias da Fase 6 | `ml_docs/` |
| `SUCCESSION_PLAN.md` | Este documento | `ml_docs/` |
| `research_log.md` | Log de desenvolvimento | `ml_docs/` |
| `system_status.md` | Status do sistema | `ml_docs/` |
| `research_payback.md` | ROI técnico | `ml_docs/` |

---

### Pilar 2: Auto-Testes Inline

**Problema**: Testes separados viram "código morto" que ninguém executa.

**Solução**: Auto-testes embutidos em cada módulo.

#### Padrão de Auto-Teste

```python
# No final de cada arquivo .py
if __name__ == "__main__":
    def test_amaranth_gru():
        """Auto-teste do AmaranthGRU."""
        print("\n[TESTE] AmaranthGRU")
        print("=" * 70)
        
        gru = AmaranthGRU(input_size=50, hidden_size=100)
        
        # Teste 1: Forward pass
        x = np.random.randn(8, 10, 50).astype(np.float32)
        output = gru.forward(x)
        assert output.shape == (8, 10, 100)
        print("  ✅ Forward pass passou")
        
        # Teste 2: Consumo de RAM
        import psutil
        process = psutil.Process()
        ram_mb = process.memory_info().rss / 1024 / 1024
        assert ram_mb < 200, f"RAM {ram_mb}MB > 200MB"
        print(f"  ✅ RAM: {ram_mb:.1f}MB")
        
        print("✅ Todos os testes passaram")
    
    test_amaranth_gru()
```

**Execução**:
```bash
python doxoade/ml_core/from_scratch/gated_recurrent_unit.py
```

---

### Pilar 3: Decisões Registradas (ADRs)

**Problema**: Decisões técnicas são esquecidas ou questionadas depois.

**Solução**: Architecture Decision Records (ADRs).

#### Template de ADR

```markdown
# ADR-001: Usar GRU em vez de LSTM

**Data**: 2026-12-27  
**Status**: Aceito

## Contexto
Precisamos de rede recorrente para prever próximo comando. 
Ambiente Amaranth tem apenas 2GB de RAM.

## Decisão
Usar GRU (Gated Recurrent Unit) em vez de LSTM.

## Justificativa
- GRU tem ~33% menos parâmetros que LSTM
- Elimina "cell state", economizando RAM
- Performance similar para sequências curtas (comandos)
- Mais simples de implementar do zero

## Consequências
- ✅ Menor consumo de RAM
- ✅ Treino mais rápido
- ⚠️ Pode ter performance ligeiramente inferior em sequências longas
- ❌ Não é state-of-the-art para NLP complexo

## Alternativas Consideradas
1. LSTM padrão - rejeitado (muita RAM)
2. RNN simples - rejeitado (vanishing gradient)
3. Transformer - rejeitado (muita RAM, overkill para comandos)
```

**Localização**: `ml_docs/adrs/ADR-001_gru_vs_lstm.md`

---

### Pilar 4: Handoff Checklist

**Problema**: Handoff informal gera perguntas repetitivas.

**Solução**: Checklist estruturado de handoff.

#### Checklist de Handoff da Fase 6

```markdown
# Handoff Checklist: Fase 6

## Pré-Requisitos
- [ ] Subfase 6A concluída (extração cirúrgica)
- [ ] Subfase 6B concluída (otimização Amaranth)
- [ ] Subfase 6C concluída (dataset leve)
- [ ] Subfase 6D concluída (CLI)
- [ ] Subfase 6E concluída (validação)

## Documentação
- [ ] `PHASE_6_HANDOFF.md` criado
- [ ] Auto-testes inline funcionando
- [ ] ADRs registrados (GRU vs LSTM, quantização, etc.)
- [ ] `research_log.md` atualizado
- [ ] `system_status.md` atualizado

## Código
- [ ] `gated_recurrent_unit.py` com docstrings completas
- [ ] `sequence_generator.py` com exemplos
- [ ] `rnn_cli.py` com `--help` funcional
- [ ] Zero dependências externas (apenas NumPy)

## Validação
- [ ] Treino no Amaranth sem `MemoryError`
- [ ] Pico de RAM < 500MB
- [ ] Acurácia > baseline aleatório
- [ ] Tempo de treino < 30 minutos

## Entrega
- [ ] Apresentar resultados ao usuário
- [ ] Coletar feedback
- [ ] Planejar Fase 7 (sandbox ORN)
```

---

### Pilar 5: Conhecimento Tácito → Explícito

**Problema**: Conhecimento tácito ("eu sei como funciona") não é transferível.

**Solução**: Transformar em conhecimento explícito (documentado).

#### Exemplos de Conhecimento Tácito → Explícito

| Tácito | Explícito |
|--------|-----------|
| "O Amaranth é lento" | "Amaranth: 2GB RAM, Celeron dual-core, Win10. Target: <500MB RAM, <30min treino" |
| "NumPy é rápido o suficiente" | "NumPy vetorizado: 10-100x mais rápido que loops Python. Usar broadcasting" |
| "GRU é melhor que LSTM" | "GRU: 33% menos parâmetros, sem cell state, performance similar para seq_len < 20" |
| "Não usar PyTorch" | "PyTorch: 1.5GB+ de RAM. Proibido no Amaranth. Usar NumPy puro" |

---

## 🔄 Processo de Sucessão Contínua

### Ciclo de Sucessão

```
1. Implementar (Fase 6A-6E)
   ↓
2. Testar (auto-testes inline)
   ↓
3. Documentar (ADRs, handoff checklist)
   ↓
4. Validar (Amaranth reality check)
   ↓
5. Entregar (apresentar resultados)
   ↓
6. Coletar Feedback (usuário)
   ↓
7. Iterar (ajustar estratégias)
   ↓
8. Voltar ao passo 1 (próxima fase)
```

---

## 📋 Checklist de Sucessão da Fase 5 (Concluída)

- [x] `PHASE_5_HANDOFF.md` criado
- [x] Auto-testes inline em `bug_assistant.py`, `similarity_matcher.py`, `save_integration.py`
- [x] `research_log.md` atualizado com Fase 5
- [x] `system_status.md` atualizado
- [x] Código funcional e validado no Amaranth
- [x] 841+ matches no acervo
- [x] Integração com `save.py` funcionando

---

## 🎯 Checklist de Sucessão da Fase 6 (Planejada)

- [ ] `PHASE_6_HANDOFF.md` criado
- [ ] Auto-testes inline em `gated_recurrent_unit.py`, `sequence_generator.py`, `rnn_cli.py`
- [ ] ADRs registrados (GRU vs LSTM, quantização, micro-batching)
- [ ] `research_log.md` atualizado com Fase 6
- [ ] `system_status.md` atualizado
- [ ] Código funcional e validado no Amaranth
- [ ] Pico de RAM < 500MB
- [ ] Acurácia > baseline aleatório
- [ ] Integração com Zeus (sugestão de comandos)

---

## 🚨 Riscos à Sucessão

| Risco | Impacto | Mitigação |
|-------|---------|-----------|
| Documentação desatualizada | Alto | Revisar docs a cada subfase |
| Auto-testes quebrados | Médio | Executar testes antes de cada commit |
| Conhecimento tácito não documentado | Alto | Forçar ADRs para decisões importantes |
| Handoff informal | Médio | Usar checklist estruturado |
| Falta de feedback do usuário | Alto | Apresentar resultados a cada fase |

---

## 📚 Referências

- **ADRs**: https://adr.github.io/
- **Handoff Best Practices**: https://www.atlassian.com/team-playbook/plays/handoff
- **Documentation-Driven Development**: https://documentation.divio.com/

---

**Próximo Passo**: Iniciar Fase 6A e documentar cada decisão com ADRs

**Última atualização**: 2026-12-27
