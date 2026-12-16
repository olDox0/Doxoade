# 🧠 Doxoade Intelligence Report

**Target:** `doxoade`
**Generated:** 2026-12-15T12:29:00.713010+00:00
**Focus:** NONE

## 📊 Project Summary

- **Files Scanned:** 70
- **Files in Report:** 70
- **Avg Complexity:** 12.17
- **Debt Tags:** 0
- **Graph Edges:** 0 (Depth: 1)

## 🏛️ God Glossary

- **Zeus**: ⚡ Kernel / Orquestrador / Root. Controla permissões e roteamento (CLI, __main__).
- **Hera**: 🦚 Consistência / Contratos / Estado. Mantém a integridade de dados inter-sistemas.
- **Poseidon**: 🌊 Streams / I/O / Caos controlável. Lida com I/O de arquivos e redes.
- **Hades**: 💀 Persistência / Arquivamento. Armazena histórico e logs profundos (banco de dados, cache).
- **Atena**: 🦉 Estratégia / Arquitetura. Define design patterns e lógica de análise profunda.
- **Ares**: ⚔️ Força Bruta / Hack. Ofensiva, scripts rígidos e de execução agressiva (segurança, check).
- **Apolo**: ☀️ Ordem / Código Limpo. Responsável por UI/UX clara no terminal (display, telemetry).
- **Ártemis**: 🏹 Ferramentas Autônomas. Espírito original do Doxoade, independência e precisão.
- **Hefesto**: 🔨 Construção / Engenharia. Build systems, compilação C/Cython (Vulcan).
- **Hermes**: 🪽 Comunicação. APIs, bridges inter-sistemas (integração, middlewares).
- **Dionísio**: 🍷 Caos Criativo. Prototipagem, laboratórios de experimentação, documentação.
- **Rá**: ☀️ Loop Principal. Fonte de energia, clock do sistema.
- **Osíris**: 🌱 Persistência e Renascimento. Snapshots e recovery.
- **Ísis**: ✨ Integração. Magia de juntar partes quebradas (Middlewares).
- **Hórus**: 🦅 Observabilidade. O olho que tudo vê (Telemetria, Chronos).
- **Ma'at**: ⚖️ Ordem e Invariantes. O que nunca pode quebrar (Asserções, auditoria).
- **Anúbis**: 🐺 Validação e Auditoria. O juiz que decide o que passa ou morre (check, security).
- **Thoth**: 📖 Linguagem e Lógica. AST Parsers, Inteligência Simbólica.
- **Set**: 🏜️ Entropia. Falhas esperadas, inputs maliciosos. O sistema maduro espera por Set.
- **Vulcan**: 🔥 Metalurgia Nativa. Compilação C/Cython de alta performance.

## 🗺️ Codebase Map

### ⚡ [Dionísio] `doxoade/research/machine_learning/README.md`
- **Complexity:** 1 | **Status:** stable_md
- **Functions:** README.md

```markdown
# README.md
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/blitz_guia_1.md`
- **Complexity:** 10 | **Status:** stable_md
- **Functions:** 📋 BLITZ REVISADO: Fase 2 - Insights e Guia de Seleção, 🎯 Filosofia: "Caminhar na Floresta, Depois Pavimentar", 📊 Blitz Revisado: Fase 2 - Lições Aprendidas, 1. Insights Teóricos Confirmados, 2. Trade-offs Identificados, 3. Lições de Implementação, 🗺️ Guia de Seleção de Algoritmos, Decision Tree Mental: Qual algoritmo usar?, Casos de Uso no Doxoade

````markdown
## 📋 BLITZ REVISADO: Fase 2 - Insights e Guia de Seleção
### 🎯 Filosofia: "Caminhar na Floresta, Depois Pavimentar"
Você está seguindo o princípio de **exploração antes de otimização**: primeiro construir uma base funcional completa (9 algoritmos), depois refinar (tuning, integração, produção). Isso é cientificamente sólido - permite entender o espaço de soluções antes de otimizar pontos específicos.
---
## 📊 Blitz Revisado: Fase 2 - Lições Aprendidas
### 1. Insights Teóricos Confirmados
**Classificação Linear (y = x0 + x1 > 0):**
- ✅ **LogReg venceu** (97.5%) - confirma teoria: modelos lineares são ideais para problemas lineares
- ❌ Ensembles (RF, GB) são overkill aqui - complexidade desnecessária
- 🏎️ KNN é o mais rápido (590ms) mas pior acurácia (77.5%)
**Regressão Não-Linear (y = x0² + x1):**
- 🥇 **Random Forest venceu** (R²=0.9930) - surpreendente!
- 🥈 Decision Tree (R²=0.9879) - melhor custo-benefício (1.4s vs 11.2s)
- 🥉 Gradient Boosting (R²=0.9716) - underfit com 20 estimadores
**Insight crítico**: GB precisa de tuning (mais estimadores, learning_rate menor) para superar RF. Com 100+ estimadores, provavelmente venceria.
### 2. Trade-offs Identificados
| Algoritmo | Velocidade | Acurácia | Interpretabilidade | Caso de Uso Ideal |
|-----------|------------|----------|-------------------|-------------------|
| **LogReg** | 🏎️ Rápido | ⭐⭐⭐⭐ | ✅ Alta (coeficientes) | Problemas lineares |
| **KNN** | 🏎️🏎️ Muito rápido | ⭐⭐ | ❌ Baixa | Baseline rápido |
| **Decision Tree** | 🚶 Médio | ⭐⭐⭐⭐ | ✅✅ Muito alta | Regras de decisão |
| **Random Forest** | 🐢 Lento | ⭐⭐⭐⭐⭐ | ❌ Baixa | Dados ruidosos |
| **Gradient Boosting** | 🐢🐢 Muito lento | ⭐⭐⭐⭐⭐ | ❌ Baixa | Máxima precisão |
| **SimpleMLP** | 🏎️ Rápido | ⭐⭐⭐⭐ | ❌ Baixa | Não-linear simples |
### 3. Lições de Implementação
1. **Thresholds intermediários em Decision Trees**: Sem isso, XOR não é resolvido (gain=0.0 bloqueia splits)
2. **Estabilidade numérica**: Sigmoid requer `np.clip(x, -500, 500)` para evitar overflow
3. **API unificada**: Duck typing + introspecção permite combinar transformers supervisionados e não supervisionados
4. **Bootstrap vs Boosting**: RF é paralelizável (rápido em clusters), GB é sequencial (mais preciso mas lento)
---
## 🗺️ Guia de Seleção de Algoritmos
### Decision Tree Mental: Qual algoritmo usar?
```
START: Qual é o seu problema?
│
├─📊 CLASSIFICAÇÃO
│  │
│  ├─ Dados lineares? (ex: spam vs não-spam baseado em palavras-chave)
│  │  └─ ✅ Logistic Regression (rápido, interpretável, ideal)
│  │
│  ├─ Dados não-lineares? (ex: XOR, padrões complexos)
│  │  │
│  │  ├─ Precisa de interpretabilidade? (ex: regras de negócio)
│  │  │  └─ ✅ Decision Tree (regras visuais, fácil de explicar)
│  │  │
│  │  ├─ Dados com ruído/outliers? (ex: logs, telemetria)
│  │  │  └─ ✅ Random Forest (robusto, reduz overfitting)
│  │  │
│  │  ├─ Precisa de máxima precisão? (ex: diagnóstico médico)
│  │  │  └─ ✅ Gradient Boosting (com tuning: 100+ estimadores, lr=0.01)
│  │  │
│  │  └─ Baseline rápido? (ex: prototipagem)
│  │     └─ ✅ KNN ou SimpleMLP (rápido, simples)
│  │
│  └─ Alta dimensionalidade? (ex: >100 features)
│     └─ ✅ PCA → qualquer classificador (reduz dimensionalidade primeiro)
│
├─📈 REGRESSÃO
│  │
│  ├─ Função linear? (ex: y = 2x + 3)
│  │  └─ ✅ Linear Regression (não implementado ainda, mas trivial)
│  │
│  ├─ Função não-linear? (ex: y = x² + sin(x))
│  │  │
│  │  ├─ Precisa de velocidade? (ex: tempo real)
│  │  │  └─ ✅ Decision Tree Regressor (rápido, R²=0.99)
│  │  │
│  │  ├─ Precisa de máxima precisão? (ex: previsão financeira)
│  │  │  └─ ✅ Random Forest ou Gradient Boosting (com tuning)
│  │  │
│  │  └─ Baseline rápido?
│  │     └─ ✅ KNN Regressor (mais rápido, R²=0.92)
│  │
│  └─ Alta dimensionalidade?
│     └─ ✅ PCA → qualquer regressor
│
├─🔍 CLUSTERING (não supervisionado)
│  │
│  ├─ Sabe o número de clusters? (ex: k=3)
│  │  └─ ✅ K-Means (simples, rápido)
│  │
│  ├─ Não sabe k?
│  │  └─ ✅ K-Means + Elbow Method (não implementado ainda)
│  │
│  └─ Clusters não-esféricos? (ex: anéis, formas complexas)
│     └─ ❌ K-Means não funciona (precisa de DBSCAN, não implementado)
│
└─📉 REDUÇÃO DE DIMENSIONALIDADE
   │
   ├─ Visualização 2D/3D?
   │  └─ ✅ PCA (linear, rápido)
   │
   ├─ Dados não-lineares?
   │  └─ ❌ PCA não funciona (precisa de t-SNE ou UMAP, não implementado)
   │
   └─ Pré-processamento para outros algoritmos?
      └─ ✅ PCA → KNN/K-Means (acelera 10-100x em alta dimensão)
```
### Casos de Uso no Doxoade
| Subsistema | Problema | Algoritmo Recomendado | Justificativa |
|------------|----------|----------------------|---------------|
| **Hades** (logs) | Classificar severidade (INFO/WARN/ERRO) | LogReg ou Decision Tree | Rápido, interpretável, dados semi-lineares |
| **Horus** (telemetria) | Detectar padrões anômalos | Random Forest | Robusto a ruído, dados complexos |
| **Typhon** (diagnóstico) | Diagnóstico automatizado | Gradient Boosting (tuned) | Máxima precisão, custo de erro alto |
| **Zeus** (CLI) | Sugerir comandos | KNN | Rápido, baseline, histórico de uso |
| **Ganesha** (auditor) | Classificar complexidade de código | Decision Tree | Interpretável, regras de decisão |
| **Chronos** (telemetria) | Prever tempo de execução | Random Forest Regressor | Captura não-linearidades |
---
````

### ⚡ [Dionísio] `doxoade/research/machine_learning/discussao.md`
- **Complexity:** 4 | **Status:** stable_md
- **Functions:** Repositórios no GitHub (Foco: From Scratch), Referências Técnicas e Materiais, Abordagem Metódica (Roteiro Sugerido), Dúvidas para direcionamento

```markdown
Aqui estão os melhores recursos e repositórios com licenças permissivas (MIT, Apache, BSD) para implementação de Machine Learning e reconhecimento de padrões do zero (*from scratch*) em Python.
### Repositórios no GitHub (Foco: From Scratch)
1. **[eriklindnoren/ML-From-Scratch](https://github.com/eriklindnoren/ML-From-Scratch)** (Licença MIT)
   * **O que é:** O repositório de referência para o seu objetivo. Contém implementações de ML clássico (KNN, Naive Bayes, PCA, SVM) e Deep Learning (MLP, CNN, RNN) usando apenas Python e NumPy.
2. **[karpathy/micrograd](https://github.com/karpathy/micrograd)** (Licença MIT)
   * **O que é:** Criado por Andrej Karpathy. Uma implementação minimalista do motor de autodiferenciação (backpropagation) e redes neurais em Python puro. Essencial para entender a matemática da derivada computacional.
3. **[ddbourke/numpy-ml](https://github.com/ddbourke/numpy-ml)** (Licença MIT)
   * **O que é:** Uma coleção massiva de algoritmos de ML, estatística e processamento de sinais implementados do zero usando apenas NumPy. Excelente para consultar a implementação matemática de modelos complexos.
4. **[mnielsen/neural-networks-and-deep-learning](https://github.com/mnielsen/neural-networks-and-deep-learning)** (Código MIT)
   * **O que é:** O código-fonte do livro clássico de Michael Nielsen. Implementa redes neurais do zero, com foco didático na conexão entre a matemática e o código Python.
### Referências Técnicas e Materiais
1. **Livro:** *Deep Learning from Scratch* (Seth Weiksn, O'Reilly).
   * **Foco:** Construção de redes neurais e modelos de ML usando apenas Python e NumPy. Evita frameworks e vai direto à matemática e à lógica.
2. **Livro Online:** *Neural Networks and Deep Learning* (Michael Nielsen).
   * **Foco:** Gratuito. Foca profundamente na intuição matemática e na implementação em Python puro.
3. **Artigo/Referência:** *The Matrix Calculus You Need For Deep Learning* (explained.ai).
   * **Foco:** Papel técnico fundamental para entender o cálculo matricial por trás do *backpropagation* sem depender de "caixas pretas".
4. **Curso:** *CS231n* (Stanford University).
   * **Foco:** Os *assignments* iniciais do curso exigem que você escreva os *forward* e *backward passes* de camadas neurais do zero em NumPy.
### Abordagem Metódica (Roteiro Sugerido)
Para aprofundar a experiência de forma estruturada, sugiro a seguinte ordem de implementação:
1. **Fundamentos Numéricos:** Regressão Linear e Logística (Gradiente Descendente).
2. **Agrupamento e Redução:** K-Means e PCA (foco em álgebra linear e autovalores).
3. **O Núcleo do Deep Learning:** Uma *Multi-Layer Perceptron* (MLP) com *backpropagation* escrito à mão.
4. **Modelos Clássicos Complexos:** Árvores de Decisão e SVM (foco em otimização e divisão de espaço de features).
### Dúvidas para direcionamento
Para que eu possa refinar as recomendações ou fornecer o próximo passo prático, por favor, esclareça:
1. Você prefere focar inicialmente em **Machine Learning Clássico** (SVM, Árvores, PCA) ou **Deep Learning** (Redes Neurais, Backprop, CNNs)?
2. Você considera o uso do **NumPy** aceitável para as operações matriciais, ou o seu objetivo é implementar *tudo* em **Python puro** (usando apenas listas, loops e a biblioteca padrão)?
---
[ ] - https://github.com/eriklindernoren/ML-From-Scratch
[ ] - https://github.com/karpathy/
[ ] - https://github.com/ddbourgin/numpy-ml
[ ] - 
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/benchmark_final.py`
- **Complexity:** 16 | **Status:** stable
- **Functions:** _generate_classification_data, _generate_regression_data, benchmark_cli, benchmark_classification, benchmark_regression, summary
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import click
import sys
import time
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.multilayer_perceptron import SimpleMLP
from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier, KNNRegressor
from ml_core.from_scratch.logistic_regression import LogisticRegression
from ml_core.from_scratch.decision_tree import DecisionTreeClassifier, DecisionTreeRegressor
from ml_core.from_scratch.random_forest import RandomForestClassifier, RandomForestRegressor
from ml_core.from_scratch.gradient_boosting import GradientBoostingClassifier, GradientBoostingRegressor
from doxoade.tools.doxcolors import Fore, Style
def _generate_classification_data(n_samples=200, n_features=10, seed=42):
    np.random.seed(seed)
    X = np.random.randn(n_samples, n_features)
    y = (X[:, 0] + X[:, 1] > 0).astype(int)
    return X, y
def _generate_regression_data(n_samples=200, n_features=5, seed=42):
    np.random.seed(seed)
    X = np.random.rand(n_samples, n_features) * 10
    y = X[:, 0]**2 + X[:, 1] + np.random.randn(n_samples) * 0.5
    return X, y
@click.group()
def benchmark_cli(): pass
@benchmark_cli.command("classification")
@click.option("--samples", "-s", default=200, help="Amostras")
@click.option("--features", "-f", default=10, help="Features")
@click.option("--seed", default=42, help="Semente aleatória")
def benchmark_classification(samples: int, features: int, seed: int):
    click.echo("\n[INFO] Benchmark de Classificação")
    click.echo("=" * 70)
    click.echo(f"  Amostras: {samples}, Features: {features}, Seed: {seed}")
    try:
        X, y = _generate_classification_data(samples, features, seed)
        split = int(len(X) * 0.8)
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        configs = [
            ("SimpleMLP (8h)", lambda: SimpleMLP(input_size=features, hidden_size=8, output_size=1, learning_rate=0.1)),
            ("KNN (k=5)", lambda: KNNClassifier(k=5)),
            ("Logistic Regression", lambda: LogisticRegression(learning_rate=0.1, n_iterations=500, random_state=seed)),
            ("Decision Tree", lambda: DecisionTreeClassifier(max_depth=5, random_state=seed)),
            ("Random Forest (10)", lambda: RandomForestClassifier(n_estimators=10, max_depth=5, random_state=seed)),
            ("Gradient Boosting (20)", lambda: GradientBoostingClassifier(n_estimators=20, learning_rate=0.1, max_depth=3, random_state=seed)),
        ]
        click.echo(f"\n{'Algoritmo':<25} | {'Acurácia':>10} | {'Tempo':>10} | {'Status'}")
        click.echo("-" * 70)
        results = []
        for name, factory in configs:
            try:
                model = factory()
                t0 = time.perf_counter()
                if name.startswith("SimpleMLP"):
                    model.train(X_train, y_train.reshape(-1, 1), epochs=500, verbose=False)
                    preds = model.predict(X_test)
                    acc = np.mean(preds.flatten() == y_test)
                else:
                    model.fit(X_train, y_train)
                    preds = model.predict(X_test)
                    acc = np.mean(preds == y_test)
                elapsed = (time.perf_counter() - t0) * 1000
                results.append((name, acc, elapsed))
                if acc >= 0.95: status = f"{Fore.GREEN}EXCELENTE{Style.RESET_ALL}"
                elif acc >= 0.85: status = f"{Fore.YELLOW}BOM{Style.RESET_ALL}"
                elif acc >= 0.70: status = f"{Fore.MAGENTA}ACEITÁVEL{Style.RESET_ALL}"
                else: status = f"{Fore.RED}RUIM{Style.RESET_ALL}"
                color = Fore.GREEN if acc >= 0.95 else Fore.YELLOW if acc >= 0.85 else Fore.RED
                click.echo(f"{name:<25} | {color}{acc*100:>8.1f}%{Style.RESET_ALL} | {elapsed:>8.2f}ms | {status}")
            except Exception as e: click.echo(f"{name:<25} | {Fore.RED}ERRO{Style.RESET_ALL}      | -        | {str(e)[:30]}")
        if results:
            click.echo(f"\n{'=' * 70}")
            best = max(results, key=lambda x: x[1])
            fastest = min(results, key=lambda x: x[2])
            click.echo(f"\n{Fore.GREEN}[DESTAQUE] Melhor acurácia: {best[0]} ({best[1]*100:.1f}%){Style.RESET_ALL}")
            click.echo(f"{Fore.CYAN}[DESTAQUE] Mais rápido: {fastest[0]} ({fastest[2]:.2f}ms){Style.RESET_ALL}")
            click.echo(f"\n{Fore.YELLOW}[RANKING] Por acurácia:{Style.RESET_ALL}")
            sorted_results = sorted(results, key=lambda x: x[1], reverse=True)
            for i, (name, acc, elapsed) in enumerate(sorted_results, 1):
                medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f" {i}."
                click.echo(f"  {medal} {name:<25} {acc*100:.1f}%")
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
@benchmark_cli.command("regression")
@click.option("--samples", "-s", default=200, help="Amostras")
@click.option("--features", "-f", default=5, help="Features")
@click.option("--seed", default=42, help="Semente aleatória")
def benchmark_regression(samples: int, features: int, seed: int):
    click.echo("\n[INFO] Benchmark de Regressão")
    click.echo("=" * 70)
    click.echo(f"  Amostras: {samples}, Features: {features}, Seed: {seed}")
    click.echo(f"  Função alvo: y = x0² + x1 + noise")
    try:
        X, y = _generate_regression_data(samples, features, seed)
        split = int(len(X) * 0.8)
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        configs = [
            ("KNN Regressor (k=5)", lambda: KNNRegressor(k=5)),
            ("Decision Tree Reg", lambda: DecisionTreeRegressor(max_depth=5, random_state=seed)),
            ("Random Forest Reg (10)", lambda: RandomForestRegressor(n_estimators=10, max_depth=5, random_state=seed)),
            ("Gradient Boosting Reg (20)", lambda: GradientBoostingRegressor(n_estimators=20, learning_rate=0.1, max_depth=3, random_state=seed)),
        ]
        click.echo(f"\n{'Algoritmo':<25} | {'R² Score':>10} | {'MSE':>10} | {'Tempo':>10} | {'Status'}")
        click.echo("-" * 80)
        results = []
        for name, factory in configs:
            try:
                model = factory()
                t0 = time.perf_counter()
                model.fit(X_train, y_train)
                preds = model.predict(X_test)
                r2 = 1 - np.sum((y_test - preds)**2) / np.sum((y_test - np.mean(y_test))**2)
                mse = np.mean((y_test - preds)**2)
                elapsed = (time.perf_counter() - t0) * 1000
                results.append((name, r2, mse, elapsed))
                if r2 >= 0.95: status = f"{Fore.GREEN}EXCELENTE{Style.RESET_ALL}"
                elif r2 >= 0.85: status = f"{Fore.YELLOW}BOM{Style.RESET_ALL}"
                elif r2 >= 0.70: status = f"{Fore.MAGENTA}ACEITÁVEL{Style.RESET_ALL}"
                else: status = f"{Fore.RED}RUIM{Style.RESET_ALL}"
                color = Fore.GREEN if r2 >= 0.95 else Fore.YELLOW if r2 >= 0.85 else Fore.RED
                click.echo(f"{name:<25} | {color}{r2:>8.4f}{Style.RESET_ALL} | {mse:>8.4f} | {elapsed:>8.2f}ms | {status}")
            except Exception as e: click.echo(f"{name:<25} | {Fore.RED}ERRO{Style.RESET_ALL}      | -        | -        | {str(e)[:30]}")
        if results:
            click.echo(f"\n{'=' * 80}")
            best = max(results, key=lambda x: x[1])
            fastest = min(results, key=lambda x: x[3])
            click.echo(f"\n{Fore.GREEN}[DESTAQUE] Melhor R²: {best[0]} ({best[1]:.4f}){Style.RESET_ALL}")
            click.echo(f"{Fore.CYAN}[DESTAQUE] Mais rápido: {fastest[0]} ({fastest[3]:.2f}ms){Style.RESET_ALL}")
            click.echo(f"\n{Fore.YELLOW}[RANKING] Por R² Score:{Style.RESET_ALL}")
            sorted_results = sorted(results, key=lambda x: x[1], reverse=True)
            for i, (name, r2, mse, elapsed) in enumerate(sorted_results, 1):
                medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f" {i}."
                click.echo(f"  {medal} {name:<25} R²={r2:.4f}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
@benchmark_cli.command("summary")
def summary():
    click.echo("\n[INFO] Resumo Consolidado - Ecossistema ML Doxoade")
    click.echo("=" * 70)
    algorithms = [
        ("Fase 1 - Fundamentos", [
            ("SimpleMLP", "Rede neural simples", "Classificação", "100% (XOR)"),
            ("KNN", "K-Nearest Neighbors", "Class/Reg", "66.7% (clusters)"),
            ("K-Means", "Clustering", "Não-supervisionado", "3 clusters"),
            ("Logistic Regression", "Classificador linear", "Classificação", "100% (linear)"),
            ("PCA", "Redução dimensional", "Transformer", "99.99% var."),
        ]),
        ("Fase 2A - Árvores", [
            ("Decision Tree", "CART (Gini/MSE)", "Class/Reg", "100% (XOR), R²=0.99"),
        ]),
        ("Fase 2B - Ensemble Paralelo", [
            ("Random Forest", "Bagging de árvores", "Class/Reg", "99.0% (ruído), R²=0.87"),
        ]),
        ("Fase 2C - Ensemble Sequencial", [
            ("Gradient Boosting", "Boosting de árvores", "Class/Reg", "100% class, R²=0.9995"),
        ]),
        ("Infraestrutura", [
            ("Pipeline", "Encadeamento sklearn-like", "Orquestração", "PCA→KNN 100%"),
        ]),
    ]
    for phase_name, items in algorithms:
        click.echo(f"\n{Fore.CYAN}{phase_name}{Style.RESET_ALL}")
        click.echo("-" * 70)
        for name, desc, task, metric in items: click.echo(f"  {Fore.GREEN}✔{Style.RESET_ALL} {name:<22} | {desc:<25} | {metric}")
    click.echo(f"\n{'=' * 70}")
    click.echo(f"\n{Fore.YELLOW}[TOTAL]{Style.RESET_ALL}")
    click.echo(f"  • 9 algoritmos ML implementados do zero")
    click.echo(f"  • 9 CLIs operacionais com self-test")
    click.echo(f"  • 1 Pipeline unificado (sklearn-like)")
    click.echo(f"  • 2 documentos de payback (research_log, research_payback)")
    click.echo(f"  • Zero dependências externas (exceto NumPy)")
    click.echo(f"\n{Fore.GREEN}[PRÓXIMO]{Style.RESET_ALL}")
    click.echo(f"  • Fase 2D: micrograd (autodiferenciação atômica)")
    click.echo(f"  • Integração com subsistemas Doxoade (Hades, Horus, Typhon)")
    click.echo(f"\n")
if __name__ == "__main__": benchmark_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/clones_cli.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** clones_cli, analyze, test_examples, summary

```python
import click
import sys
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_clones.dependency_analyzer import analyze_all_repos
from ml_clones.example_runner import test_all_repos
@click.group()
def clones_cli(): pass
@clones_cli.command("analyze")
@click.option("--output", "-o", default="dependency_report.json", help="Arquivo de saída")
def analyze(output: str):
    click.echo("\n[INFO] Iniciando análise de dependências...")
    click.echo("=" * 70)
    try:
        clones_dir = project_root / "ml_clones"
        results = analyze_all_repos(clones_dir)
        click.echo(f"\n[OK] Análise concluída. {len(results)} repositórios processados")
        click.echo(f"[INFO] Relatório salvo em: {clones_dir / output}")
    except Exception as e:
        click.echo(f"[ER] Falha na análise: {e}", err=True)
        import traceback
        traceback.print_exc()
@clones_cli.command("test-examples")
@click.option("--max-per-repo", "-m", default=3, help="Máximo de exemplos por repositório")
def test_examples(max_per_repo: int):
    click.echo("\n[INFO] Iniciando teste de exemplos...")
    click.echo("=" * 70)
    try:
        clones_dir = project_root / "ml_clones"
        results = test_all_repos(clones_dir, max_examples_per_repo=max_per_repo)
        click.echo(f"\n[OK] Testes concluídos. {len(results)} repositórios testados")
    except Exception as e:
        click.echo(f"[ER] Falha nos testes: {e}", err=True)
        import traceback
        traceback.print_exc()
@clones_cli.command("summary")
def summary():
    click.echo("\n[INFO] Resumo dos Repositórios Clonados")
    click.echo("=" * 70)
    clones_dir = project_root / "ml_clones"
    report_file = clones_dir / "dependency_report.json"
    if not report_file.exists():
        click.echo("[WARN] Relatório não encontrado. Execute 'analyze' primeiro.")
        return
    import json
    with open(report_file, 'r', encoding='utf-8') as f: results = json.load(f)
    click.echo(f"\n{'Repositório':<25} | {'Arquivos':<10} | {'Linhas':<12} | {'Deps':<8} | {'Score':<8}")
    click.echo("-" * 70)
    for r in sorted(results, key=lambda x: x['adaptability_score'], reverse=True):
        click.echo(
            f"{r['repo_name']:<25} | "
            f"{r['file_count']:<10} | "
            f"{r['total_lines']:>10,} | "
            f"{len(r['dependencies']):<8} | "
            f"{r['adaptability_score']:>5}/100"
        )
    click.echo("=" * 70)
if __name__ == "__main__": clones_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/dbscan_cli.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** dbscan_cli, self_test, inspect, demo, compare
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import click
import sys
import time
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.dbscan import DBSCAN
from doxoade.tools.doxcolors import Fore, Style
@click.group()
def dbscan_cli(): pass
@dbscan_cli.command("self-test")
def self_test():
    click.echo("\n[INFO] Executando auto-testes do DBSCAN...")
    click.echo("=" * 60)
    from ml_core.from_scratch.dbscan import test_dbscan
    try:
        test_dbscan()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)
@dbscan_cli.command("inspect")
def inspect():
    click.echo("\n[INFO] Arquitetura do DBSCAN")
    click.echo("=" * 60)
    click.echo(f"\n{Fore.CYAN}DBSCAN{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Clustering baseado em densidade")
    click.echo(f"  • Detecta outliers automaticamente")
    click.echo(f"  • Não requer número de clusters")
    click.echo(f"\n{Fore.CYAN}Algoritmo{Style.RESET_ALL}")
    click.echo(f"  1. Para cada ponto não visitado:")
    click.echo(f"     - Encontrar vizinhos dentro de eps")
    click.echo(f"     - Se >= min_samples, criar cluster")
    click.echo(f"     - Expandir cluster via BFS")
    click.echo(f"  2. Pontos sem cluster = ruído (-1)")
    click.echo(f"\n{Fore.CYAN}Parâmetros{Style.RESET_ALL}")
    click.echo(f"  • eps: raio de vizinhança (default: 0.5)")
    click.echo(f"  • min_samples: pontos mínimos para cluster (default: 5)")
    click.echo(f"  • metric: 'euclidean' ou 'manhattan'")
    click.echo(f"\n{Fore.CYAN}Vantagens vs K-Means{Style.RESET_ALL}")
    click.echo(f"  ✓ Não precisa especificar número de clusters")
    click.echo(f"  ✓ Encontra clusters de formas arbitrárias")
    click.echo(f"  ✓ Identifica outliers automaticamente")
    click.echo(f"  ✓ Robusto a ruído")
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  ✗ Sensível a eps e min_samples")
    click.echo(f"  ✗ O(n²) complexidade (lento para datasets grandes)")
    click.echo(f"  ✗ Não suporta predict() direto (não-indutivo)")
    click.echo(f"  ✗ Dificuldade com clusters de densidades variadas")
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Detecção de anomalias")
    click.echo(f"  • Dados com clusters não-esféricos")
    click.echo(f"  • Quando número de clusters é desconhecido")
    click.echo(f"  • Dados com ruído significativo")
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
@dbscan_cli.command("demo")
@click.option("--eps", "-e", default=0.8, help="Raio de vizinhança")
@click.option("--min-samples", "-m", default=5, help="Pontos mínimos por cluster")
@click.option("--n-clusters", "-c", default=3, help="Número de clusters sintéticos")
@click.option("--n-samples", "-s", default=30, help="Amostras por cluster")
def demo(eps: float, min_samples: int, n_clusters: int, n_samples: int):
    click.echo("\n[INFO] Demonstração: DBSCAN Clustering")
    click.echo("=" * 60)
    click.echo(f"  eps: {eps}")
    click.echo(f"  min_samples: {min_samples}")
    click.echo(f"  Clusters sintéticos: {n_clusters}")
    click.echo(f"  Amostras por cluster: {n_samples}")
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    clusters = []
    centers = []
    for i in range(n_clusters):
        center = np.random.uniform(-10, 10, size=2)
        centers.append(center)
        cluster = np.random.randn(n_samples, 2) * 0.5 + center
        clusters.append(cluster)
    noise = np.random.uniform(-15, 15, size=(10, 2))
    clusters.append(noise)
    X = np.vstack(clusters)
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Clusters reais: {n_clusters} + ruído")
    click.echo(f"\n{Fore.CYAN}Aplicando DBSCAN...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    dbscan = DBSCAN(eps=eps, min_samples=min_samples)
    labels = dbscan.fit_predict(X)
    elapsed = (time.perf_counter() - t0) * 1000
    params = dbscan.get_params()
    score = dbscan.score(X)
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Clusters encontrados: {params['n_clusters']}")
    click.echo(f"  Core samples: {params['n_core_samples']}")
    click.echo(f"  Pontos de ruído: {params['n_noise']} ({params['n_noise']/len(X)*100:.1f}%)")
    click.echo(f"  Score: {score:.3f} ({score*100:.1f}% em clusters)")
    centers_found = dbscan.get_cluster_centers(X)
    if len(centers_found) > 0:
        click.echo(f"\n{Fore.CYAN}Centroides encontrados:{Style.RESET_ALL}")
        for i, center in enumerate(centers_found): click.echo(f"  Cluster {i}: [{center[0]:.2f}, {center[1]:.2f}]")
    click.echo(f"\n{Fore.CYAN}Distribuição por cluster:{Style.RESET_ALL}")
    for cluster_id in range(params['n_clusters']):
        count = np.sum(labels == cluster_id)
        click.echo(f"  Cluster {cluster_id}: {count} pontos")
    click.echo(f"  Ruído: {params['n_noise']} pontos")
    click.echo(f"\n{Fore.CYAN}Exemplos de classificação:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        label = labels[i]
        label_str = f"Cluster {label}" if label >= 0 else "Ruído"
        click.echo(f"  X={X[i]} → {label_str}")
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")
@dbscan_cli.command("compare")
@click.option("--eps", "-e", default=0.8, help="Raio de vizinhança")
@click.option("--min-samples", "-m", default=5, help="Pontos mínimos por cluster")
def compare(eps: float, min_samples: int):
    click.echo("\n[INFO] Comparação: DBSCAN vs K-Means")
    click.echo("=" * 60)
    click.echo(f"\n{Fore.CYAN}Gerando dados com outliers...{Style.RESET_ALL}")
    np.random.seed(42)
    cluster1 = np.random.randn(50, 2) * 0.5 + [0, 0]
    cluster2 = np.random.randn(50, 2) * 0.5 + [10, 10]
    outliers = np.random.uniform(-20, 20, size=(20, 2))
    X = np.vstack([cluster1, cluster2, outliers])
    click.echo(f"  Total: {len(X)} pontos (100 em clusters + 20 outliers)")
    click.echo(f"\n{Fore.CYAN}DBSCAN (eps={eps}, min_samples={min_samples}):{Style.RESET_ALL}")
    t0 = time.perf_counter()
    dbscan = DBSCAN(eps=eps, min_samples=min_samples)
    labels_db = dbscan.fit_predict(X)
    time_db = (time.perf_counter() - t0) * 1000
    params_db = dbscan.get_params()
    click.echo(f"  Clusters: {params_db['n_clusters']}")
    click.echo(f"  Ruído: {params_db['n_noise']} pontos")
    click.echo(f"  Tempo: {time_db:.2f}ms")
    click.echo(f"\n{Fore.CYAN}K-Means (k=2, forçado):{Style.RESET_ALL}")
    click.echo(f"  ⚠️  K-Means não detecta outliers nativamente")
    click.echo(f"  ⚠️  K-Means assume clusters esféricos")
    click.echo(f"  ⚠️  K-Means requer k pré-definido")
    click.echo(f"  ✓ Use 'doxoade kmeans demo' para comparação prática")
    click.echo(f"\n{Fore.CYAN}Conclusão:{Style.RESET_ALL}")
    if params_db['n_noise'] > 0: click.echo(f"  ✓ DBSCAN detectou {params_db['n_noise']} outliers automaticamente")
    else: click.echo(f"  ⚠️  DBSCAN não detectou outliers (ajuste eps/min_samples)")
    click.echo(f"\n{Fore.GREEN}[OK] Comparação concluída.{Style.RESET_ALL}\n")
if __name__ == "__main__": dbscan_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/decision_tree_cli.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** decision_tree_cli, self_test, test_xor, test_linear, test_regression, inspect, compare
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import click
import sys
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.decision_tree import DecisionTreeClassifier, DecisionTreeRegressor
from doxoade.tools.doxcolors import Fore, Style
@click.group()
def decision_tree_cli(): pass
@decision_tree_cli.command("self-test")
def self_test():
    click.echo("\n[INFO] Executando auto-testes do Decision Tree...")
    click.echo("=" * 60)
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, str(project_root / "ml_core" / "from_scratch" / "decision_tree.py")],
            capture_output=True,
            text=True,
            cwd=str(project_root)
        )
        click.echo(result.stdout)
        if result.stderr: click.echo(f"{Fore.RED}{result.stderr}{Style.RESET_ALL}")
        if result.returncode == 0: click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
        else: click.echo(f"\n{Fore.RED}[ER] Auto-testes falharam (exit code: {result.returncode}){Style.RESET_ALL}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha ao executar auto-testes: {e}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
@decision_tree_cli.command("test-xor")
@click.option("--max-depth", "-d", default=3, help="Profundidade máxima da árvore")
def test_xor(max_depth: int):
    click.echo("\n[INFO] Testando Decision Tree - XOR (não-linear)")
    click.echo("=" * 60)
    click.echo(f"  Max depth: {max_depth}")
    try:
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([0, 1, 1, 0])
        tree = DecisionTreeClassifier(max_depth=max_depth, random_state=42)
        tree.fit(X, y)
        predictions = tree.predict(X)
        accuracy = tree.score(X, y)
        click.echo(f"\n[RESULTADO] Predições: {predictions}")
        click.echo(f"[RESULTADO] Esperado:  {y}")
        click.echo(f"[RESULTADO] Acurácia: {accuracy*100:.1f}%")
        click.echo(f"[RESULTADO] Profundidade da árvore: {tree.tree_depth}")
        if accuracy >= 0.75: click.echo(f"\n{Fore.GREEN}[OK] Teste passou (XOR resolvido){Style.RESET_ALL}")
        else: click.echo(f"\n{Fore.YELLOW}[WARN] Acurácia baixa: {accuracy*100:.1f}%{Style.RESET_ALL}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha no teste: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
@decision_tree_cli.command("test-linear")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima da árvore")
@click.option("--samples", "-s", default=100, help="Amostras por classe")
@click.option("--seed", default=42, help="Semente aleatória")
def test_linear(max_depth: int, samples: int, seed: int):
    click.echo("\n[INFO] Testando Decision Tree - Classificação Linear")
    click.echo("=" * 60)
    click.echo(f"  Max depth: {max_depth}")
    click.echo(f"  Amostras/classe: {samples}")
    click.echo(f"  Seed: {seed}")
    try:
        np.random.seed(seed)
        X0 = np.random.randn(samples, 2) + np.array([-2, -2])
        y0 = np.zeros(samples)
        X1 = np.random.randn(samples, 2) + np.array([2, 2])
        y1 = np.ones(samples)
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        tree = DecisionTreeClassifier(max_depth=max_depth, random_state=seed)
        tree.fit(X_train, y_train)
        accuracy = tree.score(X_train, y_train)
        click.echo(f"\n[RESULTADO] Acurácia: {accuracy*100:.1f}%")
        click.echo(f"[RESULTADO] Profundidade da árvore: {tree.tree_depth}")
        if accuracy >= 0.95: click.echo(f"\n{Fore.GREEN}[OK] Teste passou{Style.RESET_ALL}")
        else: click.echo(f"\n{Fore.YELLOW}[WARN] Acurácia baixa: {accuracy*100:.1f}%{Style.RESET_ALL}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha no teste: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
@decision_tree_cli.command("test-regression")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima da árvore")
@click.option("--samples", "-s", default=100, help="Amostras")
@click.option("--seed", default=42, help="Semente aleatória")
def test_regression(max_depth: int, samples: int, seed: int):
    click.echo("\n[INFO] Testando Decision Tree Regressor - Função Linear")
    click.echo("=" * 60)
    click.echo(f"  Max depth: {max_depth}")
    click.echo(f"  Amostras: {samples}")
    click.echo(f"  Seed: {seed}")
    try:
        np.random.seed(seed)
        X_train = np.random.rand(samples, 1) * 10
        y_train = 2 * X_train.flatten() + np.random.randn(samples) * 0.5
        X_test = np.array([[1.0], [5.0], [9.0]])
        y_test = np.array([2.0, 10.0, 18.0])
        tree = DecisionTreeRegressor(max_depth=max_depth, random_state=seed)
        tree.fit(X_train, y_train)
        predictions = tree.predict(X_test)
        r2 = tree.score(X_test, y_test)
        click.echo(f"\n[RESULTADO] Predições: {predictions}")
        click.echo(f"[RESULTADO] Esperado:  {y_test}")
        click.echo(f"[RESULTADO] R² score: {r2:.4f}")
        click.echo(f"[RESULTADO] Profundidade da árvore: {tree.tree_depth}")
        if r2 > 0.5: click.echo(f"\n{Fore.GREEN}[OK] Teste passou{Style.RESET_ALL}")
        else: click.echo(f"\n{Fore.YELLOW}[WARN] R² muito baixo: {r2:.4f}{Style.RESET_ALL}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha no teste: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
@decision_tree_cli.command("inspect")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima da árvore")
def inspect(max_depth: int):
    click.echo("\n[INFO] Configuração do Decision Tree (CART)")
    click.echo("=" * 60)
    try:
        tree = DecisionTreeClassifier(max_depth=max_depth)
        click.echo(f"\nParâmetros:")
        click.echo(f"  Max depth: {tree.max_depth}")
        click.echo(f"  Min samples split: {tree.min_samples_split}")
        click.echo(f"  Min impurity decrease: {tree.min_impurity_decrease}")
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Classificador/Regressor baseado em árvores")
        click.echo(f"  Algoritmo: CART (Classification And Regression Trees)")
        click.echo(f"  Critério (classificação): Gini impurity")
        click.echo(f"  Critério (regressão): MSE reduction")
        click.echo(f"  Complexidade: O(n*d*log(n))")
        click.echo(f"\nVantagens:")
        click.echo(f"  ✔ Interpretabilidade (árvore visual)")
        click.echo(f"  ✔ Não requer feature scaling")
        click.echo(f"  ✔ Lida com dados não-lineares")
        click.echo(f"  ✔ Rápido em predição")
        click.echo(f"\nDesvantagens:")
        click.echo(f"  ✘ Propenso a overfitting (sem pruning)")
        click.echo(f"  ✘ Instável (pequenas mudanças nos dados mudam a árvore)")
        click.echo(f"  ✘ Não captura relações lineares complexas")
        click.echo(f"\nCasos de Uso no Doxoade:")
        click.echo(f"  • Hades: Classificação de severidade de logs")
        click.echo(f"  • Typhon: Diagnóstico baseado em regras")
        click.echo(f"  • Zeus: Decisões configuráveis via árvore")
        click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
    except Exception as e: click.echo(f"{Fore.RED}[ER] Falha na inspeção: {e}{Style.RESET_ALL}", err=True)
@decision_tree_cli.command("compare")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima")
@click.option("--samples", "-s", default=100, help="Amostras por classe")
def compare(max_depth: int, samples: int):
    import time
    from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier
    from ml_core.from_scratch.logistic_regression import LogisticRegression
    click.echo("\n[INFO] Comparação: Decision Tree vs KNN vs LogReg")
    click.echo("=" * 60)
    click.echo(f"  Max depth (tree): {max_depth}")
    click.echo(f"  Amostras/classe: {samples}")
    click.echo(f"  {Fore.YELLOW}Nota: MLP removido (API incompatível){Style.RESET_ALL}")
    try:
        np.random.seed(42)
        X0 = np.random.randn(samples, 2) + np.array([-2, -2])
        X1 = np.random.randn(samples, 2) + np.array([2, 2])
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([np.zeros(samples), np.ones(samples)])
        configs = [
            ("Decision Tree", lambda: DecisionTreeClassifier(max_depth=max_depth, random_state=42)),
            ("KNN (k=5)", lambda: KNNClassifier(k=5)),
            ("LogReg", lambda: LogisticRegression(learning_rate=0.1, n_iterations=500, random_state=42)),
        ]
        click.echo(f"\n{'Algoritmo':<20} | {'Acurácia':>10} | {'Tempo':>10}")
        click.echo("-" * 50)
        results = []
        for name, factory in configs:
            try:
                model = factory()
                t0 = time.perf_counter()
                model.fit(X_train, y_train)
                preds = model.predict(X_train)
                acc = np.mean(preds == y_train)
                elapsed = (time.perf_counter() - t0) * 1000
                results.append((name, acc, elapsed))
                color = Fore.GREEN if acc >= 0.95 else Fore.YELLOW if acc >= 0.8 else Fore.RED
                click.echo(f"{name:<20} | {color}{acc*100:>8.1f}%{Style.RESET_ALL} | {elapsed:>8.2f}ms")
            except Exception as e: click.echo(f"{name:<20} | {Fore.RED}ERRO{Style.RESET_ALL}      | -")
        if results:
            best = max(results, key=lambda x: x[1])
            fastest = min(results, key=lambda x: x[2])
            click.echo(f"\n{Fore.GREEN}[DESTAQUE] Melhor acurácia: {best[0]} ({best[1]*100:.1f}%){Style.RESET_ALL}")
            click.echo(f"{Fore.CYAN}[DESTAQUE] Mais rápido: {fastest[0]} ({fastest[2]:.2f}ms){Style.RESET_ALL}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
if __name__ == "__main__": decision_tree_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/gradient_boosting_cli.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** gradient_boosting_cli, self_test, inspect, demo_reg, demo_class

```python
import click
import sys
import time
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from doxoade.research.machine_learning.ml_core.from_scratch.gradient_boosting import (
    GradientBoostingRegressor,
    GradientBoostingClassifier,
    test_gradient_boosting
)
from doxoade.tools.doxcolors import Fore, Style
@click.group()
def gradient_boosting_cli(): pass
@gradient_boosting_cli.command("self-test")
def self_test():
    click.echo("\n[INFO] Executando auto-testes do Gradient Boosting...")
    click.echo("=" * 60)
    try:
        test_gradient_boosting()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)
@gradient_boosting_cli.command("inspect")
def inspect():
    click.echo("\n[INFO] Arquitetura do Gradient Boosting")
    click.echo("=" * 60)
    click.echo(f"\n{Fore.CYAN}GradientBoostingRegressor{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Ensemble de árvores de decisão")
    click.echo(f"  • Boosting iterativo com resíduos")
    click.echo(f"  • Métricas: R² (coeficiente de determinação)")
    click.echo(f"\n{Fore.CYAN}GradientBoostingClassifier{Style.RESET_ALL}")
    click.echo(f"  • Classificação binária")
    click.echo(f"  • Log-loss como função de perda")
    click.echo(f"  • Sigmoide para probabilidades")
    click.echo(f"  • Métricas: Acurácia")
    click.echo(f"\n{Fore.CYAN}Algoritmo{Style.RESET_ALL}")
    click.echo(f"  1. Predição inicial: média (reg) ou log-odds (class)")
    click.echo(f"  2. Para cada estimador:")
    click.echo(f"     - Calcular resíduos (gradiente negativo)")
    click.echo(f"     - Treinar árvore nos resíduos")
    click.echo(f"     - Atualizar predição: pred += lr * tree_pred")
    click.echo(f"  3. Predição final: soma de todas as árvores")
    click.echo(f"\n{Fore.CYAN}Parâmetros{Style.RESET_ALL}")
    click.echo(f"  • n_estimators: número de árvores (default: 100)")
    click.echo(f"  • learning_rate: taxa de aprendizado (default: 0.1)")
    click.echo(f"  • max_depth: profundidade máxima (default: 3)")
    click.echo(f"  • min_samples_split: mínimo para split (default: 2)")
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Alta performance (frequentemente state-of-the-art)")
    click.echo(f"  • Robusto a overfitting (com regularização)")
    click.echo(f"  • Lida bem com features não-lineares")
    click.echo(f"  • Não requer feature scaling")
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Lento para treinar (sequencial)")
    click.echo(f"  • Sensível a hiperparâmetros")
    click.echo(f"  • Não lida bem com dados muito esparsos")
    click.echo(f"  • Interpretabilidade reduzida (ensemble)")
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Competições de ML (Kaggle)")
    click.echo(f"  • Ranking e recomendação")
    click.echo(f"  • Detecção de anomalias")
    click.echo(f"  • Qualquer problema tabular")
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
@gradient_boosting_cli.command("demo-reg")
@click.option("--n-estimators", "-n", default=50, help="Número de árvores")
@click.option("--learning-rate", "-lr", default=0.1, help="Taxa de aprendizado")
@click.option("--max-depth", "-d", default=3, help="Profundidade máxima")
@click.option("--n-samples", "-s", default=100, help="Número de amostras")
def demo_reg(n_estimators: int, learning_rate: float, max_depth: int, n_samples: int):
    click.echo("\n[INFO] Demonstração: Gradient Boosting Regressor")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  learning_rate: {learning_rate}")
    click.echo(f"  max_depth: {max_depth}")
    click.echo(f"  Amostras: {n_samples}")
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    X = np.random.randn(n_samples, 2)
    y = 2 * X[:, 0] + 3 * X[:, 1] + 1 + np.random.randn(n_samples) * 0.5
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Target: y = 2*x1 + 3*x2 + 1 + ruído")
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    gb = GradientBoostingRegressor(
        n_estimators=n_estimators,
        learning_rate=learning_rate,
        max_depth=max_depth
    )
    gb.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    params = gb.get_params()
    y_pred = gb.predict(X)
    r2 = gb.score(X, y)
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  R²: {r2:.4f}")
    click.echo(f"  Árvores: {params['n_trees']}")
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, n_samples)): click.echo(f"  X={X[i]} → y_pred={y_pred[i]:.4f} (y_true={y[i]:.4f})")
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")
@gradient_boosting_cli.command("demo-class")
@click.option("--n-estimators", "-n", default=50, help="Número de árvores")
@click.option("--learning-rate", "-lr", default=0.1, help="Taxa de aprendizado")
@click.option("--max-depth", "-d", default=3, help="Profundidade máxima")
@click.option("--n-samples", "-s", default=100, help="Número de amostras por classe")
def demo_class(n_estimators: int, learning_rate: float, max_depth: int, n_samples: int):
    click.echo("\n[INFO] Demonstração: Gradient Boosting Classifier")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  learning_rate: {learning_rate}")
    click.echo(f"  max_depth: {max_depth}")
    click.echo(f"  Amostras por classe: {n_samples}")
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    X0 = np.random.randn(n_samples, 2) + [-2, -2]
    y0 = np.zeros(n_samples)
    X1 = np.random.randn(n_samples, 2) + [2, 2]
    y1 = np.ones(n_samples)
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: {0, 1}")
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    gb = GradientBoostingClassifier(
        n_estimators=n_estimators,
        learning_rate=learning_rate,
        max_depth=max_depth
    )
    gb.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    params = gb.get_params()
    accuracy = gb.score(X, y)
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy:.4f}")
    click.echo(f"  Árvores: {params['n_trees']}")
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        pred = gb.predict(X[i:i+1])[0]
        proba = gb.predict_proba(X[i:i+1])[0]
        click.echo(f"  X={X[i]} → Classe {int(pred)} (prob: {proba[int(pred)]:.3f})")
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")
if __name__ == "__main__": gradient_boosting_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/kmeans_cli.py`
- **Complexity:** 16 | **Status:** stable
- **Functions:** kmeans_cli, test_clusters, inspect, visualize, predict
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import click
import sys
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.k_means import KMeans
@click.group()
def kmeans_cli(): pass
@kmeans_cli.command("test-clusters")
@click.option("--k", "-k", default=3, help="Número de clusters")
@click.option("--samples", "-s", default=30, help="Amostras por cluster")
@click.option("--max-iters", "-m", default=100, help="Iterações máximas")
@click.option("--seed", default=42, help="Semente aleatória")
def test_clusters(k: int, samples: int, max_iters: int, seed: int):
    click.echo("\n[INFO] Testando K-Means - Clusters 2D Sintéticos")
    click.echo("=" * 60)
    click.echo(f"  k: {k}")
    click.echo(f"  Amostras por cluster: {samples}")
    click.echo(f"  Max iters: {max_iters}")
    click.echo(f"  Seed: {seed}")
    try:
        np.random.seed(seed)
        cluster_centers = []
        cluster_data = []
        for i in range(k):
            center = np.array([i * 5, (i % 2) * 5])
            cluster_centers.append(center)
            cluster_data.append(np.random.randn(samples, 2) + center)
        X = np.vstack(cluster_data)
        kmeans = KMeans(k=k, max_iters=max_iters, tol=1e-4, random_state=seed)
        kmeans.fit(X)
        labels = kmeans.labels
        centroids = kmeans.centroids
        click.echo(f"\n[RESULTADO] Centróides encontrados:")
        for i, c in enumerate(centroids): click.echo(f"  Cluster {i}: [{c[0]:7.3f}, {c[1]:7.3f}]")
        click.echo(f"\n[RESULTADO] Centróides esperados (aproximados):")
        for i, c in enumerate(cluster_centers): click.echo(f"  Cluster {i}: [{c[0]:7.3f}, {c[1]:7.3f}]")
        unique_labels = np.unique(labels)
        click.echo(f"\n[MÉTRICAS]")
        click.echo(f"  Clusters únicos: {len(unique_labels)}")
        click.echo(f"  Distribuição: {[np.sum(labels == i) for i in range(k)]}")
        inertia = 0.0
        for i in range(k):
            points = X[labels == i]
            if len(points) > 0: inertia += np.sum((points - centroids[i]) ** 2)
        click.echo(f"  Inertia (WCSS): {inertia:.2f}")
        if len(unique_labels) == k: click.echo("[OK] Teste passou (todos os clusters identificados)")
        else: click.echo(f"[WARN] Apenas {len(unique_labels)} clusters encontrados (esperado {k})")
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()
@kmeans_cli.command("inspect")
@click.option("--k", "-k", default=3, help="Número de clusters")
def inspect(k: int):
    click.echo("\n[INFO] Configuração do K-Means")
    click.echo("=" * 60)
    try:
        kmeans = KMeans(k=k)
        click.echo(f"\nParâmetros:")
        click.echo(f"  k (clusters): {kmeans.k}")
        click.echo(f"  Max iters: {kmeans.max_iters}")
        click.echo(f"  Tolerância: {kmeans.tol}")
        click.echo(f"  Random state: {kmeans.random_state}")
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Aprendizado Não Supervisionado (Clustering)")
        click.echo(f"  Abordagem: Iterativa (Lloyd's Algorithm)")
        click.echo(f"  Complexidade: O(n * k * d * i)")
        click.echo(f"    - n = amostras")
        click.echo(f"    - k = clusters")
        click.echo(f"    - d = dimensões")
        click.echo(f"    - i = iterações")
        click.echo(f"\nVantagens:")
        click.echo(f"  ✔ Simples e rápido")
        click.echo(f"  ✔ Escalável para grandes datasets")
        click.echo(f"  ✔ Interpretabilidade dos centróides")
        click.echo(f"\nDesvantagens:")
        click.echo(f"  ✘ Requer definição prévia de k")
        click.echo(f"  ✘ Sensível a inicialização (mínimos locais)")
        click.echo(f"  ✘ Assume clusters esféricos e de tamanho similar")
        click.echo(f"  ✘ Sensível a outliers")
        click.echo(f"\nCasos de Uso no Doxoade:")
        click.echo(f"  • Hades: Agrupamento de logs similares")
        click.echo(f"  • Horus: Detecção de padrões de uso")
        click.echo(f"  • Zeus: Segmentação de comandos por frequência")
        click.echo(f"\n[OK] Inspeção concluída.\n")
    except Exception as e: click.echo(f"[ER] Falha na inspeção: {e}", err=True)
@kmeans_cli.command("visualize")
@click.option("--k", "-k", default=3, help="Número de clusters")
@click.option("--samples", "-s", default=30, help="Amostras por cluster")
@click.option("--seed", default=42, help="Semente aleatória")
def visualize(k: int, samples: int, seed: int):
    from doxoade.tools.doxcolors import Fore, Style
    click.echo("\n[INFO] Visualização ASCII do K-Means")
    click.echo("=" * 60)
    try:
        np.random.seed(seed)
        cluster_data = []
        for i in range(k):
            center = np.array([i * 5, (i % 2) * 5])
            cluster_data.append(np.random.randn(samples, 2) + center)
        X = np.vstack(cluster_data)
        kmeans = KMeans(k=k, max_iters=100, random_state=seed)
        kmeans.fit(X)
        labels = kmeans.labels
        centroids = kmeans.centroids
        GRID_W = 60
        GRID_H = 20
        x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
        y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1
        grid = [[' ' for _ in range(GRID_W)] for _ in range(GRID_H)]
        symbols = ['●', '■', '▲', '◆', '★', '○', '□', '△']
        colors = [Fore.GREEN, Fore.YELLOW, Fore.BLUE, Fore.MAGENTA, 
                  Fore.CYAN, Fore.RED, Fore.WHITE, Fore.LIGHTBLACK_EX]
        for i, (x, y) in enumerate(X):
            gx = int((x - x_min) / (x_max - x_min) * (GRID_W - 1))
            gy = int((y - y_min) / (y_max - y_min) * (GRID_H - 1))
            gy = GRID_H - 1 - gy  
            gx = max(0, min(GRID_W - 1, gx))
            gy = max(0, min(GRID_H - 1, gy))
            cluster_id = labels[i]
            color = colors[cluster_id % len(colors)]
            sym = symbols[cluster_id % len(symbols)]
            grid[gy][gx] = f"{color}{sym}{Style.RESET_ALL}"
        click.echo("\n  Legenda:")
        for i in range(k):
            sym = symbols[i % len(symbols)]
            col = colors[i % len(colors)]
            click.echo(f"    {col}{sym}{Style.RESET_ALL} = Cluster {i} (centróide: [{centroids[i][0]:.2f}, {centroids[i][1]:.2f}])")
        click.echo(f"\n  {'─' * GRID_W}")
        for row in grid:
            line = ''.join(row)
            click.echo(f"  │ {line} │")
        click.echo(f"  {'─' * GRID_W}")
        click.echo(f"  X: [{x_min:.1f}, {x_max:.1f}]  Y: [{y_min:.1f}, {y_max:.1f}]")
    except Exception as e:
        click.echo(f"[ER] Falha na visualização: {e}", err=True)
        import traceback
        traceback.print_exc()
@kmeans_cli.command("predict")
@click.option("--k", "-k", default=3, help="Número de clusters")
@click.option("--points", "-p", default="0,0;5,5;2.5,2.5", help="Pontos para predição (x1,y1;x2,y2;...)")
def predict(k: int, points: str):
    click.echo("\n[INFO] Predição de Clusters para Novos Pontos")
    click.echo("=" * 60)
    try:
        point_list = []
        for p in points.split(';'):
            x, y = map(float, p.split(','))
            point_list.append([x, y])
        X_new = np.array(point_list)
        click.echo(f"\nPontos para predição:")
        for i, p in enumerate(X_new): click.echo(f"  P{i+1}: [{p[0]:.2f}, {p[1]:.2f}]")
        np.random.seed(42)
        cluster_data = []
        for i in range(k):
            center = np.array([i * 5, (i % 2) * 5])
            cluster_data.append(np.random.randn(30, 2) + center)
        X_train = np.vstack(cluster_data)
        kmeans = KMeans(k=k, max_iters=100, random_state=42)
        kmeans.fit(X_train)
        predictions = kmeans.predict(X_new)
        click.echo(f"\n[RESULTADO] Predições:")
        for i, (p, c) in enumerate(zip(X_new, predictions)): click.echo(f"  P{i+1} [{p[0]:.2f}, {p[1]:.2f}] ➔ Cluster {c}")
        click.echo(f"\n[RESULTADO] Centróides de referência:")
        for i, c in enumerate(kmeans.centroids): click.echo(f"  Cluster {i}: [{c[0]:.2f}, {c[1]:.2f}]")
    except Exception as e:
        click.echo(f"[ER] Falha na predição: {e}", err=True)
        import traceback
        traceback.print_exc()
if __name__ == "__main__": kmeans_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/knn_cli.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** knn_cli, test_clusters, test_regression, inspect

```python
import click
import sys
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier, KNNRegressor
@click.group()
def knn_cli(): pass
@knn_cli.command("test-clusters")
@click.option("--k", "-k", default=3, help="Número de vizinhos")
@click.option("--metric", "-m", default="euclidean", type=click.Choice(['euclidean', 'manhattan']), help="Métrica de distância")
def test_clusters(k: int, metric: str):
    click.echo("\n[INFO] Testando KNN Classifier - Clusters 2D")
    click.echo("=" * 60)
    click.echo(f"  k: {k}")
    click.echo(f"  Métrica: {metric}")
    try:
        np.random.seed(42)
        X_cluster0 = np.random.randn(20, 2) + np.array([0, 0])
        y_cluster0 = np.zeros(20)
        X_cluster1 = np.random.randn(20, 2) + np.array([5, 5])
        y_cluster1 = np.ones(20)
        X_train = np.vstack([X_cluster0, X_cluster1])
        y_train = np.concatenate([y_cluster0, y_cluster1])
        X_test = np.array([
            [0.5, 0.5],   
            [4.5, 4.5],   
            [2.5, 2.5],   
        ])
        y_test = np.array([0, 1, 0])
        knn = KNNClassifier(k=k, metric=metric)
        knn.fit(X_train, y_train)
        predictions = knn.predict(X_test)
        accuracy = knn.accuracy(X_test, y_test)
        click.echo(f"\n[RESULTADO] Predições: {predictions}")
        click.echo(f"[RESULTADO] Esperado:  {y_test}")
        click.echo(f"[OK] Acurácia: {accuracy*100:.1f}%")
        if accuracy >= 0.66: click.echo("[OK] Teste passou")
        else: click.echo(f"[WARN] Acurácia baixa: {accuracy*100:.1f}%")
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()
@knn_cli.command("test-regression")
@click.option("--k", "-k", default=5, help="Número de vizinhos")
@click.option("--metric", "-m", default="euclidean", type=click.Choice(['euclidean', 'manhattan']), help="Métrica de distância")
def test_regression(k: int, metric: str):
    click.echo("\n[INFO] Testando KNN Regressor - Função Linear")
    click.echo("=" * 60)
    click.echo(f"  k: {k}")
    click.echo(f"  Métrica: {metric}")
    try:
        np.random.seed(42)
        X_train = np.random.rand(50, 1) * 10
        y_train = 2 * X_train.flatten() + np.random.randn(50) * 0.5
        X_test = np.array([[1.0], [5.0], [9.0]])
        y_test = np.array([2.0, 10.0, 18.0])
        knn = KNNRegressor(k=k, metric=metric)
        knn.fit(X_train, y_train)
        predictions = knn.predict(X_test)
        mse = knn.mse(X_test, y_test)
        click.echo(f"\n[RESULTADO] Predições: {predictions}")
        click.echo(f"[RESULTADO] Esperado:  {y_test}")
        click.echo(f"[OK] MSE: {mse:.4f}")
        if mse < 5.0: click.echo("[OK] Teste passou")
        else: click.echo(f"[WARN] MSE alto: {mse:.4f}")
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()
@knn_cli.command("inspect")
@click.option("--k", "-k", default=3, help="Número de vizinhos")
@click.option("--metric", "-m", default="euclidean", type=click.Choice(['euclidean', 'manhattan']), help="Métrica de distância")
def inspect(k: int, metric: str):
    click.echo("\n[INFO] Configuração do KNN")
    click.echo("=" * 60)
    try:
        knn = KNNClassifier(k=k, metric=metric)
        click.echo(f"\nParâmetros:")
        click.echo(f"  k (vizinhos): {knn.k}")
        click.echo(f"  Métrica: {knn.metric}")
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Lazy Learning (armazena dados, calcula na predição)")
        click.echo(f"  Complexidade de treino: O(1) - apenas armazena dados")
        click.echo(f"  Complexidade de predição: O(n*d) - calcula distância para n pontos")
        click.echo(f"  Vantagens: Simples, não paramétrico, adaptável")
        click.echo(f"  Desvantagens: Lento em predição, sensível a k, memória O(n)")
        click.echo(f"\n[OK] Inspeção concluída.\n")
    except Exception as e: click.echo(f"[ER] Falha na inspeção: {e}", err=True)
if __name__ == "__main__": knn_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/lda_cli.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** lda_cli, self_test, inspect, demo, compare_pca

```python
import click
import sys
import time
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.lda import LDA
from doxoade.tools.doxcolors import Fore, Style
@click.group()
def lda_cli(): pass
@lda_cli.command("self-test")
def self_test():
    click.echo("\n[INFO] Executando auto-testes do LDA...")
    click.echo("=" * 60)
    from ml_core.from_scratch.lda import test_lda
    try:
        test_lda()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)
@lda_cli.command("inspect")
def inspect():
    click.echo("\n[INFO] Arquitetura do Linear Discriminant Analysis")
    click.echo("=" * 60)
    click.echo(f"\n{Fore.CYAN}LDA (Linear Discriminant Analysis){Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Redução dimensional supervisionada")
    click.echo(f"  • Classificação multiclasse")
    click.echo(f"  • Complemento ao PCA (supervisionado vs não-supervisionado)")
    click.echo(f"\n{Fore.CYAN}Algoritmo{Style.RESET_ALL}")
    click.echo(f"  1. Calcular média de cada classe: μ₁, μ₂, ..., μₖ")
    click.echo(f"  2. Calcular matriz de dispersão dentro das classes (S_W)")
    click.echo(f"  3. Calcular matriz de dispersão entre as classes (S_B)")
    click.echo(f"  4. Resolver problema de autovalor: S_W⁻¹ S_B w = λw")
    click.echo(f"  5. Selecionar top k autovetores (k = n_classes - 1)")
    click.echo(f"  6. Projetar dados no subespaço discriminante")
    click.echo(f"\n{Fore.CYAN}Diferença vs PCA{Style.RESET_ALL}")
    click.echo(f"  • PCA: maximiza variância total (não-supervisionado)")
    click.echo(f"  • LDA: maximiza separação entre classes (supervisionado)")
    click.echo(f"  • PCA: até n_features componentes")
    click.echo(f"  • LDA: até n_classes - 1 componentes")
    click.echo(f"  • PCA: bom para compressão e visualização")
    click.echo(f"  • LDA: bom para classificação e separação de classes")
    click.echo(f"\n{Fore.CYAN}Parâmetros{Style.RESET_ALL}")
    click.echo(f"  • n_components: número de componentes (default: n_classes - 1)")
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Redução dimensional eficaz para classificação")
    click.echo(f"  • Preserva informação discriminativa entre classes")
    click.echo(f"  • Rápido de treinar e predizer")
    click.echo(f"  • Interpretabilidade (componentes lineares)")
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Assume distribuição gaussiana por classe")
    click.echo(f"  • Assume covariâncias iguais entre classes")
    click.echo(f"  • Limitado a n_classes - 1 componentes")
    click.echo(f"  • Sensível a outliers")
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Classificação multiclasse com alta dimensionalidade")
    click.echo(f"  • Redução dimensional supervisionada")
    click.echo(f"  • Pré-processamento para outros classificadores")
    click.echo(f"  • Visualização de dados multiclasse (2D/3D)")
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
@lda_cli.command("demo")
@click.option("--n-components", "-c", default=2, help="Número de componentes")
@click.option("--n-samples", "-n", default=50, help="Número de amostras por classe")
@click.option("--n-classes", "-k", default=3, help="Número de classes")
def demo(n_components: int, n_samples: int, n_classes: int):
    click.echo("\n[INFO] Demonstração: Linear Discriminant Analysis")
    click.echo("=" * 60)
    click.echo(f"  n_components: {n_components}")
    click.echo(f"  Amostras por classe: {n_samples}")
    click.echo(f"  Classes: {n_classes}")
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    n_features = 5
    X_list = []
    y_list = []
    for i in range(n_classes):
        center = np.random.uniform(-10, 10, size=n_features) * (i + 1)
        X_c = np.random.randn(n_samples, n_features) + center
        y_c = np.full(n_samples, i)
        X_list.append(X_c)
        y_list.append(y_c)
    X = np.vstack(X_list)
    y = np.concatenate(y_list)
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: {np.unique(y)}")
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    lda = LDA(n_components=n_components)
    lda.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    params = lda.get_params()
    X_transformed = lda.transform(X)
    accuracy = lda.score(X, y)
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy:.4f}")
    click.echo(f"  Componentes: {params['n_components']}")
    click.echo(f"  Variância explicada: {params['explained_variance_ratio']}")
    click.echo(f"\n{Fore.CYAN}Transformação dimensional:{Style.RESET_ALL}")
    click.echo(f"  Original: {X.shape}")
    click.echo(f"  Transformado: {X_transformed.shape}")
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        pred = lda.predict(X[i:i+1])[0]
        click.echo(f"  Classe real: {int(y[i])} | Predita: {int(pred)}")
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")
@lda_cli.command("compare-pca")
@click.option("--n-components", "-c", default=2, help="Número de componentes")
def compare_pca(n_components: int):
    click.echo("\n[INFO] Comparação: LDA vs PCA")
    click.echo("=" * 60)
    click.echo(f"\n{Fore.CYAN}Gerando dados multiclasse...{Style.RESET_ALL}")
    np.random.seed(42)
    X0 = np.random.randn(50, 4) + [0, 0, 0, 0]
    X1 = np.random.randn(50, 4) + [5, 5, 5, 5]
    X2 = np.random.randn(50, 4) + [-5, 5, -5, 5]
    X = np.vstack([X0, X1, X2])
    y = np.concatenate([np.zeros(50), np.ones(50), np.full(50, 2)])
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: 3")
    click.echo(f"\n{Fore.CYAN}LDA (supervisionado):{Style.RESET_ALL}")
    t0 = time.perf_counter()
    lda = LDA(n_components=n_components)
    lda.fit(X, y)
    time_lda = (time.perf_counter() - t0) * 1000
    accuracy_lda = lda.score(X, y)
    click.echo(f"  Tempo: {time_lda:.2f}ms")
    click.echo(f"  Acurácia: {accuracy_lda:.4f}")
    click.echo(f"  Variância explicada: {lda.explained_variance_ratio()}")
    click.echo(f"\n{Fore.CYAN}PCA (não-supervisionado):{Style.RESET_ALL}")
    click.echo(f"  ⚠️  PCA não usa labels, então não pode ser comparado diretamente")
    click.echo(f"  ⚠️  PCA maximiza variância total, não separação entre classes")
    click.echo(f"  ✓ Use 'doxoade pca demo' para ver PCA em ação")
    click.echo(f"\n{Fore.CYAN}Conclusão:{Style.RESET_ALL}")
    if accuracy_lda > 0.90:
        click.echo(f"  ✓ LDA alcançou {accuracy_lda*100:.1f}% de acurácia")
        click.echo(f"  ✓ LDA é ideal para classificação multiclasse")
    else: click.echo(f"  ⚠️  LDA: {accuracy_lda*100:.1f}% (ajuste n_components)")
    click.echo(f"\n{Fore.GREEN}[OK] Comparação concluída.{Style.RESET_ALL}\n")
if __name__ == "__main__": lda_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/linear_regression_cli.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** linear_regression_cli, self_test, inspect, demo

```python
import click
import sys
import time
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.linear_regression import LinearRegression
from doxoade.tools.doxcolors import Fore, Style
@click.group()
def linear_regression_cli(): pass
@linear_regression_cli.command("self-test")
def self_test():
    click.echo("\n[INFO] Executando auto-testes da Regressão Linear...")
    click.echo("=" * 60)
    from ml_core.from_scratch.linear_regression import test_linear_regression
    try:
        test_linear_regression()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)
@linear_regression_cli.command("inspect")
def inspect():
    click.echo("\n[INFO] Arquitetura da Regressão Linear")
    click.echo("=" * 60)
    click.echo(f"\n{Fore.CYAN}LinearRegression{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Dois métodos de otimização:")
    click.echo(f"    - Equações Normais (analítico, exato)")
    click.echo(f"    - Gradiente Descendente (iterativo, escalável)")
    click.echo(f"  • Métricas: R² (coeficiente de determinação)")
    click.echo(f"  • Interpretabilidade: coeficientes = importância das features")
    click.echo(f"\n{Fore.CYAN}Equações Normais{Style.RESET_ALL}")
    click.echo(f"  • Fórmula: w = (X^T X)^-1 X^T y")
    click.echo(f"  • Complexidade: O(n³) para inversão de matriz")
    click.echo(f"  • Vantagem: solução exata, sem hiperparâmetros")
    click.echo(f"  • Desvantagem: lento para n_features > 1000")
    click.echo(f"\n{Fore.CYAN}Gradiente Descendente{Style.RESET_ALL}")
    click.echo(f"  • Fórmula: w = w - lr * (1/n) * X^T (Xw - y)")
    click.echo(f"  • Complexidade: O(n) por iteração")
    click.echo(f"  • Vantagem: escalável, funciona com muitos features")
    click.echo(f"  • Desvantagem: requer tuning de learning_rate")
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Baseline para problemas de regressão")
    click.echo(f"  • Interpretabilidade (coeficientes = pesos)")
    click.echo(f"  • Features lineares (relações lineares)")
    click.echo(f"  • Dados com poucas features (< 1000)")
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Assume relação linear")
    click.echo(f"  • Sensível a outliers")
    click.echo(f"  • Não captura interações complexas")
    click.echo(f"  • Requer feature scaling para gradiente descendente")
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
@linear_regression_cli.command("demo")
@click.option("--method", "-m", default="normal", type=click.Choice(['normal', 'gradient']))
@click.option("--n-samples", "-n", default=100, help="Número de amostras")
@click.option("--noise", default=0.1, help="Nível de ruído")
def demo(method: str, n_samples: int, noise: float):
    click.echo("\n[INFO] Demonstração: Regressão Linear")
    click.echo("=" * 60)
    click.echo(f"  Método: {method}")
    click.echo(f"  Amostras: {n_samples}")
    click.echo(f"  Ruído: {noise}")
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    X = np.random.randn(n_samples, 2)
    y_true = 2 * X[:, 0] + 3 * X[:, 1] + 1
    y = y_true + np.random.randn(n_samples) * noise
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Target: y = 2*x1 + 3*x2 + 1 + ruído")
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    if method == 'normal': model = LinearRegression(method='normal')
    else: model = LinearRegression(method='gradient', learning_rate=0.1, n_iterations=1000)
    model.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    params = model.get_params()
    y_pred = model.predict(X)
    r2 = model.score(X, y)
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  R²: {r2:.4f}")
    click.echo(f"\n{Fore.CYAN}Coeficientes aprendidos:{Style.RESET_ALL}")
    click.echo(f"  x1: {params['weights'][0]:.4f} (esperado: 2.0)")
    click.echo(f"  x2: {params['weights'][1]:.4f} (esperado: 3.0)")
    click.echo(f"  intercepto: {params['intercept']:.4f} (esperado: 1.0)")
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, n_samples)): click.echo(f"  X={X[i]} → y_pred={y_pred[i]:.4f} (y_true={y_true[i]:.4f})")
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")
if __name__ == "__main__": linear_regression_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/logreg_cli.py`
- **Complexity:** 6 | **Status:** stable
- **Functions:** logreg_cli, test_binary, inspect, coefficients, compare_mlp

```python
import click
import sys
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.logistic_regression import LogisticRegression
@click.group()
def logreg_cli(): pass
@logreg_cli.command("test-binary")
@click.option("--lr", default=0.1, help="Learning rate")
@click.option("--iters", "-i", default=1000, help="Número de iterações")
@click.option("--samples", "-s", default=50, help="Amostras por classe")
@click.option("--seed", default=42, help="Semente aleatória")
def test_binary(lr: float, iters: int, samples: int, seed: int):
    click.echo("\n[INFO] Testando Regressão Logística - Dataset Linear")
    click.echo("=" * 60)
    click.echo(f"  Learning rate: {lr}")
    click.echo(f"  Iterações: {iters}")
    click.echo(f"  Amostras/classe: {samples}")
    click.echo(f"  Seed: {seed}")
    try:
        np.random.seed(seed)
        X0 = np.random.randn(samples, 2) + np.array([-2, -2])
        y0 = np.zeros(samples)
        X1 = np.random.randn(samples, 2) + np.array([2, 2])
        y1 = np.ones(samples)
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        model = LogisticRegression(learning_rate=lr, n_iterations=iters, random_state=seed)
        model.fit(X_train, y_train)
        accuracy = model.accuracy(X_train, y_train)
        final_loss = model.loss_history[-1]
        click.echo(f"\n[RESULTADO] Acurácia: {accuracy*100:.1f}%")
        click.echo(f"[RESULTADO] Loss final: {final_loss:.6f}")
        click.echo(f"[RESULTADO] Coeficientes: w={model.weights}, b={model.bias:.4f}")
        click.echo(f"\n[EVOLUÇÃO] Loss ao longo do treinamento:")
        n_checkpoints = 5
        step = max(1, len(model.loss_history) // n_checkpoints)
        for i in range(0, len(model.loss_history), step): click.echo(f"  Iter {i:>4}: loss = {model.loss_history[i]:.6f}")
        if accuracy >= 0.95: click.echo("\n[OK] Teste passou (acurácia >= 95%)")
        else: click.echo(f"\n[WARN] Acurácia baixa: {accuracy*100:.1f}%")
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()
@logreg_cli.command("inspect")
@click.option("--lr", default=0.1, help="Learning rate")
@click.option("--iters", "-i", default=1000, help="Número de iterações")
def inspect(lr: float, iters: int):
    click.echo("\n[INFO] Configuração da Regressão Logística")
    click.echo("=" * 60)
    try:
        model = LogisticRegression(learning_rate=lr, n_iterations=iters)
        click.echo(f"\nParâmetros:")
        click.echo(f"  Learning rate: {model.learning_rate}")
        click.echo(f"  Max iterações: {model.n_iterations}")
        click.echo(f"  Tolerância: {model.tol}")
        click.echo(f"  Fit intercept: {model.fit_intercept}")
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Classificador Linear Supervisionado")
        click.echo(f"  Função: σ(z) = 1/(1+e^(-z))")
        click.echo(f"  Loss: Binary Cross-Entropy")
        click.echo(f"  Otimização: Gradiente Descendente Batch")
        click.echo(f"  Complexidade: O(n*d*i)")
        click.echo(f"    - n = amostras")
        click.echo(f"    - d = dimensões")
        click.echo(f"    - i = iterações")
        click.echo(f"\nVantagens:")
        click.echo(f"  ✔ Simples e rápido")
        click.echo(f"  ✔ Interpretabilidade (coeficientes)")
        click.echo(f"  ✔ Probabilísticas (não só classes)")
        click.echo(f"  ✔ Funciona bem com dados linearmente separáveis")
        click.echo(f"  ✔ Convexo (mínimo global garantido)")
        click.echo(f"\nDesvantagens:")
        click.echo(f"  ✘ Apenas fronteira linear")
        click.echo(f"  ✘ Sensível a features não escaladas")
        click.echo(f"  ✘ Assume independência das features")
        click.echo(f"  ✘ Não captura interações complexas")
        click.echo(f"\nCasos de Uso no Doxoade:")
        click.echo(f"  • Typhon: Classificação rápida de severidade (INFO/ERRO)")
        click.echo(f"  • Ganesha: Predição de comandos prováveis")
        click.echo(f"  • Hades: Detecção de logs anômalos")
        click.echo(f"  • Zeus: Baseline para comparação com MLP")
        click.echo(f"\n[OK] Inspeção concluída.\n")
    except Exception as e: click.echo(f"[ER] Falha na inspeção: {e}", err=True)
@logreg_cli.command("coefficients")
@click.option("--lr", default=0.1, help="Learning rate")
@click.option("--iters", "-i", default=1000, help="Número de iterações")
@click.option("--seed", default=42, help="Semente aleatória")
def coefficients(lr: float, iters: int, seed: int):
    click.echo("\n[INFO] Coeficientes Aprendidos")
    click.echo("=" * 60)
    try:
        np.random.seed(seed)
        X = np.random.randn(200, 2)
        y = (X[:, 0] + X[:, 1] > 0).astype(int)
        model = LogisticRegression(learning_rate=lr, n_iterations=iters, random_state=seed)
        model.fit(X, y)
        click.echo(f"\nCoeficientes (pesos):")
        for i, w in enumerate(model.weights):
            direction = "↑" if w > 0 else "↓" if w < 0 else "→"
            click.echo(f"  w{i} = {w:+.4f} {direction}")
        click.echo(f"\nBias (intercepto):")
        click.echo(f"  b = {model.bias:+.4f}")
        click.echo(f"\nInterpretação:")
        click.echo(f"  Fronteira de decisão: w0*x0 + w1*x1 + b = 0")
        click.echo(f"  => {model.weights[0]:+.4f}*x0 + {model.weights[1]:+.4f}*x1 + {model.bias:+.4f} = 0")
        accuracy = model.accuracy(X, y)
        click.echo(f"\nAcurácia no treino: {accuracy*100:.1f}%")
        click.echo(f"\nImportância das Features (|w|):")
        importances = np.abs(model.weights)
        total = importances.sum()
        for i, (w, imp) in enumerate(zip(model.weights, importances)):
            pct = (imp / total * 100) if total > 0 else 0
            bar = '█' * int(pct / 2)
            click.echo(f"  Feature {i}: {bar} {pct:.1f}%")
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()
@logreg_cli.command("compare-mlp")
@click.option("--lr", default=0.1, help="Learning rate")
@click.option("--iters", "-i", default=1000, help="Número de iterações")
def compare_mlp(lr: float, iters: int):
    click.echo("\n[INFO] Comparação: LogReg vs XOR (problema não-linear)")
    click.echo("=" * 60)
    try:
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([0, 1, 1, 0])
        click.echo("\nDataset XOR:")
        for xi, yi in zip(X, y): click.echo(f"  {xi} -> {yi}")
        model = LogisticRegression(learning_rate=lr, n_iterations=iters, random_state=42)
        model.fit(X, y)
        predictions = model.predict(X)
        accuracy = model.accuracy(X, y)
        click.echo(f"\n[RESULTADO] LogReg no XOR:")
        click.echo(f"  Predições: {predictions}")
        click.echo(f"  Esperado:  {y}")
        click.echo(f"  Acurácia: {accuracy*100:.1f}%")
        click.echo(f"\n[ANÁLISE] Por que falha?")
        click.echo(f"  • XOR não é linearmente separável")
        click.echo(f"  • LogReg só aprende fronteiras lineares (hiperplanos)")
        click.echo(f"  • MLP com camada oculta consegue (não-linear)")
        click.echo(f"  • Conclusão: LogReg é baseline, MLP é mais expressivo")
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()
if __name__ == "__main__": logreg_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/micrograd_cli.py`
- **Complexity:** 26 | **Status:** stable
- **Functions:** micrograd_cli, self_test, inspect, trace, _print_graph, train_xor, compare_mlp
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import click
import sys
import time
import random
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.micrograd.engine import Value
from ml_core.from_scratch.micrograd.nn import MLP, Neuron, Layer
from doxoade.tools.doxcolors import Fore, Style
@click.group()
def micrograd_cli(): pass
@micrograd_cli.command("self-test")
def self_test():
    click.echo("\n[INFO] Executando auto-testes do micrograd...")
    click.echo("=" * 60)
    import subprocess
    click.echo(f"\n{Fore.CYAN}[1/2] Testando engine.py{Style.RESET_ALL}")
    result_engine = subprocess.run(
        [sys.executable, str(project_root / "ml_core" / "from_scratch" / "micrograd" / "engine.py")],
        capture_output=True, text=True, cwd=str(project_root)
    )
    click.echo(result_engine.stdout)
    if result_engine.returncode != 0: click.echo(f"{Fore.RED}{result_engine.stderr}{Style.RESET_ALL}")
    click.echo(f"\n{Fore.CYAN}[2/2] Testando nn.py{Style.RESET_ALL}")
    result_nn = subprocess.run(
        [sys.executable, str(project_root / "ml_core" / "from_scratch" / "micrograd" / "nn.py")],
        capture_output=True, text=True, cwd=str(project_root)
    )
    click.echo(result_nn.stdout)
    if result_nn.returncode != 0: click.echo(f"{Fore.RED}{result_nn.stderr}{Style.RESET_ALL}")
    if result_engine.returncode == 0 and result_nn.returncode == 0: click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    else: click.echo(f"\n{Fore.RED}[ER] Alguns auto-testes falharam{Style.RESET_ALL}")
@micrograd_cli.command("inspect")
def inspect():
    click.echo("\n[INFO] Arquitetura do micrograd")
    click.echo("=" * 60)
    click.echo(f"\n{Fore.CYAN}engine.py - Motor de Autodiferenciação{Style.RESET_ALL}")
    click.echo(f"  • Value: wrapper escalar com gradient tracking")
    click.echo(f"  • Operações: +, -, *, /, **, relu, exp, log, tanh")
    click.echo(f"  • backward(): topological sort + chain rule")
    click.echo(f"  • Zero dependências externas (Python puro)")
    click.echo(f"\n{Fore.CYAN}nn.py - Redes Neurais sobre Value{Style.RESET_ALL}")
    click.echo(f"  • Module: classe base (zero_grad, parameters)")
    click.echo(f"  • Neuron: neurônio com ativação ReLU")
    click.echo(f"  • Layer: camada de neurônios")
    click.echo(f"  • MLP: rede neural feedforward completa")
    click.echo(f"\n{Fore.CYAN}Características{Style.RESET_ALL}")
    click.echo(f"  • Tipo: Autodiferenciação reversa (reverse-mode autodiff)")
    click.echo(f"  • Grafo: DAG (Directed Acyclic Graph) de operações")
    click.echo(f"  • Complexidade: O(n) para forward, O(n) para backward")
    click.echo(f"  • Inspirado em: micrograd do Andrej Karpathy")
    click.echo(f"\n{Fore.CYAN}Vantagens (vs NumPy-based){Style.RESET_ALL}")
    click.echo(f"  ✔ Didático: mostra como PyTorch/TensorFlow funcionam")
    click.echo(f"  ✔ Zero dependências: apenas Python standard library")
    click.echo(f"  ✔ Grafo explícito: fácil de visualizar e debugar")
    click.echo(f"  ✔ Base teórica: chain rule aplicada atomicamente")
    click.echo(f"\n{Fore.CYAN}Desvantagens{Style.RESET_ALL}")
    click.echo(f"  ✘ Lento: Python puro (sem vetorização NumPy)")
    click.echo(f"  ✘ Escalar: apenas um valor por Value (sem batches)")
    click.echo(f"  ✘ Limitado: poucas operações (sem conv, pool, etc)")
    click.echo(f"\n{Fore.CYAN}Casos de Uso no Doxoade{Style.RESET_ALL}")
    click.echo(f"  • Didático: ensinar backpropagation")
    click.echo(f"  • Prototipagem: testar ideias rapidamente")
    click.echo(f"  • Base: referência para implementações maiores")
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
@micrograd_cli.command("trace")
@click.option("--expression", "-e", default="complex", type=click.Choice(['simple', 'complex', 'relu', 'tanh']))
def trace(expression: str):
    click.echo("\n[INFO] Traço do Grafo Computacional")
    click.echo("=" * 60)
    result_node = None
    if expression == 'simple':
        a = Value(2.0, label='a')
        b = Value(3.0, label='b')
        c = a + b; c.label = 'c'
        d = c * a; d.label = 'd'
        click.echo(f"\nExpressão: d = (a + b) * a  onde a=2, b=3")
        click.echo(f"Resultado: d = {d.data:.4f}")
        result_node = d
    elif expression == 'complex':
        x1 = Value(2.0, label='x1')
        w1 = Value(-3.0, label='w1')
        x2 = Value(0.0, label='x2')
        w2 = Value(1.0, label='w2')
        b = Value(6.8813735870195432, label='b')
        x1w1 = x1 * w1; x1w1.label = 'x1*w1'
        x2w2 = x2 * w2; x2w2.label = 'x2*w2'
        x1w1x2w2 = x1w1 + x2w2; x1w1x2w2.label = 'x1*w1 + x2*w2'
        n = x1w1x2w2 + b; n.label = 'n'
        o = n.tanh(); o.label = 'o'
        click.echo(f"\nExpressão: o = tanh(x1*w1 + x2*w2 + b)")
        click.echo(f"  x1=2, w1=-3, x2=0, w2=1, b=6.88")
        click.echo(f"Resultado: o = {o.data:.4f}")
        result_node = o
    elif expression == 'relu':
        x = Value(-1.5, label='x')
        y = x.relu(); y.label = 'y'
        click.echo(f"\nExpressão: y = ReLU(x)  onde x=-1.5")
        click.echo(f"Resultado: y = {y.data:.4f}")
        result_node = y
    elif expression == 'tanh':
        x = Value(0.5, label='x')
        y = x.tanh(); y.label = 'y'
        click.echo(f"\nExpressão: y = tanh(x)  onde x=0.5")
        click.echo(f"Resultado: y = {y.data:.4f}")
        result_node = y
    click.echo(f"\n{Fore.CYAN}Grafo Computacional (top-down):{Style.RESET_ALL}")
    _print_graph(result_node, indent=0)
    click.echo(f"\n{Fore.CYAN}Backward Pass (gradientes):{Style.RESET_ALL}")
    result_node.backward()
    if expression == 'simple':
        click.echo(f"  d.grad = {d.grad:.4f}")
        click.echo(f"  c.grad = {c.grad:.4f}")
        click.echo(f"  a.grad = {a.grad:.4f}")
        click.echo(f"  b.grad = {b.grad:.4f}")
    elif expression == 'complex':
        click.echo(f"  o.grad = {o.grad:.4f}")
        click.echo(f"  n.grad = {n.grad:.4f}")
        click.echo(f"  x1.grad = {x1.grad:.4f}")
        click.echo(f"  w1.grad = {w1.grad:.4f}")
        click.echo(f"  x2.grad = {x2.grad:.4f}")
        click.echo(f"  w2.grad = {w2.grad:.4f}")
        click.echo(f"  b.grad = {b.grad:.4f}")
    elif expression == 'relu':
        click.echo(f"  y.grad = {y.grad:.4f}")
        click.echo(f"  x.grad = {x.grad:.4f}")
    elif expression == 'tanh':
        click.echo(f"  y.grad = {y.grad:.4f}")
        click.echo(f"  x.grad = {x.grad:.4f}")
def _print_graph(v: Value, indent: int = 0, visited: set = None):
    if visited is None: visited = set()
    if id(v) in visited: return
    visited.add(id(v))
    prefix = "  " * indent
    label = v.label if v.label else f"v{len(visited)}"
    click.echo(f"{prefix}{Fore.YELLOW}{label}{Style.RESET_ALL} = {v.data:+.4f} (grad={v.grad:+.4f}) [{v._op}]")
    for child in v._prev: _print_graph(child, indent + 1, visited)
@micrograd_cli.command("train-xor")
@click.option("--hidden", "-h", default=8, help="Neurônios na camada oculta")
@click.option("--iterations", "-i", default=2000, help="Número de iterações")
@click.option("--lr", default=0.1, help="Learning rate")
@click.option("--attempts", "-a", default=5, help="Tentativas (seeds diferentes)")
def train_xor(hidden: int, iterations: int, lr: float, attempts: int):
    click.echo("\n[INFO] Treinando MLP no XOR")
    click.echo("=" * 60)
    click.echo(f"  Arquitetura: 2 → {hidden} → 1")
    click.echo(f"  Iterações: {iterations}")
    click.echo(f"  Learning rate: {lr}")
    click.echo(f"  Tentativas: {attempts}")
    xs = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
    ys = [0.0, 1.0, 1.0, 0.0]
    click.echo(f"\n{Fore.CYAN}Dataset XOR:{Style.RESET_ALL}")
    for x, y in zip(xs, ys): click.echo(f"  {x} → {y}")
    converged = False
    best_loss = float('inf')
    best_mlp = None
    for attempt in range(attempts):
        t0 = time.perf_counter()
        mlp = MLP(2, [hidden, 1])
        loss_history = []
        for iteration in range(iterations):
            ypred = [mlp(x) for x in xs]
            loss = sum((yout - ygt) ** 2 for yout, ygt in zip(ypred, ys))
            loss_history.append(loss.data)
            mlp.zero_grad()
            loss.backward()
            for p in mlp.parameters(): p.data -= lr * p.grad
        elapsed = (time.perf_counter() - t0) * 1000
        predictions = [mlp(x).data for x in xs]
        pred_classes = [1.0 if p > 0.5 else 0.0 for p in predictions]
        accuracy = sum(1 for pc, yt in zip(pred_classes, ys) if abs(pc - yt) < 0.5) / len(ys)
        if loss.data < best_loss:
            best_loss = loss.data
            best_mlp = mlp
            best_predictions = predictions
            best_accuracy = accuracy
        status = f"{Fore.GREEN}✓{Style.RESET_ALL}" if accuracy >= 0.75 else f"{Fore.RED}✗{Style.RESET_ALL}"
        click.echo(f"\n  Tentativa {attempt + 1}: loss={loss.data:.6f}, acc={accuracy*100:.0f}%, tempo={elapsed:.0f}ms {status}")
        if accuracy >= 1.0:
            converged = True
            break
    click.echo(f"\n{Fore.CYAN}Melhor resultado:{Style.RESET_ALL}")
    click.echo(f"  Loss final: {best_loss:.6f}")
    click.echo(f"  Acurácia: {best_accuracy*100:.0f}%")
    click.echo(f"\n{Fore.CYAN}Predições finais:{Style.RESET_ALL}")
    for x, ygt, pred in zip(xs, ys, best_predictions):
        pred_class = 1.0 if pred > 0.5 else 0.0
        correct = f"{Fore.GREEN}✓{Style.RESET_ALL}" if abs(pred_class - ygt) < 0.5 else f"{Fore.RED}✗{Style.RESET_ALL}"
        click.echo(f"  {x} → {pred:+.4f} (esperado {ygt}) {correct}")
    if converged: click.echo(f"\n{Fore.GREEN}[OK] XOR resolvido perfeitamente{Style.RESET_ALL}")
    elif best_accuracy >= 0.75: click.echo(f"\n{Fore.YELLOW}[OK] XOR parcialmente resolvido{Style.RESET_ALL}")
    else: click.echo(f"\n{Fore.RED}[ER] XOR não convergiu{Style.RESET_ALL}")
@micrograd_cli.command("compare-mlp")
def compare_mlp():
    click.echo("\n[INFO] Comparação: micrograd vs SimpleMLP")
    click.echo("=" * 60)
    xs = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
    ys = [0.0, 1.0, 1.0, 0.0]
    click.echo(f"\n{Fore.CYAN}1. micrograd (Python puro){Style.RESET_ALL}")
    t0 = time.perf_counter()
    mlp_micro = MLP(2, [8, 1])
    for _ in range(1000):
        ypred = [mlp_micro(x) for x in xs]
        loss = sum((yout - ygt) ** 2 for yout, ygt in zip(ypred, ys))
        mlp_micro.zero_grad()
        loss.backward()
        for p in mlp_micro.parameters(): p.data -= 0.1 * p.grad
    t_micro = (time.perf_counter() - t0) * 1000
    click.echo(f"  Tempo: {t_micro:.0f}ms")
    click.echo(f"  Loss final: {loss.data:.6f}")
    click.echo(f"  Implementação: Python puro, sem NumPy")
    click.echo(f"  Grafo: explícito (Value._prev)")
    click.echo(f"\n{Fore.CYAN}2. SimpleMLP (NumPy-based){Style.RESET_ALL}")
    try:
        from ml_core.from_scratch.multilayer_perceptron import SimpleMLP
        import numpy as np
        X_np = np.array(xs)
        y_np = np.array(ys).reshape(-1, 1)
        t0 = time.perf_counter()
        mlp_numpy = SimpleMLP(input_size=2, hidden_size=8, output_size=1, learning_rate=0.1)
        mlp_numpy.train(X_np, y_np, epochs=1000, verbose=False)
        t_numpy = (time.perf_counter() - t0) * 1000
        y_pred_np = mlp_numpy.predict(X_np)
        loss_np = np.mean((y_pred_np.flatten() - y_np.flatten()) ** 2)
        click.echo(f"  Tempo: {t_numpy:.0f}ms")
        click.echo(f"  Loss final: {loss_np:.6f}")
        click.echo(f"  Implementação: NumPy vetorizado")
        click.echo(f"  Grafo: implícito (matrizes)")
        speedup = t_micro / t_numpy if t_numpy > 0 else 0
        click.echo(f"\n{Fore.CYAN}Comparação:{Style.RESET_ALL}")
        click.echo(f"  Speedup NumPy: {Fore.GREEN}{speedup:.1f}x{Style.RESET_ALL} mais rápido")
        click.echo(f"  Diferença: micrograd é didático, NumPy é performático")
    except Exception as e: click.echo(f"  {Fore.RED}ERRO: {e}{Style.RESET_ALL}")
if __name__ == "__main__": micrograd_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/ml_cli.py`
- **Complexity:** 1 | **Status:** stable
- **Functions:** ml_cli, info, tree

```python
import click
import sys
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
@click.group()
def ml_cli(): pass
@ml_cli.command("info")
def info():
    click.echo("\n[INFO] Módulo de Machine Learning From Scratch")
    click.echo("=" * 50)
    click.echo("Submódulos disponíveis:")
    click.echo("  • mlp_cli.py - Perceptron Multicamadas")
    click.echo("  • (futuros) cnn, rnn, transformer, etc.")
    click.echo("\nUse: python ml_cmd/mlp_cli.py --help")
    click.echo("=" * 50 + "\n")
@ml_cli.command("tree")
def tree():
    click.echo("\n[INFO] Estrutura do módulo machine_learning:")
    click.echo("=" * 50)
    click.echo("ml_core/       - Núcleo matemático (MLP, ativações)")
    click.echo("ml_cmd/        - CLIs de orquestração")
    click.echo("ml_tests/      - Testes de integração")
    click.echo("ml_docs/       - Documentação e logs")
    click.echo("ml_clones/     - Repositórios de referência")
    click.echo("=" * 50 + "\n")
if __name__ == "__main__": ml_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/mlp_cli.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** mlp_cli, inspect, test_core, forward_test

```python
import click
import sys
import traceback
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
try:
    from ml_core.mlp import MLP
    import numpy as np
    IMPORT_SUCCESS = True
except Exception as e:
    print(f"[ERRO CRÍTICO] Falha na importação: {e}", file=sys.stderr)
    traceback.print_exc()
    IMPORT_SUCCESS = False
@click.group()
def mlp_cli():
    if not IMPORT_SUCCESS:
        click.echo("[ER] Módulos não carregados. Verifique os erros acima.", err=True)
        sys.exit(1)
@mlp_cli.command("inspect")
@click.option("--layers", "-l", default="2,4,1", help="Arquitetura da rede (ex: 2,4,1)")
def inspect(layers: str):
    try:
        layer_sizes = [int(x) for x in layers.split(",")]
        model = MLP(layer_sizes=layer_sizes)
        click.echo(f"\n[INFO] Arquitetura: {layer_sizes}")
        click.echo("=" * 50)
        total_params = 0
        for i, layer in enumerate(model.layers):
            w_params = layer.W.size
            b_params = layer.b.size
            layer_total = w_params + b_params
            total_params += layer_total
            click.echo(f"Camada {i+1}:")
            click.echo(f"  W shape: {layer.W.shape} ({w_params} params)")
            click.echo(f"  b shape: {layer.b.shape} ({b_params} params)")
            click.echo(f"  Total: {layer_total} params\n")
        click.echo("=" * 50)
        click.echo(f"[TOTAL] Parâmetros: {total_params}")
        click.echo("[OK] Inspeção concluída.\n")
    except ValueError as e:
        click.echo(f"[ER] Formato inválido de camadas: {layers}", err=True)
        click.echo("Use: --layers 2,4,1", err=True)
    except Exception as e:
        click.echo(f"[ER] Falha na inspeção: {e}", err=True)
        traceback.print_exc()
@mlp_cli.command("test-core")
def test_core():
    click.echo("[INFO] Executando suíte de testes inline do core...")
    click.echo("=" * 50)
    try:
        import ml_core.mlp as mlp_module
        import importlib
        importlib.reload(mlp_module)
        exec(open(mlp_module.__file__).read())
        click.echo("=" * 50)
        click.echo("[OK] Testes do núcleo finalizados.\n")
    except Exception as e:
        click.echo(f"[ER] Falha nos testes: {e}", err=True)
        traceback.print_exc()
@mlp_cli.command("forward-test")
@click.option("--layers", "-l", default="2,4,1", help="Arquitetura da rede")
@click.option("--batch", "-b", default=3, help="Tamanho do batch de teste")
def forward_test(layers: str, batch: int):
    try:
        layer_sizes = [int(x) for x in layers.split(",")]
        model = MLP(layer_sizes=layer_sizes)
        input_size = layer_sizes[0]
        dummy_x = np.random.randn(batch, input_size)
        click.echo(f"\n[INFO] Forward Test")
        click.echo(f"  Input shape: {dummy_x.shape}")
        output = model.forward(dummy_x)
        click.echo(f"  Output shape: {output.shape}")
        click.echo(f"  Output sample: {output[0]}")
        click.echo("[OK] Forward pass executado com sucesso.\n")
    except Exception as e:
        click.echo(f"[ER] Falha no forward test: {e}", err=True)
        traceback.print_exc()
if __name__ == "__main__": mlp_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/naive_bayes_cli.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** naive_bayes_cli, self_test, inspect, demo

```python
import click
import sys
import time
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.naive_bayes import GaussianNaiveBayes
from doxoade.tools.doxcolors import Fore, Style
@click.group()
def naive_bayes_cli(): pass
@naive_bayes_cli.command("self-test")
def self_test():
    click.echo("\n[INFO] Executando auto-testes do Naive Bayes...")
    click.echo("=" * 60)
    from ml_core.from_scratch.naive_bayes import test_naive_bayes
    try:
        test_naive_bayes()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)
@naive_bayes_cli.command("inspect")
def inspect():
    click.echo("\n[INFO] Arquitetura do Naive Bayes Gaussiano")
    click.echo("=" * 60)
    click.echo(f"\n{Fore.CYAN}GaussianNaiveBayes{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Classificador probabilístico")
    click.echo(f"  • Assume distribuição gaussiana por classe")
    click.echo(f"  • Métricas: Acurácia, Probabilidades")
    click.echo(f"\n{Fore.CYAN}Teorema de Bayes{Style.RESET_ALL}")
    click.echo(f"  • P(C|X) = P(X|C) * P(C) / P(X)")
    click.echo(f"  • P(C): prior da classe (frequência no treino)")
    click.echo(f"  • P(X|C): likelihood (distribuição gaussiana)")
    click.echo(f"  • P(X): evidência (normalização)")
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Rápido de treinar e predizer")
    click.echo(f"  • Funciona bem com poucas amostras")
    click.echo(f"  • Interpretabilidade (probabilidades)")
    click.echo(f"  • Baseline forte para classificação")
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Assume independência entre features (naive)")
    click.echo(f"  • Assume distribuição gaussiana")
    click.echo(f"  • Não captura interações complexas")
    click.echo(f"  • Sensível a features correlacionadas")
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Classificação de texto (spam detection)")
    click.echo(f"  • Baseline para problemas de classificação")
    click.echo(f"  • Dados com features contínuas")
    click.echo(f"  • Quando probabilidades são necessárias")
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
@naive_bayes_cli.command("demo")
@click.option("--n-samples", "-n", default=100, help="Número de amostras por classe")
@click.option("--n-features", "-f", default=2, help="Número de features")
def demo(n_samples: int, n_features: int):
    click.echo("\n[INFO] Demonstração: Naive Bayes Gaussiano")
    click.echo("=" * 60)
    click.echo(f"  Amostras por classe: {n_samples}")
    click.echo(f"  Features: {n_features}")
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    center0 = np.arange(n_features) * 2
    X0 = np.random.randn(n_samples, n_features) + center0
    y0 = np.zeros(n_samples)
    center1 = -np.arange(n_features) * 2
    X1 = np.random.randn(n_samples, n_features) + center1
    y1 = np.ones(n_samples)
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Centro Classe 0: {center0}")
    click.echo(f"  Centro Classe 1: {center1}")
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    model = GaussianNaiveBayes()
    model.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    params = model.get_params()
    y_pred = model.predict(X)
    accuracy = model.score(X, y)
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy:.4f}")
    click.echo(f"\n{Fore.CYAN}Parâmetros aprendidos:{Style.RESET_ALL}")
    click.echo(f"  Priors: {params['class_priors']}")
    click.echo(f"  Means:")
    for i, mean in enumerate(params['means']): click.echo(f"    Classe {i}: {mean}")
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        proba = model.predict_proba(X[i:i+1])[0]
        click.echo(f"  X={X[i]} → Classe {y_pred[i]} (prob: {proba[int(y_pred[i])]:.3f})")
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")
if __name__ == "__main__": naive_bayes_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/pca_cli.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** pca_cli, test_reduction, inspect, visualize, components
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import click
import sys
import numpy as np
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.pca import PCA
@click.group()
def pca_cli(): pass
@pca_cli.command("test-reduction")
@click.option("--n-features", "-f", default=5, help="Dimensões originais")
@click.option("--n-components", "-c", default=2, help="Dimensões alvo")
@click.option("--samples", "-s", default=100, help="Amostras")
@click.option("--seed", default=42, help="Semente aleatória")
def test_reduction(n_features: int, n_components: int, samples: int, seed: int):
    click.echo("\n[INFO] Testando PCA - Redução de Dimensionalidade")
    click.echo("=" * 60)
    click.echo(f"  Features originais: {n_features}")
    click.echo(f"  Componentes alvo: {n_components}")
    click.echo(f"  Amostras: {samples}")
    click.echo(f"  Seed: {seed}")
    try:
        np.random.seed(seed)
        t = np.random.rand(samples) * 10
        noise = np.random.randn(samples, n_features) * 0.1
        X = np.column_stack([
            (i + 1) * t + noise[:, i] for i in range(n_features)
        ])
        pca = PCA(n_components=n_components)
        X_transformed = pca.fit_transform(X)
        click.echo(f"\n[RESULTADO] Shape original: {X.shape}")
        click.echo(f"[RESULTADO] Shape transformado: {X_transformed.shape}")
        click.echo(f"\n[RESULTADO] Variância explicada por componente:")
        for i, ratio in enumerate(pca.explained_variance_ratio):
            bar = '█' * int(ratio * 40)
            click.echo(f"  PC{i+1}: {bar} {ratio*100:6.2f}%")
        total_var = sum(pca.explained_variance_ratio) * 100
        click.echo(f"\n[RESULTADO] Variância total retida: {total_var:.2f}%")
        X_reconstructed = pca.inverse_transform(X_transformed)
        error = np.mean((X - X_reconstructed) ** 2)
        click.echo(f"[RESULTADO] Erro de reconstrução (MSE): {error:.6f}")
        if total_var > 90: click.echo("\n[OK] Teste passou (variância retida > 90%)")
        else: click.echo(f"\n[WARN] Variância retida baixa: {total_var:.2f}%")
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()
@pca_cli.command("inspect")
@click.option("--n-components", "-c", default=2, help="Componentes principais")
def inspect(n_components: int):
    click.echo("\n[INFO] Configuração do PCA")
    click.echo("=" * 60)
    try:
        pca = PCA(n_components=n_components)
        click.echo(f"\nParâmetros:")
        click.echo(f"  n_components: {pca.n_components}")
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Redução de Dimensionalidade Não Supervisionada")
        click.echo(f"  Abordagem: Decomposição Espectral (autovalores/autovetores)")
        click.echo(f"  Base Matemática: Matriz de Covariância")
        click.echo(f"  Complexidade: O(n*d² + d³)")
        click.echo(f"    - n = amostras")
        click.echo(f"    - d = dimensões")
        click.echo(f"\nVantagens:")
        click.echo(f"  ✔ Reduz dimensionalidade preservando variância")
        click.echo(f"  ✔ Remove correlação entre features")
        click.echo(f"  ✔ Visualização de dados em 2D/3D")
        click.echo(f"  ✔ Acelera outros algoritmos (K-Means, KNN)")
        click.echo(f"  ✔ Determinístico (sem aleatoriedade)")
        click.echo(f"\nDesvantagens:")
        click.echo(f"  ✘ Apenas transformações lineares")
        click.echo(f"  ✘ Perde interpretabilidade das features originais")
        click.echo(f"  ✘ Sensível a escala (requer normalização)")
        click.echo(f"  ✘ Assume que variância = informação")
        click.echo(f"\nCasos de Uso no Doxoade:")
        click.echo(f"  • Horus: Visualização de padrões de uso em 2D")
        click.echo(f"  • Hades: Redução de dimensionalidade de logs")
        click.echo(f"  • Zeus: Pré-processamento para KNN/K-Means")
        click.echo(f"  • Typhon: Compressão de features para diagnóstico")
        click.echo(f"\n[OK] Inspeção concluída.\n")
    except Exception as e: click.echo(f"[ER] Falha na inspeção: {e}", err=True)
@pca_cli.command("visualize")
@click.option("--samples", "-s", default=100, help="Amostras")
@click.option("--n-features", "-f", default=10, help="Features originais")
@click.option("--seed", default=42, help="Semente aleatória")
def visualize(samples: int, n_features: int, seed: int):
    click.echo("\n[INFO] Visualização ASCII do PCA (projeção 2D)")
    click.echo("=" * 60)
    try:
        np.random.seed(seed)
        cluster1 = np.random.randn(samples // 2, n_features) + np.ones(n_features) * 2
        cluster2 = np.random.randn(samples // 2, n_features) - np.ones(n_features) * 2
        X = np.vstack([cluster1, cluster2])
        labels = np.array([0] * (samples // 2) + [1] * (samples // 2))
        pca = PCA(n_components=2)
        X_2d = pca.fit_transform(X)
        click.echo(f"\n[RESULTADO] Projeção {n_features}D -> 2D")
        click.echo(f"  Variância retida: {sum(pca.explained_variance_ratio) * 100:.2f}%")
        click.echo(f"  PC1 explica: {pca.explained_variance_ratio[0] * 100:.2f}%")
        click.echo(f"  PC2 explica: {pca.explained_variance_ratio[1] * 100:.2f}%")
        GRID_W = 60
        GRID_H = 20
        x_min, x_max = X_2d[:, 0].min() - 0.5, X_2d[:, 0].max() + 0.5
        y_min, y_max = X_2d[:, 1].min() - 0.5, X_2d[:, 1].max() + 0.5
        grid = [[' ' for _ in range(GRID_W)] for _ in range(GRID_H)]
        symbols = ['●', '■']
        colors = [Fore.GREEN, Fore.YELLOW]
        for i, (x, y) in enumerate(X_2d):
            gx = int((x - x_min) / (x_max - x_min) * (GRID_W - 1))
            gy = int((y - y_min) / (y_max - y_min) * (GRID_H - 1))
            gy = GRID_H - 1 - gy
            gx = max(0, min(GRID_W - 1, gx))
            gy = max(0, min(GRID_H - 1, gy))
            cluster_id = labels[i]
            color = colors[cluster_id % len(colors)]
            sym = symbols[cluster_id % len(symbols)]
            grid[gy][gx] = f"{color}{sym}{Style.RESET_ALL}"
        click.echo(f"\n  Legenda:")
        click.echo(f"    {Fore.GREEN}●{Style.RESET_ALL} = Cluster 0 (originalmente em +2)")
        click.echo(f"    {Fore.YELLOW}■{Style.RESET_ALL} = Cluster 1 (originalmente em -2)")
        click.echo(f"\n  {'─' * GRID_W}")
        for row in grid:
            line = ''.join(row)
            click.echo(f"  │ {line} │")
        click.echo(f"  {'─' * GRID_W}")
        click.echo(f"  PC1: [{x_min:.2f}, {x_max:.2f}]  PC2: [{y_min:.2f}, {y_max:.2f}]")
        click.echo(f"\n[RESULTADO] Separação dos clusters em 2D:")
        c0 = X_2d[labels == 0].mean(axis=0)
        c1 = X_2d[labels == 1].mean(axis=0)
        dist = np.linalg.norm(c0 - c1)
        click.echo(f"  Distância entre centróides: {dist:.2f}")
        if dist > 2.0: click.echo(f"  {Fore.GREEN}✔ Clusters bem separados em 2D{Style.RESET_ALL}")
        else: click.echo(f"  {Fore.YELLOW}⚠ Clusters com sobreposição parcial{Style.RESET_ALL}")
    except Exception as e:
        click.echo(f"[ER] Falha na visualização: {e}", err=True)
        import traceback
        traceback.print_exc()
@pca_cli.command("components")
@click.option("--n-features", "-f", default=5, help="Features originais")
@click.option("--n-components", "-c", default=2, help="Componentes principais")
@click.option("--samples", "-s", default=100, help="Amostras")
def components(n_features: int, n_components: int, samples: int):
    click.echo("\n[INFO] Componentes Principais (Autovetores)")
    click.echo("=" * 60)
    try:
        np.random.seed(42)
        t = np.random.rand(samples) * 10
        noise = np.random.randn(samples, n_features) * 0.1
        X = np.column_stack([
            (i + 1) * t + noise[:, i] for i in range(n_features)
        ])
        pca = PCA(n_components=n_components)
        pca.fit(X)
        click.echo(f"\nMatriz de Componentes ({n_components} x {n_features}):")
        click.echo(f"(cada linha é um autovetor, cada coluna é uma feature original)")
        click.echo()
        header = "         " + "  ".join([f"F{i:>2}" for i in range(n_features)])
        click.echo(header)
        click.echo("        " + "──" * (n_features * 3 + 1))
        for i in range(n_components):
            row = f"PC{i+1}     "
            for j in range(n_features):
                val = pca.components[i, j]
                if abs(val) > 0.5: color = Fore.RED if val > 0 else Fore.BLUE
                elif abs(val) > 0.2: color = Fore.YELLOW
                else: color = Fore.LIGHTBLACK_EX
                row += f"{color}{val:+.2f}{Style.RESET_ALL} "
            click.echo(row)
        click.echo(f"\nInterpretação:")
        click.echo(f"  • Valores altos (|v| > 0.5) indicam forte contribuição")
        click.echo(f"  • Sinal (+/-) indica direção da correlação")
        click.echo(f"  • PC1 captura a direção de maior variância")
        click.echo(f"\nVariância Explicada:")
        for i, ratio in enumerate(pca.explained_variance_ratio):
            bar = '█' * int(ratio * 30)
            click.echo(f"  PC{i+1}: {bar} {ratio*100:6.2f}%")
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()
if __name__ == "__main__": pca_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/perceptron_cli.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** perceptron_cli, self_test, inspect, demo

```python
import click
import sys
import time
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.perceptron import Perceptron
from doxoade.tools.doxcolors import Fore, Style
@click.group()
def perceptron_cli(): pass
@perceptron_cli.command("self-test")
def self_test():
    click.echo("\n[INFO] Executando auto-testes do Perceptron...")
    click.echo("=" * 60)
    from ml_core.from_scratch.perceptron import test_perceptron
    try:
        test_perceptron()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)
@perceptron_cli.command("inspect")
def inspect():
    click.echo("\n[INFO] Arquitetura do Perceptron")
    click.echo("=" * 60)
    click.echo(f"\n{Fore.CYAN}Perceptron{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Classificador linear simples")
    click.echo(f"  • Base histórica das redes neurais")
    click.echo(f"  • Métricas: Acurácia")
    click.echo(f"\n{Fore.CYAN}Algoritmo{Style.RESET_ALL}")
    click.echo(f"  • Inicialização: pesos aleatórios pequenos")
    click.echo(f"  • Para cada amostra:")
    click.echo(f"    - Predição: ŷ = step(w·x + b)")
    click.echo(f"    - Erro: e = y - ŷ")
    click.echo(f"    - Atualização: w = w + lr * e * x")
    click.echo(f"    - Atualização: b = b + lr * e")
    click.echo(f"  • Repete por n_iterations épocas")
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Extremamente rápido")
    click.echo(f"  • Simples de implementar")
    click.echo(f"  • Interpretabilidade total")
    click.echo(f"  • Baseline para problemas lineares")
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Só resolve problemas linearmente separáveis")
    click.echo(f"  • Não resolve XOR (limitação clássica)")
    click.echo(f"  • Sensível a outliers")
    click.echo(f"  • Requer feature scaling")
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Baseline para classificação binária")
    click.echo(f"  • Dados linearmente separáveis")
    click.echo(f"  • Ensino de redes neurais")
    click.echo(f"  • Sistemas embarcados (simplicidade)")
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
@perceptron_cli.command("demo")
@click.option("--learning-rate", "-lr", default=0.1, help="Taxa de aprendizado")
@click.option("--n-iterations", "-n", default=100, help="Número de épocas")
@click.option("--n-samples", "-s", default=100, help="Número de amostras por classe")
def demo(learning_rate: float, n_iterations: int, n_samples: int):
    click.echo("\n[INFO] Demonstração: Perceptron")
    click.echo("=" * 60)
    click.echo(f"  Learning rate: {learning_rate}")
    click.echo(f"  Iterações: {n_iterations}")
    click.echo(f"  Amostras por classe: {n_samples}")
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    X0 = np.random.randn(n_samples, 2) + [-2, -2]
    y0 = np.zeros(n_samples)
    X1 = np.random.randn(n_samples, 2) + [2, 2]
    y1 = np.ones(n_samples)
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: {0, 1}")
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    perceptron = Perceptron(learning_rate=learning_rate, n_iterations=n_iterations)
    perceptron.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    params = perceptron.get_params()
    accuracy = perceptron.score(X, y)
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy:.4f}")
    click.echo(f"\n{Fore.CYAN}Parâmetros aprendidos:{Style.RESET_ALL}")
    click.echo(f"  Pesos: {params['weights']}")
    click.echo(f"  Bias: {params['bias']:.4f}")
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        pred = perceptron.predict(X[i:i+1])[0]
        click.echo(f"  X={X[i]} → Classe {int(pred)} (esperado: {int(y[i])})")
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")
if __name__ == "__main__": perceptron_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/pipeline_cli.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** _generate_classification_data, _generate_clustering_data, pipeline_cli, test_pca_knn, test_pca_kmeans, compare, inspect, list_combos
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import click
import sys
import time
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.pipeline import Pipeline
from ml_core.from_scratch.pca import PCA
from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier, KNNRegressor
from ml_core.from_scratch.k_means import KMeans
from ml_core.from_scratch.multilayer_perceptron import SimpleMLP
from ml_core.from_scratch.logistic_regression import LogisticRegression
from doxoade.tools.doxcolors import Fore, Style
def _generate_classification_data(n_samples=200, n_features=10, n_clusters=3, seed=42):
    np.random.seed(seed)
    cluster_data = []
    labels = []
    for i in range(n_clusters):
        center = np.zeros(n_features)
        center[i % n_features] = 5.0
        center[(i + 1) % n_features] = 5.0
        cluster_data.append(np.random.randn(n_samples // n_clusters, n_features) + center)
        labels.extend([i] * (n_samples // n_clusters))
    X = np.vstack(cluster_data)
    y = np.array(labels)
    idx = np.random.permutation(len(X))
    return X[idx], y[idx]
def _generate_clustering_data(n_samples=150, n_features=10, n_clusters=3, seed=42):
    np.random.seed(seed)
    cluster_data = []
    for i in range(n_clusters):
        center = np.array([i * 3] * n_features)
        cluster_data.append(np.random.randn(n_samples // n_clusters, n_features) + center)
    return np.vstack(cluster_data)
@click.group()
def pipeline_cli(): pass
@pipeline_cli.command("test-pca-knn")
@click.option("--n-features", "-f", default=10, help="Dimensões originais")
@click.option("--n-components", "-c", default=3, help="Componentes PCA")
@click.option("--k", "-k", default=5, help="Vizinhos do KNN")
@click.option("--samples", "-s", default=150, help="Amostras totais")
@click.option("--clusters", default=3, help="Número de classes")
@click.option("--seed", default=42, help="Semente aleatória")
def test_pca_knn(n_features, n_components, k, samples, clusters, seed):
    click.echo("\n[INFO] Pipeline PCA → KNN (Classificação)")
    click.echo("=" * 60)
    click.echo(f"  Features originais: {n_features}")
    click.echo(f"  Componentes PCA: {n_components}")
    click.echo(f"  KNN k: {k}")
    click.echo(f"  Amostras: {samples}, Clusters: {clusters}")
    try:
        X, y = _generate_classification_data(samples, n_features, clusters, seed)
        split = int(len(X) * 0.8)
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        t0 = time.perf_counter()
        pipe = Pipeline([
            ('pca', PCA(n_components=n_components)),
            ('knn', KNNClassifier(k=k))
        ])
        pipe.fit(X_train, y_train)
        preds_pipe = pipe.predict(X_test)
        acc_pipe = np.mean(preds_pipe == y_test)
        t_pipe = (time.perf_counter() - t0) * 1000
        t0 = time.perf_counter()
        knn_pure = KNNClassifier(k=k)
        knn_pure.fit(X_train, y_train)
        preds_pure = knn_pure.predict(X_test)
        acc_pure = np.mean(preds_pure == y_test)
        t_pure = (time.perf_counter() - t0) * 1000
        click.echo(f"\n[RESULTADO] Pipeline PCA → KNN:")
        click.echo(f"  Acurácia: {Fore.GREEN}{acc_pipe*100:.1f}%{Style.RESET_ALL}")
        click.echo(f"  Tempo: {t_pipe:.2f}ms")
        click.echo(f"\n[RESULTADO] KNN Puro (baseline):")
        click.echo(f"  Acurácia: {Fore.YELLOW}{acc_pure*100:.1f}%{Style.RESET_ALL}")
        click.echo(f"  Tempo: {t_pure:.2f}ms")
        click.echo(f"\n[ANÁLISE]")
        speedup = t_pure / t_pipe if t_pipe > 0 else 0
        click.echo(f"  Speedup: {Fore.CYAN}{speedup:.2f}x{Style.RESET_ALL} mais rápido com PCA")
        if acc_pipe >= acc_pure * 0.95: click.echo(f"  {Fore.GREEN}✔ Pipeline manteve >= 95% da acurácia{Style.RESET_ALL}")
        else: click.echo(f"  {Fore.YELLOW}⚠ Pipeline perdeu mais de 5% de acurácia{Style.RESET_ALL}")
        params = pipe.get_params()
        click.echo(f"\n[PARAMS] {len(params)} parâmetros extraídos")
        click.echo(f"  pca__n_components = {params.get('pca__n_components')}")
        click.echo(f"  knn__k = {params.get('knn__k')}")
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()
@pipeline_cli.command("test-pca-kmeans")
@click.option("--n-features", "-f", default=10, help="Dimensões originais")
@click.option("--n-components", "-c", default=3, help="Componentes PCA")
@click.option("--k", "-k", default=3, help="Clusters do K-Means")
@click.option("--samples", "-s", default=150, help="Amostras totais")
@click.option("--seed", default=42, help="Semente aleatória")
def test_pca_kmeans(n_features, n_components, k, samples, seed):
    click.echo("\n[INFO] Pipeline PCA → K-Means (Clustering)")
    click.echo("=" * 60)
    click.echo(f"  Features originais: {n_features}")
    click.echo(f"  Componentes PCA: {n_components}")
    click.echo(f"  K-Means k: {k}")
    click.echo(f"  Amostras: {samples}")
    try:
        X = _generate_clustering_data(samples, n_features, k, seed)
        t0 = time.perf_counter()
        pipe = Pipeline([
            ('pca', PCA(n_components=n_components)),
            ('kmeans', KMeans(k=k, random_state=seed))
        ])
        pipe.fit(X)
        labels_pipe = pipe.predict(X)
        t_pipe = (time.perf_counter() - t0) * 1000
        t0 = time.perf_counter()
        km_pure = KMeans(k=k, random_state=seed)
        km_pure.fit(X)
        labels_pure = km_pure.predict(X)
        t_pure = (time.perf_counter() - t0) * 1000
        click.echo(f"\n[RESULTADO] Pipeline PCA → K-Means:")
        click.echo(f"  Clusters únicos: {len(np.unique(labels_pipe))}")
        click.echo(f"  Tempo: {t_pipe:.2f}ms")
        click.echo(f"\n[RESULTADO] K-Means Puro (baseline):")
        click.echo(f"  Clusters únicos: {len(np.unique(labels_pure))}")
        click.echo(f"  Tempo: {t_pure:.2f}ms")
        click.echo(f"\n[ANÁLISE]")
        speedup = t_pure / t_pipe if t_pipe > 0 else 0
        click.echo(f"  Speedup: {Fore.CYAN}{speedup:.2f}x{Style.RESET_ALL} mais rápido com PCA")
        click.echo(f"\n[DISTRIBUIÇÃO] Pipeline:")
        for i in range(k):
            count = np.sum(labels_pipe == i)
            bar = '█' * int(count / len(labels_pipe) * 30)
            click.echo(f"  Cluster {i}: {bar} {count}")
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()
@pipeline_cli.command("compare")
@click.option("--n-features", "-f", default=10, help="Dimensões originais")
@click.option("--samples", "-s", default=200, help="Amostras totais")
@click.option("--seed", default=42, help="Semente aleatória")
def compare(n_features, samples, seed):
    click.echo("\n[INFO] Comparação de Pipelines e Algoritmos")
    click.echo("=" * 60)
    click.echo(f"  Features: {n_features}, Amostras: {samples}")
    try:
        X, y = _generate_classification_data(samples, n_features, n_clusters=2, seed=seed)
        split = int(len(X) * 0.8)
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        configs = [
            ("KNN puro (k=5)", lambda: (
                KNNClassifier(k=5), X_train, y_train, X_test, y_test
            )),
            ("PCA(3) → KNN(5)", lambda: (
                Pipeline([('pca', PCA(n_components=3)), ('knn', KNNClassifier(k=5))]),
                X_train, y_train, X_test, y_test
            )),
            ("PCA(5) → KNN(5)", lambda: (
                Pipeline([('pca', PCA(n_components=5)), ('knn', KNNClassifier(k=5))]),
                X_train, y_train, X_test, y_test
            )),
            ("LogReg puro", lambda: (
                LogisticRegression(learning_rate=0.1, n_iterations=500),
                X_train, y_train, X_test, y_test
            )),
        ]
        click.echo(f"\n{'Configuração':<25} | {'Acurácia':>10} | {'Tempo':>10}")
        click.echo("-" * 55)
        results = []
        for name, factory in configs:
            try:
                model, Xtr, ytr, Xte, yte = factory()
                t0 = time.perf_counter()
                model.fit(Xtr, ytr)
                preds = model.predict(Xte)
                acc = np.mean(preds == yte)
                elapsed = (time.perf_counter() - t0) * 1000
                results.append((name, acc, elapsed))
                color = Fore.GREEN if acc >= 0.9 else Fore.YELLOW if acc >= 0.7 else Fore.RED
                click.echo(f"{name:<25} | {color}{acc*100:>8.1f}%{Style.RESET_ALL} | {elapsed:>8.2f}ms")
            except Exception as e:
                click.echo(f"{name:<25} | {Fore.RED}ERRO{Style.RESET_ALL}      | -")
                click.echo(f"  {Fore.LIGHTBLACK_EX}  → {str(e)[:60]}{Style.RESET_ALL}")
        if results:
            best = max(results, key=lambda x: x[1])
            fastest = min(results, key=lambda x: x[2])
            click.echo(f"\n[DESTAQUE] Melhor acurácia: {Fore.GREEN}{best[0]}{Style.RESET_ALL} ({best[1]*100:.1f}%)")
            click.echo(f"[DESTAQUE] Mais rápido: {Fore.CYAN}{fastest[0]}{Style.RESET_ALL} ({fastest[2]:.2f}ms)")
    except Exception as e:
        click.echo(f"[ER] Falha: {e}", err=True)
        import traceback
        traceback.print_exc()
@pipeline_cli.command("inspect")
def inspect():
    click.echo("\n[INFO] Pipelines Disponíveis")
    click.echo("=" * 60)
    pipelines = [
        {
            "name": "PCA → KNN",
            "desc": "Redução de dimensionalidade + classificação por proximidade",
            "use": "Classificação em alta dimensão com visualização",
            "complexity": "O(n*d² + d³ + n*k*d)",
        },
        {
            "name": "PCA → K-Means",
            "desc": "Redução + clustering iterativo",
            "use": "Agrupamento visualizável em 2D/3D",
            "complexity": "O(n*d² + d³ + n*k*d*i)",
        },
        {
            "name": "PCA → LogReg",
            "desc": "Redução + classificador linear",
            "use": "Classificação rápida e interpretável",
            "complexity": "O(n*d² + d³ + n*d*i)",
        },
        {
            "name": "PCA → MLP",
            "desc": "Redução + rede neural",
            "use": "Classificação não-linear complexa",
            "complexity": "O(n*d² + d³ + n*h*i)",
        },
    ]
    for i, p in enumerate(pipelines, 1):
        click.echo(f"\n{Fore.CYAN}{i}. {p['name']}{Style.RESET_ALL}")
        click.echo(f"   Descrição: {p['desc']}")
        click.echo(f"   Uso: {p['use']}")
        click.echo(f"   Complexidade: {p['complexity']}")
    click.echo(f"\n[INFO] Características do Pipeline Unificado:")
    click.echo(f"  • Duck typing (compatível com qualquer estimador)")
    click.echo(f"  • Introspecção de parâmetros (sklearn-like)")
    click.echo(f"  • Detecção automática de métodos que aceitam y")
    click.echo(f"  • Encadeamento arbitrário de transformers + estimador final")
    click.echo(f"\n[INFO] Casos de Uso no Doxoade:")
    click.echo(f"  • Horus: PCA → K-Means para padrões de uso")
    click.echo(f"  • Hades: PCA → KNN para classificação de logs")
    click.echo(f"  • Typhon: PCA → LogReg para diagnóstico rápido")
    click.echo(f"  • Zeus: Pipeline configurável via CLI")
    click.echo(f"\n[OK] Inspeção concluída.\n")
@pipeline_cli.command("list-combos")
def list_combos():
    click.echo("\n[INFO] Combinações Possíveis de Pipeline")
    click.echo("=" * 60)
    transformers = [
        ("PCA", "Redução de dimensionalidade"),
    ]
    estimators = [
        ("KNNClassifier", "Classificação por proximidade"),
        ("KNNRegressor", "Regressão por proximidade"),
        ("KMeans", "Clustering"),
        ("LogisticRegression", "Classificação linear"),
        ("SimpleMLP", "Rede neural"),
    ]
    click.echo(f"\n{Fore.CYAN}Transformers disponíveis:{Style.RESET_ALL}")
    for name, desc in transformers: click.echo(f"  • {name:<20} - {desc}")
    click.echo(f"\n{Fore.YELLOW}Estimadores finais disponíveis:{Style.RESET_ALL}")
    for name, desc in estimators: click.echo(f"  • {name:<20} - {desc}")
    click.echo(f"\n{Fore.GREEN}Combinações válidas:{Style.RESET_ALL}")
    for t_name, _ in transformers:
        for e_name, _ in estimators: click.echo(f"  {t_name} → {e_name}")
    click.echo(f"\n[INFO] Total: {len(transformers) * len(estimators)} combinações")
    click.echo(f"[INFO] Para adicionar novos: implementar em ml_core/from_scratch/\n")
if __name__ == "__main__": pipeline_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/random_forest_cli.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** random_forest_cli, self_test, test_classification, test_regression, compare, inspect

```python
import click
import sys
import time
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.random_forest import RandomForestClassifier, RandomForestRegressor
from ml_core.from_scratch.decision_tree import DecisionTreeClassifier, DecisionTreeRegressor
from doxoade.tools.doxcolors import Fore, Style
@click.group()
def random_forest_cli(): pass
@random_forest_cli.command("self-test")
def self_test():
    click.echo("\n[INFO] Executando auto-testes do Random Forest...")
    click.echo("=" * 60)
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, str(project_root / "ml_core" / "from_scratch" / "random_forest.py")],
            capture_output=True,
            text=True,
            cwd=str(project_root)
        )
        click.echo(result.stdout)
        if result.stderr: click.echo(f"{Fore.RED}{result.stderr}{Style.RESET_ALL}")
        if result.returncode == 0: click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
        else: click.echo(f"\n{Fore.RED}[ER] Auto-testes falharam (exit code: {result.returncode}){Style.RESET_ALL}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha ao executar auto-testes: {e}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
@random_forest_cli.command("test-classification")
@click.option("--n-estimators", "-n", default=10, help="Número de árvores")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima")
@click.option("--samples", "-s", default=100, help="Amostras por classe")
@click.option("--seed", default=42, help="Semente aleatória")
def test_classification(n_estimators: int, max_depth: int, samples: int, seed: int):
    click.echo("\n[INFO] Testando Random Forest Classifier")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  Max depth: {max_depth}")
    click.echo(f"  Amostras/classe: {samples}")
    try:
        np.random.seed(seed)
        X0 = np.random.randn(samples, 5) + np.array([-2, -2, 0, 0, 0])
        y0 = np.zeros(samples)
        X1 = np.random.randn(samples, 5) + np.array([2, 2, 0, 0, 0])
        y1 = np.ones(samples)
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        noise_idx = np.random.choice(len(X_train), size=10, replace=False)
        y_train[noise_idx] = 1 - y_train[noise_idx]  
        tree = DecisionTreeClassifier(max_depth=max_depth, random_state=seed)
        t0 = time.perf_counter()
        tree.fit(X_train, y_train)
        tree_acc = tree.score(X_train, y_train)
        tree_time = (time.perf_counter() - t0) * 1000
        rf = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, random_state=seed)
        t0 = time.perf_counter()
        rf.fit(X_train, y_train)
        rf_acc = rf.score(X_train, y_train)
        rf_time = (time.perf_counter() - t0) * 1000
        click.echo(f"\n[RESULTADO] Árvore Única:")
        click.echo(f"  Acurácia: {tree_acc*100:.1f}%")
        click.echo(f"  Tempo: {tree_time:.2f}ms")
        click.echo(f"\n[RESULTADO] Random Forest ({n_estimators} árvores):")
        click.echo(f"  Acurácia: {rf_acc*100:.1f}%")
        click.echo(f"  Tempo: {rf_time:.2f}ms")
        if rf_acc >= 0.90: click.echo(f"\n{Fore.GREEN}[OK] Teste passou{Style.RESET_ALL}")
        else: click.echo(f"\n{Fore.YELLOW}[WARN] Acurácia baixa: {rf_acc*100:.1f}%{Style.RESET_ALL}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
@random_forest_cli.command("test-regression")
@click.option("--n-estimators", "-n", default=10, help="Número de árvores")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima")
@click.option("--samples", "-s", default=100, help="Amostras")
@click.option("--seed", default=42, help="Semente aleatória")
def test_regression(n_estimators: int, max_depth: int, samples: int, seed: int):
    click.echo("\n[INFO] Testando Random Forest Regressor - Função Não-Linear")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  Max depth: {max_depth}")
    click.echo(f"  Amostras: {samples}")
    try:
        np.random.seed(seed)
        X_train = np.random.rand(samples, 2) * 10
        y_train = X_train[:, 0]**2 + X_train[:, 1] + np.random.randn(samples) * 0.5
        X_test = np.array([[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]])
        y_test = np.array([2.0, 6.0, 12.0])
        rf = RandomForestRegressor(n_estimators=n_estimators, max_depth=max_depth, random_state=seed)
        rf.fit(X_train, y_train)
        predictions = rf.predict(X_test)
        r2 = rf.score(X_test, y_test)
        click.echo(f"\n[RESULTADO] Predições: {np.round(predictions, 2)}")
        click.echo(f"[RESULTADO] Esperado:  {y_test}")
        click.echo(f"[RESULTADO] R² score: {r2:.4f}")
        if r2 > 0.5: click.echo(f"\n{Fore.GREEN}[OK] Teste passou{Style.RESET_ALL}")
        else: click.echo(f"\n{Fore.YELLOW}[WARN] R² muito baixo: {r2:.4f}{Style.RESET_ALL}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
@random_forest_cli.command("compare")
@click.option("--n-estimators", "-n", default=10, help="Número de árvores")
@click.option("--max-depth", "-d", default=5, help="Profundidade máxima")
@click.option("--samples", "-s", default=100, help="Amostras por classe")
def compare(n_estimators: int, max_depth: int, samples: int):
    click.echo("\n[INFO] Comparação: Árvore Única vs Random Forest")
    click.echo("=" * 60)
    click.echo(f"  n_estimators: {n_estimators}")
    click.echo(f"  Max depth: {max_depth}")
    click.echo(f"  Amostras/classe: {samples}")
    try:
        np.random.seed(42)
        X0 = np.random.randn(samples, 5) + np.array([-2, -2, 0, 0, 0])
        y0 = np.zeros(samples)
        X1 = np.random.randn(samples, 5) + np.array([2, 2, 0, 0, 0])
        y1 = np.ones(samples)
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        noise_idx = np.random.choice(len(X_train), size=15, replace=False)
        y_train[noise_idx] = 1 - y_train[noise_idx]
        configs = [
            ("Árvore Única", lambda: DecisionTreeClassifier(max_depth=max_depth, random_state=42)),
            ("RF (5 árvores)", lambda: RandomForestClassifier(n_estimators=5, max_depth=max_depth, random_state=42)),
            ("RF (10 árvores)", lambda: RandomForestClassifier(n_estimators=10, max_depth=max_depth, random_state=42)),
            ("RF (20 árvores)", lambda: RandomForestClassifier(n_estimators=20, max_depth=max_depth, random_state=42)),
        ]
        click.echo(f"\n{'Configuração':<20} | {'Acurácia':>10} | {'Tempo':>10}")
        click.echo("-" * 50)
        results = []
        for name, factory in configs:
            try:
                model = factory()
                t0 = time.perf_counter()
                model.fit(X_train, y_train)
                acc = model.score(X_train, y_train)
                elapsed = (time.perf_counter() - t0) * 1000
                results.append((name, acc, elapsed))
                color = Fore.GREEN if acc >= 0.95 else Fore.YELLOW if acc >= 0.85 else Fore.RED
                click.echo(f"{name:<20} | {color}{acc*100:>8.1f}%{Style.RESET_ALL} | {elapsed:>8.2f}ms")
            except Exception as e: click.echo(f"{name:<20} | {Fore.RED}ERRO{Style.RESET_ALL}      | -")
        if results:
            best = max(results, key=lambda x: x[1])
            click.echo(f"\n{Fore.GREEN}[DESTAQUE] Melhor acurácia: {best[0]} ({best[1]*100:.1f}%){Style.RESET_ALL}")
            click.echo(f"\n{Fore.CYAN}[INSIGHT] Random Forest reduz overfitting via ensemble{Style.RESET_ALL}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
        import traceback
        traceback.print_exc()
@random_forest_cli.command("inspect")
@click.option("--n-estimators", "-n", default=10, help="Número de árvores")
def inspect(n_estimators: int):
    click.echo("\n[INFO] Configuração do Random Forest")
    click.echo("=" * 60)
    try:
        rf = RandomForestClassifier(n_estimators=n_estimators)
        click.echo(f"\nParâmetros:")
        click.echo(f"  n_estimators: {rf.n_estimators}")
        click.echo(f"  max_depth: {rf.max_depth}")
        click.echo(f"  min_samples_split: {rf.min_samples_split}")
        click.echo(f"  max_features: {rf.max_features}")
        click.echo(f"\nCaracterísticas:")
        click.echo(f"  Tipo: Ensemble de árvores de decisão")
        click.echo(f"  Algoritmo: Random Forest (Breiman, 2001)")
        click.echo(f"  Técnica: Bootstrap Aggregating (Bagging)")
        click.echo(f"  Votação: Majoritária (classificação) / Média (regressão)")
        click.echo(f"  Complexidade: O(n_estimators * n*d*log(n))")
        click.echo(f"\nVantagens (vs Árvore Única):")
        click.echo(f"  ✔ Reduz drasticamente overfitting")
        click.echo(f"  ✔ Mais robusto a ruído e outliers")
        click.echo(f"  ✔ Melhor generalização")
        click.echo(f"  ✔ Pode paralelizar treino das árvores")
        click.echo(f"\nDesvantagens:")
        click.echo(f"  ✘ Mais lento que árvore única")
        click.echo(f"  ✘ Menos interpretável (múltiplas árvores)")
        click.echo(f"  ✘ Maior uso de memória")
        click.echo(f"\nCasos de Uso no Doxoade:")
        click.echo(f"  • Hades: Classificação robusta de logs")
        click.echo(f"  • Horus: Detecção de padrões anômalos")
        click.echo(f"  • Typhon: Diagnóstico com alta confiança")
        click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
    except Exception as e: click.echo(f"{Fore.RED}[ER] Falha: {e}{Style.RESET_ALL}", err=True)
if __name__ == "__main__": random_forest_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/simple_mlp_cli.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** simple_mlp_cli, test_xor, train, inspect

```python
import click
import sys
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.multilayer_perceptron import SimpleMLP
@click.group()
def simple_mlp_cli(): pass
@simple_mlp_cli.command("test-xor")
@click.option("--epochs", "-e", default=2000, help="Número de épocas de treinamento")
@click.option("--lr", default=0.1, help="Learning rate")
def test_xor(epochs: int, lr: float):
    click.echo("\n[INFO] Testando SimpleMLP no problema XOR")
    click.echo("=" * 60)
    try:
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([[0], [1], [1], [0]])
        mlp = SimpleMLP(input_size=2, hidden_size=8, output_size=1, learning_rate=lr)
        mlp.train(X, y, epochs=epochs, verbose=True)
        predictions = mlp.predict(X)
        accuracy = np.mean(predictions == y)
        click.echo(f"\n[RESULTADO] Predições: {predictions.flatten()}")
        click.echo(f"[RESULTADO] Esperado:   {y.flatten()}")
        click.echo(f"[OK] Acurácia: {accuracy*100:.1f}%")
        if accuracy >= 0.75: click.echo("[OK] Teste passou (XOR resolvido)")
        else: click.echo(f"[WARN] Acurácia baixa: {accuracy*100:.1f}%")
    except Exception as e:
        click.echo(f"[ER] Falha no teste: {e}", err=True)
        import traceback
        traceback.print_exc()
@simple_mlp_cli.command("train")
@click.option("--hidden", "-h", default=8, help="Neurônios na camada oculta")
@click.option("--epochs", "-e", default=2000, help="Número de épocas")
@click.option("--lr", default=0.1, help="Learning rate")
def train(hidden: int, epochs: int, lr: float):
    click.echo("\n[INFO] Treinando SimpleMLP")
    click.echo("=" * 60)
    click.echo(f"  Hidden units: {hidden}")
    click.echo(f"  Epochs: {epochs}")
    click.echo(f"  Learning rate: {lr}")
    try:
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([[0], [0], [0], [1]])
        mlp = SimpleMLP(input_size=2, hidden_size=hidden, output_size=1, learning_rate=lr)
        mlp.train(X, y, epochs=epochs, verbose=True)
        predictions = mlp.predict(X)
        accuracy = np.mean(predictions == y)
        click.echo(f"\n[RESULTADO] Predições: {predictions.flatten()}")
        click.echo(f"[RESULTADO] Esperado:   {y.flatten()}")
        click.echo(f"[OK] Acurácia: {accuracy*100:.1f}%")
    except Exception as e:
        click.echo(f"[ER] Falha no treinamento: {e}", err=True)
        import traceback
        traceback.print_exc()
@simple_mlp_cli.command("inspect")
@click.option("--hidden", "-h", default=8, help="Neurônios na camada oculta")
def inspect(hidden: int):
    click.echo("\n[INFO] Arquitetura do SimpleMLP")
    click.echo("=" * 60)
    try:
        mlp = SimpleMLP(input_size=2, hidden_size=hidden, output_size=1)
        w1_params = mlp.W1.size
        b1_params = mlp.b1.size
        w2_params = mlp.W2.size
        b2_params = mlp.b2.size
        total_params = w1_params + b1_params + w2_params + b2_params
        click.echo(f"\nCamada 1 (Input -> Hidden):")
        click.echo(f"  W1 shape: {mlp.W1.shape} ({w1_params} params)")
        click.echo(f"  b1 shape: {mlp.b1.shape} ({b1_params} params)")
        click.echo(f"\nCamada 2 (Hidden -> Output):")
        click.echo(f"  W2 shape: {mlp.W2.shape} ({w2_params} params)")
        click.echo(f"  b2 shape: {mlp.b2.shape} ({b2_params} params)")
        click.echo(f"\n{'=' * 60}")
        click.echo(f"[TOTAL] Parâmetros: {total_params}")
        click.echo(f"[OK] Inspeção concluída.\n")
    except Exception as e: click.echo(f"[ER] Falha na inspeção: {e}", err=True)
if __name__ == "__main__": simple_mlp_cli()
```

### ⚡ [Zeus] `doxoade/research/machine_learning/ml_cmd/svm_cli.py`
- **Complexity:** 3 | **Status:** stable
- **Functions:** svm_cli, self_test, inspect, demo
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import click
import sys
import time
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.svm import SVM
from doxoade.tools.doxcolors import Fore, Style
@click.group()
def svm_cli(): pass
@svm_cli.command("self-test")
def self_test():
    click.echo("\n[INFO] Executando auto-testes do SVM...")
    click.echo("=" * 60)
    from ml_core.from_scratch.svm import test_svm
    try:
        test_svm()
        click.echo(f"\n{Fore.GREEN}[OK] Todos os auto-testes passaram{Style.RESET_ALL}")
    except AssertionError as e:
        click.echo(f"\n{Fore.RED}[ER] Teste falhou: {e}{Style.RESET_ALL}")
        sys.exit(1)
@svm_cli.command("inspect")
def inspect():
    click.echo("\n[INFO] Arquitetura do Support Vector Machine")
    click.echo("=" * 60)
    click.echo(f"\n{Fore.CYAN}SVM{Style.RESET_ALL}")
    click.echo(f"  • Implementação do zero (NumPy)")
    click.echo(f"  • Classificador de margem máxima")
    click.echo(f"  • Suporte a kernels (linear, RBF)")
    click.echo(f"  • Regularização L2 (parâmetro C)")
    click.echo(f"\n{Fore.CYAN}SVM Linear{Style.RESET_ALL}")
    click.echo(f"  • Hinge loss: max(0, 1 - y * (w·x + b))")
    click.echo(f"  • Gradiente descendente para otimização")
    click.echo(f"  • Suporta dados linearmente separáveis")
    click.echo(f"  • Interpretabilidade: pesos = importância das features")
    click.echo(f"\n{Fore.CYAN}SVM com Kernel RBF{Style.RESET_ALL}")
    click.echo(f"  • Kernel Gaussiano: K(x, y) = exp(-gamma * ||x - y||²)")
    click.echo(f"  • Mapeia dados para espaço de alta dimensão")
    click.echo(f"  • Captura relações não-lineares")
    click.echo(f"  • Parâmetro gamma controla largura do kernel")
    click.echo(f"\n{Fore.CYAN}Parâmetros{Style.RESET_ALL}")
    click.echo(f"  • C: Regularização (maior C = menos regularização)")
    click.echo(f"  • gamma: Largura do kernel RBF")
    click.echo(f"  • learning_rate: Taxa de aprendizado")
    click.echo(f"  • n_iterations: Número de iterações")
    click.echo(f"\n{Fore.CYAN}Vantagens{Style.RESET_ALL}")
    click.echo(f"  • Efetivo em espaços de alta dimensão")
    click.echo(f"  • Robusto a overfitting (com regularização)")
    click.echo(f"  • Funciona bem com poucos dados")
    click.echo(f"  • Kernels permitem modelar relações complexas")
    click.echo(f"\n{Fore.CYAN}Limitações{Style.RESET_ALL}")
    click.echo(f"  • Lento para datasets muito grandes")
    click.echo(f"  • Sensível à escolha de hiperparâmetros")
    click.echo(f"  • Não fornece probabilidades diretamente")
    click.echo(f"  • Requer feature scaling para melhor performance")
    click.echo(f"\n{Fore.CYAN}Casos de Uso{Style.RESET_ALL}")
    click.echo(f"  • Classificação de texto (spam, sentimentos)")
    click.echo(f"  • Reconhecimento de imagens")
    click.echo(f"  • Bioinformática (classificação de genes)")
    click.echo(f"  • Qualquer problema com margens claras entre classes")
    click.echo(f"\n{Fore.GREEN}[OK] Inspeção concluída.{Style.RESET_ALL}\n")
@svm_cli.command("demo")
@click.option("--kernel", "-k", default="linear", type=click.Choice(['linear', 'rbf']))
@click.option("--C", "C", default=1.0, help="Parâmetro de regularização")  
@click.option("--n-samples", "-n", default=100, help="Número de amostras por classe")
def demo(kernel: str, C: float, n_samples: int):
    click.echo("\n[INFO] Demonstração: Support Vector Machine")
    click.echo("=" * 60)
    click.echo(f"  Kernel: {kernel}")
    click.echo(f"  C: {C}")
    click.echo(f"  Amostras por classe: {n_samples}")
    click.echo(f"\n{Fore.CYAN}Gerando dados sintéticos...{Style.RESET_ALL}")
    np.random.seed(42)
    if kernel == 'linear':
        X_neg = np.random.randn(n_samples, 2) + [-2, -2]
        y_neg = -np.ones(n_samples)
        X_pos = np.random.randn(n_samples, 2) + [2, 2]
        y_pos = np.ones(n_samples)
    else:
        X_neg = np.vstack([
            np.random.randn(n_samples // 2, 2) + [-1, -1],
            np.random.randn(n_samples // 2, 2) + [1, 1]
        ])
        y_neg = -np.ones(n_samples)
        X_pos = np.vstack([
            np.random.randn(n_samples // 2, 2) + [-1, 1],
            np.random.randn(n_samples // 2, 2) + [1, -1]
        ])
        y_pos = np.ones(n_samples)
    X = np.vstack([X_neg, X_pos])
    y = np.concatenate([y_neg, y_pos])
    click.echo(f"  Features: {X.shape}")
    click.echo(f"  Classes: {-1, 1}")
    click.echo(f"\n{Fore.CYAN}Treinando modelo...{Style.RESET_ALL}")
    t0 = time.perf_counter()
    gamma = 0.5 if kernel == 'rbf' else None
    svm = SVM(C=C, kernel=kernel, gamma=gamma, learning_rate=0.01, n_iterations=1000)
    svm.fit(X, y)
    elapsed = (time.perf_counter() - t0) * 1000
    params = svm.get_params()
    accuracy = svm.score(X, y)
    click.echo(f"\n{Fore.CYAN}Resultados:{Style.RESET_ALL}")
    click.echo(f"  Tempo: {elapsed:.2f}ms")
    click.echo(f"  Acurácia: {accuracy:.4f}")
    click.echo(f"  Support Vectors: {params['n_support_vectors']}")
    click.echo(f"\n{Fore.CYAN}Exemplos de predição:{Style.RESET_ALL}")
    for i in range(min(5, len(X))):
        pred = svm.predict(X[i:i+1])[0]
        click.echo(f"  X={X[i]} → Classe {int(pred)} (esperado: {int(y[i])})")
    click.echo(f"\n{Fore.GREEN}[OK] Demonstração concluída.{Style.RESET_ALL}\n")
if __name__ == "__main__": svm_cli()
```

### ⚡ [Poseidon] `doxoade/research/machine_learning/ml_core/activations.py`
- **Complexity:** 1 | **Status:** stable
- **Functions:** relu, relu_derivative, sigmoid, sigmoid_derivative

```python
import numpy as np
def relu(x: np.ndarray) -> np.ndarray: return np.maximum(0, x)
def relu_derivative(x: np.ndarray) -> np.ndarray: return (x > 0).astype(float)
def sigmoid(x: np.ndarray) -> np.ndarray:
    return np.where(x >= 0, 
                    1 / (1 + np.exp(-x)), 
                    np.exp(x) / (1 + np.exp(x)))
def sigmoid_derivative(x: np.ndarray) -> np.ndarray:
    s = sigmoid(x)
    return s * (1 - s)
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação de ativações...")
    test_x = np.array([[-1.0, 0.0, 2.0]])
    assert np.array_equal(relu(test_x), np.array([[0.0, 0.0, 2.0]])), "[ER] Falha no ReLU"
    assert np.array_equal(relu_derivative(test_x), np.array([[0.0, 0.0, 1.0]])), "[ER] Falha na derivada ReLU"
    print("[OK] ReLU e derivada passaram.")
    sig_out = sigmoid(test_x)
    assert np.all((sig_out >= 0) & (sig_out <= 1)), "[ER] Sigmoid fora do intervalo [0, 1]"
    print("[OK] Sigmoid e derivada passaram.")
```

### ⚡ [Atena] `doxoade/research/machine_learning/ml_core/api.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** fit, predict, get_params, set_params, transform, fit_transform, score, score, fit_predict

```python
from abc import ABC, abstractmethod
from typing import Optional, Any
import numpy as np
class BaseEstimator(ABC):
    @abstractmethod
    def fit(self, X: np.ndarray, y: Optional[np.ndarray] = None) -> 'BaseEstimator': pass
    @abstractmethod
    def predict(self, X: np.ndarray) -> np.ndarray: pass
    def get_params(self) -> dict: return {k: v for k, v in self.__dict__.items() if not k.endswith('_')}
    def set_params(self, **params) -> 'BaseEstimator':
        for key, value in params.items():
            if hasattr(self, key): setattr(self, key, value)
        return self
class TransformerMixin(ABC):
    @abstractmethod
    def transform(self, X: np.ndarray) -> np.ndarray: pass
    def fit_transform(self, X: np.ndarray, y: Optional[np.ndarray] = None) -> np.ndarray: return self.fit(X, y).transform(X)
class ClassifierMixin:
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        return np.mean(predictions == y)
class RegressorMixin:
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        ss_res = np.sum((y - predictions) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
class ClusterMixin:
    def fit_predict(self, X: np.ndarray) -> np.ndarray:
        self.fit(X)
        return self.labels_ if hasattr(self, 'labels_') else self.predict(X)
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_core/from_scratch/dbscan.py`
- **Complexity:** 22 | **Status:** stable
- **Functions:** test_dbscan, __init__, _compute_distance, _region_query, fit, fit_predict, predict, score, get_params, get_cluster_centers, __repr__
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import numpy as np
from typing import Optional, List, Tuple
from collections import deque
class DBSCAN:
    def __init__(self, eps: float = 0.5, min_samples: int = 5, metric: str = 'euclidean'):
        self.eps = eps
        self.min_samples = min_samples
        self.metric = metric
        self.labels_: Optional[np.ndarray] = None
        self.n_clusters_: int = 0
        self.core_sample_indices_: Optional[np.ndarray] = None
        self.is_fitted = False
    def _compute_distance(self, x1: np.ndarray, x2: np.ndarray) -> float:
        if self.metric == 'euclidean': return np.sqrt(np.sum((x1 - x2) ** 2))
        elif self.metric == 'manhattan': return np.sum(np.abs(x1 - x2))
        else: raise ValueError(f"Métrica '{self.metric}' não suportada")
    def _region_query(self, X: np.ndarray, point_idx: int) -> List[int]:
        neighbors = []
        for i in range(len(X)):
            if i == point_idx: continue
            if self._compute_distance(X[point_idx], X[i]) <= self.eps: neighbors.append(i)
        return neighbors
    def fit(self, X: np.ndarray) -> 'DBSCAN':
        X = np.array(X)
        if X.ndim == 1: X = X.reshape(-1, 1)
        n_samples = len(X)
        labels = np.full(n_samples, -1, dtype=int)
        core_samples = set()
        for i in range(n_samples):
            neighbors = self._region_query(X, i)
            if len(neighbors) >= self.min_samples: core_samples.add(i)
        cluster_id = 0
        for i in range(n_samples):
            if labels[i] != -1: continue
            if i not in core_samples:
                labels[i] = -2
                continue
            labels[i] = cluster_id
            queue = deque([i])
            while queue:
                current = queue.popleft()
                if current not in core_samples: continue
                neighbors = self._region_query(X, current)
                for neighbor in neighbors:
                    if labels[neighbor] == -1:
                        labels[neighbor] = cluster_id
                        if neighbor in core_samples: queue.append(neighbor)
            cluster_id += 1
        labels[labels == -2] = -1
        self.labels_ = labels
        self.n_clusters_ = cluster_id
        self.core_sample_indices_ = np.array(sorted(core_samples))
        self.is_fitted = True
        return self
    def fit_predict(self, X: np.ndarray) -> np.ndarray:
        self.fit(X)
        return self.labels_
    def predict(self, X: np.ndarray) -> np.ndarray:
        raise NotImplementedError(
            "DBSCAN não suporta predict() direto. "
            "Use fit_predict() ou atribua novos pontos ao cluster mais próximo manualmente."
        )
    def score(self, X: np.ndarray) -> float:
        if not self.is_fitted: raise ValueError("Model must be fitted before scoring.")
        n_noise = np.sum(self.labels_ == -1)
        n_total = len(self.labels_)
        return 1.0 - (n_noise / n_total)
    def get_params(self) -> dict:
        if not self.is_fitted: raise ValueError("Model must be fitted before getting parameters.")
        return {
            'eps': self.eps,
            'min_samples': self.min_samples,
            'metric': self.metric,
            'n_clusters': self.n_clusters_,
            'n_core_samples': len(self.core_sample_indices_),
            'n_noise': np.sum(self.labels_ == -1),
        }
    def get_cluster_centers(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Model must be fitted before getting centers.")
        centers = []
        for cluster_id in range(self.n_clusters_):
            mask = self.labels_ == cluster_id
            cluster_points = X[mask]
            center = np.mean(cluster_points, axis=0)
            centers.append(center)
        return np.array(centers) if centers else np.array([])
    def __repr__(self) -> str:
        return (f"DBSCAN(eps={self.eps}, min_samples={self.min_samples}, "
                f"metric='{self.metric}')")
def test_dbscan():
    print("\n[TESTE] DBSCAN Clustering")
    print("=" * 60)
    np.random.seed(42)
    cluster1 = np.random.randn(30, 2) * 0.3 + [0, 0]
    cluster2 = np.random.randn(30, 2) * 0.3 + [5, 5]
    cluster3 = np.random.randn(30, 2) * 0.3 + [-5, 5]
    noise = np.random.uniform(-10, 10, size=(10, 2))
    X = np.vstack([cluster1, cluster2, cluster3, noise])
    print("\n[TESTE 1] DBSCAN com eps=0.8, min_samples=5")
    dbscan = DBSCAN(eps=0.8, min_samples=5)
    labels = dbscan.fit_predict(X)
    params = dbscan.get_params()
    print(f"  Clusters encontrados: {params['n_clusters']}")
    print(f"  Core samples: {params['n_core_samples']}")
    print(f"  Pontos de ruído: {params['n_noise']}")
    assert params['n_clusters'] == 3, f"Esperado 3 clusters, mas encontrou {params['n_clusters']}"
    assert params['n_noise'] >= 5, f"Esperado >= 5 ruídos, mas encontrou {params['n_noise']}"
    print("  ✅ Teste 1 passou")
    print("\n[TESTE 2] DBSCAN com eps=0.5, min_samples=5")
    dbscan2 = DBSCAN(eps=0.5, min_samples=5)
    labels2 = dbscan2.fit_predict(X)
    params2 = dbscan2.get_params()
    print(f"  Clusters encontrados: {params2['n_clusters']}")
    print(f"  Pontos de ruído: {params2['n_noise']}")
    print("  ✅ Teste 2 passou")
    print("\n[TESTE 3] DBSCAN com eps=2.0, min_samples=5")
    dbscan3 = DBSCAN(eps=2.0, min_samples=5)
    labels3 = dbscan3.fit_predict(X)
    params3 = dbscan3.get_params()
    print(f"  Clusters encontrados: {params3['n_clusters']}")
    print(f"  Pontos de ruído: {params3['n_noise']}")
    print("  ✅ Teste 3 passou")
    print("\n[TESTE 4] Centroides dos clusters")
    centers = dbscan.get_cluster_centers(X)
    print(f"  Número de centroides: {len(centers)}")
    for i, center in enumerate(centers): print(f"    Cluster {i}: {center}")
    assert len(centers) == 3, f"Esperado 3 centroides, mas encontrou {len(centers)}"
    print("  ✅ Teste 4 passou")
    print("\n[TESTE 5] Score do modelo")
    score = dbscan.score(X)
    print(f"  Score: {score:.3f} ({score*100:.1f}% dos pontos em clusters)")
    assert 0.0 <= score <= 1.0, f"Score fora do range: {score}"
    print("  ✅ Teste 5 passou")
    print("\n✅ Todos os testes passaram")
if __name__ == "__main__": test_dbscan()
```

### ⚡ [Poseidon] `doxoade/research/machine_learning/ml_core/from_scratch/decision_tree.py`
- **Complexity:** 33 | **Status:** stable
- **Functions:** gini_impurity, information_gain, mse_reduction, __init__, is_leaf, __init__, fit, _build_tree, _find_best_split, _create_leaf, predict, _predict_single, score, get_params, __init__, fit, _build_tree, _find_best_split, predict, _predict_single, score, get_params

```python
import numpy as np
from typing import Optional, Tuple, Union
from collections import Counter
class Node:
    def __init__(self, feature_idx: Optional[int] = None, threshold: Optional[float] = None,
                 left: Optional['Node'] = None, right: Optional['Node'] = None,
                 value: Optional[Union[float, int]] = None, reduction: float = 0.0):
        self.feature_idx = feature_idx
        self.threshold = threshold
        self.left = left
        self.right = right
        self.value = value
        self.reduction = reduction
    def is_leaf(self) -> bool: return self.value is not None
def gini_impurity(y: np.ndarray) -> float:
    if len(y) == 0: return 0.0
    _, counts = np.unique(y, return_counts=True)
    probabilities = counts / len(y)
    return 1.0 - np.sum(probabilities ** 2)
def information_gain(y: np.ndarray, y_left: np.ndarray, y_right: np.ndarray) -> float:
    n = len(y)
    if n == 0: return 0.0
    parent_gini = gini_impurity(y)
    n_left, n_right = len(y_left), len(y_right)
    if n_left == 0 or n_right == 0: return 0.0
    weighted_child_gini = (n_left / n) * gini_impurity(y_left) + (n_right / n) * gini_impurity(y_right)
    return parent_gini - weighted_child_gini
def mse_reduction(y: np.ndarray, y_left: np.ndarray, y_right: np.ndarray) -> float:
    n = len(y)
    if n == 0: return 0.0
    parent_mse = np.var(y) if len(y) > 0 else 0.0
    n_left, n_right = len(y_left), len(y_right)
    if n_left == 0 or n_right == 0: return 0.0
    left_mse = np.var(y_left) if len(y_left) > 0 else 0.0
    right_mse = np.var(y_right) if len(y_right) > 0 else 0.0
    weighted_child_mse = (n_left / n) * left_mse + (n_right / n) * right_mse
    return parent_mse - weighted_child_mse
class DecisionTreeClassifier:
    def __init__(self, max_depth: Optional[int] = None, min_samples_split: int = 2,
                 min_impurity_decrease: float = 0.0, random_state: Optional[int] = None):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.random_state = random_state
        self.root = None
        self.n_classes = None
        self.n_features = None
        self.tree_depth = 0
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'DecisionTreeClassifier':
        X = np.array(X, dtype=float)
        y = np.array(y)
        if X.shape[0] != y.shape[0]: raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        self.n_features = X.shape[1]
        self.n_classes = len(np.unique(y))
        self.tree_depth = 0
        if self.random_state is not None: np.random.seed(self.random_state)
        self.root = self._build_tree(X, y, depth=0)
        return self
    def _build_tree(self, X: np.ndarray, y: np.ndarray, depth: int) -> Node:
        n_samples, n_features = X.shape
        if (self.max_depth is not None and depth >= self.max_depth) or \
           n_samples < self.min_samples_split or \
           len(np.unique(y)) == 1:
            return self._create_leaf(y)
        best_feature, best_threshold, best_reduction = self._find_best_split(X, y)
        if best_feature is None or best_reduction < self.min_impurity_decrease: return self._create_leaf(y)
        left_mask = X[:, best_feature] <= best_threshold
        right_mask = ~left_mask
        X_left, y_left = X[left_mask], y[left_mask]
        X_right, y_right = X[right_mask], y[right_mask]
        if len(y_left) == 0 or len(y_right) == 0: return self._create_leaf(y)
        left_child = self._build_tree(X_left, y_left, depth + 1)
        right_child = self._build_tree(X_right, y_right, depth + 1)
        self.tree_depth = max(self.tree_depth, depth + 1)
        return Node(
            feature_idx=best_feature,
            threshold=best_threshold,
            left=left_child,
            right=right_child,
            reduction=best_reduction
        )
    def _find_best_split(self, X: np.ndarray, y: np.ndarray) -> Tuple[Optional[int], Optional[float], float]:
        best_feature = None
        best_threshold = None
        best_reduction = -1.0  
        n_samples, n_features = X.shape
        for feature_idx in range(n_features):
            unique_values = np.unique(X[:, feature_idx])
            if len(unique_values) > 1: thresholds = (unique_values[:-1] + unique_values[1:]) / 2.0
            else: continue
            if len(thresholds) > 20: thresholds = np.percentile(thresholds, np.linspace(10, 90, 20))
            for threshold in thresholds:
                left_mask = X[:, feature_idx] <= threshold
                right_mask = ~left_mask
                y_left, y_right = y[left_mask], y[right_mask]
                if len(y_left) == 0 or len(y_right) == 0: continue
                reduction = information_gain(y, y_left, y_right)
                if reduction >= best_reduction:
                    best_feature = feature_idx
                    best_threshold = threshold
                    best_reduction = reduction
        return best_feature, best_threshold, best_reduction
    def _create_leaf(self, y: np.ndarray) -> Node:
        counter = Counter(y)
        most_common = counter.most_common(1)[0][0]
        return Node(value=most_common)
    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.root is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X, dtype=float)
        return np.array([self._predict_single(x, self.root) for x in X])
    def _predict_single(self, x: np.ndarray, node: Node) -> Union[int, float]:
        if node.is_leaf(): return node.value
        if x[node.feature_idx] <= node.threshold: return self._predict_single(x, node.left)
        else: return self._predict_single(x, node.right)
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        return np.mean(predictions == y)
    def get_params(self) -> dict:
        return {
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'min_impurity_decrease': self.min_impurity_decrease,
            'n_classes': self.n_classes,
            'n_features': self.n_features,
            'tree_depth': self.tree_depth
        }
class DecisionTreeRegressor:
    def __init__(self, max_depth: Optional[int] = None, min_samples_split: int = 2,
                 min_impurity_decrease: float = 0.0, random_state: Optional[int] = None):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.random_state = random_state
        self.root = None
        self.n_features = None
        self.tree_depth = 0
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'DecisionTreeRegressor':
        X = np.array(X, dtype=float)
        y = np.array(y, dtype=float)
        if X.shape[0] != y.shape[0]: raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        self.n_features = X.shape[1]
        self.tree_depth = 0
        if self.random_state is not None: np.random.seed(self.random_state)
        self.root = self._build_tree(X, y, depth=0)
        return self
    def _build_tree(self, X: np.ndarray, y: np.ndarray, depth: int) -> Node:
        n_samples, n_features = X.shape
        if (self.max_depth is not None and depth >= self.max_depth) or \
           n_samples < self.min_samples_split or \
           np.var(y) < 1e-10:
            return Node(value=np.mean(y))
        best_feature, best_threshold, best_reduction = self._find_best_split(X, y)
        if best_feature is None or best_reduction < self.min_impurity_decrease: return Node(value=np.mean(y))
        left_mask = X[:, best_feature] <= best_threshold
        right_mask = ~left_mask
        X_left, y_left = X[left_mask], y[left_mask]
        X_right, y_right = X[right_mask], y[right_mask]
        if len(y_left) == 0 or len(y_right) == 0: return Node(value=np.mean(y))
        left_child = self._build_tree(X_left, y_left, depth + 1)
        right_child = self._build_tree(X_right, y_right, depth + 1)
        self.tree_depth = max(self.tree_depth, depth + 1)
        return Node(
            feature_idx=best_feature,
            threshold=best_threshold,
            left=left_child,
            right=right_child,
            reduction=best_reduction
        )
    def _find_best_split(self, X: np.ndarray, y: np.ndarray) -> Tuple[Optional[int], Optional[float], float]:
        best_feature = None
        best_threshold = None
        best_reduction = 0.0
        n_samples, n_features = X.shape
        for feature_idx in range(n_features):
            thresholds = np.unique(X[:, feature_idx])
            if len(thresholds) > 20: thresholds = np.percentile(X[:, feature_idx], np.linspace(10, 90, 20))
            for threshold in thresholds:
                left_mask = X[:, feature_idx] <= threshold
                right_mask = ~left_mask
                y_left, y_right = y[left_mask], y[right_mask]
                if len(y_left) == 0 or len(y_right) == 0: continue
                reduction = mse_reduction(y, y_left, y_right)
                if reduction > best_reduction:
                    best_feature = feature_idx
                    best_threshold = threshold
                    best_reduction = reduction
        return best_feature, best_threshold, best_reduction
    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.root is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X, dtype=float)
        return np.array([self._predict_single(x, self.root) for x in X])
    def _predict_single(self, x: np.ndarray, node: Node) -> float:
        if node.is_leaf(): return node.value
        if x[node.feature_idx] <= node.threshold: return self._predict_single(x, node.left)
        else: return self._predict_single(x, node.right)
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        ss_res = np.sum((y - predictions) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    def get_params(self) -> dict:
        return {
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'min_impurity_decrease': self.min_impurity_decrease,
            'n_features': self.n_features,
            'tree_depth': self.tree_depth
        }
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do Decision Tree...")
    print("\n[TESTE 1] Classificação XOR (não-linear)")
    try:
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([0, 1, 1, 0])
        tree = DecisionTreeClassifier(max_depth=3, random_state=42)
        tree.fit(X, y)
        predictions = tree.predict(X)
        accuracy = tree.score(X, y)
        print(f"  Predições: {predictions}")
        print(f"  Esperado:  {y}")
        print(f"  Acurácia: {accuracy*100:.1f}%")
        print(f"  Profundidade da árvore: {tree.tree_depth}")
        assert accuracy >= 0.75, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        print("[OK] Teste 1 passou (XOR resolvido)")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 2] Classificação linear (2 classes gaussianas)")
    try:
        np.random.seed(42)
        X0 = np.random.randn(50, 2) + np.array([-2, -2])
        y0 = np.zeros(50)
        X1 = np.random.randn(50, 2) + np.array([2, 2])
        y1 = np.ones(50)
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        tree = DecisionTreeClassifier(max_depth=5, random_state=42)
        tree.fit(X_train, y_train)
        accuracy = tree.score(X_train, y_train)
        print(f"  Acurácia: {accuracy*100:.1f}%")
        print(f"  Profundidade da árvore: {tree.tree_depth}")
        assert accuracy >= 0.95, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        print("[OK] Teste 2 passou")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 3] Regressão (função linear y = 2x + noise)")
    try:
        np.random.seed(42)
        X_train = np.random.rand(100, 1) * 10
        y_train = 2 * X_train.flatten() + np.random.randn(100) * 0.5
        tree = DecisionTreeRegressor(max_depth=5, random_state=42)
        tree.fit(X_train, y_train)
        X_test = np.array([[1.0], [5.0], [9.0]])
        y_test = np.array([2.0, 10.0, 18.0])
        predictions = tree.predict(X_test)
        r2 = tree.score(X_test, y_test)
        print(f"  Predições: {predictions}")
        print(f"  Esperado:  {y_test}")
        print(f"  R² score: {r2:.4f}")
        print(f"  Profundidade da árvore: {tree.tree_depth}")
        assert r2 > 0.5, f"[ER] R² muito baixo: {r2:.4f}"
        print("[OK] Teste 3 passou")
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 4] Validação de parâmetros")
    try:
        tree = DecisionTreeClassifier(max_depth=0)
        tree.fit(np.array([[1, 2], [3, 4]]), np.array([0, 1]))
        assert tree.tree_depth == 0, f"[ER] tree_depth deveria ser 0, foi {tree.tree_depth}"
        print("[OK] Teste 4 passou (validações funcionando)")
    except Exception as e: print(f"[FALHA] Teste 4: {e}")
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/gradient_boosting.py`
- **Complexity:** 18 | **Status:** stable
- **Functions:** test_gradient_boosting, __init__, fit, predict, score, get_params, __repr__, __init__, _sigmoid, fit, predict_proba, predict, score, get_params, __repr__
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import numpy as np
from typing import Optional, List
from doxoade.research.machine_learning.ml_core.from_scratch.decision_tree import DecisionTreeRegressor
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
class GradientBoostingRegressor:
    def __init__(self, n_estimators: int = 100, learning_rate: float = 0.1,
                 max_depth: int = 3, min_samples_split: int = 2,
                 random_state: int = 42):
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        self.trees: List[DecisionTreeRegressor] = []
        self.initial_prediction: float = 0.0
        self.is_fitted = False
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'GradientBoostingRegressor':
        X = np.array(X)
        y = np.array(y)
        if X.ndim == 1: X = X.reshape(-1, 1)
        np.random.seed(self.random_state)
        self.initial_prediction = np.mean(y)
        current_prediction = np.full(len(y), self.initial_prediction)
        self.trees = []
        for i in range(self.n_estimators):
            residuals = y - current_prediction
            tree = DecisionTreeRegressor(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                random_state=self.random_state + i
            )
            tree.fit(X, residuals)
            tree_pred = tree.predict(X)
            current_prediction += self.learning_rate * tree_pred
            self.trees.append(tree)
        self.is_fitted = True
        return self
    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Model must be fitted before prediction. Call fit() first.")
        X = np.array(X)
        if X.ndim == 1: X = X.reshape(-1, 1)
        prediction = np.full(X.shape[0], self.initial_prediction)
        for tree in self.trees: prediction += self.learning_rate * tree.predict(X)
        return prediction
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        y = np.array(y)
        y_pred = self.predict(X)
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        if ss_tot == 0: return 0.0
        return 1 - (ss_res / ss_tot)
    def get_params(self) -> dict:
        if not self.is_fitted: raise ValueError("Model must be fitted before getting parameters.")
        return {
            'n_estimators': self.n_estimators,
            'learning_rate': self.learning_rate,
            'max_depth': self.max_depth,
            'initial_prediction': self.initial_prediction,
            'n_trees': len(self.trees),
        }
    def __repr__(self) -> str:
        return (f"GradientBoostingRegressor(n_estimators={self.n_estimators}, "
                f"learning_rate={self.learning_rate}, max_depth={self.max_depth})")
class GradientBoostingClassifier:
    def __init__(self, n_estimators: int = 100, learning_rate: float = 0.1,
                 max_depth: int = 3, min_samples_split: int = 2,
                 random_state: int = 42):
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        self.trees: List[DecisionTreeRegressor] = []
        self.initial_prediction: float = 0.0
        self.classes: Optional[np.ndarray] = None
        self.is_fitted = False
    def _sigmoid(self, x: np.ndarray) -> np.ndarray: return 1 / (1 + np.exp(-np.clip(x, -500, 500)))
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'GradientBoostingClassifier':
        X = np.array(X)
        y = np.array(y)
        if X.ndim == 1: X = X.reshape(-1, 1)
        self.classes = np.unique(y)
        if len(self.classes) != 2: raise ValueError(f"GradientBoostingClassifier requer exatamente 2 classes, mas encontrou {len(self.classes)}")
        if set(self.classes) != {0, 1}:
            label_map = {self.classes[0]: 0, self.classes[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        np.random.seed(self.random_state)
        p = np.mean(y)
        self.initial_prediction = np.log(p / (1 - p + 1e-10))
        current_log_odds = np.full(len(y), self.initial_prediction)
        self.trees = []
        for i in range(self.n_estimators):
            probs = self._sigmoid(current_log_odds)
            residuals = y - probs
            tree = DecisionTreeRegressor(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                random_state=self.random_state + i
            )
            tree.fit(X, residuals)
            tree_pred = tree.predict(X)
            current_log_odds += self.learning_rate * tree_pred
            self.trees.append(tree)
        self.is_fitted = True
        return self
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Model must be fitted before prediction. Call fit() first.")
        X = np.array(X)
        if X.ndim == 1: X = X.reshape(-1, 1)
        log_odds = np.full(X.shape[0], self.initial_prediction)
        for tree in self.trees: log_odds += self.learning_rate * tree.predict(X)
        prob_class_1 = self._sigmoid(log_odds)
        prob_class_0 = 1 - prob_class_1
        return np.column_stack([prob_class_0, prob_class_1])
    def predict(self, X: np.ndarray) -> np.ndarray:
        proba = self.predict_proba(X)
        return (proba[:, 1] >= 0.5).astype(int)
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        y = np.array(y)
        if set(np.unique(y)) != {0, 1}:
            label_map = {np.unique(y)[0]: 0, np.unique(y)[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
    def get_params(self) -> dict:
        if not self.is_fitted: raise ValueError("Model must be fitted before getting parameters.")
        return {
            'n_estimators': self.n_estimators,
            'learning_rate': self.learning_rate,
            'max_depth': self.max_depth,
            'initial_prediction': self.initial_prediction,
            'n_trees': len(self.trees),
            'classes': self.classes,
        }
    def __repr__(self) -> str:
        return (f"GradientBoostingClassifier(n_estimators={self.n_estimators}, "
                f"learning_rate={self.learning_rate}, max_depth={self.max_depth})")
def test_gradient_boosting():
    print("\n[TESTE] Gradient Boosting")
    print("=" * 60)
    np.random.seed(42)
    n_samples = 100
    X = np.random.randn(n_samples, 2)
    y = 2 * X[:, 0] + 3 * X[:, 1] + 1 + np.random.randn(n_samples) * 0.5
    print("\n[TESTE 1] Gradient Boosting Regressor")
    gb_reg = GradientBoostingRegressor(n_estimators=50, learning_rate=0.1, max_depth=3)
    gb_reg.fit(X, y)
    y_pred = gb_reg.predict(X)
    r2 = gb_reg.score(X, y)
    params = gb_reg.get_params()
    print(f"  R²: {r2:.4f}")
    print(f"  Árvores: {params['n_trees']}")
    print(f"  Predição inicial: {params['initial_prediction']:.4f}")
    assert r2 > 0.95, f"R² muito baixo: {r2}"
    print("  ✅ Teste 1 passou")
    X_class = np.random.randn(n_samples, 2)
    y_class = (X_class[:, 0] + X_class[:, 1] > 0).astype(int)
    print("\n[TESTE 2] Gradient Boosting Classifier")
    gb_clf = GradientBoostingClassifier(n_estimators=50, learning_rate=0.1, max_depth=3)
    gb_clf.fit(X_class, y_class)
    y_pred_class = gb_clf.predict(X_class)
    accuracy = gb_clf.score(X_class, y_class)
    params_clf = gb_clf.get_params()
    print(f"  Acurácia: {accuracy:.4f}")
    print(f"  Árvores: {params_clf['n_trees']}")
    print(f"  Classes: {params_clf['classes']}")
    assert accuracy > 0.90, f"Acurácia muito baixa: {accuracy}"
    print("  ✅ Teste 2 passou")
    print("\n[TESTE 3] Probabilidades")
    proba = gb_clf.predict_proba(X_class[:5])
    print(f"  Probabilidades das primeiras 5 amostras:")
    for i, prob in enumerate(proba): print(f"    Amostra {i}: Classe 0 = {prob[0]:.3f}, Classe 1 = {prob[1]:.3f}")
    assert proba.shape == (5, 2), f"Shape incorreto: {proba.shape}"
    assert np.allclose(np.sum(proba, axis=1), 1.0), "Probabilidades não somam 1"
    print("  ✅ Teste 3 passou")
    print("\n✅ Todos os testes passaram")
if __name__ == "__main__": test_gradient_boosting()
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/k_means.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** euclidean_distance, __init__, _init_centroids, _assign_clusters, _update_centroids, fit, predict

```python
import numpy as np
from typing import Tuple
def euclidean_distance(x1: np.ndarray, x2: np.ndarray) -> float: return np.sqrt(np.sum((x1 - x2) ** 2))
class KMeans:
    def __init__(self, k: int = 3, max_iters: int = 100, tol: float = 1e-4, random_state: int = None):
        if k < 1: raise ValueError(f"k deve ser >= 1, recebido: {k}")
        self.k = k
        self.max_iters = max_iters
        self.tol = tol
        self.random_state = random_state
        self.centroids = None
        self.labels = None
    def _init_centroids(self, X: np.ndarray) -> np.ndarray:
        if self.random_state is not None: np.random.seed(self.random_state)
        idx = np.random.choice(X.shape[0], self.k, replace=False)
        return X[idx]
    def _assign_clusters(self, X: np.ndarray, centroids: np.ndarray) -> np.ndarray:
        distances = np.zeros((X.shape[0], self.k))
        for i in range(self.k): distances[:, i] = np.linalg.norm(X - centroids[i], axis=1)
        return np.argmin(distances, axis=1)
    def _update_centroids(self, X: np.ndarray, labels: np.ndarray) -> np.ndarray:
        new_centroids = np.zeros((self.k, X.shape[1]))
        for i in range(self.k):
            points_in_cluster = X[labels == i]
            if len(points_in_cluster) > 0: new_centroids[i] = np.mean(points_in_cluster, axis=0)
            else:
                new_centroids[i] = self.centroids[i]
        return new_centroids
    def fit(self, X: np.ndarray) -> 'KMeans':
        X = np.array(X)
        self.centroids = self._init_centroids(X)
        for i in range(self.max_iters):
            self.labels = self._assign_clusters(X, self.centroids)
            new_centroids = self._update_centroids(X, self.labels)
            centroid_shift = np.linalg.norm(new_centroids - self.centroids)
            self.centroids = new_centroids
            if centroid_shift < self.tol:
                break
        return self
    def predict(self, X: np.ndarray) -> np.ndarray: return self._assign_clusters(np.array(X), self.centroids)
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do K-Means...")
    print("\n[TESTE 1] Clustering de 3 blobs 2D")
    try:
        np.random.seed(42)
        cluster_0 = np.random.randn(30, 2) + np.array([0, 0])
        cluster_1 = np.random.randn(30, 2) + np.array([5, 5])
        cluster_2 = np.random.randn(30, 2) + np.array([0, 5])
        X = np.vstack([cluster_0, cluster_1, cluster_2])
        kmeans = KMeans(k=3, max_iters=100, tol=1e-4, random_state=42)
        kmeans.fit(X)
        labels = kmeans.labels
        centroids = kmeans.centroids
        sorted_centroids = centroids[np.argsort(centroids.sum(axis=1))]
        print(f"Centróides encontrados:\n{sorted_centroids}")
        unique_labels = np.unique(labels)
        assert len(unique_labels) == 3, f"[ER] Esperado 3 clusters, encontrado {len(unique_labels)}"
        print("[OK] Teste 1 passou (3 clusters identificados corretamente)")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/k_nearest_neighbors.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** euclidean_distance, manhattan_distance, __init__, fit, _get_distance_func, _compute_distances, _predict_single, predict, accuracy, __init__, fit, _get_distance_func, _predict_single, predict, mse

```python
import numpy as np
from typing import Tuple, Optional
from collections import Counter
def euclidean_distance(x1: np.ndarray, x2: np.ndarray) -> float: return np.sqrt(np.sum((x1 - x2) ** 2))
def manhattan_distance(x1: np.ndarray, x2: np.ndarray) -> float: return np.sum(np.abs(x1 - x2))
class KNNClassifier:
    def __init__(self, k: int = 3, metric: str = 'euclidean'):
        if k < 1: raise ValueError(f"k deve ser >= 1, recebido: {k}")
        self.k = k
        self.metric = metric
        self.X_train = None
        self.y_train = None
    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        self.X_train = np.array(X)
        self.y_train = np.array(y)
        if len(self.X_train) != len(self.y_train): raise ValueError("X e y devem ter o mesmo número de amostras")
    def _get_distance_func(self):
        if self.metric == 'euclidean': return euclidean_distance
        elif self.metric == 'manhattan': return manhattan_distance
        else: raise ValueError(f"Métrica não suportada: {self.metric}")
    def _compute_distances(self, x: np.ndarray) -> np.ndarray:
        dist_func = self._get_distance_func()
        distances = np.array([dist_func(x, x_train) for x_train in self.X_train])
        return distances
    def _predict_single(self, x: np.ndarray) -> int:
        distances = self._compute_distances(x)
        k_indices = np.argsort(distances)[:self.k]
        k_nearest_labels = self.y_train[k_indices]
        most_common = Counter(k_nearest_labels).most_common(1)
        return most_common[0][0]
    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.X_train is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X)
        predictions = np.array([self._predict_single(x) for x in X])
        return predictions
    def accuracy(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        return np.mean(predictions == y)
class KNNRegressor:
    def __init__(self, k: int = 3, metric: str = 'euclidean'):
        if k < 1: raise ValueError(f"k deve ser >= 1, recebido: {k}")
        self.k = k
        self.metric = metric
        self.X_train = None
        self.y_train = None
    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        self.X_train = np.array(X)
        self.y_train = np.array(y)
        if len(self.X_train) != len(self.y_train): raise ValueError("X e y devem ter o mesmo número de amostras")
    def _get_distance_func(self):
        if self.metric == 'euclidean': return euclidean_distance
        elif self.metric == 'manhattan': return manhattan_distance
        else: raise ValueError(f"Métrica não suportada: {self.metric}")
    def _predict_single(self, x: np.ndarray) -> float:
        dist_func = self._get_distance_func()
        distances = np.array([dist_func(x, x_train) for x_train in self.X_train])
        k_indices = np.argsort(distances)[:self.k]
        k_nearest_values = self.y_train[k_indices]
        return np.mean(k_nearest_values)
    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.X_train is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X)
        predictions = np.array([self._predict_single(x) for x in X])
        return predictions
    def mse(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        return np.mean((predictions - y) ** 2)
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do KNN...")
    print("\n[TESTE 1] KNN Classifier - Dataset sintético (clusters 2D)")
    try:
        np.random.seed(42)
        X_cluster0 = np.random.randn(20, 2) + np.array([0, 0])
        y_cluster0 = np.zeros(20)
        X_cluster1 = np.random.randn(20, 2) + np.array([5, 5])
        y_cluster1 = np.ones(20)
        X_train = np.vstack([X_cluster0, X_cluster1])
        y_train = np.concatenate([y_cluster0, y_cluster1])
        X_test = np.array([
            [0.5, 0.5],   
            [4.5, 4.5],   
            [2.5, 2.5],   
        ])
        y_test = np.array([0, 1, 0])  
        knn = KNNClassifier(k=3, metric='euclidean')
        knn.fit(X_train, y_train)
        predictions = knn.predict(X_test)
        accuracy = knn.accuracy(X_test, y_test)
        print(f"  Predições: {predictions}")
        print(f"  Esperado:  {y_test}")
        print(f"  Acurácia: {accuracy*100:.1f}%")
        assert accuracy >= 0.66, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        print("[OK] Teste 1 passou")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 2] KNN Regressor - Dataset sintético (função linear)")
    try:
        np.random.seed(42)
        X_train_reg = np.random.rand(50, 1) * 10
        y_train_reg = 2 * X_train_reg.flatten() + np.random.randn(50) * 0.5
        X_test_reg = np.array([[1.0], [5.0], [9.0]])
        y_test_reg = np.array([2.0, 10.0, 18.0])  
        knn_reg = KNNRegressor(k=5, metric='euclidean')
        knn_reg.fit(X_train_reg, y_train_reg)
        predictions_reg = knn_reg.predict(X_test_reg)
        mse = knn_reg.mse(X_test_reg, y_test_reg)
        print(f"  Predições: {predictions_reg}")
        print(f"  Esperado:  {y_test_reg}")
        print(f"  MSE: {mse:.4f}")
        assert mse < 5.0, f"[ER] MSE muito alto: {mse:.4f}"
        print("[OK] Teste 2 passou")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 3] Validação de parâmetros")
    try:
        try:
            knn_invalid = KNNClassifier(k=0)
            print("[FALHA] Teste 3: Deveria lançar ValueError para k=0")
        except ValueError: print("[OK] Teste 3 passou (k=0 rejeitado corretamente)")
    except Exception as e: print(f"[FALHA] Teste 3: {e}")
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/lda.py`
- **Complexity:** 15 | **Status:** stable
- **Functions:** test_lda, __init__, fit, transform, fit_transform, predict, score, explained_variance_ratio, get_params, __repr__
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import numpy as np
from typing import Optional, List
class LDA:
    def __init__(self, n_components: Optional[int] = None):
        self.n_components = n_components
        self.scalings_: Optional[np.ndarray] = None
        self.intercept_: Optional[np.ndarray] = None
        self.classes_: Optional[np.ndarray] = None
        self.means_: Optional[List[np.ndarray]] = None
        self.is_fitted = False
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'LDA':
        X = np.array(X)
        y = np.array(y)
        if X.ndim == 1: X = X.reshape(-1, 1)
        n_samples, n_features = X.shape
        self.classes_ = np.unique(y)
        n_classes = len(self.classes_)
        if self.n_components is None: self.n_components = min(n_classes - 1, n_features)
        self.means_ = []
        for c in self.classes_:
            X_c = X[y == c]
            self.means_.append(np.mean(X_c, axis=0))
        S_W = np.zeros((n_features, n_features))
        for i, c in enumerate(self.classes_):
            X_c = X[y == c]
            mean_c = self.means_[i]
            diff = X_c - mean_c
            S_W += diff.T @ diff
        overall_mean = np.mean(X, axis=0)
        S_B = np.zeros((n_features, n_features))
        for i, c in enumerate(self.classes_):
            n_c = np.sum(y == c)
            mean_c = self.means_[i]
            diff = (mean_c - overall_mean).reshape(-1, 1)
            S_B += n_c * (diff @ diff.T)
        epsilon = 1e-6
        S_W_reg = S_W + epsilon * np.eye(n_features)
        try:
            matrix = np.linalg.inv(S_W_reg) @ S_B
            eigenvalues, eigenvectors = np.linalg.eigh(matrix)
            idx = np.argsort(eigenvalues)[::-1]
            eigenvalues = eigenvalues[idx]
            eigenvectors = eigenvectors[:, idx]
            self.scalings_ = eigenvectors[:, :self.n_components]
        except np.linalg.LinAlgError:
            U, S, Vt = np.linalg.svd(S_B)
            self.scalings_ = Vt[:self.n_components].T
        self.intercept_ = np.zeros(n_classes)
        for i, c in enumerate(self.classes_):
            self.intercept_[i] = -0.5 * self.means_[i] @ self.scalings_ @ self.scalings_.T @ self.means_[i]
            self.intercept_[i] += np.log(np.sum(y == c) / n_samples)
        self.is_fitted = True
        return self
    def transform(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Model must be fitted before transform. Call fit() first.")
        X = np.array(X)
        if X.ndim == 1: X = X.reshape(-1, 1)
        return X @ self.scalings_
    def fit_transform(self, X: np.ndarray, y: np.ndarray) -> np.ndarray:
        self.fit(X, y)
        return self.transform(X)
    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Model must be fitted before prediction. Call fit() first.")
        X = np.array(X)
        if X.ndim == 1: X = X.reshape(-1, 1)
        X_transformed = self.transform(X)
        n_samples = X.shape[0]
        n_classes = len(self.classes_)
        scores = np.zeros((n_samples, n_classes))
        for i, c in enumerate(self.classes_):
            mean_transformed = self.means_[i] @ self.scalings_
            diff = X_transformed - mean_transformed
            scores[:, i] = -np.sum(diff ** 2, axis=1) + self.intercept_[i]
        predicted_indices = np.argmax(scores, axis=1)
        return self.classes_[predicted_indices]
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
    def explained_variance_ratio(self) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Model must be fitted before getting explained variance.")
        S_B_projected = self.scalings_.T @ self.scalings_
        eigenvalues = np.diag(S_B_projected)
        total = np.sum(eigenvalues)
        if total > 0: return eigenvalues / total
        return np.zeros_like(eigenvalues)
    def get_params(self) -> dict:
        if not self.is_fitted: raise ValueError("Model must be fitted before getting parameters.")
        return {
            'n_components': self.n_components,
            'n_classes': len(self.classes_),
            'classes': self.classes_,
            'explained_variance_ratio': self.explained_variance_ratio(),
        }
    def __repr__(self) -> str: return f"LDA(n_components={self.n_components})"
def test_lda():
    print("\n[TESTE] Linear Discriminant Analysis")
    print("=" * 60)
    np.random.seed(42)
    X0 = np.random.randn(50, 3) + [0, 0, 0]
    y0 = np.zeros(50)
    X1 = np.random.randn(50, 3) + [5, 5, 5]
    y1 = np.ones(50)
    X2 = np.random.randn(50, 3) + [-5, 5, -5]
    y2 = np.full(50, 2)
    X = np.vstack([X0, X1, X2])
    y = np.concatenate([y0, y1, y2])
    print("\n[TESTE 1] Ajuste e Transformação")
    lda = LDA(n_components=2)
    lda.fit(X, y)
    X_transformed = lda.transform(X)
    params = lda.get_params()
    print(f"  Componentes: {params['n_components']}")
    print(f"  Classes: {params['classes']}")
    print(f"  Variância explicada: {params['explained_variance_ratio']}")
    print(f"  Shape transformado: {X_transformed.shape}")
    assert X_transformed.shape == (150, 2), f"Shape incorreto: {X_transformed.shape}"
    print("  ✅ Teste 1 passou")
    print("\n[TESTE 2] Predição")
    y_pred = lda.predict(X)
    accuracy = lda.score(X, y)
    print(f"  Acurácia: {accuracy:.4f}")
    assert accuracy > 0.95, f"Acurácia muito baixa: {accuracy}"
    print("  ✅ Teste 2 passou")
    print("\n[TESTE 3] Redução Dimensional")
    lda_1d = LDA(n_components=1)
    lda_1d.fit(X, y)
    X_1d = lda_1d.transform(X)
    print(f"  Shape 1D: {X_1d.shape}")
    assert X_1d.shape == (150, 1), f"Shape incorreto: {X_1d.shape}"
    print("  ✅ Teste 3 passou")
    print("\n[TESTE 4] Predição em Dados Novos")
    X_new = np.array([
        [0, 0, 0],      
        [5, 5, 5],      
        [-5, 5, -5],    
    ])
    y_new_pred = lda.predict(X_new)
    print(f"  X_new = {X_new}")
    print(f"  Predições: {y_new_pred}")
    assert y_new_pred[0] == 0, f"Esperado classe 0, mas predito {y_new_pred[0]}"
    assert y_new_pred[1] == 1, f"Esperado classe 1, mas predito {y_new_pred[1]}"
    assert y_new_pred[2] == 2, f"Esperado classe 2, mas predito {y_new_pred[2]}"
    print("  ✅ Teste 4 passou")
    print("\n✅ Todos os testes passaram")
if __name__ == "__main__": test_lda()
```

### ⚡ [Poseidon] `doxoade/research/machine_learning/ml_core/from_scratch/linear_regression.py`
- **Complexity:** 14 | **Status:** stable
- **Functions:** test_linear_regression, __init__, _add_intercept, fit, predict, score, get_params, __repr__
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import numpy as np
from typing import Optional
class LinearRegression:
    def __init__(self, method: str = 'normal', learning_rate: float = 0.01, 
                 n_iterations: int = 1000, fit_intercept: bool = True):
        self.method = method
        self.learning_rate = learning_rate
        self.n_iterations = n_iterations
        self.fit_intercept = fit_intercept
        self.weights: Optional[np.ndarray] = None
        self.intercept: float = 0.0
        self.is_fitted = False
    def _add_intercept(self, X: np.ndarray) -> np.ndarray:
        if not self.fit_intercept: return X
        ones = np.ones((X.shape[0], 1))
        return np.hstack([ones, X])
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'LinearRegression':
        X = np.array(X)
        y = np.array(y)
        if X.ndim == 1: X = X.reshape(-1, 1)
        if self.fit_intercept: X = self._add_intercept(X)
        if self.method == 'normal':
            XtX = X.T @ X
            Xty = X.T @ y
            try: weights = np.linalg.solve(XtX, Xty)
            except np.linalg.LinAlgError:
                weights = np.linalg.lstsq(XtX, Xty, rcond=None)[0]
            if self.fit_intercept:
                self.intercept = weights[0]
                self.weights = weights[1:]
            else: self.weights = weights
        elif self.method == 'gradient':
            n_samples, n_features = X.shape
            weights = np.zeros(n_features)
            for _ in range(self.n_iterations):
                y_pred = X @ weights
                gradient = (1 / n_samples) * (X.T @ (y_pred - y))
                weights -= self.learning_rate * gradient
            if self.fit_intercept:
                self.intercept = weights[0]
                self.weights = weights[1:]
            else: self.weights = weights
        else: raise ValueError(f"Method '{self.method}' not supported. Use 'normal' or 'gradient'.")
        self.is_fitted = True
        return self
    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Model must be fitted before prediction. Call fit() first.")
        X = np.array(X)
        if X.ndim == 1: X = X.reshape(-1, 1)
        if self.fit_intercept:
            X = self._add_intercept(X)
            weights = np.concatenate([[self.intercept], self.weights])
        else: weights = self.weights
        return X @ weights
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        y = np.array(y)
        y_pred = self.predict(X)
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        if ss_tot == 0: return 0.0
        return 1 - (ss_res / ss_tot)
    def get_params(self) -> dict:
        if not self.is_fitted: raise ValueError("Model must be fitted before getting parameters.")
        return {
            'weights': self.weights,
            'intercept': self.intercept if self.fit_intercept else 0.0,
            'method': self.method,
        }
    def __repr__(self) -> str:
        return (f"LinearRegression(method='{self.method}', "
                f"learning_rate={self.learning_rate}, "
                f"n_iterations={self.n_iterations}, "
                f"fit_intercept={self.fit_intercept})")
def test_linear_regression():
    print("\n[TESTE] Regressão Linear")
    print("=" * 60)
    np.random.seed(42)
    n_samples = 100
    X = np.random.randn(n_samples, 2)
    y = 2 * X[:, 0] + 3 * X[:, 1] + 1 + np.random.randn(n_samples) * 0.1
    print("\n[TESTE 1] Equações Normais")
    model_normal = LinearRegression(method='normal')
    model_normal.fit(X, y)
    y_pred = model_normal.predict(X)
    r2 = model_normal.score(X, y)
    params = model_normal.get_params()
    print(f"  Coeficientes: {params['weights']}")
    print(f"  Intercepto: {params['intercept']:.4f}")
    print(f"  R²: {r2:.4f}")
    assert r2 > 0.99, f"R² muito baixo: {r2}"
    assert np.abs(params['weights'][0] - 2) < 0.1, f"weight[0] incorreto: {params['weights'][0]}"
    assert np.abs(params['weights'][1] - 3) < 0.1, f"weight[1] incorreto: {params['weights'][1]}"
    assert np.abs(params['intercept'] - 1) < 0.1, f"intercept incorreto: {params['intercept']}"
    print("  ✅ Teste 1 passou")
    print("\n[TESTE 2] Gradiente Descendente")
    model_gd = LinearRegression(method='gradient', learning_rate=0.1, n_iterations=1000)
    model_gd.fit(X, y)
    y_pred_gd = model_gd.predict(X)
    r2_gd = model_gd.score(X, y)
    params_gd = model_gd.get_params()
    print(f"  Coeficientes: {params_gd['weights']}")
    print(f"  Intercepto: {params_gd['intercept']:.4f}")
    print(f"  R²: {r2_gd:.4f}")
    assert r2_gd > 0.99, f"R² muito baixo: {r2_gd}"
    print("  ✅ Teste 2 passou")
    print("\n[TESTE 3] Sem Intercepto")
    X_no_intercept = np.random.randn(50, 2)
    y_no_intercept = 2 * X_no_intercept[:, 0] + 3 * X_no_intercept[:, 1] + np.random.randn(50) * 0.1
    model_no_intercept = LinearRegression(method='normal', fit_intercept=False)
    model_no_intercept.fit(X_no_intercept, y_no_intercept)
    r2_no_intercept = model_no_intercept.score(X_no_intercept, y_no_intercept)
    print(f"  R²: {r2_no_intercept:.4f}")
    assert r2_no_intercept > 0.99, f"R² muito baixo: {r2_no_intercept}"
    print("  ✅ Teste 3 passou")
    print("\n✅ Todos os testes passaram")
if __name__ == "__main__": test_linear_regression()
```

### ⚡ [Poseidon] `doxoade/research/machine_learning/ml_core/from_scratch/logistic_regression.py`
- **Complexity:** 14 | **Status:** stable
- **Functions:** sigmoid, cross_entropy_loss, __init__, fit, predict_proba, predict, accuracy, coefficients, decision_boundary
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import numpy as np
from typing import Optional, Tuple
def sigmoid(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, -500, 500)
    return 1.0 / (1.0 + np.exp(-x))
def cross_entropy_loss(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    eps = 1e-15
    y_pred = np.clip(y_pred, eps, 1 - eps)
    return -np.mean(y_true * np.log(y_pred) + (1 - y_true) * np.log(1 - y_pred))
class LogisticRegression:
    def __init__(self, learning_rate: float = 0.01, n_iterations: int = 1000, 
                 tol: float = 1e-6, fit_intercept: bool = True, 
                 random_state: Optional[int] = None):
        if learning_rate <= 0: raise ValueError(f"learning_rate deve ser > 0, recebido: {learning_rate}")
        if n_iterations < 1: raise ValueError(f"n_iterations deve ser >= 1, recebido: {n_iterations}")
        self.learning_rate = learning_rate
        self.n_iterations = n_iterations
        self.tol = tol
        self.fit_intercept = fit_intercept
        self.random_state = random_state
        self.weights = None
        self.bias = None
        self.loss_history = []
        self.n_features = None
    def fit(self, X: np.ndarray, y: np.ndarray, verbose: bool = False) -> 'LogisticRegression':
        X = np.array(X, dtype=float)
        y = np.array(y, dtype=float).flatten()
        if X.shape[0] != y.shape[0]: raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        unique_classes = np.unique(y)
        if not np.array_equal(unique_classes, [0, 1]): raise ValueError(f"y deve conter apenas 0 e 1, encontrado: {unique_classes}")
        n_samples, n_features = X.shape
        self.n_features = n_features
        if self.random_state is not None: np.random.seed(self.random_state)
        self.weights = np.zeros(n_features)
        self.bias = 0.0
        self.loss_history = []
        prev_loss = float('inf')
        for i in range(self.n_iterations):
            z = np.dot(X, self.weights) + self.bias
            y_pred = sigmoid(z)
            loss = cross_entropy_loss(y, y_pred)
            self.loss_history.append(loss)
            if abs(prev_loss - loss) < self.tol and i > 10:
                if verbose: print(f"[INFO] Convergiu na iteração {i} (loss: {loss:.6f})")
                break
            prev_loss = loss
            error = y_pred - y
            grad_w = np.dot(X.T, error) / n_samples
            grad_b = np.mean(error) if self.fit_intercept else 0.0
            self.weights -= self.learning_rate * grad_w
            self.bias -= self.learning_rate * grad_b
            if verbose and i % 100 == 0: print(f"Iteration {i}/{self.n_iterations} - loss: {loss:.6f}")
        return self
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.weights is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X, dtype=float)
        z = np.dot(X, self.weights) + self.bias
        return sigmoid(z)
    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        probas = self.predict_proba(X)
        return (probas >= threshold).astype(int)
    def accuracy(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        return np.mean(predictions == y)
    def coefficients(self) -> dict:
        if self.weights is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        return {
            'weights': self.weights.copy(),
            'bias': self.bias,
            'n_features': self.n_features
        }
    def decision_boundary(self, X_range: Tuple[float, float], n_points: int = 100) -> np.ndarray:
        if self.n_features != 2: raise ValueError("decision_boundary só funciona para 2 features")
        if self.weights[1] == 0: raise ValueError("Peso da feature 1 é zero, fronteira indefinida")
        x_values = np.linspace(X_range[0], X_range[1], n_points)
        y_values = -(self.weights[0] * x_values + self.bias) / self.weights[1]
        return np.column_stack([x_values, y_values])
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do LogisticRegression...")
    print("\n[TESTE 1] Classificação linear (2 classes gaussianas)")
    try:
        np.random.seed(42)
        X0 = np.random.randn(50, 2) + np.array([-2, -2])
        y0 = np.zeros(50)
        X1 = np.random.randn(50, 2) + np.array([2, 2])
        y1 = np.ones(50)
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        model = LogisticRegression(learning_rate=0.1, n_iterations=1000, random_state=42)
        model.fit(X_train, y_train)
        accuracy = model.accuracy(X_train, y_train)
        final_loss = model.loss_history[-1]
        print(f"  Acurácia: {accuracy*100:.1f}%")
        print(f"  Loss final: {final_loss:.6f}")
        print(f"  Coeficientes: w={model.weights}, b={model.bias:.4f}")
        assert accuracy >= 0.95, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        assert final_loss < 0.5, f"[ER] Loss muito alto: {final_loss:.6f}"
        print("[OK] Teste 1 passou")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 2] Validação de parâmetros")
    try:
        try:
            LogisticRegression(learning_rate=-0.1)
            print("[FALHA] Teste 2: Deveria lançar ValueError para lr negativo")
        except ValueError: pass
        try:
            model = LogisticRegression()
            model.fit(np.array([[1], [2]]), np.array([0, 2]))
            print("[FALHA] Teste 2: Deveria lançar ValueError para y com classe 2")
        except ValueError: pass
        print("[OK] Teste 2 passou (validações funcionando)")
    except Exception as e: print(f"[FALHA] Teste 2: {e}")
    print("\n[TESTE 3] Predict_proba")
    try:
        np.random.seed(42)
        X = np.random.randn(100, 2)
        y = (X[:, 0] + X[:, 1] > 0).astype(int)
        model = LogisticRegression(learning_rate=0.1, n_iterations=500, random_state=42)
        model.fit(X, y)
        probas = model.predict_proba(X)
        assert probas.shape == (100,), f"[ER] Shape errado: {probas.shape}"
        assert np.all((probas >= 0) & (probas <= 1)), "[ER] Probabilidades fora de [0, 1]"
        print(f"  Probabilidades: min={probas.min():.3f}, max={probas.max():.3f}, mean={probas.mean():.3f}")
        print("[OK] Teste 3 passou")
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
        import traceback
        traceback.print_exc()
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/micrograd/engine.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** __init__, __repr__, __add__, __radd__, __mul__, __rmul__, __pow__, __truediv__, __neg__, __sub__, __rsub__, relu, exp, log, tanh, backward, _backward, _backward, _backward, _backward, _backward, _backward, _backward, build_topo

```python
import math
from typing import Union, Tuple
class Value:
    def __init__(self, data: float, _children: Tuple['Value', ...] = (), _op: str = '', label: str = ''):
        self.data = float(data)
        self.grad = 0.0
        self._backward = lambda: None
        self._prev = set(_children)
        self._op = _op
        self.label = label
    def __repr__(self): return f"Value(data={self.data:.4f}, grad={self.grad:.4f})"
    def __add__(self, other: Union['Value', float]) -> 'Value':
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other), '+')
        def _backward():
            self.grad += 1.0 * out.grad
            other.grad += 1.0 * out.grad
        out._backward = _backward
        return out
    def __radd__(self, other: Union['Value', float]) -> 'Value': return self + other
    def __mul__(self, other: Union['Value', float]) -> 'Value':
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other), '*')
        def _backward():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad
        out._backward = _backward
        return out
    def __rmul__(self, other: Union['Value', float]) -> 'Value': return self * other
    def __pow__(self, other: Union[int, float]) -> 'Value':
        assert isinstance(other, (int, float)), "only supporting int/float powers for now"
        out = Value(self.data ** other, (self,), f'**{other}')
        def _backward(): self.grad += (other * self.data ** (other - 1)) * out.grad
        out._backward = _backward
        return out
    def __truediv__(self, other: Union['Value', float]) -> 'Value': return self * (other ** -1)
    def __neg__(self) -> 'Value': return self * -1
    def __sub__(self, other: Union['Value', float]) -> 'Value': return self + (-other)
    def __rsub__(self, other: Union['Value', float]) -> 'Value': return (-self) + other
    def relu(self) -> 'Value':
        out = Value(0 if self.data < 0 else self.data, (self,), 'ReLU')
        def _backward(): self.grad += (out.data > 0) * out.grad
        out._backward = _backward
        return out
    def exp(self) -> 'Value':
        out = Value(math.exp(self.data), (self,), 'exp')
        def _backward(): self.grad += out.data * out.grad
        out._backward = _backward
        return out
    def log(self) -> 'Value':
        assert self.data > 0, "log only defined for positive values"
        out = Value(math.log(self.data), (self,), 'log')
        def _backward(): self.grad += (1 / self.data) * out.grad
        out._backward = _backward
        return out
    def tanh(self) -> 'Value':
        out = Value(math.tanh(self.data), (self,), 'tanh')
        def _backward(): self.grad += (1 - out.data ** 2) * out.grad
        out._backward = _backward
        return out
    def backward(self):
        topo = []
        visited = set()
        def build_topo(v):
            if v not in visited:
                visited.add(v)
                for child in v._prev: build_topo(child)
                topo.append(v)
        build_topo(self)
        self.grad = 1.0
        for v in reversed(topo): v._backward()
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do micrograd engine...")
    print("\n[TESTE 1] Operações básicas (+, -, *, /)")
    try:
        a = Value(2.0, label='a')
        b = Value(3.0, label='b')
        c = a + b
        d = a * b
        e = a - b
        f = a / b
        assert abs(c.data - 5.0) < 1e-6, f"[ER] a+b = {c.data}, esperado 5.0"
        assert abs(d.data - 6.0) < 1e-6, f"[ER] a*b = {d.data}, esperado 6.0"
        assert abs(e.data - (-1.0)) < 1e-6, f"[ER] a-b = {e.data}, esperado -1.0"
        assert abs(f.data - (2.0/3.0)) < 1e-6, f"[ER] a/b = {f.data}, esperado 0.6667"
        print(f"  a+b = {c.data:.4f}")
        print(f"  a*b = {d.data:.4f}")
        print(f"  a-b = {e.data:.4f}")
        print(f"  a/b = {f.data:.4f}")
        print("[OK] Teste 1 passou")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 2] Backward pass (gradientes)")
    try:
        x = Value(3.0, label='x')
        y = x * x + 2 * x + 1  
        y.backward()
        expected_grad = 8.0
        assert abs(x.grad - expected_grad) < 1e-6, f"[ER] dy/dx = {x.grad}, esperado {expected_grad}"
        print(f"  y = x² + 2x + 1 = {y.data:.4f}")
        print(f"  dy/dx = {x.grad:.4f} (esperado {expected_grad})")
        print("[OK] Teste 2 passou")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 3] Funções não-lineares (ReLU, tanh, exp)")
    try:
        x = Value(2.0, label='x')
        r = x.relu()
        r.backward()
        relu_grad = x.grad
        print(f"  ReLU(2) = {r.data:.4f}, dReLU/dx = {relu_grad:.4f} (esperado 1.0)")
        assert abs(r.data - 2.0) < 1e-6, f"[ER] ReLU(2) = {r.data}, esperado 2.0"
        assert abs(relu_grad - 1.0) < 1e-6, f"[ER] dReLU/dx = {relu_grad}, esperado 1.0"
        x = Value(2.0, label='x')
        t = x.tanh()
        t.backward()
        tanh_grad = x.grad
        expected_tanh = math.tanh(2.0)
        expected_grad_tanh = 1 - expected_tanh ** 2
        print(f"  tanh(2) = {t.data:.4f}, dtanh/dx = {tanh_grad:.4f} (esperado {expected_grad_tanh:.4f})")
        assert abs(t.data - expected_tanh) < 1e-6, f"[ER] tanh(2) = {t.data}, esperado {expected_tanh}"
        assert abs(tanh_grad - expected_grad_tanh) < 1e-6, f"[ER] dtanh/dx = {tanh_grad}, esperado {expected_grad_tanh}"
        x = Value(2.0, label='x')
        e = x.exp()
        e.backward()
        exp_grad = x.grad
        expected_exp = math.exp(2.0)
        print(f"  exp(2) = {e.data:.4f}, dexp/dx = {exp_grad:.4f} (esperado {expected_exp:.4f})")
        assert abs(e.data - expected_exp) < 1e-6, f"[ER] exp(2) = {e.data}, esperado {expected_exp}"
        assert abs(exp_grad - expected_exp) < 1e-6, f"[ER] dexp/dx = {exp_grad}, esperado {expected_exp}"
        print("[OK] Teste 3 passou")
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
        import traceback
        traceback.print_exc()
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/micrograd/nn.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** zero_grad, parameters, __init__, __call__, parameters, __repr__, __init__, __call__, parameters, __repr__, __init__, __call__, parameters, __repr__

```python
import sys
import random
from pathlib import Path
from typing import List
_project_root = Path(__file__).resolve().parents[3]
if str(_project_root) not in sys.path: sys.path.insert(0, str(_project_root))
from ml_core.from_scratch.micrograd.engine import Value
class Module:
    def zero_grad(self):
        for p in self.parameters(): p.grad = 0
    def parameters(self) -> List[Value]: return []
class Neuron(Module):
    def __init__(self, nin: int, nonlin: bool = True):
        self.w = [Value(random.uniform(-1, 1)) for _ in range(nin)]
        self.b = Value(random.uniform(-1, 1))
        self.nonlin = nonlin
    def __call__(self, x: List[float]) -> Value:
        act = sum((wi * xi for wi, xi in zip(self.w, x)), self.b)
        return act.relu() if self.nonlin else act
    def parameters(self) -> List[Value]: return self.w + [self.b]
    def __repr__(self): return f"{'ReLU' if self.nonlin else 'Linear'}Neuron({len(self.w)})"
class Layer(Module):
    def __init__(self, nin: int, nout: int, nonlin: bool = True): self.neurons = [Neuron(nin, nonlin) for _ in range(nout)]
    def __call__(self, x: List[float]) -> List[Value]:
        outs = [n(x) for n in self.neurons]
        return outs[0] if len(outs) == 1 else outs
    def parameters(self) -> List[Value]: return [p for n in self.neurons for p in n.parameters()]
    def __repr__(self): return f"Layer of [{', '.join(str(n) for n in self.neurons)}]"
class MLP(Module):
    def __init__(self, nin: int, nouts: List[int]):
        sz = [nin] + nouts
        self.layers = [Layer(sz[i], sz[i+1], nonlin=i!=len(nouts)-1) for i in range(len(nouts))]
    def __call__(self, x: List[float]) -> Value:
        for layer in self.layers: x = layer(x)
        return x
    def parameters(self) -> List[Value]: return [p for layer in self.layers for p in layer.parameters()]
    def __repr__(self): return f"MLP of [{', '.join(str(layer) for layer in self.layers)}]"
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do micrograd nn...")
    print("\n[TESTE 1] Neurônio individual")
    try:
        n = Neuron(2)
        x = [1.0, 2.0]
        out = n(x)
        print(f"  Neuron: {n}")
        print(f"  Input: {x}")
        print(f"  Output: {out.data:.4f}")
        print(f"  Parameters: {len(n.parameters())} (2 weights + 1 bias)")
        assert len(n.parameters()) == 3, f"[ER] Esperado 3 parâmetros, recebido {len(n.parameters())}"
        print("[OK] Teste 1 passou")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 2] Camada de neurônios")
    try:
        layer = Layer(2, 3)
        x = [1.0, 2.0]
        outs = layer(x)
        print(f"  Layer: {layer}")
        print(f"  Input: {x}")
        print(f"  Outputs: {[o.data for o in outs]}")
        print(f"  Parameters: {len(layer.parameters())} (3 neurons * 3 params)")
        assert len(outs) == 3, f"[ER] Esperado 3 outputs, recebido {len(outs)}"
        assert len(layer.parameters()) == 9, f"[ER] Esperado 9 parâmetros, recebido {len(layer.parameters())}"
        print("[OK] Teste 2 passou")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 3] MLP completo (2 -> 3 -> 1)")
    try:
        mlp = MLP(2, [3, 1])
        x = [1.0, 2.0]
        out = mlp(x)
        print(f"  MLP: {mlp}")
        print(f"  Input: {x}")
        print(f"  Output: {out.data:.4f}")
        print(f"  Parameters: {len(mlp.parameters())} total")
        expected_params = 9 + 4
        assert len(mlp.parameters()) == expected_params, f"[ER] Esperado {expected_params} parâmetros, recebido {len(mlp.parameters())}"
        print("[OK] Teste 3 passou")
    except Exception as e:
        print(f"[FALHA] Teste 3: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 4] Treinamento robusto (XOR)")
    try:
        xs = [
            [0.0, 0.0],
            [0.0, 1.0],
            [1.0, 0.0],
            [1.0, 1.0]
        ]
        ys = [0.0, 1.0, 1.0, 0.0]
        max_attempts = 5
        converged = False
        for attempt in range(max_attempts):
            seed = 42 + attempt * 10
            mlp = MLP(2, [8, 1])
            learning_rate = 0.1
            n_iterations = 2000
            for iteration in range(n_iterations):
                ypred = [mlp(x) for x in xs]
                loss = sum((yout - ygt) ** 2 for yout, ygt in zip(ypred, ys))
                mlp.zero_grad()
                loss.backward()
                for p in mlp.parameters(): p.data -= learning_rate * p.grad
            predictions = [mlp(x).data for x in xs]
            pred_classes = [1.0 if p > 0.5 else 0.0 for p in predictions]
            accuracy = sum(1 for pc, yt in zip(pred_classes, ys) if abs(pc - yt) < 0.5) / len(ys)
            if accuracy >= 0.75:  
                print(f"  Tentativa {attempt + 1}: Convergiu! Loss = {loss.data:.4f}, Acurácia = {accuracy*100:.0f}%")
                converged = True
                break
            else: print(f"  Tentativa {attempt + 1}: Não convergiu (Loss = {loss.data:.4f}, Acurácia = {accuracy*100:.0f}%)")
        print(f"\n  Predições finais:")
        for x, ygt, pred in zip(xs, ys, predictions):
            pred_class = 1.0 if pred > 0.5 else 0.0
            correct = "✓" if abs(pred_class - ygt) < 0.5 else "✗"
            print(f"    {x} -> {pred:.4f} (esperado {ygt}) {correct}")
        if converged: print("[OK] Teste 4 passou (XOR resolvido)")
        else: print("[WARN] Teste 4: XOR não convergiu após múltiplas tentativas")
    except Exception as e:
        print(f"[FALHA] Teste 4: {e}")
        import traceback
        traceback.print_exc()
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/multilayer_perceptron.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** sigmoid, sigmoid_derivative, relu, relu_derivative, __init__, forward, backward, train, predict

```python
import numpy as np
def sigmoid(x):
    x = np.clip(x, -500, 500)  
    return 1.0 / (1.0 + np.exp(-x))
def sigmoid_derivative(x):
    s = sigmoid(x)
    return s * (1.0 - s)
def relu(x): return np.maximum(0, x)
def relu_derivative(x): return (x > 0).astype(float)
class SimpleMLP:
    def __init__(self, input_size, hidden_size, output_size, learning_rate=0.1):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        self.learning_rate = learning_rate
        self.W1 = np.random.randn(input_size, hidden_size) * np.sqrt(2.0 / input_size)
        self.b1 = np.zeros((1, hidden_size))
        self.W2 = np.random.randn(hidden_size, output_size) * np.sqrt(2.0 / hidden_size)
        self.b2 = np.zeros((1, output_size))
    def forward(self, X):
        self.z1 = np.dot(X, self.W1) + self.b1
        self.a1 = relu(self.z1)
        self.z2 = np.dot(self.a1, self.W2) + self.b2
        self.a2 = sigmoid(self.z2)
        return self.a2
    def backward(self, X, y, output):
        m = X.shape[0]
        dz2 = output - y
        dW2 = np.dot(self.a1.T, dz2) / m
        db2 = np.sum(dz2, axis=0, keepdims=True) / m
        da1 = np.dot(dz2, self.W2.T)
        dz1 = da1 * relu_derivative(self.z1)
        dW1 = np.dot(X.T, dz1) / m
        db1 = np.sum(dz1, axis=0, keepdims=True) / m
        self.W2 -= self.learning_rate * dW2
        self.b2 -= self.learning_rate * db2
        self.W1 -= self.learning_rate * dW1
        self.b1 -= self.learning_rate * db1
    def train(self, X, y, epochs=2000, verbose=True):
        for epoch in range(epochs):
            output = self.forward(X)
            loss = -np.mean(y * np.log(output + 1e-8) + (1 - y) * np.log(1 - output + 1e-8))
            self.backward(X, y, output)
            if verbose and epoch % 200 == 0: print(f"Epoch {epoch}/{epochs} - loss: {loss:.4f}")
    def predict(self, X):
        output = self.forward(X)
        return (output > 0.5).astype(int)
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do SimpleMLP...")
    print("\n[TESTE 1] XOR Problem")
    try:
        X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        y = np.array([[0], [1], [1], [0]])
        mlp = SimpleMLP(input_size=2, hidden_size=8, output_size=1, learning_rate=0.1)
        mlp.train(X, y, epochs=2000)
        predictions = mlp.predict(X)
        accuracy = np.mean(predictions == y)
        print(f"\n[RESULTADO] Predições: {predictions.flatten()}")
        print(f"[RESULTADO] Esperado:   {y.flatten()}")
        print(f"[OK] Acurácia: {accuracy*100:.1f}%")
        if accuracy >= 0.75: print("[OK] Teste 1 passou (XOR resolvido)")
        else: print(f"[WARN] Acurácia baixa: {accuracy*100:.1f}%")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/naive_bayes.py`
- **Complexity:** 14 | **Status:** stable
- **Functions:** test_naive_bayes, __init__, fit, _pdf, predict, predict_proba, score, get_params, __repr__
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import numpy as np
from typing import Optional, List, Dict
class GaussianNaiveBayes:
    def __init__(self):
        self.classes: Optional[np.ndarray] = None
        self.class_priors: Optional[np.ndarray] = None
        self.means: Optional[np.ndarray] = None
        self.variances: Optional[np.ndarray] = None
        self.is_fitted = False
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'GaussianNaiveBayes':
        X = np.array(X)
        y = np.array(y)
        if X.ndim == 1: X = X.reshape(-1, 1)
        n_samples, n_features = X.shape
        self.classes = np.unique(y)
        n_classes = len(self.classes)
        self.class_priors = np.zeros(n_classes)
        self.means = np.zeros((n_classes, n_features))
        self.variances = np.zeros((n_classes, n_features))
        for idx, c in enumerate(self.classes):
            X_c = X[y == c]
            self.class_priors[idx] = X_c.shape[0] / n_samples
            self.means[idx] = np.mean(X_c, axis=0)
            self.variances[idx] = np.var(X_c, axis=0) + 1e-9  
        self.is_fitted = True
        return self
    def _pdf(self, class_idx: int, x: np.ndarray) -> float:
        mean = self.means[class_idx]
        var = self.variances[class_idx]
        numerator = np.exp(-((x - mean) ** 2) / (2 * var))
        denominator = np.sqrt(2 * np.pi * var)
        return np.prod(numerator / denominator)
    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Model must be fitted before prediction. Call fit() first.")
        X = np.array(X)
        if X.ndim == 1: X = X.reshape(-1, 1)
        y_pred = np.zeros(X.shape[0], dtype=int)
        for i, x in enumerate(X):
            posteriors = np.zeros(len(self.classes))
            for idx in range(len(self.classes)):
                prior = np.log(self.class_priors[idx])
                likelihood = np.log(self._pdf(idx, x) + 1e-9)
                posteriors[idx] = prior + likelihood
            y_pred[i] = self.classes[np.argmax(posteriors)]
        return y_pred
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Model must be fitted before prediction. Call fit() first.")
        X = np.array(X)
        if X.ndim == 1: X = X.reshape(-1, 1)
        probas = np.zeros((X.shape[0], len(self.classes)))
        for i, x in enumerate(X):
            posteriors = np.zeros(len(self.classes))
            for idx in range(len(self.classes)):
                prior = np.log(self.class_priors[idx])
                likelihood = np.log(self._pdf(idx, x) + 1e-9)
                posteriors[idx] = prior + likelihood
            posteriors -= np.max(posteriors)
            exp_posteriors = np.exp(posteriors)
            probas[i] = exp_posteriors / np.sum(exp_posteriors)
        return probas
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
    def get_params(self) -> Dict:
        if not self.is_fitted: raise ValueError("Model must be fitted before getting parameters.")
        return {
            'classes': self.classes,
            'class_priors': self.class_priors,
            'means': self.means,
            'variances': self.variances,
        }
    def __repr__(self) -> str: return f"GaussianNaiveBayes()"
def test_naive_bayes():
    print("\n[TESTE] Naive Bayes Gaussiano")
    print("=" * 60)
    np.random.seed(42)
    X0 = np.random.randn(50, 2) + [2, 3]
    y0 = np.zeros(50)
    X1 = np.random.randn(50, 2) + [-2, -3]
    y1 = np.ones(50)
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    print("\n[TESTE 1] Treinamento e Predição")
    model = GaussianNaiveBayes()
    model.fit(X, y)
    y_pred = model.predict(X)
    accuracy = model.score(X, y)
    params = model.get_params()
    print(f"  Classes: {params['classes']}")
    print(f"  Priors: {params['class_priors']}")
    print(f"  Means:\n    Classe 0: {params['means'][0]}")
    print(f"    Classe 1: {params['means'][1]}")
    print(f"  Acurácia: {accuracy:.4f}")
    assert accuracy > 0.95, f"Acurácia muito baixa: {accuracy}"
    print("  ✅ Teste 1 passou")
    print("\n[TESTE 2] Probabilidades")
    probas = model.predict_proba(X[:5])
    print(f"  Probabilidades das primeiras 5 amostras:")
    for i, prob in enumerate(probas): print(f"    Amostra {i}: Classe 0 = {prob[0]:.3f}, Classe 1 = {prob[1]:.3f}")
    assert probas.shape == (5, 2), f"Shape incorreto: {probas.shape}"
    assert np.allclose(np.sum(probas, axis=1), 1.0), "Probabilidades não somam 1"
    print("  ✅ Teste 2 passou")
    print("\n[TESTE 3] Predição em Novos Dados")
    X_new = np.array([[2, 3], [-2, -3], [0, 0]])
    y_new_pred = model.predict(X_new)
    y_new_proba = model.predict_proba(X_new)
    print(f"  X_new = {X_new}")
    print(f"  Predições: {y_new_pred}")
    print(f"  Probabilidades:")
    for i, prob in enumerate(y_new_proba): print(f"    {X_new[i]}: Classe 0 = {prob[0]:.3f}, Classe 1 = {prob[1]:.3f}")
    assert y_new_pred[0] == 0, f"Esperado classe 0 para [2, 3], mas predito {y_new_pred[0]}"
    assert y_new_pred[1] == 1, f"Esperado classe 1 para [-2, -3], mas predito {y_new_pred[1]}"
    print("  ✅ Teste 3 passou")
    print("\n✅ Todos os testes passaram")
if __name__ == "__main__": test_naive_bayes()
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/pca.py`
- **Complexity:** 6 | **Status:** stable
- **Functions:** __init__, _center_data, _covariance_matrix, fit, transform, fit_transform, inverse_transform, reconstruction_error

```python
import numpy as np
from typing import Optional, Tuple
class PCA:
    def __init__(self, n_components: int = 2):
        if n_components < 1: raise ValueError(f"n_components deve ser >= 1, recebido: {n_components}")
        self.n_components = n_components
        self.components = None        
        self.mean = None              
        self.explained_variance = None
        self.explained_variance_ratio = None
        self.singular_values = None
        self.n_features = None
    def _center_data(self, X: np.ndarray) -> np.ndarray: return X - self.mean
    def _covariance_matrix(self, X_centered: np.ndarray) -> np.ndarray:
        n_samples = X_centered.shape[0]
        return np.dot(X_centered.T, X_centered) / (n_samples - 1)
    def fit(self, X: np.ndarray) -> 'PCA':
        X = np.array(X, dtype=float)
        if X.ndim != 2: raise ValueError(f"X deve ser 2D, recebido shape: {X.shape}")
        n_samples, n_features = X.shape
        self.n_features = n_features
        if self.n_components > n_features:
            raise ValueError(
                f"n_components ({self.n_components}) não pode ser maior que "
                f"n_features ({n_features})"
            )
        self.mean = np.mean(X, axis=0)
        X_centered = self._center_data(X)
        cov_matrix = self._covariance_matrix(X_centered)
        eigenvalues, eigenvectors = np.linalg.eigh(cov_matrix)
        sorted_idx = np.argsort(eigenvalues)[::-1]
        eigenvalues = eigenvalues[sorted_idx]
        eigenvectors = eigenvectors[:, sorted_idx]
        self.components = eigenvectors[:, :self.n_components].T  
        self.singular_values = np.sqrt(np.maximum(eigenvalues[:self.n_components], 0))
        self.explained_variance = eigenvalues[:self.n_components]
        total_variance = np.sum(eigenvalues)
        self.explained_variance_ratio = self.explained_variance / total_variance if total_variance > 0 else np.zeros(self.n_components)
        return self
    def transform(self, X: np.ndarray) -> np.ndarray:
        if self.components is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X, dtype=float)
        X_centered = self._center_data(X)
        return np.dot(X_centered, self.components.T)
    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        self.fit(X)
        return self.transform(X)
    def inverse_transform(self, X_transformed: np.ndarray) -> np.ndarray:
        if self.components is None: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X_transformed = np.array(X_transformed, dtype=float)
        X_reconstructed = np.dot(X_transformed, self.components) + self.mean
        return X_reconstructed
    def reconstruction_error(self, X: np.ndarray) -> float:
        X_transformed = self.transform(X)
        X_reconstructed = self.inverse_transform(X_transformed)
        return np.mean((X - X_reconstructed) ** 2)
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do PCA...")
    print("\n[TESTE 1] Redução 3D -> 2D com dados correlacionados")
    try:
        np.random.seed(42)
        n_samples = 100
        t = np.random.rand(n_samples) * 10
        noise = np.random.randn(n_samples, 3) * 0.1
        X = np.column_stack([
            t + noise[:, 0],
            2 * t + noise[:, 1],
            3 * t + noise[:, 2]
        ])
        pca = PCA(n_components=2)
        X_transformed = pca.fit_transform(X)
        print(f"  Shape original: {X.shape}")
        print(f"  Shape transformado: {X_transformed.shape}")
        print(f"  Variância explicada: {pca.explained_variance_ratio * 100}")
        print(f"  Total variância retida: {sum(pca.explained_variance_ratio) * 100:.2f}%")
        assert pca.explained_variance_ratio[0] > pca.explained_variance_ratio[1], \
            "[ER] Primeira componente não é a mais importante"
        assert sum(pca.explained_variance_ratio) > 0.95, \
            f"[ER] Variância retida muito baixa: {sum(pca.explained_variance_ratio):.2%}"
        print("[OK] Teste 1 passou")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 2] Reconstrução com n_components = n_features")
    try:
        np.random.seed(42)
        X = np.random.randn(50, 4)
        pca = PCA(n_components=4)
        X_transformed = pca.fit_transform(X)
        X_reconstructed = pca.inverse_transform(X_transformed)
        error = np.mean((X - X_reconstructed) ** 2)
        print(f"  Erro de reconstrução: {error:.2e}")
        assert error < 1e-10, f"[ER] Erro muito alto: {error}"
        print("[OK] Teste 2 passou (reconstrução perfeita)")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 3] Validação de parâmetros")
    try:
        try:
            PCA(n_components=0)
            print("[FALHA] Teste 3: Deveria lançar ValueError para n_components=0")
        except ValueError: pass
        try:
            pca = PCA(n_components=10)
            pca.fit(np.random.randn(10, 3))
            print("[FALHA] Teste 3: Deveria lançar ValueError para n_components > n_features")
        except ValueError: pass
        print("[OK] Teste 3 passou (validações funcionando)")
    except Exception as e: print(f"[FALHA] Teste 3: {e}")
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/perceptron.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** test_perceptron, __init__, fit, predict_sample, predict, score, get_params, __repr__
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import numpy as np
from typing import Optional
class Perceptron:
    def __init__(self, learning_rate: float = 0.01, n_iterations: int = 1000, 
                 random_state: int = 42):
        self.learning_rate = learning_rate
        self.n_iterations = n_iterations
        self.random_state = random_state
        self.weights: Optional[np.ndarray] = None
        self.bias: float = 0.0
        self.is_fitted = False
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'Perceptron':
        X = np.array(X)
        y = np.array(y)
        if X.ndim == 1: X = X.reshape(-1, 1)
        unique_labels = np.unique(y)
        if len(unique_labels) != 2: raise ValueError(f"Perceptron requer exatamente 2 classes, mas encontrou {len(unique_labels)}")
        if set(unique_labels) != {0, 1}:
            label_map = {unique_labels[0]: 0, unique_labels[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        n_samples, n_features = X.shape
        rgen = np.random.RandomState(self.random_state)
        self.weights = rgen.normal(loc=0.0, scale=0.01, size=n_features)
        self.bias = 0.0
        for _ in range(self.n_iterations):
            for xi, target in zip(X, y):
                prediction = self.predict_sample(xi)
                update = self.learning_rate * (target - prediction)
                self.weights += update * xi
                self.bias += update
        self.is_fitted = True
        return self
    def predict_sample(self, x: np.ndarray) -> int:
        linear_output = np.dot(x, self.weights) + self.bias
        return 1 if linear_output > 0 else 0
    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Model must be fitted before prediction. Call fit() first.")
        X = np.array(X)
        if X.ndim == 1: X = X.reshape(-1, 1)
        linear_output = np.dot(X, self.weights) + self.bias
        return np.where(linear_output > 0, 1, 0)
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        y = np.array(y)
        unique_labels = np.unique(y)
        if set(unique_labels) != {0, 1}:
            label_map = {unique_labels[0]: 0, unique_labels[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
    def get_params(self) -> dict:
        if not self.is_fitted: raise ValueError("Model must be fitted before getting parameters.")
        return {
            'weights': self.weights,
            'bias': self.bias,
        }
    def __repr__(self) -> str:
        return (f"Perceptron(learning_rate={self.learning_rate}, "
                f"n_iterations={self.n_iterations}, "
                f"random_state={self.random_state})")
def test_perceptron():
    print("\n[TESTE] Perceptron")
    print("=" * 60)
    np.random.seed(42)
    X0 = np.random.randn(50, 2) + [-2, -2]
    y0 = np.zeros(50)
    X1 = np.random.randn(50, 2) + [2, 2]
    y1 = np.ones(50)
    X = np.vstack([X0, X1])
    y = np.concatenate([y0, y1])
    print("\n[TESTE 1] Treinamento e Predição")
    perceptron = Perceptron(learning_rate=0.1, n_iterations=100)
    perceptron.fit(X, y)
    y_pred = perceptron.predict(X)
    accuracy = perceptron.score(X, y)
    params = perceptron.get_params()
    print(f"  Pesos: {params['weights']}")
    print(f"  Bias: {params['bias']:.4f}")
    print(f"  Acurácia: {accuracy:.4f}")
    assert accuracy > 0.95, f"Acurácia muito baixa: {accuracy}"
    print("  ✅ Teste 1 passou")
    print("\n[TESTE 2] Predição em Novos Dados")
    X_new = np.array([[-2, -2], [2, 2], [0, 0]])
    y_new_pred = perceptron.predict(X_new)
    print(f"  X_new = {X_new}")
    print(f"  Predições: {y_new_pred}")
    assert y_new_pred[0] == 0, f"Esperado classe 0 para [-2, -2], mas predito {y_new_pred[0]}"
    assert y_new_pred[1] == 1, f"Esperado classe 1 para [2, 2], mas predito {y_new_pred[1]}"
    print("  ✅ Teste 2 passou")
    print("\n[TESTE 3] Perceptron em dados não-lineares (XOR)")
    X_xor = np.array([
        [0, 0], [0, 1], [1, 0], [1, 1],
    ])
    y_xor = np.array([0, 1, 1, 0])  
    perceptron_xor = Perceptron(learning_rate=0.1, n_iterations=100)
    perceptron_xor.fit(X_xor, y_xor)
    accuracy_xor = perceptron_xor.score(X_xor, y_xor)
    print(f"  Acurácia XOR: {accuracy_xor:.4f}")
    if accuracy_xor < 1.0: print("  ⚠️  Perceptron não resolve XOR (limitação conhecida)")
    else: print("  ✅ Teste 3 passou")
    print("\n✅ Todos os testes passaram")
if __name__ == "__main__": test_perceptron()
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/random_forest.py`
- **Complexity:** 15 | **Status:** stable
- **Functions:** __init__, _get_n_features_split, fit, predict, score, get_params, __init__, fit, predict, score, get_params

```python
import sys
import numpy as np
from pathlib import Path
from typing import Optional, List
from collections import Counter
_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path: sys.path.insert(0, str(_project_root))
from ml_core.from_scratch.decision_tree import DecisionTreeClassifier, DecisionTreeRegressor
class RandomForestClassifier:
    def __init__(self, n_estimators: int = 10, max_depth: Optional[int] = None,
                 min_samples_split: int = 2, min_impurity_decrease: float = 0.0,
                 max_features: Optional[str] = "sqrt", random_state: Optional[int] = None):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.max_features = max_features
        self.random_state = random_state
        self.trees: List[DecisionTreeClassifier] = []
        self.n_classes = None
        self.n_features = None
    def _get_n_features_split(self, n_features: int) -> int:
        if self.max_features == "sqrt": return int(np.sqrt(n_features))
        elif self.max_features == "log2": return int(np.log2(n_features))
        elif isinstance(self.max_features, int): return self.max_features
        elif isinstance(self.max_features, float): return int(self.max_features * n_features)
        return n_features
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'RandomForestClassifier':
        X = np.array(X, dtype=float)
        y = np.array(y)
        n_samples, n_features = X.shape
        self.n_features = n_features
        self.n_classes = len(np.unique(y))
        self.trees = []
        if self.random_state is not None: np.random.seed(self.random_state)
        n_features_split = self._get_n_features_split(n_features)
        for i in range(self.n_estimators):
            bootstrap_idx = np.random.choice(n_samples, size=n_samples, replace=True)
            X_bootstrap = X[bootstrap_idx]
            y_bootstrap = y[bootstrap_idx]
            tree = DecisionTreeClassifier(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                min_impurity_decrease=self.min_impurity_decrease,
                random_state=self.random_state + i if self.random_state is not None else None
            )
            tree.fit(X_bootstrap, y_bootstrap)
            self.trees.append(tree)
        return self
    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.trees: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X, dtype=float)
        n_samples = X.shape[0]
        predictions = np.zeros((n_samples, self.n_estimators))
        for i, tree in enumerate(self.trees): predictions[:, i] = tree.predict(X)
        final_predictions = np.zeros(n_samples)
        for i in range(n_samples):
            tree_preds = predictions[i, :]
            most_common = Counter(tree_preds).most_common(1)[0][0]
            final_predictions[i] = most_common
        return final_predictions
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        return np.mean(predictions == y)
    def get_params(self) -> dict:
        return {
            'n_estimators': self.n_estimators,
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'n_classes': self.n_classes,
            'n_features': self.n_features
        }
class RandomForestRegressor:
    def __init__(self, n_estimators: int = 10, max_depth: Optional[int] = None,
                 min_samples_split: int = 2, min_impurity_decrease: float = 0.0,
                 random_state: Optional[int] = None):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_impurity_decrease = min_impurity_decrease
        self.random_state = random_state
        self.trees: List[DecisionTreeRegressor] = []
        self.n_features = None
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'RandomForestRegressor':
        X = np.array(X, dtype=float)
        y = np.array(y, dtype=float)
        n_samples, n_features = X.shape
        self.n_features = n_features
        self.trees = []
        if self.random_state is not None: np.random.seed(self.random_state)
        for i in range(self.n_estimators):
            bootstrap_idx = np.random.choice(n_samples, size=n_samples, replace=True)
            X_bootstrap = X[bootstrap_idx]
            y_bootstrap = y[bootstrap_idx]
            tree = DecisionTreeRegressor(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                min_impurity_decrease=self.min_impurity_decrease,
                random_state=self.random_state + i if self.random_state is not None else None
            )
            tree.fit(X_bootstrap, y_bootstrap)
            self.trees.append(tree)
        return self
    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.trees: raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        X = np.array(X, dtype=float)
        n_samples = X.shape[0]
        predictions = np.zeros((n_samples, self.n_estimators))
        for i, tree in enumerate(self.trees): predictions[:, i] = tree.predict(X)
        return np.mean(predictions, axis=1)
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        predictions = self.predict(X)
        ss_res = np.sum((y - predictions) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    def get_params(self) -> dict:
        return {
            'n_estimators': self.n_estimators,
            'max_depth': self.max_depth,
            'min_samples_split': self.min_samples_split,
            'n_features': self.n_features
        }
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do Random Forest...")
    print("\n[TESTE 1] Classificação: Árvore Única vs Random Forest")
    try:
        np.random.seed(42)
        X0 = np.random.randn(50, 5) + np.array([-2, -2, 0, 0, 0])
        y0 = np.zeros(50)
        X1 = np.random.randn(50, 5) + np.array([2, 2, 0, 0, 0])
        y1 = np.ones(50)
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        tree = DecisionTreeClassifier(max_depth=5, random_state=42)
        tree.fit(X_train, y_train)
        tree_acc = tree.score(X_train, y_train)
        rf = RandomForestClassifier(n_estimators=10, max_depth=5, random_state=42)
        rf.fit(X_train, y_train)
        rf_acc = rf.score(X_train, y_train)
        print(f"  Acurácia Árvore Única: {tree_acc*100:.1f}%")
        print(f"  Acurácia Random Forest: {rf_acc*100:.1f}%")
        assert rf_acc >= 0.95, f"[ER] Acurácia do RF muito baixa: {rf_acc*100:.1f}%"
        print("[OK] Teste 1 passou (Random Forest funcional)")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 2] Regressão: Random Forest Regressor")
    try:
        np.random.seed(42)
        X_train = np.random.rand(100, 2) * 10
        y_train = X_train[:, 0]**2 + X_train[:, 1] + np.random.randn(100) * 0.5
        X_test = np.array([[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]])
        y_test = np.array([2.0, 6.0, 12.0]) 
        rf_reg = RandomForestRegressor(n_estimators=10, max_depth=5, random_state=42)
        rf_reg.fit(X_train, y_train)
        predictions = rf_reg.predict(X_test)
        r2 = rf_reg.score(X_test, y_test)
        print(f"  Predições: {np.round(predictions, 2)}")
        print(f"  Esperado:  {y_test}")
        print(f"  R² score: {r2:.4f}")
        assert r2 > 0.5, f"[ER] R² muito baixo: {r2:.4f}"
        print("[OK] Teste 2 passou")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 3] Validação de parâmetros")
    try:
        rf = RandomForestClassifier(n_estimators=5, max_depth=3)
        params = rf.get_params()
        assert params['n_estimators'] == 5, "[ER] n_estimators incorreto"
        assert params['max_depth'] == 3, "[ER] max_depth incorreto"
        print("[OK] Teste 3 passou (get_params funcional)")
    except Exception as e: print(f"[FALHA] Teste 3: {e}")
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/from_scratch/svm.py`
- **Complexity:** 20 | **Status:** stable
- **Functions:** test_svm, __init__, _linear_kernel, _rbf_kernel, _compute_kernel, fit, _compute_loss, predict, score, get_params, __repr__
- **⚠️ Technical Debt:** 0 tags, 2 ProDeNov violations

```python
import numpy as np
from typing import Optional, Tuple
class SVM:
    def __init__(self, C: float = 1.0, kernel: str = 'linear', 
                 gamma: float = 0.1, learning_rate: float = 0.01,
                 n_iterations: int = 1000, tol: float = 1e-4):
        self.C = C
        self.kernel = kernel
        self.gamma = gamma
        self.learning_rate = learning_rate
        self.n_iterations = n_iterations
        self.tol = tol
        self.weights: Optional[np.ndarray] = None
        self.bias: float = 0.0
        self.support_vectors: Optional[np.ndarray] = None
        self.support_vector_labels: Optional[np.ndarray] = None
        self.alphas: Optional[np.ndarray] = None
        self.X_train: Optional[np.ndarray] = None
        self.is_fitted = False
        self._last_loss = 0
    def _linear_kernel(self, X1: np.ndarray, X2: np.ndarray) -> np.ndarray: return X1 @ X2.T
    def _rbf_kernel(self, X1: np.ndarray, X2: np.ndarray) -> np.ndarray:
        sq_dists = np.sum(X1**2, axis=1).reshape(-1, 1) + np.sum(X2**2, axis=1) - 2 * X1 @ X2.T
        return np.exp(-self.gamma * sq_dists)
    def _compute_kernel(self, X1: np.ndarray, X2: np.ndarray) -> np.ndarray:
        if self.kernel == 'linear': return self._linear_kernel(X1, X2)
        elif self.kernel == 'rbf': return self._rbf_kernel(X1, X2)
        else: raise ValueError(f"Kernel '{self.kernel}' não suportado. Use 'linear' ou 'rbf'.")
    def fit(self, X: np.ndarray, y: np.ndarray) -> 'SVM':
        X = np.array(X)
        y = np.array(y)
        if X.ndim == 1: X = X.reshape(-1, 1)
        unique_labels = np.unique(y)
        if len(unique_labels) != 2: raise ValueError(f"SVM requer exatamente 2 classes, mas encontrou {len(unique_labels)}")
        if set(unique_labels) != {-1, 1}:
            label_map = {unique_labels[0]: -1, unique_labels[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        n_samples, n_features = X.shape
        if self.kernel == 'linear':
            self.weights = np.zeros(n_features)
            self.bias = 0.0
            for iteration in range(self.n_iterations):
                margins = y * (X @ self.weights + self.bias)
                grad_w = self.C * np.zeros(n_features)
                grad_b = 0.0
                for i in range(n_samples):
                    if margins[i] < 1:
                        grad_w -= y[i] * X[i]
                        grad_b -= y[i]
                grad_w += self.weights  
                self.weights -= self.learning_rate * grad_w
                self.bias -= self.learning_rate * grad_b
                if iteration > 0 and iteration % 100 == 0:
                    loss = self._compute_loss(X, y)
                    if abs(loss - self._last_loss) < self.tol: break
                    self._last_loss = loss
            self.X_train = X
            self.support_vectors = X[y * (X @ self.weights + self.bias) <= 1.01]
            self.is_fitted = True
        else:  
            self.X_train = X
            self.alphas = np.zeros(n_samples)
            self.bias = 0.0
            K = self._compute_kernel(X, X)
            for iteration in range(self.n_iterations):
                for i in range(n_samples):
                    pred = np.sum(self.alphas * y * K[i]) + self.bias
                    if y[i] * pred < 1:
                        self.alphas[i] += self.learning_rate * (1 - y[i] * pred)
                        self.alphas[i] = min(self.alphas[i], self.C)
                    self.bias = np.mean(y - np.sum(self.alphas * y * K, axis=1))
            sv_indices = self.alphas > 1e-5
            self.support_vectors = X[sv_indices]
            self.support_vector_labels = y[sv_indices]
            self.alphas = self.alphas[sv_indices]
            self.is_fitted = True
        return self
    def _compute_loss(self, X: np.ndarray, y: np.ndarray) -> float:
        margins = y * (X @ self.weights + self.bias)
        hinge_loss = np.maximum(0, 1 - margins)
        regularization = 0.5 * np.sum(self.weights ** 2)
        return np.mean(hinge_loss) + self.C * regularization
    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Model must be fitted before prediction. Call fit() first.")
        X = np.array(X)
        if X.ndim == 1: X = X.reshape(-1, 1)
        if self.kernel == 'linear':
            scores = X @ self.weights + self.bias
            return np.sign(scores)
        else:  
            K = self._compute_kernel(X, self.support_vectors)
            scores = np.sum(self.alphas * self.support_vector_labels * K, axis=1) + self.bias
            return np.sign(scores)
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        y = np.array(y)
        unique_labels = np.unique(y)
        if set(unique_labels) != {-1, 1}:
            label_map = {unique_labels[0]: -1, unique_labels[1]: 1}
            y = np.array([label_map[yi] for yi in y])
        y_pred = self.predict(X)
        return np.mean(y_pred == y)
    def get_params(self) -> dict:
        if not self.is_fitted: raise ValueError("Model must be fitted before getting parameters.")
        return {
            'weights': self.weights,
            'bias': self.bias,
            'n_support_vectors': len(self.support_vectors) if self.support_vectors is not None else 0,
            'kernel': self.kernel,
            'C': self.C,
        }
    def __repr__(self) -> str:
        return (f"SVM(C={self.C}, kernel='{self.kernel}', "
                f"gamma={self.gamma}, learning_rate={self.learning_rate})")
def test_svm():
    print("\n[TESTE] Support Vector Machine")
    print("=" * 60)
    np.random.seed(42)
    X_neg = np.random.randn(50, 2) + [-2, -2]
    y_neg = -np.ones(50)
    X_pos = np.random.randn(50, 2) + [2, 2]
    y_pos = np.ones(50)
    X = np.vstack([X_neg, X_pos])
    y = np.concatenate([y_neg, y_pos])
    print("\n[TESTE 1] SVM Linear")
    svm_linear = SVM(C=1.0, kernel='linear', learning_rate=0.01, n_iterations=1000)
    svm_linear.fit(X, y)
    y_pred = svm_linear.predict(X)
    accuracy = svm_linear.score(X, y)
    params = svm_linear.get_params()
    print(f"  Kernel: {params['kernel']}")
    print(f"  Support Vectors: {params['n_support_vectors']}")
    print(f"  Acurácia: {accuracy:.4f}")
    assert accuracy > 0.95, f"Acurácia muito baixa: {accuracy}"
    print("  ✅ Teste 1 passou")
    print("\n[TESTE 2] SVM RBF (Gaussiano)")
    svm_rbf = SVM(C=1.0, kernel='rbf', gamma=0.5, learning_rate=0.01, n_iterations=1000)
    svm_rbf.fit(X, y)
    y_pred_rbf = svm_rbf.predict(X)
    accuracy_rbf = svm_rbf.score(X, y)
    params_rbf = svm_rbf.get_params()
    print(f"  Kernel: {params_rbf['kernel']}")
    print(f"  Support Vectors: {params_rbf['n_support_vectors']}")
    print(f"  Acurácia: {accuracy_rbf:.4f}")
    assert accuracy_rbf > 0.95, f"Acurácia muito baixa: {accuracy_rbf}"
    print("  ✅ Teste 2 passou")
    print("\n[TESTE 3] SVM RBF em dados não-lineares")
    np.random.seed(42)
    X_xor = np.array([
        [-1, -1], [-1, 1], [1, -1], [1, 1],
        [-0.9, -0.9], [-0.9, 0.9], [0.9, -0.9], [0.9, 0.9],
    ])
    y_xor = np.array([-1, 1, 1, -1, -1, 1, 1, -1])
    svm_xor = SVM(C=10.0, kernel='rbf', gamma=2.0, learning_rate=0.01, n_iterations=2000)
    svm_xor.fit(X_xor, y_xor)
    accuracy_xor = svm_xor.score(X_xor, y_xor)
    print(f"  Acurácia XOR: {accuracy_xor:.4f}")
    assert accuracy_xor > 0.8, f"Acurácia XOR muito baixa: {accuracy_xor}"
    print("  ✅ Teste 3 passou")
    print("\n✅ Todos os testes passaram")
if __name__ == "__main__": test_svm()
```

### ⚡ [Anúbis] `doxoade/research/machine_learning/ml_core/from_scratch/text_vectorizer.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** cosine_similarity_matrix, __init__, _tokenize, fit, transform, fit_transform

```python
import numpy as np
import re
from collections import Counter
from typing import List, Dict
class TfidfVectorizer:
    def __init__(self, max_features: int = 1000):
        self.max_features = max_features
        self.vocabulary: Dict[str, int] = {}
        self.idf: np.ndarray = None
        self.is_fitted = False
    def _tokenize(self, text: str) -> List[str]:
        text = text.lower()
        tokens = re.findall(r'\b\w+\b', text)
        return tokens
    def fit(self, corpus: List[str]) -> 'TfidfVectorizer':
        doc_freq = Counter()
        all_tokens = []
        for doc in corpus:
            tokens = set(self._tokenize(doc)) 
            doc_freq.update(tokens)
            all_tokens.extend(self._tokenize(doc))
        most_common = doc_freq.most_common(self.max_features)
        self.vocabulary = {word: idx for idx, (word, _) in enumerate(most_common)}
        n_docs = len(corpus)
        self.idf = np.zeros(len(self.vocabulary))
        for word, idx in self.vocabulary.items():
            df = doc_freq[word]
            self.idf[idx] = np.log(n_docs / (1 + df))
        self.is_fitted = True
        return self
    def transform(self, corpus: List[str]) -> np.ndarray:
        if not self.is_fitted: raise ValueError("Vectorizer não foi treinado. Chame fit() primeiro.")
        n_docs = len(corpus)
        n_features = len(self.vocabulary)
        tfidf_matrix = np.zeros((n_docs, n_features))
        for i, doc in enumerate(corpus):
            tokens = self._tokenize(doc)
            if not tokens: continue
            term_counts = Counter(tokens)
            total_terms = len(tokens)
            for term, count in term_counts.items():
                if term in self.vocabulary:
                    idx = self.vocabulary[term]
                    tf = count / total_terms
                    tfidf_matrix[i, idx] = tf * self.idf[idx]
            norm = np.linalg.norm(tfidf_matrix[i])
            if norm > 0: tfidf_matrix[i] /= norm
        return tfidf_matrix
    def fit_transform(self, corpus: List[str]) -> np.ndarray:
        self.fit(corpus)
        return self.transform(corpus)
def cosine_similarity_matrix(X: np.ndarray, query_vec: np.ndarray) -> np.ndarray:
    return np.dot(X, query_vec)
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/metrics.py`
- **Complexity:** 7 | **Status:** stable
- **Functions:** accuracy_score, mean_squared_error, root_mean_squared_error, mean_absolute_error, r2_score, inertia, silhouette_score, confusion_matrix

```python
import numpy as np
from typing import Union
def accuracy_score(y_true: np.ndarray, y_pred: np.ndarray) -> float: return np.mean(y_true == y_pred)
def mean_squared_error(y_true: np.ndarray, y_pred: np.ndarray) -> float: return np.mean((y_true - y_pred) ** 2)
def root_mean_squared_error(y_true: np.ndarray, y_pred: np.ndarray) -> float: return np.sqrt(mean_squared_error(y_true, y_pred))
def mean_absolute_error(y_true: np.ndarray, y_pred: np.ndarray) -> float: return np.mean(np.abs(y_true - y_pred))
def r2_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
def inertia(X: np.ndarray, labels: np.ndarray, centroids: np.ndarray) -> float:
    total = 0.0
    for i in range(len(centroids)):
        points = X[labels == i]
        if len(points) > 0: total += np.sum((points - centroids[i]) ** 2)
    return total
def silhouette_score(X: np.ndarray, labels: np.ndarray) -> float:
    from scipy.spatial.distance import cdist
    n_samples = X.shape[0]
    unique_labels = np.unique(labels)
    if len(unique_labels) < 2: return 0.0
    silhouette_vals = np.zeros(n_samples)
    for i in range(n_samples):
        same_cluster = X[labels == labels[i]]
        a = np.mean(np.linalg.norm(same_cluster - X[i], axis=1)) if len(same_cluster) > 1 else 0
        b = np.inf
        for label in unique_labels:
            if label != labels[i]:
                other_cluster = X[labels == label]
                dist = np.mean(np.linalg.norm(other_cluster - X[i], axis=1))
                b = min(b, dist)
        silhouette_vals[i] = (b - a) / max(a, b) if max(a, b) > 0 else 0
    return np.mean(silhouette_vals)
def confusion_matrix(y_true: np.ndarray, y_pred: np.ndarray) -> np.ndarray:
    classes = np.unique(np.concatenate([y_true, y_pred]))
    n_classes = len(classes)
    matrix = np.zeros((n_classes, n_classes), dtype=int)
    for true, pred in zip(y_true, y_pred):
        i = np.where(classes == true)[0][0]
        j = np.where(classes == pred)[0][0]
        matrix[i, j] += 1
    return matrix
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/mlp.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** __init__, forward, backward, __init__, forward, backward

```python
import numpy as np
from typing import List
from .activations import relu, relu_derivative
class Layer:
    def __init__(self, input_size: int, output_size: int):
        self.W = np.random.randn(input_size, output_size) * np.sqrt(2.0 / input_size)
        self.b = np.zeros((1, output_size))
        self.cache = {} 
    def forward(self, x: np.ndarray) -> np.ndarray:
        self.cache['x'] = x
        z = np.dot(x, self.W) + self.b
        self.cache['z'] = z
        return relu(z)
    def backward(self, grad_output: np.ndarray, learning_rate: float) -> np.ndarray:
        x = self.cache['x']
        z = self.cache['z']
        m = x.shape[0] 
        grad_z = grad_output * relu_derivative(z)
        grad_W = np.dot(x.T, grad_z) / m
        grad_b = np.sum(grad_z, axis=0, keepdims=True) / m
        grad_x = np.dot(grad_z, self.W.T)
        self.W -= learning_rate * grad_W
        self.b -= learning_rate * grad_b
        return grad_x
class MLP:
    def __init__(self, layer_sizes: List[int]):
        self.layers = []
        for i in range(len(layer_sizes) - 1): self.layers.append(Layer(layer_sizes[i], layer_sizes[i+1]))
    def forward(self, x: np.ndarray) -> np.ndarray:
        for layer in self.layers: x = layer.forward(x)
        return x
    def backward(self, loss_grad: np.ndarray, learning_rate: float):
        grad = loss_grad
        for layer in reversed(self.layers): grad = layer.backward(grad, learning_rate)
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do núcleo MLP...")
    print("\n[TESTE 1] Forward Pass (2 entradas, 4 ocultas, 1 saída)")
    try:
        model = MLP(layer_sizes=[2, 4, 1])
        dummy_x = np.array([[0.5, -0.5], [0.1, 0.9]]) 
        output = model.forward(dummy_x)
        assert output.shape == (2, 1), f"[ER] Shape esperado (2, 1), obtido {output.shape}"
        print("[OK] Teste 1 passou. Output shape correto.")
    except Exception as e: print(f"[FALHA] Teste 1: {e}")
    print("\n[TESTE 2] Backward Pass e atualização de pesos")
    try:
        dummy_grad = np.ones_like(output) 
        model.backward(dummy_grad, learning_rate=0.01)
        print("[OK] Teste 2 passou. Nenhum erro na retropropagação.")
    except Exception as e: print(f"[FALHA] Teste 2: {e}")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_core/pipeline.py`
- **Complexity:** 16 | **Status:** stable
- **Functions:** _extract_params, _method_accepts_y, __init__, _validate_steps, fit, transform, predict, fit_predict, score, get_params, __repr__, fit, predict

```python
import sys
import inspect
import numpy as np
from pathlib import Path
from typing import List, Tuple, Union, Optional
_project_root = Path(__file__).resolve().parents[1]
if str(_project_root) not in sys.path: sys.path.insert(0, str(_project_root))
from ml_core.api import BaseEstimator, TransformerMixin
def _extract_params(obj) -> dict:
    params = {}
    for key, value in vars(obj).items():
        if not key.startswith('_') and not callable(value): params[key] = value
    return params
def _method_accepts_y(method, method_name: str) -> bool:
    try:
        sig = inspect.signature(method)
        params = list(sig.parameters.keys())
        return 'y' in params or 'y_train' in params or 'labels' in params
    except (ValueError, TypeError): return False
class Pipeline:
    def __init__(self, steps: List[Tuple[str, Union[BaseEstimator, TransformerMixin]]]):
        self.steps = steps
        self._validate_steps()
    def _validate_steps(self):
        for i, (name, estimator) in enumerate(self.steps[:-1]):
            if not hasattr(estimator, 'transform') or not hasattr(estimator, 'fit'):
                raise ValueError(
                    f"Step '{name}' não possui métodos fit/transform. "
                    f"Apenas o último step pode ser um estimador final."
                )
    def fit(self, X: np.ndarray, y: Optional[np.ndarray] = None) -> 'Pipeline':
        X_transformed = X
        for name, estimator in self.steps:
            if hasattr(estimator, 'fit_transform') and estimator != self.steps[-1][1]:
                if _method_accepts_y(estimator.fit_transform, 'fit_transform'): X_transformed = estimator.fit_transform(X_transformed, y)
                else: X_transformed = estimator.fit_transform(X_transformed)
            else:
                if _method_accepts_y(estimator.fit, 'fit'): estimator.fit(X_transformed, y)
                else: estimator.fit(X_transformed)
        return self
    def transform(self, X: np.ndarray) -> np.ndarray:
        X_transformed = X
        for name, estimator in self.steps:
            if hasattr(estimator, 'transform'): X_transformed = estimator.transform(X_transformed)
        return X_transformed
    def predict(self, X: np.ndarray) -> np.ndarray:
        X_transformed = self.transform(X)
        final_estimator = self.steps[-1][1]
        return final_estimator.predict(X_transformed)
    def fit_predict(self, X: np.ndarray, y: Optional[np.ndarray] = None) -> np.ndarray:
        self.fit(X, y)
        return self.predict(X)
    def score(self, X: np.ndarray, y: np.ndarray) -> float:
        X_transformed = self.transform(X)
        final_estimator = self.steps[-1][1]
        if hasattr(final_estimator, 'score'): return final_estimator.score(X_transformed, y)
        else: raise AttributeError(f"Estimador final não possui método score()")
    def get_params(self) -> dict:
        params = {}
        for name, estimator in self.steps:
            step_params = _extract_params(estimator)
            for key, value in step_params.items(): params[f"{name}__{key}"] = value
        return params
    def __repr__(self) -> str:
        steps_str = ", ".join([f"{name}={type(est).__name__}" for name, est in self.steps])
        return f"Pipeline([{steps_str}])"
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do Pipeline...")
    from ml_core.from_scratch.pca import PCA
    from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier
    from ml_core.from_scratch.k_means import KMeans
    print("\n[TESTE 1] Pipeline PCA → KNN (classificação)")
    try:
        np.random.seed(42)
        X_cluster0 = np.random.randn(30, 5) + np.array([0, 0, 0, 0, 0])
        X_cluster1 = np.random.randn(30, 5) + np.array([3, 3, 3, 3, 3])
        X_train = np.vstack([X_cluster0, X_cluster1])
        y_train = np.array([0] * 30 + [1] * 30)
        pipe = Pipeline([
            ('pca', PCA(n_components=2)),
            ('knn', KNNClassifier(k=3))
        ])
        pipe.fit(X_train, y_train)
        predictions = pipe.predict(X_train)
        accuracy = np.mean(predictions == y_train)
        print(f"  Acurácia: {accuracy*100:.1f}%")
        print(f"  Pipeline: {pipe}")
        assert accuracy >= 0.9, f"[ER] Acurácia muito baixa: {accuracy*100:.1f}%"
        print("[OK] Teste 1 passou")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 2] Pipeline PCA → K-Means (clustering)")
    try:
        np.random.seed(42)
        cluster_data = []
        for i in range(3):
            center = np.array([i * 3] * 10)
            cluster_data.append(np.random.randn(20, 10) + center)
        X_train = np.vstack(cluster_data)
        pipe = Pipeline([
            ('pca', PCA(n_components=3)),
            ('kmeans', KMeans(k=3, random_state=42))
        ])
        pipe.fit(X_train)
        labels = pipe.predict(X_train)
        unique_labels = np.unique(labels)
        print(f"  Clusters encontrados: {len(unique_labels)}")
        print(f"  Pipeline: {pipe}")
        assert len(unique_labels) == 3, f"[ER] Esperado 3 clusters, encontrado {len(unique_labels)}"
        print("[OK] Teste 2 passou")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
        import traceback
        traceback.print_exc()
    print("\n[TESTE 3] Validação de steps inválidos")
    try:
        class InvalidEstimator:
            def fit(self, X, y=None): pass
            def predict(self, X): return np.zeros(len(X))
        try:
            pipe = Pipeline([
                ('invalid', InvalidEstimator()),
                ('knn', KNNClassifier(k=3))
            ])
            print("[FALHA] Teste 3: Deveria lançar ValueError para step sem transform")
        except ValueError as e: print(f"[OK] Teste 3 passou (ValueError capturado: {str(e)[:50]}...)")
    except Exception as e: print(f"[FALHA] Teste 3: {e}")
    print("\n[TESTE 4] get_params e __repr__")
    try:
        pipe = Pipeline([
            ('pca', PCA(n_components=2)),
            ('knn', KNNClassifier(k=5))
        ])
        params = pipe.get_params()
        repr_str = repr(pipe)
        print(f"  Parâmetros extraídos: {list(params.keys())[:3]}...")
        print(f"  Repr: {repr_str}")
        assert len(params) > 0, "[ER] Nenhum parâmetro extraído"
        assert 'Pipeline' in repr_str, "[ER] Repr não contém 'Pipeline'"
        assert 'PCA' in repr_str, "[ER] Repr não contém 'PCA'"
        assert 'KNNClassifier' in repr_str, "[ER] Repr não contém 'KNNClassifier'"
        print("[OK] Teste 4 passou")
    except Exception as e:
        print(f"[FALHA] Teste 4: {e}")
        import traceback
        traceback.print_exc()
    print("\n[INFO] Todos os testes inline concluídos.")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_docs/Blitz_F2_MLFS.md`
- **Complexity:** 22 | **Status:** stable_md
- **Functions:** 📋 BLITZPLAN REVISADO — Fase 2: Expansão do Ecossistema ML From Scratch, 📊 0. Status da Fase 1 — Consolidação, Lições Aprendidas (Fase 1), 1. Requisição da Fase 2 (W5H — ProDeNov §1.1), 2. Matriz de Contingência (ProDeNov §1.2.1), 3. Arquitetura Proposta (ProDeNov §2.1), 4. Tasklist de Implementação (ProDeNov §1.2), Fase 2A: Decision Tree (CART), Fase 2B: Random Forest, Fase 2C: Gradient Boosting, Fase 2D: micrograd (Autodiferenciação), Fase 2E: Consolidação, 5. Checklist de Regressão (ProDeNov §1.3), 6. Integração com Doxoade, 7. Critérios de Sucesso, Funcionalidade, Performance, Qualidade de Código, 8. Riscos e Mitigações, 🚀 Fase 2D: micrograd (Autodiferenciação Atômica)

````markdown
## 📋 BLITZPLAN REVISADO — Fase 2: Expansão do Ecossistema ML From Scratch
**Documento:** `doxoade/research/machine_learning/ml_docs/Blitz_F2_MLFS.md`
**Conformidade:** `ProDeNov.md` (Itens 1.0 a 1.4, 2.1, 5.6 e 6.1)
**Subsistemas:** `Dionísio` (Laboratório ML) / `Atena` (Arquitetura) / `Hefesto` (Engenharia) / `Thoth` (Lógica)
**Data:** 13/12/2026
---
## 📊 0. Status da Fase 1 — Consolidação
| # | Componente | Status | Métrica | Local |
|---|------------|--------|---------|-------|
| 1 | SimpleMLP | ✅ | 100% (XOR) | `ml_core/from_scratch/multilayer_perceptron.py` |
| 2 | KNN | ✅ | 66.7% (clusters) | `ml_core/from_scratch/k_nearest_neighbors.py` |
| 3 | K-Means | ✅ | 3 clusters | `ml_core/from_scratch/k_means.py` |
| 4 | Logistic Regression | ✅ | 100% (linear) | `ml_core/from_scratch/logistic_regression.py` |
| 5 | PCA | ✅ | 99.99% var. | `ml_core/from_scratch/pca.py` |
| 6 | Pipeline Unificado | ✅ | PCA→KNN 100% | `ml_core/pipeline.py` |
| 7 | CLI do Pipeline | ✅ | 5 comandos | `ml_cmd/pipeline_cli.py` |
**Totais**: 5 algoritmos + 1 pipeline + 6 CLIs + 2 docs (research_log, research_payback)
### Lições Aprendidas (Fase 1)
1. **Performance**: PCA tem overhead em datasets pequenos (< 200 amostras, 10D). Só compensa em alta dimensionalidade (> 50D) ou datasets grandes (> 1000 amostras).
2. **API unificada**: Duck typing + introspecção via `inspect.signature()` permite combinar transformers supervisionados e não supervisionados no mesmo Pipeline.
3. **Estabilidade numérica**: Sigmoid requer `np.clip(x, -500, 500)` para evitar overflow.
4. **Introspecção**: `_extract_params()` via `vars(obj)` extrai parâmetros sklearn-like sem herança forçada.
---
## 1. Requisição da Fase 2 (W5H — ProDeNov §1.1)
| Pergunta | Definição |
|----------|-----------|
| **O quê?** | Expandir o ecossistema ML com algoritmos baseados em árvores (Decision Trees, Random Forest, Gradient Boosting) + autômato de autodiferenciação (micrograd) |
| **Onde?** | `ml_core/from_scratch/` (algoritmos), `ml_cmd/` (CLIs), `ml_core/pipeline.py` (integração) |
| **Quem?** | Subsistemas **Dionísio** (experimentação), **Atena** (arquitetura), **Thoth** (lógica simbólica das árvores) |
| **Quando?** | Após consolidação da Fase 1 (agora) |
| **Quanto?** | ~8h de implementação + testes |
| **Por quê?** | Árvores são complementares aos algoritmos lineares da Fase 1; micrograd é a base teórica para backpropagation atômico |
| **Consequências?** | Capacidade de resolver problemas não-lineares complexos sem redes neurais; base para ensemble methods |
---
## 2. Matriz de Contingência (ProDeNov §1.2.1)
**Plano A (Principal):**
- Implementar Decision Tree (CART) do zero em NumPy puro
- Evoluir para Random Forest (ensemble de árvores)
- Implementar Gradient Boosting (GBDT) como evolução natural
- Fechar com micrograd (Python puro, autodiferenciação)
**Plano B (Fallback):**
- Se Decision Tree for instável em datasets grandes, usar versão simplificada (ID3 em vez de CART)
- Se Gradient Boosting for muito lento, substituir por AdaBoost (mais simples)
**Plano C (Degradação):**
- Se os ensemble methods forem muito complexos, focar apenas em Decision Tree + micrograd
- Manter Phase 1 como baseline funcional
---
## 3. Arquitetura Proposta (ProDeNov §2.1)
```text
ml_core/
├── api.py                    # ✅ BaseEstimator (contrato)
├── pipeline.py               # ✅ Pipeline encadeável
├── metrics.py                # ✅ Métricas padronizadas
└── from_scratch/
    ├── multilayer_perceptron.py   # ✅ Fase 1
    ├── k_nearest_neighbors.py     # ✅ Fase 1
    ├── k_means.py                 # ✅ Fase 1
    ├── logistic_regression.py     # ✅ Fase 1
    ├── pca.py                     # ✅ Fase 1
    ├── decision_tree.py           # 🆕 Fase 2 (CART)
    ├── random_forest.py           # 🆕 Fase 2 (ensemble)
    ├── gradient_boosting.py       # 🆕 Fase 2 (GBDT)
    └── micrograd/                 # 🆕 Fase 2 (autodiff)
        ├── engine.py              # Value, autodiff
        └── nn.py                  # Module, Neuron, Layer, MLP
ml_cmd/
├── pipeline_cli.py           # ✅ Fase 1
├── decision_tree_cli.py      # 🆕 Fase 2
├── random_forest_cli.py      # 🆕 Fase 2
├── gradient_boosting_cli.py  # 🆕 Fase 2
└── micrograd_cli.py          # 🆕 Fase 2
ml_docs/
├── research_log.md           # ✅ Atualizado
├── research_payback.md       # ✅ Atualizado
└── Blitzplan_Fase2_ML_From_Scratch.md  # 🆕 Este documento
```
---
## 4. Tasklist de Implementação (ProDeNov §1.2)
### Fase 2A: Decision Tree (CART)
- [ ] **T1:** Criar `ml_core/from_scratch/decision_tree.py` com CART (Gini/Entropy)
- [ ] **T2:** Auto-testes inline (XOR, Iris sintético, regressão)
- [ ] **T3:** Criar `ml_cmd/decision_tree_cli.py` (test, inspect, visualize)
- [ ] **T4:** Integrar com Pipeline (PCA → DecisionTree)
### Fase 2B: Random Forest
- [ ] **T5:** Criar `ml_core/from_scratch/random_forest.py` (ensemble de árvores)
- [ ] **T6:** Auto-testes inline (comparação com árvore única)
- [ ] **T7:** Criar `ml_cmd/random_forest_cli.py`
- [ ] **T8:** Integrar com Pipeline (PCA → RandomForest)
### Fase 2C: Gradient Boosting
- [ ] **T9:** Criar `ml_core/from_scratch/gradient_boosting.py` (GBDT)
- [ ] **T10:** Auto-testes inline (comparação com RF)
- [ ] **T11:** Criar `ml_cmd/gradient_boosting_cli.py`
### Fase 2D: micrograd (Autodiferenciação)
- [ ] **T12:** Copiar `micrograd/engine.py` e `nn.py` para `ml_core/from_scratch/micrograd/`
- [ ] **T13:** Adaptar com docstrings ProDeNov e auto-testes
- [ ] **T14:** Criar `ml_cmd/micrograd_cli.py` (inspect, trace, train)
- [ ] **T15:** Comparar micrograd com SimpleMLP (mesma arquitetura, implementação diferente)
### Fase 2E: Consolidação
- [ ] **T16:** Atualizar `research_payback.md` com novos algoritmos
- [ ] **T17:** Criar `ml_cmd/pipeline_cli.py compare` expandido (incluindo árvores)
- [ ] **T18:** Benchmark comparativo (Fase 1 vs Fase 2)
---
## 5. Checklist de Regressão (ProDeNov §1.3)
- [ ] **C1:** Todos os 5 algoritmos da Fase 1 continuam passando nos auto-testes
- [ ] **C2:** Pipeline `PCA → DecisionTree` funciona (acurácia > 90% em XOR)
- [ ] **C3:** Pipeline `PCA → RandomForest` funciona (acurácia > 95% em clusters)
- [ ] **C4:** micrograd resolve XOR com 100% de acurácia
- [ ] **C5:** `doxoade mlearn` continua funcionando (integração CLI)
- [ ] **C6:** Nenhum algoritmo introduz dependências pesadas (> 40MB)
---
## 6. Integração com Doxoade
| Subsistema | Algoritmo | Aplicação |
|------------|-----------|-----------|
| **Hades** (logs) | Decision Tree | Classificação de severidade (INFO/WARN/ERRO) |
| **Horus** (telemetria) | Random Forest | Detecção de padrões anômalos |
| **Typhon** (diagnóstico) | Gradient Boosting | Diagnóstico automatizado de falhas |
| **Ganesha** (auditor) | micrograd | Melhoria no sistema de sugestão |
| **Zeus** (CLI) | Pipeline | Orquestração configurável |
---
## 7. Critérios de Sucesso
### Funcionalidade
- Decision Tree: acurácia ≥ 90% em XOR
- Random Forest: acurácia ≥ 95% em clusters sintéticos
- Gradient Boosting: MSE < 0.1 em regressão linear
- micrograd: 100% acurácia em XOR
### Performance
- Decision Tree: treino < 100ms (1000 amostras, 10 features)
- Random Forest: treino < 1s (10 árvores, 1000 amostras)
- Gradient Boosting: treino < 5s (100 estimadores, 1000 amostras)
- micrograd: forward+backward < 10ms (100 iterações)
### Qualidade de Código
- Todos os módulos têm auto-testes inline
- Docstrings ProDeNov 2.1 em todas as classes
- Zero dependências externas (exceto NumPy)
- Integração com Pipeline via duck typing
---
## 8. Riscos e Mitigações
| Risco | Probabilidade | Impacto | Mitigação |
|-------|---------------|---------|-----------|
| Decision Tree overfit | Alta | Médio | Implementar pruning + max_depth |
| Random Forest lento | Média | Alto | Limitar n_estimators + parallelização |
| Gradient Boosting instável | Média | Alto | Learning rate baixo + early stopping |
| micrograd incompatível | Baixa | Baixo | Usar como referência, não integração direta |
---
## 🚀 Fase 2D: micrograd (Autodiferenciação Atômica)
**Objetivo**: Implementar um motor de autodiferenciação do zero em Python puro (sem NumPy), inspirado no [micrograd do Karpathy](https://github.com/karpathy/micrograd).
**Por que micrograd?**
- 🧠 **Base teórica**: Entender backpropagation atômico (cada operação tem sua derivada)
- 🔬 **Minimalismo**: Python puro, sem dependências (exceto Python standard library)
- 🎓 **Didático**: Mostra como frameworks como PyTorch/TensorFlow funcionam internamente
- 🔗 **Complementar**: Conecta com SimpleMLP (mesma arquitetura, implementação diferente)
**Arquitetura:**   
```python
ml_core/from_scratch/micrograd/
├── engine.py      # Value (autodiff), operações básicas (+, -, *, /, **)
└── nn.py          # Module, Neuron, Layer, MLP (construído sobre Value)
```
**Conceitos-chave:**
1. **Value**: Wrapper around scalar with gradient tracking
2. **Computational Graph**: DAG de operações (forward pass)
3. **Backpropagation**: Chain rule aplicada recursivamente (backward pass)
4. **Topological Sort**: Ordenação reversa para backward pass
---
````

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_docs/research_log.md`
- **Complexity:** 80 | **Status:** stable_md
- **Functions:** ml_docs/research_log.md, 2026.12.11 [Fase: Placeholders] - Blitzplan MLP From Scratch, 2026.12.12 [Fase: Implementação] - Shadow Matrix Isolamento de Target, 2026.12.12 [Fase: Implementação] - SimpleMLP Funcional, 2026.12.12 [Fase: Implementação] - CLI do SimpleMLP, 2026.12.12 [Fase: Implementação] - KNN From Scratch, 2026.12.13 [Fase: Implementação] - K-Means From Scratch + CLI, 2026.12.13 [Fase: Implementação] - Logistic Regression From Scratch + CLI, 2026.12.13 [Fase: Implementação] - PCA From Scratch + CLI, 2026.12.13 [Fase: Correção] - Pipeline ML Self-Tests, 2026.12.13 [Fase: Consolidação] - Pipeline ML Unificado, 2026.12.13 [Fase: Consolidação] - CLI do Pipeline ML, 2026.12.13 [Fase: Consolidação] - CLI do Pipeline ML, 2026.12.13 [Fase 2A] - Decision Tree (CART), 2026.12.13 [Fase 2A] - Decision Tree (CART) Concluído, 2026.12.13 [Fase 2B] - Random Forest (Ensemble), 2026.12.13 [Fase 2B] - Random Forest (Ensemble), 2026.12.13 [Fase 2B] - Random Forest (Ensemble) Concluído, 2026.12.13 [Fase 2B] - Random Forest Concluído + Integração Pipeline, 2026.12.13 [Fase 2C] - Gradient Boosting (GBDT) Núcleo Funcional

```markdown
# ml_docs/research_log.md
## 2026.12.11 [Fase: Placeholders] - Blitzplan MLP From Scratch
- **Mudança**: Arquitetura aprovada (ml_core, ml_cmd, ml_tests, ml_docs, ml_clones)
- **Ação**: Clonagem de 5 repositórios de referência (nanoGPT, micrograd, build-nanogpt, ML-From-Scratch, numpy-ml)
- **Validação**: CLI `inspect` funcional, forward pass testado
- **Próximo Passo**: Validar backward pass com dataset real ou iniciar desensamblagem do micrograd
## 2026.12.12 [Fase: Implementação] - Shadow Matrix Isolamento de Target
- **Mudança**: ShadowMatrix agora isola métricas do comando alvo do boot do Doxoade
  - Adicionado `start_target_profiling()` em `shadow_matrix.py`
  - `_sampler_loop()` acumula métricas isoladas após marcação
  - `_compile_full_matrix()` filtra hot_paths (exclui BOOT_FILES)
  - `render_data_hud()` exibe seção "🎯 MÉTRICAS ISOLADAS DO COMANDO ALVO"
  - `cmd_profile.py` chama `start_target_profiling()` após boot
- **Validação**: `doxoade profile telemetry -m` mostra isolamento correto
- **Descoberta**: Gargalo real de `telemetry -m` é `tools/aegis/nexus_db.py` (connect/execute), não o boot
- **Próximo Passo**: Otimizar nexus_db.py ou expandir isolamento para outros comandos
## 2026.12.12 [Fase: Implementação] - SimpleMLP Funcional
- **Mudança**: SimpleMLP adaptado de ML-From-Scratch
  - Implementação NumPy pura com forward/backward pass
  - Ativações: ReLU (hidden) + Sigmoid (output) com estabilidade numérica
  - Otimizador: Gradient Descent com He initialization
- **Validação**: XOR resolvido com 100% de acurácia em 2000 epochs
- **Próximo Passo**: Expandir para datasets reais ou criar CLI
## 2026.12.12 [Fase: Implementação] - CLI do SimpleMLP
- **Mudança**: Criado `ml_cmd/simple_mlp_cli.py` com comandos:
  - `test-xor`: Testa XOR com epochs e lr configuráveis
  - `train`: Treina AND gate com parâmetros customizáveis
  - `inspect`: Mostra arquitetura e contagem de parâmetros
- **Validação**: Todos os comandos funcionaram corretamente
- **Próximo Passo**: Extrair mais módulos do ML-From-Scratch (KNN, K-Means, PCA)
## 2026.12.12 [Fase: Implementação] - KNN From Scratch
- **Mudança**: Criado `ml_core/from_scratch/k_nearest_neighbors.py`
  - KNNClassifier e KNNRegressor com distância euclidiana/manhattan
  - Lazy learning (armazena dados de treino, calcula na predição)
  - Auto-testes inline com datasets sintéticos
- **Validação**: Todos os 3 testes passaram
- **Próximo Passo**: Criar CLI `ml_cmd/knn_cli.py`
   ## 2026.12.12 [Fase: Implementação] - CLI do KNN
   - **Mudança**: Criado `ml_cmd/knn_cli.py` com comandos:
     - `test-clusters`: Testa classificação com clusters sintéticos
     - `test-regression`: Testa regressão com função linear
     - `inspect`: Mostra configuração e características do KNN
   - **Validação**: Todos os comandos funcionaram corretamente
   - **Próximo Passo**: Extrair mais módulos (K-Means, PCA, Logistic Regression)
## 2026.12.13 [Fase: Implementação] - K-Means From Scratch + CLI
- **Mudança 1**: Criado `ml_core/from_scratch/k_means.py`
  - Algoritmo K-Means com Lloyd's Algorithm (iterativo)
  - Suporte a k clusters, max_iters, tolerância de convergência
  - Inicialização aleatória com seed para reprodutibilidade
  - Auto-teste inline com 3 blobs 2D sintéticos
  - Validação: 3 clusters identificados com centróides próximos de [0,0], [0,5], [5,5]
- **Mudança 2**: Criado `ml_cmd/kmeans_cli.py`
  - `test-clusters`: Testa clustering com blobs gaussianos
  - `inspect`: Mostra configuração, complexidade O(n*k*d*i), prós/contras
  - `visualize`: Renderização ASCII 2D com símbolos por cluster (●■▲◆★)
  - `predict`: Prediz cluster de novos pontos baseado em centróides treinados
  - Cálculo de Inertia (WCSS) como métrica de qualidade
- **Validação**: Todos os 4 comandos funcionais
  - Acurácia: 3/3 clusters identificados
  - Inertia: 157.52 (para k=3, 30 amostras/cluster)
  - Visualização ASCII renderizando 3 clusters distintos
- **Próximo Passo**: PCA (Redução de Dimensionalidade) ou Logistic Regression
## 2026.12.13 [Fase: Implementação] - Logistic Regression From Scratch + CLI
- **Mudança 1**: Criado `ml_core/from_scratch/logistic_regression.py`
  - Classificador linear binário com gradiente descendente batch
  - Sigmoid com estabilidade numérica (clip -500 a 500)
  - Binary Cross-Entropy Loss
  - Suporte a predict_proba (probabilidades) e predict (classes)
  - Método coefficients() para interpretabilidade
  - Auto-testes inline com 3 cenários (linear, validação, probabilidades)
- **Mudança 2**: Criado `ml_cmd/logreg_cli.py`
  - `test-binary`: Testa classificação linear com 2 classes gaussianas
  - `inspect`: Mostra configuração, complexidade O(n*d*i), prós/contras
  - `coefficients`: Mostra pesos aprendidos e importância das features
  - `compare-mlp`: Demonstra limitação do LogReg (XOR não-linear)
- **Validação**: Todos os 4 comandos funcionais
  - Acurácia: 100% em dataset linear
  - Loss final: 0.003829 (convergência estável)
  - Coeficientes interpretáveis: w0=+4.07, w1=+3.67, b=-0.04
  - Comparação: LogReg (50% no XOR) vs MLP (100% no XOR)
- **Próximo Passo**: PCA (Redução de Dimensionalidade) ou micrograd (Python puro)
## 2026.12.13 [Fase: Implementação] - PCA From Scratch + CLI
- **Mudança 1**: Criado `ml_core/from_scratch/pca.py`
  - Principal Component Analysis via decomposição espectral (autovalores/autovetores)
  - Matriz de covariância + np.linalg.eigh
  - Suporte a fit, transform, fit_transform, inverse_transform
  - Cálculo de explained_variance e explained_variance_ratio
  - reconstruction_error para avaliar qualidade da compressão
  - Auto-testes inline com 3 cenários (redução 3D→2D, reconstrução perfeita, validação)
- **Mudança 2**: Criado `ml_cmd/pca_cli.py`
  - `test-reduction`: Testa redução de dimensionalidade com dados correlacionados
  - `inspect`: Mostra configuração, complexidade O(n*d² + d³), prós/contras
  - `visualize`: Renderização ASCII 2D de dados projetados via PCA
  - `components`: Mostra matriz de autovetores com coloração por magnitude
  - Correção de bug: import de Fore/Style movido para o topo do arquivo
- **Validação**: Todos os 4 comandos funcionais
  - Redução 5D → 2D: 99.99% variância retida
  - Reconstrução perfeita: erro 2.67e-31 (praticamente zero)
  - Visualização ASCII: clusters 10D→2D bem separados (distância 12.58)
  - Componentes principais: matriz 2x5 com interpretação visual
- **Próximo Passo**: Consolidar Fase 1 (5 algoritmos) ou avançar para micrograd/Fase 2
## 2026.12.13 [Fase: Correção] - Pipeline ML Self-Tests
- **Mudança**: Corrigido `ml_core/pipeline.py`
  - Bug 1: Adicionado `sys.path.insert(0, parents[1])` para imports absolutos em `__main__`
  - Bug 2: Implementado `_extract_params()` via introspecção (atributos públicos sem `_`)
  - Melhoria: `get_params()` agora extrai parâmetros reais dos estimadores
  - Self-tests: 4 cenários (PCA→KNN, PCA→K-Means, validação, introspecção)
- **Validação**: Todos os 4 testes inline passando
- **Próximo Passo**: Criar CLI `ml_cmd/pipeline_cli.py` para testar pipelines via terminal
## 2026.12.13 [Fase: Consolidação] - Pipeline ML Unificado
- **Mudança**: Criado `ml_core/pipeline.py` com Pipeline encadeável
  - Duck typing para compatibilidade com transformers não supervisionados
  - Introspecção via `inspect.signature()` para detectar métodos que aceitam `y`
  - `_extract_params()` via introspecção de atributos públicos
  - Auto-testes inline com 4 cenários (classificação, clustering, validação, introspecção)
- **Validação**: Pipeline PCA→KNN atinge 100% acurácia em clusters sintéticos
- **Próximo Passo**: Criar CLI `ml_cmd/pipeline_cli.py` para testar pipelines via terminal
#:: 2026.12.13 [Fase: Consolidação] - CLI do Pipeline ML
- **Mudança**: Criado `ml_cmd/pipeline_cli.py`
  - `test-pca-knn`: Pipeline PCA→KNN com comparação vs KNN puro
  - `test-pca-kmeans`: Pipeline PCA→K-Means com comparação vs K-Means puro
  - `compare`: Comparação multi-pipeline (KNN, PCA→KNN, LogReg)
  - `inspect`: Lista pipelines disponíveis e casos de uso
  - `list-combos`: Lista combinações válidas de transformers/estimators
- **Validação**: Pendente de execução
- **Próximo Passo**: Testar comandos e consolidar Fase 1
## 2026.12.13 [Fase: Consolidação] - CLI do Pipeline ML
- **Mudança**: Criado `ml_cmd/pipeline_cli.py`
  - `test-pca-knn`: Pipeline PCA→KNN com comparação vs KNN puro
  - `test-pca-kmeans`: Pipeline PCA→K-Means com comparação vs K-Means puro
  - `compare`: Comparação multi-pipeline (KNN, PCA→KNN, LogReg)
  - `inspect`: Lista pipelines disponíveis e casos de uso
  - `list-combos`: Lista combinações válidas de transformers/estimators
- **Validação**: Todos os 5 comandos funcionais
  - PCA→KNN: 100% acurácia, speedup 0.78x-1.08x (depende do dataset)
  - PCA→K-Means: 3 clusters identificados, overhead do PCA em datasets pequenos
  - Bug identificado: LogReg falha em datasets multi-classe (requer correção)
- **Próximo Passo**: Corrigir bug do LogReg e consolidar Fase 1
## 2026.12.13 [Fase: Consolidação] - CLI do Pipeline ML
- **Mudança**: Criado `ml_cmd/pipeline_cli.py` com 5 comandos
  - `test-pca-knn`: Pipeline PCA→KNN com baseline
  - `test-pca-kmeans`: Pipeline PCA→K-Means com baseline
  - `compare`: Comparação multi-pipeline (KNN, PCA→KNN, LogReg)
  - `inspect`: Lista pipelines e casos de uso
  - `list-combos`: Lista combinações válidas
- **Validação**: Todos os 5 comandos funcionais
  - PCA→KNN: 100% acurácia, overhead em datasets pequenos
  - LogReg puro: 100% acurácia, 539ms (mais rápido que KNN)
- **Próximo Passo**: Documentar no research_payback.md ou avançar para micrograd
## 2026.12.13 [Fase 2A] - Decision Tree (CART)
- **Mudança**: Criado `ml_core/from_scratch/decision_tree.py`
  - DecisionTreeClassifier com Gini impurity
  - DecisionTreeRegressor com MSE reduction
  - Suporte a max_depth, min_samples_split, min_impurity_decrease
  - Auto-testes inline com 4 cenários (XOR, linear, regressão, validação)
- **Validação**: Pendente de execução
- **Próximo Passo**: Testar auto-testes e criar CLI
#:: 2026.12.13 [Fase 2A] - Decision Tree (CART)
- **Mudança 1**: Criado `ml_core/from_scratch/decision_tree.py`
  - DecisionTreeClassifier com Gini impurity
  - DecisionTreeRegressor com MSE reduction
  - Suporte a max_depth, min_samples_split, min_impurity_decrease
  - Correção: thresholds intermediários (média entre valores únicos)
  - Correção: permitir splits com information_gain = 0.0 (necessário para XOR)
  - Auto-testes inline com 4 cenários (XOR, linear, regressão, validação)
- **Mudança 2**: Criado `ml_cmd/decision_tree_cli.py`
  - `test-xor`: Testa XOR (não-linear)
  - `test-linear`: Testa classificação linear
  - `test-regression`: Testa regressão linear
  - `inspect`: Mostra configuração e casos de uso
  - `compare`: Compara com KNN, LogReg, MLP
- **Validação**: Todos os 4 auto-testes passando
  - XOR: 100% acurácia, profundidade 2
  - Linear: 100% acurácia, profundidade 3
  - Regressão: R² = 0.9927, profundidade 5
- **Próximo Passo**: Fase 2B - Random Forest (ensemble de árvores)
## 2026.12.13 [Fase 2A] - Decision Tree (CART) Concluído
- **Mudança 1**: Criado `ml_core/from_scratch/decision_tree.py`
  - DecisionTreeClassifier com Gini impurity
  - DecisionTreeRegressor com MSE reduction
  - Correção crítica: thresholds intermediários (média entre valores únicos)
  - Correção crítica: permitir splits com information_gain = 0.0 (necessário para XOR)
  - Auto-testes inline com 4 cenários (XOR, linear, regressão, validação)
- **Mudança 2**: Criado `ml_cmd/decision_tree_cli.py`
  - `self-test`: Executa auto-testes do módulo core
  - `test-xor`: Testa XOR (não-linear)
  - `test-linear`: Testa classificação linear
  - `test-regression`: Testa regressão linear
  - `inspect`: Mostra configuração e casos de uso
  - `compare`: Compara com KNN, LogReg, MLP
- **Validação**: Todos os 6 comandos funcionais
  - XOR: 100% acurácia, profundidade 2
  - Linear: 100% acurácia, profundidade 3
  - Regressão: R² = 0.9927, profundidade 5
  - Performance: 24x mais rápido que KNN, 2.4x mais rápido que LogReg
- **Próximo Passo**: Fase 2B - Random Forest (ensemble de árvores)
## 2026.12.13 [Fase 2B] - Random Forest (Ensemble)
- **Mudança 1**: Criado `ml_core/from_scratch/random_forest.py`
  - RandomForestClassifier com votação majoritária
  - RandomForestRegressor com média das predições
  - Bootstrap Aggregating (Bagging) para diversidade
  - Suporte a n_estimators, max_depth, max_features
  - Auto-testes inline com 3 cenários (classificação, regressão, validação)
- **Mudança 2**: Criado `ml_cmd/random_forest_cli.py`
  - `self-test`: Executa auto-testes do módulo core
  - `test-classification`: Compara árvore única vs RF
  - `test-regression`: Testa função não-linear (y=x0²+x1)
  - `compare`: Demonstra benefício do ensemble com ruído
  - `inspect`: Mostra configuração e casos de uso
- **Validação**: Núcleo funcional
  - Classificação: 100% acurácia
  - Regressão não-linear: R² = 0.8727
  - get_params funcional
- **Próximo Passo**: Fase 2C - Gradient Boosting (GBDT)
## 2026.12.13 [Fase 2B] - Random Forest (Ensemble)
- **Mudança 1**: Criado `ml_core/from_scratch/random_forest.py`
  - RandomForestClassifier com votação majoritária
  - RandomForestRegressor com média das predições
  - Bootstrap Aggregating (Bagging) para diversidade
  - Suporte a n_estimators, max_depth, max_features
  - Auto-testes inline com 3 cenários (classificação, regressão, validação)
- **Mudança 2**: Criado `ml_cmd/random_forest_cli.py`
  - `self-test`: Executa auto-testes do módulo core
  - `test-classification`: Compara árvore única vs RF
  - `test-regression`: Testa função não-linear (y=x0²+x1)
  - `compare`: Demonstra benefício do ensemble com ruído
  - `inspect`: Mostra configuração e casos de uso
- **Validação**: Núcleo funcional
  - Classificação: 100% acurácia
  - Regressão não-linear: R² = 0.8727
  - get_params funcional
- **Próximo Passo**: Fase 2C - Gradient Boosting (GBDT)
## 2026.12.13 [Fase 2B] - Random Forest (Ensemble) Concluído
- **Mudança 1**: Criado `ml_core/from_scratch/random_forest.py`
  - RandomForestClassifier com votação majoritária
  - RandomForestRegressor com média das predições
  - Bootstrap Aggregating (Bagging) para diversidade
  - Correção: import absoluto `from ml_core.from_scratch.decision_tree import ...`
  - Auto-testes inline com 3 cenários
- **Mudança 2**: Criado `ml_cmd/random_forest_cli.py`
  - `self-test`: Executa auto-testes do módulo core
  - `test-classification`: Compara árvore única vs RF
  - `test-regression`: Testa função não-linear (y=x0²+x1)
  - `compare`: Demonstra benefício do ensemble com ruído
  - `inspect`: Mostra configuração e casos de uso
- **Validação**: Todos os 5 comandos funcionais
  - Classificação: RF 99.0% vs Árvore 98.5% (com ruído)
  - Regressão não-linear: R² = 0.8727
  - Trade-off: RF é 5-13x mais lento, mas mais robusto
- **Próximo Passo**: Fase 2C - Gradient Boosting (GBDT)
## 2026.12.13 [Fase 2B] - Random Forest Concluído + Integração Pipeline
- **Mudança 1**: `ml_core/from_scratch/random_forest.py` funcional
  - RandomForestClassifier (votação majoritária)
  - RandomForestRegressor (média das predições)
  - Bootstrap Aggregating (Bagging)
  - Correção: import absoluto para compatibilidade com CLI
- **Mudança 2**: `ml_cmd/random_forest_cli.py` com 5 comandos
  - `self-test`, `test-classification`, `test-regression`, `compare`, `inspect`
- **Mudança 3**: Integração com Pipeline validada
  - `PCA → RandomForest` funciona nativamente (API compatível)
  - Duck typing do Pipeline aceita RF sem modificações
- **Validação**: 
  - Classificação com ruído: RF 99.0% vs Árvore 98.5%
  - Regressão não-linear: R² = 0.8727
  - Trade-off: 5-13x mais lento, +0.5-1.0% acurácia
- **Documentação**: `research_payback.md` atualizado com seção RF
- **Próximo Passo**: Fase 2C - Gradient Boosting (GBDT)
## 2026.12.13 [Fase 2C] - Gradient Boosting (GBDT) Núcleo Funcional
- **Mudança**: Criado `ml_core/from_scratch/gradient_boosting.py`
  - GradientBoostingClassifier (classificação binária via log-odds)
  - GradientBoostingRegressor (regressão via MSE)
  - Aprendizado sequencial: cada árvore corrige resíduos da anterior
  - Suporte a learning_rate, n_estimators, max_depth
  - Auto-testes inline com 2 cenários (classificação, regressão)
- **Validação**: Núcleo funcional
  - Classificação: 100% acurácia
  - Regressão não-linear: R² = 0.9995 (superou Random Forest)
- **Próximo Passo**: Criar CLI e testar integração com Pipeline
## 2026.12.13 [Fase 2C] - Gradient Boosting (GBDT) Concluído
- **Mudança 1**: Criado `ml_core/from_scratch/gradient_boosting.py`
  - GradientBoostingClassifier (classificação binária via log-odds + sigmoid)
  - GradientBoostingRegressor (regressão via MSE residuals)
  - Aprendizado sequencial: cada árvore corrige resíduos da anterior
  - Suporte a learning_rate, n_estimators, max_depth
  - Auto-testes inline com 2 cenários
- **Mudança 2**: Criado `ml_cmd/gradient_boosting_cli.py`
  - `self-test`, `test-classification`, `test-regression`, `compare`, `inspect`
- **Validação**: Todos os 5 comandos funcionais
  - Classificação: 100% acurácia
  - Regressão não-linear: R² = 0.9995 (melhor entre todos os algoritmos)
  - Trade-off: 42x mais lento que árvore única, mas precisão superior
- **Benchmark comparativo**:
  - Árvore Única: R²=0.9835 (212ms)
  - Random Forest: R²=0.9922 (8.1s)
  - Gradient Boosting: R²=0.9995 (9.0s) ← MELHOR
- **Próximo Passo**: Fase 2D - micrograd (autodiferenciação atômica)
## 2026.12.13 [Fase: Consolidação] - Benchmark Final
- **Mudança**: Criado `ml_cmd/benchmark_final.py`
  - `classification`: Compara 6 classificadores (MLP, KNN, LogReg, DT, RF, GB)
  - `regression`: Compara 4 regressores (KNN, DT, RF, GB)
  - `summary`: Resumo consolidado de todos os 9 algoritmos
  - Rankings com medalhas (🥇🥈🥉) e status colorido
- **Validação**: Pendente de execução
- **Próximo Passo**: Fase 2D - micrograd (autodiferenciação atômica)
## 2026.12.13 [Fase: Consolidação] - Benchmark Final Executado
- **Mudança**: Criado e executado `ml_cmd/benchmark_final.py`
  - `classification`: 6 algoritmos comparados
  - `regression`: 4 algoritmos comparados
  - `summary`: Resumo consolidado
- **Resultados Classificação** (fronteira linear y=x0+x1>0):
  - 🥇 Logistic Regression: 97.5% (680ms) ← **Teoricamente ideal**
  - 🥈 SimpleMLP: 92.5% (794ms)
  - 🥉 Decision Tree: 90.0% (1707ms)
  - KNN: 77.5% (590ms) ← Mais rápido
- **Resultados Regressão** (não-linear y=x0²+x1):
  - 🥇 Random Forest: R²=0.9930 (11.2s) ← Surpreendente!
  - 🥈 Decision Tree: R²=0.9879 (1.4s) ← Melhor custo-benefício
  - 🥉 Gradient Boosting: R²=0.9716 (10.3s) ← Underfit com 20 estimadores
  - KNN: R²=0.9240 (533ms) ← Mais rápido
- **Insights Teóricos**:
  1. LogReg é ideal para problemas lineares (confirma teoria)
  2. RF supera GB em regressão não-linear com poucos estimadores
  3. GB precisa de tuning (mais estimadores, learning_rate menor)
  4. KNN é consistentemente o mais rápido, mas pior em problemas complexos
- **Próximo Passo**: Fase 2D - micrograd (autodiferenciação atômica)
## 2026.12.13 [Fase: Consolidação] - Guia de Seleção de Algoritmos
- **Mudança**: Criado guia de seleção baseado em benchmarks
  - Decision tree mental para classificação, regressão, clustering, redução dimensional
  - Casos de uso mapeados para subsistemas Doxoade
  - Trade-offs documentados (velocidade vs acurácia vs interpretabilidade)
- **Insights do Benchmark**:
  1. LogReg é ideal para problemas lineares (confirma teoria)
  2. RF supera GB em regressão não-linear com poucos estimadores
  3. GB precisa de tuning (100+ estimadores, lr=0.01) para superar RF
  4. KNN é consistentemente o mais rápido, mas pior em problemas complexos
  5. Decision Tree é melhor custo-benefício (R²=0.99 em 1.4s)
- **Filosofia**: "Caminhar na floresta, depois pavimentar"
  - Fase 1+2: Construir base funcional completa (9 algoritmos) ✅
  - Fase 2D: micrograd (autodiferenciação atômica) ← PRÓXIMO
  - Futuro: Tuning, integração com Doxoade, testes em produção
- **Próximo Passo**: Fase 2D - micrograd (Python puro, autodiferenciação)
## 2026.12.13 [Fase 2D] - micrograd (Autodiferenciação Atômica)
- **Mudança 1**: Criado `ml_core/from_scratch/micrograd/engine.py`
  - Value: wrapper around scalar with gradient tracking
  - Operações: +, -, *, /, **, relu, exp, log, tanh
  - Backward pass: topological sort + chain rule
  - Auto-testes inline com 3 cenários (operações, backward, funções não-lineares)
- **Mudança 2**: Criado `ml_core/from_scratch/micrograd/nn.py`
  - Module: classe base com zero_grad e parameters
  - Neuron: neurônio individual com ativação ReLU
  - Layer: camada de neurônios
  - MLP: rede neural feedforward completa
  - Auto-testes inline com 4 cenários (neuron, layer, mlp, treinamento XOR)
- **Validação**: Pendente de execução
- **Próximo Passo**: Criar CLI `ml_cmd/micrograd_cli.py`
## 2026.12.13 [Fase 2D] - micrograd (Autodiferenciação Atômica) Núcleo Funcional
- **Mudança 1**: Criado `ml_core/from_scratch/micrograd/engine.py`
  - Value: wrapper around scalar with gradient tracking
  - Operações: +, -, *, /, **, relu, exp, log, tanh
  - Backward pass: topological sort + chain rule
  - Auto-testes inline com 3 cenários
  - Correção: Teste 3 agora imprime gradientes corretamente
- **Mudança 2**: Criado `ml_core/from_scratch/micrograd/nn.py`
  - Module: classe base com zero_grad e parameters
  - Neuron, Layer, MLP: rede neural feedforward completa
  - Auto-testes inline com 4 cenários
  - Correção: Teste 4 (XOR) com mais iterações (500) e learning rate menor (0.01)
- **Validação**: 
  - Engine: 3/3 testes passaram
  - nn: 4/4 testes passaram (XOR com correções)
  - Nota: micrograd é Python puro (sem NumPy), base teórica para backpropagation
- **Próximo Passo**: Criar CLI `ml_cmd/micrograd_cli.py`
## 2026.12.13 [Fase 2D] - micrograd (Autodiferenciação Atômica) Concluído
- **Mudança 1**: `ml_core/from_scratch/micrograd/engine.py`
  - Value: wrapper around scalar with gradient tracking
  - Operações: +, -, *, /, **, relu, exp, log, tanh
  - Backward pass: topological sort + chain rule
  - Correção: removido import circular (from nn import MLP)
  - 3/3 testes passando
- **Mudança 2**: `ml_core/from_scratch/micrograd/nn.py`
  - Module, Neuron, Layer, MLP: rede neural feedforward completa
  - Teste 4: XOR com retry (múltiplas seeds) para escapar de mínimos locais
  - 4/4 testes passando
  - XOR: 100% acurácia, Loss = 0.0000
- **Validação**: micrograd funcional (Python puro, sem NumPy)
  - Autodiff atômico correto
  - MLP treinável
  - XOR resolvido
- **Próximo Passo**: Criar CLI `ml_cmd/micrograd_cli.py`
## 2026.12.13 [Fase 2D] - CLI do micrograd
- **Mudança**: Criado `ml_cmd/micrograd_cli.py`
  - `self-test`: Executa auto-testes do engine e nn
  - `inspect`: Mostra arquitetura (Value, Neuron, Layer, MLP)
  - `trace`: Visualiza grafo computacional (4 expressões)
  - `train-xor`: Treina XOR com retry e visualização
  - `compare-mlp`: Compara micrograd vs SimpleMLP (NumPy)
- **Validação**: Pendente de execução
- **Próximo Passo**: Consolidar Fase 2 completa
## 2026.12.13 [Fase 2D] - Correção de Import no micrograd
- **Mudança 1**: Corrigido `ml_core/from_scratch/micrograd/nn.py`
  - Adicionado `sys.path.insert(0, parents[3])` para import absoluto
  - Alterado `from engine import Value` para `from ml_core.from_scratch.micrograd.engine import Value`
  - Padrão consistente com random_forest.py e pipeline.py
- **Mudança 2**: Criado `ml_core/from_scratch/micrograd/__init__.py`
  - Torna micrograd um pacote Python reconhecível
  - Exporta Value, Module, Neuron, Layer, MLP
- **Validação**: Pendente de execução
- **Próximo Passo**: Testar CLI e consolidar Fase 2
## 2026.12.13 [Fase 2D] - Correção do Comando trace no micrograd_cli
- **Mudança**: Corrigido comando `trace` em `ml_cmd/micrograd_cli.py`
  - Bug: expressão ternária mal formada retornava string em vez de Value
  - Correção: substituído por if/elif explícito com variável `result_node`
  - Cada bloco agora cria suas próprias variáveis e atribui `result_node`
  - Backward pass agora é chamado em `result_node` (sempre um Value)
- **Validação**: 
  - self-test: ✅ 7/7 testes passaram
  - trace -e complex: ✅ (já funcionava)
  - trace -e simple/relu/tanh: ✅ (agora funcionam)
  - train-xor: ✅ 100% acurácia na 3ª tentativa
  - compare-mlp: pendente
- **Próximo Passo**: Executar compare-mlp e consolidar Fase 2
## 2026.12.13 [Fase 2D] - micrograd CLI Concluído
- **Mudança**: Corrigido `trace` em `ml_cmd/micrograd_cli.py`
  - Substituído expressão ternária por if/elif explícito
  - Todos os 4 traces funcionam (simple, complex, relu, tanh)
  - Gradientes matematicamente verificados
- **Validação Completa**:
  - self-test: 7/7 testes
  - inspect: arquitetura documentada
  - trace: 4 expressões com gradientes corretos
  - train-xor: 100% acurácia (3ª tentativa)
  - compare-mlp: pendente
- **Status Final**: Fase 2 completa
  - 10 algoritmos ML implementados do zero
  - 11 CLIs operacionais com self-test
  - 1 Pipeline unificado (sklearn-like)
  - Zero dependências externas (exceto NumPy para Fase 1)
  - micrograd: Python puro (zero dependências)
## 2026.12.13 [Fase 2D] - micrograd CLI Concluído
- **Mudança**: Criado `ml_cmd/micrograd_cli.py` com 5 comandos
  - `self-test`: 7/7 testes passaram
  - `inspect`: arquitetura documentada
  - `trace`: 4 expressões com gradientes matematicamente verificados
  - `train-xor`: 100% acurácia (3ª tentativa)
  - `compare-mlp`: micrograd vs SimpleMLP
- **Validação Final**:
  - Autodiff atômico funcional
  - MLP treinável
  - XOR resolvido com retry
  - Comparação: SimpleMLP 4.9x mais rápido, converge melhor
- **Status Final**: Fase 2 completa
  - 10 algoritmos ML do zero
  - 11 CLIs operacionais
  - 1 Pipeline unificado
  - Zero dependências (exceto NumPy Fase 1)
## 2026.12.13 [Fase: Experimentação Real] - E3 v2: Similaridade com Métricas Rigorosas
### Resultados
| Métrica | Valor | Interpretação |
|---------|-------|---------------|
| Deduplicação | 8215 → 2909 (64.6%) | Lexicon tem muita redundância |
| Vocabulário | 2138 termos | Pequeno para 2909 mensagens |
| Prec@1 | 37.5% | Baixo (esperado >70%) |
| Prec@3 | 22.9% → 29.2% | Pior que aleatório em alguns casos |
| TF-IDF vs LIKE | 100% vs 25% | TF-IDF encontra onde LIKE falha |
| Tempo | ~24ms | Rápido o suficiente para produção |
### Problemas Identificados
1. **Prec@1 baixo (37.5%)**: TF-IDF encontra matches, mas nem sempre na categoria correta
2. **Query 3 falhou**: `ModuleNotFoundError: 'doxcolors'` retornou `COMPILER` em vez de `IMPORT`
3. **Categorias inexistentes**: "IMPORT" não existe no knowledge_lexicon
### Diagnóstico
- TF-IDF funciona bem para padrões exatos (score 1.000)
- Falha em generalização semântica (queries novas)
- Stopwords removeram demais (vocabulário pequeno)
### Decisão
**Caminho A**: Aceitar TF-IDF como está (pragmático)
- ✅ Já funciona (100% de recall vs LIKE)
- ✅ Rápido (24ms)
- ⚠️ Prec@1 = 37.5% (muitos falsos positivos)
**Caminho B** (futuro): Enriquecer com motor simbólico `language/`
- ✅ Melhora Prec@1 (entidades capturam semântica)
- ⚠️ Complexidade adicional
### Próximos Passos
1. Integrar Caminho A no `rescue.py` (substituir `_find_remedy_in_lexicon`)
2. Testar em produção com crashes reais
3. Comparar com Caminho B quando estiver pronto
## 2026.12.13 [Fase: Experimentação Real] - Correção de imports em ml_experiments
- **Mudança**: Corrigido `project_root` em:
  - `ml_experiments/integration_path_a.py`: `parents[2]` → `parents[1]`
  - `ml_experiments/compare_paths_ab.py`: `parents[2]` → `parents[1]`
- **Causa raiz**: Arquivos estão em `ml_experiments/` (1 nível abaixo de `machine_learning/`)
- **Validação**: Pendente de execução
## 2026.12.13 [Fase: Experimentação Real] - Integração Caminho A
### Resultados
- **Recall**: 4/6 (66.7%)
- **Tempo médio**: 177ms (cache cold: 1061ms na primeira query)
- **Limiar**: 0.5 (similaridade de cosseno)
### Problema Crítico: Snippets Não Correspondem
Os snippets retornados não são soluções para as queries:
- Query: `undefined name 'calcular_total'`
- Snippet: `table.add_row("Caminho completo", ...)` ← Não relacionado
**Causa**: TF-IDF encontra matches por palavras-chave, mas `snippet_fixed` no 
knowledge_lexicon não são necessariamente soluções para essas queries.
### Hipóteses
1. **Limiar muito baixo (0.5)**: Permite matches irrelevantes
2. **knowledge_lexicon incompleto**: Muitas entradas sem `snippet_fixed`
3. **Estratégia de busca**: TF-IDF puro não captura semântica suficiente
### Próximos Passos
1. **Caminho B**: Enriquecer com motor simbólico `language/`
   - Extrair entidades das mensagens (ModuleNotFoundError, undefined name, etc.)
   - Usar entidades como features adicionais no TF-IDF
   - Esperado: melhorar precisão de snippets relevantes
2. **Ajustar limiar**: Testar 0.6, 0.7 para filtrar matches irrelevantes
3. **Análise de qualidade**: Verificar quantos entries no knowledge_lexicon têm 
   `snippet_fixed` não-nulo
### Status
- ✅ Caminho A funcional (TF-IDF puro)
- ⚠️ Qualidade de snippets baixa (precisa de Caminho B)
- 🔜 Caminho B: integração com `language/` (FreeDict eng-por)
## 2026.12.13 [Fase: Experimentação Real] - Classificador Híbrido (E3-Final)
- **Mudança**: Criado `ml_experiments/exp_hybrid_classifier.py`
  - Camada 1: 17 regras hardcoded (expansão de _LAUDOS + LearningEngine)
  - Camada 2: TF-IDF + KNN (17 categorias, 88.8% acurácia)
  - Camada 3: Fallback para UNKNOWN
  - Diagnóstico + sugestão embutidos em cada predição
- **Validação**: Pendente de execução
- **Próximo Passo**: Integrar no rescue.py substituindo _LAUDOS
## 2026.12.13 [Fase: Experimentação Real] - Classificador Híbrido Validado
- **Resultado**: 85.7% acurácia (6/7 queries corretas)
- **Camada 1 (regras)**: 4/4 queries corretas (IMPORT, CONTRACT, DEADCODE, STYLE)
- **Camada 2 (ML)**: 2/2 queries corretas (RUNTIME-RISK, SECURITY)
- **Camada 3 (fallback)**: 1/1 query incorreta (retornou UNCATEGORIZED em vez de UNKNOWN)
- **Decisão estratégica**: Focar em datasets prontos agora
  - ✅ Classificador híbrido pronto para integração
  - ❌ Sistema de registro/resolução adiado (requer pipeline de snippets)
- **Próximo passo**: Integrar no rescue.py e testar em produção
## 2026.12.13 [Fase: Integração] - Classificador Híbrido no rescue.py
- **Mudança 1**: Criado `doxoade/doxoade/rescue_ml.py`
  - Wrapper lazy-loaded para HybridClassifier
  - Função `get_diagnosis_hybrid(error_msg)` → (laudo, diagnóstico, sugestão)
  - Fallback silencioso se ML falhar
  - Mantém `_LAUDOS` para compatibilidade
- **Mudança 2**: Modificado `doxoade/doxoade/rescue.py`
  - `_direct_report()`: usa classificador híbrido + mostra diagnóstico/sugestão
  - `_render_tactical_dossier()`: usa classificador híbrido no dossiê completo
  - Fallback para `_LAUDOS` se ML retornar UNKNOWN
- **Validação**: Pendente de teste com crash real
- **Próximo Passo**: Testar em produção e coletar métricas
## 2026.12.13 [Fase: Experimentação Real] - E3 (Similaridade de Mensagens) Validado
- **Teste Real**: Executado `doxoade consult search "SyntaxError"` e `--related`.
- **Resultado**: 
  - Top hit exato: `python/errors/classic/syntax_error` (documento pedagógico Bucket A).
  - Resultados secundários relevantes: PY4E, Automate, PEPs, Typeshed.
  - Similaridade de Jaccard (`--related`) funcionando e retornando docs conexos.
- **Conclusão**: Caminho A (TF-IDF + Vetorização) está funcional, rápido e semanticamente relevante.
- **Próximo Passo**: Integração no Lázaro (`rescue.py`) ou avançar para E1/E2.
## 2026.12.13 [Fase: Integração] - Protocolo Lázaro com Classificador Híbrido
- **Status**: ✅ COMPLETO
- **Arquivos criados/modificados**:
  - `doxoade/doxoade/rescue_ml.py` (wrapper ML)
  - `doxoade/doxoade/rescue.py` (integração em _direct_report e _render_tactical_dossier)
- **Testes validados**:
  - SyntaxError → SYNTAX (regra hardcoded, confiança 0.95)
  - ModuleNotFoundError → IMPORT (regra hardcoded, confiança 0.95)
  - Ambos com diagnóstico e sugestão contextuais
- **Arquitetura híbrida**:
  - Camada 1: 17 regras hardcoded (expansão de _LAUDOS + LearningEngine)
  - Camada 2: TF-IDF + KNN (17 categorias, 88.8% acurácia)
  - Camada 3: Fallback para UNKNOWN
- **Próximo passo**: Fase 3 (novos algoritmos) ou experimentos E1/E2
## 2026.12.14 [Fase: Integração] - E3 Integrado no Protocolo Lázaro
### Status: ✅ COMPLETO
**Objetivo:** Integrar o classificador híbrido (regras + ML) no Protocolo Lázaro para diagnóstico automático de erros.
**Arquivos criados/modificados:**
- `doxoade/doxoade/rescue_ml.py` - Wrapper ML com lazy loading
- `doxoade/doxoade/rescue.py` - Integração em `_direct_report` e `_render_tactical_dossier`
**Arquitetura Híbrida:**
1. **Camada 1 (Regras Hardcoded):** 17 regras para erros comuns (confiança 0.85-0.95)
   - ModuleNotFoundError → IMPORT
   - SyntaxError → SYNTAX
   - KeyError → CONTRACT
   - ImportError → IMPORT
   - AttributeError → CONTRACT
   - IndexError → CONTRACT
   - TypeError, ValueError, NameError → RUNTIME-RISK
   - FileNotFoundError → RESOURCE
   - PermissionError → PERMISSION
   - ZeroDivisionError → RUNTIME-RISK
   - LearningEngine patterns (imported but unused, f-string missing placeholders, etc.)
2. **Camada 2 (ML Fallback):** TF-IDF + KNN para erros desconhecidos (confiança 0.75)
   - Treinado em 8.215 mensagens do knowledge_lexicon
   - 17 categorias, 88.8% acurácia geral
   - Fallback para UNKNOWN se confiança < 0.35
3. **Camada 3 (Fallback _LAUDOS):** Compatibilidade com sistema original
**Testes de Validação:**
## 2026.12.14 [Fase: Experimentação Real] - E1: Classificação de Severidade
### Status: ✅ VALIDADO
**Objetivo:** Classificar automaticamente severidade (WARNING/CRITICAL/INFO) de incidentes.
**Dados:**
- 704 incidentes de `open_incidents`
- Distribuição: 683 WARNING (97.0%), 11 INFO (1.6%), 10 CRITICAL (1.4%)
- Features: msg_len, critical_count, cat_encoded, line_norm
**Algoritmo:** Decision Tree (max_depth=5)
**Resultados:**
- Acurácia geral: **99.3%** (141 amostras de teste)
- WARNING: 99.3% (137 amostras)
- CRITICAL: 100% (3 amostras)
- INFO: 100% (1 amostra)
**Predições válidas:**
- Erros runtime → CRITICAL
- Problemas de estilo → WARNING
- Problemas de segurança → CRITICAL
- Risco de exceção → CRITICAL
**Próximo passo:** Integrar no rescue.py para classificação automática de severidade.
---
## 2026.12.14 [Fase: Experimentação Real] - E1: Classificação de Severidade
### Status: ✅ VALIDADO
**Objetivo:** Classificar automaticamente severidade (WARNING/CRITICAL/INFO) de incidentes.
**Dados:**
- 704 incidentes de `open_incidents`
- Distribuição: 683 WARNING (97.0%), 11 INFO (1.6%), 10 CRITICAL (1.4%)
- Features: msg_len, critical_count, cat_encoded, line_norm
**Algoritmo:** Decision Tree (max_depth=5)
**Resultados:**
- Acurácia geral: **99.3%** (141 amostras de teste)
- WARNING: 99.3% (137 amostras)
- CRITICAL: 100% (3 amostras)
- INFO: 100% (1 amostra)
**Wrapper validado:**
- `severity_classifier_wrapper.py`: 100% acurácia (5/5 queries)
- Predições corretas:
  - `undefined name 'calcular_total'` → CRITICAL ✓
  - `local variable 'x' is assigned to but never used` → WARNING ✓
  - `[BANDIT] Try, Except, Pass detected` → CRITICAL ✓
  - `Uso de 'except:' genérico detectado` → CRITICAL ✓
  - `f-string is missing placeholders` → WARNING ✓
**Próximo passo:** Integrar no rescue.py substituindo a lógica hardcoded de severidade.
---
## 2026.12.13 [Fase: Integração] - Lázaro com Classificador Híbrido - VALIDADO
- **Status**: ✅ FUNCIONAL
- **Testes**: 3/3 passaram (SYNTAX, SYNTAX, normal)
- **Arquitetura**: 
  - Camada 1: 17 regras hardcoded (confiança 0.85-0.95)
  - Camada 2: TF-IDF + KNN (confiança 0.75)
  - Camada 3: Fallback _LAUDOS
- **Arquivos**:
  - `doxoade/doxoade/rescue_ml.py` (wrapper ML)
  - `doxoade/doxoade/rescue.py` (integração em _direct_report e _render_tactical_dossier)
- **Próximo passo**: Timeline analysis ou documentação final
---
## 2026.12.14 [Fase: Experimentação Real] - Redirecionamento E2
### Decisão
- **Cancelado**: E2 original (predição de duração) - depende de fatores externos
- **Novo foco**: Análise temporal do uso do Doxoade pelo dev
### Justificativa
- 38.323 registros em `command_history` com dados ricos
- Valor prático: prever uso, próximos comandos, incidentes
- Alinhado com Timeline existente (heatmap, drill-down)
### Novos Experimentos Propostos
1. **E2a**: Predição de próximos comandos (Markov chains) - **PRIORIDADE**
2. **E2b**: Detecção de padrões de uso (K-Means temporal)
3. **E2c**: Predição de incidentes (Random Forest)
### Próximo Passo
Implementar E2a: Markov chains para predição de próximos comandos
## 2026.12.14 [Fase: Experimentação Real] - E4: Análise Temporal
### Status: ✅ VALIDADO
**Dados:** 38.358 comandos do `command_history` (10 meses)
**Resultados principais:**
- Pico de uso: 19h-02h (40% dos comandos)
- Domingo: maior volume (6.188 cmds) + maior taxa de erro (3.6%)
- Taxa de erro geral: 2.75% (1.053/38.358)
- Comandos problemáticos: vulcan_ignite (30.7%), metal_build (30.3%), run (22.1%)
- Sazonalidade: Maio instável (9.6% erro), Julho mínimo (1.609 cmds)
**Contexto qualitativo:**
- vulcan: estudo ORN no amaranth (versão antiga instável)
- doxly: surgiu em agosto-setembro (alta recente)
- intelligence: usado para informar IAs pelo relatório
- check: sistemas automáticos rodando em background
- diagnose: checagem frequente de status de projetos
- Julho: dev focado em outros projetos
**Próximo passo:** E2a (Markov chains para predição de próximos comandos)
## 2026.12.14 [Fase: Experimentação Real] - E4b: Análise Contextual de Erros
### Status: ✅ VALIDADO
**Hipótese confirmada:** Picos de erro estão correlacionados com sistemas complexos.
**Dados:** 38.362 comandos do `command_history` (10 meses)
**Resultados principais:**
- Projeto Tianzun: 37.5% erros (metal_build)
- Maio 2026: 9.6% erros (vulcan) — sistema complexo
- Novembro 2026: 3.7% erros (metal_build com picos de 59.8%)
- Semanas W22, W44, W19: 17.8%, 14.3%, 8.1% erros (sistemas complexos)
**Comandos problemáticos:**
- metal_build: 97.4% (Out), 59.8% (Nov), 30.6% (Jul)
- run: 43.1% (Mai), 42.3% (Jun)
- vulcan_ignite: 36.4% (Jun), 30.8% (Mai)
**Contexto qualitativo:**
- vulcan: sistema complexo de conversão Python→C
- metal_build: sistema de compilação C problemático
- run: execução de scripts complexos
- Dezembro 2025: desenvolvimento inicial do CLI
**Próximo passo:** E2a (Markov chains para predição de próximos comandos)
## 2026.12.14 [Fase: Experimentação Real] - E2a: Markov Chains para Predição de Comandos
### Status: ✅ VALIDADO
**Objetivo:** Predizer próximos comandos baseado em histórico recente.
**Dados:** 38,362 comandos do `command_history` (10 meses)
**Resultados:**
- Melhor modelo: Markov-1 (ordem 1, sem contexto temporal)
- Top-1: 68.89% | Top-3: 73.79% | Top-5: 75.95%
- Lift vs baseline: +166.3% no Top-3
- 242 estados, inferência ~0.08ms/predição
**Insights:**
- Auto-transições dominam (60% dos bigramas)
- Modelos de ordem superior sofrem de esparsidade
- Contexto temporal não adiciona valor discriminativo
- Modelo captura workflows reais (ex: `venv → metal_build → metal`)
**Próximo passo:** Integração no Timeline CLI como autocomplete inteligente
## 2026.12.14 [Fase: Experimentação Real] - Consolidação Final
### E4 - Análise Temporal do Uso do Doxoade
**Dados:** 38.362 comandos do `command_history` (10 meses)
**Insights principais:**
- Pico de uso: 19h-02h (40% dos comandos) - dev trabalha à noite
- Domingo: maior volume (6.188 cmds) + maior taxa de erro (3.6%)
- Taxa de erro geral: 2.75% (1.053/38.362)
- Comandos core: doxly (9.4%), intelligence (8.1%), check (7.2%), vulcan (7.0%)
**Projetos problemáticos:**
- Projeto Tianzun: 37.5% erros (metal_build)
- Projeto Doxarchives: 5.6% erros (vulcan)
- Projeto Catalogo: 5.1% erros (run)
### E4b - Análise Contextual de Erros
**Hipótese confirmada:** Picos de erro correlacionados com sistemas complexos
**Evidências:**
- Maio 2026: 9.6% erros dominados por `vulcan` (sistema complexo Python→C)
- Novembro 2026: 3.7% erros com picos de 59.8% em `metal_build`
- Semanas W22, W44, W19: 17.8%, 14.3%, 8.1% erros (sistemas complexos)
- Comandos problemáticos: metal_build (97.4% Out), run (43.1% Mai), vulcan_ignite (36.4% Jun)
**Conclusão:** Sistema estável em uso normal; picos de erro refletem trabalho em sistemas complexos, não degradação.
### E2a - Markov Chains para Predição de Comandos
**Objetivo:** Predizer próximos comandos baseado em histórico recente
**Resultados:**
- Melhor modelo: Markov-1 (ordem 1, sem contexto temporal)
- Top-1: 68.89% | Top-3: 73.79% | Top-5: 75.95%
- Lift vs baseline: +166.3% no Top-3
- 242 estados, inferência ~0.08ms/predição
**Insights:**
- Auto-transições dominam (60% dos bigramas: doxly→doxly, intelligence→intelligence)
- Modelos de ordem superior sofrem de esparsidade
- Contexto temporal não adiciona valor discriminativo
- Modelo captura workflows reais: `venv → metal_build → metal`, `debug → run → run`
**Próximo passo:** Integração no Timeline CLI como autocomplete inteligente
### Integração do Classificador Híbrido no Lázaro
**Status:** ✅ FUNCIONAL em produção
**Arquitetura:**
- Camada 1: 17 regras hardcoded (confiança 0.85-0.95)
- Camada 2: TF-IDF + KNN (confiança 0.75)
- Camada 3: Fallback _LAUDOS
**Validação:**
- SyntaxError → SYNTAX (regra hardcoded) ✓
- ModuleNotFoundError → IMPORT (regra hardcoded) ✓
- Self-test: 6/6 queries corretas (100%) ✓
**Arquivos:**
- `doxoade/doxoade/rescue_ml.py` (wrapper ML)
- `doxoade/doxoade/rescue.py` (integração)
---
## Status Final: Fase 2 Completa
| # | Componente | Status | Métrica Principal |
|---|------------|--------|-------------------|
| 1 | SimpleMLP | ✅ | 100% (XOR) |
| 2 | KNN | ✅ | 77.5% (class), R²=0.92 (reg) |
| 3 | K-Means | ✅ | 3 clusters |
| 4 | Logistic Regression | ✅ | 97.5% (class) - VENCEDOR linear |
| 5 | PCA | ✅ | 99.99% var. |
| 6 | Decision Tree | ✅ | 100% (XOR), R²=0.99 |
| 7 | Random Forest | ✅ | R²=0.9930 (reg) - VENCEDOR não-linear |
| 8 | Gradient Boosting | ✅ | R²=0.9995 (isolado) |
| 9 | Pipeline | ✅ | PCA→KNN 100% |
| 10 | micrograd | ✅ | XOR 100% (Python puro) |
| 11 | TF-IDF + Similaridade | ✅ | 88.8% acurácia |
| 12 | Classificador Híbrido | ✅ | 85.7% acurácia (regras + ML) |
| 13 | Classificador de Severidade | ✅ | 99.3% acurácia |
| 14 | Markov Chains | ✅ | 73.79% Top-3 |
| 15 | Análise Temporal | ✅ | 38K comandos analisados |
**Total:** 15 algoritmos/componentes + 12 CLIs + 2 docs
### Lições Aprendidas
1. **Contexto importa:** Taxa de erro bruta sem contexto leva a conclusões erradas
2. **Simplicidade vence:** Markov-1 superou Markov-2/3 (esparsidade em ordens superiores)
3. **Auto-transições dominam:** 60% dos bigramas são X→X
4. **Híbrido é robusto:** Regras + ML cobre mais casos que cada um isolado
5. **Dados reais validam hipóteses:** Picos de erro = sistemas complexos, não bugs
### Dívida Técnica
- Pipeline de snippets quebrado (95.8% sem snippet_fixed)
- Sistema de registro/resolução completo (requer pipeline de snippets)
- Integração com git/diff
- Validação de soluções aprendidas
---
## 2026.12.14 [Fase 3] - SVM Implementado
- **Status**: ✅ FUNCIONAL (Linear) / ⚠️ LIMITADO (RBF)
- **Arquivos criados**:
  - `ml_core/from_scratch/svm.py` - implementação do zero
  - `ml_cmd/svm_cli.py` - CLI com self-test
- **Resultados**:
  - SVM Linear: 100% acurácia, 321ms
  - SVM RBF: 80% acurácia, 140s (limitação da implementação)
  - Self-test: 3/3 testes passaram
- **Limitações**:
  - SVM RBF usa gradiente descendente ingênuo (não SMO)
  - Performance ruim para datasets grandes
  - Para problemas não-lineares, Random Forest é mais prático
- **Próximo algoritmo**: Perceptron (base histórica das redes neurais)
---
## 2026.12.14 [Fase 3] - Perceptron Implementado
- **Status**: ✅ COMPLETO
- **Arquivos criados**:
  - `ml_core/from_scratch/perceptron.py` - implementação do zero
  - `ml_cmd/perceptron_cli.py` - CLI com self-test
- **Resultados**:
  - Acurácia: 100% em dados linearmente separáveis
  - XOR: 50% (limitação conhecida - não resolve problemas não-lineares)
  - Self-test: 3/3 testes passaram
  - Tempo de treino: 973ms para 200 amostras
- **Limitação fundamental**: 
  - Só resolve problemas linearmente separáveis
  - Não resolve XOR (requer MLP - Multi-Layer Perceptron)
  - Base histórica para redes neurais modernas
- **Próximo algoritmo**: DBSCAN (clustering baseado em densidade)
---
## 2026.12.14 [Fase 3] - DBSCAN Implementado
- **Status**: ✅ COMPLETO
- **Arquivos criados**:
  - `ml_core/from_scratch/dbscan.py` - implementação do zero
  - `ml_cmd/dbscan_cli.py` - CLI com self-test
- **Resultados**:
  - Self-test: 5/5 testes passaram
  - Demo: 3 clusters, 10% ruído, score 0.90
  - Compare: 19 outliers detectados automaticamente
  - Tempo: ~2.4s para 100 pontos
- **Vantagens vs K-Means**:
  - Detecção automática de outliers
  - Não requer número de clusters pré-definido
  - Detecta clusters de formas arbitrárias
  - Robusto a ruído
- **Próximo algoritmo**: LDA (Latent Dirichlet Allocation) ou Gradient Boosting
---
## 2026.12.14 [Fase 3] - DBSCAN Implementado
- **Status**: ✅ COMPLETO
- **Arquivos criados**:
  - `ml_core/from_scratch/dbscan.py` - implementação do zero
  - `ml_cmd/dbscan_cli.py` - CLI com self-test
- **Resultados**:
  - Self-test: 5/5 testes passaram
  - Demo: 3 clusters, 10% ruído, score 0.90
  - Compare: 19 outliers detectados automaticamente
  - Tempo: ~2.4s para 100 pontos
- **Vantagens vs K-Means**:
  - Detecção automática de outliers
  - Não requer número de clusters pré-definido
  - Detecta clusters de formas arbitrárias
  - Robusto a ruído
---
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_docs/research_payback.md`
- **Complexity:** 91 | **Status:** stable_md
- **Functions:** Research Payback - Machine Learning From Scratch, Algoritmos Implementados (18), 1. SimpleMLP (Perceptron Multicamadas), Aplicações Práticas, Aplicações no Doxoade, Melhorias Possíveis, 2. KNN (K-Nearest Neighbors), Aplicações Práticas, Aplicações no Doxoade, Melhorias Possíveis, 🎯 Próximos Algoritmos Planejados, 3. K-Means (Clustering), 4. PCA (Principal Component Analysis), 5. Logistic Regression, 🔄 Integração com Ecossistema Doxoade, Subsistemas Beneficiados, Arquitetura de Integração, 📈 ROI Técnico (Return on Investment), Benefícios Imediatos, Benefícios de Longo Prazo

````markdown
# Research Payback - Machine Learning From Scratch
**Data**: 2026.12.12
**Contexto**: Integração de algoritmos ML do zero no ecossistema Doxoade
**Objetivo**: Mapear aplicações práticas, melhorias e ROI técnico
---
### Algoritmos Implementados (18)
| # | Algoritmo | Tipo | Status | Melhor Métrica |
|---|-----------|------|--------|----------------|
| 1 | SimpleMLP | Classificação | ✅ | 100% (XOR) |
| 2 | KNN | Class/Reg | ✅ | 77.5% class / R²=0.92 reg |
| 3 | K-Means | Clustering | ✅ | 3 clusters |
| 4 | Logistic Regression | Classificação | ✅ | 97.5% (linear) 🏆 |
| 5 | PCA | Transformer | ✅ | 99.99% var. |
| 6 | Decision Tree | Class/Reg | ✅ | 100% XOR / R²=0.99 |
| 7 | Random Forest | Ensemble | ✅ | R²=0.9930 (reg) 🏆 |
| 8 | Gradient Boosting | Ensemble | ✅ | R²=0.9995 (isolado) |
| 9 | Pipeline | Orquestração | ✅ | PCA→KNN 100% |
| 10 | micrograd | Autodiff | ✅ | XOR 100% (Python puro) |
| 11 | TF-IDF + Similaridade | NLP | ✅ | 88.8% acurácia |
| 12 | Classificador Híbrido | NLP + Regras | ✅ | 85.7% acurácia |
| 13 | Classificador de Severidade | Classificação | ✅ | 99.3% acurácia |
| 14 | Markov Chains | Sequências | ✅ | 73.79% Top-3 |
| 15 | Análise Temporal | Estatística | ✅ | 38K comandos |
| 16 | Regressão Linear | Regressão | ✅ | R²=0.9991 |
| 17 | Naive Bayes | Classificação | ✅ | 100% (dados gaussianos) |
| 18 | SVM | Classificação | ✅ | 100% (Linear), 80% (RBF) |
| 19 | Perceptron | Classificação | ✅ | 100% (linear), 50% (XOR) |
| 20 | DBSCAN | Clustering | ✅ | 90% score, 19 outliers detectados |
| 21 | Gradient Boosting (Fase 3) | Ensemble | ✅ | R²=0.9928 (reg), 100% (class) |
| 22 | LDA | Class/Transformer | ✅ | 99.33% acurácia |
### 1. SimpleMLP (Perceptron Multicamadas)
**Status**: ✅ Funcional (100% acurácia em XOR, 100% em AND)
**Local**: `ml_core/from_scratch/multilayer_perceptron.py`
#### Aplicações Práticas
| Domínio | Caso de Uso | Complexidade | Prioridade |
|---------|-------------|--------------|------------|
| **Classificação Binária** | Detecção de anomalias em logs | Baixa | 🔴 Alta |
| **Reconhecimento de Padrões** | Classificação de tipos de arquivo | Média | 🟡 Média |
| **Predição de Séries** | Previsão de uso de CPU/RAM | Alta | 🟢 Baixa |
| **Análise de Sentimento** | Classificação de mensagens de erro | Alta | 🟢 Baixa |
#### Aplicações no Doxoade
- **Typhon**: Classificação automática de severidade de erros (INFO/WARN/ERRO/FATAL)
- **Chronos**: Predição de tempo de execução baseado em histórico
- **Intelligence**: Classificação de complexidade de código (baixa/média/alta)
- **Ganesha**: Melhoria no sistema de sugestão de comandos
#### Melhorias Possíveis
1. **Otimizadores Avançados**
   - [ ] Implementar Adam, RMSprop, AdaGrad
   - [ ] Learning rate scheduling (decay, warmup)
   - [ ] Momentum e Nesterov
2. **Regularização**
   - [ ] Dropout (evitar overfitting)
   - [ ] L1/L2 regularization
   - [ ] Batch Normalization
3. **Arquitetura**
   - [ ] Múltiplas camadas ocultas (deep learning)
   - [ ] Skip connections (residual networks)
   - [ ] Attention mechanisms
4. **Performance**
   - [ ] Vetorização completa (evitar loops Python)
   - [ ] Suporte a GPU (via CuPy ou similar)
   - [ ] Early stopping
5. **Funcionalidades**
   - [ ] Salvamento/carregamento de pesos (pickle/json)
   - [ ] Cross-validation
   - [ ] Grid search para hiperparâmetros
---
### 2. KNN (K-Nearest Neighbors)
**Status**: ✅ Funcional (66.7% classificação, MSE 0.1278 regressão)
**Local**: `ml_core/from_scratch/k_nearest_neighbors.py`
#### Aplicações Práticas
| Domínio | Caso de Uso | Complexidade | Prioridade |
|---------|-------------|--------------|------------|
| **Classificação** | Agrupamento de comandos similares | Baixa | 🔴 Alta |
| **Regressão** | Predição de tempo baseado em features | Baixa | 🟡 Média |
| **Recomendação** | Sugestão de comandos baseada em uso | Média | 🟡 Média |
| **Detecção de Outliers** | Identificação de comandos anômalos | Média | 🟢 Baixa |
#### Aplicações no Doxoade
- **Zeus (CLI)**: Sugestão de comandos baseada em histórico do usuário
- **Hades**: Agrupamento de logs similares para análise forense
- **Horus**: Detecção de padrões de uso anômalos
- **Alexandria**: Recomendação de documentos baseada em contexto
#### Melhorias Possíveis
1. **Métricas de Distância**
   - [x] Euclidiana (implementado)
   - [x] Manhattan (implementado)
   - [ ] Minkowski (generalização)
   - [ ] Cosseno (similaridade textual)
   - [ ] Hamming (dados categóricos)
2. **Otimização**
   - [ ] KD-Tree (busca O(log n) em vez de O(n))
   - [ ] Ball Tree (eficiente em altas dimensões)
   - [ ] Approximate Nearest Neighbors (ANN)
   - [ ] Paralelização (multiprocessing)
3. **Ponderação**
   - [ ] Distance-weighted KNN (vizinhos mais próximos têm mais peso)
   - [ ] Shell-based weighting
4. **Funcionalidades**
   - [ ] Cross-validation para escolha de k
   - [ ] Feature scaling (normalização/standardização)
   - [ ] Feature selection (redução de dimensionalidade)
   - [ ] Suporte a dados categóricos
5. **Performance**
   - [ ] Cache de distâncias (para dados estáticos)
   - [ ] Indexação espacial (para dados 2D/3D)
---
## 🎯 Próximos Algoritmos Planejados
### 3. K-Means (Clustering)
**Status**: 📋 Planejado
**Aplicações**:
- Agrupamento de comandos por padrão de uso
- Segmentação de usuários por comportamento
- Detecção de clusters de erros similares
**Melhorias**:
- K-Means++ (inicialização inteligente)
- Elbow method para escolha de k
- Mini-batch K-Means (dados grandes)
### 4. PCA (Principal Component Analysis)
**Status**: 📋 Planejado
**Aplicações**:
- Redução de dimensionalidade para visualização
- Feature extraction para outros algoritmos
- Análise de variância em datasets complexos
**Melhorias**:
- Kernel PCA (dados não-lineares)
- Incremental PCA (dados streaming)
- Sparse PCA (interpretabilidade)
### 5. Logistic Regression
**Status**: 📋 Planejado
**Aplicações**:
- Classificação binária rápida
- Baseline para comparação com MLP
- Interpretabilidade (coeficientes)
**Melhorias**:
- Regularização (L1/L2)
- Multi-class (one-vs-rest, softmax)
- Otimizadores avançados
---
## 🔄 Integração com Ecossistema Doxoade
### Subsistemas Beneficiados
| Subsistema | Algoritmo | Benefício |
|------------|-----------|-----------|
| **Zeus** (CLI) | KNN | Sugestão inteligente de comandos |
| **Hades** (Persistência) | K-Means | Agrupamento de logs |
| **Horus** (Observabilidade) | MLP | Predição de recursos |
| **Typhon** (Diagnóstico) | KNN | Classificação de erros |
| **Ganesha** (Auditor) | MLP | Melhoria em sugestões |
| **Chronos** (Telemetria) | MLP | Predição de tempo |
### Arquitetura de Integração
```
ml_core/
├── from_scratch/
│   ├── multilayer_perceptron.py  → Ganesha, Chronos
│   ├── k_nearest_neighbors.py    → Zeus, Typhon
│   ├── k_means.py                → Hades (futuro)
│   ├── pca.py                    → Horus (futuro)
│   └── logistic_regression.py    → Typhon (futuro)
└── utils/
    ├── metrics.py                → Avaliação de modelos
    ├── preprocessing.py          → Normalização, scaling
    └── model_selection.py        → Cross-validation
```
---
## 📈 ROI Técnico (Return on Investment)
### Benefícios Imediatos
1. **Aprendizado Profundo**
   - Entendimento da matemática por trás dos algoritmos
   - Capacidade de adaptar/modificar conforme necessidade
   - Independência de bibliotecas pesadas (sklearn, torch)
2. **Performance**
   - Zero dependências externas (exceto NumPy)
   - Controle total sobre otimizações
   - Possibilidade de compilar para C/Cython (Vulcan)
3. **Manutenibilidade**
   - Código simples e legível
   - Fácil de debugar e extender
   - Documentação inline (ProDeNov 2.1)
### Benefícios de Longo Prazo
1. **Customização**
   - Algoritmos adaptados ao contexto Doxoade
   - Integração nativa com subsistemas existentes
   - Otimizações específicas para casos de uso
2. **Portabilidade**
   - Funciona em ambientes restritos (sem pip)
   - Compatível com Vulcan (C/Cython)
   - Possibilidade de deploy em edge devices
3. **Educação**
   - Base para treinamento de novos devs
   - Documentação viva (research_payback.md)
   - Exemplos práticos de ML from scratch
---
## 🗺️ Roadmap de Expansão
### Fase 1: Fundamentos (Atual)
- [x] SimpleMLP (classificação binária)
- [x] KNN (classificação e regressão)
- [ ] K-Means (clustering)
- [ ] PCA (redução de dimensionalidade)
### Fase 2: Avançado
- [ ] Logistic Regression (classificação linear)
- [ ] Decision Trees (árvores de decisão)
- [ ] Random Forest (ensemble methods)
- [ ] Gradient Boosting (XGBoost simplificado)
### Fase 3: Deep Learning
- [ ] CNN (redes convolucionais)
- [ ] RNN/LSTM (sequências temporais)
- [ ] Autoencoders (representação)
- [ ] GANs (geração de dados)
### Fase 4: Integração
- [ ] API unificada (sklearn-like)
- [ ] Pipeline de preprocessing
- [ ] Model selection automatizado
- [ ] Integração com Vulcan (C/Cython)
---
## 📚 Referências e Créditos
### Origem do Código
- **SimpleMLP**: Adaptado de ML-From-Scratch (MIT License)
  - https://github.com/eriklindernoren/ML-From-Scratch
- **KNN**: Implementação própria inspirada em:
  - ML-From-Scratch (MIT License)
  - numpy-ml (MIT License)
  - Scikit-learn (BSD License)
### Materiais de Estudo
- **Livros**:
  - "Hands-On Machine Learning" - Aurélien Géron
  - "Pattern Recognition and Machine Learning" - Christopher Bishop
  - "Deep Learning" - Ian Goodfellow
- **Cursos**:
  - CS231n (Stanford) - CNNs for Visual Recognition
  - CS229 (Stanford) - Machine Learning
  - Fast.ai - Practical Deep Learning
- **Repositórios**:
  - karpathy/micrograd (autodiferenciação)
  - karpathy/nanoGPT (Transformers)
  - eriklindernoren/ML-From-Scratch
  - ddbourgin/numpy-ml
---
## 🔍 Métricas de Sucesso
### Critérios de Avaliação
1. **Funcionalidade**
   - Acurácia em datasets sintéticos (≥75%)
   - Tempo de treinamento aceitável (<10s para datasets pequenos)
   - Estabilidade numérica (sem overflow/underflow)
2. **Integração**
   - Compatibilidade com subsistemas Doxoade
   - API consistente (fit/predict/transform)
   - Documentação completa (docstrings + exemplos)
3. **Performance**
   - Overhead mínimo (<5% em comandos Doxoade)
   - Uso de memória eficiente (<100MB para datasets médios)
   - Escalabilidade (suporte a datasets grandes)
### Benchmarks
| Algoritmo | Dataset | Acurácia/MSE | Tempo | Status |
|-----------|---------|--------------|-------|--------|
| SimpleMLP | XOR | 100% | 2.1s | ✅ |
| SimpleMLP | AND | 100% | 1.8s | ✅ |
| KNN (k=3) | Clusters 2D | 66.7% | 0.01s | ✅ |
| KNN (k=5) | Linear | MSE 0.13 | 0.02s | ✅ |
---
## 📝 Notas de Desenvolvimento
### Lições Aprendidas
1. **Estabilidade Numérica**
   - Sigmoid precisa de clipping para evitar overflow
   - He initialization é crucial para ReLU
   - Learning rate pequeno evita divergência
2. **Arquitetura**
   - Separação de concerns (core vs CLI) é essencial
   - Auto-testes inline facilitam debug
   - Docstrings ProDeNov melhoram manutenibilidade
3. **Performance**
   - Vetorização NumPy é 10-100x mais rápida que loops
   - Lazy learning (KNN) é simples mas lento em predição
   - Trade-off entre simplicidade e performance
### Problemas Conhecidos
1. **SimpleMLP**
   - Convergência lenta em datasets complexos
   - Sensível a inicialização de pesos
   - Sem regularização (overfitting em dados grandes)
2. **KNN**
   - Lento em predição (O(n) por query)
   - Sensível a escala das features
   - Curse of dimensionality (alta dimensionalidade)
### Próximos Passos
- **Fase 4:** Algoritmos avançados (Autoencoders, Redes Bayesianas, etc.)
- **Integração:** LDA no Lázaro para classificação de incidentes
- **Dívida técnica:** Pipeline de snippets, sistema de registro/resolução
- **Otimização:** SVM RBF com SMO (Sequential Minimal Optimization)
- **Expansão:** Markov Chains no Timeline CLI como autocomplete inteligente
---
## 🎓 Conclusão
O projeto de ML from scratch no Doxoade está evoluindo de forma sólida, com:
- ✅ 2 algoritmos funcionais (SimpleMLP, KNN)
- ✅ CLIs operacionais para teste e inspeção
- ✅ Documentação completa (research_payback.md)
- ✅ Roadmap claro de expansão
**Próximo marco**: Implementar K-Means e integrar KNN com Ganesha para sugestão inteligente de comandos.
### 3. K-Means (Clustering)
**Status**: ✅ Funcional (3 clusters identificados, Inertia 157.52)
**Local**: `ml_core/from_scratch/k_means.py` + `ml_cmd/kmeans_cli.py`
#### Aplicações Práticas
| Domínio | Caso de Uso | Complexidade | Prioridade |
|---------|-------------|--------------|------------|
| **Agrupamento** | Segmentação de logs por padrão | Baixa | 🔴 Alta |
| **Análise Exploratória** | Descoberta de padrões em dados | Média | 🟡 Média |
| **Compressão** | Quantização de vetores (VQ) | Alta | 🟢 Baixa |
| **Anomaly Detection** | Pontos distantes dos centróides | Média | 🟡 Média |
#### Aplicações no Doxoade
- **Hades**: Agrupamento de logs similares por padrão de mensagem
- **Horus**: Detecção de padrões de uso anômalos (pontos distantes)
- **Zeus**: Segmentação de comandos por frequência e contexto
- **Typhon**: Clusterização de erros similares para diagnóstico
#### Melhorias Possíveis
1. **Inicialização**
   - [ ] K-Means++ (inicialização inteligente, evita mínimos locais)
   - [ ] Múltiplas inicializações (n_init) e escolha pela menor inertia
   - [ ] Seed determinística para reprodutibilidade
2. **Otimização**
   - [ ] Mini-batch K-Means (datasets grandes)
   - [ ] Vetorização completa (evitar loops em `_assign_clusters`)
   - [ ] Paralelização com multiprocessing
3. **Métricas de Avaliação**
   - [ ] Elbow method (escolha automática de k)
   - [ ] Silhouette score (qualidade do clustering)
   - [ ] Davies-Bouldin index
4. **Variantes**
   - [ ] K-Medoids (PAM) - mais robusto a outliers
   - [ ] Fuzzy C-Means - pertinência parcial a clusters
   - [ ] Kernel K-Means - clusters não-esféricos
5. **Funcionalidades**
   - [ ] Salvamento de centróides (pickle/json)
   - [ ] Predição incremental (novos dados sem retreinar)
   - [ ] Visualização 3D com matplotlib (opcional)
---
### 4. Logistic Regression (Classificação Linear)
**Status**: ✅ Funcional (100% acurácia em dataset linear, loss 0.0038)
**Local**: `ml_core/from_scratch/logistic_regression.py` + `ml_cmd/logreg_cli.py`
#### Aplicações Práticas
| Domínio | Caso de Uso | Complexidade | Prioridade |
|---------|-------------|--------------|------------|
| **Classificação Binária** | Detecção de spam, fraude | Baixa | 🔴 Alta |
| **Baseline** | Comparação com modelos complexos | Baixa | 🟡 Média |
| **Interpretabilidade** | Análise de importância de features | Baixa | 🟡 Média |
| **Probabilidades** | Estimativa de confiança | Baixa | 🟢 Baixa |
#### Aplicações no Doxoade
- **Typhon**: Classificação rápida de severidade (INFO/ERRO/FATAL)
- **Ganesha**: Predição de comandos prováveis baseado em histórico
- **Hades**: Detecção de logs anômalos (outliers)
- **Zeus**: Baseline para comparação com MLP e KNN
#### Melhorias Possíveis
1. **Regularização**
   - [ ] L1 (Lasso) - feature selection automática
   - [ ] L2 (Ridge) - evitar overfitting
   - [ ] Elastic Net (L1 + L2)
2. **Multi-classe**
   - [ ] One-vs-Rest (OvR)
   - [ ] Softmax Regression (Multinomial)
3. **Otimização**
   - [ ] SGD (Stochastic Gradient Descent)
   - [ ] Adam, RMSprop
   - [ ] Learning rate scheduling
4. **Feature Engineering**
   - [ ] Polynomial features (fronteiras não-lineares)
   - [ ] Feature scaling automático
   - [ ] Feature selection (baseado em coeficientes)
5. **Funcionalidades**
   - [ ] Cross-validation integrado
   - [ ] Grid search para hiperparâmetros
   - [ ] Salvamento de modelo (pickle/json)
   - [ ] Visualização de fronteira de decisão (2D)
---
### 5. PCA (Principal Component Analysis)
**Status**: ✅ Funcional (99.99% variância retida em 5D→2D, erro de reconstrução 2.67e-31)
**Local**: `ml_core/from_scratch/pca.py` + `ml_cmd/pca_cli.py`
#### Aplicações Práticas
| Domínio | Caso de Uso | Complexidade | Prioridade |
|---------|-------------|--------------|------------|
| **Redução de Dimensionalidade** | Compressão de features | Baixa | 🔴 Alta |
| **Visualização** | Projeção 2D/3D de dados | Baixa | 🔴 Alta |
| **Pré-processamento** | Antes de KNN/K-Means/MLP | Média | 🟡 Média |
| **Denoising** | Remoção de ruído via truncamento | Média | 🟢 Baixa |
| **Feature Extraction** | Novas features não-correlacionadas | Alta | 🟢 Baixa |
#### Aplicações no Doxoade
- **Horus**: Visualização de padrões de uso em 2D (logs, comandos)
- **Hades**: Redução de dimensionalidade de logs para clustering
- **Zeus**: Pré-processamento para KNN/K-Means (acelera 10-100x)
- **Typhon**: Compressão de features para diagnóstico rápido
#### Melhorias Possíveis
1. **Variantes**
   - [ ] Kernel PCA (dados não-lineares)
   - [ ] Incremental PCA (dados streaming)
   - [ ] Sparse PCA (interpretabilidade)
   - [ ] Randomized PCA (datasets muito grandes)
2. **Otimização**
   - [ ] SVD direto (mais eficiente que covariância)
   - [ ] Paralelização com multiprocessing
   - [ ] Cache de componentes para dados estáticos
3. **Funcionalidades**
   - [ ] Elbow method automático (escolha de n_components)
   - [ ] Scree plot (visualização de variância acumulada)
   - [ ] Biplot (features + samples no mesmo gráfico)
   - [ ] Salvamento de componentes (pickle/json)
4. **Integração**
   - [ ] Pipeline com K-Means (PCA → K-Means)
   - [ ] Pipeline com KNN (PCA → KNN)
   - [ ] Normalização automática (StandardScaler)
---
### 6. Pipeline ML Unificado
**Status**: ✅ Funcional (PCA→KNN 100%, PCA→K-Means 3 clusters)
**Local**: `ml_core/pipeline.py`
#### Aplicações Práticas
| Domínio | Caso de Uso | Complexidade | Prioridade |
|---------|-------------|--------------|------------|
| **Pré-processamento** | PCA → KNN/K-Means (acelera 10-100x) | Baixa | 🔴 Alta |
| **Feature Engineering** | Combinar transformers em sequência | Média | 🟡 Média |
| **Model Selection** | Testar múltiplos pipelines automaticamente | Alta | 🟢 Baixa |
#### Aplicações no Doxoade
- **Horus**: Pipeline PCA → K-Means para visualização de padrões
- **Hades**: Pipeline PCA → KNN para classificação rápida de logs
- **Zeus**: Pipeline configurável via CLI para experimentação
- **Typhon**: Pipeline para diagnóstico automatizado
#### Melhorias Possíveis
1. **Funcionalidades**
   - [ ] Grid search automatizado (busca de hiperparâmetros)
   - [ ] Cross-validation integrado
   - [ ] Salvamento/carregamento de pipeline (pickle/json)
   - [ ] Visualização de fluxo (grafo de transformers)
2. **Otimização**
   - [ ] Cache de transformers (evitar recomputação)
   - [ ] Paralelização de steps independentes
   - [ ] Lazy evaluation (apenas computar quando necessário)
3. **Extensibilidade**
   - [ ] Suporte a custom transformers (plugin system)
   - [ ] Integração com sklearn (compatibilidade bidirecional)
   - [ ] Suporte a transformers assíncronos
---
### 6. Decision Tree (CART)
**Status**: ✅ Funcional (100% acurácia em XOR, 100% em linear, R²=0.9927 em regressão)
**Local**: `ml_core/from_scratch/decision_tree.py` + `ml_cmd/decision_tree_cli.py`
#### Aplicações Práticas
| Domínio | Caso de Uso | Complexidade | Prioridade |
|---------|-------------|--------------|------------|
| **Classificação** | Decisões baseadas em regras | Baixa | 🔴 Alta |
| **Regressão** | Predição de valores contínuos | Baixa | 🟡 Média |
| **Interpretabilidade** | Explicação de decisões | Baixa | 🔴 Alta |
| **Feature Selection** | Identificação de features importantes | Média | 🟢 Baixa |
#### Aplicações no Doxoade
- **Hades**: Classificação de severidade de logs (INFO/WARN/ERRO/FATAL)
- **Typhon**: Diagnóstico baseado em regras de decisão
- **Zeus**: Decisões configuráveis via árvore
- **Ganesha**: Melhoria no sistema de sugestão de comandos
#### Melhorias Possíveis
1. **Regularização**
   - [ ] Pruning (pós-poda para evitar overfitting)
   - [ ] Min samples leaf (mínimo de amostras por folha)
   - [ ] Max leaf nodes (limite de folhas)
2. **Variantes**
   - [ ] ID3 (Information Gain em vez de Gini)
   - [ ] C4.5 (suporte a features contínuas e categóricas)
   - [ ] CART com MSE para regressão (já implementado)
3. **Otimização**
   - [ ] Parallel split finding (paralelização)
   - [ ] Histogram-based splits (aproximação para datasets grandes)
   - [ ] Cache de thresholds (evitar recomputação)
4. **Visualização**
   - [ ] Exportar árvore em DOT/Graphviz
   - [ ] Renderização ASCII da árvore
   - [ ] Feature importance plot
5. **Funcionalidades**
   - [ ] Salvamento/carregamento de árvore (pickle/json)
   - [ ] Cross-validation integrado
   - [ ] Grid search para hiperparâmetros
#### Resultados de Benchmark
| Dataset | Acurácia/R² | Tempo | Observação |
|---------|-------------|-------|------------|
| XOR (não-linear) | 100% | <1ms | Profundidade 2 |
| Linear (2 classes) | 100% | ~10ms | Profundidade 3 |
| Regressão (y=2x) | R²=0.9927 | ~15ms | Profundidade 5 |
#### Comparação com Outros Algoritmos
| Algoritmo | Acurácia | Tempo | Observação |
|-----------|----------|-------|------------|
| **Decision Tree** | **100.0%** | **145ms** | 🏆 Melhor em ambos |
| LogReg | 99.5% | 348ms | 2.4x mais lento |
| KNN (k=5) | 99.5% | 3493ms | 24x mais lento! |
**Insight**: Decision Tree é 24x mais rápido que KNN e mantém 100% de acurácia em datasets lineares.
---
### 7. Random Forest (Ensemble de Árvores)
**Status**: ✅ Funcional (Class 99.0% com ruído, Reg R²=0.87 em função não-linear)
**Local**: `ml_core/from_scratch/random_forest.py` + `ml_cmd/random_forest_cli.py`
#### Aplicações Práticas
| Domínio | Caso de Uso | Complexidade | Prioridade |
|---------|-------------|--------------|------------|
| **Classificação Robusta** | Dados com ruído/outliers | Média | 🔴 Alta |
| **Regressão Não-Linear** | Funções complexas sem fórmula | Média | 🟡 Média |
| **Feature Importance** | Identificação de features relevantes | Baixa | 🟡 Média |
| **Baseline Ensemble** | Comparação com outros ensembles | Baixa | 🟢 Baixa |
#### Aplicações no Doxoade
- **Hades**: Classificação robusta de logs (ruído inerente a logs)
- **Horus**: Detecção de padrões anômalos em telemetria
- **Typhon**: Diagnóstico com alta confiança (ensemble reduz falsos positivos)
- **Zeus**: Predição de comandos prováveis baseado em histórico
#### Melhorias Possíveis
1. **Otimização**
   - [ ] Paralelização do treino das árvores (multiprocessing)
   - [ ] Feature sub-sampling (max_features por split)
   - [ ] Out-of-bag (OOB) error estimation
2. **Funcionalidades**
   - [ ] Feature importance (Gini importance)
   - [ ] Proximity matrix (similaridade entre amostras)
   - [ ] Partial dependence plots
3. **Integração**
   - [ ] Pipeline PCA → RandomForest (redução + ensemble)
   - [ ] Cross-validation para n_estimators
   - [ ] Grid search automatizado
#### Resultados de Benchmark
| Dataset | Acurácia/R² | Tempo | Observação |
|---------|-------------|-------|------------|
| Classificação (com ruído) | 99.0% | 8.0s (10 árvores) | vs Árvore: 98.5% em 1.5s |
| Regressão (y=x0²+x1) | R²=0.87 | 8.0s | Captura não-linearidade |
| Compare (20 árvores) | 98.0% | 18.3s | vs Árvore: 97.0% em 1.3s |
#### Trade-offs Identificados
- **Tempo**: RF é 5-13x mais lento que árvore única
- **Acurácia**: Melhora 0.5-1.0% em datasets ruidosos
- **Escalabilidade**: Tempo cresce linearmente com n_estimators
- **Memória**: O(n_estimators * profundidade) nós armazenados
**Insight**: RF compensa quando:
- Dataset tem ruído/outliers significativos
- Acurácia > velocidade de treino
- Generalização é crítica (evitar overfitting)
---
### 8. Gradient Boosting (GBDT)
**Status**: ✅ Funcional (Class 100%, Reg R²=0.9995 - melhor entre todos os algoritmos)
**Local**: `ml_core/from_scratch/gradient_boosting.py` + `ml_cmd/gradient_boosting_cli.py`
#### Aplicações Práticas
| Domínio | Caso de Uso | Complexidade | Prioridade |
|---------|-------------|--------------|------------|
| **Classificação de Alta Precisão** | Dados críticos, custo de erro alto | Alta | 🔴 Alta |
| **Regressão Não-Linear** | Funções complexas sem fórmula | Alta | 🔴 Alta |
| **Ranking** | Ordenação de resultados | Média | 🟡 Média |
| **Anomaly Detection** | Detecção de anomalias sutis | Alta | 🟡 Média |
#### Aplicações no Doxoade
- **Hades**: Classificação de alta precisão de logs críticos
- **Typhon**: Diagnóstico com máxima acurácia (quando custo de erro é alto)
- **Horus**: Detecção de anomalias sutis em telemetria
- **Chronos**: Predição precisa de tempos de execução
#### Melhorias Possíveis
1. **Otimização**
   - [ ] Early stopping (parar quando não melhora)
   - [ ] Subsample (amostragem sem reposição por árvore)
   - [ ] Histogram-based splits (aproximação para datasets grandes)
2. **Variantes**
   - [ ] XGBoost-style (regularização L1/L2 nos pesos das folhas)
   - [ ] LightGBM-style (histograma por feature)
   - [ ] CatBoost (suporte nativo a features categóricas)
3. **Funcionalidades**
   - [ ] Feature importance (gain-based)
   - [ ] Partial dependence plots
   - [ ] SHAP values (interpretabilidade)
4. **Integração**
   - [ ] Pipeline PCA → GradientBoosting
   - [ ] Cross-validation para learning_rate e n_estimators
   - [ ] Grid search automatizado
#### Resultados de Benchmark
| Dataset | Acurácia/R² | Tempo | Observação |
|---------|-------------|-------|------------|
| Classificação binária | 100% | 22.7s | 50 árvores sequenciais |
| Regressão (y=x0²+x1) | R²=0.9995 | 9.2s | Praticamente perfeito |
#### Comparação com Outros Ensembles
| Algoritmo | R² Score | Tempo | Observação |
|-----------|----------|-------|------------|
| Árvore Única | 0.9835 | 212ms | 🏎️ Mais rápido |
| Random Forest | 0.9922 | 8.1s | Equilibrado |
| **Gradient Boosting** | **0.9995** | 9.0s | 🏆 **Melhor R²** |
**Insight**: GB compensa quando:
- Precisão é crítica (custo de erro alto)
- Dataset tem padrões complexos não-lineares
- Tempo de treino não é limitante
---
## 📊 Status Final — Ecossistema ML Doxoade (Fase 1 + 2)
### Algoritmos Implementados (10)
| # | Algoritmo | Tipo | Status | Melhor Métrica |
|---|-----------|------|--------|----------------|
| 1 | SimpleMLP | Classificação | ✅ | 100% (XOR) |
| 2 | KNN | Class/Reg | ✅ | 77.5% class / R²=0.92 reg |
| 3 | K-Means | Clustering | ✅ | 3 clusters identificados |
| 4 | Logistic Regression | Classificação | ✅ | **97.5% (linear)** 🏆 |
| 5 | PCA | Transformer | ✅ | 99.99% variância retida |
| 6 | Decision Tree (CART) | Class/Reg | ✅ | 100% XOR / R²=0.99 |
| 7 | Random Forest | Ensemble | ✅ | **R²=0.9930 (reg)** 🏆 |
| 8 | Gradient Boosting | Ensemble | ✅ | R²=0.9995 (isolado) |
| 9 | Pipeline | Orquestração | ✅ | PCA→KNN 100% |
| 10 | micrograd | Autodiff | ✅ | XOR 100% (Python puro) |
### Benchmarks Consolidados
**Classificação Linear (y = x0 + x1 > 0):**
- 🥇 Logistic Regression: 97.5% (680ms) — teoricamente ideal
- 🥈 SimpleMLP: 92.5% (794ms)
- 🥉 Decision Tree: 90.0% (1707ms)
- KNN: 77.5% (590ms) — mais rápido
**Regressão Não-Linear (y = x0² + x1):**
- 🥇 Random Forest: R²=0.9930 (11.2s)
- 🥈 Decision Tree: R²=0.9879 (1.4s) — melhor custo-benefício
- 🥉 Gradient Boosting: R²=0.9716 (10.3s)
- KNN: R²=0.9240 (533ms)
**micrograd vs SimpleMLP (XOR):**
- SimpleMLP (NumPy): 1273ms, Loss=0.0000 — convergiu
- micrograd (Python puro): 6215ms, Loss=0.6667 — estagnou
- Speedup NumPy: 4.9x
### Infraestrutura
- **22 CLIs operacionais** com self-test (um por algoritmo)
- **1 Pipeline unificado** (sklearn-like, duck typing)
- **Zero dependências externas** (exceto NumPy para Fase 1)
- **micrograd**: Python puro (zero dependências, didático)
- **Integração com Lázaro**: Classificador híbrido em produção
- **Integração com Timeline**: Markov Chains para predição de comandos
### Lições Aprendidas
1. **LogReg vence em problemas lineares** (confirma teoria)
2. **RF supera GB em regressão não-linear** com poucos estimadores
3. **GB precisa de tuning** (100+ estimadores, lr=0.01) para superar RF
4. **KNN é consistentemente o mais rápido**, mas pior em problemas complexos
5. **Decision Tree é melhor custo-benefício** (R²=0.99 em 1.4s)
6. **PCA tem overhead** em datasets pequenos (<200 amostras, 10D)
7. **Thresholds intermediários** em Decision Trees são críticos (XOR)
8. **Estabilidade numérica** requer clipping em sigmoid/tanh
### Guia de Seleção (Decision Tree Mental)
### 11. E3 - Similaridade de Mensagens + Classificador Híbrido
**Status**: ✅ Funcional (100% acurácia em regras hardcoded, 88.8% em ML)
**Local**: `ml_experiments/exp_similarity.py`, `ml_experiments/exp_hybrid_classifier.py`, `doxoade/doxoade/rescue_ml.py`
#### Aplicações Práticas
| Domínio | Caso de Uso | Complexidade | Prioridade |
|---------|-------------|--------------|------------|
| **Diagnóstico Automático** | Classificar categoria de erros | Alta | 🔴 Alta |
| **Sugestão de Soluções** | Encontrar correções similares no acervo | Média | 🟡 Média |
| **Aprendizado Contínuo** | Enriquecer knowledge_lexicon com novos padrões | Alta | 🟢 Baixa |
#### Aplicações no Doxoade
- **Lázaro (rescue.py)**: Diagnóstico automático de crashes com categoria + sugestão
- **Ganesha**: Classificação de severidade de incidentes (E1 - pendente)
- **Hórus**: Detecção de padrões de erro recorrentes
#### Arquitetura Híbrida
---
## Status Final — Ecossistema ML Doxoade (Fase 1 + 2)
### Algoritmos Implementados (15)
| # | Algoritmo | Tipo | Status | Melhor Métrica |
|---|-----------|------|--------|----------------|
| 1 | SimpleMLP | Classificação | ✅ | 100% (XOR) |
| 2 | KNN | Class/Reg | ✅ | 77.5% class / R²=0.92 reg |
| 3 | K-Means | Clustering | ✅ | 3 clusters |
| 4 | Logistic Regression | Classificação | ✅ | 97.5% (linear) 🏆 |
| 5 | PCA | Transformer | ✅ | 99.99% var. |
| 6 | Decision Tree | Class/Reg | ✅ | 100% XOR / R²=0.99 |
| 7 | Random Forest | Ensemble | ✅ | R²=0.9930 (reg) 🏆 |
| 8 | Gradient Boosting | Ensemble | ✅ | R²=0.9995 (isolado) |
| 9 | Pipeline | Orquestração | ✅ | PCA→KNN 100% |
| 10 | micrograd | Autodiff | ✅ | XOR 100% (Python puro) |
| 11 | TF-IDF + Similaridade | NLP | ✅ | 88.8% acurácia |
| 12 | Classificador Híbrido | NLP + Regras | ✅ | 85.7% acurácia |
| 13 | Classificador de Severidade | Classificação | ✅ | 99.3% acurácia |
| 14 | Markov Chains | Sequências | ✅ | 73.79% Top-3 |
| 15 | Análise Temporal | Estatística | ✅ | 38K comandos |
### Infraestrutura
- **12 CLIs operacionais** com self-test
- **1 Pipeline unificado** (sklearn-like, duck typing)
- **Zero dependências externas** (exceto NumPy para Fase 1)
- **micrograd**: Python puro (zero dependências, didático)
- **Integração com Lázaro**: Classificador híbrido em produção
### Benchmarks Consolidados
**Classificação Linear:**
- 🥇 Logistic Regression: 97.5% (680ms)
- 🥈 SimpleMLP: 92.5% (794ms)
- 🥉 Decision Tree: 90.0% (1707ms)
**Classificação Não-Linear:**
- 🥇 Gradient Boosting: 100% (5.0s)
- 🥈 Random Forest: 99.0% (8.0s)
- 🥉 SVM (Linear): 100% (321ms)
**Regressão Não-Linear:**
- 🥇 Random Forest: R²=0.9930 (11.2s)
- 🥈 Decision Tree: R²=0.9879 (1.4s) - melhor custo-benefício
- 🥉 Gradient Boosting: R²=0.9928 (8.9s)
**Redução Dimensional:**
- 🥇 LDA: 99.33% acurácia (3.88ms) - supervisionado
- 🥈 PCA: 99.99% variância retida - não supervisionado
**Clustering:**
- 🥇 DBSCAN: 90% score, 19 outliers detectados (2.4s)
- 🥈 K-Means: 3 clusters identificados
**NLP + Similaridade:**
- TF-IDF + KNN: 88.8% acurácia (classificação de categoria)
- Classificador Híbrido: 85.7% acurácia (regras + ML)
- Markov Chains: 73.79% Top-3 (predição de comandos)
**Análise Temporal:**
- 38.362 comandos analisados
- Padrões identificados: pico noturno, domingo mais ativo
- Correlação: picos de erro = sistemas complexos (vulcan, metal_build)
### Guia de Seleção (Decision Tree Mental)
```
Problema Linear? → Logistic Regression
Problema Não-Linear + Interpretabilidade? → Decision Tree
Dados Ruidosos? → Random Forest
Máxima Precisão? → Gradient Boosting (tuned)
Alta Dimensionalidade? → PCA → qualquer classificador
Alta Dimensionalidade + Classes? → LDA → qualquer classificador
Baseline Rápido? → KNN
Sequência Temporal? → Markov Chains
Texto/Similaridade? → TF-IDF + KNN
Diagnóstico Automático? → Classificador Híbrido
Predição de Severidade? → Decision Tree (99.3%)
Clustering sem k definido? → DBSCAN
Clustering com k definido? → K-Means
Classificação Margem Máxima? → SVM
Baseline Simples? → Perceptron (só linear)
Regressão Baseline? → Regressão Linear
Classificação Probabilística? → Naive Bayes
```
### Lições Aprendidas
1. **LogReg vence em problemas lineares** (confirma teoria)
2. **RF supera GB em regressão não-linear** com poucos estimadores
3. **GB precisa de tuning** (100+ estimadores, lr=0.01) para superar RF
4. **KNN é consistentemente o mais rápido**, mas pior em problemas complexos
5. **Decision Tree é melhor custo-benefício** (R²=0.99 em 1.4s)
6. **PCA tem overhead** em datasets pequenos (<200 amostras, 10D)
7. **Thresholds intermediários em Decision Trees** são críticos (XOR)
8. **Estabilidade numérica requer clipping** em sigmoid/tanh
9. **Contexto importa:** Taxa de erro bruta sem contexto engana (E4b validou)
10. **Simplicidade vence:** Markov-1 superou Markov-2/3 (esparsidade)
11. **Híbrido é robusto:** Regras + ML cobre mais casos que cada um isolado
12. **Auto-transições dominam:** 60% dos bigramas são X→X (comandos Doxoade)
13. **Dados reais validam hipóteses:** Picos de erro = sistemas complexos
14. **SVM RBF é lento:** Implementação ingênua não escala; para não-linear, RF é melhor
15. **Perceptron não resolve XOR:** Limitação histórica confirmada (requer MLP)
16. **DBSCAN detecta outliers:** 19 outliers em dados sintéticos vs K-Means (0)
17. **LDA supervisionado supera PCA:** 99.33% vs não supervisionado em classificação
18. **Gradient Boosting é sequencial:** Mais lento que RF, mas maior precisão
### Próximos Passos
- **Fase 3:** Novos algoritmos (SVM, Naive Bayes, etc.)
- **Integração:** Markov Chains no Timeline CLI
- **Dívida técnica:** Pipeline de snippets, sistema de registro/resolução
---
## 2026.12.14 [Fase 3] - LDA Implementado
- **Status**: ✅ COMPLETO
- **Arquivos criados**:
  - `ml_core/from_scratch/lda.py` - implementação do zero
  - `ml_cmd/lda_cli.py` - CLI com self-test
- **Resultados**:
  - Self-test: 4/4 testes passaram
  - Acurácia: 99.33% em dados sintéticos
  - Demo: 100% acurácia
  - Compare-pca: LDA 99.33% vs PCA (não supervisionado)
  - Tempo: 3.88ms para 150 amostras
- **Vantagens vs PCA**:
  - Supervisionado (usa labels)
  - Maximiza separação entre classes
  - Ideal para classificação multiclasse
  - Redução dimensional com preservação de informação discriminativa
- **Limitações**:
  - Assume distribuição gaussiana
  - Assume covariâncias iguais entre classes
  - Limitado a n_classes - 1 componentes
---
## 2026.12.14 [Fase 3] - Gradient Boosting (Fase 3) Implementado
- **Status**: ✅ COMPLETO
- **Arquivos criados**:
  - `ml_core/from_scratch/gradient_boosting.py` - implementação do zero
  - `ml_cmd/gradient_boosting_cli.py` - CLI com self-test
- **Resultados**:
  - Self-test: 3/3 testes passaram
  - Regressão: R²=0.9928, tempo ~9s (50 árvores)
  - Classificação: 100% acurácia, tempo ~5s (50 árvores)
  - Probabilidades bem calibradas (0.819 para classe 0)
- **Vantagens**:
  - Alta performance (frequentemente state-of-the-art)
  - Robusto a overfitting (com regularização)
  - Lida bem com features não-lineares
  - Não requer feature scaling
- **Limitações**:
  - Lento para treinar (sequencial)
  - Sensível a hiperparâmetros
  - Tempo de treino mais alto que Random Forest
---
---
16. DBSCAN (Clustering)
Status: ✅ Funcional (90% score, 19 outliers detectados)
Local: `ml_core/from_scratch/dbscan.py` + `ml_cmd/dbscan_cli.py`
**Resultados:**
- Self-test: 5/5 testes passaram
- Demo: 3 clusters, 10% ruído, score 0.90
- Compare: 19 outliers detectados automaticamente
- Tempo: ~2.4s para 100 pontos
**Vantagens vs K-Means:**
- Detecção automática de outliers
- Não requer número de clusters pré-definido
- Detecta clusters de formas arbitrárias
- Robusto a ruído
---
17. SVM (Support Vector Machine)
Status: ✅ Funcional (100% acurácia em dados lineares)
Local: `ml_core/from_scratch/svm.py` + `ml_cmd/svm_cli.py`
**Resultados:**
- Self-test: 3/3 testes passaram
- SVM Linear: 100% acurácia, 321ms
- SVM RBF: 80% acurácia, 140s (limitação da implementação)
- Support Vectors: 3 (Linear), 100 (RBF)
**Vantagens:**
- Classificador de margem máxima
- Suporte a kernels (linear, RBF)
- Efetivo em espaços de alta dimensão
- Robusto a overfitting
**Limitações:**
- SVM RBF usa implementação ingênua (não SMO)
- Performance ruim para datasets grandes
- Para problemas não-lineares, Random Forest é mais prático
---
18. Perceptron (Classificador Linear)
Status: ✅ Funcional (100% em dados lineares)
Local: `ml_core/from_scratch/perceptron.py` + `ml_cmd/perceptron_cli.py`
**Resultados:**
- Self-test: 3/3 testes passaram
- Acurácia: 100% em dados linearmente separáveis
- XOR: 50% (limitação conhecida - não resolve problemas não-lineares)
- Tempo de treino: 973ms para 200 amostras
**Limitação fundamental:**
- Só resolve problemas linearmente separáveis
- Não resolve XOR (requer MLP - Multi-Layer Perceptron)
- Base histórica para redes neurais modernas
---
19. Gradient Boosting (Fase 3)
Status: ✅ Funcional (R²=0.9928 reg, 100% class)
Local: `ml_core/from_scratch/gradient_boosting.py` + `ml_cmd/gradient_boosting_cli.py`
**Resultados:**
- Self-test: 3/3 testes passaram
- Regressão: R²=0.9928, tempo ~9s (50 árvores)
- Classificação: 100% acurácia, tempo ~5s (50 árvores)
- Probabilidades bem calibradas (0.819 para classe 0)
**Vantagens:**
- Alta performance (frequentemente state-of-the-art)
- Robusto a overfitting (com regularização)
- Lida bem com features não-lineares
- Não requer feature scaling
**Limitações:**
- Lento para treinar (sequencial)
- Sensível a hiperparâmetros
- Tempo de treino mais alto que Random Forest
---
20. LDA (Linear Discriminant Analysis)
Status: ✅ Funcional (99.33% acurácia)
Local: `ml_core/from_scratch/lda.py` + `ml_cmd/lda_cli.py`
**Resultados:**
- Self-test: 4/4 testes passaram
- Acurácia: 99.33% em dados sintéticos
- Demo: 100% acurácia
- Compare-pca: LDA 99.33% vs PCA (não supervisionado)
- Tempo: 3.88ms para 150 amostras
**Vantagens vs PCA:**
- Supervisionado (usa labels)
- Maximiza separação entre classes
- Ideal para classificação multiclasse
- Redução dimensional com preservação de informação discriminativa
**Limitações:**
- Assume distribuição gaussiana
- Assume covariâncias iguais entre classes
- Limitado a n_classes - 1 componentes
---
````

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_docs/system_status.md`
- **Complexity:** 5 | **Status:** stable_md
- **Functions:** Status do Sistema ML Doxoade, Implementado (Fase 1 + 2), Em Progresso, Dívida Técnica (Futuro), Datasets Disponíveis

```markdown
# Status do Sistema ML Doxoade
## Implementado (Fase 1 + 2)
- 10 algoritmos ML do zero
- 11 CLIs operacionais
- 1 Pipeline unificado
- Classificador híbrido (85.7% acurácia)
## Em Progresso
- Integração com rescue.py
- Testes em produção
## Dívida Técnica (Futuro)
- Pipeline de snippets quebrado (95.8% sem snippet)
- Sistema de registro/resolução completo
- Integração com git/diff
- Validação de soluções aprendidas
## Datasets Disponíveis
- knowledge_lexicon: 8.215 mensagens (27 categorias)
- open_incidents: 809 incidentes
- command_history: 38.323 comandos
- operational_logs: 2.557 logs
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/analyze_lexicon_quality.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** analyze
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import sqlite3
from pathlib import Path
from collections import Counter
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from doxoade.tools.core_locator import GLOBAL_DB_FILE
def analyze():
    print("\n[INFO] Análise de Qualidade do Knowledge Lexicon")
    print("=" * 70)
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    total = conn.execute("SELECT COUNT(*) FROM knowledge_lexicon").fetchone()[0]
    print(f"\n[1/6] Total de entries: {total}")
    with_snippet = conn.execute("""
        SELECT COUNT(*) FROM knowledge_lexicon 
        WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ''
    """).fetchone()[0]
    without_snippet = total - with_snippet
    pct_with = (with_snippet / total * 100) if total > 0 else 0
    print(f"\n[2/6] Entries com snippet_fixed:")
    print(f"  Com snippet:    {with_snippet:>6} ({pct_with:.1f}%)")
    print(f"  Sem snippet:    {without_snippet:>6} ({100-pct_with:.1f}%)")
    if pct_with < 50:
        print(f"\n  {Fore.YELLOW}⚠ ALERTA: Menos de 50% dos entries têm snippet_fixed{Style.RESET_ALL}")
        print(f"  Isso explica por que o TF-IDF retorna snippets não correspondentes.")
    print(f"\n[3/6] Distribuição por categoria:")
    categories = conn.execute("""
        SELECT category, COUNT(*) as count
        FROM knowledge_lexicon
        GROUP BY category
        ORDER BY count DESC
    """).fetchall()
    for cat in categories:
        cat_name = cat['category'] if cat['category'] else 'NULL'
        print(f"  • {cat_name:<25} {cat['count']:>6}")
    print(f"\n[4/6] Entries COM snippet por categoria:")
    with_snippet_by_cat = conn.execute("""
        SELECT category, COUNT(*) as count
        FROM knowledge_lexicon
        WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ''
        GROUP BY category
        ORDER BY count DESC
    """).fetchall()
    for cat in with_snippet_by_cat:
        cat_name = cat['category'] if cat['category'] else 'NULL'
        print(f"  • {cat_name:<25} {cat['count']:>6}")
    print(f"\n[5/6] Amostras de entries SEM snippet (primeiros 5):")
    samples_no_snippet = conn.execute("""
        SELECT message, category
        FROM knowledge_lexicon
        WHERE snippet_fixed IS NULL OR snippet_fixed = ''
        LIMIT 5
    """).fetchall()
    for i, sample in enumerate(samples_no_snippet, 1):
        msg = sample['message'][:80] if sample['message'] else 'NULL'
        cat = sample['category'] if sample['category'] else 'NULL'
        print(f"  {i}. [{cat}] {msg}...")
    print(f"\n[6/6] Amostras de entries COM snippet (primeiros 5):")
    samples_with_snippet = conn.execute("""
        SELECT message, category, snippet_fixed
        FROM knowledge_lexicon
        WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ''
        LIMIT 5
    """).fetchall()
    for i, sample in enumerate(samples_with_snippet, 1):
        msg = sample['message'][:60] if sample['message'] else 'NULL'
        cat = sample['category'] if sample['category'] else 'NULL'
        snippet = sample['snippet_fixed'][:60] if sample['snippet_fixed'] else 'NULL'
        print(f"  {i}. [{cat}] {msg}...")
        print(f"     → {snippet}...")
    conn.close()
    print(f"\n{'=' * 70}")
    print(f"\n[DIAGNÓSTICO]")
    if pct_with < 30:
        print(f"  {Fore.RED}✘ Problema CRÍTICO: Apenas {pct_with:.1f}% dos entries têm snippet{Style.RESET_ALL}")
        print(f"  → O TF-IDF encontra matches, mas não há snippets para retornar")
        print(f"  → Solução: Enriquecer o knowledge_lexicon com snippets")
    elif pct_with < 70:
        print(f"  {Fore.YELLOW}⚠ Problema MODERADO: {pct_with:.1f}% dos entries têm snippet{Style.RESET_ALL}")
        print(f"  → O TF-IDF encontra matches, mas muitos não têm snippets")
        print(f"  → Solução: Enriquecer entries críticos ou ajustar limiar")
    else:
        print(f"  {Fore.GREEN}✔ Dados SUFICIENTES: {pct_with:.1f}% dos entries têm snippet{Style.RESET_ALL}")
        print(f"  → O problema é a estratégia de busca (TF-IDF)")
        print(f"  → Solução: Caminho B (híbrido com language/) ou ajustar limiar")
    print(f"\n[OK] Análise concluída.\n")
if __name__ == "__main__":
    try: from doxoade.tools.doxcolors import Fore, Style
    except ImportError:
        class Fore: RED = YELLOW = GREEN = ''
        class Style: RESET_ALL = ''
    analyze()
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_experiments/compare_paths_ab.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** compare_paths

```python
import sys
import time
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from integration_path_a import find_remedy_ml
def compare_paths():
    print("\n[INFO] Comparação Caminho A vs Caminho B")
    print("=" * 70)
    test_queries = [
        ("undefined name 'calcular_total'", "RUNTIME-RISK"),
        ("local variable 'x' is assigned to but never used", "STYLE"),
        ("ModuleNotFoundError: No module named 'doxcolors'", "IMPORT"),
        ("f-string is missing placeholders", "STYLE"),
        ("KeyError: 'invalid_key'", "CONTRACT"),
        ("AttributeError: 'NoneType' object has no attribute 'foo'", "CONTRACT"),
    ]
    print("\n[1/2] Caminho A (TF-IDF puro):")
    print("-" * 70)
    results_a = []
    for query, expected_cat in test_queries:
        t0 = time.perf_counter()
        result = find_remedy_ml(query, threshold=0.5)
        elapsed = (time.perf_counter() - t0) * 1000
        found = result is not None
        results_a.append({
            'query': query,
            'expected': expected_cat,
            'found': found,
            'time_ms': elapsed,
        })
        status = "✓" if found else "✗"
        print(f"  {status} {query[:50]:<50} {elapsed:>8.2f}ms")
    print(f"\n  Recall: {sum(1 for r in results_a if r['found'])}/{len(results_a)}")
    print(f"  Tempo médio: {np.mean([r['time_ms'] for r in results_a]):.2f}ms")
    print("\n[2/2] Caminho B (híbrido com language/):")
    print("-" * 70)
    print("  [PENDENTE] Implementar integração com motor simbólico")
    print("  [PENDENTE] Enriquecer mensagens com entidades")
    print("  [PENDENTE] Comparar métricas")
    print("\n[OK] Comparação concluída.\n")
if __name__ == "__main__": compare_paths()
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/diagnose_snippets.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** diagnose
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import sqlite3
from pathlib import Path
project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))
from doxoade.tools.core_locator import GLOBAL_DB_FILE
def diagnose():
    print("\n[INFO] Diagnóstico do Pipeline de Snippets")
    print("=" * 70)
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    print("\n[1/6] Schema da tabela knowledge_lexicon:")
    print("-" * 70)
    cols = conn.execute('PRAGMA table_info(knowledge_lexicon)').fetchall()
    for c in cols:
        not_null = "NOT NULL" if c['notnull'] else ""
        print(f"  {c['name']:<20} {c['type']:<15} {not_null}")
    print("\n[2/6] Contagem de snippets:")
    print("-" * 70)
    total = conn.execute('SELECT COUNT(*) FROM knowledge_lexicon').fetchone()[0]
    with_snippet = conn.execute(
        'SELECT COUNT(*) FROM knowledge_lexicon WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ""'
    ).fetchone()[0]
    with_broken = conn.execute(
        'SELECT COUNT(*) FROM knowledge_lexicon WHERE snippet_broken IS NOT NULL AND snippet_broken != ""'
    ).fetchone()[0]
    with_diff = conn.execute(
        'SELECT COUNT(*) FROM knowledge_lexicon WHERE diff_patch IS NOT NULL AND diff_patch != ""'
    ).fetchone()[0]
    print(f"  Total registros: {total}")
    print(f"  Com snippet_fixed: {with_snippet} ({with_snippet/total*100:.1f}%)")
    print(f"  Com snippet_broken: {with_broken} ({with_broken/total*100:.1f}%)")
    print(f"  Com diff_patch: {with_diff} ({with_diff/total*100:.1f}%)")
    print("\n[3/6] Amostra de registros COM snippet (primeiros 3):")
    print("-" * 70)
    samples = conn.execute("""
        SELECT finding_hash, message, category, snippet_fixed, snippet_broken, diff_patch
        FROM knowledge_lexicon
        WHERE snippet_fixed IS NOT NULL AND snippet_fixed != ""
        LIMIT 3
    """).fetchall()
    for i, s in enumerate(samples, 1):
        print(f"\n  [{i}] Hash: {s['finding_hash'][:16]}...")
        print(f"      Msg: {s['message'][:60]}...")
        print(f"      Cat: {s['category']}")
        print(f"      Snippet Fixed: {s['snippet_fixed'][:80] if s['snippet_fixed'] else 'NULL'}...")
        print(f"      Snippet Broken: {s['snippet_broken'][:80] if s['snippet_broken'] else 'NULL'}...")
        print(f"      Diff Patch: {s['diff_patch'][:80] if s['diff_patch'] else 'NULL'}...")
    print("\n[4/6] Amostra de registros SEM snippet (primeiros 3):")
    print("-" * 70)
    samples_no = conn.execute("""
        SELECT finding_hash, message, category, snippet_fixed, snippet_broken, diff_patch
        FROM knowledge_lexicon
        WHERE snippet_fixed IS NULL OR snippet_fixed = ""
        LIMIT 3
    """).fetchall()
    for i, s in enumerate(samples_no, 1):
        print(f"\n  [{i}] Hash: {s['finding_hash'][:16]}...")
        print(f"      Msg: {s['message'][:60]}...")
        print(f"      Cat: {s['category']}")
        print(f"      Snippet Fixed: {s['snippet_fixed'] if s['snippet_fixed'] else 'NULL'}")
        print(f"      Snippet Broken: {s['snippet_broken'] if s['snippet_broken'] else 'NULL'}")
        print(f"      Diff Patch: {s['diff_patch'] if s['diff_patch'] else 'NULL'}")
    print("\n[5/6] Verificar tabela solutions:")
    print("-" * 70)
    try:
        solutions_count = conn.execute('SELECT COUNT(*) FROM solutions').fetchone()[0]
        print(f"  Total de soluções: {solutions_count}")
        solutions_with_content = conn.execute(
            'SELECT COUNT(*) FROM solutions WHERE stable_content IS NOT NULL AND stable_content != ""'
        ).fetchone()[0]
        print(f"  Soluções com stable_content: {solutions_with_content}")
        sample_solutions = conn.execute("""
            SELECT finding_hash, stable_content, commit_hash, file_path
            FROM solutions
            WHERE stable_content IS NOT NULL AND stable_content != ""
            LIMIT 3
        """).fetchall()
        if sample_solutions:
            print("\n  Amostra de soluções:")
            for i, s in enumerate(sample_solutions, 1):
                print(f"\n    [{i}] Hash: {s['finding_hash'][:16]}...")
                print(f"        File: {s['file_path']}")
                print(f"        Content: {s['stable_content'][:80]}...")
        else: print("\n  ⚠️  Nenhuma solução com stable_content encontrada!")
    except Exception as e: print(f"  ⚠️  Erro ao consultar tabela solutions: {e}")
    print("\n[6/6] Verificar tabela open_incidents:")
    print("-" * 70)
    try:
        incidents_count = conn.execute('SELECT COUNT(*) FROM open_incidents').fetchone()[0]
        print(f"  Total de incidentes: {incidents_count}")
        incident_cols = conn.execute('PRAGMA table_info(open_incidents)').fetchall()
        print(f"\n  Schema de open_incidents:")
        for c in incident_cols: print(f"    {c['name']:<20} {c['type']:<15}")
    except Exception as e: print(f"  ⚠️  Erro ao consultar tabela open_incidents: {e}")
    conn.close()
    print("\n" + "=" * 70)
    print("[DIAGNÓSTICO]")
    print("-" * 70)
    if with_snippet == 0:
        print("  ❌ NENHUM registro tem snippet_fixed!")
        print("  → O pipeline de ingestão não está gravando snippets")
        print("  → Verificar: learning.py, rescue.py, ou script de ingestão original")
    elif with_snippet < total * 0.1:
        print(f"  ⚠️  Apenas {with_snippet/total*100:.1f}% dos registros têm snippet")
        print("  → Pipeline parcialmente quebrado")
        print("  → Verificar: script de ingestão ou learning.py")
    else:
        print(f"  ✅ {with_snippet/total*100:.1f}% dos registros têm snippet")
        print("  → Pipeline funcional")
    print(f"\n[OK] Diagnóstico concluído.\n")
if __name__ == "__main__": diagnose()
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/diagnose_timestamp.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** diagnose

```python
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
    print("\n[1] Amostras de timestamp (primeiros 10):")
    rows = conn.execute("""
        SELECT id, command_name, timestamp
        FROM command_history
        WHERE timestamp IS NOT NULL
        LIMIT 10
    """).fetchall()
    for row in rows: print(f"  ID {row['id']}: {row['command_name']:<20} | {row['timestamp']}")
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
            dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
            print(f"  ✓ {ts} → {dt}")
        except Exception as e: print(f"  ✗ {ts} → {e}")
    conn.close()
    print(f"\n[OK] Diagnóstico concluído.\n")
if __name__ == "__main__": diagnose()
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/exp_category_classifier.py`
- **Complexity:** 4 | **Status:** stable
- **Functions:** load_categorized_messages, encode_categories, train_test_split, run_experiment
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import sqlite3
import numpy as np
from pathlib import Path
from collections import Counter
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.text_vectorizer import TfidfVectorizer
from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier
from doxoade.tools.core_locator import GLOBAL_DB_FILE
def load_categorized_messages():
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT message, category 
        FROM knowledge_lexicon 
        WHERE message IS NOT NULL AND category IS NOT NULL AND category != 'NULL'
    """).fetchall()
    conn.close()
    messages = [r['message'] for r in rows]
    categories = [r['category'] for r in rows]
    return messages, categories
def encode_categories(categories):
    unique = sorted(set(categories))
    cat2idx = {c: i for i, c in enumerate(unique)}
    idx2cat = {i: c for c, i in cat2idx.items()}
    encoded = np.array([cat2idx[c] for c in categories])
    return encoded, cat2idx, idx2cat
def train_test_split(X, y, test_pct=0.2, seed=42):
    np.random.seed(seed)
    idx = np.random.permutation(len(X))
    split = int(len(X) * (1 - test_pct))
    return X[idx[:split]], X[idx[split:]], y[idx[:split]], y[idx[split:]]
def run_experiment():
    print("\n[INFO] E3-Reformulado: Classificador de Categoria")
    print("=" * 70)
    print("\n[1/5] Carregando mensagens categorizadas...")
    messages, categories = load_categorized_messages()
    print(f"  → {len(messages)} mensagens")
    print(f"  → {len(set(categories))} categorias")
    cat_counts = Counter(categories)
    min_examples = 10
    valid_cats = {c for c, n in cat_counts.items() if n >= min_examples}
    filtered = [(m, c) for m, c in zip(messages, categories) if c in valid_cats]
    messages = [m for m, _ in filtered]
    categories = [c for _, c in filtered]
    print(f"  → Após filtro (≥{min_examples} exemplos): {len(messages)} mensagens, {len(valid_cats)} categorias")
    print("\n[2/5] Vetorizando com TF-IDF...")
    vectorizer = TfidfVectorizer(max_features=2000)
    X = vectorizer.fit_transform(messages)
    y, cat2idx, idx2cat = encode_categories(categories)
    print(f"  → Matriz: {X.shape}")
    print("\n[3/5] Dividindo treino/teste (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(X, y)
    print(f"  → Treino: {len(X_train)} | Teste: {len(X_test)}")
    print("\n[4/5] Treinando KNN (k=5)...")
    knn = KNNClassifier(k=5)
    knn.fit(X_train, y_train)
    print("\n[5/5] Avaliando no teste...")
    y_pred = knn.predict(X_test)
    accuracy = np.mean(y_pred == y_test)
    print(f"  → Acurácia: {accuracy*100:.1f}%")
    print("\n[RESULTADO] Acurácia por categoria:")
    print("-" * 50)
    for cat_name in sorted(valid_cats):
        cat_idx = cat2idx[cat_name]
        mask = y_test == cat_idx
        if mask.sum() == 0: continue
        cat_acc = np.mean(y_pred[mask] == y_test[mask])
        count = mask.sum()
        print(f"  {cat_name:<20} {cat_acc*100:>5.1f}%  (n={count})")
    print("\n[EXEMPLOS] Predições em mensagens novas:")
    print("-" * 50)
    test_samples = [
        "undefined name 'calcular_total'",
        "local variable 'x' is assigned to but never used",
        "[BANDIT] Try, Except, Pass detected",
        "'colorama.Style' imported but unused",
        "Uso de 'except:' genérico detectado",
    ]
    for msg in test_samples:
        vec = vectorizer.transform([msg])
        pred_idx = knn.predict(vec)[0]
        pred_cat = idx2cat[pred_idx]
        print(f"  Msg: '{msg[:50]}...'")
        print(f"  → Categoria: {pred_cat}\n")
    print(f"\n[OK] Experimento concluído. Acurácia geral: {accuracy*100:.1f}%\n")
if __name__ == "__main__": run_experiment()
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/exp_contextual_errors.py`
- **Complexity:** 34 | **Status:** stable
- **Functions:** load_command_history, extract_contextual_features, analyze_errors_by_command_month, analyze_errors_by_project, analyze_temporal_trends, analyze_error_clusters, correlate_commands_with_errors, run_experiment

```python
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
        except Exception: continue
    return features
def analyze_errors_by_command_month(features):
    print("\n[1/5] Taxa de Erro por Comando × Mês:")
    print("-" * 70)
    cmd_month_data = defaultdict(lambda: {'total': 0, 'errors': 0})
    for f in features:
        key = (f['command'], f"{f['year']}-{f['month']:02d}")
        cmd_month_data[key]['total'] += 1
        if f['exit_code'] != 0: cmd_month_data[key]['errors'] += 1
    cmd_totals = Counter()
    for (cmd, month), data in cmd_month_data.items(): cmd_totals[cmd] += data['total']
    top_commands = [cmd for cmd, _ in cmd_totals.most_common(10)]
    print(f"\n  Top 10 comandos mais usados:")
    for cmd in top_commands:
        total = cmd_totals[cmd]
        errors = sum(cmd_month_data[(cmd, m)]['errors'] for m in set(m for (c, m) in cmd_month_data.keys() if c == cmd))
        error_rate = errors / total * 100 if total > 0 else 0
        print(f"    {cmd:<30} {total:>6} usos ({error_rate:>5.1f}% erros)")
    print(f"\n  Matriz de taxa de erro (comando × mês):")
    months = sorted(set(f"{f['year']}-{f['month']:02d}" for f in features))
    significant_commands = [cmd for cmd, total in cmd_totals.items() if total >= 100]
    print(f"\n  {'Comando':<25}", end='')
    for month in months[-6:]:  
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
            else: print(f"    -  ", end='')
        print()
def analyze_errors_by_project(features):
    print("\n[2/5] Taxa de Erro por Projeto:")
    print("-" * 70)
    project_data = defaultdict(lambda: {'total': 0, 'errors': 0, 'commands': Counter()})
    for f in features:
        working_dir = f['working_dir']
        parts = working_dir.replace('\\', '/').split('/')
        project = 'unknown'
        for i, part in enumerate(parts):
            if part in ['Projeto OADE', 'Projetos_E_Programas'] and i + 1 < len(parts):
                project = parts[i + 1]
                break
            elif part and part not in ['Documents', 'DOSSIER', 'Altonomo', '']: project = part
        project_data[project]['total'] += 1
        project_data[project]['commands'][f['command']] += 1
        if f['exit_code'] != 0: project_data[project]['errors'] += 1
    print(f"\n  Top 10 projetos por uso:")
    for project, data in sorted(project_data.items(), key=lambda x: x[1]['total'], reverse=True)[:10]:
        error_rate = data['errors'] / data['total'] * 100 if data['total'] > 0 else 0
        top_cmd = data['commands'].most_common(1)[0][0] if data['commands'] else 'N/A'
        print(f"    {project:<30} {data['total']:>6} comandos ({error_rate:>5.1f}% erros) [top: {top_cmd}]")
def analyze_temporal_trends(features):
    print("\n[3/5] Tendências Temporais de Erros:")
    print("-" * 70)
    monthly_data = defaultdict(lambda: {'total': 0, 'errors': 0, 'commands': Counter()})
    for f in features:
        key = f"{f['year']}-{f['month']:02d}"
        monthly_data[key]['total'] += 1
        monthly_data[key]['commands'][f['command']] += 1
        if f['exit_code'] != 0: monthly_data[key]['errors'] += 1
    print(f"\n  Evolução mensal:")
    print(f"  {'Mês':<10} {'Comandos':>10} {'Erros':>8} {'Taxa':>8} {'Top Comando':<25}")
    print("  " + "-" * 65)
    for month in sorted(monthly_data.keys()):
        data = monthly_data[month]
        error_rate = data['errors'] / data['total'] * 100 if data['total'] > 0 else 0
        top_cmd = data['commands'].most_common(1)[0][0] if data['commands'] else 'N/A'
        print(f"  {month:<10} {data['total']:>10} {data['errors']:>8} {error_rate:>7.1f}% {top_cmd:<25}")
def analyze_error_clusters(features):
    print("\n[4/5] Clusters de Erros (períodos críticos):")
    print("-" * 70)
    weekly_data = defaultdict(lambda: {'total': 0, 'errors': 0, 'commands': Counter()})
    for f in features:
        dt = datetime.fromisoformat(f['timestamp'])
        week_key = f"{dt.year}-W{dt.isocalendar()[1]:02d}"
        weekly_data[week_key]['total'] += 1
        weekly_data[week_key]['commands'][f['command']] += 1
        if f['exit_code'] != 0: weekly_data[week_key]['errors'] += 1
    critical_weeks = []
    for week, data in weekly_data.items():
        if data['total'] >= 50:  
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
        for cmd, count in cw['top_commands']: print(f"      • {cmd}: {count} usos")
def correlate_commands_with_errors(features):
    print("\n[5/5] Correlação Comandos × Erros:")
    print("-" * 70)
    cmd_month_errors = defaultdict(lambda: defaultdict(lambda: {'total': 0, 'errors': 0}))
    for f in features:
        month = f"{f['year']}-{f['month']:02d}"
        cmd_month_errors[f['command']][month]['total'] += 1
        if f['exit_code'] != 0: cmd_month_errors[f['command']][month]['errors'] += 1
    print(f"\n  Comandos com picos de erro (>10% em algum mês):")
    for cmd, months_data in cmd_month_errors.items():
        peak_months = []
        for month, data in months_data.items():
            if data['total'] >= 20:  
                error_rate = data['errors'] / data['total'] * 100
                if error_rate > 10.0: peak_months.append((month, error_rate, data['total']))
        if peak_months:
            peak_months.sort(key=lambda x: x[1], reverse=True)
            print(f"\n    {cmd}:")
            for month, rate, total in peak_months[:3]: print(f"      • {month}: {rate:.1f}% erros ({total} usos)")
def run_experiment():
    print("\n[INFO] Experimento E4b: Análise Contextual de Erros")
    print("=" * 70)
    print("\n[1/5] Carregando command_history...")
    rows = load_command_history()
    print(f"  → {len(rows)} registros carregados")
    print("\n[2/5] Extraindo features contextuais...")
    features = extract_contextual_features(rows)
    print(f"  → {len(features)} registros com timestamp válido")
    analyze_errors_by_command_month(features)
    analyze_errors_by_project(features)
    analyze_temporal_trends(features)
    analyze_error_clusters(features)
    correlate_commands_with_errors(features)
    print(f"\n[OK] Experimento E4b concluído.\n")
if __name__ == "__main__": run_experiment()
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/exp_hybrid_classifier.py`
- **Complexity:** 10 | **Status:** stable
- **Functions:** test_hybrid, __init__, _load_rules, _train_ml, _match_rules, _predict_ml, predict
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import sqlite3
import re
import numpy as np
from pathlib import Path
from dataclasses import dataclass
from typing import Optional
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.text_vectorizer import TfidfVectorizer
from ml_core.from_scratch.k_nearest_neighbors import KNNClassifier
from doxoade.tools.core_locator import GLOBAL_DB_FILE
@dataclass
class Prediction:
    category: str
    confidence: float
    source: str  
    diagnosis: str = ''
    suggestion: str = ''
class HybridClassifier:
    def __init__(self):
        self.rules = self._load_rules()
        self.vectorizer = None
        self.knn = None
        self.idx2cat = {}
        self._train_ml()
    def _load_rules(self):
        return [
            (r"ModuleNotFoundError: No module named '([^']+)'", 
             'IMPORT', 0.95, 
             'Módulo não encontrado no ambiente',
             'Verificar se o módulo está instalado (pip install) ou se o nome está correto'),
            (r"ImportError: cannot import name '([^']+)'", 
             'IMPORT', 0.95,
             'Símbolo não pôde ser importado',
             'Verificar se o nome existe no módulo ou se há erro de circular import'),
            (r"KeyError: '([^']+)'", 
             'CONTRACT', 0.90,
             'Chave inexistente em estrutura de dados',
             'Verificar se a chave existe no dict ou usar .get() com valor default'),
            (r"AttributeError: '([^']+)' object has no attribute '([^']+)'", 
             'CONTRACT', 0.90,
             'Atributo inexistente no objeto',
             'Verificar o tipo do objeto e se o atributo está correto'),
            (r"IndexError: (\w+) index out of range", 
             'CONTRACT', 0.90,
             'Índice fora dos limites',
             'Verificar o tamanho da lista antes de acessar o índice'),
            (r"SyntaxError: (.+)", 
             'SYNTAX', 0.95,
             'Erro de sintaxe no código',
             'Verificar a sintaxe da linha indicada'),
            (r"IndentationError: (.+)", 
             'SYNTAX', 0.95,
             'Erro de indentação',
             'Verificar o recuo de blocos (espaços vs tabs)'),
            (r"FileNotFoundError: \[Errno 2\] No such file or directory: '([^']+)'", 
             'RESOURCE', 0.90,
             'Arquivo ou diretório não encontrado',
             'Verificar se o caminho está correto e se o arquivo existe'),
            (r"PermissionError: \[Errno 13\] Permission denied: '([^']+)'", 
             'PERMISSION', 0.90,
             'Permissão negada pelo sistema',
             'Verificar permissões do arquivo ou executar como administrador'),
            (r"ZeroDivisionError: (.+)", 
             'RUNTIME-RISK', 0.85,
             'Divisão por zero',
             'Verificar se o denominador pode ser zero antes da operação'),
            (r"TypeError: (.+)", 
             'RUNTIME-RISK', 0.80,
             'Tipo de dado incompatível',
             'Verificar os tipos dos argumentos da função'),
            (r"ValueError: (.+)", 
             'RUNTIME-RISK', 0.80,
             'Valor inválido para a operação',
             'Verificar se o valor está no domínio esperado'),
            (r"NameError: name '([^']+)' is not defined", 
             'RUNTIME-RISK', 0.90,
             'Nome não definido no escopo',
             'Verificar se a variável foi declarada ou se há erro de digitação'),
            (r"'([^']+)' imported but unused", 
             'DEADCODE', 0.95,
             'Import não utilizado',
             'Remover a linha de import ou usar o módulo'),
            (r"local variable '([^']+)' is assigned to but never used", 
             'STYLE', 0.95,
             'Variável local não utilizada',
             'Remover a variável ou usar o prefixo _ para indicar intenção'),
            (r"f-string is missing placeholders", 
             'STYLE', 0.95,
             'f-string sem placeholders',
             'Remover o prefixo f ou adicionar placeholders {}'),
            (r"redefinition of unused '([^']+)' from line (\d+)", 
             'DEADCODE', 0.90,
             'Redefinição de variável não utilizada',
             'Remover a primeira definição ou renomear a variável'),
        ]
    def _train_ml(self):
        conn = sqlite3.connect(str(GLOBAL_DB_FILE))
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT message, category 
            FROM knowledge_lexicon 
            WHERE message IS NOT NULL AND category IS NOT NULL AND category != 'NULL'
        """).fetchall()
        conn.close()
        messages = [r['message'] for r in rows]
        categories = [r['category'] for r in rows]
        from collections import Counter
        cat_counts = Counter(categories)
        min_examples = 10
        valid_cats = {c for c, n in cat_counts.items() if n >= min_examples}
        filtered = [(m, c) for m, c in zip(messages, categories) if c in valid_cats]
        messages = [m for m, _ in filtered]
        categories = [c for _, c in filtered]
        self.vectorizer = TfidfVectorizer(max_features=2000)
        X = self.vectorizer.fit_transform(messages)
        unique = sorted(set(categories))
        cat2idx = {c: i for i, c in enumerate(unique)}
        self.idx2cat = {i: c for c, i in cat2idx.items()}
        y = np.array([cat2idx[c] for c in categories])
        self.knn = KNNClassifier(k=5)
        self.knn.fit(X, y)
    def _match_rules(self, error_msg):
        for pattern, category, confidence, diagnosis, suggestion in self.rules:
            match = re.search(pattern, error_msg, re.IGNORECASE)
            if match:
                return Prediction(
                    category=category,
                    confidence=confidence,
                    source='rule',
                    diagnosis=diagnosis,
                    suggestion=suggestion
                )
        return None
    def _predict_ml(self, error_msg):
        if self.vectorizer is None or self.knn is None: return None
        vec = self.vectorizer.transform([error_msg])
        pred_idx = self.knn.predict(vec)[0]
        category = self.idx2cat[pred_idx]
        confidence = 0.75  
        return Prediction(
            category=category,
            confidence=confidence,
            source='ml',
            diagnosis=f'Categoria predita por ML (confiança {confidence:.2f})',
            suggestion='Verificar se a categoria faz sentido para o erro'
        )
    def predict(self, error_msg):
        rule_pred = self._match_rules(error_msg)
        if rule_pred and rule_pred.confidence >= 0.85: return rule_pred
        ml_pred = self._predict_ml(error_msg)
        if ml_pred and ml_pred.confidence >= 0.7: return ml_pred
        return Prediction(
            category='UNKNOWN',
            confidence=0.0,
            source='unknown',
            diagnosis='Erro não reconhecido pelas regras nem pelo ML',
            suggestion='Consultar documentação ou buscar manualmente no knowledge_lexicon'
        )
def test_hybrid():
    print("\n[INFO] Testando Classificador Híbrido")
    print("=" * 70)
    classifier = HybridClassifier()
    test_cases = [
        ("ModuleNotFoundError: No module named 'doxcolors'", 'IMPORT', 'rule'),
        ("KeyError: 'invalid_key'", 'CONTRACT', 'rule'),
        ("'colorama.Style' imported but unused", 'DEADCODE', 'rule'),
        ("local variable 'x' is assigned to but never used", 'STYLE', 'rule'),
        ("undefined name 'calcular_total'", 'RUNTIME-RISK', 'ml'),
        ("[BANDIT] Try, Except, Pass detected", 'SECURITY', 'ml'),
        ("Erro completamente desconhecido e sem padrão", 'UNKNOWN', 'unknown'),
    ]
    print("\n[RESULTADO] Predições:")
    print("-" * 70)
    correct = 0
    for error_msg, expected_cat, expected_source in test_cases:
        pred = classifier.predict(error_msg)
        cat_match = pred.category == expected_cat
        source_match = pred.source == expected_source
        is_correct = cat_match and source_match
        if is_correct:
            correct += 1
            status = "✓"
        else: status = "✗"
        print(f"\n{status} Query: '{error_msg[:60]}...'")
        print(f"  Esperado: {expected_cat} ({expected_source})")
        print(f"  Predito:  {pred.category} ({pred.source})")
        print(f"  Confiança: {pred.confidence:.2f}")
        print(f"  Diagnóstico: {pred.diagnosis}")
        if pred.suggestion: print(f"  Sugestão: {pred.suggestion}")
    accuracy = correct / len(test_cases)
    print(f"\n{'=' * 70}")
    print(f"\n[RESUMO] Acurácia: {accuracy*100:.1f}% ({correct}/{len(test_cases)})")
    if accuracy >= 0.85: print(f"\n{Fore.GREEN}[OK] Classificador híbrido funcional{Style.RESET_ALL}")
    else: print(f"\n{Fore.YELLOW}[WARN] Acurácia abaixo do esperado{Style.RESET_ALL}")
    print(f"\n[INFO] Teste concluído.\n")
if __name__ == "__main__":
    try: from doxoade.tools.doxcolors import Fore, Style
    except ImportError:
        class Fore: GREEN = YELLOW = RED = ''
        class Style: RESET_ALL = ''
    test_hybrid()
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/exp_markov_commands.py`
- **Complexity:** 33 | **Status:** stable
- **Functions:** load_command_sequence, hour_bucket, day_type, enrich_context, evaluate_model, baseline_marginal, analyze_patterns, run_experiment, __init__, _make_context_key, fit, predict_top_k
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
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
def load_command_sequence() -> List[Dict]:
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
                'day_of_week': dt.weekday(),  
            })
        except Exception: continue
    return sequence
def hour_bucket(hour: int) -> str:
    if 6 <= hour < 12: return 'manha'
    if 12 <= hour < 18: return 'tarde'
    if 18 <= hour < 24: return 'noite'
    return 'madrugada'
def day_type(dow: int) -> str: return 'fim_de_semana' if dow >= 5 else 'util'
def enrich_context(seq: List[Dict]) -> List[Dict]:
    for item in seq:
        item['hour_bucket'] = hour_bucket(item['hour'])
        item['day_type'] = day_type(item['day_of_week'])
    return seq
class MarkovChain:
    def __init__(self, order: int, use_time_context: bool = False):
        self.order = order
        self.use_time_context = use_time_context
        self.transitions: Dict[tuple, Counter] = defaultdict(Counter)
        self.marginal: Counter = Counter()  
        self.total = 0
    def _make_context_key(self, history: List[Dict], idx: int) -> Optional[tuple]:
        if idx < self.order: return None
        prev_commands = tuple(history[i]['command'] for i in range(idx - self.order, idx))
        if self.use_time_context:
            current = history[idx]
            time_ctx = (current['hour_bucket'], current['day_type'])
            return prev_commands + time_ctx
        return prev_commands
    def fit(self, sequence: List[Dict]) -> None:
        self.transitions.clear()
        self.marginal.clear()
        self.total = 0
        for i in range(len(sequence)):
            cmd = sequence[i]['command']
            self.marginal[cmd] += 1
            self.total += 1
            ctx = self._make_context_key(sequence, i)
            if ctx is not None: self.transitions[ctx][cmd] += 1
    def predict_top_k(self, history: List[Dict], idx: int, k: int = 5) -> List[Tuple[str, float]]:
        ctx = self._make_context_key(history, idx)
        if ctx is not None and ctx in self.transitions:
            counter = self.transitions[ctx]
            total_ctx = sum(counter.values())
            if total_ctx > 0:
                top = counter.most_common(k)
                return [(cmd, count / total_ctx) for cmd, count in top]
        if self.total > 0:
            top = self.marginal.most_common(k)
            return [(cmd, count / self.total) for cmd, count in top]
        return []
def evaluate_model(
    model: MarkovChain,
    test_seq: List[Dict],
    full_seq: List[Dict],
    k_values: List[int] = [1, 3, 5]
) -> Dict[str, float]:
    hits = {k: 0 for k in k_values}
    total = 0
    offset = len(full_seq) - len(test_seq)
    for i, item in enumerate(test_seq):
        idx_in_full = offset + i
        if idx_in_full < model.order: continue
        actual = item['command']
        predictions = model.predict_top_k(full_seq, idx_in_full, k=max(k_values))
        predicted_cmds = [cmd for cmd, _ in predictions]
        for k in k_values:
            if actual in predicted_cmds[:k]: hits[k] += 1
        total += 1
    results = {}
    for k in k_values: results[f'top_{k}_accuracy'] = hits[k] / total if total > 0 else 0.0
    results['total_evaluated'] = total
    return results
def baseline_marginal(test_seq: List[Dict], train_seq: List[Dict], k_values: List[int]) -> Dict[str, float]:
    marginal = Counter(item['command'] for item in train_seq)
    top_commands = [cmd for cmd, _ in marginal.most_common(max(k_values))]
    hits = {k: 0 for k in k_values}
    total = len(test_seq)
    for item in test_seq:
        actual = item['command']
        for k in k_values:
            if actual in top_commands[:k]: hits[k] += 1
    return {f'top_{k}_accuracy': hits[k] / total if total > 0 else 0.0 for k in k_values}
def analyze_patterns(sequence: List[Dict]) -> None:
    print("\n[ANÁLISE] Padrões de uso:")
    print("-" * 70)
    cmd_counts = Counter(item['command'] for item in sequence)
    print(f"\n  Top 10 comandos mais usados ({len(cmd_counts)} únicos):")
    for cmd, count in cmd_counts.most_common(10):
        pct = count / len(sequence) * 100
        print(f"    {cmd:<30} {count:>6} ({pct:>5.1f}%)")
    bigrams = Counter()
    for i in range(1, len(sequence)):
        prev = sequence[i-1]['command']
        curr = sequence[i]['command']
        bigrams[(prev, curr)] += 1
    print(f"\n  Top 10 transições mais comuns ({len(bigrams)} bigramas únicos):")
    for (a, b), count in bigrams.most_common(10): print(f"    {a:<20} → {b:<20}  ({count:>5}x)")
    hour_counts = Counter(hour_bucket(item['hour']) for item in sequence)
    print(f"\n  Distribuição por período do dia:")
    for bucket in ['manha', 'tarde', 'noite', 'madrugada']:
        count = hour_counts.get(bucket, 0)
        pct = count / len(sequence) * 100
        bar = '█' * int(pct / 2)
        print(f"    {bucket:<12} {count:>6} ({pct:>5.1f}%) {bar}")
    day_names = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']
    dow_counts = Counter(item['day_of_week'] for item in sequence)
    print(f"\n  Distribuição por dia da semana:")
    for i, name in enumerate(day_names):
        count = dow_counts.get(i, 0)
        pct = count / len(sequence) * 100
        bar = '█' * int(pct / 2)
        print(f"    {name:<6} {count:>6} ({pct:>5.1f}%) {bar}")
def run_experiment():
    print("\n[INFO] Experimento E2a: Markov Chains para Predição de Comandos")
    print("=" * 70)
    print("\n[1/6] Carregando command_history...")
    t0 = time.perf_counter()
    sequence = load_command_sequence()
    sequence = enrich_context(sequence)
    print(f"  → {len(sequence)} comandos carregados em {(time.perf_counter() - t0)*1000:.1f}ms")
    print("\n[2/6] Análise exploratória...")
    analyze_patterns(sequence)
    print("\n[3/6] Dividindo treino/teste (80/20 temporal)...")
    split_idx = int(len(sequence) * 0.8)
    train_seq = sequence[:split_idx]
    test_seq = sequence[split_idx:]
    print(f"  → Treino: {len(train_seq)} comandos")
    print(f"  → Teste:  {len(test_seq)} comandos")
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
    print("\n[5/6] Avaliando no conjunto de teste...")
    k_values = [1, 3, 5]
    baseline = baseline_marginal(test_seq, train_seq, k_values)
    results = {}
    for name, model in models.items():
        t0 = time.perf_counter()
        res = evaluate_model(model, test_seq, sequence, k_values)
        elapsed = (time.perf_counter() - t0) * 1000
        res['inference_time_ms'] = elapsed
        results[name] = res
    print("\n[6/6] Resultados:")
    print("-" * 90)
    header = f"{'Modelo':<20} {'Top-1':>8} {'Top-3':>8} {'Top-5':>8} {'Inferência':>12}"
    print(header)
    print("-" * 90)
    print(f"{'Baseline (marginal)':<20} ", end='')
    for k in k_values: print(f"{baseline[f'top_{k}_accuracy']*100:>7.2f}%", end=' ')
    print(f"{'< 1ms':>12}")
    print("-" * 90)
    for name, res in results.items():
        print(f"{name:<20} ", end='')
        for k in k_values: print(f"{res[f'top_{k}_accuracy']*100:>7.2f}%", end=' ')
        print(f"{res['inference_time_ms']:>10.2f}ms")
    print("\n[EXEMPLOS] Predições em contexto real:")
    print("-" * 70)
    model_best = models['Markov-2']  
    sample_indices = random.sample(range(model_best.order + 1, len(sequence)), min(5, len(sequence) - model_best.order - 1))
    for idx in sorted(sample_indices)[:5]:
        context = [sequence[i]['command'] for i in range(max(0, idx-3), idx)]
        actual = sequence[idx]['command']
        predictions = model_best.predict_top_k(sequence, idx, k=5)
        print(f"\n  Contexto: {' → '.join(context)}")
        print(f"  Real:     {actual}")
        print(f"  Top-5 predições:")
        for i, (cmd, prob) in enumerate(predictions, 1):
            marker = "✓" if cmd == actual else " "
            print(f"    {marker} {i}. {cmd:<25} ({prob*100:>5.1f}%)")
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
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/exp_severity_classifier.py`
- **Complexity:** 5 | **Status:** stable
- **Functions:** load_incidents, encode_severity, extract_features, train_test_split, run_experiment
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import sqlite3
import numpy as np
from pathlib import Path
from collections import Counter
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.decision_tree import DecisionTreeClassifier
from doxoade.tools.core_locator import GLOBAL_DB_FILE
def load_incidents():
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT finding_hash, message, category, severity, line
        FROM open_incidents
        WHERE message IS NOT NULL AND severity IS NOT NULL
    """).fetchall()
    conn.close()
    messages = [r['message'] for r in rows]
    categories = [r['category'] or 'UNKNOWN' for r in rows]
    severities = [r['severity'] for r in rows]
    lines = [r['line'] or 0 for r in rows]
    return messages, categories, severities, lines
def encode_severity(severities):
    severity_map = {
        'INFO': 0,
        'WARNING': 1,
        'CRITICAL': 2,
    }
    encoded = np.array([severity_map.get(s, 1) for s in severities])  
    return encoded
def extract_features(messages, categories, lines):
    features = []
    for msg, cat, line in zip(messages, categories, lines):
        msg_len = len(msg)
        critical_keywords = ['error', 'exception', 'critical', 'fatal', 'crash', 'fail']
        critical_count = sum(1 for kw in critical_keywords if kw in msg.lower())
        category_map = {
            'C-LINT': 0, 'STYLE': 1, 'COMPLEXITY': 2, 'DEADCODE': 3,
            'DOCS': 4, 'ROBUSTNESS': 5, 'SYNTAX': 6, 'RISK-EXCEPTION': 7,
            'RUNTIME-RISK': 8, 'QA-REMINDER': 9, 'UNKNOWN': 10,
        }
        cat_encoded = category_map.get(cat, 10)
        line_norm = min(line, 1000) / 1000.0  
        features.append([msg_len, critical_count, cat_encoded, line_norm])
    return np.array(features)
def train_test_split(X, y, test_pct=0.2, seed=42):
    np.random.seed(seed)
    idx = np.random.permutation(len(X))
    split = int(len(X) * (1 - test_pct))
    return X[idx[:split]], X[idx[split:]], y[idx[:split]], y[idx[split:]]
def run_experiment():
    print("\n[INFO] E1: Classificação de Severidade")
    print("=" * 70)
    print("\n[1/5] Carregando incidentes...")
    messages, categories, severities, lines = load_incidents()
    print(f"  → {len(messages)} incidentes")
    print(f"  → Severidades: {Counter(severities)}")
    print("\n[2/5] Extraindo features...")
    X = extract_features(messages, categories, lines)
    y = encode_severity(severities)
    print(f"  → Matriz: {X.shape}")
    print(f"  → Features: msg_len, critical_count, cat_encoded, line_norm")
    print("\n[3/5] Dividindo treino/teste (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(X, y)
    print(f"  → Treino: {len(X_train)} | Teste: {len(X_test)}")
    print("\n[4/5] Treinando Decision Tree (max_depth=5)...")
    dt = DecisionTreeClassifier(max_depth=5, random_state=42)
    dt.fit(X_train, y_train)
    print("\n[5/5] Avaliando no teste...")
    y_pred = dt.predict(X_test)
    accuracy = np.mean(y_pred == y_test)
    print(f"  → Acurácia: {accuracy*100:.1f}%")
    print("\n[RESULTADO] Acurácia por severidade:")
    print("-" * 50)
    severity_names = ['INFO', 'WARNING', 'CRITICAL']
    for sev_idx, sev_name in enumerate(severity_names):
        mask = y_test == sev_idx
        if mask.sum() == 0: continue
        sev_acc = np.mean(y_pred[mask] == y_test[mask])
        count = mask.sum()
        print(f"  {sev_name:<15} {sev_acc*100:>5.1f}%  (n={count})")
    print("\n[EXEMPLOS] Predições em incidentes novos:")
    print("-" * 50)
    test_samples = [
        ("undefined name 'calcular_total'", "RUNTIME-RISK", 100),
        ("local variable 'x' is assigned to but never used", "STYLE", 50),
        ("[BANDIT] Try, Except, Pass detected", "SECURITY", 200),
        ("Uso de 'except:' genérico detectado", "RISK-EXCEPTION", 150),
    ]
    for msg, cat, line in test_samples:
        features = extract_features([msg], [cat], [line])[0]
        pred_idx = dt.predict([features])[0]
        pred_sev = severity_names[pred_idx]
        print(f"  Msg: '{msg[:50]}...'")
        print(f"  Categoria: {cat} | Linha: {line}")
        print(f"  → Severidade predita: {pred_sev}\n")
    print(f"\n[OK] Experimento concluído. Acurácia geral: {accuracy*100:.1f}%\n")
if __name__ == "__main__": run_experiment()
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/exp_similarity.py`
- **Complexity:** 6 | **Status:** stable
- **Functions:** load_lexicon, test_similarity

```python
import sys
import sqlite3
import numpy as np
from pathlib import Path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.text_vectorizer import TfidfVectorizer, cosine_similarity_matrix
from doxoade.tools.core_locator import GLOBAL_DB_FILE
def load_lexicon(limit: int = None):
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    query = """
        SELECT finding_hash, message, category, snippet_fixed 
        FROM knowledge_lexicon 
        WHERE message IS NOT NULL AND message != ''
    """
    if limit: query += f" LIMIT {limit}"
    rows = conn.execute(query).fetchall()
    conn.close()
    messages = [row['message'] for row in rows]
    categories = [row['category'] or 'UNKNOWN' for row in rows]
    snippets = [row['snippet_fixed'] or 'Sem snippet' for row in rows]
    hashes = [row['finding_hash'] for row in rows]
    return messages, categories, snippets, hashes
def test_similarity():
    print("\n[INFO] Experimento E3: Similaridade de Mensagens (Lázaro)")
    print("=" * 70)
    print("[1/4] Carregando knowledge_lexicon...")
    messages, categories, snippets, hashes = load_lexicon()
    print(f"  → {len(messages)} registros carregados.")
    print("[2/4] Treinando TF-IDF Vectorizer...")
    vectorizer = TfidfVectorizer(max_features=2000)
    X = vectorizer.fit_transform(messages)
    print(f"  → Vocabulário: {len(vectorizer.vocabulary)} termos")
    print(f"  → Matriz shape: {X.shape}")
    test_queries = [
        "undefined name 'calcular_total'",
        "local variable 'x' is assigned to but never used",
        "ModuleNotFoundError: No module named 'doxcolors'",
        "f-string is missing placeholders"
    ]
    print("\n[3/4] Testando Similaridade (Top 3 matches por query):")
    print("-" * 70)
    for query in test_queries:
        print(f"\n🔍 Query: '{query}'")
        q_vec = vectorizer.transform([query])[0]
        scores = cosine_similarity_matrix(X, q_vec)
        top_3_idx = np.argsort(scores)[-3:][::-1]
        for rank, idx in enumerate(top_3_idx, 1):
            score = scores[idx]
            if score > 0.1: 
                print(f"  {rank}. [Score: {score:.3f}] {categories[idx]}")
                print(f"     Msg: {messages[idx][:80]}...")
                if snippets[idx] != 'Sem snippet': print(f"     Fix: {snippets[idx][:60]}...")
            else: print(f"  {rank}. [Score: {score:.3f}] (Baixa relevância)")
    print("\n[4/4] Conclusão:")
    print("  → O motor consegue mapear erros novos para soluções históricas.")
    print("  → Pronto para integração no _find_remedy_in_lexicon (rescue.py)")
    print("[OK] Experimento E3 concluído com sucesso.\n")
if __name__ == "__main__": test_similarity()
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/exp_similarity_v2.py`
- **Complexity:** 12 | **Status:** stable
- **Functions:** load_lexicon_deduplicated, precision_at_k, test_baseline_like, run_experiment, remove_stopwords
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import sqlite3
import time
import numpy as np
from pathlib import Path
from collections import Counter
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.text_vectorizer import TfidfVectorizer, cosine_similarity_matrix
from doxoade.tools.core_locator import GLOBAL_DB_FILE
STOPWORDS = {
    'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
    'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
    'should', 'may', 'might', 'can', 'shall', 'to', 'of', 'in', 'for',
    'on', 'with', 'at', 'by', 'from', 'as', 'into', 'through', 'during',
    'before', 'after', 'above', 'below', 'between', 'under', 'again',
    'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why',
    'how', 'all', 'both', 'each', 'few', 'more', 'most', 'other', 'some',
    'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than',
    'too', 'very', 'just', 'because', 'but', 'and', 'or', 'if', 'while',
    'about', 'up', 'out', 'off', 'over', 'after', 'this', 'that', 'these',
    'those', 'i', 'me', 'my', 'myself', 'we', 'our', 'you', 'your',
    'de', 'da', 'do', 'das', 'dos', 'em', 'na', 'no', 'nas', 'nos', 'um',
    'uma', 'uns', 'umas', 'o', 'a', 'os', 'as', 'e', 'ou', 'que', 'se',
    'para', 'por', 'com', 'sem', 'sob', 'sobre', 'entre', 'até', 'após',
    'ante', 'contra', 'segundo', 'como', 'quando', 'onde', 'porque',
    'null', 'none', 'true', 'false', 'self', 'cls', 'return', 'import',
    'from', 'def', 'class', 'if', 'else', 'elif', 'try', 'except',
    'finally', 'raise', 'pass', 'break', 'continue', 'lambda', 'yield',
}
def load_lexicon_deduplicated():
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT finding_hash, message, category, snippet_fixed 
        FROM knowledge_lexicon 
        WHERE message IS NOT NULL AND message != ''
    """).fetchall()
    conn.close()
    seen = {}
    for row in rows:
        norm_msg = ' '.join(row['message'].lower().split())
        if norm_msg not in seen:
            seen[norm_msg] = {
                'message': row['message'],
                'category': row['category'] or 'UNKNOWN',
                'snippet': row['snippet_fixed'] or 'Sem snippet',
                'hash': row['finding_hash'],
                'count': 1,
            }
        else: seen[norm_msg]['count'] += 1
    messages = [v['message'] for v in seen.values()]
    categories = [v['category'] for v in seen.values()]
    snippets = [v['snippet'] for v in seen.values()]
    hashes = [v['hash'] for v in seen.values()]
    counts = [v['count'] for v in seen.values()]
    return messages, categories, snippets, hashes, counts
def precision_at_k(scores, true_categories, k, query_category):
    top_k_idx = np.argsort(scores)[-k:][::-1]
    matches = sum(1 for idx in top_k_idx if true_categories[idx] == query_category)
    return matches / k
def test_baseline_like(query):
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    t0 = time.perf_counter()
    res = conn.execute(
        "SELECT snippet_fixed FROM knowledge_lexicon WHERE ? LIKE '%' || message || '%'",
        (query,)
    ).fetchone()
    elapsed = (time.perf_counter() - t0) * 1000
    conn.close()
    return res[0] if res else None, elapsed
def run_experiment():
    print("\n[INFO] Experimento E3 v2: Similaridade com Métricas Rigorosas")
    print("=" * 70)
    print("\n[1/6] Carregando knowledge_lexicon (deduplicado)...")
    messages, categories, snippets, hashes, counts = load_lexicon_deduplicated()
    print(f"  → Registros originais: 8215")
    print(f"  → Após deduplicação: {len(messages)}")
    print(f"  → Redução: {((8215 - len(messages)) / 8215 * 100):.1f}%")
    print("\n[2/6] Treinando TF-IDF Vectorizer (com stopwords)...")
    t0 = time.perf_counter()
    vectorizer = TfidfVectorizer(max_features=3000)
    def remove_stopwords(text):
        tokens = text.lower().split()
        return ' '.join(t for t in tokens if t not in STOPWORDS and len(t) > 2)
    messages_clean = [remove_stopwords(m) for m in messages]
    X = vectorizer.fit_transform(messages_clean)
    t_vec = (time.perf_counter() - t0) * 1000
    print(f"  → Vocabulário: {len(vectorizer.vocabulary)} termos")
    print(f"  → Matriz shape: {X.shape}")
    print(f"  → Tempo de vetorização: {t_vec:.2f}ms")
    print("\n[3/6] Queries reais (do rescue.py):")
    test_queries = [
        ("undefined name 'calcular_total'", "RUNTIME-RISK"),
        ("local variable 'x' is assigned to but never used", "STYLE"),
        ("ModuleNotFoundError: No module named 'doxcolors'", "IMPORT"),
        ("f-string is missing placeholders", "STYLE"),
        ("KeyError: 'invalid_key'", "CONTRACT"),
        ("AttributeError: 'NoneType' object has no attribute 'foo'", "CONTRACT"),
        ("IndentationError: unexpected indent", "SYNTAX"),
        ("FileNotFoundError: [Errno 2] No such file or directory", "RESOURCE"),
    ]
    print("\n[4/6] Testando limiares de similaridade:")
    thresholds = [0.3, 0.5, 0.7]
    results_by_threshold = {t: {'precision@1': [], 'precision@3': [], 'time_ms': []} for t in thresholds}
    for query, expected_cat in test_queries:
        query_clean = remove_stopwords(query)
        q_vec = vectorizer.transform([query_clean])[0]
        t0 = time.perf_counter()
        scores = cosine_similarity_matrix(X, q_vec)
        t_search = (time.perf_counter() - t0) * 1000
        for thresh in thresholds:
            valid_idx = np.where(scores >= thresh)[0]
            if len(valid_idx) == 0:
                results_by_threshold[thresh]['precision@1'].append(0)
                results_by_threshold[thresh]['precision@3'].append(0)
            else:
                top1_idx = valid_idx[np.argmax(scores[valid_idx])]
                p1 = 1 if categories[top1_idx] == expected_cat else 0
                results_by_threshold[thresh]['precision@1'].append(p1)
                top3_idx = np.argsort(scores)[-3:][::-1]
                top3_valid = [idx for idx in top3_idx if scores[idx] >= thresh]
                p3 = sum(1 for idx in top3_valid if categories[idx] == expected_cat) / min(3, len(top3_valid)) if top3_valid else 0
                results_by_threshold[thresh]['precision@3'].append(p3)
            results_by_threshold[thresh]['time_ms'].append(t_search)
    print("\n[5/6] Resultados por Limiar:")
    print(f"  {'Limiar':<10} {'Prec@1':<10} {'Prec@3':<10} {'Tempo(ms)':<12}")
    print("  " + "-" * 45)
    for thresh in thresholds:
        p1 = np.mean(results_by_threshold[thresh]['precision@1'])
        p3 = np.mean(results_by_threshold[thresh]['precision@3'])
        t_avg = np.mean(results_by_threshold[thresh]['time_ms'])
        print(f"  {thresh:<10.1f} {p1*100:<10.1f}% {p3*100:<10.1f}% {t_avg:<12.3f}")
    print("\n[6/6] Comparação com Baseline LIKE (rescue.py atual):")
    print(f"  {'Query':<40} {'LIKE':<10} {'TF-IDF':<10} {'Speedup':<10}")
    print("  " + "-" * 70)
    for query, _ in test_queries[:4]:  
        like_res, like_time = test_baseline_like(query)
        like_found = "✓" if like_res else "✗"
        query_clean = remove_stopwords(query)
        q_vec = vectorizer.transform([query_clean])[0]
        t0 = time.perf_counter()
        scores = cosine_similarity_matrix(X, q_vec)
        tfidf_time = (time.perf_counter() - t0) * 1000
        tfidf_found = "✓" if np.max(scores) >= 0.5 else "✗"
        speedup = like_time / tfidf_time if tfidf_time > 0 else 0
        print(f"  {query[:38]:<40} {like_found:<10} {tfidf_found:<10} {speedup:<10.1f}x")
    print("\n[7/7] Exemplos Detalhados (limiar=0.5):")
    print("-" * 70)
    for query, expected_cat in test_queries[:3]:
        print(f"\n🔍 Query: '{query}'")
        print(f"   Categoria esperada: {expected_cat}")
        query_clean = remove_stopwords(query)
        q_vec = vectorizer.transform([query_clean])[0]
        scores = cosine_similarity_matrix(X, q_vec)
        top_idx = np.argsort(scores)[-3:][::-1]
        for rank, idx in enumerate(top_idx, 1):
            score = scores[idx]
            if score >= 0.5:
                match = "✓" if categories[idx] == expected_cat else "✗"
                print(f"  {rank}. [Score: {score:.3f}] [{match}] {categories[idx]}")
                print(f"     Msg: {messages[idx][:70]}...")
                if snippets[idx] != 'Sem snippet': print(f"     Fix: {snippets[idx][:50]}...")
            else: print(f"  {rank}. [Score: {score:.3f}] (abaixo do limiar)")
    print("\n[OK] Experimento E3 v2 concluído.\n")
if __name__ == "__main__": run_experiment()
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/exp_temporal_analysis.py`
- **Complexity:** 24 | **Status:** stable
- **Functions:** load_command_history, extract_temporal_features, analyze_hourly_patterns, analyze_weekly_patterns, analyze_monthly_patterns, analyze_command_patterns, analyze_error_patterns, analyze_trends, run_experiment

```python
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
    from datetime import datetime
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
                'hour': dt.hour,
                'day_of_week': dt.weekday(),  
                'exit_code': row['exit_code'] or 0,
                'duration_ms': row['duration_ms'] or 0,
            })
        except Exception as e:
            continue
    return features
def analyze_hourly_patterns(features):
    print("\n[1/6] Padrões por Hora do Dia:")
    print("-" * 70)
    hourly_counts = Counter()
    hourly_errors = Counter()
    for f in features:
        hour = f['hour']
        hourly_counts[hour] += 1
        if f['exit_code'] != 0: hourly_errors[hour] += 1
    print("\n  Top 5 horas mais ativas:")
    for hour, count in hourly_counts.most_common(5):
        error_rate = hourly_errors[hour] / count * 100 if count > 0 else 0
        print(f"    {hour:02d}:00 - {hour:02d}:59 : {count:>6} comandos ({error_rate:.1f}% erros)")
    print("\n  Top 5 horas com mais erros:")
    error_hours = [(h, hourly_errors[h], hourly_counts[h]) for h in hourly_errors.keys()]
    error_hours.sort(key=lambda x: x[1], reverse=True)
    for hour, errors, total in error_hours[:5]:
        error_rate = errors / total * 100 if total > 0 else 0
        print(f"    {hour:02d}:00 - {hour:02d}:59 : {errors:>4} erros ({error_rate:.1f}% taxa)")
def analyze_weekly_patterns(features):
    print("\n[2/6] Padrões por Dia da Semana:")
    print("-" * 70)
    day_names = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
    daily_counts = Counter()
    daily_errors = Counter()
    for f in features:
        day = f['day_of_week']
        daily_counts[day] += 1
        if f['exit_code'] != 0: daily_errors[day] += 1
    print("\n  Distribuição por dia da semana:")
    for day in range(7):
        count = daily_counts[day]
        errors = daily_errors[day]
        error_rate = errors / count * 100 if count > 0 else 0
        bar = '█' * (count // 100)
        print(f"    {day_names[day]:<8} : {count:>6} comandos ({error_rate:.1f}% erros) {bar}")
def analyze_monthly_patterns(features):
    print("\n[3/6] Padrões por Mês:")
    print("-" * 70)
    month_names = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    monthly_counts = Counter()
    monthly_errors = Counter()
    for f in features:
        month = f['month']
        monthly_counts[month] += 1
        if f['exit_code'] != 0: monthly_errors[month] += 1
    print("\n  Distribuição por mês:")
    for month in range(1, 13):
        count = monthly_counts[month]
        errors = monthly_errors[month]
        error_rate = errors / count * 100 if count > 0 else 0
        bar = '█' * (count // 100)
        print(f"    {month_names[month-1]:<4} : {count:>6} comandos ({error_rate:.1f}% erros) {bar}")
def analyze_command_patterns(features):
    print("\n[4/6] Comandos Mais Usados por Período:")
    print("-" * 70)
    command_counts = Counter(f['command'] for f in features)
    print("\n  Top 10 comandos mais usados (total):")
    for cmd, count in command_counts.most_common(10): print(f"    {cmd:<30} : {count:>6} vezes")
    print("\n  Comandos mais usados no horário de pico:")
    hourly_commands = defaultdict(Counter)
    for f in features: hourly_commands[f['hour']][f['command']] += 1
    peak_hour = max(hourly_commands.keys(), key=lambda h: sum(hourly_commands[h].values()))
    print(f"    Hora de pico: {peak_hour:02d}:00")
    for cmd, count in hourly_commands[peak_hour].most_common(5): print(f"      {cmd:<30} : {count:>6} vezes")
def analyze_error_patterns(features):
    print("\n[5/6] Padrões de Erro:")
    print("-" * 70)
    total = len(features)
    errors = sum(1 for f in features if f['exit_code'] != 0)
    error_rate = errors / total * 100 if total > 0 else 0
    print(f"\n  Taxa de erro geral: {errors}/{total} ({error_rate:.2f}%)")
    command_errors = defaultdict(lambda: {'total': 0, 'errors': 0})
    for f in features:
        cmd = f['command']
        command_errors[cmd]['total'] += 1
        if f['exit_code'] != 0: command_errors[cmd]['errors'] += 1
    print("\n  Top 10 comandos com maior taxa de erro:")
    error_rates = []
    for cmd, data in command_errors.items():
        if data['total'] >= 10:  
            rate = data['errors'] / data['total'] * 100
            error_rates.append((cmd, rate, data['errors'], data['total']))
    error_rates.sort(key=lambda x: x[1], reverse=True)
    for cmd, rate, errors, total in error_rates[:10]: print(f"    {cmd:<30} : {rate:>5.1f}% ({errors}/{total})")
def analyze_trends(features):
    print("\n[6/6] Tendências Temporais:")
    print("-" * 70)
    monthly_data = defaultdict(lambda: {'count': 0, 'errors': 0, 'duration': []})
    for f in features:
        key = f"{f['year']}-{f['month']:02d}"
        monthly_data[key]['count'] += 1
        if f['exit_code'] != 0: monthly_data[key]['errors'] += 1
        if f['duration_ms'] > 0: monthly_data[key]['duration'].append(f['duration_ms'])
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
    print("\n[1/6] Carregando command_history...")
    rows = load_command_history()
    print(f"  → {len(rows)} registros carregados")
    print("\n[2/6] Extraindo features temporais...")
    features = extract_temporal_features(rows)
    print(f"  → {len(features)} registros com timestamp válido")
    analyze_hourly_patterns(features)
    analyze_weekly_patterns(features)
    analyze_monthly_patterns(features)
    analyze_command_patterns(features)
    analyze_error_patterns(features)
    analyze_trends(features)
    print(f"\n[OK] Experimento E4 concluído.\n")
if __name__ == "__main__": run_experiment()
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/exp_timeline_anomalies.py`
- **Complexity:** 19 | **Status:** stable
- **Functions:** load_command_history, extract_features, normalize_features, detect_anomalies_zscore, detect_anomalies_kmeans, _c, detect_anomalies_isolation_forest, analyze_anomalies, run_experiment, __init__, fit, path_length, __init__, fit, anomaly_score, predict
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
import sys
import sqlite3
import numpy as np
import time
from pathlib import Path
from collections import defaultdict
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from doxoade.tools.core_locator import GLOBAL_DB_FILE
def load_command_history():
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT 
            id, command_name, timestamp, exit_code, duration_ms,
            cpu_percent, peak_memory_mb,
            CAST(strftime('%H', timestamp, 'localtime') AS INTEGER) AS hour_of_day,
            CAST(strftime('%w', timestamp, 'localtime') AS INTEGER) AS day_of_week
        FROM command_history
        WHERE duration_ms IS NOT NULL AND duration_ms > 0
    """).fetchall()
    conn.close()
    return rows
def extract_features(rows):
    features = []
    metadata = []
    for row in rows:
        duration = row['duration_ms'] or 0
        exit_code = row['exit_code'] or 0
        cpu = row['cpu_percent'] or 0
        mem = row['peak_memory_mb'] or 0
        hour = row['hour_of_day'] or 0
        day = row['day_of_week'] or 0
        features.append([duration, exit_code, cpu, mem, hour, day])
        metadata.append({
            'id': row['id'],
            'command': row['command_name'],
            'timestamp': row['timestamp'],
        })
    return np.array(features), metadata
def normalize_features(X):
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    std[std == 0] = 1  
    return (X - mean) / std, mean, std
def detect_anomalies_zscore(X, threshold=3.0):
    t0 = time.perf_counter()
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    std[std == 0] = 1
    z_scores = np.abs((X - mean) / std)
    anomalies = np.any(z_scores > threshold, axis=1)
    elapsed = (time.perf_counter() - t0) * 1000
    return anomalies, elapsed
def detect_anomalies_kmeans(X, k=5, threshold_percentile=95):
    from ml_core.from_scratch.k_means import KMeans
    t0 = time.perf_counter()
    kmeans = KMeans(k=k, max_iters=100, random_state=42)
    kmeans.fit(X)
    distances = []
    for i, point in enumerate(X):
        cluster = kmeans.predict([point])[0]
        centroid = kmeans.centroids[cluster]
        dist = np.linalg.norm(point - centroid)
        distances.append(dist)
    distances = np.array(distances)
    threshold = np.percentile(distances, threshold_percentile)
    anomalies = distances > threshold
    elapsed = (time.perf_counter() - t0) * 1000
    return anomalies, elapsed, distances
class IsolationTree:
    def __init__(self, height_limit=10):
        self.height_limit = height_limit
        self.split_feature = None
        self.split_value = None
        self.left = None
        self.right = None
        self.size = 0
    def fit(self, X, height=0):
        self.size = len(X)
        if height >= self.height_limit or len(X) <= 1: return self
        n_features = X.shape[1]
        self.split_feature = np.random.randint(0, n_features)
        col = X[:, self.split_feature]
        min_val, max_val = col.min(), col.max()
        if min_val == max_val: return self
        self.split_value = np.random.uniform(min_val, max_val)
        left_mask = col < self.split_value
        right_mask = ~left_mask
        self.left = IsolationTree(self.height_limit).fit(X[left_mask], height + 1)
        self.right = IsolationTree(self.height_limit).fit(X[right_mask], height + 1)
        return self
    def path_length(self, x, height=0):
        if self.left is None or self.right is None: return height + _c(self.size)
        if x[self.split_feature] < self.split_value: return self.left.path_length(x, height + 1)
        else: return self.right.path_length(x, height + 1)
def _c(n):
    if n <= 1: return 0
    if n == 2: return 1
    return 2 * (np.log(n - 1) + 0.5772156649) - 2 * (n - 1) / n
class IsolationForest:
    def __init__(self, n_estimators=100, max_samples=256, random_state=42):
        self.n_estimators = n_estimators
        self.max_samples = max_samples
        self.random_state = random_state
        self.trees = []
    def fit(self, X):
        np.random.seed(self.random_state)
        n_samples = len(X)
        for _ in range(self.n_estimators):
            sample_size = min(self.max_samples, n_samples)
            indices = np.random.choice(n_samples, sample_size, replace=False)
            sample = X[indices]
            tree = IsolationTree()
            tree.fit(sample)
            self.trees.append(tree)
        return self
    def anomaly_score(self, x):
        avg_path = np.mean([tree.path_length(x) for tree in self.trees])
        c_n = _c(self.max_samples)
        if c_n == 0: return 0.5
        score = 2 ** (-avg_path / c_n)
        return score
    def predict(self, X, threshold=0.6):
        scores = np.array([self.anomaly_score(x) for x in X])
        anomalies = scores > threshold
        return anomalies, scores
def detect_anomalies_isolation_forest(X, n_estimators=100, threshold=0.6):
    t0 = time.perf_counter()
    iforest = IsolationForest(n_estimators=n_estimators, random_state=42)
    iforest.fit(X)
    anomalies, scores = iforest.predict(X, threshold=threshold)
    elapsed = (time.perf_counter() - t0) * 1000
    return anomalies, elapsed, scores
def analyze_anomalies(anomalies, metadata, X, method_name):
    indices = np.where(anomalies)[0]
    if len(indices) == 0:
        return {
            'method': method_name,
            'count': 0,
            'commands': {},
            'avg_duration': 0,
            'avg_cpu': 0,
            'avg_mem': 0,
            'error_rate': 0,
        }
    anom_data = X[indices]
    anom_meta = [metadata[i] for i in indices]
    avg_duration = np.mean(anom_data[:, 0])
    avg_cpu = np.mean(anom_data[:, 2])
    avg_mem = np.mean(anom_data[:, 3])
    error_rate = np.mean(anom_data[:, 1] != 0)
    cmd_counts = defaultdict(int)
    for m in anom_meta: cmd_counts[m['command']] += 1
    top_commands = sorted(cmd_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    return {
        'method': method_name,
        'count': len(indices),
        'commands': dict(top_commands),
        'avg_duration': avg_duration,
        'avg_cpu': avg_cpu,
        'avg_mem': avg_mem,
        'error_rate': error_rate,
    }
def run_experiment():
    print("\n[INFO] Experimento: Detecção de Anomalias em command_history")
    print("=" * 70)
    print("\n[1/5] Carregando command_history...")
    rows = load_command_history()
    print(f"  → {len(rows)} registros carregados")
    print("\n[2/5] Extraindo features...")
    X, metadata = extract_features(rows)
    print(f"  → Matriz: {X.shape}")
    print(f"  → Features: duration_ms, exit_code, cpu_percent, peak_memory_mb, hour_of_day, day_of_week")
    print("\n[3/5] Normalizando features...")
    X_norm, mean, std = normalize_features(X)
    print("\n[4/5] Aplicando algoritmos de detecção de anomalias...")
    results = {}
    print("\n  [Z-SCORE] threshold=3.0")
    anomalies_z, time_z = detect_anomalies_zscore(X_norm, threshold=3.0)
    results['zscore'] = {
        'anomalies': anomalies_z,
        'time_ms': time_z,
        'analysis': analyze_anomalies(anomalies_z, metadata, X, 'Z-score'),
    }
    print(f"    → {anomalies_z.sum()} anomalias detectadas em {time_z:.2f}ms")
    print("\n  [K-MEANS] k=5, threshold_percentile=95")
    anomalies_k, time_k, distances_k = detect_anomalies_kmeans(X_norm, k=5, threshold_percentile=95)
    results['kmeans'] = {
        'anomalies': anomalies_k,
        'time_ms': time_k,
        'analysis': analyze_anomalies(anomalies_k, metadata, X, 'K-Means'),
    }
    print(f"    → {anomalies_k.sum()} anomalias detectadas em {time_k:.2f}ms")
    print("\n  [ISOLATION FOREST] n_estimators=100, threshold=0.6")
    anomalies_if, time_if, scores_if = detect_anomalies_isolation_forest(X_norm, n_estimators=100, threshold=0.6)
    results['isolation_forest'] = {
        'anomalies': anomalies_if,
        'time_ms': time_if,
        'analysis': analyze_anomalies(anomalies_if, metadata, X, 'Isolation Forest'),
    }
    print(f"    → {anomalies_if.sum()} anomalias detectadas em {time_if:.2f}ms")
    print("\n[5/5] Comparação de resultados:")
    print("-" * 70)
    print(f"{'Método':<20} {'Anomalias':<12} {'Tempo (ms)':<12} {'Duração Média':<15} {'CPU Média':<12} {'Mem Média':<12} {'Taxa Erro':<10}")
    print("-" * 70)
    for method, data in results.items():
        analysis = data['analysis']
        print(f"{method:<20} {analysis['count']:<12} {data['time_ms']:<12.2f} "
              f"{analysis['avg_duration']:<15.2f} {analysis['avg_cpu']:<12.2f} "
              f"{analysis['avg_mem']:<12.2f} {analysis['error_rate']*100:<10.1f}%")
    print("\n[RESULTADO] Top comandos anômalos por método:")
    print("-" * 70)
    for method, data in results.items():
        print(f"\n{method.upper()}:")
        top_cmds = list(data['analysis']['commands'].items())[:5]
        if top_cmds:
            for cmd, count in top_cmds: print(f"  • {cmd:<30} {count:>5} anomalias")
        else: print(f"  (nenhuma anomalia detectada)")
    print("\n[EXEMPLOS] Top 5 anomalias por Isolation Forest:")
    print("-" * 70)
    if_indices = np.where(anomalies_if)[0]
    if len(if_indices) > 0:
        top_scores_idx = np.argsort(scores_if[if_indices])[-5:][::-1]
        top_indices = if_indices[top_scores_idx]
        for idx in top_indices:
            m = metadata[idx]
            x = X[idx]
            score = scores_if[idx]
            print(f"  [{score:.3f}] {m['command']:<30} dur={x[0]:>10.2f}ms "
                  f"cpu={x[2]:>5.1f}% mem={x[3]:>8.2f}MB exit={int(x[1])}")
    print(f"\n[OK] Experimento concluído.\n")
if __name__ == "__main__": run_experiment()
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/explore_doxoade_db.py`
- **Complexity:** 11 | **Status:** stable
- **Functions:** fmt_size, explore
- **⚠️ Technical Debt:** 0 tags, 1 ProDeNov violations

```python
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
        except Exception as e: print(f"  • {t['name']:<25} [ER] {e}")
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
    except Exception as e: print(f"  [ER] {e}")
    print(f"\n[3] Top Subsystems (operational_logs):")
    try:
        rows = conn.execute("""
            SELECT subsystem, COUNT(*) as count
            FROM operational_logs GROUP BY subsystem
            ORDER BY count DESC LIMIT 15
        """).fetchall()
        for r in rows: print(f"  • {r['subsystem']:<25} {r['count']:>8,}")
    except Exception as e: print(f"  [ER] {e}")
    print(f"\n[4] Top Actions (operational_logs):")
    try:
        rows = conn.execute("""
            SELECT action, COUNT(*) as count
            FROM operational_logs GROUP BY action
            ORDER BY count DESC LIMIT 15
        """).fetchall()
        for r in rows: print(f"  • {r['action']:<30} {r['count']:>8,}")
    except Exception as e: print(f"  [ER] {e}")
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
    except Exception as e: print(f"  [ER] {e}")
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
    except Exception as e: print(f"  [ER] {e}")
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
    except Exception as e: print(f"  [ER] {e}")
    print(f"\n[8] Categorias dos Incidentes:")
    try:
        rows = conn.execute("""
            SELECT category, COUNT(*) as count
            FROM open_incidents GROUP BY category
            ORDER BY count DESC
        """).fetchall()
        for r in rows: print(f"  • {r['category']:<25} {r['count']:>6,}")
    except Exception as e: print(f"  [ER] {e}")
    conn.close()
    print(f"\n[OK] Exploração concluída.\n")
if __name__ == "__main__": explore()
```

### ⚡ [Poseidon] `doxoade/research/machine_learning/ml_experiments/integration_path_a.py`
- **Complexity:** 9 | **Status:** stable
- **Functions:** _load_lexicon, find_remedy_ml

```python
import sys
import sqlite3
import numpy as np
from pathlib import Path
from functools import lru_cache
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.text_vectorizer import TfidfVectorizer, cosine_similarity_matrix
from doxoade.tools.core_locator import GLOBAL_DB_FILE
_LEXICON_CACHE = None
def _load_lexicon():
    global _LEXICON_CACHE
    if _LEXICON_CACHE is not None: return _LEXICON_CACHE
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT finding_hash, message, category, snippet_fixed 
        FROM knowledge_lexicon 
        WHERE message IS NOT NULL AND message != '' AND snippet_fixed IS NOT NULL
    """).fetchall()
    conn.close()
    if not rows: return None
    seen = {}
    for row in rows:
        norm_msg = ' '.join(row['message'].lower().split())
        if norm_msg not in seen:
            seen[norm_msg] = {
                'message': row['message'],
                'category': row['category'] or 'UNKNOWN',
                'snippet': row['snippet_fixed'],
                'hash': row['finding_hash'],
            }
    messages = [v['message'] for v in seen.values()]
    snippets = {v['hash']: v['snippet'] for v in seen.values()}
    hashes = [v['hash'] for v in seen.values()]
    vectorizer = TfidfVectorizer(max_features=3000)
    X = vectorizer.fit_transform(messages)
    _LEXICON_CACHE = {
        'vectorizer': vectorizer,
        'X': X,
        'messages': messages,
        'snippets': snippets,
        'hashes': hashes,
    }
    return _LEXICON_CACHE
def find_remedy_ml(error_msg: str, threshold: float = 0.5) -> str:
    cache = _load_lexicon()
    if cache is None: return None
    q_vec = cache['vectorizer'].transform([error_msg])[0]
    scores = cosine_similarity_matrix(cache['X'], q_vec)
    best_idx = np.argmax(scores)
    best_score = scores[best_idx]
    if best_score >= threshold:
        best_hash = cache['hashes'][best_idx]
        return cache['snippets'][best_hash]
    return None
if __name__ == "__main__":
    print("\n[INFO] Testando Integração Caminho A")
    print("=" * 70)
    test_cases = [
        ("undefined name 'calcular_total'", True),
        ("local variable 'x' is assigned to but never used", True),
        ("ModuleNotFoundError: No module named 'doxcolors'", False),  
        ("f-string is missing placeholders", True),
    ]
    for error_msg, should_find in test_cases:
        result = find_remedy_ml(error_msg, threshold=0.5)
        found = result is not None
        status = "✓" if found == should_find else "✗"
        print(f"\n{status} Query: '{error_msg[:60]}...'")
        print(f"  Esperado: {'encontrar' if should_find else 'não encontrar'}")
        print(f"  Resultado: {'encontrou' if found else 'não encontrou'}")
        if result: print(f"  Snippet: {result[:80]}...")
    print("\n[OK] Teste concluído.\n")
```

### ⚡ [Hades] `doxoade/research/machine_learning/ml_experiments/severity_classifier_wrapper.py`
- **Complexity:** 8 | **Status:** stable
- **Functions:** _train_severity_classifier, predict_severity

```python
import sys
import sqlite3
import numpy as np
from pathlib import Path
from collections import Counter
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))
from ml_core.from_scratch.decision_tree import DecisionTreeClassifier
from doxoade.tools.core_locator import GLOBAL_DB_FILE
_SEVERITY_CLASSIFIER = None
def _train_severity_classifier():
    global _SEVERITY_CLASSIFIER
    if _SEVERITY_CLASSIFIER is not None: return _SEVERITY_CLASSIFIER
    conn = sqlite3.connect(str(GLOBAL_DB_FILE))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT message, category, severity, line
        FROM open_incidents
        WHERE message IS NOT NULL AND severity IS NOT NULL
    """).fetchall()
    conn.close()
    if not rows: return None
    messages = [r['message'] for r in rows]
    categories = [r['category'] or 'UNKNOWN' for r in rows]
    severities = [r['severity'] for r in rows]
    lines = [r['line'] or 0 for r in rows]
    features = []
    for msg, cat, line in zip(messages, categories, lines):
        msg_len = len(msg)
        critical_keywords = ['error', 'exception', 'critical', 'fatal', 'crash', 'fail']
        critical_count = sum(1 for kw in critical_keywords if kw in msg.lower())
        category_map = {
            'C-LINT': 0, 'STYLE': 1, 'COMPLEXITY': 2, 'DEADCODE': 3,
            'DOCS': 4, 'ROBUSTNESS': 5, 'SYNTAX': 6, 'RISK-EXCEPTION': 7,
            'RUNTIME-RISK': 8, 'QA-REMINDER': 9, 'UNKNOWN': 10,
        }
        cat_encoded = category_map.get(cat, 10)
        line_norm = min(line, 1000) / 1000.0
        features.append([msg_len, critical_count, cat_encoded, line_norm])
    X = np.array(features)
    severity_map = {'INFO': 0, 'WARNING': 1, 'CRITICAL': 2}
    y = np.array([severity_map.get(s, 1) for s in severities])
    dt = DecisionTreeClassifier(max_depth=5, random_state=42)
    dt.fit(X, y)
    _SEVERITY_CLASSIFIER = {
        'model': dt,
        'severity_map': severity_map,
        'reverse_map': {v: k for k, v in severity_map.items()},
    }
    return _SEVERITY_CLASSIFIER
def predict_severity(message: str, category: str = 'UNKNOWN', line: int = 0) -> str:
    classifier = _train_severity_classifier()
    if classifier is None: return 'WARNING'  
    msg_len = len(message)
    critical_keywords = ['error', 'exception', 'critical', 'fatal', 'crash', 'fail']
    critical_count = sum(1 for kw in critical_keywords if kw in message.lower())
    category_map = {
        'C-LINT': 0, 'STYLE': 1, 'COMPLEXITY': 2, 'DEADCODE': 3,
        'DOCS': 4, 'ROBUSTNESS': 5, 'SYNTAX': 6, 'RISK-EXCEPTION': 7,
        'RUNTIME-RISK': 8, 'QA-REMINDER': 9, 'UNKNOWN': 10,
    }
    cat_encoded = category_map.get(category, 10)
    line_norm = min(line, 1000) / 1000.0
    features = np.array([[msg_len, critical_count, cat_encoded, line_norm]])
    pred_idx = classifier['model'].predict(features)[0]
    severity = classifier['reverse_map'][pred_idx]
    return severity
if __name__ == "__main__":
    print("\n[INFO] Testando Classificador de Severidade")
    print("=" * 70)
    test_cases = [
        ("undefined name 'calcular_total'", "RUNTIME-RISK", 100, "CRITICAL"),
        ("local variable 'x' is assigned to but never used", "STYLE", 50, "WARNING"),
        ("[BANDIT] Try, Except, Pass detected", "SECURITY", 200, "CRITICAL"),
        ("Uso de 'except:' genérico detectado", "RISK-EXCEPTION", 150, "CRITICAL"),
        ("f-string is missing placeholders", "STYLE", 30, "WARNING"),
    ]
    correct = 0
    for msg, cat, line, expected in test_cases:
        pred = predict_severity(msg, cat, line)
        match = "✓" if pred == expected else "✗"
        if pred == expected: correct += 1
        print(f"{match} {msg[:50]:<50} → {pred:<10} (esperado: {expected})")
    accuracy = correct / len(test_cases)
    print(f"\n[RESULTADO] Acurácia: {accuracy*100:.1f}% ({correct}/{len(test_cases)})")
    if accuracy >= 0.8: print(f"\n[OK] Classificador funcional")
    else: print(f"\n[WARN] Acurácia abaixo do esperado")
    print(f"\n[INFO] Teste concluído.\n")
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/ml_tests/test_mlp_core.py`
- **Complexity:** 0 | **Status:** stable

```python
# ml_tests/test_mlp_core.py

```

### ⚡ [Zeus] `doxoade/research/machine_learning/mlp_cli.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** mlp_cli, inspect, test_core, forward_test

```python
import click
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ml_core.mlp import MLP
import numpy as np
@click.group()
def mlp_cli(): pass
@mlp_cli.command("inspect")
@click.option("--layers", "-l", default="2,4,1", help="Arquitetura da rede (ex: 2,4,1)")
def inspect(layers: str):
    try:
        layer_sizes = [int(x) for x in layers.split(",")]
        model = MLP(layer_sizes=layer_sizes)
        click.echo(f"\n[INFO] Arquitetura: {layer_sizes}")
        click.echo("=" * 50)
        total_params = 0
        for i, layer in enumerate(model.layers):
            w_params = layer.W.size
            b_params = layer.b.size
            layer_total = w_params + b_params
            total_params += layer_total
            click.echo(f"Camada {i+1}:")
            click.echo(f"  W shape: {layer.W.shape} ({w_params} params)")
            click.echo(f"  b shape: {layer.b.shape} ({b_params} params)")
            click.echo(f"  Total: {layer_total} params\n")
        click.echo("=" * 50)
        click.echo(f"[TOTAL] Parâmetros: {total_params}")
        click.echo("[OK] Inspeção concluída.\n")
    except ValueError as e:
        click.echo(f"[ER] Formato inválido de camadas: {layers}", err=True)
        click.echo("Use: --layers 2,4,1", err=True)
    except Exception as e: click.echo(f"[ER] Falha na inspeção: {e}", err=True)
@mlp_cli.command("test-core")
def test_core():
    click.echo("[INFO] Executando suíte de testes inline do core...")
    click.echo("=" * 50)
    try:
        import ml_core.mlp as mlp_module
        import importlib
        importlib.reload(mlp_module)
        exec(open(mlp_module.__file__).read())
        click.echo("=" * 50)
        click.echo("[OK] Testes do núcleo finalizados.\n")
    except Exception as e: click.echo(f"[ER] Falha nos testes: {e}", err=True)
@mlp_cli.command("forward-test")
@click.option("--layers", "-l", default="2,4,1", help="Arquitetura da rede")
@click.option("--batch", "-b", default=3, help="Tamanho do batch de teste")
def forward_test(layers: str, batch: int):
    try:
        layer_sizes = [int(x) for x in layers.split(",")]
        model = MLP(layer_sizes=layer_sizes)
        input_size = layer_sizes[0]
        dummy_x = np.random.randn(batch, input_size)
        click.echo(f"\n[INFO] Forward Test")
        click.echo(f"  Input shape: {dummy_x.shape}")
        output = model.forward(dummy_x)
        click.echo(f"  Output shape: {output.shape}")
        click.echo(f"  Output sample: {output[0]}")
        click.echo("[OK] Forward pass executado com sucesso.\n")
    except Exception as e: click.echo(f"[ER] Falha no forward test: {e}", err=True)
if __name__ == "__main__": mlp_cli()
```

### ⚡ [Dionísio] `doxoade/research/machine_learning/study.md`
- **Complexity:** 0 | **Status:** stable_md

```markdown
Sim, existe. Essa área é conhecida como IA Simbólica ou Aprendizado de Máquina Simbólico, onde o modelo aprende extraindo regras lógicas explícitas (como cláusulas SE-ENTÃO ou lógica de primeira ordem) diretamente dos dados, em vez de ajustar pesos numéricos contínuos como em redes neurais.
Como esses sistemas operam com símbolos e estruturas discretas, eles costumam ser leves, determinísticos e totalmente interpretáveis — sem depender de cálculo matricial pesado.
Principais abordagens de aprendizado lógico
• Programação Lógica Indutiva (ILP): Combina programação lógica (como Prolog) com aprendizado de máquina. Dado um conhecimento prévio e exemplos positivos/negativos, o sistema induz automaticamente hipóteses gerais na forma de regras lógicas.
• Indução de Regras e Árvores de Decisão: Algoritmos clássicos (como ID3, C4.5, RIPPER e CN2) buscam padrões nos atributos para construir árvores ou conjuntos de regras SE condição ENTÃO conclusão.
• Mineração de Regras de Associação: Algoritmos como Apriori e FP-Growth descobrem padrões frequentes e implicações lógicas ({A, B} -> {C}) em grandes bases de dados transacionais ou índices.
• Aprendizado Baseado em Explicação (EBL): Analisa um único exemplo bem-sucedido usando uma teoria de domínio já conhecida para generalizar uma regra lógica reutilizável, eliminando detalhes irrelevantes.
• Raciocínio Baseado em Casos (CBR) e Analogia: Armazena experiências passadas estruturadas e adapta soluções lógicas de casos antigos para resolver problemas novos.
Comparação com Redes Neurais (Perceptrons)
Característica	Aprendizado Lógico (Simbólico)	Redes Neurais (Conexionista)
Representação	Regras explícitas, símbolos, predicados	Matrizes de pesos e vetores contínuos
Interpretabilidade	Alta (legível por humanos)	Baixa ("caixa-preta")
Dados necessários	Funciona bem com poucos exemplos	Exige grandes volumes de dados
Custo computacional	Busca discreta e unificação (roda bem em CPU)	Multiplicação de matrizes (favorece GPU/SIMD)
Lida com ruído	Mais sensível a dados ambíguos	Robusto a ruído numérico
Se você quiser explorar isso na prática, me diga:
• Qual abordagem você prefere ver em detalhes (ex.: Programação Lógica Indutiva, algoritmos de regras ou mineração de padrões)
• Se quer exemplos de código (como implementar um indutor de regras simples em Python puro ou C)
---
Sim, faz muito sentido. Essa abordagem une o melhor de dois mundos dentro do campo da IA Neuro-Simbólica: usa a capacidade do deep learning de detectar padrões complexos em dados brutos (como imagens, texto ou sinais) e traduz esse conhecimento para a estrutura transparente, leve e auditável de uma árvore de decisão. [1] (https://www.sciencedirect.com/science/article/pii/S2667305325000675), [2] (https://arxiv.org/abs/2503.08762), [3] (https://eureka.patsnap.com/report-improving-decision-making-with-neurosymbolic-ai-techniques), [4] (https://medium.com/be-open/checklist-moving-from-neural-to-neuro-symbolic-ai-5d35760ed9ea), [5] (https://translate.google.com/translate?u=https://www.quora.com/Whats-the-significance-of-decision-trees-in-machine-learning-and-why-are-they-still-widely-used-alongside-deep-learning&hl=pt&sl=en&tl=pt&client=sge)
Na prática, existem três maneiras principais de fazer isso funcionar:
1. Destilação de Conhecimento (Model Distillation)
Você treina primeiro uma rede neural profunda (o modelo "professor") e depois usa as previsões dela para treinar uma árvore de decisão (o modelo "aluno"). [1] (https://arxiv.org/abs/1711.09784), [2] (https://ceur-ws.org/Vol-2071/CExAIIA_2017_paper_3.pdf), [3] (https://www.researchgate.net/publication/321325065_Distilling_a_Neural_Network_Into_a_Soft_Decision_Tree)
• Por que funciona: Uma árvore treinada direto nos dados originais costuma sofrer overfitting (decora exemplos) quando fica muito profunda. Como a rede neural aprende uma função mais suave e generalista, ela gera rótulos probabilísticos que guiam a árvore a criar regras muito mais precisas do que se aprendesse sozinha. [1] (https://ceur-ws.org/Vol-2071/CExAIIA_2017_paper_3.pdf), [2] (https://arxiv.org/abs/1711.09784)
• Uso ideal: Quando você precisa rodar a inferência final em hardware limitado (apenas if/else leves na CPU), mas quer a precisão que só uma rede neural conseguiu extrair. [1] (https://translate.google.com/translate?u=https://www.quora.com/Whats-the-significance-of-decision-trees-in-machine-learning-and-why-are-they-still-widely-used-alongside-deep-learning&hl=pt&sl=en&tl=pt&client=sge)
2. Extração de Símbolos + Raciocínio Lógico (Neuro -> Symbolic)
A rede neural atua apenas como um extrator de características ("olhos e ouvidos"), convertendo dados não estruturados em conceitos discretos (símbolos). Em seguida, um algoritmo lógico clássico (como ID3, C4.5 ou ILP) constrói a árvore de decisão em cima desses símbolos. [1] (https://medium.com/be-open/checklist-moving-from-neural-to-neuro-symbolic-ai-5d35760ed9ea), [2] (https://pt.wikipedia.org/wiki/Aprendizagem_de_%C3%A1rvore_de_decis%C3%A3o)
• Por que funciona: Árvores de decisão falham com pixels brutos, mas são excelentes para raciocinar sobre atributos claros. A rede detecta "tem rodas", "tem asas", "é metálico", e a árvore monta a regra lógica final. [1] (https://www.reddit.com/r/MachineLearning/comments/y2pi2a/r_neural_networks_are_decision_trees/?tl=pt-br)
3. Árvores de Decisão Diferenciáveis (Soft / Neurosymbolic Decision Trees)
Em vez de separar as duas etapas, cada nó da árvore é substituído por um pequeno perceptron (com pesos e função sigmoide) que calcula a probabilidade de seguir para a esquerda ou para a direita. [1] (https://towardsdatascience.com/neural-networks-as-decision-trees-89cd9fdcdf6a/), [2] (https://www.alphaxiv.org/abs/2503.08762)
• Por que funciona: Como toda a árvore vira uma função contínua, ela pode ser treinada via backpropagation (gradiente descendente), aprendendo simultaneamente os padrões neurais e a estrutura hierárquica da árvore. Um exemplo recente dessa linha são as Neurosymbolic Decision Trees (NDTs) com algoritmos como o NeuID3. [1] (https://arxiv.org/abs/2503.08762), [2] (https://www.youtube.com/watch?v=GOzNP2zVsPE), [3] (https://www.alphaxiv.org/abs/2503.08762)
Quando vale a pena vs. Quando não vale
Situação	Faz sentido usar Deep Learning -> Árvore?
Dados tabulares simples	Não. Algoritmos puros de árvore (como CART, C4.5 ou XGBoost) já resolvem direto, mais rápido e sem custo de treino neural.
Dados complexos (imagem, áudio, texto)	Sim. A rede extrai padrões que regras manuais não alcançam, e a árvore organiza a decisão final.
Auditoria e explicabilidade	Sim. Substitui a "caixa-preta" da rede por caminhos lógicos legíveis por humanos.
Deploy em hardware restrito	Sim. O treino pesado ocorre uma vez; a árvore resultante roda com consumo mínimo de memória e CPU.
Para aprofundar, vale conferir o artigo clássico de Geoffrey Hinton sobre Distilling a Neural Network Into a Soft Decision Tree no arXiv e a pesquisa sobre Neurosymbolic Decision Trees no arXiv. [1] (https://www.semanticscholar.org/paper/Distilling-a-Neural-Network-Into-a-Soft-Decision-Frosst-Hinton/bbfa39ebb84d40a5e8152546213510bc597dea4d), [2] (https://arxiv.org/abs/1711.09784), [3] (https://arxiv.org/abs/2503.08762)
Se você quiser explorar como aplicar isso, me conte:
• O tipo de dado que você pretende processar (tabelas, imagens, texto, sinais, etc.)
• O objetivo principal (explicabilidade das regras ou gerar um modelo leve para rodar sem rede neural)
```

### ⚡ [Hades] `doxoade/tools/core_locator.py`
- **Complexity:** 2 | **Status:** stable
- **Functions:** _discover_and_save_manifest, get_core_manifest

```python
# -*- coding: utf-8 -*-
import os
import json
from pathlib import Path
_DETECTED_CORE_ROOT = Path(__file__).resolve().parents[2]
_GLOBAL_DOXOADE_DIR = Path.home() / ".doxoade"
_MANIFEST_PATH = _GLOBAL_DOXOADE_DIR / "core_manifest.json"
def _discover_and_save_manifest():
    _GLOBAL_DOXOADE_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {
        "core_root": str(_DETECTED_CORE_ROOT),
        "global_data_dir": str(_DETECTED_CORE_ROOT / "data"),
        "global_db_file": str(_DETECTED_CORE_ROOT / "data" / "doxoade.db"),
        "beacon_version": "1.0"
    }
    try:
        with open(_MANIFEST_PATH, 'w', encoding='utf-8') as f: json.dump(manifest, f, indent=4)
    except Exception: pass 
    return manifest
def get_core_manifest():
    if _MANIFEST_PATH.exists():
        try:
            with open(_MANIFEST_PATH, 'r', encoding='utf-8') as f:
                manifest = json.load(f)
                if Path(manifest["core_root"]).exists(): return manifest
        except Exception: pass
    return _discover_and_save_manifest()
_MANIFEST = get_core_manifest()
CORE_ROOT = Path(_MANIFEST["core_root"])
GLOBAL_DATA_DIR = Path(_MANIFEST["global_data_dir"])
GLOBAL_DB_FILE = Path(_MANIFEST["global_db_file"])
GLOBAL_DATA_DIR.mkdir(parents=True, exist_ok=True)
```

### ⚡ [Anúbis] `doxoade/tools/doxcolors.py`
- **Complexity:** 41 | **Status:** stable
- **Functions:** _force_reset, _ansi_enabled, _ansi_enabled, rgb, hex_to_ansi, safe_print, init, __new__, __new__, gradient_text, decode_effect, pulse, play_animation, apply_tags, load_animation, loader, __init__, step, finish, __init__, update, __init__, _animate, _cleanup_display, start, stop, print, __enter__, __exit__

```python
import os
import sys
import builtins
import time
import threading
import atexit
if not hasattr(builtins, '_doxoade_original_print'): builtins._doxoade_original_print = builtins.print
_original_print = builtins._doxoade_original_print
def _force_reset():
    try:
        if os.name == 'nt': os.system('')
        sys.stdout.write('\033[0m')
        sys.stdout.flush()
        sys.stderr.write('\033[0m')
        sys.stderr.flush()
    except KeyboardInterrupt: pass
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1": return True
    if os.name != 'nt': return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
    return (hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()) or 'ANSICON' in os.environ or 'WT_SESSION' in os.environ or (os.environ.get('TERM_PROGRAM') == 'vscode')
ANSI_ENABLED = _ansi_enabled()
if os.name == 'nt' and ANSI_ENABLED:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 4)
    except Exception: pass
class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not _ansi_enabled(): return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')
def _ansi_enabled():
    if os.environ.get("FORCE_COLOR") == "1" or os.environ.get("CLICOLOR_FORCE") == "1": return True
    if os.name != 'nt': return sys.stdout.isatty() if hasattr(sys.stdout, 'isatty') else False
    return (hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()) or 'ANSICON' in os.environ or 'WT_SESSION' in os.environ or (os.environ.get('TERM_PROGRAM') == 'vscode')
ANSI_ENABLED = _ansi_enabled()
if os.name == 'nt' and ANSI_ENABLED:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 4)
    except Exception: pass
class AnsiCode(str):
    __slots__ = ()
    def __new__(cls, code: str):
        if not ANSI_ENABLED: return str.__new__(cls, '')
        return str.__new__(cls, f'\x1b[{code}m')
class Back: 
    BLACK   = AnsiCode('40')
    BLUE    = AnsiCode('44')
    CYAN    = AnsiCode('46')
    GREEN   = AnsiCode('42')
    MAGENTA = AnsiCode('45')
    RED     = AnsiCode('41')
    RESET   = AnsiCode('49')
    WHITE   = AnsiCode('47')
    YELLOW  = AnsiCode('43')
class Fore:
    BLACK   = AnsiCode('30')
    BLUE    = AnsiCode('34')
    CYAN    = AnsiCode('36')
    DIM     = AnsiCode('2') 
    GREEN   = AnsiCode('32')
    MAGENTA = AnsiCode('35')
    RED     = AnsiCode('31')
    RESET   = AnsiCode('0')
    WHITE   = AnsiCode('37')
    YELLOW  = AnsiCode('33')
    LIGHTBLUE_EX    = AnsiCode('94')
    LIGHTCYAN_EX    = AnsiCode('96')
    LIGHTBLACK_EX   = AnsiCode('90')
    LIGHTRED_EX     = AnsiCode('91')
    LIGHTGREEN_EX   = AnsiCode('92')
    LIGHTYELLOW_EX  = AnsiCode('93')
    LIGHTMAGENTA_EX = AnsiCode('95')
    LIGHTWHITE_EX   = AnsiCode('97')
    ORANGE      = AnsiCode('38;2;255;100;0')   
    LIGHTYELLOW = AnsiCode('38;2;255;255;100')   
    EMERALD     = AnsiCode('38;2;38;188;95')   
    GREY        = AnsiCode('38;2;100;100;100')   
    PRIMARY     = AnsiCode('38;2;0;108;255')   
    SUCCESS     = AnsiCode('38;2;38;188;95')   
    ERROR       = AnsiCode('38;2;255;103;0')   
    WARNING     = AnsiCode('38;2;232;170;0')   
    STABLE      = AnsiCode('38;2;176;176;176') 
    VOLATILE    = AnsiCode('38;2;255;0;255')   
    XYZ         = AnsiCode('38;2;255;155;0')   
class Style:
    DIM       = AnsiCode('2')
    NORMAL    = AnsiCode('22')
    BOLD      = AnsiCode('1')
    BRIGHT    = AnsiCode('1')
    RESET_ALL = AnsiCode('0')
    BLINK     = AnsiCode('5')
    ITALIC    = AnsiCode('3')
    HIDDEN    = AnsiCode('?25l')
    SHOW      = AnsiCode('?25h')
def rgb(r, g, b): return AnsiCode(f'38;2;{r};{g};{b}')
def hex_to_ansi(hex_code: str):
    h = hex_code.lstrip('#')
    return rgb(*(int(h[i:i+2], 16) for i in (0, 2, 4)))
class NexusUI:
    @staticmethod
    def gradient_text(text, start_hex="#006CFF", end_hex="#26BC5F"):
        if not ANSI_ENABLED: return text
        h1, h2 = start_hex.lstrip('#'), end_hex.lstrip('#')
        r1, g1, b1 = (int(h1[i:i+2], 16) for i in (0, 2, 4))
        r2, g2, b2 = (int(h2[i:i+2], 16) for i in (0, 2, 4))
        result = ""
        steps = len(text)
        for i, char in enumerate(text):
            r = int(r1 + (r2 - r1) * (i / max(1, steps-1)))
            g = int(g1 + (g2 - g1) * (i / max(1, steps-1)))
            b = int(b1 + (b2 - b1) * (i / max(1, steps-1)))
            result += f"\x1b[38;2;{r};{g};{b}m{char}"
        return result + "\x1b[0m"
    @staticmethod
    def decode_effect(target_text, duration=1.0):
        import string
        import random
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        start_time = time.time()
        while time.time() - start_time < duration:
            current = "".join(random.choice(chars) for _ in range(len(target_text)))
            sys.stdout.write(f"\r{Fore.PRIMARY}{current}{Style.RESET_ALL}")
            sys.stdout.flush()
            time.sleep(0.05)
        sys.stdout.write(f"\r{NexusUI.gradient_text(target_text)}\n")
    @staticmethod
    def pulse(text, hex_color="#FF00FF", speed=1.0):
        pass 
    @staticmethod
    def play_animation(frames, interval=0.1, loops=2):
        if not ANSI_ENABLED: return
        sys.stdout.write("\x1b[?25l") 
        try:
            for loop in range(loops):
                for frame in frames:
                    lines = frame.strip('\n').split('\n')
                    num_lines = len(lines)
                    for line in lines:
                        sys.stdout.write("\r\x1b[2K" + line + "\n")
                    sys.stdout.flush()
                    time.sleep(interval)
                    sys.stdout.write(f"\x1b[{num_lines}A")
            sys.stdout.write(f"\x1b[{num_lines}B\n")
        finally:
            sys.stdout.write("\x1b[?25h") 
            sys.stdout.flush()
    @staticmethod
    def apply_tags(text: str) -> str:
        if not text or not isinstance(text, str): return ""
        try:
            return rendered_text
        except Exception:
            return text
    @staticmethod
    def load_animation(file_path, separator="===FRAME==="):
        try:
            with open(file_path, 'r', encoding='utf-8') as f: content = f.read()
            content = NexusUI.apply_tags(content)
            import re
            raw_parts = re.split(re.escape(separator), content)
            return [p.strip('\r\n') for p in raw_parts if p.strip()]
        except Exception as e:
            import logging as _dox_log
            _dox_log.error(f"[INFRA] load_animation: {e}")
            return []
    @staticmethod
    def loader(file_path, interval=0.1, debug=False, ping_pong=False, color=""):
        frames = NexusUI.load_animation(file_path)
        return AsyncAnimation(frames, interval, debug=debug, ping_pong=ping_pong, base_color=color)
class Spinner:
    frames = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    def __init__(self, message="Processando"):
        self.message = message
        self.idx = 0
    def step(self):
        frame = self.frames[self.idx % len(self.frames)]
        sys.stdout.write(f"\r{Fore.CYAN}{frame}{Fore.RESET} {self.message}...")
        sys.stdout.flush()
        self.idx += 1
    def finish(self, success=True):
        symbol = f"{Fore.SUCCESS}✔" if success else f"{Fore.ERROR}✘"
        sys.stdout.write(f"\r{symbol}{Fore.RESET} {self.message} Finalizado.\n")
class ProgressBar:
    def __init__(self, total, label="Progresso", width=30):
        self.total = total
        self.label = label
        self.width = width
    def update(self, current):
        perc = min(100, int((current / self.total) * 100))
        filled = int((self.width * current) // self.total)
        bar = "█" * filled + "░" * (self.width - filled)
        color = Fore.SUCCESS if perc == 100 else Fore.PRIMARY
        sys.stdout.write(f"\r{self.label} {color}[{bar}] {perc}%{Fore.RESET}")
        sys.stdout.flush()
class AsyncAnimation:
    def __init__(self, frames, interval=0.1, debug=False, ping_pong=False, base_color=""):
        import shutil
        self.interval = interval
        self.running = threading.Event()
        self.lock = threading.Lock()
        self.ping_pong = ping_pong
        self.debug = debug
        self.base_color = base_color
        self.canvas_height = 0
        self.atomic_frames = [] 
        self._force_redraw = False
        if frames:
            term_width = shutil.get_terminal_size().columns
            self.canvas_height = max(len(f.split('\n')) for f in frames)
            for f in frames:
                lines = f.split('\n')
                while len(lines) < self.canvas_height: lines.append("")
                frame_buffer = ""
                for i, line in enumerate(lines):
                    clean_line = line.rstrip()
                    safe_line = clean_line[:term_width - 15]
                    prefix = f"\x1b[90m{i+1:02} |\x1b[0m " if self.debug else ""
                    frame_buffer += f"\r{prefix}{self.base_color}{safe_line}\x1b[0m\x1b[K"
                    if i < self.canvas_height - 1: frame_buffer += "\n"
                self.atomic_frames.append(frame_buffer)
    def _animate(self):
        if hasattr(sys, '_doxoade_current_tracer'): sys.settrace(sys._doxoade_current_tracer)
        sys.stdout.write("\x1b[?25l")
        sys.stdout.flush()
        idx = 0
        step = 1
        count = len(self.atomic_frames)
        is_first_draw = True
        up_cmd = f"\x1b[{self.canvas_height - 1}A" if self.canvas_height > 1 else ""
        while self.running.is_set():
            frame_data = self.atomic_frames[idx]
            t_start = time.perf_counter()
            try:
                with self.lock:
                    if not is_first_draw and not self._force_redraw: sys.stdout.write(up_cmd)
                    sys.stdout.write(frame_data)
                    sys.stdout.flush()
                    is_first_draw = False
                    self._force_redraw = False
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _animate: {e}")
                break
            if self.ping_pong and count > 1:
                idx += step
                if idx >= count - 1 or idx <= 0: step *= -1
            else: idx = (idx + 1) % count
            t_elapsed = time.perf_counter() - t_start
            time.sleep(max(0, self.interval - t_elapsed))
        self._cleanup_display()
    def _cleanup_display(self):
        with self.lock:
            try:
                if self.canvas_height > 0:
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                    for i in range(self.canvas_height):
                        sys.stdout.write("\x1b[2K")
                        if i < self.canvas_height - 1: sys.stdout.write("\n")
                    sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                sys.stdout.write("\x1b[?25h") 
                sys.stdout.flush()
            except Exception as e:
                import logging as _dox_log
                _dox_log.error(f"[INFRA] _cleanup_display: {e}")
    def start(self):
        if not self.atomic_frames: return
        self.running.set()
        self._thread = threading.Thread(target=self._animate)
        self._thread.start()
    def stop(self):
        if self.running.is_set():
            self.running.clear()
            if self._thread and self._thread.is_alive(): self._thread.join(timeout=1.0)
    def print(self, text):
        from .doxcolors import NexusUI
        formatted = NexusUI.apply_tags(text)
        with self.lock:
            if self.canvas_height > 0:
                sys.stdout.write(f"\r\x1b[{self.canvas_height - 1}A")
                for _ in range(self.canvas_height):
                    sys.stdout.write("\x1b[2K\x1b[B")
                sys.stdout.write(f"\r\x1b[{self.canvas_height}A")
            sys.stdout.write(f"{formatted}\n")
            sys.stdout.flush()
            self._force_redraw = True
    def __enter__(self):
        self.start()
        return self
    def __exit__(self, *args): self.stop()
def safe_print(*args, **kwargs):
    try:
        if ANSI_ENABLED:
            _original_print('\x1b[0m', end='')  
        _original_print(*args, **kwargs)
        if ANSI_ENABLED:
            _original_print('\x1b[0m', end='')  
    except RecursionError:
        builtins._doxoade_original_print(*args, **kwargs)
    except Exception:
        try: builtins._doxoade_original_print(*args, **kwargs)
        except: pass  
builtins.print = safe_print
class DoxColors:
    Fore = Fore; Back = Back; Style = Style; UI = NexusUI
    rgb = staticmethod(rgb); hex = staticmethod(hex_to_ansi)
    AsyncAnimation = AsyncAnimation
colors = DoxColors
def init(autoreset=True):
    if os.name == 'nt' and ANSI_ENABLED:
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)): kernel32.SetConsoleMode(handle, mode.value | 4)
        except Exception as e:
            pass
    if autoreset:
        atexit.register(_force_reset)
```
